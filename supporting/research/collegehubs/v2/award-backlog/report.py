from pathlib import Path
import json,hashlib,zipfile,statistics
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

root=Path(__file__).resolve().parents[4];base=Path(__file__).resolve().parent
v=json.loads((base/'validation.json').read_text());assert not v['issues']
backlog=root/v['backlogRun'];restart=root/v['restartRun']
b=json.loads((backlog/'analysis.json').read_text());r=json.loads((restart/'analysis.json').read_text())
assert not b['issues'] and not r['issues']
rows=[json.loads(x) for x in (backlog/'observations.jsonl').read_text().splitlines()]
trials=[x for x in rows if x.get('kind')=='trial'];reads=[x for x in rows if x.get('kind')=='read']
paired=[json.loads(x) for x in (restart/'observations.jsonl').read_text().splitlines()]
table='\n'.join(f"| {x['n']} | {x['condition']} | {x['drainMs']['median']/1000:.3f} | {x['drainMs']['min']/1000:.3f}–{x['drainMs']['max']/1000:.3f} | {x['maxReadMs']:.1f} |" for x in b['summary'])
restart_table='\n'.join(f"| {variant} | {s['snapshotMs']['median']/1000:.3f} ({s['snapshotMs']['min']/1000:.3f}–{s['snapshotMs']['max']/1000:.3f}) | {s['awardSettledMs']['median']/1000:.3f} ({s['awardSettledMs']['min']/1000:.3f}–{s['awardSettledMs']['max']/1000:.3f}) |" for variant,s in r['summary'].items())
text=f'''# Award backlog and default-lifetime restart results

Measurements collected 9 December 2026; report finalized 10 December 2026. All measurements are synthetic single-host observations, recorded separately from the earlier 12-second lifetime experiment. The effective database transaction lifetime was {v['effectiveLifetimeSeconds']} seconds, queried from the running MongoDB 7.0.14 server without an override.

## Backlog outcomes

All {len(trials)} trials passed, covering {sum(t['n'] for t in trials)} pending awards in total and {len(reads)} monitored HTTP draft reads. Every monitored response preserved its expected acknowledged revision and content. Every expected award ended with one native fact and one Aura event, with no pending records at final inspection. Each trial observed a successful read while an award was still pending. The largest measured HTTP read duration was {max(x['durationMs'] for x in reads):.1f} ms; this is an observed maximum under low-rate probes, not a latency guarantee.

| Awards | Condition | Median full-settlement time (s) | Observed range (s) | Maximum read duration (ms) |
|---|---|---:|---:|---:|
{table}

Each condition has three repetitions. Full-settlement time begins at Core child launch and includes startup and polling delay. The stalled condition delays and fails one award's scorer callback during the first 15 seconds of child life. It does not simulate a permanent database outage. Fixed two-second application waits can outlast the driver's 1.5-second transaction budget; that budget must not be described as preempting arbitrary JavaScript callbacks. The worker eventually retries the failed award after the hook releases.

Stalled drain times are not monotonic with backlog size. Captured hook counts show different numbers of attempts during the bounded failure window. Cursor movement, batch scheduling and retry backoff affect when the first record is revisited. The observations therefore support bounded recovery in these cases, not a universal throughput curve.

Only the first and last monitored drafts per trial were acknowledged by real service saves. The other initial drafts were inserted as synthetic fixtures. All rooms were sealed by the real closure service. The reads exercise production Core HTTP startup and the actual worker, with the declared scorer wrapper in stalled trials.

## Default-lifetime restart comparison

| Source version | Draft retrieval median (range), s | Award settlement median (range), s |
|---|---:|---:|
{restart_table}

Three trials per version; pair two reverses source order. Every trial preserved the acknowledged draft, produced one native fact and one Aura event, and closed the separate overdue room once with two sealed solutions. Raw rows record the award state at draft retrieval. Sources match both the pre-run hashes and the corresponding versions used in the earlier paired experiment.

The earlier 12-second experiment reported draft retrieval medians of 16.000 seconds for the original source and 1.159 seconds for the revised source. Treat this follow-up as a default-lifetime sensitivity comparison. Different cleanup schedules and host conditions mean it is not an isolated estimate of the causal effect of the lifetime parameter. The stronger evidence is the ordering of draft retrieval relative to award settlement, alongside exact final-state checks.

## Reproduction and artifacts

- [Prospective protocol](PROTOCOL.md)
- [Validation and run paths](validation.json)
- [Backlog harness](run.cjs), [independent backlog analyzer](analyze.py)
- [Default-lifetime harness](restart-default.cjs), [derivation from prior harness](make_restart.py)
- [Backlog figure](backlog-results.png), [restart figure](restart-results.png)

Run the backlog harness, analyze its explicit run directory, then run restart-default.cjs with the extracted original checkout as its argument. Database workloads must run sequentially. See the earlier Core artifact for the pinned dependencies and baseline source; this addendum is not a standalone application distribution. The local ZIP has a file manifest and external SHA-256 digest, but no public repository identifier has been assigned.

No production source or manuscript was modified for these experiments. Further work includes ordinary deadline timing, a current-source browser rejection case, manuscript integration and fresh-extraction replay of the final combined artifact. Notion was unavailable; these records are saved locally only.
'''
(base/'RESULTS.md').write_text(text,encoding='utf-8')
fig,axes=plt.subplots(1,2,figsize=(9,3.5),layout='constrained')
for condition,color,offset in [('normal','#2066a8',-.12),('stalled','#c35b24',.12)]:
    for i,n in enumerate([10,40,100]):
        ts=[t for t in trials if t['n']==n and t['condition']==condition]
        axes[0].scatter([i+offset]*len(ts),[t['settledAtMs']/1000 for t in ts],color=color,label=condition if i==0 else None)
        axes[1].scatter([i+offset]*len(ts),[t['maxReadMs'] for t in ts],color=color)
for ax in axes:ax.set_xticks([0,1,2],['10','40','100']);ax.set_xlabel('Pending awards at launch');ax.grid(axis='y',alpha=.2);ax.spines[['top','right']].set_visible(False)
axes[0].set_ylabel('Time to all awards settled (s)');axes[1].set_ylabel('Maximum draft-read duration per trial (ms)');axes[0].legend(frameon=False)
fig.suptitle('Production Core with synthetic backlogs: three trials per condition',fontsize=11)
for ext in ['png','pdf']:fig.savefig(base/f'backlog-results.{ext}',dpi=180)
plt.close(fig)
fig,ax=plt.subplots(figsize=(7,3.6),layout='constrained')
for i,variant in enumerate(['baseline','revised']):
    ts=[t for t in paired if t['variant']==variant]
    for k,color,label,offset in [('snapshotMs','#2066a8','Draft retrieved',-.12),('awardSettledMs','#c35b24','Award settled',.12)]:
        ax.scatter([i+offset]*len(ts),[t[k]/1000 for t in ts],color=color,label=label if i==0 else None)
ax.set_xticks([0,1],['Original','Revised']);ax.set_ylabel('Elapsed time from replacement launch (s)');ax.grid(axis='y',alpha=.2);ax.spines[['top','right']].set_visible(False);ax.legend(frameon=False);ax.set_title('Restart after interrupted award transaction\nDefault transaction lifetime, three trials per version',fontsize=11)
for ext in ['png','pdf']:fig.savefig(base/f'restart-results.{ext}',dpi=180)
files=sorted(p for p in base.rglob('*') if p.is_file() and '__pycache__' not in p.parts)
manifest={p.relative_to(root).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
dest=root/'output/research-v2/CollegeHubs_Award_Backlog_Default_Restart_Addendum.zip'
with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED) as z:
    for p in files:z.write(p,p.relative_to(root).as_posix())
    z.writestr('MANIFEST.json',json.dumps(manifest,indent=2))
with zipfile.ZipFile(dest) as z:assert all(hashlib.sha256(z.read(n)).hexdigest()==h for n,h in manifest.items())
dest.with_suffix('.sha256').write_text(hashlib.sha256(dest.read_bytes()).hexdigest()+'  '+dest.name+'\n')
print('Report, figures and verified archive:',dest)
