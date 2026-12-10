# Restart while a study award transaction is open

The treatment moves study award processing out of Core startup, deadline scans and room reads. The comparison uses the original Core code from the earlier research archive and the revised Core code. Both launch the production entry point on loopback, use the same pinned dependency lock and use fresh synthetic databases on the same local replica set. The experiment retains the database when killing and restarting Core.

Each trial saves an acknowledged draft through the study service and seals its room. A child process pauses the actual native Aura scorer after the native fact insert inside its open transaction. The parent verifies that the fact is still invisible and the solution remains pending, kills the child, marks a separate room overdue through the fixture, and launches a clean replacement. The replacement runs without the pause. The hook has no application configuration or public endpoint.

Record elapsed times from replacement launch to listener notification, successful readiness response, authorized snapshot, observed closure of the separate overdue room and observed award settlement. Observer reads for closure and settlement use the database directly and poll every 40 ms plus query time. Verify the acknowledged source and revision, exactly one native fact and Aura event for the tested solution, and one closure with both drafts sealed for the separate room. Each condition runs three times, reversing order for the second pair. Keep unsuccessful rows. The MongoDB transaction lifetime is explicitly set to 12 seconds for this comparison to make abandoned-transaction cleanup observable within a short run. Absolute times are specific to this fixture and do not predict production recovery.

Run from the revised repository with the previous research archive extracted and its dependencies installed:

```powershell
node research/collegehubs/v2/restart-fix/run.cjs output/research-v2/replay-check-20261209
```

The earlier v2 measurements and archive remain evidence for the original source. This experiment adds a focused comparison. Use the archived source hashes to identify the code for each result.
