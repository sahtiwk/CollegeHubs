"""Post-collection integrity audit; does not change the frozen analyzer or workload."""
from pathlib import Path
import json,hashlib,sys
from collections import Counter
run=Path(sys.argv[1]);plan=json.loads((run/'plan.json').read_text());analysis=json.loads((run/'analysis.json').read_text());issues=[];identities={};counts=Counter();close_errors=[]
def check(ok,where,why):
 if not ok:issues.append({'where':where,'issue':why})
check(not plan['pilot'] and len(plan['jobs'])==90,'plan','unexpected measured matrix')
check(not analysis['issues'],'analysis','primary analyzer issues')
for job in plan['jobs']:
 key=job['jobId'];d=run/key
 env=json.loads((d/'environment.json').read_text());requests=json.loads((d/'requests.json').read_text());schedule=json.loads((d/'schedule.json').read_text());events=json.loads((d/'events.json').read_text())
 check(json.loads((d/'job.json').read_text())==job,key,'child job differs from planned job')
 check(schedule['job']==job,key,'schedule job mismatch')
 params=env['parameters'];check(params['transactionLifetimeLimitSeconds']==60 and params['featureCompatibilityVersion']['version']=='7.0',key,'database parameters differ')
 signature=(env['node'],env['mongoose'],env['driver'],env['cpu'],env['osRelease'],env['pool']['max'],env['pool']['min'],env['variantHash'])
 if job['arm'] in identities:check(signature==identities[job['arm']],key,'runtime/source identity drift')
 else:identities[job['arm']]=signature
 saves=[r for r in requests if r['kind']=='save'];counts[(job['type'],job['arm'],'requests')]+=len(saves);counts[(job['type'],job['arm'],'accepted')]+=sum(r['ok'] for r in saves)
 actual_order=[e['operationId'] for e in events if e['kind']=='invoked' and e['operationId'].startswith('save-')]
 check(actual_order==['save-'+str(x) for x in job['order']],key,'save launch order differs')
 for r in requests:
  es=[e for e in events if e['operationId']==r['operationId']]
  check(sum(e['kind']=='close_attempt' for e in es)==r['closeAttempts'],key,'closure callback counter mismatch')
  check(sum(e['kind']=='close_call' for e in es)==r['closeInvocations'],key,'closure call counter mismatch')
  if r['kind']=='close' and not r['ok']:close_errors.append({'jobId':key,'response':r})
 if job['type']=='deadline':
  expiry_mono=schedule['clock']['midpointMonoMs']+next(iter(schedule['deadlines'].values()))-schedule['clock']['dbMs']
  close_calls=sorted([r for r in requests if r['kind']=='close'],key=lambda r:r['invokedMonoMs'])
  for r in close_calls:check(r['invokedMonoMs']>=expiry_mono+23,key,'explicit closure launched substantially before planned time')
  for prev,nextrow in zip(close_calls,close_calls[1:]):check(nextrow['invokedMonoMs']>=prev['completedMonoMs']+23,key,'overlapping or prematurely repeated close calls')
 for r in saves:
  starts=[e for e in events if e['operationId']==r['operationId'] and e['kind']=='command_started']
  if r['ok']:check(any(e['name']=='commitTransaction' for e in starts),key,'accepted save has no commit command')
check(not close_errors,'close calls','unexpected explicit closure errors; inspect closeErrors')
for i in range(0,90,2):
 a,b=plan['jobs'][i:i+2];check(a['pairId']==b['pairId'] and a['order']==b['order'] and a['arm']!=b['arm'],a['pairId'],'mismatched pair')
 expected=['R-WRITE','C-READ'] if (i//2)%2==0 else ['C-READ','R-WRITE'];check([a['arm'],b['arm']]==expected,a['pairId'],'arm order does not alternate')
for kind,n in [('burst',480),('deadline',240)]:
 for arm in ['R-WRITE','C-READ']:check(counts[(kind,arm,'requests')]==n,kind+arm,'request denominator mismatch')
result={'counts':{' / '.join(k):v for k,v in counts.items()},'runtimeIdentities':identities,'closeErrors':close_errors,'issues':issues,'scope':'Additional post-collection schedule, parameter, source and counter audit; no new experimental observations.'}
(run/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'counts':result['counts'],'issues':issues},indent=2));sys.exit(bool(issues))
