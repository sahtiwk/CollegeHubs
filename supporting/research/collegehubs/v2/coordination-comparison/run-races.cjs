const fs=require('node:fs'),path=require('node:path');const {spawnSync}=require('node:child_process');
const {verifyLock,hash}=require('./variant.cjs');verifyLock();
const out=path.join(__dirname,'race-runs',new Date().toISOString().replace(/[:.]/g,'-'));fs.mkdirSync(out,{recursive:true});
const names=['races.cjs','run-races.cjs','variant.cjs','analyze-races.py','GUARD_AND_RACE_NOTES.md','PROTOCOL.md','DESIGN.md','source-lock.json'];
for(const n of names)fs.copyFileSync(path.join(__dirname,n),path.join(out,n));
fs.writeFileSync(path.join(out,'plan.json'),JSON.stringify({arms:['R-WRITE','C-READ'],repetitions:3,scenarios:['C1','C2','C3','C4','C5','C6','C7','C8'],hashes:Object.fromEntries(names.map(n=>[n,hash(fs.readFileSync(path.join(out,n)))]))},null,2));
for(const arm of ['R-WRITE','C-READ']){const c=spawnSync(process.execPath,[path.join(__dirname,'races.cjs'),arm,path.join(out,arm)],{encoding:'utf8',windowsHide:true,timeout:240000});fs.writeFileSync(path.join(out,arm+'.stdout.txt'),c.stdout||'');fs.writeFileSync(path.join(out,arm+'.stderr.txt'),c.stderr||'');fs.writeFileSync(path.join(out,arm+'.exit.json'),JSON.stringify({status:c.status,error:c.error?.message},null,2));console.log(c.stdout||c.stderr);if(c.status!==0){process.exitCode=1;break;}}
verifyLock();console.log('RACE_RUN',out);
