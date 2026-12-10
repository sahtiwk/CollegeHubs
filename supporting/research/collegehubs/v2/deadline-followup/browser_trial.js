async function trial(kind,repeat){
 await sleep(1100);
 const room=await host.evaluate(async()=>{const{default:api,getSessionUser}=await import('/src/api.js');const channels=(await api.get('/hubs/'+getSessionUser().hubId+'/channels')).data.items;const problems=(await api.get('/study-rooms/problems')).data.items;return(await api.post('/study-rooms',{channelId:channels[0]._id,problemId:problems[0]._id,durationMinutes:5,clientRoomId:crypto.randomUUID()})).data.room;});
 const routePath='/study-rooms/'+room._id;
 await peer.evaluate(async p=>(await import('/src/api.js')).default.post(p+'/join',{}),routePath);
 await host.goto(base+routePath);await peer.goto(base+routePath);
 await host.getByRole('button',{name:'Start 5-minute session',exact:true}).click();
 await peer.getByRole('button',{name:'Sync now',exact:true}).click();
 await peer.waitForFunction(()=>document.querySelector('textarea[aria-label="Your solution"]')?.readOnly===false);
 const userId=await peer.evaluate(async()=>(await import('/src/api.js')).getSessionUser()._id);
 const initial='// acknowledged browser '+repeat+'\nconst answer = 42;',local=initial+'\n// local edit after acknowledgement';
 const editor=peer.getByRole('textbox',{name:'Your solution',exact:true});
 await peer.locator('.study-editor select').selectOption('javascript');await editor.fill(initial);
 await peer.getByRole('button',{name:'Save draft',exact:true}).click();
 await peer.getByText('Saved revision 1.',{exact:true}).waitFor();await sleep(1100);
 const before=await persisted(room._id,userId);assert.equal(before.revision,1);assert.equal(before.sourceHash,hash(initial));
 let refusal=null,interceptions=0;
 const pattern='**/api/study-rooms/'+room._id+'/draft';
 await peer.route(pattern,async route=>{
  interceptions++;await models.StudyRoom.updateOne({_id:room._id},[{$set:{endAt:'$$NOW'}}]);
  const response=await route.fetch(),body=await response.json();
  refusal={status:response.status(),code:body.error?.code,message:body.error?.message};
  record({scenario:'server_refusal',repeat,roomId:room._id,...refusal});await route.fulfill({response});
 });
 await editor.fill(local);await peer.getByRole('button',{name:'Save draft',exact:true}).click();
 await peer.getByText('A newer or frozen saved state conflicts with this draft. Your local text is preserved above.',{exact:true}).waitFor();
 assert.equal(refusal?.status,409);assert.ok(['STUDY_CLOSED','DRAFT_CONFLICT'].includes(refusal?.code));assert.equal(interceptions,1);
 await peer.getByRole('button',{name:'Sync now',exact:true}).click();
 await peer.getByText('Local copy only',{exact:true}).waitFor();
 assert.equal(await editor.inputValue(),local);assert.equal(await editor.getAttribute('readonly'),'');
 assert.equal(await peer.getByRole('button',{name:'Save draft',exact:true}).count(),0);
 assert.equal(await peer.getByRole('button',{name:'Retry same save',exact:true}).count(),0);
 const refused=await capture('deadline-'+repeat+'-refused'),final=await persisted(room._id,userId);
 assert.equal(final.revision,1);assert.equal(final.sourceHash,hash(initial));assert.ok(final.sealed);
 const key=Object.keys(refused.drafts).find(k=>k.endsWith(':'+room._id));assert.ok(key);assert.equal(refused.drafts[key].value.source,local);assert.equal(refused.drafts[key].value.pending,null);
 await peer.unroute(pattern);await peer.reload();await peer.getByText('Local copy only',{exact:true}).waitFor();
 assert.equal(await editor.inputValue(),local);
 const reloaded=await capture('deadline-'+repeat+'-reloaded');
 const canUseSaved=await peer.getByRole('button',{name:'Use saved draft',exact:true}).count();
 if(canUseSaved){await peer.getByRole('button',{name:'Use saved draft',exact:true}).click();assert.equal(await editor.inputValue(),initial);await capture('deadline-'+repeat+'-saved');}
 const afterReload=await persisted(room._id,userId);assert.deepEqual(afterReload,final);
 record({scenario:'completed_trial',kind,repeat,roomId:room._id,refusal,before,final,afterReload,expectedSavedHash:hash(initial),expectedLocalHash:hash(local),localHashAfterRefusal:hash(refused.drafts[key].value.source),localHashAfterReload:hash(reloaded.drafts[key].value.source),pendingAfterRefusal:refused.drafts[key].value.pending,saveAvailableAfterRefusal:false,retryAvailableAfterRefusal:false,useSavedAvailableAfterReload:!!canUseSaved,passed:true});
 console.log('browser deadline refusal',repeat,'passed');
}
