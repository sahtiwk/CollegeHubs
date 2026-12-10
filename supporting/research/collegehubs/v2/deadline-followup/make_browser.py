from pathlib import Path
root=Path(__file__).resolve().parents[4];base=Path(__file__).parent
source=(root/'research/collegehubs/v2/browser/run.cjs').read_text()
start=source.index('async function trial(');end=source.index('(async()=>{try{',start)
source=source[:start]+(base/'browser_trial.js').read_text()+'\n'+source[end:]
source=source.replace("path.join(__dirname,'runs',","path.join(__dirname,'browser-runs',")
source=source.replace("['run.cjs','PROTOCOL.md']","['browser.cjs','PROTOCOL.md']")
source=source.replace("for(const kind of ['retry','closure_sync','new_revision'])","for(const kind of ['deadline_rejection'])")
source=source.replace('completed:true,trials:9','completed:true,trials:3')
source=source.replace('node research/collegehubs/v2/browser/run.cjs','node research/collegehubs/v2/deadline-followup/browser.cjs')
(base/'browser.cjs').write_text(source,encoding='utf-8')
print('Created browser.cjs')
