"""Summarize the recorded runs without altering their observations."""
from collections import Counter
from pathlib import Path
from statistics import median
import json
import sys

run = Path(sys.argv[1])
rows = [json.loads(line) for line in (run / 'observations.jsonl').read_text().splitlines()]
counts = Counter((row['variant'], row['repeat']) for row in rows)
expected = {(variant, repeat): 1 for variant in ('baseline', 'revised') for repeat in range(1, 4)}
issues = [] if counts == expected else ['Trial count differs from protocol']
issues.extend(row for row in rows if not row['passed'])
timings = ['listenerMs', 'httpReadyMs', 'snapshotMs', 'overdueClosedMs', 'awardSettledMs']
summary = {}
for variant in ('baseline', 'revised'):
    successful = [row for row in rows if row['variant'] == variant and row['passed']]
    summary[variant] = {}
    for key in timings:
        values = [row[key] for row in successful]
        if values:
            summary[variant][key] = {'min': min(values), 'median': median(values), 'max': max(values)}
    summary[variant]['snapshotAwardStates'] = dict(Counter(row['awardAtSnapshot'] for row in successful))
result = {'trials': len(rows), 'summary': summary, 'issues': issues}
(run / 'analysis.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps(result, indent=2))
sys.exit(bool(issues))
