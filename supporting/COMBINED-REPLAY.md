# Combined research evidence (local candidate)

Root Core sources are the revised implementation. baseline/ contains the original scoped source snapshot. Historical run directories retain their captured source hashes. Do not combine measurements across versions without labeling them.

Install locked dependencies with npm ci from this root. Run one MongoDB workload at a time. Node.js 24.12.0 and MongoDB 7.0.14 were used; Python 3 is needed for analyses. The scoped archive excludes unrelated application implementations. Full browser replay requires the compatible original application checkout; included browser screenshots and observations are evidence, not a standalone frontend distribution.

Core replay commands:

    node --test --test-reporter=tap tests/guards/study-room.test.js
    node research/collegehubs/v2/boundary/sweep.cjs
    node research/collegehubs/v2/deadline-followup/timing.cjs
    node research/collegehubs/v2/award-backlog/run.cjs
    node research/collegehubs/v2/award-backlog/restart-default.cjs baseline

Use the explicit run directory printed by each harness when running its analyzer. The old sweep analyzer processes all completed sweep runs; preserve historical evidence and prefer revised-validation/collect.py for a targeted comparison (its fixed source-freeze check refers to the research checkout snapshot). No universal one-command full replay is claimed.

See research/collegehubs/v2/README.md for result provenance and limitations. Source changes, unsuccessful runs, instrumentation and protocols remain captured. License/third-party notices accompany the scoped source; no blanket redistribution claim is made for excluded project features. The manuscript is a draft and the artifact has not been publicly deposited. Archive checksums establish byte integrity, not independent replication.
