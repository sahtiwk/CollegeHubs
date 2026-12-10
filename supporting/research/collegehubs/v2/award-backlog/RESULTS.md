# Award backlog and default-lifetime restart results

Measurements collected 9 December 2026; report finalized 10 December 2026. All measurements are synthetic single-host observations, recorded separately from the earlier 12-second lifetime experiment. The effective database transaction lifetime was 60 seconds, queried from the running MongoDB 7.0.14 server without an override.

## Backlog outcomes

All 18 trials passed, covering 900 pending awards in total and 1528 monitored HTTP draft reads. Every monitored response preserved its expected acknowledged revision and content. Every expected award ended with one native fact and one Aura event, with no pending records at final inspection. Each trial observed a successful read while an award was still pending. The largest measured HTTP read duration was 97.5 ms; this is an observed maximum under low-rate probes, not a latency guarantee.

| Awards | Condition | Median full-settlement time (s) | Observed range (s) | Maximum read duration (ms) |
|---|---|---:|---:|---:|
| 10 | normal | 1.653 | 1.445–1.895 | 97.5 |
| 10 | stalled | 16.802 | 16.743–16.902 | 55.8 |
| 40 | normal | 5.255 | 5.248–5.358 | 48.2 |
| 40 | stalled | 15.366 | 15.322–20.106 | 84.6 |
| 100 | normal | 12.523 | 12.497–13.027 | 62.8 |
| 100 | stalled | 17.466 | 17.464–17.498 | 62.0 |

Each condition has three repetitions. Full-settlement time begins at Core child launch and includes startup and polling delay. The stalled condition delays and fails one award's scorer callback during the first 15 seconds of child life. It does not simulate a permanent database outage. Fixed two-second application waits can outlast the driver's 1.5-second transaction budget; that budget must not be described as preempting arbitrary JavaScript callbacks. The worker eventually retries the failed award after the hook releases.

Stalled drain times are not monotonic with backlog size. Captured hook counts show different numbers of attempts during the bounded failure window. Cursor movement, batch scheduling and retry backoff affect when the first record is revisited. The observations therefore support bounded recovery in these cases, not a universal throughput curve.

Only the first and last monitored drafts per trial were acknowledged by real service saves. The other initial drafts were inserted as synthetic fixtures. All rooms were sealed by the real closure service. The reads exercise production Core HTTP startup and the actual worker, with the declared scorer wrapper in stalled trials.

## Default-lifetime restart comparison

| Source version | Draft retrieval median (range), s | Award settlement median (range), s |
|---|---:|---:|
| baseline | 87.779 (87.326–88.199) | 87.331 (86.067–87.728) |
| revised | 1.103 (0.994–1.228) | 87.131 (86.896–88.134) |

Three trials per version; pair two reverses source order. Every trial preserved the acknowledged draft, produced one native fact and one Aura event, and closed the separate overdue room once with two sealed solutions. Raw rows record the award state at draft retrieval. Sources match both the pre-run hashes and the corresponding versions used in the earlier paired experiment.

The earlier 12-second experiment reported draft retrieval medians of 16.000 seconds for the original source and 1.159 seconds for the revised source. Treat this follow-up as a default-lifetime sensitivity comparison. Different cleanup schedules and host conditions mean it is not an isolated estimate of the causal effect of the lifetime parameter. The stronger evidence is the ordering of draft retrieval relative to award settlement, alongside exact final-state checks.

## Reproduction and artifacts

- [Prospective protocol](PROTOCOL.md)
- [Validation and run paths](validation.json)
- [Backlog harness](run.cjs), [independent backlog analyzer](analyze.py)
- [Default-lifetime harness](restart-default.cjs), [derivation from prior harness](make_restart.py)
- [Backlog figure](backlog-results.png), [restart figure](restart-results.png)

Run the backlog harness, analyze its explicit run directory, then run restart-default.cjs with the extracted original checkout as its argument. Database workloads must run sequentially. See the earlier Core artifact for the pinned dependencies and baseline source; this addendum is not a standalone application distribution. The local ZIP has a file manifest and external SHA-256 digest, but no public repository identifier has been assigned.

No production source or manuscript was modified for these experiments. Further work includes ordinary deadline timing, a current-source browser rejection case, manuscript integration and fresh-extraction replay of the final combined artifact. Notion was unavailable; these records are saved locally only.
