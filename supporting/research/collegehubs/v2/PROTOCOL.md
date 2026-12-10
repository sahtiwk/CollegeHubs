# CollegeHubs evidence foundation, version 2

Status: prospective local protocol, written before version-2 data collection. Earlier v1 results remain separate. This is not a public preregistration. Any amendments must be dated and explained before subsequent runs; failures and pilot outcomes remain available.

## Scope and execution

Study the implemented private-draft to peer-review transition. Do not change the manuscript while this foundation is being collected. Production behavior is frozen unless a reproducible defect justifies a separately documented fix and before/after evaluation. Experiments use disposable synthetic data only. No new educational-effectiveness or deployment-availability claims follow from these tests.

Only one database workload may run at a time. Root grants an execution lease to each track. Source inspection, research, and analysis can proceed concurrently. Native-process/loopback permission is requested through the execution tool when the sandbox blocks it. Record that distinction in run provenance. Preserve unsuccessful and invalid-scenario runs; never replace measured outcomes with expected ones.

## Invariant and outcome contract

| ID | Contract | Evidence boundary |
|---|---|---|
| R1 | A new accepted revision advances the expected current revision by one; conflicting payloads cannot both satisfy the same expected revision. | Record proposals, returned state and final persisted state; a later snapshot may already contain a newer revision. |
| D1 | A new save whose final database-time admission check fails must not leave its draft update committed. | Admission is not commit/response time. Correlate check, transaction outcome and persisted state. |
| C1 | A completed closure exposes review state with a sealed record for every participant, and one lifecycle closure. | Atomic visibility and state transition, not exactly-once notification delivery. |
| P1 | Private source is disclosed only to its owner before review; later review remains restricted to authorized room participants in the correct Hub. | Test defined identity/session/state combinations; do not claim arbitrary concurrent revocation proof. |
| I1 | Latest identical revision replay does not create another revision. Changed or superseded replays are classified distinctly. | Current-state replay is not a historical request-result ledger. |
| A1 | An acknowledged committed draft remains recoverable after application-process restart with the database retained. | Does not establish database, disk, machine or multi-node durability. |

Progress outcomes: deadline-to-review delay, recovery completion time, accepted/rejected/timed-out requests, error code, latest acknowledged and sealed revision/hash. Fairness analysis conditions on actual observed arrival offset and launch order; it is not a claim of equal educational opportunity.

## Tracks

1. `boundary/`: successive revisions, payload variation, seeded participant order, near-deadline offsets, targeted schedules, and at least one naturally elapsed supported five-minute session. Keep ordinary editing separate from intentional conflicts and rate-limit controls.
2. `recovery/`: actual scanner and startup backlog, committed-response loss/retry, HTTP/socket authorization matrix, and browser behavior only if executed and observed.
3. `profiling/`: fixed-concurrency room-layout comparisons, transaction callback/retry and database-command observations, event-loop/CPU measurements, bounded sustained offered load. Diagnostic instrumentation is not production performance certification.
4. `literature/`: verified primary texts, bibliographic corrections, claim provenance, and contextual system comparison.
5. Root audit: independent raw-data checks, source-hash verification, package extraction/replay, release-readiness ledger, and exact unresolved claims.

## Interpretation rules

- Separate admission rejection from transport uncertainty and per-user throttling.
- Distinguish a dropped request from a committed operation whose response is suppressed.
- Do not divide concurrency by median latency and call it throughput. Use completed operations over declared elapsed observation intervals, reporting queue/drain treatment.
- Room contention is per room; global bottleneck causes require evidence. Compare layouts at fixed concurrency.
- Repeated deterministic schedules establish repeatability, not failure probabilities. Random seeds do not by themselves prove interleaving coverage.
- Direct fixture writes that accelerate deadlines or create backlog must be disclosed. At least one natural-expiry control is kept separate.
- Higher room counts do not imply support for more than eight participants in a room. Public join limits and retrieval limits remain intact.
- Do not invent permission, independent author verification, DOI, public availability, or conference eligibility.

## Completion criteria

Deliver executed scripts and raw observations; independently checked summaries; source/runtime manifests; a verified literature ledger; known limitations and defects; a tested local release candidate with checksum inventory. Publish externally only after inspecting the concrete package and confirming the intended destination/license. No artifact or test suite is described as mathematical proof of all executions.
