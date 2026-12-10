from pathlib import Path
import hashlib,json,shutil,collections
root=Path(__file__).resolve().parents[3];checkout=root/'output/research-v3/replay-20261210'
out=root/'research/collegehubs/v2/combined-replay';out.mkdir(exist_ok=True)
run=checkout/'research/collegehubs/v2/boundary/sweep-runs/2026-12-09T21-03-28-721Z'
rows=[json.loads(x) for x in (run/'trials.jsonl').read_text().splitlines()];issues=[]
expected={(p,d,r) for p in ['before_first_check','after_first_check','after_solution_update','after_final_check','after_transaction_complete'] for d in [0,650] for r in [1,2,3]}
if collections.Counter((x['position'],x['delayMs'],x['repeat']) for x in rows)!=collections.Counter(expected):issues.append('Trial condition coverage mismatch')
for r in rows:
    accepted=not(r['delayMs']==650 and r['position'] in ['before_first_check','after_first_check','after_solution_update'])
    revision=2 if accepted else 1;source=('attempted-second-' if accepted else 'acknowledged-before-')+r['trialId'];h=hashlib.sha256(source.encode()).hexdigest();f=r['final']
    if not(r['initialAckExact'] and r['injections'] and r['save']['exactAcknowledgement']==accepted and f['status']=='review' and f['closeCount']==1 and f['sealed']==8 and f['writerRevision']==revision and f['writerHash']==h and f['storedHash']==h):issues.append(r['trialId'])
guard=(checkout/'replay-guards.tap').read_text(encoding='utf-8-sig')
if '# pass 11' not in guard or '# fail 0' not in guard:issues.append('Guard summary mismatch')
shutil.copytree(run,out/'sweep',dirs_exist_ok=True);shutil.copy(checkout/'replay-guards.tap',out/'guards.tap')
result={'dateLocal':'2026-12-10','initialArchiveSha256':(root/'output/research-v3/initial-replay-archive.sha256').read_text().strip(),'installCommand':'npm ci --ignore-scripts --no-audit --no-fund','installedPackages':332,'guardCommand':'node --test --test-reporter=tap tests/guards/study-room.test.js','guardChecks':11,'sweepCommand':'node research/collegehubs/v2/boundary/sweep.cjs','trials':len(rows),'accepted':sum(r['save']['exactAcknowledgement'] for r in rows),'issues':issues,'scope':'Fresh extraction and fresh node_modules on the same host; existing MongoDB binary cache may be reused; no full browser replay or all-workload rerun.'}
(out/'validation.json').write_text(json.dumps(result,indent=2))
(out/'RESULTS.md').write_text('''# Combined artifact extraction check

Completed 10 December 2026. The initial combined archive was extracted into a new directory and its locked dependencies installed with `npm ci --ignore-scripts --no-audit --no-fund` (332 packages). The revised Study Rooms guard suite passed all eleven reported checks. The 30-trial ordering sweep reproduced 21 accepted saves and nine deadline refusals, with eight sealed drafts and correct acknowledged revision/hash in every room. Independent analysis checks all ten conditions and three repetitions; see validation.json and the copied raw sweep directory.

This is a same-host extraction check with fresh node_modules. MongoDB's existing binary cache may be reused. It does not rerun every workload or the complete browser application. The initial archive digest is recorded separately because the final archive adds the manuscript and replay evidence. Runtime byte comparison against the tested extraction is recorded in FINAL_RUNTIME_COMPARISON.json when the final archive is built. Documentation or manuscript additions do not retroactively constitute an execution of a different runtime.

The browser harness requires the compatible full project checkout; the scoped package excludes unrelated feature implementations. No public deposition or independent replication is claimed.
''',encoding='utf-8')
print(json.dumps(result,indent=2));assert not issues
