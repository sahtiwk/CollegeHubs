const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const Module = require('node:module');
const root = path.resolve(__dirname, '../../../..');
const servicePath = path.join(root, 'services/core/services/studyService.js');
const hash = bytes => crypto.createHash('sha256').update(bytes).digest('hex');
function verifyLock() {
  const lock = JSON.parse(fs.readFileSync(path.join(__dirname, 'source-lock.json')));
  for (const [file, expected] of Object.entries(lock.sourceSha256)) {
    if (hash(fs.readFileSync(path.join(root, file))) !== expected) throw new Error(`Source lock mismatch: ${file}`);
  }
  for (const [file, expected] of Object.entries(lock.specificationSha256)) {
    if (hash(fs.readFileSync(path.join(__dirname, file))) !== expected) throw new Error(`Specification mismatch: ${file}`);
  }
  return lock;
}
function generate(arm) {
  if (!['R-WRITE', 'C-READ'].includes(arm)) throw new Error('Unknown arm');
  verifyLock();
  const original = fs.readFileSync(servicePath, 'utf8');
  const before = "  const row = await Room.findOneAndUpdate({ ...scope(context, id), ...live }, [{ $set: { fence: { $add: ['$fence', 1] } } }], { session, new: true });";
  const after = '  const row = await Room.findOne({ ...scope(context, id), ...live }).session(session);';
  if (original.split(before).length !== 2) throw new Error('Deadline-check anchor is not unique');
  let source = arm === 'C-READ' ? original.replace(before, after) : original;
  // Remove the now-inaccurate explanatory comment only in the candidate.
  if (arm === 'C-READ') source = source.replace('// All draft/submission writes and deadline closure serialize on this same document.', '// Research candidate: read room eligibility; closure conflicts on solution writes.');
  if ((source.match(/await fence\(context, id, session\);/g) || []).length !== 4) throw new Error('Expected two checks each in save and submit');
  return { arm, original, source, originalSha256: hash(original), sourceSha256: hash(source) };
}
function loadForProbe(variant) {
  const instrumented = variant.source + '\n// Research-only export; production file is unchanged.\nmodule.exports.__coordinationFence = fence;\n';
  const mod = new Module(servicePath, module);
  mod.filename = servicePath;
  mod.paths = Module._nodeModulePaths(path.dirname(servicePath));
  mod._compile(instrumented, servicePath);
  return { service: mod.exports, instrumented, instrumentedSha256: hash(instrumented) };
}
module.exports = { root, servicePath, hash, verifyLock, generate, loadForProbe };
