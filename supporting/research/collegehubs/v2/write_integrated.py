from pathlib import Path
import shutil
root=Path(__file__).resolve().parents[3];out=root/'output/paper-v3';out.mkdir(exist_ok=True)
old=(root/'output/paper-v2/CollegeHubs_Research_Draft.tex').read_text(encoding='utf-8')
header=old[:old.index('\\begin{abstract}')]
related=old[old.index('\\section{Related Work}'):old.index('\\section{System Design}')]
design=old[old.index('\\section{System Design}'):old.index('\\section{Experimental Method}')]
design=design.replace('Each award transaction has a 1.5-second client-side timeout.','Each award transaction has a 1.5-second driver timeout budget; this does not preempt arbitrary application callbacks.')
start=design.index('\\begin{figure}');end=design.index('\\subsection{Separating closure',start)
design=design[:start]+r'''\begin{figure}[ht]
\centering
\fbox{\parbox{0.92\linewidth}{\small
\textbf{Save transaction}\\
Read the participant's revision and frozen status\\
$\downarrow$ First room update: active state and database time $<d$\\
$\downarrow$ Update the participant's draft conditionally\\
$\downarrow$ Final room update: repeat the deadline condition\\
$\downarrow$ Commit transaction; then read the response snapshot\\[5pt]
\textbf{Competing closure transaction}\\
Update the same room record from active to review when due; seal all participant drafts; commit together.
}}
\caption{Save and closure contend on the room record. A successful final check precedes commit. The ordering sweep places interventions before the first check, after each check, after the draft update, and after transaction completion.}
\label{fig:sequence}
\end{figure}

''' +design[end:]
intro=r'''\begin{abstract}
A timed peer-review session must decide which private draft becomes reviewable and keep acknowledged work accessible during recovery. We study this contract in CollegeHubs, an eight-participant programming workflow using persisted deadlines, revision checks and transactional sealing. On the revised implementation, 600 successive edits returned exact acknowledgements and 272 sealed drafts matched their latest acknowledged versions. A 30-trial intervention sweep exposed the distinction between deadline admission and commit completion. In a separate workload without injected pauses, three saves passed the first deadline check but failed the final check. Crash experiments revealed that synchronous award processing delayed access to saved drafts. With the database's default transaction lifetime, separating award processing reduced median draft retrieval from 87.779 to 1.103 seconds across three trials per version, while award settlement remained approximately 87 seconds. Eighteen backlog trials settled 900 awards and preserved all 1,528 monitored draft reads. Browser tests confirmed local-text retention after controlled deadline refusals. These synthetic, single-host experiments provide a reproducible application case study of admission, disclosure and recovery, with explicit source attribution and limits on timing and educational claims.
\keywords{peer code review, deadline admission, transactions, crash recovery, fault injection}
\end{abstract}

\section{Introduction}
Timed peer code review separates individual problem solving from shared inspection. At the transition, the application must identify the eligible saved version, expose it consistently and allow participants to retrieve it. Conflicting revisions, uncertain responses and process interruption make these requirements observable beyond the countdown displayed in a browser.

CollegeHubs implements institution-scoped Study Rooms in which each participant edits a separate program before reviewing peers' solutions. We examine three clauses of this workflow: admission of a draft before the deadline check, consistent sealing and disclosure, and access to acknowledged work during ancillary award recovery. Revision checks and transactions are established techniques. The contribution is an executed analysis of their composition, the failure boundaries it exposes, and an implementation change evaluated against those boundaries.

We ask three questions:
\begin{enumerate}
\item[RQ1.] Which revision, replay and disclosure properties hold in the exercised workflow?
\item[RQ2.] What does the deadline check guarantee, and when does its position affect ordinary and deliberately delayed saves?
\item[RQ3.] Can acknowledged work remain accessible while award transactions recover or a pending-award backlog drains?
\end{enumerate}
The evaluation first identifies behavior in an original implementation, then validates the revised implementation under repeated editing, ordering and recovery workloads. Separate profiling observations describe the cost of room-level contention. No student outcomes are measured.
'''
contract=r'''
\subsection{Contract and evidence mapping}
Table~\ref{tab:contract} connects each property to its mechanism and exercised evidence. The stronger alternative of committing every accepted draft before expiry is not the implemented contract: the final successful database-time check occurs before commit. The sequence in Fig.~\ref{fig:sequence} leaves a check-to-commit interval. The experiments characterize that interval and selected failures; they do not prove that stricter deadline disciplines are impossible in other designs.

\begin{table}[ht]
\caption{Properties, mechanisms and evaluated scenarios.}
\label{tab:contract}\centering\small
\begin{tabularx}{\linewidth}{p{0.23\linewidth}XX}\hline
Property & Enforcing mechanism & Evidence\\\hline
Revision consistency & Expected revision checked inside the transaction & Successive edits; revision-check ablation\\
Deadline admission & Two database-time room checks & Offset cohorts; ordering sweep; ordinary timing\\
Consistent disclosure & Atomic room transition and draft sealing; scoped access & Closure ablation; sealing checks; HTTP/socket matrix\\
Latest identical replay & Match current revision and payload & Postcommit response loss; postclosure replay\\
Access during awards & Listener and reads independent of award settlement & Paired restarts; backlog read probes\\\hline
\end{tabularx}
\end{table}
'''
methods=r'''\section{Experimental Method}
\subsection{Environment and source versions}
Experiments ran on 8--10 December 2026 on one Windows x64 host with an Intel Core i5-13450HX, 16 logical CPUs and approximately 15.6 GiB memory. Node.js 24.12.0, Mongoose 8.24.4 and MongoDB 7.0.14 were used. Each database workload used synthetic identities and a disposable single-member replica set. Database workloads ran sequentially. Locally specified protocols, amendments, failed runs, source hashes and raw observations are retained in the artifact.

We label the original source \textbf{B}, based on commit \texttt{2358a9056ab8}, and the revised award-worker implementation \textbf{R}, identified by its captured patch and file hashes. The working-tree patch is essential because a Git base identifier alone does not identify R. Table~\ref{tab:versions} distinguishes executed source versions. An earlier 504-first-save workload is retained in the artifact but is superseded here by successive editing.

\begin{table}[ht]
\caption{Executed tracks and their source attribution. Counts are per version unless indicated.}
\label{tab:versions}\centering\small
\begin{tabularx}{\linewidth}{Xp{0.12\linewidth}p{0.42\linewidth}}\hline
Track & Source & Scope\\\hline
Editing, offsets, natural expiry & B, R & 600 successive edits; 34 rooms; 272 sealed drafts\\
Ordering sweep & B, R & 30 intervention trials\\
Recovery/access & B, R & 12 scanner/restart trials; 30 response-loss trials; 192 access cases\\
Safeguard ablations & B & Ten paired trials for each of three safeguards\\
Contention profiling & B & 288 burst and 2,880 paced saves\\
Browser response loss & B & Nine controlled cases\\
Restart, 12-second lifetime & B, R & Three trials per version\\
Restart, default lifetime & B, R & Three trials per version\\
Award backlog & R & 18 trials; 10/40/100 awards\\
Ordinary deadline timing & R & 18 offset rooms; 144 final attempts\\
Browser deadline refusal & R & Three controlled cases\\\hline
\end{tabularx}
\end{table}

Repeated-condition timings are reported descriptively as medians and observed ranges. Three repetitions are not a basis for deployment reliability estimates. Requests within a room or trial share resources and are not independent samples. We do not pool unlike workloads into one success percentage.

\subsection{Editing and deadline experiments}
The editing workload uses one and four concurrent rooms, eight participants per room, five successive revisions per participant and three repetitions. Payloads rotate among 128, 1024 and 8192 bytes, producing 600 measured calls per source version. Separate cohorts target offsets of $-2000$, $-1000$, $-500$, $-250$, $-100$ and $+100$ ms, with three eight-participant rooms per offset. Each participant first saves an initial draft and then attempts a new revision. These cohorts use fixture-shortened deadlines. One additional room retains its naturally elapsed five-minute deadline, with initial, middle and final edits. The analyzer reconstructs exact acknowledgements from returned revision/hash pairs and checks final sealing and identical replay.

The ordering sweep crosses five intervention positions with zero or 650 ms delays, repeated three times in seeded orders. Each room first acknowledges revision one. Its fixture deadline is placed approximately 500 ms ahead, revision two is attempted, and closure is scheduled near deadline plus 25 ms. The 650 ms pause deliberately exceeds the remaining budget; it is a controlled abstraction, not a model of typical network delay. Hooks intervene before the first check, after that check, after the solution update, after the final check and after transaction completion.

A separate R workload runs the 18 offset rooms without injected pauses. In-memory hooks and driver command monitoring record invocation, check return, commit-command start/success and response. The analyzer selects the successful draft commit before the save-completion hook, excluding later snapshot transactions. Database clock samples estimate dispatch and command offsets, with round-trip time retained. They do not expose the exact internal predicate or physical commit timestamp; a late acknowledgement alone cannot establish a late commit. The isolated workload consumes its seed differently from the earlier full workload and is not a paired timing comparison.

Earlier B ablations removed revision checks, the final deadline check or transactional closure. Ten paired trials per safeguard used a corresponding conflict, pause or interruption. Each ablation evaluates a selected mechanism within CollegeHubs, not a competing educational platform.

\subsection{Recovery, access and browser scenarios}
Scanner trials insert one, 100 or 125 rooms, each with eight solution records, repeated three times. Three additional trials stop Core before expiry and restart it with 125 overdue rooms and the database retained. This composition uses actual Core routes, realtime handlers and the scanner, omitting unrelated workers. Database observer reads measure first visibility; startup closures are left-censored and delays are upper bounds, not exact commit times.

Thirty HTTP trials suppress a downstream response after a proxy receives a complete successful upstream save. Ten trials retry the latest revision before expiry, ten retry after closure, and ten advance to a newer revision before replaying the older request. The access matrix has 192 HTTP/socket cases across four lifecycle conditions, four roles and three repetitions. Further cases exercise publication privacy, membership changes, revoked sessions and expired tokens.

The B browser track uses the actual React editor for nine response-loss cases: three each for identical retry, closure synchronization and conflict with a newer revision. The R refusal track has three cases. After acknowledging revision one, the user enters different local text. The harness intercepts the next outgoing save, moves the fixture deadline to database now and forwards the request, delivering the server's actual refusal unchanged. It checks sealed state, local text, controls, draft-only session storage and same-tab reload. These use Chrome 158.0.8127.108 and a Vite development server. The R scenario deliberately creates browser/server deadline disagreement; it is not an ordinary network-latency measurement.

\subsection{Contention, restart and award backlog}
B profiling fixes 32 concurrent callers and distributes them among 16 rooms of two participants, eight of four and four of eight. Three rotated repetitions produce 288 burst saves. Each repetition has 32 saves and 96 transaction-wrapper invocations; extra callback attempts count retries across the service path, not only its draft update. Three further 30-second paced workloads use per-user intervals of 2000, 1000 and 667 ms with at most one in-flight request per user. There is one run per rate.

The paired restart experiments launch the production Core entry point for B and R. A scorer hook pauses after an uncommitted native-fact insertion. An observer verifies invisibility and pending status, terminates Core, makes a separate room overdue and starts a replacement on the retained database. Three trials per version reverse order in the second pair. The first experiment sets the transaction lifetime to 12 seconds. The follow-up leaves it unchanged and queries the effective default, 60 seconds. Its observation deadline is prospectively extended from 40 to 180 seconds. Listener readiness, authorized draft retrieval, overdue closure and award settlement are observed separately. Final checks require the original acknowledged revision/hash, one fact, one Aura event, and one closure sealing two drafts.

R backlog experiments cross 10, 40 and 100 pending awards with normal and temporarily stalled processing, repeated three times. There are two participants per room with distinct synthetic identities. Most drafts are fixture-inserted; the first and last monitored drafts receive a subsequent real service acknowledgement. All rooms are sealed through the actual closure service before Core starts. The stalled condition delays one scorer callback for two seconds and throws while child-process age is below 15 seconds, then permits ordinary scoring. Serial HTTP probes retrieve both monitored drafts about every 250 ms after the preceding cycle. Observation ends two seconds after all awards settle or at 90 seconds. The database lifetime remains at its queried default. This tests a bounded application stall, not permanent database failure.
'''
results=r'''\section{Results}
\subsection{Revision preservation and deadline admission}
Both B and R returned exact acknowledgements for all 600 successive edits and closed all 34 boundary rooms with 272 sealed drafts matching their latest exact acknowledgements. All 272 postclosure identical replays per version recovered the expected state. Each natural five-minute room accepted five final saves and rejected three. In R, the refused natural-session requests were dispatched approximately 15, 108 and 265 ms after estimated expiry. They were not three observed predeadline requests rejected under low load.

Table~\ref{tab:offsets} separates the offset outcomes. All predeadline-cohort refusals occurred at the $-100$ ms target. In the ordinary timing run, actual dispatch estimates for that cohort ranged from $-96.028$ to $-82.967$ ms. Dispatch before expiry does not guarantee that the database admits the operation before expiry.

\begin{table}[ht]
\caption{Accepted final saves per 24 requests at each target dispatch offset. Timing medians include accepted saves only, in the separate R instrumented run.}
\label{tab:offsets}\centering\small
\begin{tabularx}{\linewidth}{r r r r X}\hline
Offset, ms & B & R & R timing & Check return to commit acknowledgement, ms\\\hline
$-2000$ & 24 & 24 & 24 & 3.054\\
$-1000$ & 24 & 24 & 24 & 2.838\\
$-500$ & 24 & 24 & 24 & 2.530\\
$-250$ & 24 & 24 & 24 & 2.862\\
$-100$ & 14 & 15 & 13 & 3.396\\
$+100$ & 0 & 0 & 0 & ---\\\hline
\end{tabularx}
\end{table}

In both versions, the 30-trial ordering sweep produced 21 accepted saves and nine deadline refusals. All zero-delay trials accepted the new revision. With a 650 ms pause, positions before the first check, after the first check or after the solution update rejected all three attempts each. Pauses after the final check or after transaction completion accepted all three each. Final sealing matched the last exact acknowledgement in every trial. The after-final-check intervention exposed the precommit interval; the after-transaction intervention delayed only the response to already committed work.

The ordinary R timing run accepted 109 of 144 final attempts and preserved all 144 sealed drafts. Of the eleven refusals at $-100$ ms, eight failed their first check in the last transaction attempt and three passed that check but failed the final one. Thus, the second check affected ordinary instrumented execution without an injected pause. For accepted saves in this cohort, dispatch-to-final-check-return had a median of 60.127 ms and the subsequent commit acknowledgement took a median 3.396 ms. All 109 accepted saves had matched commit-command start and success observations before estimated expiry. No observed bracket crossed expiry in this run. This measures an ordinary local interval while leaving the injected-pause hazard intact.

In the B ablations, each weakened safeguard exposed its corresponding violation in ten of ten trials, compared with zero in the full version's ten matched trials per scenario: conflicting payloads accepted at one revision, a save retained after a pause across the cutoff, or a review room visible with only one of two solutions sealed. These are scenario-specific observations.

\subsection{Response loss, disclosure and user recovery}
Both B and R completed all 30 HTTP response-loss cases and all 192 access cases. Latest identical replay recovered the saved draft before expiry and after closure; superseded replay conflicted without replacing the newer revision. Each complete recovery run passed 258 recorded checks including preconditions and supplementary revocation cases. Some socket outcomes are retained as capture-time assertions rather than complete response bodies.

All nine B browser cases preserved their expected server revision and local text. The three R deadline-refusal cases received actual HTTP 409 / STUDY\_CLOSED responses. The earlier revision stayed sealed, while the new text remained visible as ``Local copy only,'' with no save/retry action able to replace sealed work. Draft text survived same-tab reload. The optional ``Use saved draft'' action was absent after reload because the conflict flag was not retained; the sealed comparison remained visible. We therefore claim local-copy recovery, not availability of every recovery action. Earlier failed browser harness runs involving selectors and readiness are retained in the artifact.

\subsection{Scanner behavior and contention}
Each source version completed the 12 scanner/restart trials, closing 1053 fixture rooms with eight sealed solutions each. B's largest first-observation upper bounds were 2.918 seconds for timer trials and 3.668 seconds for restart trials. In B's 125-room restart trials, 100 rooms were closed at readiness. R starts its scanner asynchronously, so B's readiness-time counts and delays must not be transferred to R. A one-second scan interval alone does not bound backlog completion.

All 3168 measured B profiling saves matched their proposed acknowledgement and persisted state. Across three burst repetitions, average extra callback attempts were 31.0, 88.0 and 207.7 for two, four and eight participants per room. Relative to 96 transaction invocations per repetition, these are 32.3\%, 91.7\% and 216.3\% additional attempts. They are not percentages of 96 saves, nor direct CPU or latency costs. Figure~\ref{fig:cost} shows that latency did not increase monotonically in every repetition. The observations do not establish a universal per-peer cost.

\begin{figure}[ht]\centering
\includegraphics[width=\linewidth]{baseline-profile-cost.pdf}
\caption{B profiling with 32 callers. Each point is one batch; lines connect the same repetition across layouts. Latency uses the arithmetic median of 32 durations. Instrumentation and shared-host effects remain part of the measurement.}
\label{fig:cost}
\end{figure}

The paced runs completed 480, 960 and 1440 saves, approximately 16, 32 and 48 saves/s over their observation windows, with no missed busy opportunities or launches after the target window. These finite offered loads do not locate a saturation ceiling.

\subsection{Restart availability and pending awards}
Three initial B recovery runs exceeded a 60-second startup timeout after forced termination during background work. Diagnostics recorded inactive transactions holding write locks and repeated native-fact write conflicts. Routine inter-trial teardown was subsequently made graceful; explicit restart trials retained process termination. The original failures remain part of the evidence.

The paired experiments isolate the availability dependency more directly. Under the 12-second transaction-lifetime fixture, median draft retrieval was 16.000 seconds for B and 1.159 seconds for R. The default-lifetime follow-up produced the timings in Table~\ref{tab:restart}. In all three R trials, retrieval returned while the award was pending. In all three B trials it followed settlement. Both versions preserved the draft and produced one native fact and one Aura event. The separate overdue room closed once with two sealed drafts in every trial.

\begin{table}[ht]
\caption{Default 60-second transaction lifetime: median elapsed seconds from replacement launch, with observed ranges. Three trials per source version.}
\label{tab:restart}\centering\small
\begin{tabularx}{\linewidth}{Xrr}\hline
Event & B & R\\\hline
Draft retrieval & 87.779 & 1.103\\
Range & 87.326--88.199 & 0.994--1.228\\
Award settlement & 87.331 & 87.131\\
Range & 86.067--87.728 & 86.896--88.134\\
Overdue room closure & 1.139 & 1.093\\\hline
\end{tabularx}
\end{table}

Award settlement still took approximately 87 seconds in R. The change removed that wait from draft access rather than removing the underlying settlement delay. The 12-second and default-lifetime runs have different observation budgets and collection times; they support a sensitivity comparison, not an isolated causal estimate of the lifetime parameter or a production restart objective.

All 18 R backlog trials settled their 900 expected awards with one fact and event per award. All 1528 monitored HTTP reads preserved the expected acknowledged revision and content, and each trial observed retrieval while an award remained pending. Table~\ref{tab:backlog} reports time to complete settlement, including startup and observation delay. The largest measured read duration was 97.5 ms under these low-rate probes.

\begin{table}[ht]
\caption{R award backlog: median full-settlement seconds (range), three trials per condition.}
\label{tab:backlog}\centering\small
\begin{tabularx}{\linewidth}{rXX}\hline
Awards & Normal & Temporarily stalled\\\hline
10 & 1.653 (1.445--1.895) & 16.802 (16.743--16.902)\\
40 & 5.255 (5.248--5.358) & 15.366 (15.322--20.106)\\
100 & 12.523 (12.497--13.027) & 17.466 (17.464--17.498)\\\hline
\end{tabularx}
\end{table}

Stalled drain times were not monotonic in backlog size. Captured hook counts differed because cursor movement and retry scheduling changed when the failed award was revisited. The bounded callback stall also illustrates that a driver timeout budget does not preempt arbitrary JavaScript execution. These trials establish recovery for the exercised bounded failures, not a universal worker throughput bound.
'''
ending=r'''\section{Discussion and Limitations}
The results connect the workflow's three clauses. RQ1 is supported by exact-acknowledgement, sealing, replay and access checks for the exercised cases. RQ2 distinguishes admission from commit completion and shows that the final check matters even without injected pauses. RQ3 shows acknowledged work remaining accessible while award settlement is pending, across both a controlled crash and bounded backlogs.

The design implication is to keep eligibility and disclosure atomic while allowing ancillary settlement to recover independently through durable pending records. A pending award must not be confused with a missing draft. Likewise, a preserved local copy after rejection is not an accepted submission. The browser should communicate those distinctions explicitly.

The evaluation is limited to one host, a single-member replica set and synthetic programs. Majority write concern here does not test multi-node redundancy or physical-host failure. Selected intervention positions do not enumerate all interleavings or prove linearizability. Fixture deadlines, command monitoring, polling and development-server behavior limit timing transfer. The ordinary timing experiment observes client-side command boundaries and clock estimates, not exact internal commit timestamps. Three repeats per condition support descriptive comparisons; larger samples and other hosts would be needed for broader performance inference.

R now has direct repeated-edit, ordering and recovery evidence, but B profiling, ablations and its nine browser response-loss cases retain their source attribution. The backlog tests contain only two service-acknowledged monitored drafts per trial; other drafts are fixtures. The temporary scorer failure and the single interrupted-transaction location do not cover permanent failures or arbitrary crash points. Local storage recovery was checked only through same-tab reload. No learning, engagement or feedback-quality outcomes were collected.

\section{Artifact and Reproducibility}
The local combined artifact contains the original scoped source under \path{baseline/}, the revised Core source at its root, dependency locks, protocols, raw observations, analyzers, amendments, retained failures and SHA-256 manifests. Individual run hashes identify the evaluated version. A fresh extraction of the combined revised package installed 332 locked dependencies with installation scripts disabled, passed all eleven reported Study Rooms guard checks and repeated the 30-trial ordering sweep with the expected 21 acceptances and nine refusals. All final sealing and revision/hash checks passed. The final package adds this replay evidence and manuscript; runtime bytes are compared with the tested extraction. This is a same-host check using a potentially cached MongoDB binary, not independent replication or a rerun of every workload.

Browser harnesses, selected UI sources and screenshots are included as evidence, but complete browser replay requires the compatible full application checkout because unrelated feature implementations are excluded from the scoped distribution. No permanent public artifact identifier has been assigned. The availability statement must be updated after the final package is deposited and its access checked.

\section{Conclusion}
CollegeHubs illustrates how a timed private-to-review workflow can combine revision checks, deadline admission and atomic sealing while keeping acknowledged work accessible during award recovery. Repeated workloads preserved the last exact acknowledgements. Controlled interventions exposed the precommit deadline interval, and ordinary instrumented saves showed cases where the final check prevented admission after the first check had passed. Separating award settlement from startup and reads preserved access during the tested interruptions and backlogs. These results support a bounded systems case study, with deployment-scale, multi-node and educational evaluation remaining open.
'''
tail=old[old.index('\\section*{AI Use Declaration}'):]
paper=header+intro+related+design+contract+methods+results+ending+tail
paper=paper.replace(r'\begin{document}',r'\begin{document}'+'\n'+r'\setlength{\tabcolsep}{5pt}'+ '\n'+r'\renewcommand{\arraystretch}{1.08}')
paper=paper.replace(r'\def\UrlFont',r'\newcolumntype{Y}{>{\raggedright\arraybackslash}X}'+'\n'+r'\newcolumntype{P}[1]{>{\raggedright\arraybackslash}p{#1}}'+'\n'+r'\def\UrlFont')
paper=paper.replace(r'{p{0.23\linewidth}XX}',r'{P{0.23\linewidth}YY}')
paper=paper.replace(r'{Xp{0.12\linewidth}p{0.42\linewidth}}',r'{YP{0.12\linewidth}P{0.42\linewidth}}')
paper=paper.replace(r'{r r r r X}',r'{r r r r Y}').replace(r'{rXX}',r'{rYY}')
paper=paper.replace(r'{Xrr}',r'{Xr@{\hspace{1em}}r}')
(out/'CollegeHubs_Integrated_Research_Draft.tex').write_text(paper,encoding='utf-8')
shutil.copy(root/'output/paper-v2/svproc.cls',out/'svproc.cls')
shutil.copy(root/'research/collegehubs/v2/revised-validation/baseline-profile-cost.pdf',out/'baseline-profile-cost.pdf')
print(out)
