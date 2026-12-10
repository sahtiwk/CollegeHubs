from pathlib import Path
import json,sys,hashlib,difflib
run=Path(sys.argv[1]); issues=[]; trials=[]
for arm in ['R-WRITE','C-READ']:
    directory=run/arm
    rows=json.loads((directory/'observations.json').read_text())
    commands=json.loads((directory/'commands.json').read_text())
    assert len(rows)==3
    for row in rows:
        checks={
            'firstAccepted':row['firstAccepted'],
            'firstBeforeDeadline':row['afterFirst']['serverNow']<row['afterFirst']['endAt'],
            'secondAfterDeadline':row['beforeSecond']['serverNow']>row['beforeSecond']['endAt'],
            'timeAdvanced':row['beforeSecond']['serverNow']>row['afterFirst']['serverNow'],
            'refusedWithExpectedCode':not row['secondAccepted'] and row.get('secondError',{}).get('code')=='STUDY_CLOSED' and row['secondError']['status']==409,
            'expectedInTransactionFence':row['firstFence']==(1 if arm=='R-WRITE' else 0),
            'abortedFenceNotPersisted':row['persisted']['fence']==0,
        }
        starts=[c for c in commands if c['trialId']==row['trialId'] and c['kind']=='started']
        # One fixture update is separate from the actual two eligibility commands.
        checks['expectedCommandShape']=(sum(c['name']=='findAndModify' for c in starts)==(2 if arm=='R-WRITE' else 0)
                                        and sum(c['name']=='find' for c in starts)==(1 if arm=='R-WRITE' else 3))
        for k,v in checks.items():
            if not v:issues.append({'trialId':row['trialId'],'check':k})
        trials.append({'trialId':row['trialId'],'checks':checks})
    env=json.loads((directory/'environment.json').read_text())
    assert hashlib.sha256((directory/'studyService.variant.js').read_bytes()).hexdigest()==env['variantSha256']
a=(run/'R-WRITE.js').read_text().splitlines(True);b=(run/'C-READ.js').read_text().splitlines(True)
(run/'variant.patch').write_text(''.join(difflib.unified_diff(a,b,fromfile='R-WRITE/studyService.js',tofile='C-READ/studyService.js')))
result={'trials':trials,'issues':issues,'scope':'Six database-time prerequisite probes only; not correctness, contention or closure comparison.'}
(run/'analysis.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'trials':len(trials),'issues':issues},indent=2));sys.exit(bool(issues))
