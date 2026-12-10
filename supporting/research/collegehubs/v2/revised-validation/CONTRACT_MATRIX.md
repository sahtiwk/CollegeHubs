# Contract and evidence mapping for the next manuscript revision

This repository working table distinguishes implementation properties from measured scenarios. It is not a proof of exhaustive correctness.

| Property | Enforcement in revised source | Executed evidence to associate after validation | Boundary |
|---|---|---|---|
| A new draft uses the expected previous revision | studyService.save checks current revision inside transaction, with conditional solution update | Successive edits; original revision-check ablation; HTTP superseded retry | Returned snapshot may reflect a later concurrent operation; exact acknowledgement is checked separately |
| Admission requires active room and database time before deadline | Two room-document updates in studyService.fence around solution change | Five-position ordering sweep; offset cohorts | Final successful admission check precedes commit; commit-before-deadline is not guaranteed |
| Review transition and sealing are atomic | studyService.closeDue changes room and solutions in one transaction | Final closure checks; original interrupted nontransactional ablation | Final-state observations do not exhaust all intermediate histories |
| Latest identical replay does not add a revision | Identical current revision/source/language branch in studyService.save | Postcommit response-loss and postclosure replay | No historical operation-result ledger; superseded revision conflicts |
| Private drafts are not disclosed to other participants before review | Scoped authenticated context; own-solution snapshots; review-gated submissions; realtime payload controls | HTTP/socket role-state matrix and publication tests | Finite roles/transitions; capture-time socket assertions partly retained as booleans |
| Award settlement is not required to retrieve acknowledged work | Core listener startup and snapshots omit synchronous award reconciliation; separate worker | Paired actual-entry-point interrupted-award experiment | Original paired sample has one pending tested award and altered transaction lifetime |
| Deadline refusal preserves a local copy but cannot amend sealed work | StudyEditor frozen-state controls, pending/conflict handling and draft cache | Source inspection; earlier browser recovery cases have their own source attribution | Dedicated current-source deadline-rejection UI trial remains pending |

## Contract distinction

The actual admission contract checks database time before transaction completion. A stronger comparison target would require the transaction's commit to precede the deadline. The sweep supplies counterexamples to that stronger target for this implementation. It does not establish that the stronger target is impossible for every design or database, nor that it was a documented original user requirement.

## Unifying research question

Which acknowledged private draft becomes reviewable, and can its owner retrieve it while ancillary award work recovers? Admission, consistent sealing/disclosure, and availability of acknowledged work are separate clauses of this workflow. Keep their operational evidence and source versions explicit.
