# TECREG — AI Act Monitor

Initial verified snapshot: 2026-12-16. The dated links are Commission publications, not new events on the day they are displayed. The consultation was published on 2 December 2026 and closes on 8 January 2027.

## Operation

- `python3 scripts/update_ai_act_monitor.py --self-test` — offline tests.
- `python3 scripts/update_ai_act_monitor.py --install` — insert initial panel once; no network request.
- `python3 scripts/update_ai_act_monitor.py --refresh` — bounded check of Commission news, consultations and AI topic listing; validate dates and exact source domain; update snapshot and embedded homepage panel. On failure before writing, retain the previous snapshot and report an error.
- `data/monitor/latest.json` is the dated snapshot; `index.html` embeds it so the public static site and local application do not require new asset routes.

The discovery rule is deliberately narrow; it is not exhaustive regulatory monitoring. Only the first listing pages and up to eight relevant detail pages are checked per run. It does not retrieve or modify the legal RAG corpus, execute inference, or send user data. French titles are editorial translations or Commission page titles (possibly eTranslation); the original English publication is linked. Dates are publication dates, not automatically inferred legal application dates.

A daily GitHub Actions schedule and public Pages publication are **not yet installed**. They require a separate verified deployment step. Do not schedule automatic edits to a shared development checkout. Preserve the existing GitHub Pages publishing method and test the refresh on the actual network first.
