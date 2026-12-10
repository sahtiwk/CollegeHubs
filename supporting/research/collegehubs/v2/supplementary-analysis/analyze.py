"""Post-hoc descriptive analysis of preserved records; no services or experiments run.

Run from any directory: python research/collegehubs/v2/supplementary-analysis/analyze.py
Python standard library produces tables/report; --plots additionally needs matplotlib.
"""
from pathlib import Path
from collections import Counter, defaultdict
from statistics import median, mean
import csv
import hashlib
import json
import math
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
SOURCES = {
    'B': 'boundary/runs/2026-12-08T16-50-35-145Z',
    'R': 'boundary/runs/2026-12-09T15-59-03-980Z',
    'R-timing': 'deadline-followup/timing-runs/2026-12-09T20-54-44-201Z',
}
OFFSETS = [-2000, -1000, -500, -250, -100, 100]
provenance = {}


def read(relative):
    p = BASE / relative
    data = p.read_bytes()
    provenance[relative] = hashlib.sha256(data).hexdigest()
    return [json.loads(line) for line in data.decode('utf-8').splitlines()]


def stats(values):
    v = sorted(values)
    if not v:
        return dict(n=0, minimum=None, median=None, p90=None, p95=None, maximum=None)
    return dict(n=len(v), minimum=v[0], median=median(v),
                p90=v[math.ceil(.90 * len(v)) - 1],
                p95=v[math.ceil(.95 * len(v)) - 1], maximum=v[-1])


def write_csv(name, rows):
    assert rows
    with (HERE / name).open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def exact(r):
    value = bool(r['ok'] and r.get('returnedRevision') == r['inputRevision']
                 and r.get('returnedHash') == r['inputHash'])
    assert value == bool(r.get('exactAcknowledgement', False)), 'Acknowledgement flag mismatch'
    assert value or (not r['ok'] and r['code'] == 'STUDY_CLOSED'), 'Unexpected outcome'
    return value


raw = {name: read(path + '/observations.jsonl') for name, path in SOURCES.items()}
events = read(SOURCES['R-timing'] + '/events.jsonl')
by_op = defaultdict(list)
for e in events:
    by_op[e['operationId']].append(e)
for es in by_op.values():
    es.sort(key=lambda e: e['monoMs'])

requests, cohorts, rooms = [], [], []
for version, rows in raw.items():
    ops = [r for r in rows if r.get('kind') == 'save' and r.get('phase') == 'offset_final']
    assert len(ops) == 144 and len({r['operationId'] for r in ops}) == 144
    for r in ops:
        accepted = exact(r)
        record = dict(version=version, operationId=r['operationId'], roomId=r['roomId'],
                      label=r['label'], targetOffsetMs=r['plannedOffsetMs'],
                      estimatedRemainingBudgetMs=-r['estimatedDispatchOffsetMs'],
                      clockSampleRttMs=r['clockSampleRttMs'], launchRank=r['launchRank'],
                      payloadBytes=r['payloadBytes'], accepted=accepted,
                      outcome='accepted' if accepted else r['code'],
                      serviceResponseMs=r['durationMs'])
        requests.append(record)
    for offset in OFFSETS:
        selected = [r for r in requests if r['version'] == version and r['targetOffsetMs'] == offset]
        assert len(selected) == 24
        room_ids = sorted({r['roomId'] for r in selected})
        assert len(room_ids) == 3
        for rid in room_ids:
            rs = [r for r in selected if r['roomId'] == rid]
            assert len(rs) == 8
            rooms.append(dict(version=version, targetOffsetMs=offset, roomId=rid,
                              label=rs[0]['label'], requests=8,
                              accepted=sum(r['accepted'] for r in rs),
                              refused=sum(not r['accepted'] for r in rs)))
        n = sum(r['accepted'] for r in selected)
        cohorts.append(dict(version=version, targetOffsetMs=offset, requests=24,
                            accepted=n, refused=24-n, refusalFraction=(24-n)/24,
                            budgetMinMs=min(r['estimatedRemainingBudgetMs'] for r in selected),
                            budgetMaxMs=max(r['estimatedRemainingBudgetMs'] for r in selected)))

timing = []
for r in raw['R-timing']:
    if r.get('kind') != 'save' or r.get('phase') != 'offset_final':
        continue
    accepted = exact(r)
    es = by_op[r['operationId']]
    attempts = [e for e in es if e['kind'] == 'save_attempt']
    assert attempts and all(r['invokedMonoMs'] <= e['monoMs'] <= r['completedMonoMs'] for e in es)
    row = dict(operationId=r['operationId'], roomId=r['roomId'],
               targetOffsetMs=r['plannedOffsetMs'], accepted=accepted,
               saveAttempts=len(attempts), extraSaveAttempts=len(attempts)-1,
               failedCheck=None, dispatchToFailedCheckReturnMs=None,
               dispatchToFinalCheckReturnMs=None, dispatchToCommitAckMs=None,
               finalCheckReturnToCommitAckMs=None, serviceResponseMs=r['durationMs'])
    if accepted:
        done = [e for e in es if e['kind'] == 'save_transaction_complete']
        assert len(done) == 1
        commits = [e for e in es if e['kind'] == 'commit_command_succeeded' and e['monoMs'] <= done[0]['monoMs']]
        assert commits
        ack = commits[-1]
        starts = [e for e in es if e['kind'] == 'commit_command_started' and e['requestId'] == ack['requestId']]
        assert len(starts) == 1
        start = starts[0]
        checks = [e for e in es if e['kind'] == 'fence_result' and e['passed'] and attempts[-1]['monoMs'] <= e['monoMs'] <= start['monoMs']]
        assert len(checks) == 2
        final = checks[-1]
        assert final['monoMs'] <= start['monoMs'] <= ack['monoMs'] <= done[0]['monoMs'] <= r['completedMonoMs']
        row.update(dispatchToFinalCheckReturnMs=final['monoMs']-r['invokedMonoMs'],
                   dispatchToCommitAckMs=ack['monoMs']-r['invokedMonoMs'],
                   finalCheckReturnToCommitAckMs=ack['monoMs']-final['monoMs'])
    else:
        failures = [e for e in es if e['kind'] == 'fence_result' and not e['passed']]
        assert len(failures) == 1 and not any(e['kind'] == 'save_transaction_complete' for e in es)
        fail = failures[0]
        passed = [e for e in es if e['kind'] == 'fence_result' and e['passed'] and attempts[-1]['monoMs'] <= e['monoMs'] < fail['monoMs']]
        assert len(passed) in (0, 1)
        row.update(failedCheck='first' if not passed else 'final',
                   dispatchToFailedCheckReturnMs=fail['monoMs']-r['invokedMonoMs'])
    timing.append(row)

tails, retry_groups = [], []
for off in OFFSETS:
    for accepted in [True, False]:
        selected = [r for r in timing if r['targetOffsetMs'] == off and r['accepted'] == accepted]
        hist = Counter(r['saveAttempts'] for r in selected)
        retry_groups.append(dict(targetOffsetMs=off, accepted=accepted,
                                 **stats([r['saveAttempts'] for r in selected]),
                                 attemptHistogram=dict(sorted(hist.items())),
                                 failedChecks=dict(Counter(r['failedCheck'] for r in selected if not accepted))))
        metrics = ['serviceResponseMs'] + (['dispatchToCommitAckMs', 'dispatchToFinalCheckReturnMs', 'finalCheckReturnToCommitAckMs'] if accepted else ['dispatchToFailedCheckReturnMs'])
        for metric in metrics:
            tails.append(dict(targetOffsetMs=off, accepted=accepted, metric=metric,
                              **stats([r[metric] for r in selected])))

profile_raw = read('profiling/runs/2026-12-09T05-28-55-134Z/observations.jsonl')
profile, profile_summary = [], []
for peers in [2, 4, 8]:
    for repeat in [1, 2, 3]:
        rs = [r for r in profile_raw if r['label'] == f'burst-{32//peers}x{peers}-{repeat}']
        assert len(rs) == 32
        assert all(r['ok'] and r['returnedRevision'] == r['proposedRevision'] and r['returnedHash'] == r['sourceHash'] for r in rs)
        calls = sum(r['transactions'] for r in rs)
        extra = sum(r['transactionAttempts']-r['transactions'] for r in rs)
        assert calls == 96 and all(r['transactionAttempts'] >= r['transactions'] for r in rs)
        latency = stats([r['ms'] for r in rs])
        profile.append(dict(version='B', participantsPerRoom=peers, rooms=32//peers,
                            repeat=repeat, saves=32, transactionInvocations=calls,
                            extraCallbackAttempts=extra, extraAttemptsPercent=100*extra/calls,
                            latencyMedianMs=latency['median'], latencyP90Ms=latency['p90'],
                            latencyP95Ms=latency['p95'], latencyMaxMs=latency['maximum']))
    rs = [r for r in profile if r['participantsPerRoom'] == peers]
    profile_summary.append(dict(participantsPerRoom=peers,
                                meanExtraAttempts=mean(r['extraCallbackAttempts'] for r in rs),
                                meanExtraAttemptsPercent=mean(r['extraAttemptsPercent'] for r in rs)))

# Cross-check independently recomputed quantities against earlier derived artifacts.
old_timing = json.loads((BASE / SOURCES['R-timing'] / 'analysis.json').read_text(encoding='utf-8'))
old_by_id = {r['operationId']: r for r in old_timing['timings']}
assert len(old_by_id) == sum(r['accepted'] for r in timing) == 109
for r in timing:
    if r['accepted']:
        old = old_by_id[r['operationId']]
        assert abs(r['dispatchToCommitAckMs'] - old['dispatchToFinalCheckReturnMs'] - old['finalCheckReturnToCommitAcknowledgementMs']) < 1e-7
old_profile = json.loads((BASE / 'revised-validation/baseline-profile-cost.json').read_text())
for condition in old_profile['conditions']:
    for b in condition['batches']:
        new = next(r for r in profile if r['participantsPerRoom'] == condition['participantsPerRoom'] and r['repeat'] == b['repeat'])
        assert new['extraCallbackAttempts'] == b['extraCallbackAttempts']
        assert abs(new['latencyMedianMs']-b['latencyMedianMs']) < 1e-7

for name, rs in [('requests.csv', requests), ('room-outcomes.csv', rooms),
                 ('cohort-outcomes.csv', cohorts), ('timing-requests.csv', timing),
                 ('timing-tails.csv', tails), ('profiling-batches.csv', profile)]:
    write_csv(name, rs)

result = dict(analysisDate='2026-12-10', type='post-hoc descriptive analysis of existing records',
              sourceSha256=provenance, cohorts=cohorts, retryGroups=retry_groups,
              timingTails=tails, profilingBatches=profile, profilingSummary=profile_summary,
              validation=dict(offsetRequests=432, roomCohorts=54, timingRequests=144,
                              correlatedAcceptedCommits=109, classifiedRefusals=35,
                              burstSaves=288, independentCrossChecks='passed', issues=[]))
(HERE / 'analysis.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')

lines = ['# Supplementary analysis of preserved research records', '',
         'Analysis date: 10 December 2026. This is a post-hoc analysis, not a new experiment. The manuscript, raw records and released archives were not changed.', '',
         '## Reproduce', '',
         '`python research/collegehubs/v2/supplementary-analysis/analyze.py`', '',
         'Run from the repository root (or use the absolute script path elsewhere). Standard-library analysis regenerates JSON, CSV and this report. Add `--plots` for the optional PNG figures (requires matplotlib). Input paths and SHA-256 hashes are in analysis.json. No server, database or network access is used.', '',
         '## Estimands and limitations', '',
         '- Arithmetic medians; p90/p95 use nearest rank, ceil(p*n). Empty groups have null statistics. With 13 accepted requests, p95 is the maximum.',
         '- Accepted timing is conditional on acceptance. Refused saves have no successful draft commit time; report their failed-check and service-response times separately. Never replace missing commits with zero or compare accepted-only tails as if they describe all requests.',
         '- Commit acknowledgement is a driver observation, not an exact database commit instant. Final-save commit is selected before save_transaction_complete, excluding subsequent snapshot commits.',
         '- Remaining budget is minus the recorded database-clock dispatch-offset estimate. Clock-sample RTT is retained per request; neither is a rigorous synchronization bound.',
         '- Eight requests share a room; there are three rooms per offset per run. These are clustered observations, not 24 independent trials. The three runs differ in collection time/instrumentation/order; do not pool them or infer a version effect from refusal differences.',
         '- Timing retries count save_attempt events for the draft transaction. Profiling counts callback attempts across all transaction-wrapper invocations in the service path. These are different denominators.',
         '- Associations do not isolate retry causation, a scaling law, fairness, student understanding, or production capacity. No fitted probability curve, independence-based confidence interval, or extrapolation is supplied.', '',
         '## Refusal outcomes', '',
         '| Target offset (ms) | B refused / 24 | R refused / 24 | R timing refused / 24 |',
         '|---:|---:|---:|---:|']
for off in OFFSETS:
    ns = [next(r['refused'] for r in cohorts if r['version'] == v and r['targetOffsetMs'] == off) for v in SOURCES]
    lines.append(f'| {off} | {ns[0]} | {ns[1]} | {ns[2]} |')
lines += ['', 'requests.csv retains all 432 outcomes, actual estimated budgets, clock RTT, payload size, launch rank and room IDs. room-outcomes.csv exposes all 54 room groups instead of hiding between-room variation.', '',
          '## Timing and retries at -100 ms', '',
          '| Outcome | n | Median save attempts | Attempt histogram (attempts: requests) |',
          '|---|---:|---:|---|']
for r in retry_groups:
    if r['targetOffsetMs'] == -100:
        lines.append(f"| {'Accepted' if r['accepted'] else 'Refused'} | {r['n']} | {r['median']} | {r['attemptHistogram']} |")
lines += ['', 'Every refused request in this cohort had multiple save attempts. This directly supports an association with retries in this run; it does not isolate their causal contribution from shared contention and scheduling. Eight refusals failed the first check of their final attempt; three failed its final check.', '',
          '| Accepted dispatch to commit acknowledgement | n | Median ms | p90 ms | p95 ms | Max ms |',
          '|---|---:|---:|---:|---:|---:|']
for r in tails:
    if r['metric'] == 'dispatchToCommitAckMs' and r['n']:
        lines.append(f"| Offset {r['targetOffsetMs']} ms | {r['n']} | {r['median']:.3f} | {r['p90']:.3f} | {r['p95']:.3f} | {r['maximum']:.3f} |")
lines += ['', 'These totals are computed per request before aggregation, not by adding medians. timing-tails.csv also reports separate failed-check and service-response distributions; timing-requests.csv exposes the correlated request-level observations.', '',
          '## Baseline contention: all repetitions', '',
          '| Participants / room | Repetition | Extra attempts / 96 invocations | Extra % | Service median ms | Service p95 ms |',
          '|---:|---:|---:|---:|---:|---:|']
for r in profile:
    lines.append(f"| {r['participantsPerRoom']} | {r['repeat']} | {r['extraCallbackAttempts']} | {r['extraAttemptsPercent']:.1f} | {r['latencyMedianMs']:.3f} | {r['latencyP95Ms']:.3f} |")
means = [r['meanExtraAttempts'] for r in profile_summary]
lines += ['', f'Mean extra attempts are {means[0]:.3f}, {means[1]:.3f}, and {means[2]:.3f}; percentages computed before rounding are 32.3%, 91.7%, and 216.3%. Adjacent ratios are {means[1]/means[0]:.3f} and {means[2]/means[1]:.3f}. Adjacent increases per added participant are {(means[1]-means[0])/2:.3f} and {(means[2]-means[1])/4:.3f} extra attempts per batch. These three settings do not identify a general scaling law.', '',
          'Each batch has 32 saves and 96 transaction invocations. Layouts change both participants per room and number of rooms while holding callers fixed. Repetition 1 median latency decreases from two to four participants, then increases; repetitions 2 and 3 increase across these layouts. No universal per-peer latency cost follows.', '',
          '## Verification', '',
          'Assertions check exact acknowledgement fields, unique operation IDs, cohort/room sizes, allowed refusal codes, event correlation and ordering, the two successful deadline checks in the accepted final attempt, and failed-check classification. All 109 accepted commit intervals independently match the earlier timing analysis; all nine profiling batches match earlier retry totals and medians. Input hashes are checked again before exit.', '',
          'No new experiments, implementation edits, manuscript edits or archive replacements were performed. Public deposit and independent-machine replay remain separate work.']
(HERE / 'RESULTS.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')

if '--plots' in sys.argv:
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(3, 1, figsize=(10, 8), layout='constrained')
    for ax, version in zip(axes, SOURCES):
        rs = [r for r in requests if r['version'] == version]
        for accepted, color, marker in [(True, '#176b4d', 'o'), (False, '#b33930', 'x')]:
            subset = [r for r in rs if r['accepted'] == accepted]
            ax.scatter([r['estimatedRemainingBudgetMs'] for r in subset],
                       [1 if accepted else 0 for r in subset], alpha=.55, s=24,
                       color=color, marker=marker, label='Accepted' if accepted else 'Refused')
        ax.set_xscale('symlog', linthresh=120)
        ax.set_xticks([-100, 0, 100, 250, 500, 1000, 2000])
        ax.set_xticklabels(['-100', '0', '100', '250', '500', '1000', '2000'])
        ax.set_yticks([0, 1], ['Refused', 'Accepted']); ax.set_ylim(-.3, 1.3)
        ax.axvline(0, color='#777777', linewidth=.8); ax.grid(alpha=.15)
        ax.set_title(version + ': 144 requests, three rooms per target offset', fontsize=10)
    axes[0].legend(loc='center right', frameon=False)
    axes[-1].set_xlabel('Estimated remaining budget at dispatch (ms; symmetric-log axis)')
    fig.suptitle('Observed outcomes, not a fitted probability curve\nPoints overlap; request and room counts are supplied in CSV tables', fontsize=12)
    fig.savefig(HERE / 'refusal-outcomes.png', dpi=160)
    plt.close(fig)

for relative, digest in provenance.items():
    assert hashlib.sha256((BASE / relative).read_bytes()).hexdigest() == digest, 'Input changed during analysis'
print(json.dumps(result['validation'], indent=2))
