from pathlib import Path
from statistics import median
from collections import Counter
import json,sys,hashlib

run=Path(sys.argv[1]);raw=run/'observations.jsonl'
rows=[json.loads(s) for s in raw.read_text().splitlines()]
trials=[r for r in rows if r.get('kind')=='trial'];issues=[];summary=[]
expected={(n,c,r) for n in [10,40,100] for c in ['normal','stalled'] for r in [1,2,3]}
if Counter((r['n'],r['condition'],r['repeat']) for r in trials)!=Counter(expected):issues.append('Unexpected trial counts')
for t in trials:
    reads=[r for r in rows if r.get('kind')=='read' and r['label']==t['label']]
    fixture=next((r for r in rows if r.get('kind')=='fixture' and r['label']==t['label']),None)
    if not t['passed'] or not fixture:issues.append({'label':t['label'],'failure':t.get('error','missing fixture')});continue
    targets={r['userIndex']:r for r in fixture['targets']}
    if not reads or any(r.get('status')!=200 or r.get('revision')!=targets[r['userIndex']]['revision'] or r.get('sourceHash')!=targets[r['userIndex']]['hash'] for r in reads):issues.append({'label':t['label'],'failure':'read mismatch'})
    if len(t['finals'])!=t['n'] or any(f['actualRevision']!=f['revision'] or f['actualHash']!=f['sourceHash'] or f['storedHash']!=f['sourceHash'] or f['facts']!=1 or f['events']!=1 or f['awardStatus']!='settled' for f in t['finals']):issues.append({'label':t['label'],'failure':'final state mismatch'})
    if t['condition']=='stalled' and not any(r.get('kind')=='stall' and r['label']==t['label'] for r in rows):issues.append({'label':t['label'],'failure':'stall not reached'})
for n in [10,40,100]:
    for condition in ['normal','stalled']:
        selected=[t for t in trials if t['n']==n and t['condition']==condition]
        successful=[t for t in selected if t['passed']]
        times=[t['settledAtMs'] for t in successful]
        summary.append({'n':n,'condition':condition,'trials':len(selected),'passed':len(successful),'drainMs':{'min':min(times),'median':median(times),'max':max(times)} if times else None,'maxReadMs':max((t.get('maxReadMs',0) for t in selected),default=None),'reads':sum(t.get('reads',0) for t in selected),'readIssues':sum(t.get('readIssues',0) for t in selected),'readWhilePendingTrials':sum(t.get('seenPendingRead',False) for t in selected)})
completion=json.loads((run/'completion.json').read_text()) if (run/'completion.json').exists() else {}
if not completion.get('complete') or not completion.get('sourceUnchanged'):issues.append('Incomplete run or source drift')
result={'rawSha256':hashlib.sha256(raw.read_bytes()).hexdigest(),'trials':len(trials),'summary':summary,'issues':issues,'limitations':['One host, synthetic seeded drafts, two real service-acknowledged read targets per trial.','Reads are low-rate serial probes; timings include polling and host scheduling.','Stall is a bounded scorer callback delay followed by an exception, not database failover.','Final fact/event counts are captured database observations, not a complete transaction history.']}
(run/'analysis.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
sys.exit(bool(issues))
