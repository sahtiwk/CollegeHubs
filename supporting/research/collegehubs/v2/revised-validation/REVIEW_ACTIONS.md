# Evidence work following draft review

9 December 2026. Repository research plan; not a manuscript revision.

## Current gate

Complete PROTOCOL.md on the frozen revised source. Keep revised-source results separate from baseline data. The sweep comparison has its own independent collector, avoiding writes to historical sweep analyses. Full boundary and recovery analyzers accept explicit run paths.

## Accepted actions after validation

- Add offset-by-offset outcomes, actual dispatch estimates and clock-sample uncertainty. Existing baseline analysis already records all six cohorts. Do not describe target offset as exact database admission time.
- Report transaction invocation counts, extra callback attempts and observed service latency together. Each burst repetition launches 32 saves and invokes 96 transaction wrappers in the baseline. The 32%, 92%, 216% ratios use invocations, not saves, as denominator. Three tested layouts do not establish a universal per-peer law.
- Explain natural-expiry request scheduling: the baseline's three rejected calls were dispatched approximately 6, 115 and 257 ms after estimated expiry. This is separate from the ten predeadline-cohort refusals at target -100 ms.
- Add version-to-experiment and invariant-to-guard-to-test matrices and a save/closure sequence diagram.
- Separate instrumented completion observations from exact server commit timestamps. Retry counts alone do not estimate commit lateness. Any new natural timing track needs a prospective instrumentation/uncertainty protocol.
- Specify award backlog experiments and default-transaction-lifetime sensitivity before running them. The recovery harness in this validation phase omits the award worker and therefore cannot answer worker throughput questions.
- Review artifact redistribution and fresh-extraction replay before public deposition. A local checksum is not a permanent public identifier.

## Verified review corrections

Strickroth's original PDF page 2, section 3 explicitly names GATE, unlimited resubmissions until deadline, review assignment afterward and delayed review visibility. Keep the existing citation: https://www.tel.ifi.lmu.de/pubs/2023/iticse/does-peer-code-review-change-my-mind-on-my-submission.pdf . Rechecked against primary text 9 December 2026. Do not replace it based on the review's contrary claim.

The original profiling protocol has one paced run per rate, not three. The current manuscript uses final admission check terminology; the review's claim that it repeatedly says deadline fence does not match that manuscript.

## User-facing rejection audit

Source inspection of apps/web/src/components/StudyEditor.jsx shows that a 409 clears pending retry state, marks conflict and requests synchronization. Source text is preserved. When frozen, the UI labels dirty text Local copy only and explains that it cannot replace the sealed draft; it remains available to copy. Network uncertainty follows a distinct same-request retry path. This is source evidence, not a newly executed browser test. Existing browser recovery observations remain tied to their original source versions. A specific deadline-rejection browser scenario is still useful before making a new empirical UI claim.

Notion was unavailable. This repository plan has not been saved there.
