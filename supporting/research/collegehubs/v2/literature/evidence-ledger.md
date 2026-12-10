# Primary-source evidence ledger (working audit)

Audit started 8 December 2026. Scope is foundations before any manuscript rewrite. No paper is changed. `Not reported` means the inspected source does not document a property; it does not mean its software lacks that property. Full-text status is explicit below. Search snippets and secondary citations are discovery leads, not final evidence.

## Bikanga Ada and Majid — TALE 2022

- Identity: Mireilla Bikanga Ada and Mohammad U. Majid, *Developing a System to Increase Motivation and Engagement in Student Code Peer Review*, TALE 2022, pp. 93–98, DOI https://doi.org/10.1109/TALE54877.2022.00023.
- Primary full text inspected: author manuscript https://eprints.gla.ac.uk/282464/2/282464.pdf (7 PDF pages, including repository cover); repository https://eprints.gla.ac.uk/282464/ . Cover catalogs publication as 2023 although conference and copyright are 2022; preserve this distinction pending publisher metadata.
- PDF page 4, §IV: explicit ordered stages with deadlines, initial submissions, three peer reviews, delayed feedback release, review ratings, and optional revised summative submission. This is direct prior art for a deadline-controlled review workflow.
- PDF page 4, §V.A: 22 participants (17 students, 5 instructors), task-based usability evaluation. PDF pages 5–6 report subjective usability/motivation; modified SUS administration means its scores should not be imported as directly comparable to standard SUS.
- No transaction/retry/crash experiment is reported in inspected text. Do not infer their implementation is unsafe. Supports staged review and usability context; does not establish learning gains or distributed-systems guarantees.

## Luckner, Purgathofer and Fitzpatrick — 2019

- Identity confirmed by publisher and institution: Naemi Luckner, Peter Purgathofer, Geraldine Fitzpatrick, *Learning about Deadlines from a Community of Learners*, C&T 2019, pp. 189–193, DOI https://doi.org/10.1145/3328320.3328379 . Institutional record https://repositum.tuwien.at/handle/20.500.12708/58429 .
- Publisher abstract reports four deadline designs and a tension between self-direction and workload/stress. Context is university courses of 600–800 students; do not treat this range as a single controlled-study sample.
- Article PDF/full HTML retrieval currently failed. Author's 2020 dissertation is available and discusses this work: https://repositum.tuwien.at/bitstream/20.500.12708/1258/2/Luckner%20Naemi%20-%202020%20-%20Enabling%20peer%20review%20in%20large%20University%20courses.pdf . This is a distinct primary source, not the 2019 article. Full-text locating continues.

## Sun et al. — OOCourse 2019

- Qing Sun, Ji Wu, Wenge Rong, Wenbo Liu, *Formative Assessment of Programming Language Learning Based on Peer Code Review: Implementation and Experience Report*, Tsinghua Science and Technology 24(4), 423–434 (2019), DOI https://doi.org/10.26599/TST.2018.9010109 . Publisher https://www.sciopen.com/article/10.26599/TST.2018.9010109 .
- Publisher abstract verifies Moodle-based OOCourse and a sophomore object-oriented course with more than 240 students. Abstract claims improvement; causal interpretation requires inspecting methods and confounders. Browser extraction currently exposes abstract, while search indexing exposes §2; full text not yet completely audited.

## Song, Goldstein and Sakr — 2020

- Xiangyu Song, Seth Copen Goldstein, Majd Sakr, *Using Peer Code Review as an Educational Tool*, ITiCSE 2020, 173–179, DOI https://doi.org/10.1145/3341525.3387370 . Institutional metadata: https://csd.cmu.edu/publications-by-person/15619 .
- Update 9 December 2026: the indexed ACM publisher record at the DOI above was retrieved through web search. Its primary abstract confirms two semesters, 228 students and over 1003 reviews, and the publisher metadata confirms authors, pages and publication on 15 June 2020. These counts are now supported at abstract level. Full text remains uninspected; transaction, deadline and failure-recovery properties remain unassessed. This corrects the earlier retrieval limitation without upgrading abstract evidence to a full-text audit.

## Talaver and Vakaliuk — 2023

- Oleh V. Talaver and Tetiana A. Vakaliuk, *Reliable distributed systems: review of modern approaches*, Journal of Edge Computing 2(1), 84–101 (2023), DOI https://doi.org/10.55056/jec.586 . Primary publisher record https://acnsci.org/journal/index.php/jec/article/view/586 .
- Update 9 December 2026: inspected the full 18-page article through [the Semantic Scholar-hosted copy](https://pdfs.semanticscholar.org/f759/59498f7de830aec2f0bcc9e4448ae3f7ea66.pdf), matched title, authors and DOI against the publisher. PDF page 15 discusses duplicate requests after response loss, upserts and remembering handled request identifiers. This supports established retry/idempotency background, not a claim that CollegeHubs invented these techniques or implements a historical request-result ledger. The article explicitly leaves testing out of scope. Its page numbering in this copy is 1–18; journal metadata remains 84–101.

## Khan 2026 — unresolved exact citation

- Author-year alone is ambiguous. A plausible persistence-related candidate is Sajjad Khan, *Resume Means Resume: A Machine-Checked Conformance Contract for Checkpoint, Interrupt, and Resume Semantics in Workflow Persistence Layers*, arXiv:2608.03836; DOI https://doi.org/10.48550/arXiv.2608.03836 . Other Khan works cover cancellation and concurrency.
- Search results identify this candidate, but direct arXiv verification is still pending. It must not be silently assumed to be the intended Khan citation or labeled peer-reviewed. No technical claims admitted yet.

## Strickroth — 2023 (already cited, underused in framing)

- Primary author text inspected 9 December 2026: [Does Peer Code Review Change My Mind on My Submission?](https://www.tel.ifi.lmu.de/pubs/2023/iticse/does-peer-code-review-change-my-mind-on-my-submission.pdf), DOI 10.1145/3587102.3588802. The PDF body confirms the DOI; the repository search excerpt's shortened DOI is erroneous.
- PDF page 2, section 3: GATE allowed repeated submissions until a deadline, assigned reviews afterward, and released received reviews after the review deadline. This directly rules out treating deadline-gated peer review itself as new.
- The approximately 900-student course context is not the size of a randomized controlled intervention. This source concerns participation, self-assessment and review quality. The inspected paper does not report the save/closure, response-loss or restart experiments studied here; that is an absence of reported evaluation, not evidence that GATE lacks safeguards.

## Consequences for the eventual paper

1. Frame a reproducible application case study of persistence at a timed disclosure boundary. Do not claim invention of peer review, deadline staging, transactions, revision checks or idempotent operations.
2. Compare workflow and evaluated failure scenarios separately. For existing systems, write “not reported in inspected text” where appropriate. Do not mark unknown transaction behavior as unsupported.
3. Distinguish full-text comparison (Bikanga Ada/Majid, Strickroth, Talaver/Vakaliuk) from abstract-only evidence (Song, Sun, Luckner article). Do not infer implementation guarantees from abstracts.
4. Educational sources motivate the context; CollegeHubs synthetic tests establish no learning gains, fairness between students or feedback-quality improvement.
5. Khan is absent from the current 14-item manuscript bibliography and is not required to repair it. Keep the ambiguous lead out unless a specific verified, relevant source adds necessary evidence.
6. Correct Strickroth/Azaiz to *Computer Science Education* 36(2), 354–374 (2026) when using final issue pagination. The [publisher record](https://www.tandfonline.com/doi/full/10.1080/08993408.2025.2450587) and [issue contents](https://www.tandfonline.com/toc/ncse20/36/2?nav=tocList), retrieved through indexed publisher text on 9 December, confirm the issue year and separate online-first date of 14 January 2025. The DOI retains 2025. This resolves the earlier metadata uncertainty; the current manuscript reference has not yet been edited.

## Methodological sources already in the manuscript

- Yuan et al. (OSDI 2014), [official USENIX record and paper](https://www.usenix.org/conference/osdi14/technical-sessions/presentation/yuan): empirical production-failure analysis motivates exercising error paths. It does not justify inferring a failure probability from CollegeHubs' selected cases.
- Alvaro, Rosen and Hellerstein (SIGMOD 2015), [author-hosted paper](https://people.ucsc.edu/~palvaro/molly.pdf), DOI 10.1145/2723372.2723711: MOLLY uses lineage and satisfiability analysis to select faults and reason within execution bounds. CollegeHubs uses hand-selected hook positions and is not an implementation of LDFI; do not borrow its completeness claims.
- Kalibera and Jones (ISMM 2013), [institutional accepted manuscript](https://kar.kent.ac.uk/33611/45/p63-kaliber.pdf), DOI 10.1145/2464157.2464160: motivates accounting for variation across repetitions. Three rotated local batches are descriptive evidence, not a full variance-component study. Preserve per-run measurements and avoid significance or universal-capacity claims.

Records and abstracts checked 9 December 2026. These methodological entries do not claim a new full-text systematic review. Selection is targeted to this system's claims, not an exhaustive literature search.
