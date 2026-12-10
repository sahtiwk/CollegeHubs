from pathlib import Path
import json,sys
run=Path(sys.argv[1]);issues=[];results=[]
for arm in ['R-WRITE','C-READ']:
    rows=json.loads((run/arm/'trials.json').read_text())
    if len(rows)!=24:issues.append({'arm':arm,'issue':'incomplete trial count','count':len(rows)})
    for r in rows:
        def check(ok,issue):
            if not ok:issues.append({'trialId':r['trialId'],'issue':issue})
        check(not r.get('harnessError'),'harness error')
        ledger={x['userId']:(x['revision'],x['hash']) for x in r['initial']}
        for c in r['commits']:
            previous=ledger[c['userId']]
            check(c['revision']>=previous[0],'committed revision regression')
            if c['revision']==previous[0]:check(c['sourceHash']==previous[1],'distinct committed payload at same revision')
            ledger[c['userId']]=(c['revision'],c['sourceHash'])
        final=r['final'];check(final['status']=='review' and final['closeCount']==1,'final closure marker')
        check(len(final['solutions'])==8,'participant count')
        for s in final['solutions']:
            check(s['sealed'] and s['storedHash']==s['hash'],'sealed content integrity')
            check((s['revision'],s['hash'])==ledger[s['userId']],'final content differs from commit ledger')
        for obs in r['snapshots']:
            check(len(obs['solutions'])==8,'observer participant count')
            if obs['status']=='review':check(all(s['sealed'] for s in obs['solutions']) and obs['closeCount']==1,'partial review state')
            elif obs['status']=='active':check(not any(s['sealed'] for s in obs['solutions']),'partial active state')
        o=r['outcomes'];case=r['scenario']
        if case in ['C1','C7']:check(sum(o[k]['ok'] for k in ['a','b'])==1,'same-participant race lacks one winner')
        if case=='C2' and r['closeFinishedWhileSaveHeld']:check(not o['saving']['ok'],'stale save accepted after closure')
        if case=='C3':check(not o['saving']['ok'] and o['saving']['code']=='STUDY_CLOSED','after-update expired save not refused')
        if case=='C4':check(o['saving']['ok'],'after-final-check save did not complete')
        if case=='C5':check(r['duringHeldClose']['status']=='active' and not any(s['sealed'] for s in r['duringHeldClose']['solutions']),'uncommitted close visible')
        if case=='C6':
            check(r['injectionFired'] and not o['interrupted']['ok'],'closure injection missing')
            check(r['afterRollback']['status']=='active' and not any(s['sealed'] for s in r['afterRollback']['solutions']),'rollback incomplete')
        if case=='C8':
            check(r['transportRejected'] and o['suppressedCommit']['ok'],'HTTP response not lost after commit')
            check(o['latestReplay']['ok'] and o['latestReplay']['revision']==o['suppressedCommit']['revision'] and o['latestReplay']['sourceHash']==o['suppressedCommit']['sourceHash'],'identical replay mismatch')
            check(not o['supersededReplay']['ok'] and o['supersededReplay']['code']=='DRAFT_CONFLICT','superseded replay not rejected')
        results.append({'trialId':r['trialId'],'scenario':case,'scheduleReached':r['scheduleReached'],'snapshots':len(r['snapshots'])})
report={'trials':results,'issues':issues,'limits':['Service-level save/closure races; C8 uses actual HTTP response destruction after a successful service call.','Snapshot polling observes sampled states, not all interleavings.','Blocked C2 ordering is not counted as a completed forced schedule.']}
(run/'analysis.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'trials':len(results),'blockedSchedules':sum(not r['scheduleReached'] for r in results),'issues':issues},indent=2));sys.exit(bool(issues))
