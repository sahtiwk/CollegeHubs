# Ordinary deadline timing and browser refusal

Completed 10 December 2026, Asia/Kolkata. UTC run-directory dates are 9 December. Production source hashes match their pre-run captures. No manuscript or production code changed.

## Ordinary instrumented timing

Eighteen eight-person rooms exercised 144 initial saves, 144 final attempts and 144 identical postclosure replays. All 144 final sealed drafts matched independently reconstructed latest exact acknowledgements. All initial saves and replays were exact. Of the final attempts, 109 were accepted and 35 returned STUDY_CLOSED. No injected sleep/pause was used in this timing workload; client hooks and MongoDB command monitoring still add overhead.

| Target dispatch offset (ms) | Accepted | Dispatch to final successful check return, median (range), ms | Final check return to commit acknowledgement, median (range), ms |
|---|---:|---:|---:|
| -2000 | 24/24 | 91.914 (41.904–141.182) | 3.054 (1.255–6.944) |
| -1000 | 24/24 | 70.986 (25.329–117.345) | 2.838 (1.262–5.665) |
| -500 | 24/24 | 77.743 (24.705–149.229) | 2.530 (1.196–5.808) |
| -250 | 24/24 | 89.668 (41.239–154.906) | 2.862 (1.144–5.510) |
| -100 | 13/24 | 60.127 (36.639–85.763) | 3.396 (1.910–4.962) |
| 100 | 0/24 | — | — |

Timing columns include accepted requests only; rejected operations do not have a successful final check. For -100 ms, actual estimated dispatch offsets ranged from -96.028 to -82.967 ms. Eleven attempts were refused: eight at their first room check in the last transaction attempt, and three after a successful first check at the final check. All +100 ms attempts were refused at their first check. This is direct evidence that the final check affected ordinary instrumented saves under this schedule, without an injected pause. It does not establish fairness or a deployment rejection probability.

All 109 accepted final saves had a matched draft-transaction commit command start and success before the estimated deadline. No observed bracket crossed estimated expiry in this run. This does not refute the earlier injected-pause counterexamples, nor prove that all production commits precede expiry. A driver success event is receipt of a commit acknowledgement, not the exact database commit instant. Database-clock sampling uncertainty remains explicit; RTT/2 is not a rigorous synchronization guarantee.

The analyzer selects the commit before save_transaction_complete, excluding authorization and returned-snapshot transactions. The original harness contained multiple transaction invocations per request, making this distinction essential. See [analysis notes](ANALYSIS_NOTES.md) for the corrected metadata-row filter and seeded-order clarification. Raw observations were preserved and were not rerun to change outcomes.

## Actual browser refusal and recovery

All three trials received HTTP 409 / STUDY_CLOSED from the actual server. Each trial had first acknowledged revision one, then entered different local text. The harness moved the fixture deadline after the next outgoing save was intercepted and forwarded the request to the server, returning the real response unchanged. This is a controlled stale-client-deadline scenario, not a natural network-delay measurement.

The earlier revision remained sealed and unchanged. The UI displayed Local copy only, explained that the edits could not replace the saved draft, and exposed no save/retry action for the closed room. Local text and cleared pending-request state were retained in draft-only session storage and survived a same-tab reload. Independent analysis rehashed the captured local text and checked the saved revision/hash. Screenshots retain both local and sealed text for inspection.

An observed UI detail: Use saved draft was not available after reload in any trial because the conflict state was not retained. The local-only explanation and sealed comparison remained visible. We do not claim that the optional post-reload reset action was exercised. This does not change persisted data or prevent copying the local text, but it limits the stated recovery behavior.

These are three synthetic Chrome/Vite cases. They do not establish usability, cross-tab/cross-device recovery, long-term browser-storage persistence or production-build behavior. The browser composition uses Core routes, realtime and scanner; the separate award backlog track evaluates award settlement.

## Evidence

- [Protocol](PROTOCOL.md), [analysis clarifications](ANALYSIS_NOTES.md).
- [Timing analysis](timing-runs/2026-12-09T20-54-44-201Z/analysis.json), [timing observations](timing-runs/2026-12-09T20-54-44-201Z/observations.jsonl), [command/hook events](timing-runs/2026-12-09T20-54-44-201Z/events.jsonl).
- [Browser analysis](browser-runs/2026-12-09T20-57-07-140Z/analysis.json), [browser observations](browser-runs/2026-12-09T20-57-07-140Z/observations.jsonl).
- [Refused draft screenshot](browser-runs/2026-12-09T20-57-07-140Z/deadline-3-refused.png), [same-tab reload screenshot](browser-runs/2026-12-09T20-57-07-140Z/deadline-3-reloaded.png).
- Generated harnesses and derivation scripts are retained in this directory. The run directories capture their executed versions and source hashes.

The local addendum is checksum-verified and is not a public deposit or standalone application distribution. Next work is manuscript integration, consistent source-version tables and final artifact replay. Notion was unavailable; this report is saved locally only.
