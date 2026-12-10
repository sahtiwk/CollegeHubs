# Coordination comparator: implementation and time-check results

10 December 2026. The research-only comparator is implemented. The current paper v4 and production source files are unchanged. This report records a prerequisite, not the 48-trial correctness comparison or a performance finding.

## Implemented variant

[variant.cjs](variant.cjs) verifies the prospective source/specification hashes, generates R-WRITE unchanged and C-READ with the room eligibility update replaced by a session-scoped read. Both retain all four check call sites: two in save, two in submit. The only additional candidate edit corrects the locking comment. [Exact patch](time-runs/2026-12-10T05-46-10-366Z/variant.patch).

The probe exposes the actual private check through an identical research-only export in each variant. Separate child processes and disposable MongoDB 7.0.14 replica sets ran three fresh transactions per arm. Minimal directly inserted room fixtures isolate the time predicate; no full save, submission or closure was exercised.

## Observed outcomes

| Arm | Repetition | Before expiry | After expiry | Fence inside transaction | Fence after abort |
|---|---:|---|---|---:|---:|
| R-WRITE | 1 | Accepted | STUDY_CLOSED | 1 | 0 |
| R-WRITE | 2 | Accepted | STUDY_CLOSED | 1 | 0 |
| R-WRITE | 3 | Accepted | STUDY_CLOSED | 1 | 0 |
| C-READ | 1 | Accepted | STUDY_CLOSED | 0 | 0 |
| C-READ | 2 | Accepted | STUDY_CLOSED | 0 | 0 |
| C-READ | 3 | Accepted | STUDY_CLOSED | 0 | 0 |

All six trials passed the independent analyzer's checks: first acceptance before the database-observed deadline; server time advanced; second check after the deadline rejected with HTTP status 409 / STUDY_CLOSED; expected transaction-local fence value; no persisted fence increment after deliberate abort; and the expected find/findAndModify command counts. The candidate performed no room findAndModify commands. Aborting these probes tests rollback of their fixture writes, not crash recovery.

The effective transaction lifetime was queried from each server; raw database build and parameter records, driver/Node versions, command events, source copies and output logs are retained in the [successful run](time-runs/2026-12-10T05-46-10-366Z). [Machine-readable analysis](time-runs/2026-12-10T05-46-10-366Z/analysis.json) contains six trials and no reported issues. Input-copy hashes, child exit statuses and completion records were also checked.

## Retained setup failure

The earlier run `2026-12-10T05-45-50-614Z` stopped before trials because driver metadata was resolved from the wrong package location. Resolving it relative to Mongoose fixed the setup error. The failed run remains preserved; it is not counted as a measured semantic failure. See [implementation notes](IMPLEMENTATION_NOTES.md).

## Scope and next gate

These results show that the two check implementations observed deadline passage in the exercised multi-command snapshot transactions. They do not establish candidate safety under stale snapshots, save/closure races, response loss or concurrent writers. No latency or throughput advantage is claimed. Next implement the isolated guard-suite adapter and correctness barriers, then execute the unchanged guards and prospectively specified adversarial scenarios before performance batches.

Notion was unavailable; this research record and source/trace provenance are maintained locally in the repository.

## Subsequent correctness stage

The [guard and adversarial correctness report](CORRECTNESS_RESULTS.md) now records 11 passing guards per arm and 48 race trials, with 45 intended schedules reached and three control schedules blocked. All final states matched committed-write histories. Paired performance measurements remain pending. The prerequisite report above remains unchanged as a historical record.

## Subsequent performance stage

The [paired performance evidence](PERFORMANCE_RESULTS.md) now records all 90 jobs and 1,440 measured saves, separate from both excluded pilots. No analyzer/audit issues were reported; the candidate reduced observed burst retries and near-deadline refusals, with a measured closure-delay/retry tradeoff. Manuscript integration is next; production code remains unchanged.
