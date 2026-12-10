const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {spawn}=require('node:child_process'),{once}=require('node:events'),{randomUUID,createHash}=require('node:crypto');
const {setTimeout:sleep}=require('node:timers/promises');
const {MongoMemoryReplSet}=require('mongodb-memory-server');
const root=path.resolve(__dirname,'../../../..'),out=path.join(__dirname,'runs',new Date().toISOString().replace(/[:.]/g,'-'));
fs.mkdirSync(out,{recursive:true});const hash=x=>createHash('sha256').update(x).digest('hex');
const write=(n,v)=>fs.writeFileSync(path.join(out,n),JSON.stringify(v,null,2));
const record=v=>fs.appendFileSync(path.join(out,'observations.jsonl'),JSON.stringify(v)+'\n');
Object.assign(process.env,{JWT_SECRET:'synthetic-backlog-only',CORE_SESSION_ENABLED:'false',ENABLE_MODULES:'',NODE_ENV:'test',ALLOWED_ORIGINS:'http://localhost:5173',VERIFICATION_MAIL_MODE:'capture'});
const mongoose=require('mongoose');mongoose.set('autoCreate',false).set('autoIndex',false);
const core=n=>require(path.join(root,'services/core',n));
const models=Object.fromEntries(['College','Hub','Channel','User','Problem','StudyRoom','StudySolution','PeerReview','NativeFact','AuraRuleSet','AuraEvent','AuraBalance','AuraDayCounter','DailyActivity'].map(n=>[n,core('models/'+n)]));
const study=core('services/studyService'),auth=core('config/auth');
const files=['services/core/index.js','services/core/services/studyFactService.js','services/core/services/studyDeadlineService.js','services/core/services/studyService.js','services/core/services/nativeFactService.js','services/core/services/nativeAuraService.js','services/core/config/auraRules.v1.json','package-lock.json'];
const hashes=()=>Object.fromEntries(files.map(p=>[p,hash(fs.readFileSync(path.join(root,p)))]));
const before=hashes();for(const p of files){const d=path.join(out,'source',p);fs.mkdirSync(path.dirname(d),{recursive:true});fs.copyFileSync(path.join(root,p),d);}
for(const n of ['run.cjs','PROTOCOL.md'])fs.copyFileSync(path.join(__dirname,n),path.join(out,n));
write('environment.json',{node:process.version,platform:process.platform,mongo:'7.0.14',sourceHashes:before,harnessSha256:hash(fs.readFileSync(__filename)),protocolSha256:hash(fs.readFileSync(path.join(__dirname,'PROTOCOL.md')))});
const childCode=`
 const began=performance.now();
 if(process.env.BACKLOG_STALL){const aura=require('./services/core/services/nativeAuraService'),original=aura.score;
 aura.score=async function(fact,...args){if(fact.eventId===process.env.BACKLOG_STALL&&performance.now()-began<15000){process.send({stall:fact.eventId,childMs:performance.now()-began});await new Promise(r=>setTimeout(r,2000));throw new Error('Synthetic bounded award stall');}return original.call(this,fact,...args);};}
 require('./services/core/index').start().then(server=>process.send({port:server.address().port})).catch(e=>{process.send({failure:e.name});process.exitCode=1;});
`;
async function trial(n,condition,repeat,repl){
 const label=n+'-'+condition+'-'+repeat,uri=repl.getUri('backlog_'+randomUUID().replaceAll('-',''));
 let child;const result={kind:'trial',label,n,condition,repeat,passed:false};
 try{
  await mongoose.connect(uri);for(const m of Object.values(models)){await m.createCollection();await m.createIndexes();}
  await core('services/nativeAuraService').activate();
  const college=await models.College.create({name:'Backlog fixture',slug:'backlog',status:'active',timezone:'Asia/Kolkata',domains:[{normalizedDomain:'backlog.example.test',verifiedAt:new Date(),evidenceRef:'synthetic'}]});
  const hub=await core('services/hubProvisioning').ensureHubForCollege(college.id),channel=await models.Channel.findOne({hubId:hub.id});
  const users=await models.User.insertMany(Array.from({length:n},(_,i)=>({username:'backlog-'+i,email:i+'@backlog.example.test',googleSubject:'backlog-'+i,hubId:hub.id,membershipStatus:'active',membershipVerified:true,verificationMethod:'email',emailVerificationMethod:'email',emailVerifiedAt:new Date(),membershipVersion:1})));
  const tokens=users.map(u=>auth.generateToken(u)),claims=tokens.map(t=>auth.verifyToken(t));
  const problem=(await study.problems(claims[0])).items[0],targets=[],expected=[],roomIds=[];
  for(let i=0;i<n;i+=2){
   const room=await models.StudyRoom.create({hubId:hub.id,channelId:channel.id,hostId:users[i].id,clientRoomId:randomUUID(),problemId:problem._id,problem,durationMinutes:5,participantIds:[users[i].id,users[i+1].id],status:'active',startAt:new Date(),endAt:new Date(Date.now()+300000)});roomIds.push(room.id);
   for(let j=i;j<i+2;j++){
    let source='fixture-'+j,revision=1;
    const sol=await models.StudySolution.create({hubId:hub.id,roomId:room.id,userId:users[j].id,source,language:'javascript',revision,savedAt:new Date()});
    if(j===0||j===n-1){source='acknowledged-'+j;revision=2;const ack=await study.save(claims[j],room.id,{expectedRevision:1,revision,source,language:'javascript'});assert.equal(ack.ownSolution.source,source);assert.equal(ack.ownSolution.revision,revision);targets.push({roomId:room.id,userIndex:j,hash:hash(source),revision,eventId:'core:study.completed:'+sol.id+':v1'});}
    expected.push({id:sol.id,sourceHash:hash(source),revision,eventId:'core:study.completed:'+sol.id+':v1'});
   }
   await models.StudyRoom.updateOne({_id:room.id},[{$set:{endAt:'$$NOW'}}]);await study.closeDue(room.id);
  }
  assert.equal(await models.StudySolution.countDocuments({awardStatus:'pending'}),n);
  record({kind:'fixture',label,expected,targets,roomIds});
  let port,childFailure,injections=0;const start=performance.now();
  child=spawn(process.execPath,['-e',childCode],{cwd:root,env:{...process.env,PORT:'0',MONGO_URI:uri,BACKLOG_STALL:condition==='stalled'?expected[0].eventId:''},stdio:['ignore','ignore','ignore','ipc'],windowsHide:true});
  child.on('message',m=>{if(m.port){port=m.port;result.listenerMs=performance.now()-start;}if(m.failure)childFailure=m.failure;if(m.stall){injections++;record({kind:'stall',label,elapsedMs:performance.now()-start,...m});}});
  let settledAt=null,reads=0,readIssues=0,maxReadMs=0,seenPendingRead=false;
  while(performance.now()-start<90000){
   if(childFailure)throw Error('Child startup '+childFailure);
   const pending=await models.StudySolution.countDocuments({awardStatus:'pending'});
   record({kind:'backlog',label,elapsedMs:performance.now()-start,pending});
   if(!pending&&settledAt===null)settledAt=performance.now()-start;
   if(port){for(const t of targets){const began=performance.now();let row={kind:'read',label,userIndex:t.userIndex,startMs:began-start};try{const response=await fetch('http://127.0.0.1:'+port+'/api/study-rooms/'+t.roomId,{headers:{authorization:'Bearer '+tokens[t.userIndex]},signal:AbortSignal.timeout(5000)});const data=await response.json(),s=data.ownSolution;Object.assign(row,{status:response.status,revision:s?.revision,sourceHash:s?hash(s.source):null,awardStatus:s?.awardStatus});row.exact=response.status===200&&s.revision===t.revision&&hash(s.source)===t.hash;}catch(e){row.error=e.name;row.exact=false;}row.durationMs=performance.now()-began;reads++;if(!row.exact)readIssues++;if(row.awardStatus==='pending')seenPendingRead=true;maxReadMs=Math.max(maxReadMs,row.durationMs);record(row);}}
   if(settledAt!==null&&performance.now()-start>=settledAt+2000)break;
   await sleep(250);
  }
  const solutions=await models.StudySolution.find({}).lean(),facts=await models.NativeFact.find({type:'study.completed'}).select('eventId status').lean(),events=await models.AuraEvent.find({type:'study.completed'}).select('eventId').lean();
  const finals=expected.map(e=>{const s=solutions.find(s=>String(s._id)===e.id);return {...e,actualRevision:s?.revision,actualHash:s?hash(s.source):null,storedHash:s?.sourceHash,awardStatus:s?.awardStatus,facts:facts.filter(f=>f.eventId===e.eventId).length,events:events.filter(f=>f.eventId===e.eventId).length};});
  Object.assign(result,{settledAtMs:settledAt,reads,readIssues,maxReadMs,seenPendingRead,injections,finals,pending:solutions.filter(s=>s.awardStatus==='pending').length});
  assert.ok(port&&settledAt!==null&&reads>=2&&readIssues===0);if(condition==='stalled')assert.ok(injections>0);
  assert.ok(finals.every(f=>f.actualRevision===f.revision&&f.actualHash===f.sourceHash&&f.storedHash===f.sourceHash&&f.awardStatus==='settled'&&f.facts===1&&f.events===1));
  result.passed=true;
 }catch(e){result.error=e.message;process.exitCode=1;}
 finally{record(result);console.log(JSON.stringify({...result,finals:undefined}));if(child&&child.exitCode===null&&child.signalCode===null){const exited=once(child,'exit');child.kill('SIGKILL');await exited;}await mongoose.disconnect();}
}
(async()=>{let repl;try{repl=await MongoMemoryReplSet.create({binary:{version:'7.0.14'},replSet:{count:1}});await mongoose.connect(repl.getUri('parameters'));write('database-parameters.json',await mongoose.connection.db.admin().command({getParameter:1,transactionLifetimeLimitSeconds:1}));await mongoose.disconnect();for(let repeat=1;repeat<=3;repeat++)for(const n of [[10,40,100],[100,10,40],[40,100,10]][repeat-1])for(const c of repeat%2?['normal','stalled']:['stalled','normal'])await trial(n,c,repeat,repl);write('completion.json',{complete:true,sourceUnchanged:JSON.stringify(before)===JSON.stringify(hashes())});}catch(e){write('failure.json',{name:e.name,message:e.message,stack:e.stack});process.exitCode=1;}finally{await mongoose.disconnect();await repl?.stop();console.log('BACKLOG_RESULTS',out);}})();
