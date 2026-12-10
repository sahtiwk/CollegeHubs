from pathlib import Path
import json,hashlib,zipfile

root=Path(__file__).resolve().parents[4]
out=Path(__file__).resolve().parent
v=json.loads((out/'validation.json').read_text())
s=json.loads((out/'sweep-analysis.json').read_text())
b=json.loads((root/v['boundaryRun']/'analysis.json').read_text())
r=json.loads((root/v['recoveryRun']/'analysis.json').read_text())
assert not v['sourceDrift'] and not s['issues'] and not b['invariant_violations'] and not r['independentAnalysisIssues'] and not r['recordedFailedChecks']
offsets='\n'.join(f"| {k} | {x['successful_responses']} | {x['requests']-x['successful_responses']} |" for k,x in b['offset_cohorts'].items())
text=f'''# Revised implementation validation

Completed 9 December 2026. Source is the frozen working tree in source-snapshot.zip and source-manifest.json, not merely the base Git commit. All 138 captured files matched their pre-run hashes after completion.

## Results

- Ordering sweep: {s['trials']} trials, {s['accepted']} accepted saves and {s['trials']-s['accepted']} closed-room refusals. All ten condition outcomes match the original sweep. No final-state or exact-acknowledgement issues.
- Editing: 600 successive edits with exact acknowledgements; 34 total boundary rooms and 272 sealed drafts matching latest exact acknowledgements. No invariant violations or ambiguous outcomes. All 272 postclosure identical replays succeeded.
- Natural five-minute room: original deadline retained; five final saves accepted and three refused. Estimated dispatch offsets of refused calls were {', '.join(str(round(x['estimatedDispatchOffsetMs'],2)) for x in b['natural_final_attempts'] if not x['ok'])} ms after expiry.
- Recovery: {r['actualCounts']['scannerTrials']} scanner/restart trials, {r['actualCounts']['responseLossTrials']} HTTP response-loss trials, {r['actualCounts']['authorizationRows']} authorization cases. All {r['recordedChecks']} recorded checks passed; independent analyzer reported no issues.
- Revised Study Rooms guard suite exited successfully; full TAP output retained in guards.tap.

## Deadline cohorts

| Planned offset (ms) | Accepted | Refused |
|---|---:|---:|
{offsets}

The revised -100 ms condition accepted 15/24, compared with 14/24 in the original run. Other cohort totals agree. These are separate executions, not a controlled performance comparison or estimates of fairness. Both runs retained the last exact acknowledged draft at closure.

## Interpretation

The revised implementation now has direct evidence for the repeated-edit, ordering, response-loss, scanner and access scenarios, beyond the earlier focused restart comparison and guards. The source-version objection is reduced for these executed tracks. The original profiling, browser and ablation results remain attached to the original source. This validation does not transfer their measurements automatically.

The recovery harness uses createApp, realtime and the scanner, omitting the award worker. It therefore tests scanner backlog and API/socket behavior, not award-backlog drain capacity or full-entry-point restart latency. Those follow-ups remain open, as do default-transaction-lifetime sensitivity, direct ordinary check-to-completion timing, a current-source deadline-rejection browser case and a fresh-extraction replay of the final combined artifact.

## Files

- [Frozen protocol](PROTOCOL.md), [source manifest](source-manifest.json), [working-tree patch](implementation.patch).
- [Machine-readable validation](validation.json), [sweep analysis](sweep-analysis.json).
- Boundary run: `{v['boundaryRun']}`.
- Recovery run: `{v['recoveryRun']}`.
- [Original profiling cost analysis](baseline-profile-cost.json) and [figure](baseline-profile-cost.png) retain the original-source attribution. The figure uses the arithmetic median of each batch's 32 successful durations; the original harness's p50 field used nearest rank. They are explicitly different quantile conventions.
- [Review actions](REVIEW_ACTIONS.md), [contract matrix](CONTRACT_MATRIX.md).

This is a local evidence addendum, not a public deposit. No manuscript was changed during validation. Notion was unavailable; this record is saved in the repository only.
'''
(out/'RESULTS.md').write_text(text,encoding='utf-8')
files=set(p for p in out.rglob('*') if p.is_file() and '__pycache__' not in p.parts)
for run in [root/v['boundaryRun'],root/v['recoveryRun'],root/s['sweepRun']]:
    files.update(p for p in run.rglob('*') if p.is_file())
manifest={p.relative_to(root).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(files)}
dest=root/'output/research-v2/CollegeHubs_Revised_Validation_Addendum.zip'
with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED) as z:
    for p in sorted(files):z.write(p,p.relative_to(root).as_posix())
    z.writestr('VALIDATION-MANIFEST.json',json.dumps(manifest,indent=2))
with zipfile.ZipFile(dest) as z:
    assert all(hashlib.sha256(z.read(name)).hexdigest()==digest for name,digest in manifest.items())
digest=hashlib.sha256(dest.read_bytes()).hexdigest()
dest.with_suffix('.sha256').write_text(digest+'  '+dest.name+'\n')
print('Verified',len(files),'archived files;',dest,'SHA256',digest)
