const Solution = require('../models/StudySolution');
const Room = require('../models/StudyRoom');
const native = require('./nativeFactService');
const BATCH_SIZE = 10;
const TRANSACTION_TIMEOUT_MS = 1500;

async function settle(id) {
  await native.transaction(async session => {
    const solution = await Solution.findOne({ _id: id, awardStatus: 'pending' }).session(session);
    if (!solution) return;
    const room = await Room.findOne({ _id: solution.roomId, hubId: solution.hubId, status: 'review', participantIds: solution.userId }).session(session);
    if (!room || !solution.source.trim() || !solution.savedAt || solution.revision < 1) throw new Error('Study completion invariant failed');
    const fact = await native.record({
      message: { _id: solution._id, hubId: solution.hubId, authorId: solution.userId },
      type: 'study.completed',
      occurredAt: room.endAt,
    }, session);
    if (fact.eventId !== solution.awardEventId) throw new Error('Study event identity mismatch');
    solution.awardStatus = fact.status;
    await solution.save({ session });
  }, { timeoutMS: TRANSACTION_TIMEOUT_MS });
}

function start() {
  let stopped = false, timer, running, cursor = null, failures = 0;
  const schedule = delay => {
    timer = setTimeout(() => { running = tick(); }, delay);
    timer.unref();
  };
  async function tick() {
    let retry = false;
    try {
      const filter = { awardStatus: 'pending', sealedAt: { $ne: null } };
      if (cursor) filter._id = { $gt: cursor };
      const rows = await Solution.find(filter).sort({ _id: 1 }).limit(BATCH_SIZE).select('_id').maxTimeMS(2000).lean();
      if (!rows.length && cursor) {
        cursor = null;
        return;
      }
      for (const row of rows) {
        if (stopped) break;
        cursor = row._id;
        try { await settle(row._id); }
        catch { retry = true; } // Keep durable pending work and advance to later rows.
      }
    } catch { retry = true; }
    finally {
      if (retry && !failures) console.error('Study award processing deferred; pending records will be retried');
      failures = retry ? Math.min(4, failures + 1) : 0;
      if (!stopped) schedule(Math.min(10000, 1000 * 2 ** failures));
    }
  }
  schedule(0);
  return async () => {
    stopped = true;
    clearTimeout(timer);
    await running;
  };
}

module.exports = { start };
