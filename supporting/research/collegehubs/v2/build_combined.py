"""Assemble baseline and revised evidence without overwriting historical archives."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,zipfile,re,sys
root=Path(__file__).resolve().parents[3];out=root/'output/research-v3';out.mkdir(exist_ok=True)
files={}
with zipfile.ZipFile(root/'output/research-v2/CollegeHubs_Research_v2_Candidate.zip') as z:
    for name in z.namelist():
        if name!='RELEASE-MANIFEST.json':files[name]=z.read(name)
with zipfile.ZipFile(root/'research/collegehubs/audit/source-snapshot.zip') as z:
    for name in z.namelist():
        if name in ['SOURCE-MANIFEST.json','SOURCE-REPLAY.md']:continue
        files['baseline/'+name]=z.read(name)
        if (root/name).is_file():files[name]=(root/name).read_bytes()
for p in (root/'services/core').rglob('*'):
    if p.is_file() and p.suffix in ['.js','.json'] and 'node_modules' not in p.parts:files[p.relative_to(root).as_posix()]=p.read_bytes()
for p in (root/'research/collegehubs/v2').rglob('*'):
    if p.is_file() and '__pycache__' not in p.parts and p.suffix in ['.md','.py','.cjs','.js','.json','.jsonl','.txt','.png','.pdf','.log','.tap','.patch','.zip']:
        files[p.relative_to(root).as_posix()]=p.read_bytes()
for p in (root/'research/collegehubs/experiments').rglob('*'):
    if p.is_file() and '__pycache__' not in p.parts and p.suffix in ['.md','.py','.cjs','.js','.json','.jsonl','.txt','.log','.tap']:
        files[p.relative_to(root).as_posix()]=p.read_bytes()
paper=root/'output/paper-v3'
if paper.exists():
    for p in paper.iterdir():
        if p.is_file() and p.suffix in ['.tex','.cls','.pdf','.txt']:files['manuscript/'+p.name]=p.read_bytes()
readme='''# Combined research evidence (local candidate)

Root Core sources are the revised implementation. baseline/ contains the original scoped source snapshot. Historical run directories retain their captured source hashes. Do not combine measurements across versions without labeling them.

Install locked dependencies with npm ci from this root. Run one MongoDB workload at a time. Node.js 24.12.0 and MongoDB 7.0.14 were used; Python 3 is needed for analyses. The scoped archive excludes unrelated application implementations. Full browser replay requires the compatible original application checkout; included browser screenshots and observations are evidence, not a standalone frontend distribution.

Core replay commands:

    node --test --test-reporter=tap tests/guards/study-room.test.js
    node research/collegehubs/v2/boundary/sweep.cjs
    node research/collegehubs/v2/deadline-followup/timing.cjs
    node research/collegehubs/v2/award-backlog/run.cjs
    node research/collegehubs/v2/award-backlog/restart-default.cjs baseline

Use the explicit run directory printed by each harness when running its analyzer. The old sweep analyzer processes all completed sweep runs; preserve historical evidence and prefer revised-validation/collect.py for a targeted comparison (its fixed source-freeze check refers to the research checkout snapshot). No universal one-command full replay is claimed.

See research/collegehubs/v2/README.md for result provenance and limitations. Source changes, unsuccessful runs, instrumentation and protocols remain captured. License/third-party notices accompany the scoped source; no blanket redistribution claim is made for excluded project features. The manuscript is a draft and the artifact has not been publicly deposited. Archive checksums establish byte integrity, not independent replication.
'''
files['COMBINED-REPLAY.md']=readme.encode()
for name,data in files.items():
    assert not any(p in {'.git','node_modules','.local'} or p.startswith('.env') for p in Path(name).parts)
    for pattern in [rb'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----',rb'AKIA[0-9A-Z]{16}',rb'mongodb(?:\+srv)?://[^\s/:]+:[^\s/@]+@']:
        assert not re.search(pattern,data),'Potential secret: '+name
manifest={n:{'bytes':len(d),'sha256':hashlib.sha256(d).hexdigest()} for n,d in sorted(files.items())}
archive=out/'CollegeHubs_Combined_Research_Candidate.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
    for n,d in sorted(files.items()):z.writestr(n,d)
    z.writestr('COMBINED-MANIFEST.json',json.dumps(manifest,indent=2))
with zipfile.ZipFile(archive) as z:
    assert all(hashlib.sha256(z.read(n)).hexdigest()==m['sha256'] for n,m in manifest.items())
digest=hashlib.sha256(archive.read_bytes()).hexdigest();archive.with_suffix('.sha256').write_text(digest+'  '+archive.name+'\n')
print(json.dumps({'archive':str(archive),'files':len(files),'sha256':digest}))
if '--extract' in sys.argv:
    dest=out/'replay-20261210'
    assert not dest.exists(),'Preserve previous extraction'
    with zipfile.ZipFile(archive) as z:
        for n in z.namelist():
            target=(dest/n).resolve();assert target.is_relative_to(dest.resolve())
        z.extractall(dest)
    (out/'initial-replay-archive.sha256').write_text(digest+'\n')
    print('EXTRACTED',dest)
