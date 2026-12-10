# Award backlog and default-lifetime restart follow-up

Specified 9 December 2026 before execution. Production sources remain unchanged. Each track captures source/harness hashes, raw observations and failures; original evidence remains separate. Run one database workload at a time on synthetic local fixtures.

## Award backlog

Backlogs: 10, 40 and 100 pending awards, three repetitions of normal and stalled conditions (18 trials). Rotate backlog order across repeats and reverse condition order on even repeats. Every participant has a distinct synthetic identity; two participants per room. Seed initial private drafts through fixture insertion, then save another revision through the real service for the first and last monitored solutions. Seal all rooms through the actual closure service before starting the production Core entry point. Thus only the two monitored revisions are API acknowledgements; the remaining drafts are fixtures.

Activate real native award rules before closure. The child runs ordinary Core startup, HTTP routes, scanner and award worker. In the stalled condition only, wrap the native scorer for the first award: while the child has been alive for less than 15 seconds, wait two seconds and throw a synthetic error. Record each reached hook. This is a bounded application-callback stall plus failure, not database failover or a permanent lock. After the window, call the original scorer. No production file is edited. The normal condition has no scorer wrapper.

From child launch, observe listener readiness, pending counts, and time to all awards settled. Poll direct database state and serially GET both monitored drafts about every 250 ms after the previous cycle. Record response duration/status/hash/revision and pending/settled status. End two seconds after observed full settlement, or at 90 seconds. HTTP calls time out at five seconds. Report actual sampling intervals; these are low-rate read probes, not a throughput benchmark. Assert all monitored reads preserve the acknowledged source/revision, every sealed source/hash remains unchanged, and exactly one native fact and Aura event exists for each expected award. Retain timed-out or failed trials. Record final pending entries explicitly. A stalled trial must reach its hook or it is a setup failure.

Query transactionLifetimeLimitSeconds from the running database; do not override it in this track. Direct fixture creation and closure are outside the timed drain window. Each trial uses a fresh database on one disposable MongoDB 7.0.14 replica-set member. Kill the child only after final observation; dispose of the replica-set fixture after the entire track. Source before/after hashes must agree.

## Restart at database default lifetime

Repeat the previously executed paired restart method, three trials per version, reversing order for pair two. Launch the production Core entry point from the original extracted baseline and current revised source. Pause the scorer after the native fact insert, verify invisibility and pending status, terminate Core, and restart with the retained database. Keep the separate overdue room and exact-once final fact/event checks.

Do not pass a transaction lifetime override. Query its effective value and record it. Increase the replacement-process observation deadline from 40 to 180 seconds prospectively because the earlier 12-second override is absent. Keep the original 12-second hook-entry deadline, 40 ms polling and request timeouts. Record listener readiness, authorized draft retrieval, overdue closure and award settlement separately. Preserve failures and incomplete outcomes; do not increase samples after inspecting results. The earlier 12-second run remains a separate sensitivity condition; absolute times are descriptive and cannot isolate lifetime from all run-to-run variation.

## Reporting

Use raw per-trial results and ranges/medians by condition. Verify source provenance and recompute checks from captured final rows and HTTP observations. No classroom, deployment-capacity, multi-node-durability or universal recovery-time claim follows. Do not update the manuscript until analysis is complete. Notion was unavailable; this protocol is saved locally.
