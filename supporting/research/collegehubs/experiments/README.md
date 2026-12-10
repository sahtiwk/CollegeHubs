# Reproducing the CollegeHubs experiments

## Recorded run

The completed workload/ablation run is `runs/2026-12-08T06-30-37-936Z/`.
`completion.json` identifies successful completion. `observations.jsonl` contains raw observations, and `environment.json` records the hardware, software, source hashes, and Git baseline. The `without_*.js` files are generated, intentionally weakened service variants; they never replace production files.

The earlier `runs/2026-12-08T06-23-26-881Z/` failed before collecting measurements because local loopback connections were denied by the sandbox. It is retained, not pooled with the successful run. Its harness precedes the timing-buffering corrections.

The separate `guards-2026-12-08T11-40-13-306Z.tap` records the existing regression suite: 11 reported checks passed, no failures or skips. Its companion JSON records the command, completion time, and exit code. Test counts include nested checks.

## Run from the extracted source root

Requirements: Node.js 24.12.0, npm, locked dependencies (`npm ci`), and permission to start a local MongoDB 7.0.14 process and connect over loopback. The fixture can download the MongoDB binary if it is not cached. It always creates its own one-member replica set and disposable database; it does not accept a production database URI.

```powershell
node research/collegehubs/experiments/run.cjs
node research/collegehubs/experiments/run-guards.cjs
```

Run these sequentially; avoid unrelated workloads during timing. Each invocation preserves its own timestamped observations. The source snapshot is intentionally limited to the test/service dependencies, not a complete application deployment. Literal import checks are recorded in the audit directory. An extracted archive without `.git` records unavailable Git metadata rather than silently assigning a revision to modified files; file hashes remain available.

## Protocol and interpretation

- One warmup room is excluded. Three repetitions rotate 1, 4, and 16 rooms with eight unique users per room, each saving one 1024-byte source at revision one. That is 504 measured saves and 63 rooms.
- Timing spans actual service invocation through its returned snapshot, not HTTP or browser latency. Logging waits until the timed batch finishes. Verification reads occur after all timed closure calls.
- Workload expiry is accelerated through fixture database writes, followed by direct `closeDue` calls. These timings do not measure the periodic scanner or naturally elapsed classroom sessions.
- Ten paired trials per scenario compare the full implementation with one intentionally weakened variant. Scenario order alternates between variants. These are explanatory ablations, not comparisons with published platforms.
- Revision ablation removes both stale-revision checks and the revision predicate; two conflicting requests compete for revision one.
- Deadline ablation removes the final save fence. The fixture sets a 500 ms deadline and delays the solution-update return by 650 ms. Instrumentation checks that the injection executed once.
- Closure ablation removes the transaction around closure. An exception follows the first solution save, and state is inspected before and after retry.
- Assertions enforce scenario setup and identify unexpected outcomes. A failed run must be inspected and retained, not silently discarded or presented as successful.

## Recompute the paper results

```powershell
python research/collegehubs/analyze_results.py research/collegehubs/experiments/runs/2026-12-08T06-30-37-936Z
python research/collegehubs/write_results_sections.py
python research/collegehubs/revise_manuscript.py
```

The independent analyzer reads raw JSONL, verifies revision/hash/closure invariants and trial denominators, and computes nearest-rank percentiles. It generates `analysis.json` and the latency figure. Its assertions are specific to the reported successful run; unexpected results require scientific review and revised interpretation, not forced replacement with expected numbers.

Limitations: one local host and database member; short fixed-size synthetic bursts; controlled schedules; no database-host loss, multi-node failover, sustained traffic, student participants, or learning outcomes. The local artifact is not a permanent public deposit.
