# Paired coordination performance and deadline results

Measured 10 December 2026. This is the full predeclared comparison, not a pilot or a selected subset. Production source and manuscript v4 are unchanged.

## Scope and validity

- 30 burst batches: five pairs at each of 2, 4 and 8 peers per room, 32 callers per batch, 960 measured saves.
- 60 deadline rooms: five pairs at each of six offsets, eight participants per room, 480 final requests.
- Every job had a fresh process/database, identical warmup, paired payloads and recorded launch order. Seed 20261210; arm order alternated across pairs.
- Both separate four-job pilots are retained and excluded. The second pilot validated explicit closure-invocation counting before measured execution.
- The analyzer checks exact acknowledgements, command-correlated commit intervals, final committed revisions/hashes, sealed state, observed closure and matched pair payloads. No issues were reported.

## Burst contention

Mean extra draft attempts per save includes all 160 measured requests per arm/layout. Service timing columns summarize the five batch medians, not 160 independent replications.

| Peers/room | Arm | Saves | Extra draft attempts / save | Median of batch service medians, ms (range) |
|---:|---|---:|---:|---|
| 2 | R-WRITE | 160 | 0.8125 | 326.283 (268.503--336.665) |
| 2 | C-READ | 160 | 0.0000 | 273.850 (234.278--288.579) |
| 4 | R-WRITE | 160 | 2.2125 | 358.052 (339.972--376.159) |
| 4 | C-READ | 160 | 0.0000 | 282.816 (273.164--330.813) |
| 8 | R-WRITE | 160 | 4.9000 | 414.114 (373.895--469.294) |
| 8 | C-READ | 160 | 0.0000 | 272.018 (253.775--286.315) |

| Peers/room | Candidate minus control: median paired extra-attempts/save difference (range) | Candidate minus control: median paired service-median difference, ms (range) |
|---:|---|---|
| 2 | -0.7812 (-0.9062---0.7500) | -58.279 (-63.634--20.076) |
| 4 | -2.1875 (-2.3750---2.0938) | -77.810 (-99.240---27.239) |
| 8 | -4.9062 (-5.0000---4.7812) | -141.503 (-203.308---101.876) |

Negative paired differences favor the candidate for that measure; positive differences favor the control. The full five pairs per layout, all-service retry denominators, batch p90/p95 and command counts are in batches.csv and paired-differences.csv. Zero observed retries would describe these runs, not guarantee absence of contention. No scaling law or significance test is inferred.

## Deadline refusals and closure

Each row is five rooms, 40 requests. Per-room refusals are shown in repetition order. Closure delay is first observed complete disclosure minus estimated deadline, including polling; it is not a database commit timestamp.

| Target offset, ms | Arm | Refused / 40 | Refused in each room / 8 | Closure observation median, ms (range) | Extra closure callbacks / calls |
|---:|---|---:|---|---|---|
| -2000 | R-WRITE | 0 | 0, 0, 0, 0, 0 | 87.357 (84.236--93.506) | 0 / 50 |
| -2000 | C-READ | 0 | 0, 0, 0, 0, 0 | 87.466 (81.023--96.071) | 0 / 50 |
| -1000 | R-WRITE | 0 | 0, 0, 0, 0, 0 | 85.861 (79.249--96.377) | 0 / 50 |
| -1000 | C-READ | 0 | 0, 0, 0, 0, 0 | 84.482 (77.038--87.791) | 0 / 50 |
| -500 | R-WRITE | 0 | 0, 0, 0, 0, 0 | 82.938 (78.437--93.108) | 0 / 50 |
| -500 | C-READ | 0 | 0, 0, 0, 0, 0 | 79.389 (76.327--91.353) | 0 / 49 |
| -250 | R-WRITE | 0 | 0, 0, 0, 0, 0 | 88.992 (79.231--105.067) | 0 / 50 |
| -250 | C-READ | 0 | 0, 0, 0, 0, 0 | 86.863 (84.170--91.609) | 0 / 50 |
| -100 | R-WRITE | 24 | 3, 5, 6, 5, 5 | 34.213 (30.102--44.475) | 5 / 21 |
| -100 | C-READ | 0 | 0, 0, 0, 0, 0 | 76.361 (29.701--90.576) | 27 / 48 |
| 100 | R-WRITE | 40 | 8, 8, 8, 8, 8 | 85.330 (83.087--92.728) | 0 / 10 |
| 100 | C-READ | 40 | 8, 8, 8, 8, 8 | 83.396 (79.456--91.543) | 0 / 10 |

Closure counts include explicit loop calls and closure attempts initiated by the unchanged service response-snapshot path. These are a controlled +25 ms closure/observer workload, not the production one-second scanner experiment. Removing room writes from saves can change which operation performs closure; do not attribute all closure to the explicit loop.

| Target offset, ms | Candidate minus control: median paired closure observation difference, ms (range) | Paired refusal-count differences |
|---:|---|---|
| -2000 | -3.095 (-6.040--8.265) | 0, 0, 0, 0, 0 |
| -1000 | -1.458 (-19.338--6.353) | 0, 0, 0, 0, 0 |
| -500 | -0.068 (-16.781--12.002) | 0, 0, 0, 0, 0 |
| -250 | -2.234 (-13.459--7.632) | 0, 0, 0, 0, 0 |
| -100 | 43.242 (-6.203--60.474) | -3, -5, -6, -5, -5 |
| 100 | -2.960 (-8.974--6.213) | 0, 0, 0, 0, 0 |

summary.json retains actual dispatch-offset distributions and accepted/refused service-time summaries separately. requests.csv retains each request, its room identifier, response, measured attempts, estimated dispatch offset and accepted draft-commit interval. Accepted-only latency does not describe the paths of refused requests.

## Limits and interpretation

This comparison isolates one implementation difference within the current revised service: shared-room write checks versus read checks, retaining both predicates and transactional sealing of every participant solution. It does not compare unrelated platforms or historical B measurements. All results are synthetic, instrumented and single-host; repeated requests within a room share resources. Five paired repetitions support descriptive within-host differences, not deployment-scale throughput or educational claims.

The candidate passed earlier bounded correctness tests, but that does not prove correctness for all schedules. Its stale-save rejection code differed in one tested scenario. These performance results do not authorize production replacement. A manuscript revision must report the observed cost/refusal/closure tradeoffs together, including results that do not favor the candidate.

## Reproduction and preservation

Run the preserved analyze-performance.py on this run directory to regenerate analysis.json and the three CSV tables; run report-performance.py to regenerate this report and summary.json. Original protocol, source lock, planned jobs, run-time source copies, raw observations, both pilots and setup notes remain preserved. Archive integrity and same-host reanalysis are not independent-machine replication. Notion was unavailable; records are maintained in the repository.

## Boundary tradeoff and commit observations

At the -100 ms target, the candidate accepted 40/40 requests versus 16/40 for the control. However, its median first-observed complete closure was 76.361 ms after estimated expiry versus 34.213 ms for the control. Extra closure callbacks were 27 across 48 calls for the candidate versus 5 across 21 calls for the control. This is a measured tradeoff, not an across-the-board improvement. Different accepted populations and response-triggered closure paths complicate causal attribution of closure cost.

Accepted-only service p95 at this offset was 146.767 ms for the candidate (40 accepted requests) and 121.976 ms for the control (16 accepted requests). These are differently selected populations, not matched per-request latency comparisons.

R-WRITE: 175 accepted draft-commit command brackets were wholly before estimated expiry, 1 straddled it, and 0 were wholly after. Exact request IDs, command-offset estimates and clock RTTs for non-before brackets are in summary.json. A straddling driver-command bracket does not establish which side of the deadline the database commit occurred.
C-READ: 199 accepted draft-commit command brackets were wholly before estimated expiry, 1 straddled it, and 0 were wholly after. Exact request IDs, command-offset estimates and clock RTTs for non-before brackets are in summary.json. A straddling driver-command bracket does not establish which side of the deadline the database commit occurred.

These are post-hoc interpretations of the full recorded run, not extra experiments or a change to the frozen analysis. They must remain separate from the earlier ordinary timing run, which had different observed brackets.
