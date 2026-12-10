# Implementation record

10 December 2026, before prerequisite execution. The original design/protocol/source lock remain unchanged.

`variant.cjs` verifies all frozen inputs, replaces the one room-update expression with a session-scoped `findOne` for C-READ, and updates its inaccurate locking comment. It preserves the four check call sites (two in save, two in submit). Research-only source copies are compiled at the original module path for dependency resolution without writing production files.

The prerequisite exposes the existing private `fence` function through an identical appended research-only export in each arm. It exercises that actual function in three explicit snapshot/majority transactions per arm, with the same 5-second maximum commit option as the application. Transactions are deliberately aborted after observations; this does not test the production retry wrapper or a complete save. Minimal room fixtures are inserted directly into a disposable database and are not student submissions.

Each fixture deadline is set with database time plus 1500 ms. Server-time projections bracket the first and second checks; the wait is remaining database-observed budget plus 200 ms. The second check must reject. The runner uses a separate child process and replica set for each arm, records commands without full request bodies or credentials, and preserves stdout/stderr and exit status. Arm order is fixed because this is a semantic prerequisite, not a timing comparison. Each child has a 60-second watchdog.

Exact commands: `node research/collegehubs/v2/coordination-comparison/run-time-probes.cjs`, then `python research/collegehubs/v2/coordination-comparison/analyze-time.py RUN_DIRECTORY`. Existing guard adaptation and the 48 correctness trials are later gates; they are not executed by this runner.

The initial run `2026-12-10T05-45-50-614Z` failed before any trial while reading driver-version metadata: the driver is nested under Mongoose rather than resolvable from the repository root. The metadata lookup now resolves relative to Mongoose. This setup failure and its source/stdout/error records are retained; it is not a failed deadline check.
