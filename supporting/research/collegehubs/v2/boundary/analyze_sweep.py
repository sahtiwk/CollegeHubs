"""Check final-state contracts and summarize reached intervention positions."""
from pathlib import Path
import json,collections,hashlib
base=Path(__file__).resolve().parent
for run in sorted((base/'sweep-runs').glob('*')):
    if not (run/'completion.json').exists():continue
    rows=[json.loads(s) for s in (run/'trials.jsonl').read_text().splitlines() if s.strip()]
    events=[json.loads(s) for s in (run/'events.jsonl').read_text().splitlines() if s.strip()]
    issues=[];conditions=[]
    for r in rows:
        f=r['final']
        if not r['initialAckExact'] or not r['injections']:issues.append({'trialId':r['trialId'],'kind':'invalid_scenario'})
        if f['status']!='review' or f['closeCount']!=1 or f['sealed']!=8:issues.append({'trialId':r['trialId'],'kind':'closure'})
        expected_revision=2 if r['save']['exactAcknowledgement'] else 1
        expected_source=('attempted-second-' if expected_revision==2 else 'acknowledged-before-')+r['trialId']
        expected_hash=hashlib.sha256(expected_source.encode()).hexdigest()
        if f['writerRevision']!=expected_revision or f['writerHash']!=expected_hash or f['storedHash']!=expected_hash:issues.append({'trialId':r['trialId'],'kind':'final_ack_mismatch'})
    for position,delay in sorted({(r['position'],r['delayMs']) for r in rows}):
        selected=[r for r in rows if (r['position'],r['delayMs'])==(position,delay)]
        conditions.append({'position':position,'delayMs':delay,'trials':len(selected),'accepted':sum(r['save']['ok'] for r in selected),'exactAcknowledgements':sum(r['save']['exactAcknowledgement'] for r in selected),'errors':dict(collections.Counter(r['save'].get('code','unknown') for r in selected if not r['save']['ok'])),'injections':[r['injections'] for r in selected]})
    result={'run':run.name,'rawSha256':hashlib.sha256((run/'trials.jsonl').read_bytes()).hexdigest(),'trials':len(rows),'events':len(events),'conditions':conditions,'issues':issues,'limitations':['In-memory hook intervention, not unmodified production timing.','Final admission check precedes commit; a later commit or response alone is not a contract violation.','Thirty selected schedules do not exhaust concurrent executions.']}
    (run/'analysis.json').write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))
