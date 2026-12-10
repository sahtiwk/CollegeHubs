from pathlib import Path
import json,hashlib,zipfile
root=Path(__file__).resolve().parents[4];base=Path(__file__).resolve().parent
timing=base/'timing-runs/2026-12-09T20-54-44-201Z';browser=base/'browser-runs/2026-12-09T20-57-07-140Z'
t=json.loads((timing/'analysis.json').read_text());b=json.loads((browser/'analysis.json').read_text())
assert not t['issues'] and not b['issues']
drift=[]
for run in [timing,browser]:
    env=json.loads((run/'environment.json').read_text())
    for p,h in env['sourceHashes'].items():
        if hashlib.sha256((root/p).read_bytes()).hexdigest()!=h:drift.append(p)
assert not drift,drift
def fmt(s):return f"{s['median']:.3f} ({s['min']:.3f}–{s['max']:.3f})" if s['n'] else '—'
table='\n'.join(f"| {c['offsetMs']} | {c['accepted']}/{c['requests']} | {fmt(c['dispatchToFinalCheckReturnMs'])} | {fmt(c['checkReturnToCommitAckMs'])} |" for c in t['conditions'])
text=f'''# Ordinary deadline timing and browser refusal

Completed 10 December 2026, Asia/Kolkata. UTC run-directory dates are 9 December. Production source hashes match their pre-run captures. No manuscript or production code changed.

## Ordinary instrumented timing

Eighteen eight-person rooms exercised 144 initial saves, 144 final attempts and 144 identical postclosure replays. All 144 final sealed drafts matched independently reconstructed latest exact acknowledgements. All initial saves and replays were exact. Of the final attempts, 109 were accepted and 35 returned STUDY_CLOSED. No injected sleep/pause was used in this timing workload; client hooks and MongoDB command monitoring still add overhead.

| Target dispatch offset (ms) | Accepted | Dispatch to final successful check return, median (range), ms | Final check return to commit acknowledgement, median (range), ms |
|---|---:|---:|---:|
{table}

Timing columns include accepted requests only; rejected operations do not have a successful final check. For -100 ms, actual estimated dispatch offsets ranged from -96.028 to -82.967 ms. Eleven attempts were refused: eight at their first room check in the last transaction attempt, and three after a successful first check at the final check. All +100 ms attempts were refused at their first check. This is direct evidence that the final check affected ordinary instrumented saves under this schedule, without an injected pause. It does not establish fairness or a deployment rejection probability.

All 109 accepted final saves had a matched draft-transaction commit command start and success before the estimated deadline. No observed bracket crossed estimated expiry in this run. This does not refute the earlier injected-pause counterexamples, nor prove that all production commits precede expiry. A driver success event is receipt of a commit acknowledgement, not the exact database commit instant. Database-clock sampling uncertainty remains explicit; RTT/2 is not a rigorous synchronization guarantee.

The analyzer selects the commit before save_transaction_complete, excluding authorization and returned-snapshot transactions. The original harness contained multiple transaction invocations per request, making this distinction essential. See [analysis notes](ANALYSIS_NOTES.md) for the corrected metadata-row filter and seeded-order clarification. Raw observations were preserved and were not rerun to change outcomes.

## Actual browser refusal and recovery

All three trials received HTTP 409 / STUDY_CLOSED from the actual server. Each trial had first acknowledged revision one, then entered different local text. The harness moved the fixture deadline after the next outgoing save was intercepted and forwarded the request to the server, returning the real response unchanged. This is a controlled stale-client-deadline scenario, not a natural network-delay measurement.

The earlier revision remained sealed and unchanged. The UI displayed Local copy only, explained that the edits could not replace the saved draft, and exposed no save/retry action for the closed room. Local text and cleared pending-request state were retained in draft-only session storage and survived a same-tab reload. Independent analysis rehashed the captured local text and checked the saved revision/hash. Screenshots retain both local and sealed text for inspection.

An observed UI detail: Use saved draft was not available after reload in any trial because the conflict state was not retained. The local-only explanation and sealed comparison remained visible. We do not claim that the optional post-reload reset action was exercised. This does not change persisted data or prevent copying the local text, but it limits the stated recovery behavior.

These are three synthetic Chrome/Vite cases. They do not establish usability, cross-tab/cross-device recovery, long-term browser-storage persistence or production-build behavior. The browser composition uses Core routes, realtime and scanner; the separate award backlog track evaluates award settlement.

## Evidence

- [Protocol](PROTOCOL.md), [analysis clarifications](ANALYSIS_NOTES.md).
- [Timing analysis](timing-runs/{timing.name}/analysis.json), [timing observations](timing-runs/{timing.name}/observations.jsonl), [command/hook events](timing-runs/{timing.name}/events.jsonl).
- [Browser analysis](browser-runs/{browser.name}/analysis.json), [browser observations](browser-runs/{browser.name}/observations.jsonl).
- [Refused draft screenshot](browser-runs/{browser.name}/deadline-3-refused.png), [same-tab reload screenshot](browser-runs/{browser.name}/deadline-3-reloaded.png).
- Generated harnesses and derivation scripts are retained in this directory. The run directories capture their executed versions and source hashes.

The local addendum is checksum-verified and is not a public deposit or standalone application distribution. Next work is manuscript integration, consistent source-version tables and final artifact replay. Notion was unavailable; this report is saved locally only.
'''
(base/'RESULTS.md').write_text(text,encoding='utf-8')
(base/'validation.json').write_text(json.dumps({'timingRun':str(timing.relative_to(root)),'browserRun':str(browser.relative_to(root)),'timingIssues':t['issues'],'browserIssues':b['issues'],'sourceDrift':drift},indent=2))
files=sorted(p for p in base.rglob('*') if p.is_file() and '__pycache__' not in p.parts)
manifest={p.relative_to(root).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
dest=root/'output/research-v2/CollegeHubs_Deadline_Timing_Browser_Addendum.zip'
with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED) as z:
    for p in files:z.write(p,p.relative_to(root).as_posix())
    z.writestr('MANIFEST.json',json.dumps(manifest,indent=2))
with zipfile.ZipFile(dest) as z:assert all(hashlib.sha256(z.read(n)).hexdigest()==h for n,h in manifest.items())
dest.with_suffix('.sha256').write_text(hashlib.sha256(dest.read_bytes()).hexdigest()+'  '+dest.name+'\n')
print('Verified',len(files),'files;',dest)
