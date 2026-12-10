# Guard and race execution notes

10 December 2026, before execution. The existing guard file is run unchanged with a research-only `NODE_OPTIONS --require` preload. The preload substitutes only the generated study service in memory and propagates to the guard's actual Core subprocesses. Per-process load logs retain variant hashes; a candidate guard run without candidate-loaded Core subprocesses is not accepted as complete evidence. Each arm has a fresh test process and its own disposable database. The runner retains TAP, stderr, exit status, guard hash and loader copies. A 90-second whole-arm watchdog is a harness limit, not an application latency claim.

The prospective protocol and source lock remain unchanged. Race implementation details and any setup amendments will be recorded here before measured execution.
