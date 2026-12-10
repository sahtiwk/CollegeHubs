# Boundary protocol v2 (specified before execution)

Research question: which submitted/acknowledged revisions survive into sealed review when supported users edit repeatedly and requests approach the database-assigned cutoff?

This is a single-host service-level experiment using the actual Study Rooms implementation, synthetic identities, one disposable MongoDB replica-set member, and unchanged production source. No educational or production-capacity claim follows.

## Scenarios

1. Repeated editing: 1 and 4 rooms, eight users/room, three rounds per condition; each user makes five successive revisions with 1.1 seconds between completed rounds. Payloads rotate 128, 1024, and 8192 bytes. Seeded Fisher-Yates launch order changes every round. Rate limits are retained. Later writes use the most recent returned revision, and all failures are retained.
2. Offset cohorts: eight users/room; independent rooms for requested offsets -2000,-1000,-500,-250,-100,+100 milliseconds relative to a fixture-shortened deadline. Three repetitions, seeded participant order, 128/1024/8192-byte payload rotation. Each user first acknowledges revision one, then attempts the next revision at the same nominal offset. Distinct requested and observed dispatch offsets are retained. Replays after closure compare the last acknowledged request with stored content. These accelerated cohorts are not natural five-minute sessions.
3. One natural five-minute room: eight users; no deadline mutation. Saves at initial phase and around 150 seconds, followed by a seeded assignment of final offsets [-2000,-1000,-500,-250,-100,0,100,250] ms. Each user independently attempts a new revision at its offset. After actual expiry, explicit closure and snapshot inspection verify sealed content. This checks natural expiry, not periodic scanner performance.

## Instrumentation and validity

An in-memory module copy adds memory-only hooks at save-transaction entry, before/after each room admission check, and after transaction completion before the returned snapshot. No query, predicate, or production file changes. AsyncLocalStorage associates events with each request. Hooks record monotonic and host wall-clock timestamps; they do NOT observe MongoDB's internal resolved `$$NOW`. Database `hello.localTime` samples bracket dispatch planning; reported dispatch offsets therefore carry timing uncertainty, and admission is classified by actual responses/persisted state rather than pretending client dispatch is the database admission instant.

Events/logs are buffered during cohorts, then written after the timed operations. These instrumented runs support boundary outcomes; they are not pooled with earlier uninstrumented latency distributions. Source before/after instrumentation, hashes, environment, commands, seed and all observations are retained. MongoDB query/driver retries may repeat the transaction; every reached hook is recorded.

## Invariants and outcomes

- A successful response matching the requested revision/source constitutes an acknowledged save. A different returned snapshot is recorded separately, not treated as an exact acknowledgement.
- For each user, the sealed revision/source must match their last exact acknowledgement unless there is a recorded later successful operation. Failures do not automatically imply no commit; final storage is inspected.
- Review must contain exactly eight sealed solutions and one closure transition.
- Identical replay after closure must not create a new revision; record response and state even if it fails.
- Failures are categorized by error code/status. Throttling is reported separately from deadline/conflict rejection.
- Distribution by dispatch rank is descriptive only; one host and these samples cannot prove fairness.

No run is dropped for unfavorable results. Infrastructure/setup failures are identified separately. The analyzer reports violations and ambiguity rather than asserting the expected favorable outcomes. Only malformed instrumentation or missing prerequisite setup prevents a scenario from being labeled valid.

Seed: 20261208. No sample-count expansion after observing results without a separately dated protocol amendment.
