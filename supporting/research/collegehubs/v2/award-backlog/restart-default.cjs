const assert = require('node:assert/strict');
const { spawn } = require('node:child_process');
const { once } = require('node:events');
const { randomUUID, createHash } = require('node:crypto');
const fs = require('node:fs');
const path = require('node:path');
const { setTimeout: sleep } = require('node:timers/promises');
const { MongoMemoryReplSet } = require('mongodb-memory-server');

const root = path.resolve(__dirname, '../../../..');
const baseline = path.resolve(process.argv[2] || '');
assert.notEqual(baseline, root, 'Provide a baseline checkout as the first argument');
assert.ok(fs.existsSync(path.join(baseline, 'services/core/index.js')));
const out = path.join(__dirname, 'restart-runs', new Date().toISOString().replace(/[:.]/g, '-'));
fs.mkdirSync(out, { recursive: true });
const record = value => fs.appendFileSync(path.join(out, 'observations.jsonl'), JSON.stringify(value) + '\n');
Object.assign(process.env, {
  JWT_SECRET: 'synthetic-restart-study-only', CORE_SESSION_ENABLED: 'false',
  ENABLE_MODULES: '', NODE_ENV: 'test', ALLOWED_ORIGINS: 'http://localhost:5173',
  VERIFICATION_MAIL_MODE: 'capture',
});
const mongoose = require('mongoose');
mongoose.set('autoCreate', false).set('autoIndex', false);
const core = name => require(path.join(root, 'services/core', name));
const models = Object.fromEntries(['College', 'Hub', 'Channel', 'User', 'Problem', 'StudyRoom', 'StudySolution',
  'PeerReview', 'NativeFact', 'AuraRuleSet', 'AuraEvent', 'AuraBalance', 'AuraDayCounter', 'DailyActivity']
  .map(name => [name, core('models/' + name)]));
const study = core('services/studyService');
const auth = core('config/auth');
const childCode = `
  if (process.env.STUDY_PAUSE === 'yes') {
    const aura = require('./services/core/services/nativeAuraService');
    aura.score = async fact => {
      process.send({ checkpoint: fact.eventId });
      return new Promise(() => {});
    };
  }
  require('./services/core/index').start()
    .then(server => process.send({ port: server.address().port }))
    .catch(error => { process.send({ failure: error.name }); process.exitCode = 1; });
`;

function launch(cwd, uri, pause) {
  const child = spawn(process.execPath, ['-e', childCode], {
    cwd, env: { ...process.env, PORT: '0', MONGO_URI: uri, STUDY_PAUSE: pause ? 'yes' : 'no' },
    stdio: ['ignore', 'ignore', 'ignore', 'ipc'], windowsHide: true,
  });
  const state = { child };
  child.on('message', message => {
    Object.assign(state, message);
    if (message.port) state.listenerMs = performance.now();
  });
  return state;
}

async function stop(state) {
  if (!state || state.child.exitCode !== null || state.child.signalCode !== null) return;
  const exited = once(state.child, 'exit');
  state.child.kill('SIGKILL');
  await exited;
}

async function until(check, deadline, label) {
  while (performance.now() < deadline) {
    const value = await check();
    if (value) return value;
    await sleep(40);
  }
  throw new Error('Timed out: ' + label);
}

async function trial(variant, cwd, repeat, repl) {
  const name = 'restart_study_' + randomUUID().replaceAll('-', '');
  const uri = repl.getUri(name);
  await mongoose.connect(uri);
  let crashing, restarted;
  const evidence = { variant, repeat };
  try {
    for (const model of Object.values(models)) {
      await model.createCollection();
      await model.createIndexes();
    }
    await core('services/nativeAuraService').activate();
    const college = await models.College.create({
      name: 'Restart fixture', slug: 'restart-fixture', status: 'active', timezone: 'Asia/Kolkata',
      domains: [{ normalizedDomain: 'restart.example.test', verifiedAt: new Date(), evidenceRef: 'synthetic' }],
    });
    const hub = await core('services/hubProvisioning').ensureHubForCollege(college.id);
    const channel = await models.Channel.findOne({ hubId: hub.id });
    const users = await Promise.all([0, 1].map(i => models.User.create({
      username: 'restart-' + i, email: i + '@restart.example.test', googleSubject: 'synthetic-' + i,
      hubId: hub.id, membershipStatus: 'active', membershipVerified: true, verificationMethod: 'email',
      emailVerificationMethod: 'email', emailVerifiedAt: new Date(), membershipVersion: 1,
    })));
    const tokens = users.map(user => auth.generateToken(user));
    const [host, peer] = tokens.map(auth.verifyToken);
    const problem = (await study.problems(host)).items[0];
    async function room() {
      const { room: created } = await study.create(host, {
        channelId: channel.id, problemId: problem._id, durationMinutes: 5, clientRoomId: randomUUID(),
      });
      await study.join(peer, created._id, {});
      await study.start(host, created._id, {});
      return created._id;
    }
    const sealed = await room(), overdue = await room(), source = 'const persisted = 42;';
    const saved = await study.save(peer, sealed, { expectedRevision: 0, revision: 1, source, language: 'javascript' });
    assert.equal(saved.ownSolution.source, source);
    const solutionId = saved.ownSolution._id;
    const eventId = 'core:study.completed:' + solutionId + ':v1';
    await models.StudyRoom.updateOne({ _id: sealed }, [{ $set: { endAt: '$$NOW' } }]);
    await study.closeDue(sealed);
    crashing = launch(cwd, uri, true);
    await until(() => crashing.checkpoint, performance.now() + 12000, 'uncommitted native fact insert');
    assert.equal(crashing.checkpoint, eventId);
    assert.equal(await models.NativeFact.countDocuments({ eventId }), 0);
    assert.equal((await models.StudySolution.findById(solutionId)).awardStatus, 'pending');
    await stop(crashing);
    await models.StudyRoom.updateOne({ _id: overdue }, [{ $set: { endAt: '$$NOW' } }]);
    const start = performance.now();
    const deadline = start + 180000;
    restarted = launch(cwd, uri, false);
    async function observe(label, check) {
      const value = await until(check, deadline, label);
      evidence[label] = Math.round(performance.now() - start);
      return value;
    }
    await Promise.all([
      (async () => {
        const port = await until(() => restarted.port, deadline, 'HTTP listener');
        evidence.listenerMs = Math.round(restarted.listenerMs - start);
        const base = 'http://127.0.0.1:' + port;
        await observe('httpReadyMs', async () => {
          const response = await fetch(base + '/health/ready', { signal: AbortSignal.timeout(2500) });
          return response.ok;
        });
        const response = await fetch(base + '/api/study-rooms/' + sealed, {
          headers: { authorization: 'Bearer ' + tokens[1] }, signal: AbortSignal.timeout(5000),
        });
        evidence.snapshotMs = Math.round(performance.now() - start);
        assert.equal(response.status, 200);
        const snapshot = await response.json();
        evidence.awardAtSnapshot = snapshot.ownSolution.awardStatus;
        assert.equal(snapshot.ownSolution.source, source);
        assert.equal(snapshot.ownSolution.revision, 1);
      })(),
      observe('overdueClosedMs', async () => (await models.StudyRoom.findById(overdue)).status === 'review'),
      observe('awardSettledMs', async () => (await models.StudySolution.findById(solutionId)).awardStatus === 'settled'),
    ]);
    assert.equal(await models.NativeFact.countDocuments({ eventId }), 1);
    assert.equal(await models.AuraEvent.countDocuments({ eventId }), 1);
    assert.equal((await models.StudyRoom.findById(overdue)).closeCount, 1);
    assert.equal(await models.StudySolution.countDocuments({ roomId: overdue, sealedAt: { $ne: null } }), 2);
    evidence.finalFactCount = await models.NativeFact.countDocuments({ eventId });
    evidence.finalAuraEventCount = await models.AuraEvent.countDocuments({ eventId });
    const finalDraft = await models.StudySolution.findById(solutionId);
    evidence.finalRevision = finalDraft.revision;
    evidence.finalSourceHash = createHash('sha256').update(finalDraft.source).digest('hex');
    evidence.expectedSourceHash = createHash('sha256').update(source).digest('hex');
    evidence.finalCloseCount = (await models.StudyRoom.findById(overdue)).closeCount;
    evidence.finalSealedCount = await models.StudySolution.countDocuments({ roomId: overdue, sealedAt: { $ne: null } });
    evidence.passed = true;
  } catch (error) {
    evidence.error = error.message;
    evidence.passed = false;
    process.exitCode = 1;
  } finally {
    record(evidence);
    console.log(JSON.stringify(evidence));
    await stop(restarted);
    await stop(crashing);
    await mongoose.disconnect();
  }
}

(async () => {
  let repl;
  try {
    repl = await MongoMemoryReplSet.create({
      binary: { version: '7.0.14' }, replSet: { count: 1 },
    });
    await mongoose.connect(repl.getUri('parameters'));
    const parameterRecord = await mongoose.connection.db.admin().command({ getParameter: 1, transactionLifetimeLimitSeconds: 1 });
    fs.writeFileSync(path.join(out, 'database-parameters.json'), JSON.stringify(parameterRecord, null, 2));
    await mongoose.disconnect();
    const paths = ['services/core/index.js', 'services/core/services/studyDeadlineService.js',
      'services/core/services/studyFactService.js', 'services/core/services/studyService.js',
      'services/core/services/nativeFactService.js', 'package-lock.json'];
    const hashes = cwd => Object.fromEntries(paths.map(file => [file,
      createHash('sha256').update(fs.readFileSync(path.join(cwd, file))).digest('hex')]));
    fs.copyFileSync(__filename, path.join(out, 'run.cjs'));
    fs.copyFileSync(path.join(__dirname, 'PROTOCOL.md'), path.join(out, 'PROTOCOL.md'));
    fs.writeFileSync(path.join(out, 'environment.json'), JSON.stringify({
      node: process.version, platform: process.platform, mongo: '7.0.14', lifetimeSeconds: parameterRecord.transactionLifetimeLimitSeconds, lifetimeOverride: false,
      baseline: hashes(baseline), revised: hashes(root),
    }, null, 2));
    for (let repeat = 1; repeat <= 3; repeat++) {
      const variants = [['baseline', baseline], ['revised', root]];
      if (repeat % 2 === 0) variants.reverse();
      for (const [variant, cwd] of variants) await trial(variant, cwd, repeat, repl);
    }
  } catch (error) {
    fs.writeFileSync(path.join(out, 'failure.txt'), error.stack);
    console.error(error);
    process.exitCode = 1;
  } finally {
    await repl?.stop();
    console.log(out);
  }
})();
