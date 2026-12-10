"""Build paper v5 from preserved v4 and verified comparison records."""
from pathlib import Path
from statistics import median
import hashlib,json,shutil
BASE=Path(__file__).resolve().parent;ROOT=BASE.parents[3];OUT=ROOT/'output/paper-v5';OUT.mkdir(exist_ok=True)
RUN=BASE/'performance-runs/2026-12-10T09-42-18-642Z'
data=json.loads((RUN/'analysis.json').read_text());summary=json.loads((RUN/'summary.json').read_text());audit=json.loads((RUN/'audit.json').read_text())
assert data['jobs']==90 and data['requests']==1440 and not data['issues'] and not audit['issues']
for file,digest in json.loads((RUN/'regeneration.json').read_text())['byteIdenticalOutputs'].items():assert hashlib.sha256((RUN/file).read_bytes()).hexdigest()==digest
RACES=BASE/'race-runs/2026-12-10T05-59-43-230Z'
assert not json.loads((RACES/'analysis.json').read_text())['issues']
assert not json.loads((RACES/'audit.json').read_text())['issues']
src=ROOT/'output/paper-v4/CollegeHubs_Research_Draft_v4.tex';text=src.read_text(encoding='utf-8')
def replace(old,new):
 global text
 assert text.count(old)==1,old[:100]
 text=text.replace(old,new)
replace('Deadline Admission and Restart Recovery in Timed Peer Code Review: A CollegeHubs Case Study','Deadline Admission and Coordination in Timed Peer Code Review: A CollegeHubs Case Study')
replace(r'\titlerunning{Deadline Admission and Restart Recovery}',r'\titlerunning{Deadline Admission and Coordination}')
a=text.index(r'\begin{abstract}');b=text.index(r'\section{Introduction}',a)
text=text[:a]+r'''\begin{abstract}
Timed peer code review must determine which private draft becomes reviewable while preserving access to acknowledged work. We examine deadline admission, transactional sealing and recovery in CollegeHubs. Controlled interventions distinguish the final database-time check from commit completion. Separating award processing from startup and reads reduced median draft retrieval from 87.779 to 1.103 seconds in a default-lifetime interruption fixture, while settlement still took approximately 87 seconds. We then compare shared-room write checks with read-only eligibility checks, retaining separate participant drafts and atomic closure. Both variants passed eleven existing guard tests; 48 adversarial trials reached 45 intended schedules, with three control schedules blocked and no observed final-state violations. Across five paired burst batches at each of three room layouts, the candidate had no extra draft callback attempts in 480 saves, while control means ranged from 0.8125 to 4.9000 per save. At a target dispatch offset of $-100$ ms, the candidate accepted 40/40 requests versus 16/40, but median complete-closure observation was later: 76.361 versus 34.213 ms after estimated expiry. These single-host synthetic experiments expose a coordination tradeoff and support a bounded application case study, not exhaustive correctness, production-capacity or educational-effectiveness claims.
\keywords{peer code review, deadline admission, transactions, contention, recovery}
\end{abstract}

'''+text[b:]
replace('The contribution is an executed analysis of their composition, the failure boundaries it exposes, and an implementation change evaluated against those boundaries.', 'The contribution is an executed analysis of their composition, the failure boundaries it exposes, and controlled implementation comparisons. We distinguish the benefit of decoupling award recovery from the cost of coordinating saves through a shared room record.')
replace('We ask three questions:','We ask four questions:')
replace(r'\item[RQ3.] Can acknowledged work remain accessible while award transactions recover or a pending-award backlog drains?',r'''\item[RQ3.] Can acknowledged work remain accessible while award transactions recover or a pending-award backlog drains?
\item[RQ4.] Can read-only room checks preserve the exercised save/closure properties, and how do retries, deadline refusals and closure delay differ from shared-room writes?''')
replace('Separate profiling observations describe the cost of room-level contention. No student outcomes are measured.', 'Historical profiling motivates a contemporaneous paired comparison of the revised service and an isolated coordination variant. The comparison retains cases where the candidate performs worse. No student outcomes are measured.')
replace('The save path updates the room inside the transaction before and after changing the solution.', 'In the original and revised implementations, the save path updates the room inside the transaction before and after changing the solution.')
replace('The implementation checks the active deadline condition at both room writes surrounding the solution update.', 'The original and revised implementations check the active deadline condition at both room writes surrounding the solution update; the experimental candidate replaces those writes with reads.')
replace(r'\caption{Save and closure contend on the room record.',r'\caption{Original and revised save/closure paths contend on the room record.')
anchor=r'\subsection{Contract and evidence mapping}'
replace(anchor,r'''\subsection{Experimental coordination alternative}
The existing schema already has one solution document per participant. The candidate changes coordination rather than storage layout. In both save and early submission, it replaces the two conditional room updates with session-scoped reads using the same active-state and database-time predicate. Revision checks, solution writes, transaction options, latest-revision replay, response snapshots, closure and award handling remain unchanged. The candidate is loaded from a hashed research-only copy; it has not replaced the application implementation.

A read-only room check can see stale snapshot state \cite{r4}. The candidate therefore does not treat repeated reads as a freshness lock. Its design argument relies on the solution write: a new save modifies its participant's solution, while closure modifies every participant solution and the room in one transaction. A competing closure and save thus overlap on a solution document even when they do not both write the room. The argument assumes that active membership and the deadline are unchanged through supported APIs, each participant has exactly one solution, and closure writes every solution, including empty drafts. It does not cover partial closure or a future active-room cancellation operation. Controlled stale-snapshot and interrupted-closure tests challenge these assumptions; they do not prove all possible schedules safe.

'''+anchor)
replace('The working-tree patch is essential because a Git base identifier alone does not identify R.', r'The working-tree patch is essential because a Git base identifier alone does not identify R. In the contemporaneous coordination comparison, \textbf{R-WRITE} is that revised service and \textbf{C-READ} is its isolated read-check variant. C-READ inherits R\textquotesingle{}s award handling; it is not compared against historical B profiling as if those were paired runs.')
# Avoid an additional text-symbol package for the apostrophe.
text=text.replace(r'R\textquotesingle{}s',"R's")
replace(r'Browser deadline refusal & R & Three controlled cases\\\hline',r'''Browser deadline refusal & R & Three controlled cases\\
Coordination guards & R, C & 11 guards per arm; correct variant verified in Core children\\
Coordination races & R, C & 24 trials per arm; 45 reached schedules overall\\
Paired burst comparison & R, C & Five batches/layout/arm; 480 saves per arm\\
Paired deadline comparison & R, C & Five rooms/offset/arm; 240 saves per arm\\\hline''')
replace(r'Counts are per version unless indicated.',r'Counts are per version unless indicated; C denotes C-READ and R denotes R-WRITE in the coordination rows.')
anchor=r'\section{Results}'
replace(anchor,r'''\subsection{Paired coordination comparison}
Before performance measurement, three fresh snapshot transactions per arm exercised the actual deadline-check function across expiry. Both variants accepted the first check and refused the second after database-observed expiry. The unchanged Study Rooms guard suite ran in isolated processes; load logs confirmed the intended variant in the test process and its three Core subprocesses.

Eight adversarial scenarios were repeated three times per arm in fresh eight-person rooms: competing payloads at one revision; closure against a stale save; saves held after their solution update or final check; closure held after its uncommitted room transition; an exception after its first sealing write; early submission against a new save; and an HTTP response destroyed after a successful save, followed by latest and superseded replays. Barriers record whether the intended order is reached. A five-second blocked-order window does not count as an exercised schedule. An independent connection reads the room and all solutions in one observer transaction, avoiding apparent partial states caused by separate queries. The final-state oracle includes known committed writes whose responses were lost.

The performance schedule uses seed 20261210 and alternating arm order within paired blocks. Each job has a fresh process, database and single-member MongoDB 7.0.14 replica set, a 100-connection maximum pool, snapshot read concern and majority write concern. Two four-job pilots are retained and excluded. The second pilot added a closure-invocation counter so callback retries have an explicit denominator. Warmup and 1024-byte payloads are identical within pairs. Thirty burst jobs hold callers at 32 across 16 rooms of two, eight rooms of four, and four rooms of eight, repeated five times per arm: 960 measured saves. The remaining deadline budget is checked to exceed 30 seconds at dispatch.

Sixty additional jobs use eight participants and five rooms per arm at each of the six offsets in Table~\ref{tab:paired-deadline}, producing 480 final requests. These fixture deadlines are set 2500 ms ahead before dispatch scheduling. An explicit closure loop and an independent snapshot observer start at estimated deadline plus 25 ms; subsequent iterations wait 25 ms after the preceding one finishes. Calls do not overlap within the explicit loop. Unchanged service snapshots can also initiate closure, and operation labels retain those calls. First observed complete disclosure is an observation upper bound, not an exact commit timestamp or a production scanner delay.

The primary cost measure is extra draft-transaction callback attempts per measured save. All-service and closure retries retain their own invocation denominators. We report each paired batch and descriptive differences; requests within a room are not independent replications. Accepted latency distributions exclude refusals, whose outcomes and durations are retained separately. The frozen analyzer checks acknowledgements, command-correlated commit intervals and final state; a later audit checks source identity, schedules, runtime parameters and counters without altering observations.

'''+anchor)
# Historical diagnostic batches remain in the evidence archive; the contemporary table takes priority.
start=text.index('All 3168 measured B profiling saves');end=text.index('\nThe paced runs completed',start)
text=text[:start]+r'''All 3168 measured B profiling saves matched their proposed acknowledgement and persisted state. Historical burst batches had mean extra callback attempts of 31.0, 88.0 and 207.7 for two, four and eight participants per room, each against 96 transaction-wrapper invocations: 32.3\%, 91.7\% and 216.3\%. The supplemental nine-batch table retains the individual counts and latency distributions. These all-service counters differ from the draft-only denominator in the new comparison. Historical B measurements motivate the comparison but are not its control, and neither set establishes a universal per-peer cost.
''' +text[end:]
anchor=r'\section{Discussion and Limitations}'
new=r'''\subsection{Coordination correctness, cost and boundary tradeoff}
Both R-WRITE and C-READ passed all eleven unchanged guards. The adversarial suite completed 48 trials and reached 45 intended schedules. In three R-WRITE stale-save trials, closure could not finish while the save held its room write within the five-second window; these are blocked schedules, not successful executions of the intended stale-snapshot ordering. C-READ reached that ordering in all three trials: closure completed, and the resumed stale save returned DRAFT\_CONFLICT without overwriting sealed work. After release, the corresponding R-WRITE saves returned STUDY\_CLOSED. The refusal codes therefore differ even where the preservation property agrees.

All 48 final rooms closed once, sealing 384 solutions that matched their committed histories and stored hashes. No partial disclosure was observed in 756 control and 227 candidate snapshots. The unequal snapshot counts reflect held-test duration and are not performance samples. After-final-check pauses still allowed accepted saves in both arms. The controlled closure exception rolled back completely, and all six response-loss cases recovered the latest identical revision while rejecting superseded replay. These observations support the candidate for the exercised cases, not general correctness equivalence.

All 960 measured burst saves returned exact acknowledgements and matched persisted state. Table~\ref{tab:paired-burst} reports the five batches per layout/arm. The candidate had no extra draft callback attempts in its 480 burst saves. Control means rose from 0.8125 to 4.9000 extra attempts per save as writers were grouped into larger rooms. These are observations at fixed total callers, not a scaling law.

\begin{table}[ht]
\caption{Paired burst workloads: 160 saves per arm/layout. Extra attempts are draft callbacks beyond the first, per measured save. Service duration is the median of five batch medians, with their observed range.}
\label{tab:paired-burst}\centering\small
\begin{tabularx}{\linewidth}{rYrY}\hline
Peers & Arm & Extra/save & Service median, ms (range)\\\hline
'''
for s in summary['burst']:
 rows=[r for r in data['batches'] if r['type']=='burst' and r['peers']==s['peers'] and r['arm']==s['arm']];v=[r['acceptedServiceMedianMs'] for r in rows]
 new+=f"{s['peers']} & {s['arm']} & {s['extraDraftAttemptsPerSave']:.4f} & {median(v):.3f} ({min(v):.3f}--{max(v):.3f})"+r'\\'+'\n'
new+=r'''\hline\end{tabularx}
\end{table}

Median within-pair candidate-minus-control differences in batch-median service duration were $-58.279$, $-77.810$ and $-141.503$ ms at two, four and eight peers, respectively. The two-peer differences ranged from $-63.634$ to $+20.076$ ms: the candidate was slower in one pair. The corresponding four- and eight-peer ranges were $[-99.240,-27.239]$ and $[-203.308,-101.876]$ ms. These paired quantities are not obtained by subtracting the medians in Table~\ref{tab:paired-burst}.

\begin{table}[ht]
\caption{Paired deadline workloads: five rooms and 40 final requests per arm/offset. Complete-closure observation is the median delay after estimated expiry; it includes polling.}
\label{tab:paired-deadline}\centering\small
\begin{tabularx}{\linewidth}{rYYrr}\hline
Offset, ms & Accepted R-WRITE & Accepted C-READ & Closure R, ms & Closure C, ms\\\hline
'''
for offset in [-2000,-1000,-500,-250,-100,100]:
 a=next(s for s in summary['deadline'] if s['offsetMs']==offset and s['arm']=='R-WRITE');b=next(s for s in summary['deadline'] if s['offsetMs']==offset and s['arm']=='C-READ')
 new+=f"${offset:+d}$ & {a['accepted']}/40 & {b['accepted']}/40 & {a['closureObservationMs']['median']:.3f} & {b['closureObservationMs']['median']:.3f}"+r'\\'+'\n'
new+=r'''\hline\end{tabularx}
\end{table}

The candidate accepted all 40 requests at the $-100$ ms target, compared with 16/40 for the control. Actual estimated dispatch offsets ranged from $-98.751$ to $-84.677$ ms for C-READ and $-97.312$ to $-85.944$ ms for R-WRITE. Control refusals per room were 3, 5, 6, 5 and 5; the candidate had none. Both arms accepted all earlier-offset requests and refused all $+100$ ms requests. All 60 rooms sealed eight solutions matching committed histories.

The benefit in acceptance came with a closure tradeoff. At $-100$ ms, median first-observed complete closure was 76.361 ms after estimated expiry for C-READ, versus 34.213 ms for R-WRITE. The ranges were 29.701--90.576 and 30.102--44.475 ms; the median paired difference was $+43.242$ ms, with range $[-6.203,+60.474]$. Extra closure callbacks were 27 across 48 calls for the candidate and five across 21 for the control. Different accepted populations and response-triggered closure paths limit causal attribution of this difference. Accepted-only service p95 was also higher in the candidate at this offset, 146.767 ms for 40 accepted requests versus 121.976 ms for the control's 16. Those are selected populations, not matched-request latency comparisons.

In this new deadline workload, 175 control and 199 candidate accepted commit-command brackets were wholly before estimated expiry. One bracket in each arm straddled it; neither was wholly after. The control bracket extended from approximately $-1.155$ to $+2.400$ ms and the candidate bracket from $-2.458$ to $+6.535$ ms. Clock-sample RTTs were approximately 0.842 and 0.821 ms. These driver observations cannot locate the exact database commit relative to expiry and must not be pooled with the earlier ordinary timing run, where no bracket straddled expiry.

'''
replace(anchor,new+anchor)
a=text.index(r'\section{Discussion and Limitations}');b=text.index(r'\section{Artifact and Reproducibility}',a)
text=text[:a]+r'''\section{Discussion and Limitations}
The results answer distinct parts of the workflow contract. RQ1 is supported by the recorded revision, replay and disclosure checks. RQ2 distinguishes admission from commit completion and identifies ordinary cases where the final check changes the outcome. RQ3 shows access to acknowledged drafts while awards remain pending. For RQ4, shared-room writes were not necessary for the properties exercised in the candidate's tests, under the stated all-solutions closure and immutable active-room assumptions. The candidate reduced observed burst retries and near-deadline refusals, but complete disclosure was sometimes later and closure retries increased at the tightest predeadline offset. This is a coordination tradeoff, not a universally superior design.

\textbf{Internal validity.} The study uses one host and a single-member replica set. Majority write concern here does not test redundant nodes or host failure. Hooks, command monitoring, clock estimates, observer polling and development-server behavior affect measurements. Fresh processes, isolated databases, paired payloads and alternating arm order improve comparability without eliminating host variation. Three blocked control schedules remain explicitly unexercised; sampled observer states do not establish continuous visibility or enumerate all interleavings.

\textbf{Construct validity.} A final admission check is not a commit-time deadline. A driver acknowledgement is not an exact database commit timestamp. A local copy retained after refusal is not an accepted submission. First observed closure includes the observer schedule and can involve response-triggered recovery. The candidate's fewer refusals change the population contributing to accepted-only latency and closure calls; those distributions must remain separate.

\textbf{Statistical limits.} Most earlier experiments have three repetitions per condition; the paired coordination performance comparison has five. Requests within a room share resources. Reported medians, nearest-rank percentiles, ranges and paired differences are descriptive; neither universal scaling laws nor deployment-capacity guarantees follow. Paced historical workloads have only one run per rate. The observed absence of candidate burst retries does not establish their impossibility under other loads.

\textbf{Scope.} B profiling, ablations and browser response-loss cases retain B attribution; earlier R studies are not evidence that C-READ passed every workload. The candidate inherits the award design but was not independently run through the full award-backlog/restart matrix. Its correctness suite includes controlled exceptions and response loss, not every crash location. Backlog fixtures have only two service-acknowledged monitored drafts per trial. Same-tab browser recovery, bounded scorer stalls and synthetic programs do not establish production usability, permanent-failure recovery, learning or feedback quality. The candidate remains research-only.

'''+text[b:]
anchor='Browser harnesses, selected UI sources and screenshots are included as evidence,'
replace(anchor,r'''Separate coordination addenda retain the prospective protocol, source freeze, generated variants, time probes, guard load logs, 48 race trials, both excluded performance pilots and all 90 measured jobs. The paired-run analyzer and later artifact audit reported no issues; seven derived outputs regenerated byte-identically on the same host. The time-probe setup failure and the pilot instrumentation amendment are retained. This manuscript revision and its claim-to-evidence index are packaged separately; the earlier combined archive is not silently relabeled as a replay of C-READ.

Browser harnesses, selected UI sources and screenshots are included as evidence,''')
a=text.index(r'\section{Conclusion}');b=text.index(r'\section*{AI Use Declaration}',a)
text=text[:a]+r'''\section{Conclusion}
CollegeHubs provides a bounded case study of deadline admission, atomic disclosure and access during recovery. The final database-time check can prevent late admission without guaranteeing commit before expiry. Decoupling award processing preserved draft access during the tested interruptions. A read-check coordination variant retained the properties exercised by the guards and reached adversarial schedules, removed observed burst draft retries and accepted more near-deadline saves, but increased closure delay and retries in the tightest cohort. The evidence supports examining which records must contend and which recovery work must block access, while leaving broader schedules, deployments and educational outcomes open.
'''+text[b:]
assert text.count(r'\bibitem')==17
target=OUT/'CollegeHubs_Research_Draft_v5.tex';target.write_text(text,encoding='utf-8');shutil.copy2(src.parent/'svproc.cls',OUT/'svproc.cls')
record={'date':'2026-12-10','previousSourceSha256':hashlib.sha256(src.read_bytes()).hexdigest(),'newSourceSha256':hashlib.sha256(target.read_bytes()).hexdigest(),'performanceAnalysisSha256':hashlib.sha256((RUN/'analysis.json').read_bytes()).hexdigest(),'performanceSummarySha256':hashlib.sha256((RUN/'summary.json').read_bytes()).hexdigest(),'scope':'Manuscript integration only; no experiments or production changes.'}
(OUT/'integration.json').write_text(json.dumps(record,indent=2)+'\n');print(target)
