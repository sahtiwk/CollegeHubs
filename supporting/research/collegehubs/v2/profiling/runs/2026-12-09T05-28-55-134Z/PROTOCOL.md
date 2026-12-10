# Diagnostic profiling protocol

Prospective protocol, 8 December 2026; written before execution. The earlier v1 burst data motivates this investigation but does not identify a bottleneck. This protocol is not publicly preregistered.

## Questions and conditions

At fixed 32 concurrent callers, compare 16 rooms × 2 users, 8 × 4, and 4 × 8. Each condition has three fresh-fixture batches, rotating condition order. Each user sends one 1024-byte source after one warmup batch. The real service and per-user limits remain unchanged. This separates room grouping from total caller count on this host; it does not isolate every database resource.

Next run paced, repeated revisions with 8 rooms × 4 users at target per-user intervals 2000, 1000, and 667 ms. Each condition lasts 30 seconds of scheduled arrivals and drains pending requests afterward. Each user has at most one in-flight request; a scheduled request while busy is recorded as a missed opportunity, not queued invisibly. Consequently achieved traffic is constrained by client behavior and must not be called an open-loop capacity benchmark. Unique identities per condition avoid earlier rate-bucket contamination. Record offered opportunities, launched/completed calls, success/error counts, drain duration, and actual elapsed completion rate. This is one finite run per rate, not a sustained-production capacity certification.

## Diagnostic instrumentation

- AsyncLocalStorage associates transaction-wrapper invocations and callback attempts with service operations. Extra callback attempts indicate retries, but do not identify the cause without corresponding driver errors.
- Driver command-started/succeeded/failed events record command kind, duration and failure code; no query documents, credentials, tokens or real user data are logged. Durations overlap and cannot be summed into wall-clock critical-path time.
- Connection checkout-started/checked-out/failed counters report activity and maximum outstanding checkout requests. The driver does not supply a unique per-request ID for these events; do not manufacture per-request pool-wait durations by FIFO matching.
- Event-loop delay histogram, process CPU time and wall duration are batch-level diagnostics. Instrumentation adds overhead; numerical timing is diagnostic, not interchangeable with the uninstrumented v1 observations.
- Setup, provenance writing, and bulk log writing are outside timed windows. Record source hashes, versions and failed runs. Preserve all status outcomes rather than asserting the desired hypothesis.

## Interpretation and validation

Report layout differences and retry/command correlations as observations, not causal proof. A roughly flat finite-run completion rate is not a demonstrated global serialization ceiling. Verify final acknowledged revisions and source hashes for each measured participant. Isolate any unintended fixture or authorization failure from a measured system behavior; preserve and explain reruns.

Run only under the root-granted execution lease, with other research MongoDB workloads stopped. Production files are not modified. Use a disposable local replica set; no real service URI is accepted.
