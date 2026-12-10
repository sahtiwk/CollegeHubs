from pathlib import Path
import shutil

root=Path(__file__).resolve().parents[3]
old=(root/'output/paper/CollegeHubs_ITAI_Revised.tex').read_text()
out=root/'output/paper-v2'
out.mkdir(exist_ok=True)
header=old[:old.index('\\begin{abstract}')]
header=header.replace('Deadline-Aware Draft Persistence for Timed Peer Code Review: A CollegeHubs Case Study','Deadline Admission and Restart Recovery in Timed Peer Code Review: A CollegeHubs Case Study').replace('23B81A05BC@cvr.ac.in','sathwikreddydudipala@gmail.com')
related=old[old.index('\\section{Related Work}'):old.index('\\section{System Design}')]
related=related.replace('The study contributes a reproducible examination',r'''Deadline staging also has direct precedents. In GATE, students could resubmit until an exercise deadline, after which peer reviews were assigned. Received reviews were released after their deadline \cite{r2}. Bikanga Ada and Majid describe staged submissions, reviews and delayed feedback release \cite{ada}. Song et al. report a rubric-driven review deployment involving 228 students and over 1003 reviews across two semesters \cite{song}. Luckner et al. examine four deadline designs and the resulting workload and stress tradeoffs \cite{luckner}. These sources motivate studying the implementation of a timed boundary. They already establish deadline-controlled review as a workflow. Their inspected texts or abstracts provide no comparable persistence experiment for the specific failures evaluated here. Unreported behavior remains unknown.

The study contributes a reproducible examination''')
design=old[old.index('\\section{System Design}'):old.index('\\section{Experimental Method}')]
design=design.replace('runs at startup, and schedules further passes at one-second intervals','starts in the background, and schedules further passes at one-second intervals')
refs=old[old.index('\\begin{thebibliography}'):]
refs=refs.replace('{thebibliography}{14}','{thebibliography}{17}').replace('Computer Science Education, pp. 354--374 (2025)','Computer Science Education 36(2), 354--374 (2026)')
refs=refs.replace('\\end{thebibliography}',r'''\bibitem{ada} Bikanga Ada, M., Majid, M.U.: Developing a System to Increase Motivation and Engagement in Student Code Peer Review. In: IEEE TALE 2022, pp. 93--98. \url{https://doi.org/10.1109/TALE54877.2022.00023}
\bibitem{song} Song, X., Goldstein, S.C., Sakr, M.: Using Peer Code Review as an Educational Tool. In: ITiCSE, pp. 173--179 (2020). \url{https://doi.org/10.1145/3341525.3387370}
\bibitem{luckner} Luckner, N., Purgathofer, P., Fitzpatrick, G.: Learning about Deadlines from a Community of Learners. In: Communities and Technologies, pp. 189--193 (2019). \url{https://doi.org/10.1145/3328320.3328379}
\end{thebibliography}''')
body=r'''\begin{abstract}
Timed peer code review requires a durable decision about which private draft becomes available to peers. Conflicting edits, uncertain responses and application crashes complicate that decision. We study CollegeHubs, an eight-participant review workflow using persisted deadlines, expected revisions and transactional sealing. The evaluation combines successive editing, deadline interventions, response suppression, access checks, browser recovery and a paired restart experiment. In 600 successive edits, every returned acknowledgement matched the proposed revision and content. Across 34 rooms, all 272 sealed drafts matched the latest exact acknowledgements. A 30-trial ordering sweep showed that pauses after the final deadline check can still produce commits after expiry, establishing the distinction between admission and commit timing. Crash experiments exposed a startup dependency on award processing. Moving that processing to a background worker reduced median time to retrieve an acknowledged draft from 16.000 to 1.159 seconds across three trials per version in a controlled local fixture. The contribution is an implementation case study with explicit failure boundaries and reproducible observations. The measurements cover synthetic workloads on one host, with educational effectiveness and deployment-scale behavior remaining open questions.
\keywords{peer code review, transactions, deadlines, crash recovery, fault injection}
\end{abstract}
\section{Introduction}
A programming session may allocate time for individual work before exposing solutions for peer inspection. The transition requires agreement about the saved version, its eligibility and its visibility. A countdown alone cannot answer these questions when a request stalls or its response disappears. A process restart introduces another concern: durable work may exist while the application remains unavailable because unrelated recovery work delays startup.

CollegeHubs implements institution-scoped Study Rooms with private drafts followed by peer comparison. Each participant edits a separate program. The application rejects conflicting revisions and provides explicit save, submission and synchronization actions. This case study investigates the persistence boundary and the availability of acknowledged work after failures.

The contribution consists of an explicit admission contract, a set of executed failure scenarios, and a measured implementation revision that removes award settlement from the draft-read path. The underlying database and revision techniques are established. We ask the following questions.
\begin{enumerate}
\item[RQ1.] Which draft and disclosure properties hold in the exercised editing, retry and access scenarios?
\item[RQ2.] How does the position of a pause relative to the deadline checks affect acceptance and sealing?
\item[RQ3.] How do room grouping and background recovery affect observed service behavior and access to saved work?
\end{enumerate}
The experiments use synthetic identities and source programs. They evaluate system behavior, while learning outcomes require a separate educational study.
'''
methods=r'''\subsection{Separating closure from award processing}
Closure also records a stable participation-award identifier and a pending status. The initial implementation processed pending awards during startup scanning and authorized room reads. Each award transaction creates a native fact and changes the solution's award status atomically. A crash during that transaction can leave database work pending while the sealed draft remains durable.

The revised implementation starts the listener after essential database initialization and launches the deadline scanner and award worker independently. Room snapshots return the stored award status. The worker processes at most ten pending records per pass, advances past a failed record and revisits pending work on later sweeps. Each award transaction has a 1.5-second client-side timeout. Failed passes back off up to ten seconds. Stable event identities and unique keys support retry safety. Graceful shutdown prevents further passes and waits for active work. This change improves access to saved work while award settlement continues.

\section{Experimental Method}
\subsection{Environment, revisions and evidence}
Experiments ran on 8--9 December 2026 on a Windows x64 host with an Intel Core i5-13450HX processor, 16 logical CPUs and approximately 15.6 GiB memory. The runtime used Node.js 24.12.0, Mongoose 8.24.4 and MongoDB 7.0.14 in a disposable single-member replica set. Each workload used synthetic accounts and isolated data. Source hashes, protocols, harness copies and raw observations identify each run.

Most experiments evaluate the original source baseline \texttt{2358a9056ab8c25203645540264b0d4feeccdd34}. The final paired restart experiment compares that baseline with the revised worker implementation. Earlier results apply to their captured source version. Database workloads ran sequentially. The artifact preserves incomplete runs and protocol amendments. These locally specified protocols were prepared before their respective measurements, with amendments documented as issues arose.

\subsection{Editing and deadline workloads}
The editing experiment uses one and four concurrent rooms, eight participants per room, five successive revisions per participant and three repetitions. Payload sizes rotate among 128, 1024 and 8192 bytes. There are 600 measured editing calls. Separate deadline cohorts target offsets of $-2000$, $-1000$, $-500$, $-250$, $-100$ and $+100$ ms, with three eight-participant rooms per offset. Each participant first saves an initial revision, then attempts a final revision. Fixture writes set cohort deadlines. One additional eight-participant room retains its naturally elapsed five-minute deadline, with initial, middle and final saves.

Dispatch offsets are estimated using database clock samples with recorded round-trip time. They do not reveal the exact internal time of the database predicate. The analyzer compares proposals, returned acknowledgements and sealed revision/hash pairs. Final inspection closes due rooms directly. The scanner has a separate experiment.

The ordering sweep crosses five intervention positions with delays of zero and 650 ms, repeated three times in seeded condition orders. Positions precede the first check, follow the first check, follow the solution update, follow the final check and follow transaction completion. Each room first acknowledges revision one. A fixture deadline is then placed approximately 500 ms ahead, revision two is attempted, and closure is scheduled around deadline plus 25 ms. Awaited hooks are inserted into an isolated in-memory source copy. These deliberate interventions exercise selected schedules and add measurement overhead.

An earlier supporting ablation study ran ten paired trials for each of three safeguards. It removed revision checks, the final deadline check or transactional closure under a corresponding conflict, pause or interruption. The original artifacts retain all variant sources and observations. These comparisons assess the role of each safeguard within CollegeHubs.

\subsection{Recovery, access and browser experiments}
Scanner trials use one, 100 and 125 rooms with eight solution records each, repeated three times. Direct fixture insertion isolates the scanner from room-provisioning cost. Three additional trials stop Core before expiry and restart it with 125 overdue rooms and the database retained. Observer queries measure first visibility through database-clock read brackets. Observation begins after readiness, so startup closures are left-censored and recorded delays are upper bounds. The room's stored closure timestamp is assigned inside its transaction.

Thirty HTTP trials suppress delivery after a proxy has received a complete successful upstream save response. Ten trials retry the latest revision before expiry, ten retry after closure, and ten first advance the saved revision before replaying the old request. Direct database checks establish persistence. The authorization matrix contains 192 HTTP/socket cases across four lifecycle conditions, four identity roles and three repetitions. Additional cases test publication privacy, membership changes, revoked sessions and expired tokens.

Nine browser trials exercise the actual React editor with Chrome 158.0.8127.108 and the Vite development server. Three repetitions each cover identical retry, closure followed by synchronization, and conflict with a newer saved revision. Playwright forwards the save, receives its response and aborts downstream delivery. Room GET repair is temporarily suppressed so the uncertain state can be inspected before synchronization. Screenshots, draft-only local storage and persisted-state checks are retained. This controlled network intervention measures recovery behavior under a declared schedule.

\subsection{Profiling and paired restart comparison}
Profiling fixes the number of concurrent callers at 32 and varies their distribution among 16 rooms of two participants, eight rooms of four and four rooms of eight. Three rotated repetitions produce 288 burst saves. Three further 30-second paced workloads use eight rooms of four users with per-user target intervals of 2000, 1000 and 667 ms. Each user has at most one request in flight. The harness records missed opportunities, launch times, transaction callback attempts, database commands and final state. Command durations overlap. Completion rates use actual elapsed observation windows.

The restart comparison launches the production Core entry point for both versions. An internal hook pauses the native award scorer after a fact insert inside its transaction. An observer verifies that the fact remains invisible and the solution remains pending, then terminates the process. A separate room becomes overdue and a clean replacement starts on the retained database. The experiment records listener readiness, successful health response, authorized draft retrieval, overdue-room closure and award settlement. Each version runs three times, reversing order in the second pair. MongoDB transaction lifetime is set to 12 seconds in this experiment. The intervention and lifetime setting constrain interpretation of its absolute timings.

\section{Results}
\subsection{Editing, sealing and the deadline boundary}
All 600 successive editing operations returned exact acknowledgements. Across the complete boundary workload, 34 rooms closed with 272 sealed solutions matching the latest exact acknowledged revision and hash. All 272 postclosure identical replays recovered the expected saved state. Of 144 final offset requests, 110 were accepted and 34 returned a closed-room error. The naturally elapsed session accepted five of its eight final saves and rejected three. These counts describe the tested dispatch schedules. They do not estimate fairness among students or the likelihood of failure in deployment.

\begin{table}[ht]
\caption{Ordering sweep. Each cell reports accepted revision-two saves out of three trials.}
\centering\small
\begin{tabularx}{\linewidth}{Xrr}\hline
Pause position & 0 ms & 650 ms\\\hline
Before first check & 3/3 & 0/3\\
After first check & 3/3 & 0/3\\
After solution update & 3/3 & 0/3\\
After final check & 3/3 & 3/3\\
After transaction completion & 3/3 & 3/3\\\hline
\end{tabularx}
\end{table}

The 30 ordering trials produced 21 accepted saves and nine closed-room rejections, with consistent final sealing in every trial. A pause after the final check allowed commit after the estimated deadline. A pause after transaction completion delayed the response to an already committed save. These observations establish the practical meaning of the implemented admission rule. Additional checks before commit can reduce the interval between checking and committing, but the current experiment demonstrates that the interval remains consequential.

In the earlier ablations, each weakened safeguard exposed its corresponding violation in ten of ten trials. The full version exhibited zero violations in the same ten trials per scenario. Without revision checks, both competing payloads could be accepted. Omitting the final check retained a save stalled across the cutoff. Interrupting nontransactional closure exposed a review room with only one of two solutions sealed. These results explain the safeguards under the selected interventions.

\subsection{Response loss, access and browser recovery}
All 30 HTTP response-loss trials met their specified outcomes. The latest identical revision could be recovered before expiry and after closure. Replaying a superseded revision produced a conflict and preserved the newer draft. The 192 authorization cases passed their recorded status and disclosure checks. The complete recovery run passed 258 checks including scenario preconditions and supplementary revocation cases. These checks share fixtures and must not be interpreted as independent reliability trials.

All nine browser cases preserved the expected server revision and local source. Identical retry confirmed the existing save. Synchronization after closure cleared uncertainty and exposed the sealed draft. When another request advanced the revision, the editor displayed a conflict and retained the user's local text. Earlier browser harness runs stopped on obsolete selectors, authentication-readiness timing and a premature assertion. Those incomplete runs are retained as setup failures. Development-server reloads occurred during collection and limit transfer to a production browser build.

\subsection{Scanner delay and contention}
The completed scanner/restart run closed 1053 fixture rooms with eight sealed solutions each. The largest first-observation upper bound was 2.918 seconds for timer trials and 3.668 seconds for restart trials. In each 125-room restart trial, 100 rooms were closed at readiness and the remainder during a subsequent pass. These observations reflect the original synchronous startup design. A one-second scan interval does not itself bound completion time for a backlog.

All 3168 measured profiling saves matched the proposed acknowledgement and final persisted state. The three burst repetitions produced 29, 32 and 32 extra transaction callback attempts for the 16-by-two layout, compared with 72, 96 and 96 for eight-by-four and 217, 202 and 204 for four-by-eight. This association is consistent with contention on each room record. Shared host resources and execution order remain potential influences.

The paced conditions completed 480, 960 and 1440 saves respectively, approximately 16, 32 and 48 successful saves per second over their measured windows. No busy opportunities were missed and no calls launched after the target window. One finite run at each rate characterizes those offered workloads. A maximum sustainable capacity would require additional load and deployment conditions.

\subsection{Crash findings and implementation revision}
Three initial recovery runs exceeded a 60-second startup timeout after Core was force-killed between scanner trials. Diagnostics captured inactive transactions holding write locks and repeated native-fact write conflicts. Ordinary inter-trial shutdown was subsequently made graceful, while explicit predeadline restart trials retained forced termination. The successful scanner run therefore addresses a different interruption schedule. The original failures remain evidence of the risk of coupling startup to background transactions.

\begin{table}[ht]
\caption{Paired interruption experiment, median elapsed seconds with observed ranges. Three trials per version.}
\centering\small
\begin{tabularx}{\linewidth}{Xrr}\hline
Observed event & Original & Revised\\\hline
HTTP readiness & 15.968 & 1.121\\
Range & 13.696--16.163 & 0.891--1.219\\
Authorized draft read & 16.000 & 1.159\\
Range & 13.739--16.202 & 0.921--1.274\\
Overdue room closed & 0.958 & 1.146\\
Award settled & 15.885 & 16.109\\\hline
\end{tabularx}
\end{table}

In every revised trial, the authorized snapshot returned while its award remained pending. In every original trial, the snapshot followed award settlement. Both versions preserved the acknowledged source and revision, created one native fact and one Aura event for the tested solution, and closed the separate overdue room once. Award settlement in the revised trials still took 15.768--19.197 seconds. The change removed that wait from access to saved work. The small sample supports this observed ordering and descriptive timing comparison.

\section{Discussion and Limitations}
The results answer RQ1 for the exercised revision, disclosure and replay conditions. RQ2 reveals the distinction between deadline admission, commit completion and response delivery. RQ3 identifies per-room retry contention and an availability dependency caused by synchronous award processing. The implementation revision demonstrates that acknowledged work can remain accessible while award recovery continues.

The central design implication is to treat draft persistence, disclosure and reward settlement as related operations with distinct completion conditions. Closure must keep the review state consistent with sealed submissions. Award processing can use durable pending records and asynchronous retries because it does not determine which draft is eligible for review. Applications should make that pending state visible to users until settlement is confirmed.

Several limits qualify the evaluation. All workloads ran on one host and one replica-set member. Majority write concern in that fixture does not exercise multi-node redundancy. Synthetic accounts and fixture programs omit classroom behavior. Instrumentation, forced scheduling and privileged deadline changes constrain generalization. The natural-expiry control covers one room. Selected schedules and final-state checks do not enumerate all histories or prove linearizability. Clock-derived offsets include sampling uncertainty. Access checks cover specified roles and transitions, with additional races remaining possible.

The controlled restart comparison uses an altered database transaction lifetime and a pause at one identified award-processing point. Its timings cannot be read as a production restart objective. The revised guard suite passed eleven reported test-runner checks, including nested subtests, but the original large workload results have not all been repeated on the revised source. Source-version attribution is therefore essential.

The educational literature establishes motivation for peer review and exposes questions about engagement and feedback quality. This study collects no learner outcomes. Claims about improved understanding, grades or feedback would require consented educational evaluation with appropriate measures and comparisons.

\section{Artifact and Reproducibility}
The local supplement contains protocols, harnesses, raw observations, independent analysis scripts, selected source snapshots, dependency locks and SHA-256 manifests. The original evidence archive contains the completed workloads and retained failures. A restart addendum contains the implementation patch, paired trial observations and source hashes. A fresh extraction of the original archive installed its locked dependencies, passed all eleven reported Study Rooms checks and repeated the 30-trial ordering sweep. This was a same-host replay. The browser track requires the compatible full application checkout because the scoped archive excludes unrelated feature implementations.

No permanent public artifact identifier has been assigned to this draft. The accompanying files allow author and reviewer inspection, and the availability statement must be updated when a public release is deposited. The evidence distinguishes raw measurements, capture-time assertions and independently recomputed comparisons. That distinction is necessary where socket privacy observations retain checks rather than complete response bodies.

\section{Conclusion}
CollegeHubs combines revision checks, database-time admission and transactional sealing to support a timed private-to-review workflow. Successive edits, controlled ordering interventions and response-loss experiments expose the behavior of that composition. The experiments also revealed a startup dependency on award transactions. A revised background worker allowed draft retrieval before award settlement in all three paired follow-up trials, reducing the observed median retrieval time from 16.000 to 1.159 seconds in the specified fixture. The study provides evidence for a bounded application design and a documented recovery improvement, with deployment-scale and educational evaluation remaining future work.
'''
# Preserve the existing disclosure accurately during this research revision.
declaration=old[old.index('\\section*{AI Use Declaration}'):old.index('\\begin{thebibliography}')]
manuscript=header+body+related+design+methods+declaration+refs
manuscript=manuscript.replace(r'\emergencystretch=1em',r'\emergencystretch=3em')
manuscript=manuscript.replace(r'\titlerunning{Deadline-Aware Draft Persistence}',r'\titlerunning{Deadline Admission and Restart Recovery}')
manuscript=manuscript.replace(r'\texttt{2358a9056ab8c25203645540264b0d4feeccdd34}',r'\texttt{2358a9056ab8} (full identifier in the artifact)')
manuscript=manuscript.replace('Chrome 158.0.8127.108','Chrome version 158 (build 158.0.8127.108)')
manuscript=manuscript.replace('Screenshots, draft-only local storage','Screenshots, draft-only session storage')
manuscript=manuscript.replace(r'{Xrr}',r'{Xr@{\hspace{1em}}r}')
(out/'CollegeHubs_Research_Draft.tex').write_text(manuscript,encoding='utf-8')
shutil.copy(root/'output/paper/svproc.cls',out/'svproc.cls')
print(out)
