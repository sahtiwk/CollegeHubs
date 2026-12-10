# Revised-source validation, 9 December 2026

This follow-up closes the source-version gap identified during manuscript review. It does not replace or pool the original results. No manuscript claims are upgraded before analysis.

## Frozen execution plan

Capture current Core source, guard test, package manifests, harnesses, and protocols in a checksummed snapshot before execution. Record the working-tree patch and base commit; the commit alone does not identify the revised implementation. Verify captured files remain unchanged after experiments.

Run database workloads sequentially with disposable synthetic MongoDB fixtures:

1. Existing 30-trial ordering sweep: five pause positions, delays 0/650 ms, three repetitions. Keep seed and instrumentation unchanged.
2. Full existing boundary workload: 600 successive edits; 18 offset rooms; one naturally elapsed five-minute room; final sealing and replay checks. Preserve the original seed, payloads and deadline offsets.
3. Existing recovery workload: scanner backlog/restart, 30 HTTP response-loss cases, authorization and revocation checks. Its minimal server composition omits the award worker; results validate that composition, not worker backlog capacity.
4. Study Rooms regression guard suite, including asynchronous award processing.

Run the existing analyzers against explicit new run directories. Record exact acknowledgements, final revision/hash matches, closure counts, access outcomes and all failed checks. Compare outcomes by condition rather than demanding identical timing or offset acceptance counts. The sweep's expected pattern is 21 accepted and 9 rejected under these interventions; departures require inspection, not discarding the run.

Retain incomplete runs, errors and amendments. Stop dependent execution for an instrumentation/setup failure or source drift; document the reason before correcting it. Semantic failures are findings requiring investigation. Do not expand samples based on favorable or unfavorable observations. Default harness timeouts remain in force.

Timing is descriptive for one host. This phase does not establish fairness, production capacity, multi-node durability, arbitrary interleaving coverage, or award-worker backlog capacity. Those require separately specified follow-up protocols.

Notion was unavailable when this repository protocol was recorded. No Notion write was made.
