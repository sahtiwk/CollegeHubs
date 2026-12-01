# CollegeHubs design system

Technical workbench, selected by the owner on November 18, 2026.

## Purpose
Help college students find their peers, continue technical practice, and see useful progress without competing dashboards. Lead with a useful action, then show the context needed to take it. Engagement comes from returning to unfinished work, asking a classmate, and seeing a completed activity, never artificial urgency or invented activity.

## System
- Genre: modern-minimal. App screens use familiar controls and a fixed type scale.
- Theme: owner-directed technical workbench. Graphite, bone, acid yellow.
- Surfaces: bone canvas, warmer paper wells, graphite navigation and code. No gradients, glow, ornamental grids, or shadows.
- Accent: acid yellow on a primary action or selected destination, with graphite text. Never yellow text on bone.
- Typography: Funnel Sans for body, headings and labels; DM Mono for code only. Sentence case labels without tracking. Display heads only on public pages.
- Edges: 4px controls, 8px independent panels. Prefer whitespace and separators; flatten nested panels.
- Shared tokens: `apps/web/src/styles/workbench/tokens.css`.

## Composition
- Landing: a direct invitation to learn with classmates, followed by the working product preview, practice choices, joining instructions and honest FAQs.
- Home: a short greeting and a useful next action, real continuation links, a subject directory, optional calendar and community feed. Detailed Aura and achievement history remain available in Progress.
- Navigation: persistent graphite rail on desktop, a reachable menu on mobile. Group campus activity separately from personal practice and account settings.
- Account flows: one focused form per task, explicit numbered verification steps, optional actions disclosed progressively.
- Feature screens: title, relevant action, working content. Compact headers; avoid a marketing hero inside the app.
- Data regions retain loading, empty, error and populated states. No invented metrics, activity, endorsements or reviews.

## Controls and access
- Primary: acid fill, graphite text, visible keyboard ring. One clearly dominant action per region.
- Secondary: paper surface or text with an explicit label.
- Hit targets: at least 44px. Inputs have visible labels and borders.
- Loading and disabled states preserve a readable action label. Errors explain how to recover.
- Motion: state changes only, 120–220ms; respect reduced motion.
- Responsive: capped layout, no horizontal page scroll at 320px; columns stack with the main task first.

## Preservation
Keep authentication, mailbox verification, recovery, username availability, tenant isolation, saved progress, drafts and all feature routes. College identity and logos remain factual metadata; they do not recolor reading surfaces.

## Exports
`apps/web/src/styles/workbench/tokens.css`, `base.css`, and `../workbench.css` are the shared implementation. Feature-specific account and module styles live beside them and use these tokens.
