// Run from repository root: node research/collegehubs/experiments/run.cjs
// Disposable synthetic service-level experiments; never connects to an existing DB.
const fs = require('node:fs');
const path = require('node:path');
const os = require('node:os');
const { execFileSync } = require('node:child_process');
const { randomUUID, createHash } = require('node:crypto');
const { performance } = require('node:perf_hooks');
const Module = require('node:module');
const assert = require('node:assert/strict');
const mongoose = require('mongoose');
const { MongoMemoryReplSet } = require('mongodb-memory-server');
const root = path.resolve(__dirname, '../../..');
const out = path.join(__dirname, 'runs', new Date().toISOString().replace(/[:.]/g, '-'));
fs.mkdirSync(out, { recursive: true });
const hash = value => createHash('sha256').update(value).digest('hex');
const write = (name, value) => fs.writeFileSync(path.join(out, name), JSON.stringify(value, null, 2));
const record = value => { fs.appendFileSync(path.join(out, 'observations.jsonl'), JSON.stringify(value) + '\n'); };
const git = (...args) => { try { return execFileSync('git', args, { cwd: root, encoding: 'utf8', stdio:['ignore','pipe','pipe'] }).trim(); } catch { return 'unavailable: archive or non-git checkout'; } };
const servicePath = path.join(root, 'services/core/services/studyService.js');
const originalSource = fs.readFileSync(servicePath, 'utf8');
const manifest = {};
for (const rel of ['services/core/services/studyService.js', 'services/core/services/studyDeadlineService.js', 'services/core/services/nativeFactService.js', 'services/core/models/StudyRoom.js', 'services/core/models/StudySolution.js', 'tests/guards/study-room.test.js', 'package.json', 'package-lock.json']) {
  const data = fs.readFileSync(path.join(root, rel)); manifest[rel] = hash(data);
  const dest = path.join(out, 'source', rel); fs.mkdirSync(path.dirname(dest), { recursive: true }); fs.writeFileSync(dest, data);
}
fs.copyFileSync(__filename, path.join(out, 'run.cjs'));
fs.writeFileSync(path.join(out, 'tracked-changes.patch'), git('diff', 'HEAD', '--', 'services/core', 'packages/contracts', 'tests/guards/study-room.test.js', 'package.json', 'package-lock.json'));
write('environment.json', { startedUtc: new Date().toISOString(), node: process.version, platform: process.platform, release: os.release(), arch: process.arch, cpu: os.cpus()[0].model, logicalCpus: os.cpus().length, totalMemoryBytes: os.totalmem(), gitHead: git('rev-parse', 'HEAD'), gitStatus: git('status', '--short'), sourceSha256: manifest, harnessSha256: hash(fs.readFileSync(__filename)), command: 'node research/collegehubs/experiments/run.cjs', mongoose: require('mongoose/package.json').version, mongoMemoryServer: require('mongodb-memory-server/package.json').version, mongodbRequested: '7.0.14', design: { roomCounts: [1,4,16], participantsPerRoom: 8, workloadRepeats: 3, ablationRepeats: 10, payloadBytes: 1024, warmupRooms: 1 } });
process.env.JWT_SECRET = 'synthetic-research-disposable-secret';
process.env.ENABLE_MODULES = '';
mongoose.set('autoCreate', false).set('autoIndex', false);
const study = require(servicePath);
const variants = { full: study };
function modified(name, transforms) {
  let source = originalSource;
  for (const [before, after] of transforms) { assert.ok(source.includes(before), 'Missing mutation anchor: ' + name); source = source.replace(before, after); }
  fs.writeFileSync(path.join(out, name + '.js'), source);
  const mod = new Module(servicePath, module); mod.filename = servicePath; mod.paths = Module._nodeModulePaths(path.dirname(servicePath)); mod._compile(source, servicePath);
  variants[name] = mod.exports;
}
modified('without_revision_cas', [
  ['previous.revision !== input.expectedRevision || previous.submittedAt', 'previous.submittedAt'],
  ['current.revision !== input.expectedRevision || current.submittedAt', 'current.submittedAt'],
  ['{ ...key, revision: input.expectedRevision, sealedAt: null, submittedAt: null }', '{ ...key, sealedAt: null, submittedAt: null }'],
]);
modified('without_final_fence', [['// A stalled save which crosses the deadline rolls back, even after its first fence.\n    await fence(context, id, session);', '// Experimental ablation: omit only the second save deadline check.']]);
modified('without_close_transaction', [['return transaction(async session => {\n    const room = await Room.findOneAndUpdate({ _id: id, status:', 'return (async session => {\n    const room = await Room.findOneAndUpdate({ _id: id, status:'], ['status: room.status, version: room.version, closedAt: date(room.closedAt) };\n  });\n}\nasync function snapshot', 'status: room.status, version: room.version, closedAt: date(room.closedAt) };\n  })(null);\n}\nasync function snapshot']]);
const sleep = ms => new Promise(resolve => setTimeout(resolve, ms));
let repl, m, claimsCounter = 0, hub, channel, problem, auth;
const summaries = [];
async function active(n = 2) {
  const claims = [], users = [];
  for (let i = 0; i < n; i++) {
    const serial = claimsCounter++;
    const user = await m.User.create({ username: 'research-' + serial, email: serial + '@research.example.test', googleSubject: 'research-' + serial, hubId: hub.id, membershipStatus: 'active', membershipVerified: true, verificationMethod: 'email', emailVerificationMethod: 'email', emailVerifiedAt: new Date(), membershipVersion: 1 });
    users.push(user); claims.push(auth.verifyToken(auth.generateToken(user)));
  }
  if (!problem) problem = (await study.problems(claims[0])).items[0];
  const created = await study.create(claims[0], { channelId: channel.id, problemId: problem._id, durationMinutes: 5, clientRoomId: randomUUID() });
  const id = created.room._id;
  for (let i = 1; i < n; i++) await study.join(claims[i], id, {});
  await study.start(claims[0], id, {});
  return { id, claims, users };
}
const input = source => ({ expectedRevision: 0, revision: 1, source, language: 'javascript' });
async function timed(fn) { const start = performance.now(); try { const value = await fn(); return { ok: true, ms: performance.now() - start, value }; } catch (e) { return { ok: false, ms: performance.now() - start, code: e.code, status: e.status, message: e.message }; } }
function stats(values) { const a = [...values].sort((a,b)=>a-b); return { n: a.length, mean: a.reduce((s,v)=>s+v,0)/a.length, p50: a[Math.ceil(a.length*.5)-1], p95: a[Math.ceil(a.length*.95)-1], min: a[0], max: a.at(-1) }; }
async function workload(roomCount, repeat, warmup = false) {
  const rooms = []; for (let i=0;i<roomCount;i++) rooms.push(await active(8));
  const start = performance.now();
  const observations = await Promise.all(rooms.flatMap((room, ri) => room.claims.map(async (claim, ui) => {
    const source = (ri + ':' + ui + ':').padEnd(1024, 'x');
    const result = await timed(() => study.save(claim, room.id, input(source)));
    const item = { scenario: 'concurrent_save', warmup, roomCount, repeat, roomIndex: ri, userIndex: ui, roomId: room.id, sourceHash: hash(source), ...result }; delete item.value;
    if (result.ok) { item.returnedRevision = result.value.ownSolution.revision; item.returnedHash = hash(result.value.ownSolution.source); }
    return item;
  })));
  const batchMs = performance.now()-start;
  observations.forEach(record);
  // Fixture-only accelerated expiry: the API never accepts client-supplied deadlines.
  const ids = rooms.map(r => r.id);
  await m.StudyRoom.updateMany({ _id: { $in: ids } }, [{ $set: { endAt: '$$NOW' } }]);
  const closingStart = performance.now();
  const closed = await Promise.all(rooms.map(room => timed(() => study.closeDue(room.id))));
  const closureBatchMs = performance.now()-closingStart;
  for (let i=0;i<rooms.length;i++) {
    const room=rooms[i], r=closed[i];
    const row = await m.StudyRoom.findById(room.id).lean();
    const solutions = await m.StudySolution.find({ roomId: room.id }).lean();
    record({ scenario: 'concurrent_close', roomCount, repeat, warmup, roomId: room.id, ok: r.ok, ms: r.ms, status: row.status, closeCount: row.closeCount, sealed: solutions.filter(x=>x.sealedAt).length, hashes: solutions.map(x=>({ userId: String(x.userId), revision:x.revision, sourceHash:x.sourceHash, computedHash:hash(x.source) })) });
  }
  summaries.push({ scenario: 'workload', warmup, roomCount, repeat, clients: roomCount*8, successes: observations.filter(x=>x.ok).length, failures: observations.filter(x=>!x.ok), latencyMs:stats(observations.filter(x=>x.ok).map(x=>x.ms)), batchMs, closureMs: stats(closed.map(x=>x.ms)), closureBatchMs });
  console.log('workload', roomCount, repeat, observations.filter(x=>x.ok).length + '/' + observations.length);
}
async function cas(name, repeat) {
  const room = await active();
  const results = await Promise.all(['tab-a', 'tab-b'].map(source=>timed(()=>variants[name].save(room.claims[0], room.id, input(source)))));
  const row = await m.StudySolution.findOne({ roomId: room.id, userId: room.users[0].id }).lean();
  const item = { scenario:'revision_race', variant:name, repeat, roomId:room.id, accepted:results.filter(x=>x.ok).length, results:results.map(({value,...x})=>({...x, returnedSource:value?.ownSolution.source})), finalRevision:row.revision, finalSource:row.source };
  record(item); summaries.push(item);
  assert.equal(item.accepted,name==='full'?1:2,'CAS scenario did not exercise expected accepted operations');
}
async function deadline(name, repeat) {
  const room = await active();
  await m.StudyRoom.updateOne({ _id:room.id }, [{ $set:{endAt:{$add:['$$NOW',500]}} }]);
  const original = m.StudySolution.updateOne;
  let injected = 0;
  m.StudySolution.updateOne = async function(...args) {
    const result = await original.apply(this,args);
    if (args[1]?.[0]?.$set?.source?.$literal === 'delayed-draft') { injected++; await sleep(650); }
    return result;
  };
  let result;
  try { result = await timed(()=>variants[name].save(room.claims[0],room.id,input('delayed-draft'))); }
  finally { m.StudySolution.updateOne = original; }
  await study.closeDue(room.id);
  const row = await m.StudySolution.findOne({roomId:room.id,userId:room.users[0].id}).lean();
  const state = await m.StudyRoom.findById(room.id).lean();
  const item = {scenario:'deadline_crossing',variant:name,repeat,roomId:room.id,injected,accepted:result.ok,code:result.code,ms:result.ms,finalRevision:row.revision,finalSource:row.source,sealedAt:row.sealedAt,deadline:state.endAt,closeCount:state.closeCount};
  record(item); summaries.push(item);
  assert.equal(injected,1,'Deadline injection was not exercised exactly once');
  if(name==='full') assert.equal(result.code,'STUDY_CLOSED');
  else assert.equal(result.ok,true);
}
async function closure(name,repeat) {
  const room = await active();
  await m.StudyRoom.updateOne({_id:room.id},{$set:{endAt:new Date(0)}});
  const original = m.StudySolution.prototype.save; let writes=0;
  m.StudySolution.prototype.save = async function(...args) {const result=await original.apply(this,args); if (++writes===1) throw new Error('research-injected-interruption'); return result;};
  let result;
  try {result=await timed(()=>variants[name].closeDue(room.id));} finally {m.StudySolution.prototype.save=original;}
  const before=await m.StudyRoom.findById(room.id).lean();
  const sealedBefore=await m.StudySolution.countDocuments({roomId:room.id,sealedAt:{$ne:null}});
  await variants[name].closeDue(room.id);
  const after=await m.StudyRoom.findById(room.id).lean();
  const sealedAfter=await m.StudySolution.countDocuments({roomId:room.id,sealedAt:{$ne:null}});
  const item={scenario:'closure_interruption',variant:name,repeat,roomId:room.id,injected:writes>0,error:result.message,statusAfterFailure:before.status,sealedAfterFailure:sealedBefore,statusAfterRetry:after.status,sealedAfterRetry:sealedAfter,closeCount:after.closeCount};
  record(item); summaries.push(item);
  assert.equal(result.message,'research-injected-interruption','Closure failure injection not reached');
}
(async()=>{
  try {
    repl=await MongoMemoryReplSet.create({binary:{version:'7.0.14'},replSet:{count:1}});
    const uri=repl.getUri(); assert.ok(['localhost','127.0.0.1'].includes(new URL(uri).hostname));
    await mongoose.connect(uri,{dbName:'collegehubs_research_'+randomUUID().replaceAll('-','')});
    write('mongodb-build.json',await mongoose.connection.db.command({buildInfo:1}));
    const names=['College','Hub','Channel','User','Problem','StudyRoom','StudySolution','PeerReview','NativeFact','AuraRuleSet'];
    m=Object.fromEntries(names.map(name=>[name,require(path.join(root,'services/core/models',name))]));
    for(const model of Object.values(m)){await model.createCollection();await model.createIndexes();}
    const college=await m.College.create({name:'Research synthetic fixture',slug:'research-fixture',status:'active',timezone:'Asia/Kolkata',domains:[{normalizedDomain:'research.example.test',verifiedAt:new Date(),evidenceRef:'synthetic'}]});
    hub=await require(path.join(root,'services/core/services/hubProvisioning')).ensureHubForCollege(college.id);
    channel=await m.Channel.findOne({hubId:hub.id}); auth=require(path.join(root,'services/core/config/auth'));
    await workload(1,0,true);
    // Rotate order between repeats to avoid always testing the largest batch last.
    for(let repeat=1;repeat<=3;repeat++) for(const count of [[1,4,16],[16,1,4],[4,16,1]][repeat-1]) await workload(count,repeat);
    for(let repeat=1;repeat<=10;repeat++){
      for(const name of repeat%2 ? ['full','without_revision_cas'] : ['without_revision_cas','full']) await cas(name,repeat);
      for(const name of repeat%2 ? ['full','without_final_fence'] : ['without_final_fence','full']) await deadline(name,repeat);
      for(const name of repeat%2 ? ['full','without_close_transaction'] : ['without_close_transaction','full']) await closure(name,repeat);
      console.log('ablation repeat',repeat);
    }
    write('summary.json',summaries); write('completion.json',{completedUtc:new Date().toISOString(),ok:true,observations:summaries.length});
    console.log('RESULTS',out);
  }catch(error){write('failure.json',{at:new Date().toISOString(),stack:error.stack});write('summary.json',summaries);console.error(error);process.exitCode=1;}
  finally{if(mongoose.connection.readyState===1)await mongoose.connection.dropDatabase();await mongoose.disconnect();await repl?.stop();}
})();
