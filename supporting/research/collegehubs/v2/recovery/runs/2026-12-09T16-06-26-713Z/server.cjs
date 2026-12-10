// Minimal Core composition using production routes/realtime/scanner, no dotenv or unrelated workers.
const mongoose = require('mongoose');
const path = require('node:path');
const root = path.resolve(__dirname, '../../../..');
(async () => {
  mongoose.set('autoCreate', false).set('autoIndex', false);
  console.error(new Date().toISOString(), 'fixture-stage connecting');
  await mongoose.connect(process.env.RESEARCH_MONGO_URI, { dbName: process.env.RESEARCH_DB, maxPoolSize: 10, waitQueueTimeoutMS: 5000, monitorCommands: true });
  const outstanding=new Map(),client=mongoose.connection.getClient();let started=0,completed=0,failed=0;
  const diagnostic=value=>console.error(JSON.stringify({utc:new Date().toISOString(),fixtureDiagnostic:true,...value}));
  client.on('commandStarted',event=>{started++;const command=event.command;outstanding.set(event.requestId,{command:event.commandName,collection:command.find||command.aggregate||command.insert||command.update||command.delete||null,start:Date.now()});});
  const finish=(event,error)=>{const prior=outstanding.get(event.requestId);outstanding.delete(event.requestId);if(error)failed++;else completed++;if(error||event.duration>1000)diagnostic({kind:'command_finished',command:event.commandName,collection:prior?.collection,durationMs:event.duration,error:error?{name:event.failure?.name,code:event.failure?.code,labels:event.failure?.errorLabels}:null});};
  client.on('commandSucceeded',event=>finish(event,false));client.on('commandFailed',event=>finish(event,true));
  const heartbeat=setInterval(()=>diagnostic({kind:'command_heartbeat',started,completed,failed,outstanding:[...outstanding.values()].map(({start,...entry})=>({...entry,ageMs:Date.now()-start}))}),5000);heartbeat.unref();
  const app = require(path.join(root, 'services/core/app')).createApp();
  console.error(new Date().toISOString(), 'fixture-stage scanner-start');
  const stop = await require(path.join(root, 'services/core/services/studyDeadlineService')).start(event => app.locals.publishStudy?.(event));
  const server = app.listen(0, '127.0.0.1');
  console.error(new Date().toISOString(), 'fixture-stage scanner-ready');
  await new Promise(resolve => server.once('listening', resolve));
  const io = require(path.join(root, 'services/core/realtime')).attachRealtime(server, app);
  const rooms = await mongoose.connection.collection('studyrooms').countDocuments({ status: 'review' });
  const readyDbTime = (await mongoose.connection.db.command({ hello: 1 })).localTime;
  process.send({ ready: true, port: server.address().port, reviewAtReady: rooms, readyUtc: new Date().toISOString(), readyDbTime });
  process.on('message', async message => {
    if (message === 'stop') { await stop(); clearInterval(heartbeat); io.close(async () => { await mongoose.disconnect(); process.exit(0); }); }
  });
})().catch(error => { process.send?.({ ready: false, name: error.name, message: error.message }); process.exit(1); });
