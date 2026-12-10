from pathlib import Path
from statistics import median,mean
from collections import Counter,defaultdict
import json,math,sys,hashlib,csv
run=Path(sys.argv[1]);plan=json.loads((run/'plan.json').read_text());issues=[];batches=[];per_request=[];pairs=defaultdict(dict)
def check(ok,where,msg):
    if not ok:issues.append({'where':where,'issue':msg})
def stats(v):
    v=sorted(v)
    return {'n':len(v),'median':median(v),'p90':v[math.ceil(.9*len(v))-1],'p95':v[math.ceil(.95*len(v))-1],'max':v[-1]} if v else {'n':0,'median':None,'p90':None,'p95':None,'max':None}
def read(p):return json.loads(p.read_text())
for n,h in plan['hashes'].items():check(hashlib.sha256((run/n).read_bytes()).hexdigest()==h,n,'frozen input mismatch')
for job in plan['jobs']:
    d=run/job['jobId'];key=job['jobId']
    if not (d/'completion.json').exists():issues.append({'where':key,'issue':'incomplete job'});continue
    check(read(run/(key+'.exit.json'))['status']==0,key,'child failure')
    rows=read(d/'requests.json');saves=[r for r in rows if r['kind']=='save'];events=read(d/'events.json');sched=read(d/'schedule.json');final=read(d/'final.json');complete=read(d/'completion.json');env=read(d/'environment.json')
    check(len(saves)==(32 if job['type']=='burst' else 8),key,'request count')
    check(env['database']['version']=='7.0.14',key,'database version')
    check(hashlib.sha256((d/'studyService.variant.js').read_bytes()).hexdigest()==env['variantHash'],key,'variant hash mismatch')
    check(hashlib.sha256((d/'studyService.instrumented.js').read_bytes()).hexdigest()==env['instrumentedHash'],key,'instrumented hash mismatch')
    ledger={r['userId']:(r['revision'],r['sourceHash']) for r in sched['initial']};byop=defaultdict(list)
    for e in events:byop[e['operationId']].append(e)
    clock=sched['clock'];commit_intervals=[];accepted_latencies=[]
    for r in saves:
        es=sorted(byop[r['operationId']],key=lambda e:e['monoMs']);done=[e for e in es if e['kind']=='save_complete'];attempts=sum(e['kind']=='save_attempt' for e in es)
        check(attempts==r['draftAttempts'],key,'draft counter/event mismatch')
        check(r['transactionAttempts']>=r['transactionInvocations'],key,'invalid all-service retry denominator')
        check(r['payloadBytes']==1024,key,'payload size')
        if done:ledger[r['userId']]=(r['inputRevision'],r['inputHash'])
        offset=r['invokedMonoMs']-clock['midpointMonoMs']+clock['dbMs']-sched['deadlines'][r['roomId']]
        ack_ms=None
        if r['ok']:
            check(r['returnedRevision']==r['inputRevision'] and r['returnedHash']==r['inputHash'],key,'exact acknowledgement mismatch')
            check(len(done)==1,key,'missing or repeated completion')
            accepted_latencies.append(r['durationMs'])
            if len(done)==1:
                acks=[e for e in es if e['kind']=='command_succeeded' and e['name']=='commitTransaction' and e['monoMs']<=done[0]['monoMs']]
                check(bool(acks),key,'missing draft commit acknowledgement')
                if acks:
                    ack=acks[-1];starts=[e for e in es if e['kind']=='command_started' and e['requestId']==ack['requestId']]
                    check(len(starts)==1,key,'ambiguous commit start')
                    passed=[e for e in es if e['kind']=='deadline_check' and e['passed'] and e['monoMs']<=ack['monoMs']]
                    check(bool(passed),key,'missing passing check')
                    ack_ms=ack['monoMs']-r['invokedMonoMs'];commit_intervals.append(ack_ms)
        else:
            check(r['code'] in ['STUDY_CLOSED','DRAFT_CONFLICT'],key,'unexpected refusal/error')
            check(not done,key,'refused response after recorded commit: requires uncertainty analysis')
        if job['type']=='burst':check(r['ok'] and offset < -30000,key,'burst refused or insufficient actual budget')
        per_request.append({'jobId':key,'pairId':job['pairId'],'arm':job['arm'],'type':job['type'],'rank':r['rank'],'roomId':r['roomId'],'userId':r['userId'],'ok':r['ok'],'code':r.get('code'),'inputHash':r['inputHash'],'dispatchOffsetMs':offset,'serviceResponseMs':r['durationMs'],'draftAttempts':r['draftAttempts'],'transactionInvocations':r['transactionInvocations'],'transactionAttempts':r['transactionAttempts'],'dispatchToCommitAckMs':ack_ms})
    for room in final['rooms']:
        check(len(room['solutions'])==job['peers'],key,'final participant count')
        if job['type']=='deadline':check(room['status']=='review' and room['closeCount']==1,key,'final closure state')
        for s in room['solutions']:
            check((s['revision'],s['sourceHash'])==ledger[s['userId']],key,'persisted state differs from committed history')
            if job['type']=='deadline':check(s['sealed'] and s['storedHash']==s['sourceHash'],key,'sealing/hash mismatch')
    observations=read(d/'snapshots.json');closure_delay=None
    for snap in observations:
        for room in snap['rooms']:
            if room['status']=='review':check(all(s['sealed'] for s in room['solutions']),key,'partially sealed review')
            if room['status']=='active':check(not any(s['sealed'] for s in room['solutions']),key,'partially sealed active room')
    if job['type']=='deadline':
        observed=[s for s in observations if all(r['status']=='review' and all(x['sealed'] for x in r['solutions']) for r in s['rooms'])]
        check(bool(observed),key,'no observed complete closure')
        if observed:closure_delay=observed[0]['observedMonoMs']-complete['deadlineMonoMs']
    inv=sum(r['transactionInvocations'] for r in saves);extra=sum(r['transactionAttempts']-r['transactionInvocations'] for r in saves);draft_extra=sum(max(0,r['draftAttempts']-1) for r in saves)
    row={'jobId':key,'pairId':job['pairId'],'arm':job['arm'],'type':job['type'],'repeat':job['repeat'],'peers':job['peers'],'offsetMs':job['offsetMs'],'requests':len(saves),'accepted':sum(r['ok'] for r in saves),'refused':sum(not r['ok'] for r in saves),'extraDraftAttempts':draft_extra,'extraDraftAttemptsPerSave':draft_extra/len(saves),'transactionInvocations':inv,'extraServiceAttempts':extra,'extraServiceAttemptsPerInvocation':extra/inv if inv else None,'acceptedServiceMedianMs':stats(accepted_latencies)['median'],'acceptedServiceP90Ms':stats(accepted_latencies)['p90'],'acceptedServiceP95Ms':stats(accepted_latencies)['p95'],'acceptedCommitMedianMs':stats(commit_intervals)['median'],'closureObservationDelayMs':closure_delay,'allClosureCallbackAttempts':sum(r['closeAttempts'] for r in rows),'explicitClosureCallbackAttempts':sum(r['closeAttempts'] for r in rows if r['kind']=='close'),'batchElapsedMs':complete['saveBatchElapsedMs']}
    row['closureInvocations']=sum(r['closeInvocations'] for r in rows)
    row['extraClosureCallbackAttempts']=row['allClosureCallbackAttempts']-row['closureInvocations']
    check(row['extraClosureCallbackAttempts']>=0,key,'invalid closure retry denominator')
    check(sum(e['kind']=='close_call' for e in events)==row['closureInvocations'],key,'closure invocation counter mismatch')
    batches.append(row);pairs[job['pairId']][job['arm']]=row
    # Raw command events preserve command names/collections without full command payloads.
    row['commandCountsJson']=json.dumps(dict(Counter(e['name'] for e in events if e['kind']=='command_started')),sort_keys=True)
paired=[]
for pair,arms in pairs.items():
    check(set(arms)=={'R-WRITE','C-READ'},pair,'incomplete pair')
    if len(arms)!=2:continue
    a,b=arms['R-WRITE'],arms['C-READ'];payloads={arm:{r['rank']:r['inputHash'] for r in per_request if r['pairId']==pair and r['arm']==arm} for arm in arms};check(payloads['R-WRITE']==payloads['C-READ'],pair,'paired payload mismatch')
    paired.append({'pairId':pair,'type':a['type'],'peers':a['peers'],'offsetMs':a['offsetMs'],'repeat':a['repeat'],'candidateMinusControlExtraDraftAttemptsPerSave':b['extraDraftAttemptsPerSave']-a['extraDraftAttemptsPerSave'],'candidateMinusControlAcceptedServiceMedianMs':b['acceptedServiceMedianMs']-a['acceptedServiceMedianMs'] if a['acceptedServiceMedianMs'] is not None and b['acceptedServiceMedianMs'] is not None else None,'candidateMinusControlRefusals':b['refused']-a['refused'],'candidateMinusControlClosureObservationMs':b['closureObservationDelayMs']-a['closureObservationDelayMs'] if a['closureObservationDelayMs'] is not None and b['closureObservationDelayMs'] is not None else None})
def csvout(name,rows):
    if not rows:return
    with (run/name).open('w',newline='',encoding='utf-8') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
csvout('batches.csv',batches);csvout('requests.csv',per_request);csvout('paired-differences.csv',paired)
result={'pilot':plan['pilot'],'jobs':len(batches),'requests':len(per_request),'batches':batches,'pairedDifferences':paired,'issues':issues,'limits':['Single-host descriptive paired measurements; no significance or production-capacity claim.','Accepted-only latency distributions; refusals are retained separately.','Closure delay is first-observation latency with polling, not an exact commit timestamp.']}
(run/'analysis.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'pilot':plan['pilot'],'jobs':len(batches),'requests':len(per_request),'issues':issues},indent=2));sys.exit(bool(issues))
