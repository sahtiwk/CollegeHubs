# Restart recovery after interrupting study award processing

The revised Core returned the acknowledged draft while its study award was still pending in all three crash trials. In the original Core, the first successful draft read came after the award settled in all three trials. All six trials preserved the acknowledged revision and source, closed the separate overdue room once with both drafts sealed, and settled one native fact and one Aura event for the tested award.

| Time after launching the replacement process | Original median (range) | Revised median (range) |
|---|---:|---:|
| HTTP readiness response | 15.968 s (13.696–16.163) | 1.121 s (0.891–1.219) |
| Authorized draft snapshot | 16.000 s (13.739–16.202) | 1.159 s (0.921–1.274) |
| First observation of overdue room closure | 0.958 s (0.953–1.003) | 1.146 s (0.912–1.234) |
| First observation of study award settlement | 15.885 s (13.606–16.059) | 16.109 s (15.768–19.197) |

The change removes award settlement from the path to serving a saved draft. In these trials, award settlement itself was still delayed. Closure of the separate overdue room was observed within 1.234 seconds in all six trials. The observations do not resolve small differences in closure timing.

## Implementation

- Core still waits for essential database initialization and unique indexes. It now starts the listener and attaches realtime without waiting for the scanner's first pass.
- The deadline scanner closes due rooms and publishes closure. Closing a room still seals all its drafts and records durable pending awards in the same transaction. Authorized reads can still close due rooms, and snapshot and comparison responses return the award status currently stored.
- A separate worker processes up to ten pending rows per pass and uses a 1.5-second client-side transaction timeout for each row. It advances its cursor past failures, revisits pending work on later sweeps, and backs off between failed passes up to ten seconds. Stable event identities and transactional updates preserve retry safety. Graceful shutdown stops future passes and waits for active work.
- Deadline admission and draft revision behavior are outside this change. The earlier experiment still supports describing the final deadline check as a precommit admission check.

## Method and limits

Both versions ran the normal Core entry point with synthetic users and MongoDB 7.0.14 on one Windows host. Each trial forced a process exit after a study native fact was inserted but before its transaction could commit. An observer confirmed the fact was invisible and the solution remained pending before the kill. The replacement reused the same database. MongoDB's transaction lifetime was explicitly set to 12 seconds to observe cleanup in a short test. Closure and award times are sampled observations. Three repeats per version on this fixture support the observed ordering and descriptive timings. Production timing, database failover, sustained backlogs, and other interruption points require their own evidence.

## Evidence and reproduction

- [Protocol and replay command](PROTOCOL.md)
- [Raw trial observations](runs/2026-12-09T12-12-24-413Z/observations.jsonl) and [derived results](runs/2026-12-09T12-12-24-413Z/analysis.json)
- [Source hashes and environment](runs/2026-12-09T12-12-24-413Z/environment.json) and [implementation patch](implementation.patch)
- Original source base `2358a9056ab8c25203645540264b0d4feeccdd34`. The earlier archive and interrupted recovery logs continue to document the original revision. The patch applies against its extracted Core sources.
- Revised guard suite `node --test tests/guards/study-room.test.js` passed all 11 reported checks. The regression checks now exercise asynchronous award processing and authorized recovery of overdue rooms.

For the paper, report this as a paired follow-up experiment on a revised implementation. Keep the original startup timeouts, the controlled follow-up, and the measured award settlement times visible. Notion was unavailable. This research record is saved with the repository evidence.
