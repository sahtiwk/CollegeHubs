"""Independent descriptive analysis. Unexpected outcomes remain visible."""
from pathlib import Path
import collections
import hashlib
import json
import math
import statistics
import sys

base=Path(__file__).resolve().parent
complete=sorted(p for p in (base/'runs').iterdir() if (p/'completion.json').exists())
if len(sys.argv)>1:
    run=Path(sys.argv[1])
elif complete:
    run=complete[-1]
else:
    raise SystemExit('No completed boundary run; no summary generated.')
rows=[json.loads(x) for x in (run/'observations.jsonl').read_text().splitlines() if x.strip()]
events=[json.loads(x) for x in (run/'events.jsonl').read_text().splitlines() if x.strip()]
ops=[r for r in rows if r['kind'] in ('save','replay')]
checks=[r for r in rows if r['kind']=='verification']
histories=collections.defaultdict(list)
for e in events: histories[e['operationId']].append(e)
def stats(v):
    if not v:return {'n':0}
    v=sorted(v)
    return {'n':len(v),'min':v[0],'median':statistics.median(v),'p95_nearest_rank':v[math.ceil(.95*len(v))-1],'max':v[-1]}
def summarize(selected):
    return {'requests':len(selected),'successful_responses':sum(x['ok'] for x in selected),'exact_acknowledgements':sum(x.get('exactAcknowledgement',False) for x in selected),
            'errors':dict(collections.Counter(x.get('code','uncoded') for x in selected if not x['ok'])),
            'all_response_duration_ms':stats([x['durationMs'] for x in selected]),
            'dispatch_offset_estimate_ms':stats([x['estimatedDispatchOffsetMs'] for x in selected if 'estimatedDispatchOffsetMs' in x]),
            'clock_sample_rtt_ms':stats([x['clockSampleRttMs'] for x in selected if 'clockSampleRttMs' in x])}
violations=[]
for c in checks:
    if c['status']!='review' or c['closeCount']!=1 or c['sealedCount']!=8:
        violations.append({'type':'closure_structure','roomId':c['roomId'],'state':c})
    for s in c['solutions']:
        if not s['matchesLastAcknowledgement']:
            violations.append({'type':'acknowledged_final_mismatch','roomId':c['roomId'],'solution':s})
        if s['sourceHash']!=s['storedHash']:
            violations.append({'type':'stored_hash_mismatch','roomId':c['roomId'],'solution':s})
# Recompute acknowledgement-to-sealed comparisons independently from recorded acknowledgements.
ack_by_user={}
for op in sorted(ops,key=lambda x:x['completedMonoMs']):
    if op['kind']=='save' and op.get('exactAcknowledgement'):
        ack_by_user[(op['roomId'],op['userId'])]=(op['inputRevision'],op['inputHash'])
for c in checks:
    for s in c['solutions']:
        ack=ack_by_user.get((c['roomId'],s['userId']),(0,hashlib.sha256(b'').hexdigest()))
        if (s['revision'],s['sourceHash'])!=ack:
            violations.append({'type':'independently_recomputed_final_mismatch','roomId':c['roomId'],'userId':s['userId']})
ambiguous=[]
for op in ops:
    trace=histories[op['operationId']]
    commits=sum(e['kind']=='save_transaction_complete' for e in trace)
    if commits and not op.get('exactAcknowledgement'):
        ambiguous.append({'operationId':op['operationId'],'kind':'transaction_completed_without_exact_ack','ok':op['ok'],'code':op.get('code')})
    if op['kind']=='replay' and (not op['ok'] or not op.get('exactAcknowledgement')):
        violations.append({'type':'identical_replay_not_exact','operationId':op['operationId'],'response':op})
natural_room=next(r for r in rows if r['kind']=='room' and r['label']=='natural-five-minute')
natural_final=next(r for r in checks if r['roomId']==natural_room['roomId'])
natural_mutations=[r for r in rows if r['kind']=='fixture_deadline' and r['roomId']==natural_room['roomId']]
natural={'roomId':natural_room['roomId'],'initialStartAt':natural_room['startAt'],'initialDeadline':natural_room['deadline'],'finalStartAt':natural_final['startAt'],'finalDeadline':natural_final['deadline'],'unchanged':natural_room['startAt']==natural_final['startAt'] and natural_room['deadline']==natural_final['deadline'],'fixture_deadline_mutations':len(natural_mutations)}
if not natural['unchanged'] or natural_mutations: violations.append({'type':'natural_deadline_changed','details':natural})
phase_names=sorted({r.get('phase') for r in ops})
summary={'run':run.name,'observationsSha256':hashlib.sha256((run/'observations.jsonl').read_bytes()).hexdigest(),'eventsSha256':hashlib.sha256((run/'events.jsonl').read_bytes()).hexdigest(),
         'protocolSha256':hashlib.sha256((run/'PROTOCOL.md').read_bytes()).hexdigest(),'completed_rooms':len(checks),'verified_solutions':sum(len(x['solutions']) for x in checks),
         'phase_counts':{p:summarize([x for x in ops if x.get('phase')==p]) for p in phase_names},
         'offset_cohorts':{str(offset):summarize([x for x in ops if x.get('phase')=='offset_final' and x['plannedOffsetMs']==offset]) for offset in [-2000,-1000,-500,-250,-100,100]},
         'offset_launch_rank':{str(rank):summarize([x for x in ops if x.get('phase')=='offset_final' and x['launchRank']==rank]) for rank in range(8)},
         'editing_payloads':{str(size):summarize([x for x in ops if x.get('phase')=='editing' and x['payloadBytes']==size]) for size in [128,1024,8192]},
         'natural_session':natural,'natural_final_attempts':[x for x in ops if x.get('phase')=='natural_final'],
         'transaction_attempts':sum(x['kind']=='save_attempt' for x in events),'transaction_completion_hooks':sum(x['kind']=='save_transaction_complete' for x in events),
         'invariant_violations':violations,'ambiguous_outcomes':ambiguous,
         'limitations':['Instrumented service-level calls, not browser/network traffic.','Dispatch offset is a database-clock sample estimate with recorded RTT; no exact resolved MongoDB fence timestamp.','Three offset cohorts per condition and one natural session cannot establish statistical fairness or general failure probability.','Direct closure used for final inspection; periodic scanner measured separately.']}
(run/'analysis.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
print(json.dumps({'run':run.name,'rooms':len(checks),'requests':len(ops),'violations':len(violations),'ambiguous_outcomes':len(ambiguous),'phase_counts':{p:{k:v for k,v in x.items() if k in ['requests','successful_responses','errors']} for p,x in summary['phase_counts'].items()}},indent=2))
