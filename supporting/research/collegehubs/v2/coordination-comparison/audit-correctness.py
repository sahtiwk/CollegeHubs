"""Additional artifact/ordering audit; does not modify the prospective analyzer."""
from pathlib import Path
import json,hashlib,re,sys
base=Path(__file__).resolve().parent
run=Path(sys.argv[1]);guard=Path(sys.argv[2]);issues=[];summary=[]
def check(ok,where,message):
    if not ok:issues.append({'where':where,'issue':message})
plan=json.loads((run/'plan.json').read_text())
for name,digest in plan['hashes'].items():check(hashlib.sha256((run/name).read_bytes()).hexdigest()==digest,name,'run input hash mismatch')
for arm in ['R-WRITE','C-READ']:
    g=(guard/(arm+'.tap')).read_text()
    loads=[json.loads(x) for x in (guard/(arm+'.loads.jsonl')).read_text().splitlines()]
    source=hashlib.sha256((run/arm/'studyService.variant.js').read_bytes()).hexdigest()
    check(bool(re.search(r'^# pass 11$',g,re.M)) and bool(re.search(r'^# fail 0$',g,re.M)),arm,'guard TAP failures or count mismatch')
    check(len({r['pid'] for r in loads})==4 and all(r['sourceSha256']==source for r in loads),arm,'guard subprocess variant mismatch')
    check(json.loads((run/(arm+'.exit.json')).read_text())['status']==0,arm,'race process failed')
    check(json.loads((run/arm/'completion.json').read_text())=={'completed':True,'trials':24},arm,'completion count mismatch')
    rows=json.loads((run/arm/'trials.json').read_text());events=json.loads((run/arm/'events.json').read_text())
    check({(r['scenario'],r['repeat']) for r in rows}=={('C'+str(i),j) for i in range(1,9) for j in range(1,4)},arm,'scenario matrix mismatch')
    for r in rows:
        tid=r['trialId'];o=r['outcomes'];case=r['scenario'];es=[e for e in events if e['trialId']==tid]
        check(o['finalClose']['ok'],tid,'final closure call failed')
        known={(x['revision'],x['hash']) for x in r['initial']}|{(x['revision'],x['sourceHash']) for x in r['commits']}
        for name,response in o.items():
            if response and response['ok'] and 'revision' in response:check((response['revision'],response['sourceHash']) in known,tid,'returned unrecorded content: '+name)
        if case in ['C1','C7']:
            loser=next((o[k] for k in ['a','b'] if not o[k]['ok']),{})
            check(loser.get('code')=='DRAFT_CONFLICT',tid,'unexpected same-user race failure')
        if case=='C7':
            writer=next(s for s in r['final']['solutions'] if s['userId']==r['initial'][0]['userId'])
            check(writer['submitted']==o['b']['ok'] and writer['revision']==(1 if o['b']['ok'] else 2),tid,'submission freeze not preserved')
        if case in ['C2','C3','C4']:
            check(o['closing']['ok'],tid,'competing close failed')
            position={'C2':'save_first','C3':'save_updated','C4':'save_final'}[case]
            held=[e['monoMs'] for e in es if e.get('operation')=='saving' and e['kind']==position]
            closes=[e['monoMs'] for e in es if e.get('operation')=='closing' and e['kind']=='close_attempt']
            check(bool(held and closes) and min(held)<min(closes),tid,'close entered before held-save hook')
        if case=='C2' and r['scheduleReached']:
            closed=[e['monoMs'] for e in es if e.get('operation')=='closing' and e['kind']=='returned' and e.get('ok')]
            subsequent=[e['monoMs'] for e in es if e.get('operation')=='saving' and e['kind']=='save_updated']
            check(bool(closed) and all(t>closed[0] for t in subsequent),tid,'stale-save schedule not ordered after completed close')
        if case=='C5':check(o['closing']['ok'] and o['reading']['ok'] and not o['saving']['ok'] and o['saving']['code']=='STUDY_CLOSED',tid,'unexpected held-close outcome')
        if case=='C6':check(o['recovery']['ok'] and o['interrupted']['message']=='controlled closure interruption',tid,'unexpected rollback outcome')
        if case=='C8':check(all(o[k]['ok'] for k in ['older','newer','closing']),tid,'HTTP/replay fixture prerequisite failed')
    summary.append({'arm':arm,'guardPasses':11,'verifiedGuardProcesses':4,'trials':len(rows),'completedSchedules':sum(r['scheduleReached'] for r in rows),'blockedSchedules':sum(not r['scheduleReached'] for r in rows),'observerSnapshots':sum(len(r['snapshots']) for r in rows)})
result={'summary':summary,'issues':issues,'scope':'Additional artifact, returned-content and hook-order audit; no new workload execution.'}
(run/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2));sys.exit(bool(issues))
