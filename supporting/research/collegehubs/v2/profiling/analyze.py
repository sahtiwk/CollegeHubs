"""Recompute outcome checks from captured calls; retain imperfect pilot runs."""
import json, collections, hashlib
from pathlib import Path
base=Path(__file__).resolve().parent
for run in sorted((base/'runs').glob('*')):
    if not (run/'completion.json').exists(): continue
    rows=[json.loads(s) for s in (run/'observations.jsonl').read_text().splitlines() if s.strip()]
    summaries=json.loads((run/'summary.json').read_text())
    result=[]
    for s in summaries:
        calls=[r for r in rows if r['label']==s['label']]
        mismatch=[r for r in calls if r['ok'] and (r['returnedRevision']!=r['proposedRevision'] or r['returnedHash']!=r['sourceHash'])]
        checks=json.loads((run/(s['label']+'-verification.json')).read_text())
        failures=[r for r in checks if r['actualRevision']!=r['expectedRevision'] or r['actualHash']!=r['expectedHash']]
        late=[]
        if s['kind']=='paced':
            start=min(r['scheduledAtMs'] for r in calls)
            late=[r for r in calls if r['startedAtMs']>=start+s['targetWindowMs']]
        result.append({'label':s['label'],'calls':len(calls),'successes':sum(r['ok'] for r in calls),'errors':dict(collections.Counter(r.get('code','unknown') for r in calls if not r['ok'])),'exactAckMismatches':len(mismatch),'persistedMismatches':len(failures),'launchesAfterTargetWindow':len(late),'maxLaunchLatenessMs':max((r['startedAtMs']-r['scheduledAtMs'] for r in calls),default=None),'elapsedMs':s['elapsedMs'],'successesPerSecond':sum(r['ok'] for r in calls)/(s['elapsedMs']/1000),'extraTransactionAttempts':sum(r['transactionAttempts']-r['transactions'] for r in calls),'missedBusy':s.get('missedBusy')})
    out={'run':run.name,'rawSha256':hashlib.sha256((run/'observations.jsonl').read_bytes()).hexdigest(),'conditions':result,'limitations':['Single host and bounded one-in-flight/user load; no production capacity claim.','Instrumentation adds overhead. Command durations overlap.','Paced schedule may stretch; actual elapsed time and late launches reported explicitly.','Only one observation at each paced interval; burst conditions have three rotated repeats.']}
    (run/'analysis.json').write_text(json.dumps(out,indent=2))
    print(json.dumps(out,indent=2))
