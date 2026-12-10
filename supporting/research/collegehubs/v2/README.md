# CollegeHubs research evidence, version 2

The experiment tables below describe the original implementation. The follow-up in [restart-fix](restart-fix/RESULTS.md) documents the revised startup and award worker with paired crash tests. Keep the two source revisions distinct when citing results.

Repository research state, 9 December 2026. The existing manuscript has not been rewritten. This directory contains prospective protocols, executable experiments, raw observations, independent analyzers, source provenance and retained failures. It is a local evidence foundation, not a public deposit or a mathematical correctness proof.

## Completed evidence

| Experiment | Observed result | Evidence |
|---|---|---|
| Successive edits | 600/600 exact acknowledgements across five revisions/user and three payload sizes | boundary/runs/2026-12-08T16-50-35-145Z/analysis.json |
| Near-deadline saves | 110/144 accepted; 34 STUDY_CLOSED | Same boundary run; estimated dispatch offsets and clock-sample RTT retained |
| Natural expiry | Unchanged five-minute deadline; 5/8 final saves accepted, three rejected | Same boundary run; one natural session only |
| Final sealing/replay | 34 rooms, 272 sealed drafts matching latest exact acknowledgements; 272 exact postclosure replays | Independent boundary analyzer |
| Schedule interventions | 30 trials across five hook positions × two delays × three repetitions; 21 accepted, nine rejected; zero final-state mismatches | boundary/sweep-runs/2026-12-09T05-34-54-615Z/analysis.json |
| Diagnostic profiling | 288 burst saves plus 2,880 paced saves; no exact-ack or persisted-state mismatches | profiling/runs/2026-12-09T05-28-55-134Z/analysis.json |
| Scanner/restart | Nine timer trials (1/100/125 rooms × three repetitions) plus three 125-room restart trials; all 1,053 rooms sealed eight solutions each | recovery/runs/2026-12-09T10-35-18-476Z/analysis.json |
| HTTP response loss | 30 successful upstream commits with response delivery suppressed; identical latest replay recovered, superseded replay conflicted | Same recovery run; ten repetitions of each of three cases |
| Authorization | 192 HTTP/socket cases plus publication/revocation/expiry checks; complete run had 258/258 checks pass | Same recovery run; raw observations and checks.json |
| Actual browser recovery | Nine trials: identical retry, closure/sync and newer-revision conflict, three repetitions each; all passed | browser/runs/2026-12-09T10-39-11-696Z/analysis.json and screenshots |

These denominators describe different workloads and must not be combined into a single reliability percentage. Scanner solutions include directly inserted fixtures, unlike API-created editing workloads.

## Findings that constrain the claims

The final database-time admission check happens before commit. All three 650 ms pauses after that check still produced accepted revision-two saves, with transaction completion after the estimated deadline. Pauses before the first check, after the first check, or after the draft update caused STUDY_CLOSED and rollback. Therefore the supported contract is admission-check enforcement, not commit-before-deadline enforcement. The sweep covers selected interleavings, not exhaustive schedules.

At 32 concurrent callers, extra transaction callback attempts for the three repeated burst conditions were 29/32/32 for 16 rooms × two users, 72/96/96 for eight × four, and 217/202/204 for four × eight. This is evidence consistent with per-room contention. It is not a causal isolation of every database cost or a global capacity bound. Paced runs completed approximately 16, 32 and 48 saves/second over measured 30-second windows, with no missed busy opportunities or launches beyond the target window. These are bounded offered loads, not saturation measurements. Only one run per paced condition was collected.

Scanner first-observation upper bounds reached 2,918 ms in ordinary timer trials and 3,668 ms in restart trials. These include polling/query/scheduling overhead; startup-pass observations are left-censored. The scanner's one-second timer does not mean every room is visible within one second. In each 125-room restart trial, 100 rooms were closed at readiness and the remainder in a later bounded pass. This is application-process restart with the database retained, not database or host failure durability.

## Adverse outcomes and harness corrections

Three early recovery runs ended at a 60-second child-startup timeout. The diagnostic run retained inactive write-lock-holding transactions and repeated nativefacts write conflicts after force-killing workers between ordinary scanner trials. Those are adverse observations and remain in the archive. Later ordinary trials used graceful shutdown; the explicit restart trials still force-killed the process. The passing run does not erase or resolve the earlier crash-during-background-work recovery limitation. It does not establish a general restart-time guarantee.

The initial boundary run failed before measurement because its process environment rejected fixture startup; its failure is retained. Browser harness pilots include outdated selectors, an authentication-readiness race and a premature assertion while the save was still in flight. These are not counted as successful browser experiments or application invariant violations.

Profiling's capture-time success flag alone checked only a nonthrowing response. The independent analyzer subsequently compares proposed and returned revision/hash and persisted state; it found no mismatches. It also checks launches against the scheduled 30-second boundary. This correction is explicit rather than silently assuming the original summary proved those properties.

## Reproduction and remaining work

### Follow-up evidence finalized 10 December 2026

The tables above describe the original source. [Revised-source validation](revised-validation/RESULTS.md) separately repeats the 600-edit boundary workload, 30-trial ordering sweep and recovery/access suite on the revised implementation. Sealing and replay checks passed; the -100 ms cohort accepted 15/24 instead of the baseline's 14/24. Original browser, profiling and ablation measurements retain their original-source attribution.

[Award backlog and default-lifetime restart results](award-backlog/RESULTS.md) add 18 production-Core backlog trials, 900 awards and 1,528 exact monitored draft reads. All expected awards settled once. Six paired restart trials with the measured default 60-second transaction lifetime preserved final state. Median draft retrieval was 87.779 seconds on the original source and 1.103 seconds on the revised source; award settlement remained approximately 87 seconds for both. This supports separation of retrieval from settlement in the tested scenarios, not a general recovery-time bound. Protocols, source hashes, raw results, figures and local checksum-verified addenda are linked from those reports. Measurements were collected on 9 December; reporting was finalized on 10 December.

[Ordinary timing and browser refusal](deadline-followup/RESULTS.md) now add 18 offset rooms and three actual browser cases on the revised source. The no-injected-pause workload accepted 109/144 final attempts, preserved all 144 sealed drafts, and exposed three saves that passed the first check but failed the final check. Driver commit acknowledgement observations are not exact database commit timestamps. All browser refusals preserved the local text through same-tab reload and retained the earlier sealed revision. These are controlled Chrome/Vite cases, not production usability evidence.

The planned evidence follow-ups are complete at their declared scope and incorporated into the 15-page integrated draft at output/paper-v3/CollegeHubs_Integrated_Research_Draft.pdf. The combined local artifact includes the paper under manuscript/. [Combined extraction validation](combined-replay/RESULTS.md) installed fresh locked dependencies and repeated the eleven reported guard checks and 30-trial ordering sweep successfully. Runtime hashes are compared against that tested extraction. This is selected same-host replay, not all-workload or full-browser replication. Author review, venue-specific formatting and a permanent public artifact destination remain outstanding.

See REPLAY.md for commands and scope, CLAIM_MAP.md for the eventual manuscript changes, and literature/evidence-ledger.md for source support and retrieval limitations. build_release.py makes a scoped local archive with SHA-256 inventory; it does not publish. audit_provenance.py inventories unsuccessful runs as well as completed ones.

Actual browser completion is recorded with Chrome 158.0.8127.108 and the Vite development server, including controlled suppression of room GET repair until the uncertainty checkpoint. The public artifact destination remains unselected. Notion was unavailable; no shared-memory write was made. Current work is saved in this repository. Clean-extraction validation is recorded separately in REPLAY_VALIDATION.json when complete.
