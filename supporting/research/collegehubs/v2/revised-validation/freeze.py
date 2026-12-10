from pathlib import Path
import hashlib,json,subprocess,zipfile

root=Path(__file__).resolve().parents[4]
out=Path(__file__).resolve().parent
target=out/'source-snapshot.zip'
if target.exists():
    raise SystemExit('Snapshot already exists; preserve it.')
paths=set((root/'services/core').rglob('*.js'))
for directory in ['boundary','recovery']:
    paths.update(p for p in (root/'research/collegehubs/v2'/directory).iterdir() if p.is_file())
paths.update(root/p for p in ['package.json','package-lock.json','tests/guards/study-room.test.js','research/collegehubs/v2/revised-validation/PROTOCOL.md'])
paths={p for p in paths if 'node_modules' not in p.parts}
manifest={p.relative_to(root).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(paths)}
with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as z:
    for p in sorted(paths): z.write(p,p.relative_to(root).as_posix())
(out/'source-manifest.json').write_text(json.dumps({'baseCommit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip(),'sha256':manifest,'snapshotSha256':hashlib.sha256(target.read_bytes()).hexdigest()},indent=2))
(out/'implementation.patch').write_bytes(subprocess.check_output(['git','diff','--','services/core','tests/guards/study-room.test.js','docs/study-rooms.md'],cwd=root))
print('Frozen',len(paths),'files;',target)
