# Combined artifact extraction check

Completed 10 December 2026. The initial combined archive was extracted into a new directory and its locked dependencies installed with `npm ci --ignore-scripts --no-audit --no-fund` (332 packages). The revised Study Rooms guard suite passed all eleven reported checks. The 30-trial ordering sweep reproduced 21 accepted saves and nine deadline refusals, with eight sealed drafts and correct acknowledged revision/hash in every room. Independent analysis checks all ten conditions and three repetitions; see validation.json and the copied raw sweep directory.

This is a same-host extraction check with fresh node_modules. MongoDB's existing binary cache may be reused. It does not rerun every workload or the complete browser application. The initial archive digest is recorded separately because the final archive adds the manuscript and replay evidence. Runtime byte comparison against the tested extraction is recorded in FINAL_RUNTIME_COMPARISON.json when the final archive is built. Documentation or manuscript additions do not retroactively constitute an execution of a different runtime.

The browser harness requires the compatible full project checkout; the scoped package excludes unrelated feature implementations. No public deposition or independent replication is claimed.
