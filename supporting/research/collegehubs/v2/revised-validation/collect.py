"""Validate and link this follow-up without rewriting previous run artifacts."""
from pathlib import Path
import json,hashlib,sys,collections

root=Path(__file__).resolve().parents[4]
out=Path(__file__).resolve().parent
manifest=json.loads((out/'source-manifest.json').read_text())
drift=[name for name,digest in manifest['sha256'].items() if hashlib.sha256((root/name).read_bytes()).hexdigest()!=digest]
run=Path(sys.argv[1])
rows=[json.loads(line) for line in (run/'trials.jsonl').read_text().splitlines()]
issues=[]
for r in rows:
    f=r['final']; rev=2 if r['save']['exactAcknowledgement'] else 1
    source=('attempted-second-' if rev==2 else 'acknowledged-before-')+r['trialId']
    digest=hashlib.sha256(source.encode()).hexdigest()
    if not (r['initialAckExact'] and r['injections'] and f['status']=='review' and f['closeCount']==1 and f['sealed']==8 and f['writerRevision']==rev and f['writerHash']==digest and f['storedHash']==digest): issues.append(r['trialId'])
conditions=[]
for position,delay in sorted({(r['position'],r['delayMs']) for r in rows}):
    selected=[r for r in rows if (r['position'],r['delayMs'])==(position,delay)]
    conditions.append({'position':position,'delayMs':delay,'trials':len(selected),'accepted':sum(r['save']['exactAcknowledgement'] for r in selected),'errors':dict(collections.Counter(r['save'].get('code') for r in selected if not r['save']['ok']))})
result={'sweepRun':str(run),'trials':len(rows),'accepted':sum(r['save']['exactAcknowledgement'] for r in rows),'conditions':conditions,'issues':issues,'sourceDrift':drift,'rawSha256':hashlib.sha256((run/'trials.jsonl').read_bytes()).hexdigest()}
(out/'sweep-analysis.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result,indent=2))
if issues or drift or len(rows)!=30: raise SystemExit(1)
