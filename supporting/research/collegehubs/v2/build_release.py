"""Build a scoped local research candidate; does not publish anything."""
from pathlib import Path
import hashlib,json,zipfile,re
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[3]
BASE=Path(__file__).resolve().parent
OUT=ROOT/'output'/'research-v2'
OUT.mkdir(parents=True,exist_ok=True)
files={}
with zipfile.ZipFile(ROOT/'research/collegehubs/audit/source-snapshot.zip') as z:
    for name in z.namelist():
        if name in ['SOURCE-MANIFEST.json','SOURCE-REPLAY.md']: continue
        data=z.read(name)
        assert (ROOT/name).read_bytes()==data, 'Source changed since snapshot: '+name
        files[name]=data
for rel in ['docs/THIRD_PARTY.md','docs/open-source-manifest.md','docs/transition-dependencies.md']:
    files[rel]=(ROOT/rel).read_bytes()
for path in BASE.rglob('*'):
    if not path.is_file() or '__pycache__' in path.parts: continue
    if path.suffix not in {'.md','.py','.cjs','.js','.json','.jsonl','.txt','.png','.log','.tap'}: continue
    files[path.relative_to(ROOT).as_posix()]=path.read_bytes()
for name,data in files.items():
    assert not any(p in {'.git','node_modules','.local'} or p.startswith('.env') for p in Path(name).parts)
    for pattern in [rb'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----',rb'AKIA[0-9A-Z]{16}',rb'mongodb(?:\+srv)?://[^\s/:]+:[^\s/@]+@']:
        assert not re.search(pattern,data), 'Potential secret in '+name
manifest={'createdUtc':datetime.now(timezone.utc).isoformat(),'scope':'Local study-room research candidate, not a complete app or public deposit','scan':'Limited pattern scan; synthetic harness secrets are intentionally non-production fixtures','files':[{'path':p,'bytes':len(d),'sha256':hashlib.sha256(d).hexdigest()} for p,d in sorted(files.items())]}
files['RELEASE-MANIFEST.json']=(json.dumps(manifest,indent=2)+'\n').encode()
archive=OUT/'CollegeHubs_Research_v2_Candidate.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
    for name,data in sorted(files.items()):z.writestr(name,data)
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    for r in manifest['files']:assert hashlib.sha256(z.read(r['path'])).hexdigest()==r['sha256']
digest=hashlib.sha256(archive.read_bytes()).hexdigest()
(OUT/'SHA256SUMS.txt').write_text(digest+'  '+archive.name+'\n')
print(json.dumps({'archive':str(archive),'sha256':digest,'files':len(files),'bytes':archive.stat().st_size}))
