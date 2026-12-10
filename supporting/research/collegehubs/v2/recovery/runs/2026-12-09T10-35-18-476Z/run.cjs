// Execute from repository root; exclusively synthetic local fixture.
const fs = require('node:fs'), path = require('node:path'), os = require('node:os'), http = require('node:http');
const { spawn, execFileSync } = require('node:child_process');
const { once } = require('node:events');
const { createHash, randomUUID } = require('node:crypto');
const { performance } = require('node:perf_hooks');
const mongoose = require('mongoose');
const { MongoMemoryReplSet } = require('mongodb-memory-server');
const { io } = require('socket.io-client');
const root = path.resolve(__dirname, '../../../..');
const out = path.join(__dirname, 'runs', new Date().toISOString().replace(/[:.]/g, '-'));
fs.mkdirSync(out, { recursive: true });
const sha = data => createHash('sha256').update(data).digest('hex');
const record = data => fs.appendFileSync(path.join(out, 'observations.jsonl'), JSON.stringify({ observedUtc: new Date().toISOString(), ...data }) + '\n');
const write = (name, data) => fs.writeFileSync(path.join(out, name), JSON.stringify(data, null, 2));
const git = (...args) => { try { return execFileSync('git', args, { cwd: root, encoding: 'utf8', stdio: ['ignore','pipe','pipe'] }).trim(); } catch { return null; } };
const sleep = ms => new Promise(resolve => setTimeout(resolve, ms));
const sources = ['services/core/app.js','services/core/services/studyService.js','services/core/services/studyDeadlineService.js','services/core/services/studyFactService.js','services/core/services/nativeFactService.js','services/core/services/messageService.js','services/core/services/coreSessionService.js','services/core/services/hubAccess.js','services/core/services/membershipPolicy.js','services/core/realtime/index.js','services/core/realtime/studyHandlers.js','services/core/routes/studyRoutes.js','services/core/middleware/auth.js','services/core/config/auth.js','services/core/models/StudyRoom.js','services/core/models/StudySolution.js','services/core/models/AuthSession.js','package-lock.json'];
const hashes = {};
for (const rel of sources) { const bytes = fs.readFileSync(path.join(root, rel)); hashes[rel] = sha(bytes); const dest=path.join(out,'source',rel); fs.mkdirSync(path.dirname(dest),{recursive:true});fs.writeFileSync(dest,bytes); }
for (const name of ['run.cjs','server.cjs','PROTOCOL.md']) fs.copyFileSync(path.join(__dirname,name),path.join(out,name));
write('environment.json',{startedUtc:new Date().toISOString(),node:process.version,platform:process.platform,release:os.release(),cpu:os.cpus()[0].model,logicalCpus:os.cpus().length,totalMemoryBytes:os.totalmem(),gitHead:git('rev-parse','HEAD'),gitStatus:git('status','--short'),hashes,harnessSha256:sha(fs.readFileSync(__filename)),protocolSha256:sha(fs.readFileSync(path.join(__dirname,'PROTOCOL.md'))),mongodb:'7.0.14',mongoose:require('mongoose/package.json').version,command:'node research/collegehubs/v2/recovery/run.cjs',sourceComposition:'createApp + attachRealtime + studyDeadlineService.start; unrelated Core workers omitted'});
process.env.JWT_SECRET = 'research-recovery-only-disposable-secret';
process.env.ALLOWED_ORIGINS = 'http://localhost:5173';
process.env.CORE_SESSION_ENABLED = 'false';
process.env.ENABLE_MODULES = '';
process.env.NODE_ENV = 'test';
mongoose.set('autoCreate',false).set('autoIndex',false);
const study = require(path.join(root,'services/core/services/studyService'));
const auth = require(path.join(root,'services/core/config/auth'));
let repl, mongoUri, dbName, models, hub, foreignHub, channel, problem, seq=0, child, base, allSockets=[];
const conclusions=[];
function check(label, passed, details={}) { passed=Boolean(passed); conclusions.push({label,passed,...details});record({scenario:'check',label,passed,...details}); }
async function launch() {
  if(child) throw Error('Server already running');
  const start=performance.now();
  child=spawn(process.execPath,[path.join(__dirname,'server.cjs')],{cwd:root,windowsHide:true,env:{...process.env,RESEARCH_MONGO_URI:mongoUri,RESEARCH_DB:dbName},stdio:['ignore','pipe','pipe','ipc']});
  child.stdout.on('data',()=>{});child.stderr.on('data',data=>fs.appendFileSync(path.join(out,'server-stderr.txt'),data));
  let timer;
  const msg=await Promise.race([once(child,'message').then(([x])=>x),once(child,'exit').then(([code])=>{throw Error('Child exited before ready: '+code);}),new Promise((_,reject)=>{timer=setTimeout(()=>reject(Error('Child startup timeout')),60000);})]).catch(async error=>{
    let diagnosticTimer;
    await Promise.race([(async()=>{
      try{const status=await mongoose.connection.db.admin().command({serverStatus:1});record({scenario:'startup_timeout_database',transactions:status.transactions,connections:status.connections});}catch(e){record({scenario:'startup_timeout_database_error',name:e.name,message:e.message});}
      try{const ops=await mongoose.connection.db.admin().command({currentOp:1,$all:true});record({scenario:'startup_timeout_operations',operations:ops.inprog.map(op=>({opid:op.opid,op:op.op,ns:op.ns,active:op.active,secsRunning:op.secs_running,waitingForLock:op.waitingForLock,locks:op.locks,transaction:op.transaction,commandName:op.command?Object.keys(op.command)[0]:null,transactionNumber:op.command?.txnNumber}))});}catch(e){record({scenario:'startup_timeout_operations_error',name:e.name,message:e.message});}
    })(),new Promise(resolve=>{diagnosticTimer=setTimeout(resolve,3000);})]).finally(()=>clearTimeout(diagnosticTimer));
    throw error;
  }).finally(()=>clearTimeout(timer));
  if(!msg.ready)throw Error('Child startup failed: '+JSON.stringify(msg));
  base='http://127.0.0.1:'+msg.port;
  return {...msg,startupMs:performance.now()-start};
}
async function kill(force=false) {
  for(const socket of allSockets)socket.close();allSockets=[];
  if(child && child.exitCode===null){const done=once(child,'exit');if(force)child.kill('SIGKILL');else child.send('stop');await done;}child=null;base=null;
}
async function user(targetHub=hub) {
  const n=seq++;
  const row=await models.User.create({username:'recovery-'+n,email:n+'@recovery.example.test',googleSubject:'synthetic-recovery-'+n,hubId:targetHub.id,membershipStatus:'active',membershipVerified:true,verificationMethod:'email',emailVerificationMethod:'email',emailVerifiedAt:new Date(),membershipVersion:1});
  const token=auth.generateToken(row);return{row,token,claims:auth.verifyToken(token)};
}
async function room(state='active') {
  const owner=await user(),peer=await user();
  const created=await study.create(owner.claims,{channelId:channel.id,problemId:problem._id,durationMinutes:5,clientRoomId:randomUUID()});
  await study.join(peer.claims,created.room._id,{});
  if(state!=='waiting')await study.start(owner.claims,created.room._id,{});
  return{id:created.room._id,owner,peer};
}
async function request(url,identity,method='GET',body) {
  const start=performance.now();
  try {const response=await fetch(url,{method,headers:{'content-type':'application/json',authorization:'Bearer '+identity.token,origin:process.env.ALLOWED_ORIGINS},body:body===undefined?undefined:JSON.stringify(body),signal:AbortSignal.timeout(10000)});const data=await response.json();return{status:response.status,data,ms:performance.now()-start};}
  catch(error){return{transportError:error.name,message:error.message,ms:performance.now()-start};}
}
const draft=(source,revision=1)=>({expectedRevision:revision-1,revision,source,language:'javascript'});
async function connect(identity) {
  const socket=io(base+'/core',{transports:['websocket'],reconnection:false,auth:{token:identity.token},extraHeaders:{Origin:process.env.ALLOWED_ORIGINS}});
  allSockets.push(socket);let timer;
  const result=await Promise.race([once(socket,'connect').then(()=>({socket,ok:true})),once(socket,'connect_error').then(([error])=>({socket,ok:false,error:error.message,data:error.data})),new Promise(resolve=>{timer=setTimeout(()=>resolve({socket,ok:false,error:'connect-timeout'}),5000);})]).finally(()=>clearTimeout(timer));
  return result;
}
async function ack(socket,event,payload){try{return await socket.timeout(5000).emitWithAck(event,payload);}catch(e){return{transportError:e.message};}}
async function dbNow(){return(await mongoose.connection.db.command({hello:1})).localTime;}
async function waitReview(ids,timeout=30000){
  const started=performance.now(),firstObserved={};let rows;
  do{
    const before=await dbNow();rows=await models.StudyRoom.find({_id:{$in:ids}}).lean();const after=await dbNow();
    for(const row of rows)if(row.status==='review'&&!firstObserved[String(row._id)])firstObserved[String(row._id)]={readBracketStart:before,readBracketEnd:after};
    if(rows.length===ids.length&&rows.every(x=>x.status==='review'))return{rows,firstObserved,waitMs:performance.now()-started};
    await sleep(25);
  }while(performance.now()-started<timeout);
  return{rows,firstObserved,waitMs:performance.now()-started,timedOut:true};
}
async function expire(id){await models.StudyRoom.updateOne({_id:id},[{$set:{endAt:'$$NOW'}}]);return waitReview([id]);}
async function fixtureBacklog(count,offsetMs){
  const people=[];for(let i=0;i<8;i++)people.push(await user());
  const now=await dbNow(),deadline=new Date(now.getTime()+offsetMs),rooms=[],solutions=[];
  for(let i=0;i<count;i++){
    const id=new mongoose.Types.ObjectId();rooms.push({_id:id,hubId:hub.id,channelId:channel.id,hostId:people[0].row.id,clientRoomId:randomUUID(),problemId:problem._id,problem,durationMinutes:5,participantIds:people.map(x=>x.row.id),status:'active',startAt:new Date(deadline-300000),endAt:deadline,version:2});
    for(let j=0;j<8;j++)solutions.push({hubId:hub.id,roomId:id,userId:people[j].row.id,source:'scanner-'+i+'-'+j,language:'javascript',revision:1,savedAt:now});
  }
  await models.StudyRoom.insertMany(rooms);await models.StudySolution.insertMany(solutions);
  return{ids:rooms.map(x=>String(x._id)),deadline};
}
async function scannerTrial(count,repeat,restart=false){
  await kill();
  const setup=await fixtureBacklog(count,3000);
  let stoppedDbTime=null;
  if(restart){await launch();await kill(true);stoppedDbTime=await dbNow();const remaining=setup.deadline-stoppedDbTime;if(remaining>0)await sleep(remaining+100);}
  const launchInfo=await launch();
  const observedAtReady=await models.StudyRoom.countDocuments({_id:{$in:setup.ids},status:'review'});
  const result=await waitReview(setup.ids,45000),observedNow=await dbNow();
  const solutions=await models.StudySolution.find({roomId:{$in:setup.ids}}).lean();
  const entries=result.rows.map(row=>{const sol=solutions.filter(x=>String(x.roomId)===String(row._id)),first=result.firstObserved[String(row._id)];return{roomId:String(row._id),status:row.status,deadline:row.endAt,closedAt:row.closedAt,delayMs:row.closedAt?row.closedAt-row.endAt:null,closeCount:row.closeCount,sealed:sol.filter(x=>x.sealedAt).length,hashesMatch:sol.every(x=>x.sourceHash===sha(x.source)),firstReviewReadBracket:first||null,firstObservedVisibilityUpperBoundMs:first?first.readBracketEnd-row.endAt:null,batchCompletionUpperBoundMs:observedNow-row.endAt};});
  record({scenario:restart?'restart_backlog':'scanner_backlog',count,repeat,fixtureDeadline:setup.deadline,stoppedDbTime,stoppedBeforeDeadline:restart?stoppedDbTime<setup.deadline:null,launchInfo,readyBeforeDeadline:new Date(launchInfo.readyDbTime)<setup.deadline,observedAtReady,timedOut:!!result.timedOut,entries});
  check((restart?'restart-stopped-before-deadline':'timer-ready-before-deadline')+'-'+count+'-'+repeat,restart?stoppedDbTime<setup.deadline:new Date(launchInfo.readyDbTime)<setup.deadline,{count,repeat});
  check((restart?'restart':'scanner')+'-'+count+'-'+repeat,entries.length===count&&entries.every(x=>x.status==='review'&&x.closeCount===1&&x.sealed===8&&x.hashesMatch),{count,repeat});
  console.log('scanner',count,repeat,restart?'restart':'timer',entries.filter(x=>x.status==='review').length);
  await kill();
}
async function droppedSave(identity,id,input){
  let upstream, forwardedRequests=0;
  const proxy=http.createServer((req,res)=>{
    forwardedRequests++;
    const forward=http.request(base+req.url,{method:req.method,headers:req.headers},reply=>{
      const chunks=[];reply.on('data',x=>chunks.push(x));reply.on('end',()=>{const text=Buffer.concat(chunks).toString();const data=JSON.parse(text);upstream={status:reply.statusCode,revision:data.ownSolution?.revision,sourceHash:data.ownSolution?sha(data.ownSolution.source):null,completeResponseReceivedUtc:new Date().toISOString()};res.destroy();});
    });forward.on('error',()=>res.destroy());req.pipe(forward);
  });
  await new Promise(resolve=>proxy.listen(0,'127.0.0.1',resolve));
  const result=await request('http://127.0.0.1:'+proxy.address().port+'/api/study-rooms/'+id+'/draft',identity,'POST',input);
  await new Promise(resolve=>proxy.close(resolve));
  const persisted=await models.StudySolution.findOne({roomId:id,userId:identity.row.id}).lean();
  return{forwardedRequests,upstream,downstream:{transportError:result.transportError,status:result.status},persisted:{revision:persisted.revision,sourceHash:sha(persisted.source)}};
}
async function retryTrial(kind,repeat){
  const r=await room(),source='uncertain-'+kind+'-'+repeat,body=draft(source);
  const loss=await droppedSave(r.peer,r.id,body);
  let intermediate;
  if(kind==='after_closure')intermediate=await expire(r.id);
  if(kind==='after_new_revision'){await sleep(1050);intermediate=await request(base+'/api/study-rooms/'+r.id+'/draft',r.peer,'POST',draft(source+'-new',2));}
  const retry=await request(base+'/api/study-rooms/'+r.id+'/draft',r.peer,'POST',body);
  const final=await models.StudySolution.findOne({roomId:r.id,userId:r.peer.row.id}).lean();
  const expected=kind==='after_new_revision'?retry.status===409&&retry.data?.error?.code==='DRAFT_CONFLICT'&&intermediate.status===200&&final.revision===2&&final.source===source+'-new':retry.status===200&&final.revision===1&&final.source===source;
  record({scenario:'postcommit_response_loss',kind,repeat,roomId:r.id,loss,intermediate:kind==='after_new_revision'?{status:intermediate.status,revision:intermediate.data?.ownSolution?.revision}:kind==='after_closure'?{timedOut:!!intermediate.timedOut}:null,retry:{status:retry.status,error:retry.data?.error,revision:retry.data?.ownSolution?.revision,sourceHash:retry.data?.ownSolution?sha(retry.data.ownSolution.source):null},final:{revision:final.revision,sourceHash:sha(final.source),sealed:!!final.sealedAt},expected});
  check('response-loss-'+kind+'-'+repeat,loss.forwardedRequests===1&&loss.upstream?.status===200&&loss.upstream.sourceHash===sha(source)&&loss.downstream.transportError&&loss.persisted.revision===1&&loss.persisted.sourceHash===sha(source)&&expected&&(kind!=='after_closure'||(!intermediate.timedOut&&final.sealedAt)),{kind,repeat});
}
async function authorizationTrial(state,repeat){
  const r=await room(state==='waiting'?'waiting':'active'),outsider=await user(),foreign=await user(foreignHub);
  const markerOwner='private-owner-'+randomUUID(),markerPeer='private-peer-'+randomUUID();
  if(state!=='waiting'){
    for(const [identity,marker] of [[r.owner,markerOwner],[r.peer,markerPeer]]){
      const saved=await request(base+'/api/study-rooms/'+r.id+'/draft',identity,'POST',draft(marker));
      if(saved.status!==200||saved.data?.ownSolution?.source!==marker)throw Error('Authorization fixture marker save failed: '+JSON.stringify({state,repeat,status:saved.status,error:saved.data?.error}));
    }
    if(state==='submitted'){const submitted=await request(base+'/api/study-rooms/'+r.id+'/submit',r.peer,'POST',{draftRevision:1});if(submitted.status!==200||!submitted.data?.ownSolution?.submittedAt)throw Error('Authorization fixture submission failed');}
    if(state==='review'){const closed=await expire(r.id);if(closed.timedOut)throw Error('Authorization fixture scanner closure timed out');}
  }
  for(const [role,identity] of [['owner',r.owner],['peer',r.peer],['outsider',outsider],['foreign',foreign]]){
    const member=['owner','peer'].includes(role),other=role==='owner'?markerPeer:markerOwner;
    for(const endpoint of ['','/submissions','/reviews']){
      const result=await request(base+'/api/study-rooms/'+r.id+endpoint,identity);
      const expectedStatus=!member?404:endpoint&&state!=='review'?409:200;
      const content=JSON.stringify(result.data)||'',leaks=(!member||state!=='review')&&(content.includes(markerOwner)&&role!=='owner'||content.includes(markerPeer)&&role!=='peer');
      const passed=result.status===expectedStatus&&!leaks;
      record({scenario:'authorization',repeat,state,role,transport:'http',operation:endpoint||'snapshot',status:result.status,error:result.data?.error,expectedStatus,foreignDraftExposed:leaks,passed});
      check('auth-http-'+state+'-'+role+'-'+(endpoint||'snapshot')+'-'+repeat,passed);
    }
    const conn=await connect(identity),result=conn.ok?await ack(conn.socket,'study:sync',{roomId:r.id}):{error:conn.data?.error||conn.error};
    const denied=!!result.error,leaks=JSON.stringify(result).includes(other);
    const passed=member?conn.ok&&!result.transportError&&!denied&&String(result.room?._id)===String(r.id)&&!leaks:result.error?.code==='STUDY_NOT_FOUND';
    record({scenario:'authorization',repeat,state,role,transport:'socket',operation:'study:sync',error:result.error,foreignDraftExposed:leaks,passed});
    check('auth-socket-'+state+'-'+role+'-'+repeat,passed);conn.socket.close();
  }
}
async function revocationTrial(repeat){
  const r=await room(),host=await connect(r.owner),peer=await connect(r.peer);
  if(!host.ok||!peer.ok)throw Error('Revocation fixture socket connection failed');
  for(const socket of [host.socket,peer.socket]){const synced=await ack(socket,'study:sync',{roomId:r.id});if(String(synced.room?._id)!==String(r.id))throw Error('Revocation fixture subscription failed');}
  const hostEvents=[],peerEvents=[];
  host.socket.on('study:state',x=>hostEvents.push(x));peer.socket.on('study:state',x=>peerEvents.push(x));
  const secret='event-private-'+randomUUID();
  await request(base+'/api/study-rooms/'+r.id+'/draft',r.peer,'POST',draft(secret));await sleep(200);
  const preHost=hostEvents.length,prePeer=peerEvents.length;
  check('event-privacy-'+repeat,!JSON.stringify(hostEvents).includes(secret)&&JSON.stringify(peerEvents).includes(secret),{preHost,prePeer});
  await models.User.updateOne({_id:r.peer.row.id},{$inc:{membershipVersion:1}});
  const deniedHttp=await request(base+'/api/study-rooms/'+r.id,r.peer);
  const before=peerEvents.length;
  await request(base+'/api/study-rooms/'+r.id+'/draft',r.owner,'POST',draft('host-after-revoke'));await sleep(200);
  const deniedSocket=await ack(peer.socket,'study:sync',{roomId:r.id});
  record({scenario:'membership_revocation',repeat,httpStatus:deniedHttp.status,socketError:deniedSocket.error,eventsAfterRevocation:peerEvents.length-before});
  check('membership-revocation-'+repeat,deniedHttp.status===401&&!!deniedSocket.error&&peerEvents.length===before);
  host.socket.close();peer.socket.close();
  const boundRoom=await room();
  const session=await models.AuthSession.create({userId:boundRoom.peer.row._id,sessionVersion:0,refreshHash:'synthetic-only',idleExpiresAt:new Date(Date.now()+60000),expiresAt:new Date(Date.now()+60000)});
  const bound={...boundRoom.peer,token:auth.generateToken(boundRoom.peer.row,{sid:session.id,sessionVersion:0})};
  const boundConn=await connect(bound);const baseline=await request(base+'/api/study-rooms/'+boundRoom.id,bound);
  if(!boundConn.ok||baseline.status!==200)throw Error('Bound-session revocation fixture authentication failed');
  await models.AuthSession.updateOne({_id:session.id},{$set:{revokedAt:new Date()}});
  const denied=await request(base+'/api/study-rooms/'+boundRoom.id,bound),sock=await ack(boundConn.socket,'study:sync',{roomId:boundRoom.id});
  record({scenario:'session_revocation',repeat,baselineStatus:baseline.status,httpStatus:denied.status,socketError:sock.error});
  check('session-revocation-'+repeat,baseline.status===200&&denied.status===401&&!!sock.error);boundConn.socket.close();
  const claims=auth.verifyToken(boundRoom.owner.token),now=Math.floor(Date.now()/1000);
  const expired={...boundRoom.owner,token:require('jsonwebtoken').sign({...claims,iat:now-10,exp:now-1},process.env.JWT_SECRET,{algorithm:'HS256'})};
  const expiredHttp=await request(base+'/api/study-rooms/'+boundRoom.id,expired),expiredSocket=await connect(expired);
  record({scenario:'expired_token',repeat,httpStatus:expiredHttp.status,socketConnected:expiredSocket.ok});
  check('expired-token-'+repeat,expiredHttp.status===401&&!expiredSocket.ok);expiredSocket.socket.close();
}
(async()=>{
 try{
  repl=await MongoMemoryReplSet.create({binary:{version:'7.0.14'},replSet:{count:1}});mongoUri=repl.getUri();
  for(const server of repl.servers){const proc=server.instanceInfo?.instance?.mongodProcess;proc?.on('exit',(code,signal)=>record({scenario:'fixture_mongod_exit',code,signal}));}
  if(!['localhost','127.0.0.1'].includes(new URL(mongoUri).hostname))throw Error('Non-loopback fixture refused');
  dbName='collegehubs_research_recovery_'+randomUUID().replaceAll('-','');
  await mongoose.connect(mongoUri,{dbName,maxPoolSize:10});
  write('mongodb-build.json',await mongoose.connection.db.command({buildInfo:1}));
  const names=['College','Hub','Channel','User','Problem','StudyRoom','StudySolution','PeerReview','NativeFact','AuraRuleSet','AuthSession'];models=Object.fromEntries(names.map(n=>[n,require(path.join(root,'services/core/models',n))]));
  for(const model of Object.values(models)){await model.createCollection();await model.createIndexes();}
  const makeHub=async suffix=>{const college=await models.College.create({name:'Recovery '+suffix,slug:'recovery-'+suffix,status:'active',timezone:'Asia/Kolkata',domains:[{normalizedDomain:suffix+'.example.test',verifiedAt:new Date(),evidenceRef:'synthetic'}]});return require(path.join(root,'services/core/services/hubProvisioning')).ensureHubForCollege(college.id);};
  hub=await makeHub('home');foreignHub=await makeHub('foreign');channel=await models.Channel.findOne({hubId:hub.id});const seedUser=await user();problem=(await study.problems(seedUser.claims)).items[0];
  for(let repeat=1;repeat<=3;repeat++)for(const count of [1,100,125])await scannerTrial(count,repeat,false);
  for(let repeat=1;repeat<=3;repeat++)await scannerTrial(125,repeat,true);
  await launch();
  for(let repeat=1;repeat<=10;repeat++)for(const kind of ['before_expiry','after_closure','after_new_revision'])await retryTrial(kind,repeat);
  for(let repeat=1;repeat<=3;repeat++)for(const state of ['waiting','active','submitted','review'])await authorizationTrial(state,repeat);
  for(let repeat=1;repeat<=3;repeat++)await revocationTrial(repeat);
  write('checks.json',conclusions);write('completion.json',{completedUtc:new Date().toISOString(),completed:true,checks:conclusions.length,passed:conclusions.filter(x=>x.passed).length,failed:conclusions.filter(x=>!x.passed).length});
  console.log('COMPLETED',out,conclusions.filter(x=>!x.passed).length,'unexpected checks');
 }catch(error){write('failure.json',{at:new Date().toISOString(),name:error.name,message:error.message,stack:error.stack});write('checks.json',conclusions);console.error(error);process.exitCode=1;}
 finally{
  await kill(true);
  try{if(mongoose.connection.readyState===1&&dbName?.startsWith('collegehubs_research_recovery_'))await mongoose.connection.db.command({dropDatabase:1,maxTimeMS:5000});}
  catch(error){record({scenario:'cleanup_drop_error',name:error.name,code:error.code,message:error.message});}
  finally{await mongoose.connection.close(true);await repl?.stop();}
 }
})();
