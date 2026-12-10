"""Report all predeclared paired batches; never select a subset by outcome."""
from pathlib import Path
from statistics import mean,median
import json,sys,math,csv
run=Path(sys.argv[1]);data=json.loads((run/'analysis.json').read_text())
assert not data['pilot'] and data['jobs']==90 and data['requests']==1440 and not data['issues']
rows=data['batches'];pairs=data['pairedDifferences'];arms=['R-WRITE','C-READ']
def span(v,digits=3):return f'{median(v):.{digits}f} ({min(v):.{digits}f}--{max(v):.{digits}f})'
def stats(v):
 v=sorted(v)
 return {'n':len(v),'median':median(v),'p90':v[math.ceil(.9*len(v))-1],'p95':v[math.ceil(.95*len(v))-1],'max':max(v)} if v else {'n':0,'median':None,'p90':None,'p95':None,'max':None}
burst_summary=[];deadline_summary=[]
for peers in [2,4,8]:
 for arm in arms:
  rs=[r for r in rows if r['type']=='burst' and r['peers']==peers and r['arm']==arm];assert len(rs)==5
  burst_summary.append({'peers':peers,'arm':arm,'batches':5,'saves':sum(r['requests'] for r in rs),'extraDraftAttempts':sum(r['extraDraftAttempts'] for r in rs),'extraDraftAttemptsPerSave':mean(r['extraDraftAttemptsPerSave'] for r in rs),'batchServiceMedianMs':stats([r['acceptedServiceMedianMs'] for r in rs]),'batchServiceP95Ms':stats([r['acceptedServiceP95Ms'] for r in rs]),'extraServiceAttempts':sum(r['extraServiceAttempts'] for r in rs),'serviceInvocations':sum(r['transactionInvocations'] for r in rs)})
request_rows=list(csv.DictReader((run/'requests.csv').open()))
for offset in [-2000,-1000,-500,-250,-100,100]:
 for arm in arms:
  rs=[r for r in rows if r['type']=='deadline' and r['offsetMs']==offset and r['arm']==arm];assert len(rs)==5
  ids={r['jobId'] for r in rs};requests=[r for r in request_rows if r['jobId'] in ids]
  deadline_summary.append({'offsetMs':offset,'arm':arm,'rooms':5,'requests':40,'accepted':sum(r['accepted'] for r in rs),'refused':sum(r['refused'] for r in rs),'refusedPerRoom':[r['refused'] for r in sorted(rs,key=lambda r:r['repeat'])],'closureObservationMs':stats([r['closureObservationDelayMs'] for r in rs]),'closureInvocations':sum(r['closureInvocations'] for r in rs),'extraClosureAttempts':sum(r['extraClosureCallbackAttempts'] for r in rs),'actualDispatchOffsetsMs':stats([float(r['dispatchOffsetMs']) for r in requests]),'actualDispatchOffsetMinMs':min(float(r['dispatchOffsetMs']) for r in requests),'acceptedServiceMs':stats([float(r['serviceResponseMs']) for r in requests if r['ok']=='True']),'refusedServiceMs':stats([float(r['serviceResponseMs']) for r in requests if r['ok']=='False'])})
lines=['# Paired coordination performance and deadline results','','Measured 10 December 2026. This is the full predeclared comparison, not a pilot or a selected subset. Production source and manuscript v4 are unchanged.','','## Scope and validity','','- 30 burst batches: five pairs at each of 2, 4 and 8 peers per room, 32 callers per batch, 960 measured saves.','- 60 deadline rooms: five pairs at each of six offsets, eight participants per room, 480 final requests.','- Every job had a fresh process/database, identical warmup, paired payloads and recorded launch order. Seed 20261210; arm order alternated across pairs.','- Both separate four-job pilots are retained and excluded. The second pilot validated explicit closure-invocation counting before measured execution.','- The analyzer checks exact acknowledgements, command-correlated commit intervals, final committed revisions/hashes, sealed state, observed closure and matched pair payloads. No issues were reported.','','## Burst contention','','Mean extra draft attempts per save includes all 160 measured requests per arm/layout. Service timing columns summarize the five batch medians, not 160 independent replications.','','| Peers/room | Arm | Saves | Extra draft attempts / save | Median of batch service medians, ms (range) |','|---:|---|---:|---:|---|']
for s in burst_summary:
 rs=[r for r in rows if r['type']=='burst' and r['peers']==s['peers'] and r['arm']==s['arm']]
 lines.append(f"| {s['peers']} | {s['arm']} | {s['saves']} | {s['extraDraftAttemptsPerSave']:.4f} | {span([r['acceptedServiceMedianMs'] for r in rs])} |")
lines+=['','| Peers/room | Candidate minus control: median paired extra-attempts/save difference (range) | Candidate minus control: median paired service-median difference, ms (range) |','|---:|---|---|']
for peers in [2,4,8]:
 ps=[p for p in pairs if p['type']=='burst' and p['peers']==peers]
 lines.append(f"| {peers} | {span([p['candidateMinusControlExtraDraftAttemptsPerSave'] for p in ps],4)} | {span([p['candidateMinusControlAcceptedServiceMedianMs'] for p in ps])} |")
lines+=['','Negative paired differences favor the candidate for that measure; positive differences favor the control. The full five pairs per layout, all-service retry denominators, batch p90/p95 and command counts are in batches.csv and paired-differences.csv. Zero observed retries would describe these runs, not guarantee absence of contention. No scaling law or significance test is inferred.','','## Deadline refusals and closure','','Each row is five rooms, 40 requests. Per-room refusals are shown in repetition order. Closure delay is first observed complete disclosure minus estimated deadline, including polling; it is not a database commit timestamp.','','| Target offset, ms | Arm | Refused / 40 | Refused in each room / 8 | Closure observation median, ms (range) | Extra closure callbacks / calls |','|---:|---|---:|---|---|---|']
for s in deadline_summary:
 rs=[r for r in rows if r['type']=='deadline' and r['offsetMs']==s['offsetMs'] and r['arm']==s['arm']]
 lines.append(f"| {s['offsetMs']} | {s['arm']} | {s['refused']} | {', '.join(map(str,s['refusedPerRoom']))} | {span([r['closureObservationDelayMs'] for r in rs])} | {s['extraClosureAttempts']} / {s['closureInvocations']} |")
lines+=['','Closure counts include explicit loop calls and closure attempts initiated by the unchanged service response-snapshot path. These are a controlled +25 ms closure/observer workload, not the production one-second scanner experiment. Removing room writes from saves can change which operation performs closure; do not attribute all closure to the explicit loop.','','| Target offset, ms | Candidate minus control: median paired closure observation difference, ms (range) | Paired refusal-count differences |','|---:|---|---|']
for off in [-2000,-1000,-500,-250,-100,100]:
 ps=sorted([p for p in pairs if p['type']=='deadline' and p['offsetMs']==off],key=lambda p:p['repeat'])
 lines.append(f"| {off} | {span([p['candidateMinusControlClosureObservationMs'] for p in ps])} | {', '.join(str(p['candidateMinusControlRefusals']) for p in ps)} |")
lines+=['','summary.json retains actual dispatch-offset distributions and accepted/refused service-time summaries separately. requests.csv retains each request, its room identifier, response, measured attempts, estimated dispatch offset and accepted draft-commit interval. Accepted-only latency does not describe the paths of refused requests.','','## Limits and interpretation','','This comparison isolates one implementation difference within the current revised service: shared-room write checks versus read checks, retaining both predicates and transactional sealing of every participant solution. It does not compare unrelated platforms or historical B measurements. All results are synthetic, instrumented and single-host; repeated requests within a room share resources. Five paired repetitions support descriptive within-host differences, not deployment-scale throughput or educational claims.','','The candidate passed earlier bounded correctness tests, but that does not prove correctness for all schedules. Its stale-save rejection code differed in one tested scenario. These performance results do not authorize production replacement. A manuscript revision must report the observed cost/refusal/closure tradeoffs together, including results that do not favor the candidate.','','## Reproduction and preservation','','Run the preserved analyze-performance.py on this run directory to regenerate analysis.json and the three CSV tables; run report-performance.py to regenerate this report and summary.json. Original protocol, source lock, planned jobs, run-time source copies, raw observations, both pilots and setup notes remain preserved. Archive integrity and same-host reanalysis are not independent-machine replication. Notion was unavailable; records are maintained in the repository.']
brackets={arm:{'bothBefore':0,'straddles':0,'bothAfter':0,'nonBeforeRecords':[]} for arm in arms}
for job in json.loads((run/'plan.json').read_text())['jobs']:
 if job['type']!='deadline':continue
 d=run/job['jobId'];ev=json.loads((d/'events.json').read_text());schedule=json.loads((d/'schedule.json').read_text());clock=schedule['clock']
 for r in [x for x in request_rows if x['jobId']==job['jobId'] and x['ok']=='True']:
  es=[e for e in ev if e['operationId']=='save-'+r['rank']];done=next(e for e in es if e['kind']=='save_complete')
  ack=[e for e in es if e['kind']=='command_succeeded' and e['name']=='commitTransaction' and e['monoMs']<=done['monoMs']][-1]
  start=next(e for e in es if e['kind']=='command_started' and e['requestId']==ack['requestId'])
  offset=lambda e:e['monoMs']-clock['midpointMonoMs']+clock['dbMs']-schedule['deadlines'][r['roomId']]
  a,b=offset(start),offset(ack);category='bothBefore' if b<0 else 'straddles' if a<0 else 'bothAfter';target=brackets[job['arm']];target[category]+=1
  if category!='bothBefore':target['nonBeforeRecords'].append({'jobId':job['jobId'],'rank':r['rank'],'commitStartOffsetMs':a,'commitAckOffsetMs':b,'clockSampleRttMs':clock['rttMs']})
extra=['','## Boundary tradeoff and commit observations','']
near={s['arm']:s for s in deadline_summary if s['offsetMs']==-100};a,b=near['R-WRITE'],near['C-READ']
extra += [f"At the -100 ms target, the candidate accepted {b['accepted']}/40 requests versus {a['accepted']}/40 for the control. However, its median first-observed complete closure was {b['closureObservationMs']['median']:.3f} ms after estimated expiry versus {a['closureObservationMs']['median']:.3f} ms for the control. Extra closure callbacks were {b['extraClosureAttempts']} across {b['closureInvocations']} calls for the candidate versus {a['extraClosureAttempts']} across {a['closureInvocations']} calls for the control. This is a measured tradeoff, not an across-the-board improvement. Different accepted populations and response-triggered closure paths complicate causal attribution of closure cost.", '',
f"Accepted-only service p95 at this offset was {b['acceptedServiceMs']['p95']:.3f} ms for the candidate ({b['accepted']} accepted requests) and {a['acceptedServiceMs']['p95']:.3f} ms for the control ({a['accepted']} accepted requests). These are differently selected populations, not matched per-request latency comparisons.", '']
for arm in arms:
 x=brackets[arm];extra.append(f"{arm}: {x['bothBefore']} accepted draft-commit command brackets were wholly before estimated expiry, {x['straddles']} straddled it, and {x['bothAfter']} were wholly after. Exact request IDs, command-offset estimates and clock RTTs for non-before brackets are in summary.json. A straddling driver-command bracket does not establish which side of the deadline the database commit occurred.")
extra+=['','These are post-hoc interpretations of the full recorded run, not extra experiments or a change to the frozen analysis. They must remain separate from the earlier ordinary timing run, which had different observed brackets.']
lines+=extra
(run/'RESULTS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
(run/'summary.json').write_text(json.dumps({'burst':burst_summary,'deadline':deadline_summary,'commitBrackets':brackets},indent=2)+'\n',encoding='utf-8')
print(json.dumps({'burst':burst_summary,'deadline':[{'offset':s['offsetMs'],'arm':s['arm'],'refused':s['refused'],'closureMedianMs':s['closureObservationMs']['median']} for s in deadline_summary]},indent=2))
if '--plots' in sys.argv:
 import matplotlib
 matplotlib.use('Agg')
 import matplotlib.pyplot as plt
 fig,axes=plt.subplots(1,2,figsize=(10,4),layout='constrained')
 for i,arm in enumerate(arms):
  color=['#255f98','#c05d20'][i]
  for peers in [2,4,8]:
   rs=[r for r in rows if r['type']=='burst' and r['peers']==peers and r['arm']==arm]
   x=peers+(-.13 if i==0 else .13)
   axes[0].scatter([x]*5,[r['extraDraftAttemptsPerSave'] for r in rs],color=color,alpha=.7,label=arm if peers==2 else None)
   axes[1].scatter([x]*5,[r['acceptedServiceMedianMs'] for r in rs],color=color,alpha=.7)
 for ax in axes:ax.set_xticks([2,4,8]);ax.set_xlabel('Participants per room; 32 callers total');ax.grid(alpha=.2);ax.spines[['top','right']].set_visible(False)
 axes[0].set_ylabel('Extra draft callback attempts per save');axes[1].set_ylabel('Batch median service duration (ms)');axes[0].legend(frameon=False)
 fig.suptitle('Paired burst comparison: five batches per arm/layout')
 fig.savefig(run/'paired-burst.png',dpi=180);fig.savefig(run/'paired-burst.pdf');plt.close(fig)
