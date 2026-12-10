# CollegeHubs timed peer code review

Evidence for *Deadline Admission and Coordination in Timed Peer Code Review*. The data come from synthetic accounts on one Windows host running MongoDB 7.0.14. Each directory name records the UTC run start. Download the whole branch as a ZIP or clone it to inspect the raw files.

| Paper result | Recorded evidence | Calculation |
|---|---|---|
| [Table 1, burst contention](2026-12-10T09-42-18-642Z/RESULTS.md#burst-contention) | [30 burst batches](2026-12-10T09-42-18-642Z/batches.csv) | Filter type to burst. For each arm and room size divide total extra draft attempts by 160 saves. Take the median and range of five batch service medians. |
| [Table 2, deadline admission](2026-12-10T09-42-18-642Z/RESULTS.md#deadline-refusals-and-closure) | [Request records](2026-12-10T09-42-18-642Z/requests.csv) and [batch records](2026-12-10T09-42-18-642Z/batches.csv) | Filter type to deadline. Group five rooms by arm and target offset. Sum acceptances across 40 requests and take the median of five closure observation delays. |
| [Recovery, 60 seconds](2026-12-09T16-22-20-437Z/analysis.json) | [Six observations](2026-12-09T16-22-20-437Z/observations.jsonl) | Median snapshotMs divided by 1000 gives 87.779 seconds for baseline and 1.103 for revised. Award settlement still took about 87 seconds. |
| [Recovery, 12 seconds](2026-12-09T12-12-24-413Z/analysis.json) | [Six observations](2026-12-09T12-12-24-413Z/observations.jsonl) | The same calculation gives 16.000 and 1.159 seconds. |

At the target 100 ms before expiry, the candidate accepted 40 of 40 final saves and the control accepted 16. Median observed closure came later for the candidate, at 76.361 versus 34.213 ms after estimated expiry. Polling and the differing numbers of accepted requests affect this measure.

## Tested implementation

The [original service](code/baseline/studyService.js), [revised service](code/revised/studyService.js) and [read-check candidate](code/C-READ.js) are exact tested snapshots. Compare [original startup](code/baseline/index.js) with [revised startup](code/revised/index.js) and [award processing](code/revised/studyFactService.js). The [recovery environment](2026-12-09T16-22-20-437Z/environment.json) records source hashes. The [variant generator](2026-12-10T09-42-18-642Z/variant.cjs) explains the candidate change. Each of the 90 job folders also contains its own tested service. The application baseline is [2358a9056ab8](https://github.com/sahtiwk/CollegeHubs/tree/2358a9056ab8c25203645540264b0d4feeccdd34).

## Reanalysis

On a disposable copy, from the archive root, run these commands with Python 3. The first regenerates the batch and request records from all 90 measured jobs. The second regenerates the report. Inspect the original [plan](2026-12-10T09-42-18-642Z/plan.json) and [protocol](2026-12-10T09-42-18-642Z/PROTOCOL.md) for scheduling and workload details. The two pilots were excluded. The report describes the wider local study. This release covers the measured paired run and both restart runs. The supporting directory now publishes the other experiments and excluded pilots. The service files are scoped snapshots and running the application requires its dependencies and checkout. The manifest records SHA-256 for the original published files. Regenerated text line endings may differ across operating systems.

    python 2026-12-10T09-42-18-642Z/analyze-performance.py 2026-12-10T09-42-18-642Z
    python report-performance.py 2026-12-10T09-42-18-642Z

## Supporting experiments

[Claim-to-run index and supporting evidence](supporting/README.md) includes boundary, ablation, recovery, browser, backlog, profiling, correctness, pilot and replay records.
