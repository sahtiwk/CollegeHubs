"""Derive the default-lifetime sensitivity harness with explicit changed anchors."""
from pathlib import Path
root=Path(__file__).resolve().parents[4]
source=(root/'research/collegehubs/v2/restart-fix/run.cjs').read_text()
changes={
"path.join(__dirname, 'runs',":"path.join(__dirname, 'restart-runs',",
"const deadline = start + 40000;":"const deadline = start + 180000;",
"      instanceOpts: [{ args: ['--setParameter', 'transactionLifetimeLimitSeconds=12'] }],\n":"",
"    const paths = ['services/core/index.js'":"    await mongoose.connect(repl.getUri('parameters'));\n    const parameterRecord = await mongoose.connection.db.admin().command({ getParameter: 1, transactionLifetimeLimitSeconds: 1 });\n    fs.writeFileSync(path.join(out, 'database-parameters.json'), JSON.stringify(parameterRecord, null, 2));\n    await mongoose.disconnect();\n    const paths = ['services/core/index.js'",
"mongo: '7.0.14', lifetimeSeconds: 12,":"mongo: '7.0.14', lifetimeSeconds: parameterRecord.transactionLifetimeLimitSeconds, lifetimeOverride: false,",
"    fs.copyFileSync(__filename, path.join(out, 'run.cjs'));":"    fs.copyFileSync(__filename, path.join(out, 'run.cjs'));\n    fs.copyFileSync(path.join(__dirname, 'PROTOCOL.md'), path.join(out, 'PROTOCOL.md'));",
"    evidence.passed = true;":"    evidence.finalFactCount = await models.NativeFact.countDocuments({ eventId });\n    evidence.finalAuraEventCount = await models.AuraEvent.countDocuments({ eventId });\n    const finalDraft = await models.StudySolution.findById(solutionId);\n    evidence.finalRevision = finalDraft.revision;\n    evidence.finalSourceHash = createHash('sha256').update(finalDraft.source).digest('hex');\n    evidence.expectedSourceHash = createHash('sha256').update(source).digest('hex');\n    evidence.finalCloseCount = (await models.StudyRoom.findById(overdue)).closeCount;\n    evidence.finalSealedCount = await models.StudySolution.countDocuments({ roomId: overdue, sealedAt: { $ne: null } });\n    evidence.passed = true;",
}
for before,after in changes.items():
    assert source.count(before)==1, before
    source=source.replace(before,after)
(Path(__file__).parent/'restart-default.cjs').write_text(source,encoding='utf-8')
print('Created restart-default.cjs; original harness unchanged.')
