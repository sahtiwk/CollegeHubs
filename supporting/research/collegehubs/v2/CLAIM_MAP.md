# Evidence-to-claim map and integration status

This repository plan records admissible claims and unresolved work. It is not a manuscript or a claim of public deposition. Updated 10 December 2026. The table below records original-source evidence; follow-up versions are identified below.

| Topic | Current evidence | Claim boundary |
|---|---|---|
| Successive editing | Boundary run 2026-12-08T16-50-35-145Z: 600 edit operations, five revisions/user, payloads 128/1024/8192 bytes; all exact acknowledgements | Tested service calls; no classroom or uncontrolled network claim |
| Near-deadline admission | 144 final offset requests: 110 accepted, 34 STUDY_CLOSED; one naturally elapsed five-minute room: 5/8 final requests accepted | Dispatch offsets estimated from DB clock sample, not exact internal admission timestamps; no statistical fairness claim |
| Sealing and replay | Boundary analyzer: 34 closed rooms, 272 sealed solutions matching last exact acknowledgement; 272 exact postclosure replays | Final-state checks plus source transaction design; not exhaustive observation of every intermediate execution |
| Final check versus commit | Sweep 2026-12-09T05-34-54-615Z: 30 schedules, 21 accepted and 9 rejected; after-final-check pauses still accepted | Must use “final admission check”, never “commit-time deadline enforcement” or “all accepted commits precede deadline” |
| Contention | Profiling 2026-12-09T05-28-55-134Z: 288 burst saves and 2,880 paced saves; independent exact-ack and final-state checks pass | Grouping writers in fewer rooms correlates with more transaction retries. Three burst repeats and one run/rate do not identify a universal throughput ceiling |
| Idempotent recovery | 30 actual HTTP postcommit-loss trials completed; latest replay recovered and superseded replay conflicted | Current-state replay only. No historical result ledger or exactly-once delivery claim |
| Scanner/restart | Completed 12-trial run with graceful inter-trial shutdown and explicit predeadline force-kill restarts; three earlier runs timed out after crash during background work | Preserve adverse crash evidence; no general bounded restart guarantee |
| Browser uncertainty | Nine completed real-editor cases, three each for retry, closure-sync and newer-revision conflict; independent persisted-state checks pass | Controlled response/repair suppression on Vite and synthetic users, not a usability or production-browser deployment study |
| Educational value | Relevant peer-review literature; no human-subject CollegeHubs study | Motivation/context only, not measured learning gains or review quality |
| Novelty | Deadline staging and idempotency are established; verified related-work ledger | Application composition, failure-boundary evaluation and reproducible evidence, not a novel transaction algorithm |

## Integrated manuscript status

Additional evidence, 10 December: [ordinary timing and browser refusal](deadline-followup/RESULTS.md) completes the planned follow-up tracks. In an instrumented no-pause run, three -100 ms cohort attempts passed the first deadline check but failed the final check; all 109 accepted final attempts had commit acknowledgements before estimated expiry. Neither observation proves commit-time deadline enforcement. Three controlled browser refusals retained local text through same-tab reload while preserving the earlier sealed revision. The optional Use saved draft action was absent after reload and was not exercised. Include this precise scope rather than claiming every recovery action is available.

Update, 10 December 2026: a working manuscript was created after the original evidence closed. Its source-version limitation is now partially addressed by [revised-source validation](revised-validation/RESULTS.md). The [award backlog/default-lifetime follow-up](award-backlog/RESULTS.md) additionally supports retrieval while awards remain pending in 18 backlog trials and all three revised default-lifetime restart trials. These additions are incorporated in output/paper-v3/CollegeHubs_Integrated_Research_Draft.pdf, with source versions explicitly labeled. The combined archive passed selected fresh-extraction replay; public deposition remains outstanding. Keep the original profiling/browser/ablation version labels, the synthetic-fixture scope and three-repetition limitation. The median 87.779-to-1.103-second retrieval comparison applies to the default-lifetime interruption fixture only; it is not a production service-level objective. Source and raw-record checks passed, but no permanent public artifact identifier has been assigned.

- Replace the earlier sparse evaluation with separately labeled editing, deadline, schedule, recovery and diagnostic profiling experiments. Keep v1 and v2 provenance distinct.
- Define lifecycle, privacy and revision contracts and map each to source and measured scenarios. Distinguish architecture reasoning, observed outcomes and remaining unknowns.
- Report rejected saves, interrupted runs, fixture changes, clock uncertainty and the supported eight-person cap. Do not pool unlike workloads into a single success percentage.
- Add the closest staged peer-review prior art before asserting the contribution. Compare inspected properties without treating unreported safeguards as absent.
- Report artifact status accurately: local candidate until deposited; archive integrity verification is not independent replication.
- Preserve the current PDF until these changes have been reviewed against the actual evidence. Acceptance and publication timing remain outside these experiments.

Notion tools were unavailable in this session. This repository plan is saved locally; no Notion memory update has been made.
