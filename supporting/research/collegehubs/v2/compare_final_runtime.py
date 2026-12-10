from pathlib import Path
import hashlib,json,zipfile
root=Path(__file__).resolve().parents[3];checkout=root/'output/research-v3/replay-20261210'
archive=root/'output/research-v3/CollegeHubs_Combined_Research_Candidate.zip'
with zipfile.ZipFile(archive) as z:
    manifest=json.loads(z.read('COMBINED-MANIFEST.json'));checks=[]
    for name,meta in manifest.items():
        runtime=not name.startswith(('research/','manuscript/')) and name!='COMBINED-REPLAY.md'
        if runtime or name=='research/collegehubs/v2/boundary/sweep.cjs':
            p=checkout/name
            actual=hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None
            checks.append({'path':name,'finalSha256':meta['sha256'],'testedExtractionSha256':actual,'match':actual==meta['sha256']})
    assert all(c['match'] for c in checks),[c for c in checks if not c['match']]
result={'checkedFiles':len(checks),'mismatches':[],'scope':'All non-research/non-manuscript package files except the top-level prose replay guide, plus the executed sweep harness. Final runtime bytes match the tested extraction.','checks':checks}
(root/'research/collegehubs/v2/combined-replay/FINAL_RUNTIME_COMPARISON.json').write_text(json.dumps(result,indent=2))
print('Runtime files matched:',len(checks))
