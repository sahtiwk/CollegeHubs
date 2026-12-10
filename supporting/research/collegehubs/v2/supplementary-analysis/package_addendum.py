"""Preserve this analysis and paper as a checksummed addendum, not a replacement artifact."""
from pathlib import Path
import hashlib
import json
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUT = ROOT / 'output/research-v4'
OUT.mkdir(exist_ok=True)
data = json.loads((HERE/'analysis.json').read_text())
files = set(p for p in HERE.iterdir() if p.is_file())
files.update(HERE.parent/name for name in data['sourceSha256'])
files.update([
    HERE.parent/'deadline-followup/timing-runs/2026-12-09T20-54-44-201Z/analysis.json',
    HERE.parent/'revised-validation/baseline-profile-cost.json',
    ROOT/'output/paper-v3/CollegeHubs_Integrated_Research_Draft.tex',
    ROOT/'output/paper-v3/svproc.cls',
])
files.update(p for p in (ROOT/'output/paper-v4').iterdir() if p.suffix in ['.tex','.pdf','.txt','.cls'])
manifest={str(p.relative_to(ROOT)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(files)}
archive=OUT/'CollegeHubs_Supplementary_Analysis_and_Paper_v4.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
    for name in manifest:
        z.write(ROOT/name,name)
    z.writestr('MANIFEST.json',json.dumps({'date':'2026-12-10','scope':'Post-hoc analysis and v4 paper; complements the earlier combined research artifact.','filesSha256':manifest},indent=2)+'\n')
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    for name,digest in manifest.items():
        assert hashlib.sha256(z.read(name)).hexdigest()==digest
digest=hashlib.sha256(archive.read_bytes()).hexdigest()
archive.with_suffix('.zip.sha256').write_text(f'{digest}  {archive.name}\n')
paper=ROOT/'output/paper-v4'
with zipfile.ZipFile(paper/'CollegeHubs_Research_Draft_v4_Source.zip','w',zipfile.ZIP_DEFLATED) as z:
    for name in ['CollegeHubs_Research_Draft_v4.tex','CollegeHubs_Research_Draft_v4.txt','svproc.cls']:
        z.write(paper/name,name)
print(json.dumps({'archive':str(archive),'files':len(manifest),'sha256':digest},indent=2))
