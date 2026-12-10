from pathlib import Path
root=Path(__file__).resolve().parents[4];base=Path(__file__).parent
source=(root/'research/collegehubs/v2/boundary/run.cjs').read_text()
source=source.replace("path.join(__dirname,'runs',","path.join(__dirname,'timing-runs',")
source=source.replace('await editing();await offsets();await natural();','await offsets();')
needle="await mongoose.connect(repl.getUri(),{dbName:"
assert needle in source
source=source.replace(needle,"await mongoose.connect(repl.getUri(),{monitorCommands:true,dbName:")
needle="write('mongodb-build.json',"
assert needle in source
instrument=r'''const commitRequests=new Map(),client=mongoose.connection.getClient();
 client.on('commandStarted',e=>{if(e.commandName!=='commitTransaction')return;const context=contexts.getStore();if(!context)return;commitRequests.set(e.requestId,context.operationId);events.push({operationId:context.operationId,kind:'commit_command_started',requestId:e.requestId,monoMs:performance.now()});});
 for(const [name,kind] of [['commandSucceeded','commit_command_succeeded'],['commandFailed','commit_command_failed']])client.on(name,e=>{if(e.commandName!=='commitTransaction')return;const operationId=commitRequests.get(e.requestId);if(!operationId)return;events.push({operationId,kind,requestId:e.requestId,monoMs:performance.now(),durationMs:e.duration});commitRequests.delete(e.requestId);});
 '''
source=source.replace(needle,instrument+needle)
source=source.replace('node research/collegehubs/v2/boundary/run.cjs','node research/collegehubs/v2/deadline-followup/timing.cjs')
(base/'timing.cjs').write_text(source,encoding='utf-8')
print('Created timing.cjs')
