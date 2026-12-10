// One isolated process/database per arm; exercise the actual generated fence function.
const fs = require('node:fs');
const path = require('node:path');
const os = require('node:os');
const { performance } = require('node:perf_hooks');
const { randomUUID } = require('node:crypto');
const { generate, loadForProbe, hash, verifyLock } = require('./variant.cjs');
const [arm, directory] = process.argv.slice(2);
if (!directory) throw new Error('Usage: node time-probe.cjs ARM RUN_DIRECTORY');
const out = path.resolve(directory);
fs.mkdirSync(out, { recursive: false });
const write = (name, value) => fs.writeFileSync(path.join(out, name), JSON.stringify(value, null, 2) + '\n');
process.env.JWT_SECRET = 'synthetic-coordination-probe-only';
process.env.ENABLE_MODULES = '';
const mongoose = require('mongoose');
const { MongoMemoryReplSet } = require('mongodb-memory-server');
mongoose.set('autoCreate', false).set('autoIndex', false);
const variant = generate(arm);
const { service, instrumented, instrumentedSha256 } = loadForProbe(variant);
fs.writeFileSync(path.join(out, 'studyService.original.js'), variant.original);
fs.writeFileSync(path.join(out, 'studyService.variant.js'), variant.source);
fs.writeFileSync(path.join(out, 'studyService.probe.js'), instrumented);
const rows = [], commands = [];
let repl, trialId = null;
const delay = ms => new Promise(resolve => setTimeout(resolve, ms));
async function serverObservation(Room, id, session) {
  const [row] = await Room.aggregate([{ $match: { _id: id } }, { $project: { serverNow: '$$NOW', endAt: 1, fence: 1, status: 1 } }]).session(session);
  return row;
}
(async () => {
  try {
    repl = await MongoMemoryReplSet.create({ binary: { version: '7.0.14' }, replSet: { count: 1 } });
    await mongoose.connect(repl.getUri(), { dbName: 'coordination_probe_' + randomUUID().replaceAll('-', ''), monitorCommands: true });
    const client = mongoose.connection.getClient();
    client.on('commandStarted', e => { if (trialId) commands.push({ trialId, kind: 'started', name: e.commandName, requestId: e.requestId, collection: typeof e.command[e.commandName] === 'string' ? e.command[e.commandName] : null, monoMs: performance.now() }); });
    client.on('commandSucceeded', e => { if (trialId) commands.push({ trialId, kind: 'succeeded', name: e.commandName, requestId: e.requestId, durationMs: e.duration, monoMs: performance.now() }); });
    client.on('commandFailed', e => { if (trialId) commands.push({ trialId, kind: 'failed', name: e.commandName, requestId: e.requestId, code: e.failure?.code, monoMs: performance.now() }); });
    const Room = require(path.resolve(__dirname, '../../../../services/core/models/StudyRoom'));
    await Room.createCollection();
    const mongooseRequire = require('node:module').createRequire(require.resolve('mongoose'));
    write('environment.json', { arm, node: process.version, mongoose: mongoose.version, mongodbDriver: mongooseRequire('mongodb/package.json').version,
      cpu: os.cpus()[0].model, platform: process.platform, osRelease: os.release(),
      originalSha256: variant.originalSha256, variantSha256: variant.sourceSha256, instrumentedSha256,
      transactionOptions: { readConcern: { level: 'snapshot' }, writeConcern: { w: 'majority' }, maxCommitTimeMS: 5000 },
      maxPoolSize: client.options.maxPoolSize, minPoolSize: client.options.minPoolSize,
      command: `node time-probe.cjs ${arm} RUN_DIRECTORY`, scope: 'Actual generated deadline function, explicit snapshot transactions, abort after probe; not full save or guard suite.' });
    write('database.json', { build: await mongoose.connection.db.command({ buildInfo: 1 }),
      parameters: await mongoose.connection.db.admin().command({ getParameter: 1, featureCompatibilityVersion: 1, transactionLifetimeLimitSeconds: 1 }) });
    for (let repeat = 1; repeat <= 3; repeat++) {
      trialId = `${arm}-${repeat}`;
      const id = new mongoose.Types.ObjectId(), hubId = new mongoose.Types.ObjectId();
      await Room.collection.insertOne({ _id: id, hubId, status: 'active', fence: 0 });
      await Room.collection.updateOne({ _id: id }, [{ $set: { endAt: { $add: ['$$NOW', 1500] } } }]);
      const session = await mongoose.startSession();
      const row = { trialId, arm, repeat, startedUtc: new Date().toISOString(), firstAccepted: false, secondAccepted: false };
      try {
        session.startTransaction({ readConcern: { level: 'snapshot' }, writeConcern: { w: 'majority' }, maxCommitTimeMS: 5000 });
        row.before = await serverObservation(Room, id, session);
        const first = await service.__coordinationFence({ hubId: String(hubId) }, String(id), session);
        row.firstAccepted = !!first;
        row.firstFence = first.fence;
        row.afterFirst = await serverObservation(Room, id, session);
        // DB clock observation defines the wait; do not compare local wall time to DB deadline.
        const waitMs = Math.max(0, new Date(row.afterFirst.endAt) - new Date(row.afterFirst.serverNow)) + 200;
        row.requestedWaitMs = waitMs;
        await delay(waitMs);
        row.beforeSecond = await serverObservation(Room, id, session);
        try {
          const second = await service.__coordinationFence({ hubId: String(hubId) }, String(id), session);
          row.secondAccepted = !!second;
        } catch (e) { row.secondError = { code: e.code, status: e.status, message: e.message }; }
        row.afterSecond = await serverObservation(Room, id, session);
      } finally {
        if (session.inTransaction()) await session.abortTransaction();
        await session.endSession();
      }
      row.persisted = await Room.findById(id).lean();
      rows.push(row);
      write('observations.json', rows);
      console.log(trialId, 'first', row.firstAccepted, 'second', row.secondAccepted, row.secondError?.code);
      trialId = null;
    }
    verifyLock();
    write('completion.json', { completed: true, trials: rows.length, completedUtc: new Date().toISOString() });
  } catch (e) {
    write('failure.json', { at: new Date().toISOString(), message: e.message, stack: e.stack });
    process.exitCode = 1;
  } finally {
    write('commands.json', commands);
    write('observations.json', rows);
    if (mongoose.connection.readyState === 1) await mongoose.connection.dropDatabase();
    await mongoose.disconnect();
    if (repl) await repl.stop();
  }
})();
