const fs=require('node:fs');
const path=require('node:path');
const {spawn}=require('node:child_process');
const out=path.join(__dirname,'guards-'+new Date().toISOString().replace(/[:.]/g,'-')+'.tap');
const log=fs.createWriteStream(out);
const child=spawn(process.execPath,['--test','--test-reporter=tap','tests/guards/study-room.test.js'],{cwd:path.resolve(__dirname,'../../..'),stdio:['ignore','pipe','pipe']});
child.stdout.on('data',data=>{log.write(data);process.stdout.write(data);});
child.stderr.on('data',data=>{log.write(data);process.stderr.write(data);});
child.on('exit',code=>{log.end();fs.writeFileSync(out+'.json',JSON.stringify({exitCode:code,endedUtc:new Date().toISOString(),command:'node --test --test-reporter=tap tests/guards/study-room.test.js'},null,2));process.exitCode=code;console.log('GUARD_LOG',out);});
