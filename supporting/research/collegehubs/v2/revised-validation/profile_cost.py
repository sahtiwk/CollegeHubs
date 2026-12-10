"""Recompute baseline retry denominators and descriptive latency, without extrapolation."""
from pathlib import Path
import json,hashlib,statistics,math
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

root=Path(__file__).resolve().parents[4]
out=Path(__file__).resolve().parent
raw=root/'research/collegehubs/v2/profiling/runs/2026-12-09T05-28-55-134Z/observations.jsonl'
rows=[json.loads(line) for line in raw.read_text().splitlines()]
result=[]
for peers in [2,4,8]:
    prefix=f'burst-{32//peers}x{peers}-'
    batches=[]
    for repeat in [1,2,3]:
        selected=[r for r in rows if r['label']==prefix+str(repeat)]
        values=sorted(r['ms'] for r in selected if r['ok'])
        calls=sum(r['transactions'] for r in selected)
        extra=sum(r['transactionAttempts']-r['transactions'] for r in selected)
        batches.append({'repeat':repeat,'saves':len(selected),'transactionInvocations':calls,'extraCallbackAttempts':extra,'extraPerInvocation':extra/calls,'extraPerSave':extra/len(selected),'latencyMedianMs':statistics.median(values),'latencyP95NearestRankMs':values[math.ceil(.95*len(values))-1]})
    result.append({'participantsPerRoom':peers,'rooms':32//peers,'batches':batches})
(out/'baseline-profile-cost.json').write_text(json.dumps({'sourceSha256':hashlib.sha256(raw.read_bytes()).hexdigest(),'conditions':result,'limits':['Baseline source only.','Three batches per layout, 32 saves per batch, three transaction invocations per save.','Callback attempts are not latency, CPU cost, or an isolated single-write metric.','No universal per-peer relationship or sustainable capacity inferred.']},indent=2))
fig,axes=plt.subplots(1,2,figsize=(9,3.5),layout='constrained')
colors=['#185a9d','#b44e20','#3b7d42']
for repeat,color in zip(range(1,4),colors):
    x=[r['participantsPerRoom'] for r in result]
    axes[0].plot(x,[r['batches'][repeat-1]['extraPerInvocation']*100 for r in result],marker='o',color=color,label=f'Batch {repeat}')
    axes[1].plot(x,[r['batches'][repeat-1]['latencyMedianMs'] for r in result],marker='o',color=color)
for ax in axes:
    ax.set_xticks([2,4,8]);ax.set_xlabel('Participants per room (32 callers total)');ax.grid(alpha=.2);ax.spines[['top','right']].set_visible(False)
axes[0].set_ylabel('Extra callback attempts / invocations (%)')
axes[1].set_ylabel('Median service-call duration (ms)')
axes[0].legend(frameon=False)
fig.suptitle('Original implementation: observed retries and latency by room grouping',fontsize=11)
for ext in ['png','pdf']:fig.savefig(out/f'baseline-profile-cost.{ext}',dpi=180)
print('Wrote baseline-profile-cost.json, .png and .pdf')
