from pathlib import Path
import json,sys,time,subprocess,hashlib
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
root=Path(__file__).resolve().parents[4];base=Path(__file__).resolve().parent
backlog=base/'runs/2026-12-09T16-17-44-253Z'
deadline=time.monotonic()+900
while not (backlog/'completion.json').exists():
    if (backlog/'failure.json').exists() or time.monotonic()>deadline:raise SystemExit('Backlog did not complete; inspect retained evidence.')
    time.sleep(5)
time.sleep(5)
subprocess.run([sys.executable,str(base/'analyze.py'),str(backlog)],cwd=root,check=True)
runs=base/'restart-runs';runs.mkdir(exist_ok=True);before=set(runs.iterdir())
baseline=root/'output/research-v2/replay-check-20261209'
subprocess.run(['node',str(base/'restart-default.cjs'),str(baseline)],cwd=root,check=True)
new=set(runs.iterdir())-before
assert len(new)==1
restart=new.pop()
subprocess.run([sys.executable,'research/collegehubs/v2/restart-fix/analyze.py',str(restart)],cwd=root,check=True)
rows=[json.loads(line) for line in (restart/'observations.jsonl').read_text().splitlines()]
issues=[]
for r in rows:
    if not(r.get('finalFactCount')==1 and r.get('finalAuraEventCount')==1 and r.get('finalRevision')==1 and r.get('finalSourceHash')==r.get('expectedSourceHash') and r.get('finalCloseCount')==1 and r.get('finalSealedCount')==2):issues.append({'variant':r['variant'],'repeat':r['repeat'],'failure':'final state mismatch'})
env=json.loads((restart/'environment.json').read_text());old=json.loads((root/'research/collegehubs/v2/restart-fix/runs/2026-12-09T12-12-24-413Z/environment.json').read_text())
for name,cwd in [('baseline',baseline),('revised',root)]:
    for p,digest in env[name].items():
        if hashlib.sha256((cwd/p).read_bytes()).hexdigest()!=digest:issues.append({'sourceDrift':name+':'+p})
        if old[name].get(p)!=digest:issues.append({'differsFromEarlierPair':name+':'+p})
result={'backlogRun':str(backlog.relative_to(root)),'restartRun':str(restart.relative_to(root)),'effectiveLifetimeSeconds':env['lifetimeSeconds'],'lifetimeOverride':env['lifetimeOverride'],'issues':issues,'restartRawSha256':hashlib.sha256((restart/'observations.jsonl').read_bytes()).hexdigest()}
(base/'validation.json').write_text(json.dumps(result,indent=2));print('FOLLOWUP_VALIDATED',json.dumps(result),flush=True)
if issues:raise SystemExit(1)
