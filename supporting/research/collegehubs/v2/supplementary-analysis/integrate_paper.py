"""Generate the next manuscript revision from v3 and checked supplementary data."""
from pathlib import Path
import hashlib
import json
import shutil

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SOURCE = ROOT / 'output/paper-v3/CollegeHubs_Integrated_Research_Draft.tex'
OUT = ROOT / 'output/paper-v4'
OUT.mkdir(exist_ok=True)
data = json.loads((HERE / 'analysis.json').read_text())
checks = json.loads((HERE / 'verification.json').read_text())
assert checks['byteIdenticalRegeneration'] and not checks['issues']
for name, digest in checks['outputsSha256'].items():
    assert hashlib.sha256((HERE / name).read_bytes()).hexdigest() == digest
for name, digest in data['sourceSha256'].items():
    assert hashlib.sha256((HERE.parent / name).read_bytes()).hexdigest() == digest
text = SOURCE.read_text(encoding='utf-8')


def replace(old, new):
    global text
    assert text.count(old) == 1, old[:120]
    text = text.replace(old, new)


replace("With the database's default transaction lifetime, separating award processing reduced median draft retrieval from 87.779 to 1.103 seconds across three trials per version, while award settlement remained approximately 87 seconds.",
        'At transaction lifetimes of 12 and 60 seconds, baseline median retrieval took 16.000 and 87.779 seconds, respectively; the revised implementation returned drafts in 1.159 and 1.103 seconds while awards remained pending. Each condition had three trials per version. Settlement at the default 60-second lifetime still took approximately 87 seconds.')
replace(r'Received reviews were released after their deadline \cite{r2}.',
        r'Received reviews were released after their deadline \cite[Sec.~3]{r2}.')
anchor='We do not pool unlike workloads into one success percentage.'
replace(anchor, anchor + r'''

A post-hoc supplementary analysis correlates the preserved request and event records without rerunning workloads. Arithmetic medians and nearest-rank percentiles are computed on request-level intervals; percentile $p$ selects sorted observation $\lceil pn\rceil$. Accepted commit timings and refused-check timings are separate estimands. Save-attempt counts cover entries to the draft transaction callback, whereas profiling retry counts cover all transaction-wrapper invocations along the service path. The three offset runs remain separate, with eight requests clustered within each of three rooms per offset. No independence-based confidence interval or fitted refusal-probability curve is inferred.''')
start=text.index('The ordinary R timing run accepted 109')
end=text.index('\n\nIn the B ablations',start)
new=r'''The ordinary R timing run accepted 109 of 144 final attempts and preserved all 144 sealed drafts. Of the eleven refusals at $-100$ ms, eight failed the first check in their last transaction attempt and three passed that check but failed the final one. Thus, the second check affected execution without an injected pause. Table~\ref{tab:tails} reports accepted dispatch-to-commit-acknowledgement intervals, calculated per request before aggregation. Accepted-only medians cannot explain refused paths, and the median of a total need not equal the sum of its component medians. All 109 accepted saves had matched commit-command start and success observations before estimated expiry; no observed bracket crossed expiry. This observation leaves the injected-pause hazard intact.

\begin{table}[ht]
\caption{R ordinary timing: dispatch to draft-commit acknowledgement, conditional on acceptance. Nearest-rank p95 equals the maximum for the 13 accepted saves at $-100$ ms.}
\label{tab:tails}\centering\small
\begin{tabularx}{\linewidth}{Xrrrrr}\hline
Offset, ms & $n$ & Median, ms & p90, ms & p95, ms & Max., ms\\\hline
'''
for r in data['timingTails']:
    if r['metric']=='dispatchToCommitAckMs' and r['n']:
        new += f"${r['targetOffsetMs']}$ & {r['n']} & {r['median']:.3f} & {r['p90']:.3f} & {r['p95']:.3f} & {r['maximum']:.3f}" + r'\\' + '\n'
new+=r'''\hline\end{tabularx}
\end{table}

Every refused request in the $-100$ ms timing cohort had six to eight save attempts, compared with one to six among accepted requests (Table~\ref{tab:attempts}). This is a direct association between retries and refusal in this run, not an isolated causal effect of retries: contention, scheduling, and the remaining budget also contribute. A refusal has no successful draft commit; its failed-check and service-response timings are retained separately in the supplementary tables.

\begin{table}[ht]
\caption{R ordinary timing at $-100$ ms: draft-transaction attempts, including the first attempt. Frequencies are attempts: requests.}
\label{tab:attempts}\centering\small
\begin{tabularx}{\linewidth}{XrrY}\hline
Outcome & $n$ & Median & Attempt frequencies\\\hline
'''
for r in data['retryGroups']:
    if r['targetOffsetMs']==-100:
        hist=', '.join(f'{k}: {v}' for k,v in r['attemptHistogram'].items())
        new+=f"{'Accepted' if r['accepted'] else 'Refused'} & {r['n']} & {r['median']} & {hist}"+r'\\'+'\n'
new+=r'''\hline\end{tabularx}
\end{table}

Refusals at the $-100$ ms target were 10/24 in B, 9/24 in R and 11/24 in the separate R timing run. Within their three rooms, the refusal counts were 4/8, 5/8 and 1/8 for B; 4/8, 2/8 and 3/8 for R; and 3/8, 4/8 and 4/8 for R timing. None of the $-2000$ through $-250$ ms cohorts refused a save, while all $+100$ ms requests were refused. The supplement plots each outcome against estimated remaining budget and retains room identifiers. These sparse, clustered observations describe the exercised boundary, not a general refusal probability or a version-performance comparison.'''
text=text[:start]+new+text[end:]
start=text.index('All 3168 measured B profiling saves')
end=text.index('\nThe paced runs completed',start)
new=r'''All 3168 measured B profiling saves matched their proposed acknowledgement and persisted state. Across three burst repetitions, mean extra callback attempts were 31.0, 88.0 and 207.7 for two, four and eight participants per room. Relative to 96 transaction invocations per repetition, these are 32.3\%, 91.7\% and 216.3\% additional attempts, calculated before rounding. They are neither percentages of 96 saves nor direct CPU or latency costs. Table~\ref{tab:cost} exposes each batch's retry count and latency.

\begin{table}[ht]
\caption{B burst profiling: 32 saves and 96 transaction invocations per batch. Extra attempts count callback retries across the service path. Latencies are service-call durations.}
\label{tab:cost}\centering\small
\begin{tabularx}{\linewidth}{Yrrrrr}\hline
Peers per room & Batch & Extra attempts & Extra, \% & Median, ms & p95, ms\\\hline
'''
for r in data['profilingBatches']:
    new+=f"{r['participantsPerRoom']} & {r['repeat']} & {r['extraCallbackAttempts']} & {r['extraAttemptsPercent']:.1f} & {r['latencyMedianMs']:.3f} & {r['latencyP95Ms']:.3f}"+r'\\'+'\n'
new+=r'''\hline\end{tabularx}
\end{table}

The adjacent ratios of mean extra attempts are 2.839 and 2.360; their increases per additional participant are 28.500 and 29.917 attempts per batch. These observations are consistent with contention on the shared room record, but three layouts do not identify a general scaling law. The layouts change both room count and peers per room while holding callers fixed. Batch one median latency falls from two to four peers before increasing at eight; batches two and three increase across these layouts. No universal per-peer latency cost follows.
'''
text=text[:start]+new+text[end:]
anchor='superseded replay conflicted without replacing the newer revision.'
replace(anchor,anchor+' This is a bounded form of idempotent retry: the currently stored participant revision is recognized only when its source and language also match. It is not a retained request-key history capable of replaying arbitrary older responses.')
anchor='The change removed that wait from draft access rather than removing the underlying settlement delay.'
replace(anchor,anchor+' Across the two lifetime settings, B retrieval increased from 16.000 to 87.779 seconds, whereas R retrieval remained near one second (1.159 and 1.103 seconds). The observed ordering of retrieval before settlement in R is stronger evidence of decoupling than a line fitted through these two conditions; no scaling coefficient or complete independence from database behavior is claimed.')
anchor='The final package adds this replay evidence and manuscript; runtime bytes are compared with the tested extraction.'
replace(anchor,'The previously assembled combined package includes that replay evidence and the preceding manuscript; its runtime bytes were compared with the tested extraction. This revision is accompanied by a separate supplementary-analysis addendum containing the preserved input records, analyzer, request-level tables, source hashes, and a claim-to-evidence index. The addendum is a post-hoc reanalysis, not a new runtime replay. Its nine analysis outputs regenerated byte-identically on the same host.')
assert r'\ref{fig:cost}' not in text
target=OUT/'CollegeHubs_Research_Draft_v4.tex'
target.write_text(text,encoding='utf-8')
shutil.copy2(SOURCE.parent/'svproc.cls',OUT/'svproc.cls')
manifest={'date':'2026-12-10','previousSource':str(SOURCE.relative_to(ROOT)),
          'previousSourceSha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
          'supplementaryAnalysisSha256':hashlib.sha256((HERE/'analysis.json').read_bytes()).hexdigest(),
          'newSource':str(target.relative_to(ROOT)),
          'newSourceSha256':hashlib.sha256(target.read_bytes()).hexdigest(),
          'scope':'Manuscript integration of existing observations; no new experiment or production change.'}
(HERE/'paper-integration.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
print(target)
