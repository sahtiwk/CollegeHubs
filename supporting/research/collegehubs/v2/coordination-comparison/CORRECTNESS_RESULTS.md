# Coordination comparison: guards and adversarial correctness

Measured 10 December 2026. Research-only R-WRITE and C-READ variants; production source and manuscript v4 remain unchanged. These are bounded correctness observations, not a performance result or exhaustive proof.

## Guard suite

Both arms passed all 11 tests in the unchanged `tests/guards/study-room.test.js`. The preload was verified in four processes per arm: the guard process and three actual Core subprocesses. Every load used that arm's recorded source hash. This prevents accidentally attributing control-only socket/restart tests to the candidate.

[Guard records](guard-runs/2026-12-10T05-56-18-991Z) contain TAP output, stderr, loader copies, source hashes and exit statuses. R-WRITE hash: `e3c21aa162891511e4d0138f5966f83f46166fb17fffe60f1c2407ff1274cb7a`; C-READ hash: `4430b95dfac998d0ad7050509053e6a7354cad85677a2628bfef8147ba0a01d0`.

## Adversarial scenarios

The predeclared eight scenarios ran three repetitions per arm: 48 trials, each using a fresh room with eight service-acknowledged initial drafts. The [race records](race-runs/2026-12-10T05-59-43-230Z) retain instrumented source, exact planned order, hooks, command events, returned outcomes, committed-save records, observer snapshots and final state.

| Scenario | R-WRITE, three repetitions | C-READ, three repetitions |
|---|---|---|
| C1: competing payloads at one revision | One accepted; other DRAFT_CONFLICT | Same |
| C2: closure completes while an old save is held before its solution write | Intended ordering blocked within the 5-second barrier window; after release save returned STUDY_CLOSED and closure completed | Intended ordering reached; closure completed first, stale save returned DRAFT_CONFLICT |
| C3: save held after solution update across expiry | Save refused with STUDY_CLOSED; closure retained the prior revision | Same |
| C4: save held after final check across expiry | Save accepted; closure sealed its new revision | Same |
| C5: closure held after uncommitted room transition | Observer saw active/unsealed state; save refused; review read completed after release | Same |
| C6: exception after first sealing write | Entire close rolled back; retry sealed all drafts once | Same |
| C7: submission races a new save | One valid winner; submitted revision preserved when submission won | Same |
| C8: actual HTTP response dropped after successful save | Exact latest replay recovered; superseded replay conflicted | Same |

**45 intended schedules were reached; three R-WRITE C2 schedules were blocked.** Blocked schedules are not reported as completed stale-snapshot tests. All 48 final rooms were in review with closeCount=1 and eight sealed solutions: 384 final solution records matched independently reconstructed committed-write histories and stored content hashes.

The observer recorded 756 snapshots for R-WRITE and 227 for C-READ through a separate connection, reading the room and solutions in one snapshot transaction. None showed a review room with partial sealing or an active room with sealed drafts. The different observation counts reflect test duration, including the deliberately held/blocked C2 cases; they are not latency benchmarks or reliability denominators.

In C8, a local HTTP server called the real service and destroyed its response after successful completion. All six clients observed transport rejection. The final-state oracle included that known committed operation even though its response was deliberately lost. This is controlled response loss, not an arbitrary external network failure. No background award-worker comparison was run in this harness.

## Verification

The prospective [analyzer](analyze-races.py) reported 48 trials, three blocked schedules and no issues. A separate [artifact and ordering audit](audit-correctness.py) checked the frozen run input hashes, complete scenario matrix, child exits, guard-loaded variants, returned content against committed records, selected hook orderings, submission freeze and expected response-loss prerequisites. It also reported no issues. The added audit was written after execution began and did not alter the prospective analyzer or raw observations.

Reproduce from the repository root:

```powershell
python research/collegehubs/v2/coordination-comparison/analyze-races.py research/collegehubs/v2/coordination-comparison/race-runs/2026-12-10T05-59-43-230Z
python research/collegehubs/v2/coordination-comparison/audit-correctness.py research/collegehubs/v2/coordination-comparison/race-runs/2026-12-10T05-59-43-230Z research/collegehubs/v2/coordination-comparison/guard-runs/2026-12-10T05-56-18-991Z
```

The original source lock still matches production and the prospective specification. Per-run manifests preserve the files as measured and analyzed. No correctness run was discarded or rerun to obtain a different outcome.

## Interpretation and next step

C-READ is a viable candidate for the tested cases. The overlapping solution writes prevented the exercised stale save from replacing a sealed draft without requiring that save to write the shared room record. This does not prove the room write is universally unnecessary: the design's immutable active membership/deadline and all-solutions transactional closure assumptions still apply. API outcomes are not identical in C2 (DRAFT_CONFLICT versus STUDY_CLOSED); both are refusals, but that distinction must remain visible when discussing user recovery.

Next execute the predeclared paired contention batches and deadline/closure workloads. Measure both save cost and closure delay; do not infer performance from the deliberately blocked correctness schedules. Production replacement, claims of general equivalence, new browser behavior claims, independent-machine replication and public deposit remain outside these results. Update the paper only after the comparison evidence is assembled.

Notion was unavailable; the durable record is maintained in this repository.
