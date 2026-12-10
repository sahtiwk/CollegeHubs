// Minimal Core composition using production routes/realtime/scanner, no dotenv or unrelated workers.
const mongoose = require('mongoose');
const path = require('node:path');
const root = path.resolve(__dirname, '../../../..');
(async () => {
  mongoose.set('autoCreate', false).set('autoIndex', false);
  console.error(new Date().toISOString(), 'fixture-stage connecting');
  await mongoose.connect(process.env.RESEARCH_MONGO_URI, { dbName: process.env.RESEARCH_DB, maxPoolSize: 10, waitQueueTimeoutMS: 5000 });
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
    if (message === 'stop') { await stop(); io.close(async () => { await mongoose.disconnect(); process.exit(0); }); }
  });
})().catch(error => { process.send?.({ ready: false, name: error.name, message: error.message }); process.exit(1); });
