// Execute from repository root: node research/collegehubs/v2/deadline-followup/timing.cjs
const fs=require('node:fs'),path=require('node:path'),os=require('node:os');
const {randomUUID,createHash}=require('node:crypto');
const {execFileSync}=require('node:child_process');
const {performance}=require('node:perf_hooks');
const {AsyncLocalStorage}=require('node:async_hooks');
const Module=require('node:module');
const mongoose=require('mongoose');
const {MongoMemoryReplSet}=require('mongodb-memory-server');
const root=path.resolve(__dirname,'../../../..');
const out=path.join(__dirname,'timing-runs',new Date().toISOString().replace(/[:.]/g,'-'));
fs.mkdirSync(out,{recursive:true});
const hash=x=>createHash('sha256').update(x).digest('hex');
const write=(n,x)=>fs.writeFileSync(path.join(out,n),JSON.stringify(x,null,2));
const rows=[],events=[],contexts=new AsyncLocalStorage();
let seed=20261208;
const random=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;};
const shuffle=a=>{a=[...a];for(let i=a.length-1;i>0;i--){const j=Math.floor(random()*(i+1));[a[i],a[j]]=[a[j],a[i]];}return a;};
const sleep=ms=>new Promise(r=>setTimeout(r,Math.max(0,ms)));
const flush=()=>{fs.writeFileSync(path.join(out,'observations.jsonl'),rows.map(x=>JSON.stringify(x)).join('\n')+'\n');fs.writeFileSync(path.join(out,'events.jsonl'),events.map(x=>JSON.stringify(x)).join('\n')+'\n');};
const git=(...args)=>{try{return execFileSync('git',args,{cwd:root,encoding:'utf8',stdio:['ignore','pipe','pipe']}).trim();}catch{return 'unavailable';}};
const servicePath=path.join(root,'services/core/services/studyService.js');
const original=fs.readFileSync(servicePath,'utf8');
let source=original;
function replace(before,after){if(!source.includes(before))throw new Error('Instrumentation anchor missing');source=source.replace(before,after);}
replace('async function fence(context, id, session) {','async function fence(context, id, session) {\n  globalThis.__boundaryHook("fence_enter", {roomId:id});');
replace("if (!row) fail(409, 'STUDY_CLOSED'",'globalThis.__boundaryHook("fence_result", {roomId:id, passed:!!row, deadline:row?.endAt});\n  if (!row) fail(409, \'STUDY_CLOSED\'');
replace('await transaction(async session => {\n    const current = await Solution.findOne(key).session(session);','await transaction(async session => {\n    globalThis.__boundaryHook("save_attempt", {roomId:id});\n    const current = await Solution.findOne(key).session(session);');
replace('await fence(context, id, session);\n  });\n  return snapshot(claims, id);\n}\nasync function submit','await fence(context, id, session);\n  });\n  globalThis.__boundaryHook("save_transaction_complete", {roomId:id});\n  return snapshot(claims, id);\n}\nasync function submit');
globalThis.__boundaryHook=(kind,detail)=>{const context=contexts.getStore();if(context)events.push({operationId:context.operationId,kind,monoMs:performance.now(),hostUtc:new Date().toISOString(),...detail});};
fs.writeFileSync(path.join(out,'studyService.original.js'),original);
fs.writeFileSync(path.join(out,'studyService.instrumented.js'),source);
fs.copyFileSync(__filename,path.join(out,'run.cjs'));
fs.copyFileSync(path.join(__dirname,'PROTOCOL.md'),path.join(out,'PROTOCOL.md'));
const manifest={};for(const rel of ['package.json','package-lock.json','services/core/services/studyService.js','services/core/services/nativeFactService.js','services/core/models/StudyRoom.js','services/core/models/StudySolution.js'])manifest[rel]=hash(fs.readFileSync(path.join(root,rel)));
write('environment.json',{startedUtc:new Date().toISOString(),command:'node research/collegehubs/v2/deadline-followup/timing.cjs',node:process.version,mongoose:require('mongoose/package.json').version,platform:os.platform(),release:os.release(),cpu:os.cpus()[0].model,logicalCpus:os.cpus().length,memory:os.totalmem(),gitHead:git('rev-parse','HEAD'),gitStatus:git('status','--short'),sourceHashes:manifest,harnessSha256:hash(fs.readFileSync(__filename)),instrumentedSha256:hash(source),protocolSha256:hash(fs.readFileSync(path.join(__dirname,'PROTOCOL.md'))),seed:20261208});
process.env.JWT_SECRET='boundary-disposable-fixture-secret';process.env.ENABLE_MODULES='';mongoose.set('autoCreate',false).set('autoIndex',false);
const mod=new Module(servicePath,module);mod.filename=servicePath;mod.paths=Module._nodeModulePaths(path.dirname(servicePath));mod._compile(source,servicePath);const study=mod.exports;
let repl,m,hub,channel,auth,problem,serial=0;
async function active(label){
 const users=[],claims=[];for(let i=0;i<8;i++){const n=serial++;const u=await m.User.create({username:'boundary-'+n,email:n+'@boundary.example.test',googleSubject:'boundary-'+n,hubId:hub.id,membershipStatus:'active',membershipVerified:true,verificationMethod:'email',emailVerificationMethod:'email',emailVerifiedAt:new Date(),membershipVersion:1});users.push(u);claims.push(auth.verifyToken(auth.generateToken(u)));}
 if(!problem)problem=(await study.problems(claims[0])).items[0];
 const room=(await study.create(claims[0],{channelId:channel.id,problemId:problem._id,durationMinutes:5,clientRoomId:randomUUID()})).room;
 for(let i=1;i<8;i++)await study.join(claims[i],room._id,{});
 const started=(await study.start(claims[0],room._id,{})).room;
 rows.push({kind:'room',label,roomId:room._id,startAt:started.startAt,deadline:started.endAt,participants:users.map(x=>x.id)});
 return {id:room._id,label,users,claims,deadline:started.endAt,last:users.map(()=>null),revision:users.map(()=>0)};
}
function payload(room,user,revision,bytes){return (room.label+':'+user+':'+revision+':').padEnd(bytes,'x').slice(0,bytes);}
async function save(room,user,bytes,extra={}){
 const revision=room.revision[user]+1;
 const body={expectedRevision:room.revision[user],revision,source:payload(room,user,revision,bytes),language:'javascript'};
 return request(room,user,body,{kind:'save',payloadBytes:bytes,...extra});
}
async function request(room,user,body,extra){
 const operationId=randomUUID(),start=performance.now(),wall=Date.now();
 const item={operationId,roomId:room.id,userId:room.users[user].id,userIndex:user,label:room.label,...extra,inputRevision:body.revision,expectedRevision:body.expectedRevision,inputHash:hash(body.source),invokedMonoMs:start,invokedUtc:new Date(wall).toISOString(),deadline:room.deadline};
 const context={operationId};events.push({operationId,kind:'invoke',monoMs:start});
 await contexts.run(context,async()=>{try{const result=await study.save(room.claims[user],room.id,body);item.ok=true;item.returnedRevision=result.ownSolution.revision;item.returnedHash=hash(result.ownSolution.source);item.returnedSavedAt=result.ownSolution.savedAt;item.exactAcknowledgement=item.returnedRevision===body.revision&&item.returnedHash===item.inputHash;
 if(item.exactAcknowledgement&&extra.kind!=='replay'){room.last[user]=body;room.revision[user]=body.revision;}
 }catch(e){item.ok=false;item.code=e.code;item.status=e.status;item.message=e.message;}});
 item.durationMs=performance.now()-start;item.completedMonoMs=performance.now();events.push({operationId,kind:'response',monoMs:item.completedMonoMs,ok:item.ok,code:item.code});rows.push(item);return item;
}
async function dbClock(){const before=performance.now();const {localTime}=await mongoose.connection.db.command({hello:1});const after=performance.now();return {dbMs:new Date(localTime).getTime(),midpointMonoMs:(before+after)/2,rttMs:after-before};}
async function waitUntil(targetMono){while(performance.now()<targetMono)await sleep(Math.min(1000,targetMono-performance.now()));}
async function deadlineFor(room,leadMs){await m.StudyRoom.updateOne({_id:room.id},[{$set:{endAt:{$add:['$$NOW',leadMs]}}}]);room.deadline=(await m.StudyRoom.findById(room.id).lean()).endAt.toISOString();rows.push({kind:'fixture_deadline',roomId:room.id,deadline:room.deadline,leadMs});}
async function near(room,offsets,bytes,phase){
 const clock=await dbClock();const deadline=Date.parse(room.deadline);const order=shuffle([...Array(8).keys()]);
 rows.push({kind:'schedule',roomId:room.id,phase,clock,deadline:room.deadline,order,offsets});
 await Promise.all(order.map(async(user,rank)=>{const target=clock.midpointMonoMs+(deadline-clock.dbMs)+offsets[user];await waitUntil(target);const actual=performance.now();return save(room,user,bytes,{phase,launchRank:rank,plannedOffsetMs:offsets[user],estimatedDispatchOffsetMs:actual-clock.midpointMonoMs+clock.dbMs-deadline,clockSampleRttMs:clock.rttMs});}));
}
async function verify(room,phase){
 await study.closeDue(room.id);const state=await m.StudyRoom.findById(room.id).lean();const solutions=await m.StudySolution.find({roomId:room.id}).lean();
 rows.push({kind:'verification',roomId:room.id,label:room.label,phase,status:state.status,closeCount:state.closeCount,startAt:state.startAt,deadline:state.endAt,closedAt:state.closedAt,sealedCount:solutions.filter(x=>x.sealedAt).length,solutions:solutions.map(s=>{const i=room.users.findIndex(u=>u.id===String(s.userId));const last=room.last[i];return {userId:String(s.userId),userIndex:i,revision:s.revision,sourceHash:hash(s.source),storedHash:s.sourceHash,sealedAt:s.sealedAt,lastAcknowledgedRevision:last?.revision??0,lastAcknowledgedHash:hash(last?.source??''),matchesLastAcknowledgement:s.revision===(last?.revision??0)&&hash(s.source)===hash(last?.source??'')};})});
 for(const user of shuffle([...Array(8).keys()]))if(room.last[user])await request(room,user,room.last[user],{kind:'replay',phase:phase+'_after_close'});
 flush();
}
async function editing(){for(let repeat=1;repeat<=3;repeat++)for(const count of repeat%2?[1,4]:[4,1]){
 const rooms=[];for(let i=0;i<count;i++)rooms.push(await active('editing-'+repeat+'-'+count+'-'+i));
 for(let round=1;round<=5;round++){const bytes=[128,1024,8192][(round+repeat-2)%3];const tasks=shuffle(rooms.flatMap(room=>Array.from({length:8},(_,user)=>({room,user}))));await Promise.all(tasks.map(({room,user},rank)=>save(room,user,bytes,{phase:'editing',repeat,roomCount:count,round,launchRank:rank})));flush();await sleep(1100);}
 for(const room of rooms){await deadlineFor(room,0);await verify(room,'editing');}console.log('editing complete',repeat,count);
 }}
async function offsets(){for(let repeat=1;repeat<=3;repeat++)for(const offset of shuffle([-2000,-1000,-500,-250,-100,100])){
 const room=await active('offset-'+repeat+'-'+offset);await Promise.all(room.users.map((_,i)=>save(room,i,128,{phase:'offset_initial',repeat})));await sleep(1100);
 await deadlineFor(room,3000);await near(room,Array(8).fill(offset),[128,1024,8192][repeat-1],'offset_final');const clock=await dbClock();await waitUntil(clock.midpointMonoMs+Date.parse(room.deadline)-clock.dbMs+50);await verify(room,'offset');console.log('offset complete',repeat,offset);
 }}
async function natural(){
 const room=await active('natural-five-minute');console.log('natural room started',room.deadline);
 await Promise.all(room.users.map((_,i)=>save(room,i,128,{phase:'natural_initial'})));flush();
 const mid=await dbClock();const middleTarget=mid.midpointMonoMs+Date.parse(room.deadline)-mid.dbMs-150000;
 while(performance.now()<middleTarget){await sleep(Math.min(30000,middleTarget-performance.now()));console.log('natural waiting midpoint',Math.round((middleTarget-performance.now())/1000));}
 await Promise.all(shuffle([...Array(8).keys()]).map((i,rank)=>save(room,i,1024,{phase:'natural_middle',launchRank:rank})));flush();
 // Assign offsets to user identities using the seeded permutation, independent of invocation order.
 const assigned=shuffle([-2000,-1000,-500,-250,-100,0,100,250]);
 await near(room,assigned,8192,'natural_final');const clock=await dbClock();await waitUntil(clock.midpointMonoMs+Date.parse(room.deadline)-clock.dbMs+400);await verify(room,'natural');console.log('natural complete');
}
(async()=>{try{
 repl=await MongoMemoryReplSet.create({binary:{version:'7.0.14'},replSet:{count:1}});await mongoose.connect(repl.getUri(),{monitorCommands:true,dbName:'boundary_'+randomUUID().replaceAll('-','')});const commitRequests=new Map(),client=mongoose.connection.getClient();
 client.on('commandStarted',e=>{if(e.commandName!=='commitTransaction')return;const context=contexts.getStore();if(!context)return;commitRequests.set(e.requestId,context.operationId);events.push({operationId:context.operationId,kind:'commit_command_started',requestId:e.requestId,monoMs:performance.now()});});
 for(const [name,kind] of [['commandSucceeded','commit_command_succeeded'],['commandFailed','commit_command_failed']])client.on(name,e=>{if(e.commandName!=='commitTransaction')return;const operationId=commitRequests.get(e.requestId);if(!operationId)return;events.push({operationId,kind,requestId:e.requestId,monoMs:performance.now(),durationMs:e.duration});commitRequests.delete(e.requestId);});
 write('mongodb-build.json',await mongoose.connection.db.command({buildInfo:1}));
 const names=['College','Hub','Channel','User','Problem','StudyRoom','StudySolution','PeerReview','NativeFact','AuraRuleSet'];m=Object.fromEntries(names.map(n=>[n,require(path.join(root,'services/core/models',n))]));for(const model of Object.values(m)){await model.createCollection();await model.createIndexes();}
 const college=await m.College.create({name:'Boundary synthetic fixture',slug:'boundary-fixture',status:'active',timezone:'Asia/Kolkata',domains:[{normalizedDomain:'boundary.example.test',verifiedAt:new Date(),evidenceRef:'synthetic'}]});hub=await require(path.join(root,'services/core/services/hubProvisioning')).ensureHubForCollege(college.id);channel=await m.Channel.findOne({hubId:hub.id});auth=require(path.join(root,'services/core/config/auth'));
 await offsets();flush();write('completion.json',{completedUtc:new Date().toISOString(),ok:true,rows:rows.length,events:events.length});console.log('RESULTS',out);
 }catch(e){flush();write('failure.json',{at:new Date().toISOString(),stack:e.stack});console.error(e);process.exitCode=1;}
 finally{if(mongoose.connection.readyState===1)await mongoose.connection.dropDatabase();await mongoose.disconnect();await repl?.stop();delete globalThis.__boundaryHook;}
})();
