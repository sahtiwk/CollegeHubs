"""Archive coordination evidence after the measured run and audits finish."""
from pathlib import Path
import json,hashlib,zipfile,sys
base=Path(__file__).resolve().parent;root=base.parents[3];run=Path(sys.argv[1]).resolve()
analysis=json.loads((run/'analysis.json').read_text());audit=json.loads((run/'audit.json').read_text())
assert analysis['jobs']==90 and analysis['requests']==1440 and not analysis['issues'] and not audit['issues']
lock=json.loads((base/'source-lock.json').read_text())
for name,digest in lock['sourceSha256'].items():assert hashlib.sha256((root/name).read_bytes()).hexdigest()==digest
for name,digest in lock['specificationSha256'].items():assert hashlib.sha256((base/name).read_bytes()).hexdigest()==digest
manifest={str(p.relative_to(run)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(run.rglob('*')) if p.is_file() and p.name!='MANIFEST.json'}
(run/'MANIFEST.json').write_text(json.dumps({'filesSha256':manifest},indent=2)+'\n',encoding='utf-8')
out=root/'output/research-v4';out.mkdir(exist_ok=True)
archive=out/'CollegeHubs_Coordination_Performance_Addendum.zip'
files=[p for p in sorted(base.rglob('*')) if p.is_file() and '__pycache__' not in p.parts]
manifest={str(p.relative_to(root)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
readme='''Coordination comparison evidence, 10 December 2026.

This addendum preserves the prospective design/protocol, source lock, variants,
time probes (including the retained setup failure), unchanged guard tests' outputs,
adversarial correctness records, both excluded performance pilots, the full measured
90-job performance schedule, raw data, analyzers, reports and figures.

For offline analysis, extract preserving the repository-relative directory structure.
Run the preserved analyze-performance.py against the measured performance-runs
directory, then audit-performance.py and report-performance.py from the enclosing
coordination-comparison directory. Standard Python is sufficient for tables/report;
--plots additionally requires matplotlib. New experimental execution requires the
compatible full project checkout and locked Node dependencies; this addendum is not
a standalone application distribution or independent-machine replication.

The manuscript and production code have not been replaced. Pilot observations are
excluded from measured statistics. Every archive member except this readme and the
manifest is hash-listed in MANIFEST.json. A separate .zip.sha256 hashes this archive.
'''
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
 for name in manifest:z.write(root/name,name)
 z.writestr('READ_ME.txt',readme)
 z.writestr('MANIFEST.json',json.dumps({'filesSha256':manifest},indent=2)+'\n')
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None
 for name,digest in manifest.items():assert hashlib.sha256(z.read(name)).hexdigest()==digest
digest=hashlib.sha256(archive.read_bytes()).hexdigest()
archive.with_suffix('.zip.sha256').write_text(digest+'  '+archive.name+'\n')
print(json.dumps({'archive':str(archive),'files':len(files),'bytes':archive.stat().st_size,'sha256':digest},indent=2))
