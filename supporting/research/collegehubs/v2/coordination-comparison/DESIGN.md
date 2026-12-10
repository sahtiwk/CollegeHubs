# Alternative coordination design

Date: 10 December 2026. Status: prospective specification only. No comparator implementation, new measurements or manuscript claims have been produced. The current manuscript remains paper v4.

## Question

Can CollegeHubs preserve its tested admission, revision and atomic-disclosure contract while removing shared-room writes from individual saves and submissions? If so, how do observed callback retries, latency, deadline refusals and closure delay change?

The current implementation already stores each participant's draft in a separate `StudySolution` document, uniquely indexed by Hub, room and user. The relevant alternative is not a new per-participant storage layout. It changes the coordination between saves and closure.

## Comparator arms

| Property | R-WRITE: current revised implementation | C-READ: proposed comparator |
|---|---|---|
| Draft storage and unique index | Existing participant solution documents | Identical |
| Save and submit deadline checks | Two conditional room updates incrementing `fence` | Two conditional room reads with the same active-state/database-time predicate |
| Draft mutation | Existing revision-conditional update inside a transaction | Identical |
| Deadline assignment | Database-assigned at start; no supported active-room deadline editing | Identical |
| Closure | One transaction updates the room and seals every participant solution | Identical |
| Retry, authorization, response snapshot and award handling | Existing revised behavior | Identical |

Use the current revised implementation as the contemporaneous control, not historical B measurements. Source identity is defined by `source-lock.json`; the working tree has changes beyond its Git HEAD.

## Minimal proposed change

In a research-only copy of `studyService.js`, replace the body of `fence(context, id, session)` with a `Room.findOne` using `{ ...scope(context, id), ...live }` in the same session. Preserve the failure status/code and both call sites in both `save` and `submit`. Do not remove the final check or the transaction. Preserve the existing returned room-document shape even though callers currently ignore the value. Avoid an aggregation implementation that silently changes Mongoose ObjectId casting.

Keep `closeDue`, the solution model, the transaction wrapper, routes, scanner, asynchronous awards, response generation and rate limits unchanged. Instrument both arms with the same hook locations and event schema, but record the variant's underlying command types. Label the operation a deadline check in analysis rather than assuming both arms acquire a room write lock.

The research loader should generate and hash both source copies without editing production files. It must assert that the expected original function occurs exactly once, retain the exact patch, and reject a source-lock mismatch. Run arms in separate Core processes and isolated databases so module caches, in-memory rate buckets and fixture identifiers cannot cross-contaminate them.

## Why this might preserve the contract

This is a design argument to challenge experimentally, not a proof:

1. Different participants save to different solution documents. Read-only room checks should avoid deliberate room-record write conflicts between those saves; the database and application can still contend elsewhere.
2. Every new save changes its own solution revision. Submission also writes that solution. Closure writes **every** participant solution in the same transaction as the room transition. Thus a save and closure overlap on the writer's solution even if the save only reads the room.
3. If closure commits first, a save based on an older snapshot must not subsequently overwrite its sealed solution. If the save commits first, closure must seal that committed revision, retrying when necessary.
4. The final server-time check remains before commit in both designs. Neither promises commit-before-deadline, and an injected pause after the final check may still permit late transaction completion.

Important assumptions: participant membership and the deadline do not change after start through supported Study Room APIs; each participant has exactly one solution; closure writes every solution even when its source is empty; new saves really modify the solution; no alternate writer bypasses these paths. Existing authorization/revocation behavior is held constant, not strengthened by this comparison. An active-room cancellation feature, deadline extension or partial closure would require revisiting the argument.

Snapshot reads may be stale. Repeating a read is not itself a freshness lock, and passing both reads does not prove safety. The candidate instead depends on its overlapping solution writes and the unchanged atomic closure transaction. Before benchmarking, specifically force a stale room snapshot followed by a competing closure, and confirm that the old save cannot overwrite sealed work.

The exact behavior of `$$NOW` in repeated commands within the pinned transaction/driver stack also needs a prerequisite probe. Documentation says it is stable across stages of a pipeline; that is not sufficient evidence about this multi-command transaction. Do not infer the required time behavior solely from the documentation.

## Fair interpretation

There is no preset winning arm. If C-READ preserves the exercised properties and lowers contention, revise any implication that shared-room writes are necessary. If it fails, publish the smallest reproducible schedule and identify the violated property. Do not claim all read-only designs fail. If correctness matches but performance does not improve, retain that null result. Even passing all cases establishes bounded empirical evidence, not exhaustive correctness or linearizability.

Idempotent replay stays identical in both arms: it recognizes only the currently stored revision when source and language also match. A historical idempotency-key ledger is a separate feature and does not by itself settle save/closure ordering. Adding one here would confound the comparison.

## Sources inspected

- `services/core/services/studyService.js`: `start`, `join`, `cancel`, `fence`, `save`, `submit`, `closeDue`, `snapshot` and `submissions`.
- `services/core/models/StudyRoom.js`, `StudySolution.js`: lifecycle fields and unique participant key.
- `services/core/services/nativeFactService.js`: snapshot read concern, majority write concern and transaction retry wrapper.
- Existing boundary/sweep, profiling and guard harnesses: reuse patterns, not historical comparative results.
- [MongoDB 7.0 transaction production considerations](https://www.mongodb.com/docs/v7.0/core/transactions-production-consideration/), sections on stale reads and write conflicts, accessed 10 December 2026. These distinguish reads from locking writes and motivate the stale-snapshot test.
- [MongoDB 7.0 aggregation variables](https://www.mongodb.com/docs/v7.0/reference/aggregation-variables/), `NOW`, accessed 10 December 2026. Its pipeline scope motivates a pinned-stack time probe rather than an assumed cross-command guarantee.

Notion tools were unavailable. This is a repository research design record; no Notion workspace write occurred.
