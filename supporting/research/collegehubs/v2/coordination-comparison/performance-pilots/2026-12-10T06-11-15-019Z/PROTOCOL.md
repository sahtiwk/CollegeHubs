# Prospective coordination-comparison protocol, version 1

Specified 10 December 2026 before implementing or measuring C-READ. Read DESIGN.md and source-lock.json together with this protocol. Changes after pilot observations must be dated, retain earlier versions and explain their reason. No results exist yet.

## 1. Scope and source freeze

Compare R-WRITE and C-READ as defined in DESIGN.md. Pin MongoDB 7.0.14, the current dependency lock, effective feature compatibility version, transaction lifetime, transaction options, connection pool settings, Node and Mongoose/driver versions. Capture OS/CPU, process command, source and harness hashes, fixture seed, planned order, actual invocation times, workload labels and all failures. Record actual database parameters rather than assuming defaults. Use a single-member local replica set for both arms; this does not test distributed failover.

Use synthetic identities and dedicated databases. No production account or database changes. All generated service copies and instrumentation remain research-only. Do not edit the current paper to imply this protocol has run.

## 2. Prerequisite gates

Before measured batches:

1. Verify source-lock hashes and generate the exact variant patch. Confirm only the deadline-check implementation differs, apart from identical instrumentation.
2. Run a pinned-stack time probe: start a snapshot transaction before a short fixture deadline, execute the read predicate, wait beyond that deadline, execute it again in the same transaction. Record server-evaluated times from separate commands, flags and outcomes. Run both arms and three fresh transactions each. Expect the second predicate to reject; a mismatch blocks performance interpretation and triggers a documented design review.
3. Run the existing Study Rooms guard suite against each arm through isolated loaders/processes, retaining TAP output. Do not weaken assertions to accommodate the candidate. The runner's exact entry point and hooks must be recorded before execution.
4. Verify command capture distinguishes room reads from room writes and draft-callback attempts from all service transaction callbacks. Check that client-returned revision/source hashes agree with independent persisted state. A pilot is setup evidence, excluded from measured batches and retained separately.

## 3. Correctness before performance

Run each of these eight scenarios in three paired repetitions: 8 scenarios x 3 pairs x 2 arms = 48 trials. Each trial uses a fresh eight-participant room with exact initial acknowledgements. Barrier hooks establish order; wall-clock sleeps alone do not establish a race. Capture hook acknowledgements and transaction attempt identities.

| ID | Forced scenario | Required observation |
|---|---|---|
| C1 | Two different payloads propose the same next revision for one participant | At most one payload is accepted at that revision; persisted content matches the winner |
| C2 | Save holds an old solution/room snapshot before its solution update; competing closure is allowed to commit | Old save cannot overwrite a sealed solution; record any conflict/retry and final outcome. R may block the competing close at its room write; do not wait indefinitely for that impossible ordering |
| C3 | Save pauses after its solution update; closure attempts to seal the same solution, then save resumes | Final state corresponds to a valid serialized outcome; no acknowledged revision lost and no partial disclosure |
| C4 | Save pauses after its final check; closure starts after expiry; release save | Admission is distinguished from commit timing; eventual closure contains the committed revision if accepted |
| C5 | Closure pauses after its room transition but before solution sealing; another connection attempts save and review reads | No externally observed review state with a partially sealed participant set; uncommitted room state remains private |
| C6 | Closure throws after sealing its first solution, then retries | Failed transaction leaves no partial room/solution transition; subsequent closure completes once |
| C7 | Early submission races a new save for the same participant | One valid revision order; an acknowledged frozen revision cannot subsequently be overwritten |
| C8 | Suppress a response after a confirmed save commit, close, replay exact request; separately replay an older revision after advancement | Current identical replay returns its exact revision/content; superseded replay conflicts and preserves newer work |

For C2/C3/C5 record separately whether the intended ordering was reached. A blocked ordering in one arm is an observation, not an invariant failure and not permission to substitute an easier schedule silently. Barrier wait deadline is 5 seconds; release held operations and retain the trace when it expires. Whole-trial watchdog is 90 seconds. Timeouts and incomplete schedules are reported, not counted as passing correctness evidence. No force-kill recovery claim is made by the injected exception in C6.

Observe room state and the participant solution set in a **single observer snapshot transaction**. Separate queries could span a legitimate closure and create a false partial-state report. Polling supplies observed states, not continuous visibility proof. Record final database state, closure count, source hashes, frozen flags and distinct returned payloads per revision. Maintain a committed-operation ledger separately from received acknowledgements: a response can be lost after a legitimate commit, so the last received acknowledgement alone is not always the final-state oracle. Isolate the response-loss case's known commit from unresolved network failures.

Preserve all validity failures. Do not present performance improvements as equivalent correctness if an invariant fails. Exploratory diagnosis can continue under a distinct label, without merging it into confirmatory batches.

## 4. Paired contention batches

Only after prerequisite gates and correctness inspection. Fix 32 simultaneous callers, distributing them across 16x2, 8x4 and 4x8 room/participant layouts. Five paired repetitions per layout yield 30 batches, 960 measured saves total. Use one measured next-revision save per caller, the same 1024-byte UTF-8 fixture payload family and a deadline at least 30 seconds beyond planned dispatch. Verify this budget before each batch; report unexpected expiry separately.

Use a fresh process and isolated database per arm/batch, equal warmup and identical seeded input generation. Rotate layout order deterministically; alternate R-WRITE/C-READ order across paired blocks. Persist the entire schedule before measurement with seed 20261210. Three/five repeated batches do not justify treating individual requests as independent replications.

Primary cost measure: extra draft-transaction callback attempts per measured save. Also report all-service extra attempts per observed transaction invocation, service latency median/p90/p95, matched draft-commit intervals, command counts, response status, elapsed batch duration and final-state validation. Report denominators as measured: do not hardcode 96 invocations for a path that may differ. Keep all failures in the denominator and distinguish rejected requests from successful latency samples. Nearest-rank percentiles and arithmetic medians match the supplement.

Report every paired batch and within-pair differences by layout. No universal per-peer law, scaling exponent, maximum throughput or unplanned significance threshold. No historical B/R run is a paired control for these batches.

## 5. Deadline and closure tradeoff

Use six target dispatch offsets [-2000, -1000, -500, -250, -100, +100] ms, eight participants, five fresh rooms per offset per arm: 60 rooms and 480 final requests. Seed and persist the paired room/participant schedule before execution. Acknowledge initial revisions before scheduling the final saves; respect existing per-user rate limits. Record actual dispatch offsets against database-clock samples, sample RTT, per-save attempts, check results, commit-command boundaries and response times. Accepted and refused distributions remain separate. Group reporting by room; do not fit a universal refusal curve.

For these scheduled fixtures, invoke the same explicit closure loop in both arms starting at estimated deadline +25 ms and every 25 ms after the preceding invocation finishes, with at most one close call in flight. Observe from an independent snapshot transaction at the same cadence. Retain all actual schedule times. Reads may also initiate closure through the unchanged service snapshot path; record those triggers instead of attributing every closure to the explicit loop. Stop after observing complete closure or 90 seconds; this is a controlled closure workload, not the production scanner interval experiment.

Report first observed complete-disclosure delay as an observation upper bound, closure callback retries, and final sealing correctness. Removing contention from saves could shift cost to the transaction that seals all solutions. A faster save result alone is incomplete without this measurement.

## 6. Output and decision rules

Each run must retain protocol/source/harness copies, environment and database parameters, planned order, raw requests/events, successful and failed command correlations, exact payload hashes, observer snapshots, final-state records, completion/failure files and an independent analyzer. Never overwrite run directories. Preserve negative results and harness amendments. Hash all artifacts and compare source files after execution.

Declare C-READ a viable candidate only for exercised cases after semantic checks pass. Report its observed paired cost differences whether positive, zero or negative. Do not replace production or revise manuscript conclusions based on this specification alone. Pause-length threshold exploration, public deposit, production deployment and independent-machine replication are outside this protocol.

Implementation order: isolated variant loader and source checks; pinned-stack time probe; correctness hooks/analyzer and guard adaptation; correctness execution; performance harness and paired schedule; measured cost/deadline execution; independent analysis; then manuscript revision. Source/harness amendments discovered during implementation must be recorded before their affected measured runs.
