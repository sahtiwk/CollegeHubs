const fs = require('node:fs'), path = require('node:path');
const { spawnSync } = require('node:child_process');
const { verifyLock, generate, hash } = require('./variant.cjs');
verifyLock();
const out = path.join(__dirname, 'time-runs', new Date().toISOString().replace(/[:.]/g, '-'));
fs.mkdirSync(out, { recursive: true });
const names = ['variant.cjs', 'time-probe.cjs', 'run-time-probes.cjs', 'analyze-time.py', 'PROTOCOL.md', 'DESIGN.md', 'source-lock.json', 'IMPLEMENTATION_NOTES.md'];
const hashes = {};
for (const name of names) { const bytes = fs.readFileSync(path.join(__dirname, name)); fs.writeFileSync(path.join(out, name), bytes); hashes[name] = hash(bytes); }
fs.writeFileSync(path.join(out, 'plan.json'), JSON.stringify({ arms: ['R-WRITE', 'C-READ'], repeatsPerArm: 3, hashes, scope: 'Prerequisite, not performance measurement' }, null, 2));
for (const arm of ['R-WRITE', 'C-READ']) {
  const generated = generate(arm);
  fs.writeFileSync(path.join(out, `${arm}.js`), generated.source);
  const child = spawnSync(process.execPath, [path.join(__dirname, 'time-probe.cjs'), arm, path.join(out, arm)], { encoding: 'utf8', timeout: 60000, windowsHide: true });
  fs.writeFileSync(path.join(out, `${arm}.stdout.txt`), child.stdout || '');
  fs.writeFileSync(path.join(out, `${arm}.stderr.txt`), child.stderr || '');
  fs.writeFileSync(path.join(out, `${arm}.exit.json`), JSON.stringify({ status: child.status, signal: child.signal, error: child.error?.message }, null, 2));
  console.log(child.stdout || child.stderr);
  if (child.status !== 0) { process.exitCode = 1; break; }
}
verifyLock();
console.log('TIME_PROBE_RUN', out);
