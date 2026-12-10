const fs=require('node:fs'),path=require('node:path'),Module=require('node:module');
const {AsyncLocalStorage}=require('node:async_hooks');
const {performance}=require('node:perf_hooks');
const {randomUUID}=require('node:crypto');
const {generate,root,servicePath,hash,verifyLock}=require('./variant.cjs');
const [arm,directory]=process.argv.slice(2),out=path.resolve(directory);
fs.mkdirSync(out,{recursive:false});
const write=(n,x)=>fs.writeFileSync(path.join(out,n),JSON.stringify(x,null,2)+'\n');
const sleep=ms=>new Promise(r=>setTimeout(r,Math.max(0,ms)));
const als=new AsyncLocalStorage(),events=[],trials=[];
let currentTrial=null,callback=null;
const event=(kind,details={})=>events.push({trialId:currentTrial,operation:als.getStore()?.operation,kind,monoMs:performance.now(),...details});
globalThis.__raceHook=async(kind,detail={})=>{event(kind,detail);if(callback)await callback(kind,detail,als.getStore()?.operation);};
let source=generate(arm).source;
function change(a,b){if(source.split(a).length!==2)throw new Error('Nonunique hook anchor '+a.slice(0,70));source=source.replace(a,b);}
change('    const current = await Solution.findOne(key).session(session);\n    if (identical(current)) return;', '    await globalThis.__raceHook("save_attempt");\n    const current = await Solution.findOne(key).session(session);\n    await globalThis.__raceHook("save_read");\n    if (identical(current)) return;');
change('    await fence(context, id, session);\n    await Solution.updateOne({ ...key, revision: input.expectedRevision', '    await fence(context, id, session);\n    await globalThis.__raceHook("save_first");\n    await Solution.updateOne({ ...key, revision: input.expectedRevision');
change('    // A stalled save which crosses the deadline rolls back, even after its first fence.\n    await fence(context, id, session);\n  });\n  return snapshot(claims, id);', '    await globalThis.__raceHook("save_updated");\n    // A stalled save which crosses the deadline rolls back, even after its first fence.\n    await fence(context, id, session);\n    await globalThis.__raceHook("save_final");\n  });\n  await globalThis.__raceHook("save_committed", {userId:context.userId,revision:input.revision,sourceHash:createHash("sha256").update(input.source).digest("hex")});\n  return snapshot(claims, id);');
change('    const current = await Solution.findOne(key).session(session);\n    if (current.revision !== input.draftRevision)', '    const current = await Solution.findOne(key).session(session);\n    await globalThis.__raceHook("submit_read");\n    if (current.revision !== input.draftRevision)');
change('    const room = await Room.findOneAndUpdate({ _id: id, status:', '    await globalThis.__raceHook("close_attempt");\n    const room = await Room.findOneAndUpdate({ _id: id, status:');
change('    if (!room) return null;\n    const solutions', '    if (!room) return null;\n    await globalThis.__raceHook("close_room");\n    const solutions');
change('      await solution.save({ session });\n    }', '      await solution.save({ session });\n      await globalThis.__raceHook("close_solution", {userId:String(solution.userId)});\n    }');
fs.writeFileSync(path.join(out,'studyService.instrumented.js'),source);
fs.writeFileSync(path.join(out,'studyService.variant.js'),generate(arm).source);
process.env.JWT_SECRET='synthetic-coordination-race-only';process.env.ENABLE_MODULES='';
const mongoose=require('mongoose'),{MongoMemoryReplSet}=require('mongodb-memory-server');
mongoose.set('autoCreate',false).set('autoIndex',false);
const mod=new Module(servicePath,module);mod.filename=servicePath;mod.paths=Module._nodeModulePaths(path.dirname(servicePath));mod._compile(source,servicePath);const study=mod.exports;
let repl,observer,m,hub,channel,problem,auth,serial=0;
function gate(){let hit,release;const reached=new Promise(r=>hit=r),held=new Promise(r=>release=r);let used=false;return {reached,release,async enter(){if(used)return;used=true;hit();await held;}};}
async function wait(p,ms=5000){let timer;try{return await Promise.race([p,new Promise((_,reject)=>timer=setTimeout(()=>reject(new Error('Barrier timeout')),ms))]);}finally{clearTimeout(timer);}}
async function capture(operation,fn){return als.run({operation},async()=>{event('invoked');try{const value=await fn();const own=value?.ownSolution;const result={ok:true,...(own?{revision:own.revision,sourceHash:hash(own.source),submitted:!!own.submittedAt}:{} )};event('returned',result);return result;}catch(e){const result={ok:false,code:e.code||null,status:e.status||null,message:e.message};event('returned',result);return result;}});}
async function observe(id){const session=await observer.startSession();try{session.startTransaction({readConcern:{level:'snapshot'}});const room=await observer.db.collection('studyrooms').findOne({_id:new mongoose.Types.ObjectId(id)},{session});const solutions=await observer.db.collection('studysolutions').find({roomId:new mongoose.Types.ObjectId(id)},{session}).toArray();await session.commitTransaction();return {status:room.status,closeCount:room.closeCount,solutions:solutions.map(s=>({userId:String(s.userId),revision:s.revision,hash:hash(s.source),storedHash:s.sourceHash,sealed:!!s.sealedAt,submitted:!!s.submittedAt}))};}finally{await session.endSession();}}
async function fixture(){const users=[],claims=[];for(let i=0;i<8;i++){const n=serial++;const u=await m.User.create({username:'race-'+n,email:n+'@race.example.test',googleSubject:'race-'+n,hubId:hub.id,membershipStatus:'active',membershipVerified:true,verificationMethod:'email',emailVerificationMethod:'email',emailVerifiedAt:new Date(),membershipVersion:1});users.push(u);claims.push(auth.verifyToken(auth.generateToken(u)));}if(!problem)problem=(await study.problems(claims[0])).items[0];const {room}=await study.create(claims[0],{channelId:channel.id,problemId:problem._id,durationMinutes:5,clientRoomId:randomUUID()});for(let i=1;i<8;i++)await study.join(claims[i],room._id,{});await study.start(claims[0],room._id,{});const initial=[];for(let i=0;i<8;i++){const body={expectedRevision:0,revision:1,source:'initial-'+room._id+'-'+i,language:'javascript'};const r=await study.save(claims[i],room._id,body);if(r.ownSolution.source!==body.source||r.ownSolution.revision!==1)throw new Error('Initial acknowledgement mismatch');initial.push({userId:users[i].id,revision:1,hash:hash(body.source)});}await sleep(1050);return {id:room._id,users,claims,initial};}
async function deadline(id,ms){await m.StudyRoom.updateOne({_id:id},[{$set:{endAt:{$add:['$$NOW',ms]}}}]);const d=(await m.StudyRoom.findById(id).lean()).endAt;event('fixture_deadline',{roomId:id,endAt:d});return d;}
async function afterDeadline(d){const now=(await mongoose.connection.db.command({hello:1})).localTime;await sleep(new Date(d)-new Date(now)+30);}
async function trial(scenario,repeat){currentTrial=`${arm}-${scenario}-${repeat}`;callback=null;const f=await fixture();const r={trialId:currentTrial,arm,scenario,repeat,roomId:f.id,initial:f.initial,outcomes:{},snapshots:[],scheduleReached:true};
 const body=(tag,rev=2)=>({expectedRevision:rev-1,revision:rev,source:tag+'-'+f.id,language:'javascript'});
 const save=(op,i,b)=>capture(op,()=>study.save(f.claims[i],f.id,b));
 const close=op=>capture(op,()=>study.closeDue(f.id));
 const pending=[];let stop=false;const poll=(async()=>{while(!stop){r.snapshots.push(await observe(f.id));await sleep(25);}})();
 const gates=[];const makeGate=()=>{const g=gate();gates.push(g);return g;};
 try{
  if(scenario==='C1'||scenario==='C7'){
   const a=makeGate(),b=makeGate();callback=async(k,d,op)=>{if(op==='a'&&k==='save_read')await a.enter();if(op==='b'&&k===(scenario==='C1'?'save_read':'submit_read'))await b.enter();};
   const pa=save('a',0,body('a')),pb=scenario==='C1'?save('b',0,body('b')):capture('b',()=>study.submit(f.claims[0],f.id,{draftRevision:1}));pending.push(pa,pb);
   await wait(Promise.all([a.reached,b.reached]));a.release();b.release();[r.outcomes.a,r.outcomes.b]=await Promise.all([pa,pb]);
  }else if(['C2','C3','C4'].includes(scenario)){
   const g=makeGate(),started=makeGate();const pos={C2:'save_first',C3:'save_updated',C4:'save_final'}[scenario];
   callback=async(k,d,op)=>{if(op==='saving'&&k===pos)await g.enter();if(op==='closing'&&k==='close_attempt'){started.release();await started.enter();}};
   const d=await deadline(f.id,600),saving=save('saving',0,body('racing'));pending.push(saving);await wait(g.reached);await afterDeadline(d);
   let finished=false;const closing=close('closing').then(x=>{finished=true;return x;});pending.push(closing);await wait(started.reached);
   if(scenario==='C2'){await Promise.race([closing,sleep(5000)]);r.closeFinishedWhileSaveHeld=finished;r.scheduleReached=finished;r.scheduleNote=finished?'Closure completed before held save resumed':'Closure did not complete within 5-second barrier window; blocked ordering retained';}
   else await sleep(50);
   g.release();[r.outcomes.saving,r.outcomes.closing]=await Promise.all([saving,closing]);
  }else if(scenario==='C5'){
   const held=makeGate(),saveStarted=makeGate(),readStarted=makeGate();
   callback=async(k,d,op)=>{if(op==='closing'&&k==='close_room')await held.enter();if(op==='saving'&&k==='save_attempt'){saveStarted.release();await saveStarted.enter();}if(op==='reading'&&k==='close_attempt'){readStarted.release();await readStarted.enter();}};
   await deadline(f.id,-1);const closing=close('closing');pending.push(closing);await wait(held.reached);
   const saving=save('saving',0,body('after-close-start')),reading=capture('reading',()=>study.submissions(f.claims[1],f.id));pending.push(saving,reading);
   await wait(Promise.all([saveStarted.reached,readStarted.reached]));r.duringHeldClose=await observe(f.id);held.release();[r.outcomes.closing,r.outcomes.saving,r.outcomes.reading]=await Promise.all([closing,saving,reading]);
  }else if(scenario==='C6'){
   let fired=false;callback=async(k,d,op)=>{if(op==='broken-close'&&k==='close_solution'&&!fired){fired=true;throw new Error('controlled closure interruption');}};
   await deadline(f.id,-1);r.outcomes.interrupted=await close('broken-close');r.afterRollback=await observe(f.id);r.injectionFired=fired;callback=null;r.outcomes.recovery=await close('retry-close');
  }else if(scenario==='C8'){
   // A real HTTP response is dropped after the service completed the committed save.
   const http=require('node:http');const lost=body('lost'),older=body('older'),newer=body('newer',3);let upstream=null;
   const server=http.createServer(async(req,res)=>{upstream=await save('lost-http-save',0,lost);if(!upstream.ok){res.writeHead(500);res.end();}else res.destroy();});
   await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
   try{try{await fetch(`http://127.0.0.1:${server.address().port}/save`,{method:'POST',signal:AbortSignal.timeout(5000)});r.transportRejected=false;}catch(e){r.transportRejected=true;r.transportError=e.name;}}
   finally{await new Promise(resolve=>server.close(resolve));}
   r.outcomes.suppressedCommit=upstream;r.outcomes.older=await save('older-save',1,older);r.outcomes.newer=await save('newer-save',1,newer);
   await deadline(f.id,-1);r.outcomes.closing=await close('closing');r.outcomes.latestReplay=await save('latest-replay',0,lost);r.outcomes.supersededReplay=await save('superseded-replay',1,older);
  }
 }catch(e){r.harnessError={message:e.message,stack:e.stack};r.scheduleReached=false;}
 finally{for(const g of gates)g.release();callback=null;await Promise.allSettled(pending);stop=true;await poll;}
 await deadline(f.id,-1);r.outcomes.finalClose=await close('final-close');r.final=await observe(f.id);
 r.commits=events.filter(e=>e.trialId===currentTrial&&e.kind==='save_committed');trials.push(r);write('trials.json',trials);write('events.json',events);
 console.log(currentTrial,r.harnessError?'HARNESS ERROR':r.scheduleReached?'schedule reached':'blocked schedule',JSON.stringify(Object.fromEntries(Object.entries(r.outcomes).map(([k,v])=>[k,v?.ok?'ok':v?.code||v?.message]))));
 if(r.harnessError)throw new Error('Stopping after incomplete trial: '+r.harnessError.message);
 currentTrial=null;
}
(async()=>{try{
 repl=await MongoMemoryReplSet.create({binary:{version:'7.0.14'},replSet:{count:1}});const uri=repl.getUri(),dbName='coordination_races_'+randomUUID().replaceAll('-','');await mongoose.connect(uri,{dbName,monitorCommands:true});observer=await mongoose.createConnection(uri,{dbName}).asPromise();
 mongoose.connection.getClient().on('commandStarted',e=>{if(currentTrial)event('command_started',{name:e.commandName,requestId:e.requestId,collection:typeof e.command[e.commandName]==='string'?e.command[e.commandName]:null});});
 mongoose.connection.getClient().on('commandSucceeded',e=>{if(currentTrial)event('command_succeeded',{name:e.commandName,requestId:e.requestId});});
 mongoose.connection.getClient().on('commandFailed',e=>{if(currentTrial)event('command_failed',{name:e.commandName,requestId:e.requestId,code:e.failure?.code});});
 const names=['College','Hub','Channel','User','Problem','StudyRoom','StudySolution','PeerReview','NativeFact','AuraRuleSet'];m=Object.fromEntries(names.map(n=>[n,require(path.join(root,'services/core/models',n))]));for(const model of Object.values(m)){await model.createCollection();await model.createIndexes();}
 const college=await m.College.create({name:'Race fixture',slug:'race-fixture',status:'active',timezone:'Asia/Kolkata',domains:[{normalizedDomain:'race.example.test',verifiedAt:new Date(),evidenceRef:'synthetic'}]});hub=await require(path.join(root,'services/core/services/hubProvisioning')).ensureHubForCollege(college.id);channel=await m.Channel.findOne({hubId:hub.id});auth=require(path.join(root,'services/core/config/auth'));
 write('environment.json',{arm,node:process.version,mongoose:mongoose.version,variantHash:hash(generate(arm).source),instrumentedHash:hash(source),database:await mongoose.connection.db.command({buildInfo:1}),parameters:await mongoose.connection.db.admin().command({getParameter:1,transactionLifetimeLimitSeconds:1,featureCompatibilityVersion:1})});
 for(let repeat=1;repeat<=3;repeat++)for(const scenario of ['C1','C2','C3','C4','C5','C6','C7','C8']){const watchdog=setTimeout(()=>{write('watchdog.json',{trialId:currentTrial,limitMs:90000});write('events.json',events);process.exit(2);},90000);try{await trial(scenario,repeat);}finally{clearTimeout(watchdog);}}
 verifyLock();write('completion.json',{completed:true,trials:trials.length});
 }catch(e){write('failure.json',{message:e.message,stack:e.stack});process.exitCode=1;}
 finally{write('trials.json',trials);write('events.json',events);await observer?.close();if(mongoose.connection.readyState===1)await mongoose.connection.dropDatabase();await mongoose.disconnect();await repl?.stop();delete globalThis.__raceHook;}
})();
