"""Recompute recorded recovery outcomes; never alter captured evidence."""
import argparse
import hashlib
import json
from pathlib import Path
from statistics import median

parser = argparse.ArgumentParser()
parser.add_argument('run', type=Path)
args = parser.parse_args()
run = args.run
raw = run / 'observations.jsonl'
rows = [json.loads(line) for line in raw.read_text(encoding='utf-8').splitlines() if line.strip()]
checks = [r for r in rows if r['scenario'] == 'check']
issues = []
scanner = []
loss = []
auth = []

def note(ok, message):
    if not ok:
        issues.append(message)

def stats(values):
    values = sorted(v for v in values if v is not None)
    if not values:
        return None
    return {'n': len(values), 'min': values[0], 'median': median(values), 'max': values[-1]}

for row in rows:
    scenario = row['scenario']
    if scenario in ('scanner_backlog', 'restart_backlog'):
        entries = row['entries']
        good = len(entries) == row['count'] and not row['timedOut'] and all(
            x['status'] == 'review' and x['closeCount'] == 1 and x['sealed'] == 8 and x['hashesMatch']
            for x in entries)
        precondition = row['stoppedBeforeDeadline'] if scenario == 'restart_backlog' else row['readyBeforeDeadline']
        note(good, f"{scenario} count={row['count']} repeat={row['repeat']}: incomplete or inconsistent closure")
        note(precondition, f"{scenario} count={row['count']} repeat={row['repeat']}: timing precondition failed")
        scanner.append({'scenario': scenario, 'count': row['count'], 'repeat': row['repeat'],
                        'outcomePassed': good, 'timingPreconditionPassed': precondition,
                        'observedAtReady': row['observedAtReady'],
                        'transitionTimestampDelayMs': stats([x['delayMs'] for x in entries]),
                        'firstObservedVisibilityUpperBoundMs': stats([x.get('firstObservedVisibilityUpperBoundMs') for x in entries])})
    elif scenario == 'postcommit_response_loss':
        capture = row['loss']
        original = hashlib.sha256(f"uncertain-{row['kind']}-{row['repeat']}".encode()).hexdigest()
        base_ok = (capture['forwardedRequests'] == 1 and capture['upstream']['status'] == 200
                   and capture['upstream']['sourceHash'] == original
                   and capture['downstream'].get('transportError')
                   and capture['persisted']['revision'] == 1 and capture['persisted']['sourceHash'] == original)
        retry, final = row['retry'], row['final']
        if row['kind'] == 'after_new_revision':
            new_hash = hashlib.sha256(f"uncertain-{row['kind']}-{row['repeat']}-new".encode()).hexdigest()
            outcome = (retry['status'] == 409 and retry.get('error', {}).get('code') == 'DRAFT_CONFLICT'
                       and row['intermediate']['status'] == 200 and final['revision'] == 2 and final['sourceHash'] == new_hash)
        else:
            outcome = (retry['status'] == 200 and retry['revision'] == 1 and retry['sourceHash'] == original
                       and final['revision'] == 1 and final['sourceHash'] == original)
            if row['kind'] == 'after_closure':
                outcome = outcome and not row['intermediate']['timedOut'] and final['sealed']
        passed = bool(base_ok and outcome)
        note(passed, f"response-loss {row['kind']} repeat={row['repeat']}: capture or recovery mismatch")
        loss.append({'kind': row['kind'], 'repeat': row['repeat'], 'passed': passed})
    elif scenario == 'authorization':
        member = row['role'] in ('owner', 'peer')
        if row['transport'] == 'http':
            expected = 404 if not member else 409 if row['operation'] != 'snapshot' and row['state'] != 'review' else 200
            passed = row.get('status') == expected and not row['foreignDraftExposed']
        else:
            # Raw record stores the harness's verified room/transport outcome rather than full socket body.
            passed = row['passed'] and not row['foreignDraftExposed']
            if not member:
                passed = passed and (row.get('error') or {}).get('code') == 'STUDY_NOT_FOUND'
        note(passed, f"authorization {row['state']} {row['role']} {row['transport']} {row['operation']} repeat={row['repeat']}")
        auth.append({'state': row['state'], 'role': row['role'], 'transport': row['transport'], 'passed': bool(passed)})

completion_path = run / 'completion.json'
completion = json.loads(completion_path.read_text()) if completion_path.exists() else None
expected_counts = {'scannerTrials': 12, 'responseLossTrials': 30, 'authorizationRows': 192}
actual_counts = {'scannerTrials': len(scanner), 'responseLossTrials': len(loss), 'authorizationRows': len(auth)}
for key, expected in expected_counts.items():
    note(actual_counts[key] == expected, f'{key}: expected {expected}, observed {actual_counts[key]}')
note(bool(completion and completion.get('completed')), 'Run lacks completed marker')
failed_checks = [r for r in checks if not r['passed']]
report = {'run': run.name, 'rawSha256': hashlib.sha256(raw.read_bytes()).hexdigest(),
          'completion': completion, 'actualCounts': actual_counts, 'expectedCounts': expected_counts,
          'recordedChecks': len(checks), 'recordedFailedChecks': failed_checks,
          'scanner': scanner, 'responseLoss': loss, 'authorizationPassed': sum(x['passed'] for x in auth),
          'independentAnalysisIssues': issues,
          'limits': ['Synthetic local fixture and minimal actual Core composition; no browser UI measurement.',
                     'Scanner hashes are captured boolean comparisons; source text is not in observation rows and is not independently rehashed here.',
                     'Socket matrix records do not include entire responses; passing members rely partly on capture-time room and transport validation.',
                     'Revocation outcomes are retained in raw observations and recorded checks; finite cases do not prove exhaustive access control.',
                     'First-observation delays are upper bounds, including polling and startup left-censoring; closedAt is not commit visibility time.']}
(run / 'analysis.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
print(json.dumps({'run': run.name, 'counts': actual_counts, 'recordedFailedChecks': len(failed_checks), 'issues': issues}, indent=2))
