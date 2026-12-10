# Analysis clarifications, 10 December 2026

The first timing analysis invocation stopped with KeyError plannedOffsetMs: the filter included schedule metadata rows because both metadata and save rows carry phase=offset_final. The analyzer was corrected to require kind=save. The raw experiment was not repeated or edited. This is an analyzer/setup error, not a system failure.

Commit correlation must select the successful commit immediately before save_transaction_complete, not the later snapshot transaction. The prospective protocol's clarification records this. Driver command start and acknowledgement are application-side observations; do not label either an exact database commit instant.

The isolated offset workload starts with seed 20261208 but omits the original editing workload's random-number consumption. Its deterministic condition/participant order is therefore not identical to the earlier complete boundary run. Treat counts as a separate instrumented run, not a paired performance comparison. The captured run.cjs and schedule rows define the executed order.

Three browser trials deliberately move the fixture deadline after the next UI save has been dispatched and before forwarding it. This tests handling of an actual server refusal, not a naturally occurring request race. No response status is fabricated; the actual upstream response is delivered unchanged. Production frontend/backend files are not edited.
