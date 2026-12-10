# Supplementary analysis of preserved research records

Analysis date: 10 December 2026. This is a post-hoc analysis, not a new experiment. The manuscript, raw records and released archives were not changed.

## Reproduce

`python research/collegehubs/v2/supplementary-analysis/analyze.py`

Run from the repository root (or use the absolute script path elsewhere). Standard-library analysis regenerates JSON, CSV and this report. Add `--plots` for the optional PNG figures (requires matplotlib). Input paths and SHA-256 hashes are in analysis.json. No server, database or network access is used.

## Estimands and limitations

- Arithmetic medians; p90/p95 use nearest rank, ceil(p*n). Empty groups have null statistics. With 13 accepted requests, p95 is the maximum.
- Accepted timing is conditional on acceptance. Refused saves have no successful draft commit time; report their failed-check and service-response times separately. Never replace missing commits with zero or compare accepted-only tails as if they describe all requests.
- Commit acknowledgement is a driver observation, not an exact database commit instant. Final-save commit is selected before save_transaction_complete, excluding subsequent snapshot commits.
- Remaining budget is minus the recorded database-clock dispatch-offset estimate. Clock-sample RTT is retained per request; neither is a rigorous synchronization bound.
- Eight requests share a room; there are three rooms per offset per run. These are clustered observations, not 24 independent trials. The three runs differ in collection time/instrumentation/order; do not pool them or infer a version effect from refusal differences.
- Timing retries count save_attempt events for the draft transaction. Profiling counts callback attempts across all transaction-wrapper invocations in the service path. These are different denominators.
- Associations do not isolate retry causation, a scaling law, fairness, student understanding, or production capacity. No fitted probability curve, independence-based confidence interval, or extrapolation is supplied.

## Refusal outcomes

| Target offset (ms) | B refused / 24 | R refused / 24 | R timing refused / 24 |
|---:|---:|---:|---:|
| -2000 | 0 | 0 | 0 |
| -1000 | 0 | 0 | 0 |
| -500 | 0 | 0 | 0 |
| -250 | 0 | 0 | 0 |
| -100 | 10 | 9 | 11 |
| 100 | 24 | 24 | 24 |

requests.csv retains all 432 outcomes, actual estimated budgets, clock RTT, payload size, launch rank and room IDs. room-outcomes.csv exposes all 54 room groups instead of hiding between-room variation.

## Timing and retries at -100 ms

| Outcome | n | Median save attempts | Attempt histogram (attempts: requests) |
|---|---:|---:|---|
| Accepted | 13 | 3 | {1: 3, 2: 3, 3: 2, 4: 3, 5: 1, 6: 1} |
| Refused | 11 | 7 | {6: 5, 7: 4, 8: 2} |

Every refused request in this cohort had multiple save attempts. This directly supports an association with retries in this run; it does not isolate their causal contribution from shared contention and scheduling. Eight refusals failed the first check of their final attempt; three failed its final check.

| Accepted dispatch to commit acknowledgement | n | Median ms | p90 ms | p95 ms | Max ms |
|---|---:|---:|---:|---:|---:|
| Offset -2000 ms | 24 | 95.129 | 122.046 | 132.609 | 142.436 |
| Offset -1000 ms | 24 | 73.728 | 106.007 | 114.514 | 118.607 |
| Offset -500 ms | 24 | 80.351 | 135.111 | 140.238 | 150.765 |
| Offset -250 ms | 24 | 94.012 | 140.586 | 151.199 | 156.594 |
| Offset -100 ms | 13 | 64.590 | 82.193 | 87.673 | 87.673 |

These totals are computed per request before aggregation, not by adding medians. timing-tails.csv also reports separate failed-check and service-response distributions; timing-requests.csv exposes the correlated request-level observations.

## Baseline contention: all repetitions

| Participants / room | Repetition | Extra attempts / 96 invocations | Extra % | Service median ms | Service p95 ms |
|---:|---:|---:|---:|---:|---:|
| 2 | 1 | 29 | 30.2 | 459.235 | 474.150 |
| 2 | 2 | 32 | 33.3 | 331.650 | 348.299 |
| 2 | 3 | 32 | 33.3 | 236.890 | 248.940 |
| 4 | 1 | 72 | 75.0 | 257.210 | 282.939 |
| 4 | 2 | 96 | 100.0 | 403.561 | 439.848 |
| 4 | 3 | 96 | 100.0 | 303.885 | 325.840 |
| 8 | 1 | 217 | 226.0 | 376.185 | 439.428 |
| 8 | 2 | 202 | 210.4 | 468.264 | 570.352 |
| 8 | 3 | 204 | 212.5 | 334.632 | 406.796 |

Mean extra attempts are 31.000, 88.000, and 207.667; percentages computed before rounding are 32.3%, 91.7%, and 216.3%. Adjacent ratios are 2.839 and 2.360. Adjacent increases per added participant are 28.500 and 29.917 extra attempts per batch. These three settings do not identify a general scaling law.

Each batch has 32 saves and 96 transaction invocations. Layouts change both participants per room and number of rooms while holding callers fixed. Repetition 1 median latency decreases from two to four participants, then increases; repetitions 2 and 3 increase across these layouts. No universal per-peer latency cost follows.

## Verification

Assertions check exact acknowledgement fields, unique operation IDs, cohort/room sizes, allowed refusal codes, event correlation and ordering, the two successful deadline checks in the accepted final attempt, and failed-check classification. All 109 accepted commit intervals independently match the earlier timing analysis; all nine profiling batches match earlier retry totals and medians. Input hashes are checked again before exit.

No new experiments, implementation edits, manuscript edits or archive replacements were performed. Public deposit and independent-machine replay remain separate work.
