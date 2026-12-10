# Actual browser uncertainty protocol

Specified 9 December 2026 before execution. Run only after root grants exclusive local workload access. This tests the unchanged React editor, hook, API client and Vite gateway against actual Core routes, realtime and scanner with synthetic users and an isolated one-member MongoDB 7.0.14 replica set. Unrelated module services and external integrations are disabled. It is a bounded UI recovery experiment, not a usability study.

Three repetitions each, in fixed order:

1. Save via the real editor. Playwright forwards the request with `route.fetch`, receives and verifies the complete successful upstream response, and aborts delivery to the browser. Verify revision 1 directly in the fixture database and the UI's unconfirmed local copy. Retry through `Retry same save`; verify unchanged revision/content and cleared pending storage.
2. Same loss, then accelerate only this room's fixture deadline and let the actual scanner seal it. Restore room GET transport and press `Sync now`; verify review state, preserved source, sealed revision 1 and cleared uncertainty.
3. Same loss, then a separate authorized HTTP request advances to revision 2. Retry the original request through the UI, expecting conflict; restore synchronization and verify original local text remains, revision 2 remains persisted, and the conflict is shown rather than silently replacing local edits.

During the uncertainty checkpoint, room GET requests are aborted to prevent polling or socket-triggered HTTP repair from acknowledging the saved draft before it is observed. Socket traffic itself and application code are unchanged. This is controlled suppression of repair transport, not a claim that all uncontrolled packet-loss schedules exhibit the same transient UI. After the checkpoint GET repair is restored as declared per case.

Capture response hashes/revisions/statuses, direct persisted-state hashes, draft-only session storage (no credentials), visible status text, screenshots, source hashes, browser/runtime version, failure and completion records. Never capture full browser storage, auth headers, tokens or cookies. Stop on unexpected setup/test outcome and preserve the incomplete run. Raw results support only observed cases; no success is reported before execution.

Prerequisites: installed project dependencies, MongoDB fixture binary (cached/downloadable), Playwright package and Chromium. Set `PLAYWRIGHT_PATH` to an existing Playwright package if not resolvable locally; no production dependency change is needed. Port 5188 must be free. Command: `node research/collegehubs/v2/browser/run.cjs`.

Pilot corrections, 9 December: replaced a removed landing-page heading with authenticated session readiness; permitted readiness polling while sign-in settles; selected the actual editor's language control; waited for the unconfirmed status after the request settled instead of merely observing the immediately rendered retry button. Added 1.1 seconds between cases to respect per-user save throttling. Original incomplete runs remain. No application source was changed. The completed run used installed Chrome via RESEARCH_BROWSER_CHANNEL=chrome. Vite dependency optimization/HMR occurred during execution; these observations are therefore development-server UI evidence.
