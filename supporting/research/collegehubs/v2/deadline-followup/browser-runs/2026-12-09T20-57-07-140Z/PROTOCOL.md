# Ordinary deadline timing and browser refusal

Specified 10 December 2026 before execution. Preserve original evidence and production source. One local MongoDB experiment at a time; synthetic identities only.

## Ordinary timing

Reuse the boundary harness's offset cohorts: eight participants, offsets -2000/-1000/-500/-250/-100/+100 ms, three repetitions, rotating 128/1024/8192-byte payloads and the original seeded order. Run only these 18 rooms (144 initial and 144 final saves, then 144 replay requests); no injected pauses and no natural five-minute or successive-edit workload in this track. Existing evidence already covers those controls.

Retain the boundary hooks and add MongoDB driver commitTransaction command-start/success/failure timestamps correlated to request IDs. Never log query documents, sessions or credentials. Measure dispatch-to-final-successful-check-return, final-check-return-to-commit-start, commit-start-to-driver-success, and dispatch-to-return. Hooks observe client-side call completion, not MongoDB's internal $$NOW or physical commit instant. Query monitoring adds overhead; this is instrumented ordinary execution, not an uninstrumented production benchmark.

The database-clock sample estimates relative dispatch/commit-observation times. RTT/2 is reported as a sample span, not a rigorous clock-error bound. A commit acknowledgement after estimated expiry does not prove the database committed late. Record commit-start and success observation brackets, including requests whose bracket crosses estimated expiry. Use the last successful commit command of each accepted operation and the last successful room check preceding it. Record missing/ambiguous correlations rather than inventing timestamps. Rejected attempts may have no commit command. Independently check final sealing and latest acknowledged revision/hash; retain all outcomes.

Pre-analysis correlation clarification: the service path includes authorization and returned-snapshot transactions as well as the draft transaction. After inspecting the captured event types, select the successful commit immediately preceding the `save_transaction_complete` hook, and the last successful room check before that commit starts. Do not select the later snapshot transaction. This changes event selection in the analyzer, not the running instrumentation or sample counts; the run's captured original protocol remains intact.

## Browser refusal

Three repetitions using the real React editor, authenticated synthetic host and peer, actual Core HTTP endpoints and scanner, Chrome and the Vite development server. First save revision one successfully. Enter different unsaved text. Intercept the next outgoing draft request before forwarding, move only the fixture room's stored deadline to database now, then forward to the real server and deliver its actual response unchanged. This is deliberate browser/server deadline disagreement, not an ordinary network-latency measurement. An actual 409 with STUDY_CLOSED or DRAFT_CONFLICT is allowed depending on scanner ordering; record which occurs.

Verify the earlier acknowledged revision is sealed unchanged, the new local text stays visible, the UI describes it as local-only after synchronization, and the save/retry actions cannot replace sealed work. Capture draft-only session storage and screenshots. Reload the page in the same tab and verify local-text recovery; finally use the existing saved-draft action if available and verify the UI returns to the sealed server draft. Record actual controls; do not infer them from source alone. No clipboard access or token capture. Preserve failures, screenshots and amendments.

This covers three controlled browser cases, not usability, fairness or deployment reliability. The Vite build remains a limitation. If a setup or assertion fails, retain evidence and diagnose before rerun; do not alter the system merely to obtain a pass. No manuscript updates until results have been analyzed.

Notion tools are unavailable; repository protocol only.
