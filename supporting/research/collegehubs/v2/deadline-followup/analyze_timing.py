from pathlib import Path
from collections import Counter
from statistics import median
import json,sys,hashlib,math
run=Path(sys.argv[1]);raw=run/'observations.jsonl';rows=[json.loads(x) for x in raw.read_text().splitlines()];events=[json.loads(x) for x in (run/'events.jsonl').read_text().splitlines()]
ops=[r for r in rows if r.get('kind')=='save' and r.get('phase')=='offset_final'];issues=[];timings=[]
def stats(values):
    v=sorted(values)
    return {'n':len(v),'min':v[0],'median':median(v),'p95NearestRank':v[math.ceil(.95*len(v))-1],'max':v[-1]} if v else {'n':0}
for r in ops:
    if not r.get('exactAcknowledgement'):continue
    es=sorted([e for e in events if e['operationId']==r['operationId']],key=lambda e:e['monoMs'])
    complete=[e for e in es if e['kind']=='save_transaction_complete']
    if len(complete)!=1:issues.append({'operationId':r['operationId'],'issue':'missing or ambiguous draft completion'});continue
    commits=[e for e in es if e['kind']=='commit_command_succeeded' and e['monoMs']<=complete[0]['monoMs']]
    if not commits:issues.append({'operationId':r['operationId'],'issue':'missing commit acknowledgement'});continue
    ack=commits[-1];starts=[e for e in es if e['kind']=='commit_command_started' and e['requestId']==ack['requestId']]
    if len(starts)!=1:issues.append({'operationId':r['operationId'],'issue':'ambiguous commit start'});continue
    start=starts[0];checks=[e for e in es if e['kind']=='fence_result' and e['passed'] and e['monoMs']<=start['monoMs']]
    if not checks:issues.append({'operationId':r['operationId'],'issue':'missing preceding check'});continue
    check=checks[-1]
    clock=next(x['clock'] for x in rows if x.get('kind')=='schedule' and x['roomId']==r['roomId'] and x['phase']=='offset_final')
    from datetime import datetime
    deadline=datetime.fromisoformat(r['deadline'].replace('Z','+00:00')).timestamp()*1000
    offset=lambda e:e['monoMs']-clock['midpointMonoMs']+clock['dbMs']-deadline
    timings.append({'operationId':r['operationId'],'targetOffsetMs':r['plannedOffsetMs'],'estimatedDispatchOffsetMs':r['estimatedDispatchOffsetMs'],'clockSampleRttMs':clock['rttMs'],'dispatchToFinalCheckReturnMs':check['monoMs']-r['invokedMonoMs'],'finalCheckReturnToCommitStartMs':start['monoMs']-check['monoMs'],'commitStartToAcknowledgementMs':ack['monoMs']-start['monoMs'],'finalCheckReturnToCommitAcknowledgementMs':ack['monoMs']-check['monoMs'],'commitStartEstimatedOffsetMs':offset(start),'commitAckEstimatedOffsetMs':offset(ack),'checkReturnEstimatedOffsetMs':offset(check),'serviceResponseMs':r['durationMs'],'commitRequestId':ack['requestId']})
acks={}
for op in rows:
    if op.get('kind') not in ['save','replay']:continue
    exact=bool(op.get('ok') and op.get('returnedRevision')==op['inputRevision'] and op.get('returnedHash')==op['inputHash'])
    if exact!=bool(op.get('exactAcknowledgement')):issues.append({'operationId':op['operationId'],'issue':'captured exact-ack flag inconsistent'})
    if exact and op['kind']=='save':acks[(op['roomId'],op['userId'])]=(op['inputRevision'],op['inputHash'])
verifications=[r for r in rows if r.get('kind')=='verification']
for r in verifications:
    if r['status']!='review' or r['closeCount']!=1 or r['sealedCount']!=8:issues.append({'roomId':r['roomId'],'issue':'closure mismatch'})
    for s in r['solutions']:
        if s['revision']!=s['lastAcknowledgedRevision'] or s['sourceHash']!=s['lastAcknowledgedHash'] or s['storedHash']!=s['sourceHash']:issues.append({'roomId':r['roomId'],'issue':'acknowledgement/sealing mismatch'})
        if (s['revision'],s['sourceHash'])!=acks.get((r['roomId'],s['userId'])):issues.append({'roomId':r['roomId'],'issue':'independently reconstructed acknowledgement mismatch'})
replays=[r for r in rows if r.get('kind')=='replay'];initial=[r for r in rows if r.get('phase')=='offset_initial']
if len(ops)!=144 or len(verifications)!=18 or len(initial)!=144 or len(replays)!=144:issues.append('Unexpected sample counts')
if any(not r.get('exactAcknowledgement') for r in initial+replays):issues.append('Initial/replay mismatch')
conditions=[]
for off in [-2000,-1000,-500,-250,-100,100]:
    selected=[r for r in ops if r['plannedOffsetMs']==off];ts=[t for t in timings if t['targetOffsetMs']==off]
    conditions.append({'offsetMs':off,'requests':len(selected),'accepted':sum(r.get('exactAcknowledgement',False) for r in selected),'errors':dict(Counter(r.get('code') for r in selected if not r['ok'])),'timingCorrelations':len(ts),'dispatchEstimateMs':stats([r['estimatedDispatchOffsetMs'] for r in selected]),'dispatchToFinalCheckReturnMs':stats([t['dispatchToFinalCheckReturnMs'] for t in ts]),'checkReturnToCommitAckMs':stats([t['finalCheckReturnToCommitAcknowledgementMs'] for t in ts]),'commitStartToAckMs':stats([t['commitStartToAcknowledgementMs'] for t in ts]),'estimatedCommitBrackets':{'bothBefore':sum(t['commitAckEstimatedOffsetMs']<0 for t in ts),'straddles':sum(t['commitStartEstimatedOffsetMs']<0<=t['commitAckEstimatedOffsetMs'] for t in ts),'bothAfter':sum(t['commitStartEstimatedOffsetMs']>=0 for t in ts)}})
    rejected_stages=Counter()
    for op in selected:
        if op['ok']:continue
        es=[e for e in events if e['operationId']==op['operationId']]
        failed=[e for e in es if e['kind']=='fence_result' and not e['passed']]
        if not failed:rejected_stages['unresolved']+=1;continue
        stop=failed[-1]['monoMs'];attempts=[e for e in es if e['kind']=='save_attempt' and e['monoMs']<=stop]
        if not attempts:rejected_stages['unresolved']+=1;continue
        began=attempts[-1]['monoMs'];prior=sum(e['kind']=='fence_result' and e.get('passed',False) and began<=e['monoMs']<stop for e in es)
        rejected_stages['first_check' if prior==0 else 'final_check' if prior==1 else 'unresolved']+=1
    conditions[-1]['rejectionCheckInLastAttempt']=dict(rejected_stages)
result={'rawSha256':hashlib.sha256(raw.read_bytes()).hexdigest(),'eventsSha256':hashlib.sha256((run/'events.jsonl').read_bytes()).hexdigest(),'conditions':conditions,'timings':timings,'rooms':len(verifications),'sealedSolutions':sum(len(x['solutions']) for x in verifications),'issues':issues,'limits':['Observed check-return and driver-command times, not exact database predicate/commit instants.','Database-clock estimates and RTT are not rigorous synchronization bounds.','Ordinary means no injected pauses; hooks and command monitoring remain enabled.','Final draft commit is selected before save_transaction_complete, excluding later snapshot transactions.']}
(run/'analysis.json').write_text(json.dumps(result,indent=2));print(json.dumps({k:v for k,v in result.items() if k!='timings'},indent=2));sys.exit(bool(issues))
