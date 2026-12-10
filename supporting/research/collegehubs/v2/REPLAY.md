# Research replay instructions

This is a local release candidate for the study-room service experiments. It has not been publicly deposited. The manuscript is deliberately excluded pending evidence review. Core sources and dependency lockfile are preserved; unrelated Learn, Arcade, Interview and legacy application implementations are excluded. Workspace manifests support dependency installation, not full application builds. Retain the scoped LICENSE and docs/THIRD_PARTY.md and open-source-manifest.md; no unrestricted whole-repository licensing claim is made. Third-party publications are linked, not redistributed.

Use Node.js matching each run's environment (root package requires >=24.12.0), Python 3, and a host that can run MongoDB 7.0.14. Extract the archive, then run `npm ci` from its root. Network access is required for dependencies and the MongoDB binary; no production database or login is required. Harnesses create and remove only disposable synthetic local databases. Do not introduce personal or production environment files.

Run one database experiment at a time from the extracted root:

1. `node research/collegehubs/v2/boundary/run.cjs` (includes a genuine five-minute room).
2. `node research/collegehubs/v2/boundary/sweep.cjs` (deliberate in-memory schedule interventions).
3. `node research/collegehubs/v2/recovery/run.cjs` (HTTP, socket, scanner and application-process restart).
4. `node research/collegehubs/v2/profiling/run.cjs` (diagnostic instrumentation, not production capacity).

Recompute summaries with `python research/collegehubs/v2/boundary/analyze.py`, `python research/collegehubs/v2/profiling/analyze.py`, and `python research/collegehubs/v2/recovery/analyze.py <recovery-run-directory>`. Analyze the specific captured directory when comparing published evidence. New executions create new timestamped directories. Exact timings and interleavings are not expected to repeat.

`RELEASE-MANIFEST.json` inventories archived bytes using SHA-256. Failures remain in evidence directories and must not be removed from interpretation. A completion file means execution finished, not that every outcome passed. Review analysis.json and raw observations together. The protocols specify scope, sample sizes, instrumentation, fixture manipulation and limitations.

Browser evidence is a separate, repository-dependent track: the archive preserves its harness and selected UI sources, but does not redistribute the complete application shell and unrelated feature adaptations. Re-running it requires the original compatible full project checkout, Playwright and a supported browser. It is not part of the standalone Core replay claim. Set `RESEARCH_BROWSER_CHANNEL=chrome` to use an installed Chrome; recorded browser.json identifies the tested version. No claim of permission to redistribute excluded components is made.
