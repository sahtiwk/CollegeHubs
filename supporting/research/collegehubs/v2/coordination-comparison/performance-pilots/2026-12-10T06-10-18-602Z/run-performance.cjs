const fs=require('node:fs'),path=require('node:path');const {spawnSync}=require('node:child_process');const {verifyLock,hash}=require('./variant.cjs');
verifyLock();const pilot=process.argv.includes('--pilot');const out=path.join(__dirname,pilot?'performance-pilots':'performance-runs',new Date().toISOString().replace(/[:.]/g,'-'));fs.mkdirSync(out,{recursive:true});
let seed=20261210;const random=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;};const shuffle=n=>{const a=Array.from({length:n},(_,i)=>i);for(let i=n-1;i>0;i--){const j=Math.floor(random()*(i+1));[a[i],a[j]]=[a[j],a[i]];}return a;};
const jobs=[];let pair=0;
function add(type,repeat,peers,offsetMs){const pairId=`${type}-${peers}-${offsetMs??'none'}-${repeat}`,order=shuffle(type==='burst'?32:8),arms=pair++%2?['C-READ','R-WRITE']:['R-WRITE','C-READ'];for(const arm of arms)jobs.push({jobId:String(jobs.length+1).padStart(3,'0')+'-'+arm,pairId,arm,type,repeat,peers,rooms:type==='burst'?32/peers:1,offsetMs,order,pilot});}
if(pilot){add('burst',0,8,null);add('deadline',0,8,-100);}else{
 for(let repeat=1;repeat<=5;repeat++){const layouts=[[2,4,8],[4,8,2],[8,2,4]][(repeat-1)%3];for(const peers of layouts)add('burst',repeat,peers,null);}
 const offsets=[-2000,-1000,-500,-250,-100,100];for(let repeat=1;repeat<=5;repeat++)for(const index of shuffle(6))add('deadline',repeat,8,offsets[index]);
}
const names=['performance.cjs','run-performance.cjs','variant.cjs','analyze-performance.py','PERFORMANCE_NOTES.md','PROTOCOL.md','source-lock.json'];for(const n of names)fs.copyFileSync(path.join(__dirname,n),path.join(out,n));
fs.writeFileSync(path.join(out,'plan.json'),JSON.stringify({seed:20261210,pilot,jobs,hashes:Object.fromEntries(names.map(n=>[n,hash(fs.readFileSync(path.join(out,n)))]))},null,2));
for(const job of jobs){const file=path.join(out,job.jobId+'.json');fs.writeFileSync(file,JSON.stringify(job,null,2));const child=spawnSync(process.execPath,[path.join(__dirname,'performance.cjs'),file,path.join(out,job.jobId)],{encoding:'utf8',windowsHide:true,timeout:120000});fs.writeFileSync(path.join(out,job.jobId+'.stdout.txt'),child.stdout||'');fs.writeFileSync(path.join(out,job.jobId+'.stderr.txt'),child.stderr||'');fs.writeFileSync(path.join(out,job.jobId+'.exit.json'),JSON.stringify({status:child.status,error:child.error?.message},null,2));console.log(job.jobId,job.pairId,'exit',child.status);if(child.status!==0){process.exitCode=1;break;}}
verifyLock();console.log('PERFORMANCE_RUN',out);
