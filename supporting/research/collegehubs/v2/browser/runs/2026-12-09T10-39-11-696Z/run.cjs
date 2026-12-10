const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {createHash,randomUUID}=require('node:crypto');
const root=path.resolve(__dirname,'../../../..'),out=path.join(__dirname,'runs',new Date().toISOString().replace(/[:.]/g,'-'));
fs.mkdirSync(out,{recursive:true});
const hash=x=>createHash('sha256').update(x).digest('hex');
const write=(n,x)=>fs.writeFileSync(path.join(out,n),JSON.stringify(x,null,2));
const record=x=>fs.appendFileSync(path.join(out,'observations.jsonl'),JSON.stringify({utc:new Date().toISOString(),...x})+'\n');
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const base='http://127.0.0.1:5188',dbName='collegehubs_research_browser_'+randomUUID().replaceAll('-','');
Object.assign(process.env,{JWT_SECRET:'synthetic-browser-fixture-only',CORE_SESSION_ENABLED:'true',ALLOWED_ORIGINS:base,APP_ORIGIN:base,ENABLE_MODULES:'',NODE_ENV:'test',VITE_API_URL:'/api',VITE_GOOGLE_CLIENT_ID:'',VERIFICATION_MAIL_MODE:'capture'});
const mongoose=require('mongoose');mongoose.set('autoCreate',false).set('autoIndex',false);
const {MongoMemoryReplSet}=require('mongodb-memory-server');
let repl,server,realtime,stopScanner,vite,browser,models,peer,host;
const sources=['apps/web/src/components/StudyEditor.jsx','apps/web/src/hooks/useStudyRoom.js','apps/web/src/api.js','apps/web/src/auth/drafts.js','apps/web/src/components/StudyTimer.jsx','apps/web/vite.config.js','services/core/app.js','services/core/services/studyService.js','services/core/services/studyDeadlineService.js','services/core/realtime/index.js','services/core/realtime/studyHandlers.js','package-lock.json'];
async function capture(label){
  const ui=await peer.locator('.study-editor').innerText();
  const drafts=await peer.evaluate(()=>Object.fromEntries(Object.keys(sessionStorage).filter(k=>k.startsWith('ch_draft:')).map(k=>[k,JSON.parse(sessionStorage.getItem(k))])));
  await peer.screenshot({path:path.join(out,label+'.png'),fullPage:true});
  record({scenario:'ui_checkpoint',label,ui,drafts});return{ui,drafts};
}
async function persisted(id,userId){const row=await models.StudySolution.findOne({roomId:id,userId}).lean();return{revision:row.revision,sourceHash:hash(row.source),sealed:!!row.sealedAt};}
async function trial(kind,repeat){
  await sleep(1100); // Separate cases without disabling the production per-user save limit.
  const room=await host.evaluate(async()=>{const{default:api,getSessionUser}=await import('/src/api.js');const channels=(await api.get('/hubs/'+getSessionUser().hubId+'/channels')).data.items;const problems=(await api.get('/study-rooms/problems')).data.items;return(await api.post('/study-rooms',{channelId:channels[0]._id,problemId:problems[0]._id,durationMinutes:5,clientRoomId:crypto.randomUUID()})).data.room;});
  const routePath='/study-rooms/'+room._id;
  await peer.evaluate(async p=>(await import('/src/api.js')).default.post(p+'/join',{}),routePath);
  await host.goto(base+routePath);await peer.goto(base+routePath);
  await host.getByRole('button',{name:'Start 5-minute session',exact:true}).click();
  await peer.getByRole('button',{name:'Sync now',exact:true}).click();
  await peer.waitForFunction(()=>document.querySelector('textarea[aria-label="Your solution"]')?.readOnly===false);
  const userId=await peer.evaluate(async()=>(await import('/src/api.js')).getSessionUser()._id);
  const source='// actual-browser-'+kind+'-'+repeat+'\nconst answer = 42;',newSource=source+'\n// newer-tab';
  let drop=true,blockGet=true,upstream=null;const responseStatuses=[];
  const pattern='**/api/study-rooms/'+room._id+'**';
  await peer.route(pattern,async route=>{
    const req=route.request(),url=new URL(req.url());
    if(req.method()==='GET'&&blockGet)return route.abort('failed');
    if(req.method()==='POST'&&url.pathname.endsWith('/draft')){
      const response=await route.fetch(),body=await response.json();responseStatuses.push(response.status());
      if(drop){drop=false;upstream={status:response.status(),revision:body.ownSolution?.revision,sourceHash:body.ownSolution?hash(body.ownSolution.source):null};return route.abort('failed');}
      return route.fulfill({response});
    }
    return route.continue();
  });
  await peer.locator('.study-editor select').selectOption('javascript');
  await peer.getByRole('textbox',{name:'Your solution',exact:true}).fill(source);
  await peer.getByRole('button',{name:'Save draft',exact:true}).click();
  await peer.getByRole('button',{name:'Retry same save',exact:true}).waitFor();
  await peer.getByText('Save unconfirmed. Your text is still in this tab.',{exact:true}).waitFor();
  assert.deepEqual(upstream,{status:200,revision:1,sourceHash:hash(source)});
  const first=await persisted(room._id,userId);assert.equal(first.revision,1);assert.equal(first.sourceHash,hash(source));
  const uncertain=await capture(kind+'-'+repeat+'-uncertain');assert.match(uncertain.ui,/Save unconfirmed/);
  assert.equal(await peer.getByRole('textbox',{name:'Your solution',exact:true}).inputValue(),source);
  if(kind==='retry'){
    await peer.getByRole('button',{name:'Retry same save',exact:true}).click();
    await peer.getByText('Saved revision 1.',{exact:true}).waitFor();blockGet=false;
  }else if(kind==='closure_sync'){
    await models.StudyRoom.updateOne({_id:room._id},[{$set:{endAt:'$$NOW'}}]);
    const until=Date.now()+15000;while((await models.StudyRoom.findById(room._id).lean()).status!=='review'){assert.ok(Date.now()<until,'scanner closure timeout');await sleep(50);}
    blockGet=false;await peer.getByRole('button',{name:'Sync now',exact:true}).click();
    await peer.getByRole('heading',{name:'See how others thought it through.'}).waitFor();
    await peer.getByText('Saved revision 1.',{exact:true}).waitFor();
  }else{
    await sleep(1050);
    const advanced=await peer.evaluate(async({p,source})=>(await(await import('/src/api.js')).default.post(p+'/draft',{expectedRevision:1,revision:2,source,language:'javascript'})).data.ownSolution.revision,{p:routePath,source:newSource});assert.equal(advanced,2);
    await peer.getByRole('button',{name:'Retry same save',exact:true}).click();
    await peer.getByText('A newer or frozen saved state conflicts with this draft. Your local text is preserved above.',{exact:true}).waitFor();
    blockGet=false;await peer.getByRole('button',{name:'Sync now',exact:true}).click();
    await peer.locator('.study-save-summary').getByText('Revision 2',{exact:true}).waitFor();assert.ok(responseStatuses.includes(409));
  }
  const final=await persisted(room._id,userId),checkpoint=await capture(kind+'-'+repeat+'-recovered');
  assert.equal(final.revision,kind==='new_revision'?2:1);assert.equal(final.sourceHash,hash(kind==='new_revision'?newSource:source));
  assert.equal(await peer.getByRole('textbox',{name:'Your solution',exact:true}).inputValue(),source);
  assert.ok(Object.values(checkpoint.drafts).every(row=>!row.value.pending));
  if(kind==='closure_sync')assert.ok(final.sealed);
  record({scenario:'completed_trial',kind,repeat,roomId:room._id,upstream,first,final,responseStatuses,passed:true});
  await peer.unroute(pattern);console.log('browser',kind,repeat,'passed');
}
(async()=>{try{
  for(const name of ['run.cjs','PROTOCOL.md'])fs.copyFileSync(path.join(__dirname,name),path.join(out,name));
  const sourceHashes={};for(const rel of sources){const bytes=fs.readFileSync(path.join(root,rel));sourceHashes[rel]=hash(bytes);const target=path.join(out,'source',rel);fs.mkdirSync(path.dirname(target),{recursive:true});fs.writeFileSync(target,bytes);}
  write('environment.json',{node:process.version,platform:process.platform,sourceHashes,harnessHash:hash(fs.readFileSync(__filename)),protocolHash:hash(fs.readFileSync(path.join(__dirname,'PROTOCOL.md'))),command:'node research/collegehubs/v2/browser/run.cjs'});
  const{chromium}=require(process.env.PLAYWRIGHT_PATH||'playwright');
  repl=await MongoMemoryReplSet.create({binary:{version:'7.0.14'},replSet:{count:1}});
  assert.ok(['127.0.0.1','localhost'].includes(new URL(repl.getUri()).hostname));await mongoose.connect(repl.getUri(),{dbName});
  write('database.json',await mongoose.connection.db.command({buildInfo:1}));
  const names=['College','Hub','Channel','Message','NativeFact','AchievementAward','AuraRuleSet','Contest','CalendarEvent','Problem','StudyRoom','StudySolution','PeerReview','User','VerificationChallenge','PasswordReset','AuthSession','AuthThrottle','Post','ModuleGrant','ServiceCredential','AuraEvent','AuraBalance','AuraDayCounter','DailyActivity'];
  models=Object.fromEntries(names.map(n=>[n,require(path.join(root,'services/core/models',n))]));for(const model of Object.values(models)){await model.createCollection();await model.createIndexes();}
  const college=await models.College.create({name:'Browser research fixture',slug:'browser-research',status:'active',timezone:'Asia/Kolkata',domains:[{normalizedDomain:'browser.example.test',verifiedAt:new Date(),evidenceRef:'synthetic'}]});
  const hub=await require(path.join(root,'services/core/services/hubProvisioning')).ensureHubForCollege(college.id);
  for(const name of ['host','peer'])await models.User.create({username:'browser-'+name,email:name+'@browser.example.test',password:'Synthetic-only-42!',hubId:hub.id,membershipStatus:'active',membershipVerified:true,verificationMethod:'email',emailVerificationMethod:'email',emailVerifiedAt:new Date(),membershipVersion:1,onboardingComplete:true});
  const app=require(path.join(root,'services/core/app')).createApp();server=app.listen(0,'127.0.0.1');await new Promise(r=>server.once('listening',r));
  realtime=require(path.join(root,'services/core/realtime')).attachRealtime(server,app);stopScanner=await require(path.join(root,'services/core/services/studyDeadlineService')).start(event=>app.locals.publishStudy?.(event));
  const core='http://127.0.0.1:'+server.address().port;Object.assign(process.env,{CORE_API_ORIGIN:core,VITE_CORE_SOCKET_ORIGIN:core});
  const{createServer}=await import('vite');vite=await createServer({root:path.join(root,'apps/web'),configFile:path.join(root,'apps/web/vite.config.js'),server:{host:'127.0.0.1',port:5188,strictPort:true}});await vite.listen();
  browser=await chromium.launch({headless:true,...(process.env.RESEARCH_BROWSER_CHANNEL?{channel:process.env.RESEARCH_BROWSER_CHANNEL}:{})});write('browser.json',{version:browser.version(),channel:process.env.RESEARCH_BROWSER_CHANNEL||'bundled-chromium'});
  const hostContext=await browser.newContext({viewport:{width:1280,height:900}}),peerContext=await browser.newContext({viewport:{width:390,height:844}});host=await hostContext.newPage();peer=await peerContext.newPage();
  for(const page of [host,peer])page.on('dialog',dialog=>dialog.accept()); // Accept fixture navigation away from intentionally retained local edits.
  for(const[page,name]of[[host,'host'],[peer,'peer']]){
    page.setDefaultTimeout(15000);const email=name+'@browser.example.test';await page.goto(base+'/login');
    await page.getByLabel('College email').fill(email);await page.getByLabel('Password',{exact:true}).fill('Synthetic-only-42!');await page.getByRole('button',{name:'Sign in',exact:true}).click();
    await page.waitForFunction(async expected=>{const{getSessionUser}=await import('/src/api.js');const user=getSessionUser();return !!user?._id&&user.email===expected&&location.pathname!=='/login';},email);
    await page.waitForFunction(async expected=>{try{return (await(await import('/src/api.js')).default.get('/me')).data.email===expected;}catch{return false;}},email,{polling:500,timeout:15000});
    record({scenario:'login_ready',role:name,authenticated:true,path:new URL(page.url()).pathname});
  }
  for(let repeat=1;repeat<=3;repeat++)for(const kind of ['retry','closure_sync','new_revision'])await trial(kind,repeat);
  write('completion.json',{completed:true,trials:9,completedUtc:new Date().toISOString()});
}catch(e){
  write('failure.json',{name:e.name,message:e.message,stack:e.stack});
  for(const[page,name]of[[host,'host'],[peer,'peer']])if(page)try{
    const visibleText=await page.locator('body').innerText({timeout:3000});record({scenario:'failure_page',role:name,path:new URL(page.url()).pathname,visibleText:visibleText.slice(0,20000)});
    await page.screenshot({path:path.join(out,'failure-'+name+'.png'),fullPage:true,mask:[page.locator('input[type="password"]')],timeout:5000});
  }catch{}
  if(peer)try{if(await peer.locator('.study-editor').count())await capture('failure-editor');}catch{}
  console.error(e);process.exitCode=1;
}
finally{await browser?.close();await vite?.close();await stopScanner?.();if(realtime)await new Promise(r=>realtime.close(r));else if(server)await new Promise(r=>server.close(r));if(mongoose.connection.readyState===1&&mongoose.connection.name===dbName)await mongoose.connection.dropDatabase();await mongoose.disconnect();await repl?.stop();console.log('BROWSER_ARTIFACT',out);}})();
