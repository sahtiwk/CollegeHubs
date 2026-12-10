# Paper v5: coordination-comparison evidence index

Integration date: 10 December 2026. Current master manuscript: `output/paper-v5/CollegeHubs_Research_Draft_v5.pdf` (20 pages). Earlier PDFs and research archives remain intact. This is a research draft, not a claim that a particular conference's page limit has been met.

## What changed

The title now identifies deadline admission and coordination. The abstract, introduction, fourth research question, design discussion, methods, results and conclusion incorporate the experimental read-check candidate alongside the earlier award-recovery change. The discussion separates internal, construct, statistical and scope limitations. Historical B profiling is summarized in the paper; its nine-batch numeric table remains in the supplementary evidence rather than competing with the new paired comparison.

## New claim mapping

| Manuscript location | Evidence | Interpretation limit |
|---|---|---|
| Section 3.3: experimental alternative | `DESIGN.md`, `source-lock.json`, `variant.cjs`, recorded variant.patch in the successful time-probe run | Per-participant drafts already existed; the candidate changes room checks, not the storage layout. Snapshot reads can be stale. |
| Section 4.1 and Table 2: source attribution | Frozen R-WRITE/C-READ hashes, guard load logs and each performance job's environment | Candidate remains research-only; earlier B/R experiments cannot be relabeled as candidate evidence. |
| Section 4.5: time prerequisite and guards | `time-runs/2026-12-10T05-46-10-366Z/analysis.json`; `guard-runs/2026-12-10T05-56-18-991Z` | Three probes per arm; 11 guards each, including verified Core subprocess variants. |
| Section 5.5: 48 correctness trials, 45 reached schedules | `race-runs/2026-12-10T05-59-43-230Z/analysis.json`, `audit.json`, raw trials/events | Three control C2 schedules were blocked. All 48 final states checked; blocked schedules are not claimed as exercised stale-snapshot orderings. |
| Section 5.5, Table 8: burst retries and latency | `performance-runs/2026-12-10T09-42-18-642Z/analysis.json`, `summary.json`, `batches.csv` | Five paired batches per layout. Extra draft attempts/save differ from historical all-service extra attempts/invocation. |
| Section 5.5: paired latency differences | Same run's `paired-differences.csv` | Within-pair differences, not differences of group medians. One two-peer candidate batch was slower. |
| Section 5.5, Table 9: refusal and disclosure observations | Same run's `summary.json`, request-level CSV, raw snapshots | Five rooms/40 requests per offset/arm. Disclosure timing includes polling and response-triggered closure. |
| Section 5.5: closure tradeoff | At -100 ms: candidate 76.361 ms, control 34.213 ms; extra closure callbacks 27/48 calls versus 5/21 | Candidate has fewer refusals but later observed closure in the median; differently selected accepted populations limit attribution. |
| Section 5.5: commit-command brackets | `summary.json` commitBrackets and raw command request IDs | One straddling bracket per arm; these observations do not locate the exact database commit instant. Earlier ordinary timing is a distinct workload. |
| Section 6: bounded interpretation | Correctness report, prospective protocol and all measured paired batches | No universal necessity/superiority, production-capacity or educational-effectiveness claim. |
| Section 7: reproducibility | Same run's `regeneration.json`; previous combined/supplementary artifacts | Seven paired-analysis outputs regenerated identically on one host. This is not independent-machine replication or a replay of all workloads on C-READ. |

## Build and validation

`integrate-paper.py` verifies the paired analysis, audit and regenerated-output hashes, reads the preserved v4 source, and generates v5. Tables 8 and 9 are populated from the checked machine-readable summaries. `output/paper-v5/integration.json` records input and output source hashes. The v5 source is compiled with Tectonic; Poppler renders all pages for visual inspection. Full-size checks covered the source-version table and both new results tables. No unresolved references, clipped tables or overlapping text were observed; all 17 bibliography entries remain.

The v5 PDF, extracted plain text and editable source package are available under `output/paper-v5/`. A separate checksummed manuscript-integration addendum preserves the build inputs and evidence index; it complements the full coordination-performance evidence archive rather than replacing it. Production source remains unchanged.

## Remaining work

The master draft now incorporates the completed comparison. Conference-specific compression/formatting, author verification, public artifact deposition and independent-environment replay remain separate tasks. No new experiments or production deployment were performed during this integration. Notion was unavailable; this durable index is saved in the repository only.
