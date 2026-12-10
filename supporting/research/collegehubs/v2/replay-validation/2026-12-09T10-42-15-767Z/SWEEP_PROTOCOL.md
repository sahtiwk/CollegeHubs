# Save/closure ordering sweep (specified before execution)

This follow-up is distinct from the original boundary workload. It varies the injection position rather than claiming that repeating one position covers concurrency.

Five positions are exercised: before the first admission check; after the first check; after the solution update but before the final check; after the final check but before commit; and after transaction completion but before returned snapshot. Each is crossed with delays 0 and 650 ms, in three seeded randomized condition orders (30 trials). Each fresh eight-person room first records revision one for the writer, then waits 1.1 s to avoid draft throttling. A fixture deadline is set 500 ms ahead. The writer requests revision two, while a separate closure call is scheduled from a database-clock sample for deadline + 25 ms. After both calls settle, closure is retried and all stored drafts are inspected.

The in-memory source copy adds awaited hook calls only at the declared positions. The hooks implement deliberate fault-schedule intervention, so this is not a production latency benchmark. The original source, transformed source, exact transformation anchors, seed, observed hook events, request outcomes, and final hashes are retained. Production files are unchanged.

The test does not assume every post-deadline response is a violation. A delay after the final successful check can legally lead to a later commit and response. That is an explicit outcome category. Before/after-first-check and after-update delays test whether the subsequent admission check rejects the new draft. The scheduled closure may wait on the writer's transaction and be retried by the database driver; record actual events rather than claiming a prescribed internal interleaving occurred.

Outcomes: initial saved hash/revision; whether the selected hook was reached; save response/error; transaction attempt and hook counts; closure call outcome; final room status/count; sealed solution count; final writer revision/hash; and last exact acknowledged revision/hash. An unexpected successful or rejected operation is retained and described. A final acknowledgement mismatch is a candidate violation requiring investigation, not grounds to drop a run. Setup failure and unreached hook are recorded as invalid scenario execution, separate from domain failure.

Seed: 20261209. Sample counts fixed before execution. No classical reliability/fairness inference; report covered intervention positions and observed event orderings, not exhaustive schedule coverage.
