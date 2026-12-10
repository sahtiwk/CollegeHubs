"""Verify saved harness/source hashes and inventory every run, including failures."""
from pathlib import Path
import json,hashlib
BASE=Path(__file__).resolve().parent
ROOT=BASE.parents[2]
digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
registry=[];issues=[];checked=0
for env in sorted(BASE.rglob('environment.json')):
    run=env.parent;e=json.loads(env.read_text());local=[]
    hashes=e.get('sourceHashes',e.get('hashes',{}))
    for name,expected in hashes.items():
        actual=ROOT/name
        if not actual.exists() or digest(actual)!=expected:local.append('Current source mismatch: '+name)
        checked+=1
    for keys,name in [(('harnessSha256','harnessHash'),'sweep.cjs' if (run/'sweep.cjs').exists() else 'run.cjs'),(('protocolSha256','protocolHash'),'SWEEP_PROTOCOL.md' if (run/'sweep.cjs').exists() else 'PROTOCOL.md')]:
        expected=next((e[k] for k in keys if k in e),None)
        if expected:
            if not (run/name).exists() or digest(run/name)!=expected:local.append('Archived file mismatch: '+name)
            checked+=1
    for key,name in [('sourceSha256','studyService.original.js'),('instrumentedSha256','studyService.instrumented.js')]:
        if key in e:
            if digest(run/name)!=e[key]:local.append('Instrumented provenance mismatch: '+name)
            checked+=1
    failure=json.loads((run/'failure.json').read_text()) if (run/'failure.json').exists() else None
    registry.append({'run':run.relative_to(BASE).as_posix(),'completed':(run/'completion.json').exists(),'failure':failure.get('message',failure.get('stack')) if failure else None,'provenanceIssues':local})
    issues.extend({'run':str(run),'issue':x} for x in local)
result={'hashComparisons':checked,'issues':issues,'runs':registry,'scope':'Compared captured hash fields with archived harness/protocol and current corresponding sources. Does not certify experimental correctness.'}
(BASE/'provenance-audit.json').write_text(json.dumps(result,indent=2))
print(json.dumps({'hashComparisons':checked,'issues':issues,'runs':len(registry)},indent=2))
