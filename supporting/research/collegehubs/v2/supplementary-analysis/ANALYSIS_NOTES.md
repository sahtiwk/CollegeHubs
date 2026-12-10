# Analysis record

10 December 2026. The requested scope is step one: reproducible supplementary analysis of existing records. No additional experiment was run and the manuscript was not revised.

The first analyzer invocation stopped before generating outputs because refused-save records omit `exactAcknowledgement`. The analyzer now treats an absent flag as false, independently reconstructs acceptance from status, returned revision and returned hash, and requires every other outcome to be a recorded `STUDY_CLOSED` refusal. This was an analyzer schema assumption, not a service failure. Raw records were not modified.

The analysis retains separate B, R and R-timing workloads. Timing percentiles are conditional on acceptance and use nearest rank. The final save commit is correlated by operation ID and command request ID before `save_transaction_complete`; later snapshot commits are excluded. Retry counts use `save_attempt` events emitted at entry to the draft transaction callback, not the broader transaction-wrapper counter used by profiling.

The plot is an outcome scatter with explicitly labelled symmetric-log budget axis, not a fitted probability curve. Overlapping observations are recoverable in the request-level CSV, and room-level counts remain available separately. The figure was rendered and visually inspected.

Notion tools were unavailable in this session. This repository analysis record is saved locally; no shared Notion memory was updated.
