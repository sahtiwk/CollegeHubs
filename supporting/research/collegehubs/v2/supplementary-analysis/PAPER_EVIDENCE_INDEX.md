# Paper integration and evidence index

Current revision: `output/paper-v4/CollegeHubs_Research_Draft_v4.pdf`, 10 December 2026. The earlier v3 manuscript and combined artifact remain preserved. This revision adds post-hoc analysis of existing observations; it does not add experimental trials.

## Claim-to-evidence mapping

| Paper location | Supported statement | Reproducible evidence | Boundary on interpretation |
|---|---|---|---|
| Section 4.1 | Nearest-rank percentiles, separate accepted/refused estimands, room clustering | `analyze.py`, `analysis.json` | Three rooms per offset; no independent-request confidence interval |
| Section 5.1, Table 4 | Accepted dispatch-to-commit-acknowledgement median/p90/p95/max by offset | `timing-tails.csv`, `timing-requests.csv`; raw R timing observations and events identified by hashes in `analysis.json` | Conditional on acceptance; driver acknowledgement is not the exact database commit instant |
| Section 5.1, Table 5 | At -100 ms, accepted saves have median 3 attempts (range 1–6); refused saves median 7 (range 6–8) | `analysis.json` retryGroups; `timing-requests.csv` | Association, not isolated retry causation; one instrumented run |
| Section 5.1 | Refusal counts separated by B, R and R timing, and by each room | `cohort-outcomes.csv`, `room-outcomes.csv`, `requests.csv` | Do not pool runs or infer a version effect |
| Supplement figure | Observed outcomes against estimated remaining dispatch budget | `refusal-outcomes.png`, `requests.csv` | Outcome scatter; overlapping points; not a fitted refusal-probability curve |
| Section 5.3, Table 6 | All nine baseline contention batches, retry denominators, service medians and p95 | `profiling-batches.csv`, `analysis.json` profilingSummary | Baseline source only; 32 saves and 96 transaction invocations per batch; no scaling law |
| Abstract and Section 5.4 | Two lifetime settings and retrieval before settlement in R | Existing `../restart-fix/RESULTS.md` and `../award-backlog/RESULTS.md` | Sensitivity comparison, not a causal lifetime slope or a service-level objective |
| Section 5.2 | Identical current-revision retry is narrower than a historical request ledger | `services/core/services/studyService.js` save path and existing response-loss experiments | No arbitrary historical-response replay guarantee |
| Section 7 | Supplement is a post-hoc addendum; old runtime replay remains separate | `verification.json`, `paper-integration.json`, addendum manifest | Hash verification and same-host regeneration are not independent replication |

## Maintenance rules for this research record

Preserve the dated raw inputs. Regenerate tables with `analyze.py`, check output hashes and assertions, and regenerate the manuscript with `integrate_paper.py`. Tables 4–6 are populated from machine-readable results rather than manually transcribed. If new experiments are added, identify their source version and run separately; do not silently replace these observations. The v3 PDF and combined archive remain historical deliverables, not the current paper.

The analysis addendum preserves the inputs needed for the new calculations and the prior derived analyses used for cross-checking. It complements the earlier combined research artifact; it is not a complete replacement for all implementation and experiment evidence. The source package contains the current manuscript, class file and plain text. The current draft is 17 pages; venue-specific page limits and formatting still require a separate check.

## Validation and remaining work

The PDF was rebuilt with Tectonic, extracted for text checks, rendered with Poppler, and visually reviewed across all pages, with full-size inspection of Tables 4–6. References resolve; 17 bibliography entries remain. Tectonic reports a pre-existing 0.166-point overfull line and some underfull spacing warnings; inspected pages show no clipped tables or overlapping text.

The alternative coordination design, further pause-length experiments, independent-machine replay and public deposit have not been performed in this step. Notion was unavailable; this evidence index is maintained in the repository, and no Notion memory was updated.
