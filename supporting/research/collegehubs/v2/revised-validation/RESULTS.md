# Revised implementation validation

Completed 9 December 2026. Source is the frozen working tree in source-snapshot.zip and source-manifest.json, not merely the base Git commit. All 138 captured files matched their pre-run hashes after completion.

## Results

- Ordering sweep: 30 trials, 21 accepted saves and 9 closed-room refusals. All ten condition outcomes match the original sweep. No final-state or exact-acknowledgement issues.
- Editing: 600 successive edits with exact acknowledgements; 34 total boundary rooms and 272 sealed drafts matching latest exact acknowledgements. No invariant violations or ambiguous outcomes. All 272 postclosure identical replays succeeded.
- Natural five-minute room: original deadline retained; five final saves accepted and three refused. Estimated dispatch offsets of refused calls were 14.93, 108.34, 265.36 ms after expiry.
- Recovery: 12 scanner/restart trials, 30 HTTP response-loss trials, 192 authorization cases. All 258 recorded checks passed; independent analyzer reported no issues.
- Revised Study Rooms guard suite exited successfully; full TAP output retained in guards.tap.

## Deadline cohorts

| Planned offset (ms) | Accepted | Refused |
|---|---:|---:|
| -2000 | 24 | 0 |
| -1000 | 24 | 0 |
| -500 | 24 | 0 |
| -250 | 24 | 0 |
| -100 | 15 | 9 |
| 100 | 0 | 24 |

The revised -100 ms condition accepted 15/24, compared with 14/24 in the original run. Other cohort totals agree. These are separate executions, not a controlled performance comparison or estimates of fairness. Both runs retained the last exact acknowledged draft at closure.

## Interpretation

The revised implementation now has direct evidence for the repeated-edit, ordering, response-loss, scanner and access scenarios, beyond the earlier focused restart comparison and guards. The source-version objection is reduced for these executed tracks. The original profiling, browser and ablation results remain attached to the original source. This validation does not transfer their measurements automatically.

The recovery harness uses createApp, realtime and the scanner, omitting the award worker. It therefore tests scanner backlog and API/socket behavior, not award-backlog drain capacity or full-entry-point restart latency. Those follow-ups remain open, as do default-transaction-lifetime sensitivity, direct ordinary check-to-completion timing, a current-source deadline-rejection browser case and a fresh-extraction replay of the final combined artifact.

## Files

- [Frozen protocol](PROTOCOL.md), [source manifest](source-manifest.json), [working-tree patch](implementation.patch).
- [Machine-readable validation](validation.json), [sweep analysis](sweep-analysis.json).
- Boundary run: `research/collegehubs/v2/boundary/runs/2026-12-09T15-59-03-980Z`.
- Recovery run: `research/collegehubs/v2/recovery/runs/2026-12-09T16-06-26-713Z`.
- [Original profiling cost analysis](baseline-profile-cost.json) and [figure](baseline-profile-cost.png) retain the original-source attribution. The figure uses the arithmetic median of each batch's 32 successful durations; the original harness's p50 field used nearest rank. They are explicitly different quantile conventions.
- [Review actions](REVIEW_ACTIONS.md), [contract matrix](CONTRACT_MATRIX.md).

This is a local evidence addendum, not a public deposit. No manuscript was changed during validation. Notion was unavailable; this record is saved in the repository only.
