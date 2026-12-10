"""Complete the sequential validation chain and preserve explicit run links."""
from pathlib import Path
import subprocess,sys,json,time,hashlib
sys.stdout.reconfigure(encoding='utf-8',errors='replace')

root=Path(__file__).resolve().parents[4]
out=Path(__file__).resolve().parent
boundary=root/'research/collegehubs/v2/boundary/runs/2026-12-09T15-59-03-980Z'
deadline=time.monotonic()+420
while not (boundary/'completion.json').exists():
    if (boundary/'failure.json').exists() or time.monotonic()>deadline: raise SystemExit('Boundary execution did not complete; preserve failure and investigate.')
    time.sleep(5)
# Allow the completed harness to finish disconnecting before the next database workload.
time.sleep(5)
subprocess.run([sys.executable,'research/collegehubs/v2/boundary/analyze.py',str(boundary)],cwd=root,check=True)
b=json.loads((boundary/'analysis.json').read_text())
if b['invariant_violations'] or b['ambiguous_outcomes']: raise SystemExit('Boundary findings require investigation.')
runs=root/'research/collegehubs/v2/recovery/runs'
if len(sys.argv)>1:
    recovery=root/sys.argv[1]
else:
    before=set(runs.iterdir())
    subprocess.run(['node','research/collegehubs/v2/recovery/run.cjs'],cwd=root,check=True)
    created=set(runs.iterdir())-before
    if len(created)!=1: raise SystemExit('Recovery output identification ambiguous.')
    recovery=created.pop()
subprocess.run([sys.executable,'research/collegehubs/v2/recovery/analyze.py',str(recovery)],cwd=root,check=True)
r=json.loads((recovery/'analysis.json').read_text())
if r['recordedFailedChecks'] or r['independentAnalysisIssues']: raise SystemExit('Recovery findings require investigation.')
if (out/'guards.tap').exists():
    (out/'guards-initial.txt').write_bytes((out/'guards.tap').read_bytes())
guard=subprocess.run(['node','--test','--test-reporter=tap','tests/guards/study-room.test.js'],cwd=root,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
(out/'guards.tap').write_bytes(guard.stdout)
print(guard.stdout.decode(errors='replace'),flush=True)
if guard.returncode: raise SystemExit('Guard suite failed.')
manifest=json.loads((out/'source-manifest.json').read_text())
drift=[name for name,digest in manifest['sha256'].items() if hashlib.sha256((root/name).read_bytes()).hexdigest()!=digest]
result={'boundaryRun':boundary.relative_to(root).as_posix(),'recoveryRun':recovery.relative_to(root).as_posix(),'sweepAnalysis':'research/collegehubs/v2/revised-validation/sweep-analysis.json','boundary':{'rooms':b['completed_rooms'],'sealedSolutions':b['verified_solutions'],'editing':b['phase_counts']['editing'],'offsets':b['offset_cohorts'],'violations':b['invariant_violations'],'ambiguous':b['ambiguous_outcomes']},'recovery':{'counts':r['actualCounts'],'recordedChecks':r['recordedChecks'],'failedChecks':r['recordedFailedChecks'],'issues':r['independentAnalysisIssues']},'guardExitCode':guard.returncode,'sourceDrift':drift}
(out/'validation.json').write_text(json.dumps(result,indent=2))
print('VALIDATION_COMPLETE',out/'validation.json',flush=True)
if drift: raise SystemExit('Source drift detected.')
