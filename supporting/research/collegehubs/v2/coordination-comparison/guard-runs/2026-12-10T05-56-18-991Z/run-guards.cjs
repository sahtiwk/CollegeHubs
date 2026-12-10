const fs=require('node:fs'),path=require('node:path');
const {spawnSync}=require('node:child_process');
const {root,verifyLock,hash}=require('./variant.cjs');
verifyLock();
const out=path.join(__dirname,'guard-runs',new Date().toISOString().replace(/[:.]/g,'-'));
fs.mkdirSync(out,{recursive:true});
for(const name of ['preload.cjs','variant.cjs','run-guards.cjs','GUARD_AND_RACE_NOTES.md','PROTOCOL.md','source-lock.json'])fs.copyFileSync(path.join(__dirname,name),path.join(out,name));
const outcomes=[];
for(const arm of ['R-WRITE','C-READ']){
 const log=path.join(out,arm+'.loads.jsonl');
 const child=spawnSync(process.execPath,['--test','--test-reporter=tap','tests/guards/study-room.test.js'],{cwd:root,windowsHide:true,encoding:'utf8',timeout:90000,env:{...process.env,NODE_OPTIONS:`--require=${path.join(__dirname,'preload.cjs')}`,COORDINATION_ARM:arm,COORDINATION_LOAD_LOG:log}});
 fs.writeFileSync(path.join(out,arm+'.tap'),child.stdout||'');fs.writeFileSync(path.join(out,arm+'.stderr.txt'),child.stderr||'');
 outcomes.push({arm,status:child.status,signal:child.signal,error:child.error?.message,guardSourceSha256:hash(fs.readFileSync(path.join(root,'tests/guards/study-room.test.js')))});
 console.log(arm,'exit',child.status, (child.stdout||'').split('\n').slice(-9).join('\n'));
}
verifyLock();fs.writeFileSync(path.join(out,'outcomes.json'),JSON.stringify(outcomes,null,2));
if(outcomes.some(x=>x.status!==0))process.exitCode=1;
console.log('GUARD_RUN',out);
