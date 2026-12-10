from pathlib import Path
import json,hashlib,collections
base=Path(__file__).resolve().parent
for run in sorted((base/'runs').glob('*')):
    if not (run/'completion.json').exists():continue
    rows=[json.loads(s) for s in (run/'observations.jsonl').read_text().splitlines() if s.strip()]
    trials=[r for r in rows if r['scenario']=='completed_trial'];issues=[]
    for r in trials:
        source=f"// actual-browser-{r['kind']}-{r['repeat']}\nconst answer = 42;"
        original=hashlib.sha256(source.encode()).hexdigest()
        final=hashlib.sha256((source+'\n// newer-tab' if r['kind']=='new_revision' else source).encode()).hexdigest()
        if r['upstream']!={'status':200,'revision':1,'sourceHash':original}:issues.append('Upstream mismatch '+r['kind'])
        if r['first']['revision']!=1 or r['first']['sourceHash']!=original:issues.append('Initial persisted mismatch')
        if r['final']['revision']!=(2 if r['kind']=='new_revision' else 1) or r['final']['sourceHash']!=final:issues.append('Final persisted mismatch')
        if r['kind']=='closure_sync' and not r['final']['sealed']:issues.append('Not sealed')
        if r['kind']=='new_revision' and 409 not in r['responseStatuses']:issues.append('Missing conflict')
    counts=collections.Counter(r['kind'] for r in trials)
    if counts!={'retry':3,'closure_sync':3,'new_revision':3}:issues.append('Incomplete condition counts')
    result={'run':run.name,'trials':len(trials),'counts':dict(counts),'issues':issues,'rawSha256':hashlib.sha256((run/'observations.jsonl').read_bytes()).hexdigest(),'limitations':['Actual UI with controlled HTTP response and repair-GET suppression; synthetic users, no usability study.','Vite development server, not production bundle; development reloads may occur.','Screenshots and UI assertions supplement persisted-state hash checks.']}
    (run/'analysis.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
