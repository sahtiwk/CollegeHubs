from pathlib import Path
from collections import Counter
import json,hashlib,sys
run=Path(sys.argv[1]);raw=run/'observations.jsonl';rows=[json.loads(x) for x in raw.read_text().splitlines()];trials=[r for r in rows if r.get('scenario')=='completed_trial'];issues=[]
sha=lambda s:hashlib.sha256(s.encode()).hexdigest()
if Counter(r['repeat'] for r in trials)!=Counter([1,2,3]):issues.append('Trial repetitions differ from protocol')
for t in trials:
    repeat=t['repeat'];initial='// acknowledged browser '+str(repeat)+'\nconst answer = 42;';local=initial+'\n// local edit after acknowledgement'
    if t['refusal']['status']!=409 or t['refusal']['code'] not in ['STUDY_CLOSED','DRAFT_CONFLICT']:issues.append({'repeat':repeat,'issue':'not a deadline-related refusal'})
    for key in ['before','final','afterReload']:
        if t[key]['revision']!=1 or t[key]['sourceHash']!=sha(initial):issues.append({'repeat':repeat,'issue':'persisted revision/hash mismatch'})
    if not t['final']['sealed'] or not t['afterReload']['sealed']:issues.append({'repeat':repeat,'issue':'not sealed'})
    for suffix in ['refused','reloaded']:
        checkpoints=[r for r in rows if r.get('scenario')=='ui_checkpoint' and r['label']==f'deadline-{repeat}-{suffix}']
        if len(checkpoints)!=1:issues.append({'repeat':repeat,'issue':'missing UI checkpoint'});continue
        c=checkpoints[0];drafts=[d for k,d in c['drafts'].items() if k.endswith(':'+t['roomId'])]
        if len(drafts)!=1 or sha(drafts[0]['value']['source'])!=sha(local) or drafts[0]['value']['pending'] is not None:issues.append({'repeat':repeat,'issue':'local draft recovery mismatch'})
        if 'Local copy only' not in c['ui'] or 'cannot replace' not in c['ui']:issues.append({'repeat':repeat,'issue':'missing local-only explanation'})
    if t['saveAvailableAfterRefusal'] or t['retryAvailableAfterRefusal']:issues.append({'repeat':repeat,'issue':'captured forbidden action present'})
if not (run/'completion.json').exists():issues.append('Missing completion')
result={'rawSha256':hashlib.sha256(raw.read_bytes()).hexdigest(),'trials':len(trials),'refusals':dict(Counter(t['refusal']['code'] for t in trials)),'useSavedAvailableAfterReload':sum(t['useSavedAvailableAfterReload'] for t in trials),'issues':issues,'limits':['Browser/server deadline disagreement is deliberately induced.','Actual UI and HTTP tested on Vite, not production build.','Action absence/readOnly are capture-time assertions; text and draft cache are independently inspected.','Same-tab reload only; no cross-device or long-term browser-storage guarantee.']}
(run/'analysis.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2));sys.exit(bool(issues))
