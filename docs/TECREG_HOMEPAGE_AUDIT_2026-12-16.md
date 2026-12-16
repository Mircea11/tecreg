# Homepage audit — 2026-12-16

Baseline: 6fbee1e (bilingual UI and API navigation removal), plus locally installed Monitor.

- Coverage: AI Act only; fixed reference snapshot 2026-07-27. EN/FR interface and official aligned legal evidence. French explanations may contain AI translation inaccuracies. No current-law or comprehensive compliance claim.
- ASK and ASSESS: Z4 bilingual backend smoke tests passed; UI reported working. Public bilingual backend deployment still pending at audit time.
- Monitor: local panel reported working; daily automation and public publication not yet verified. News refresh never changes the retrieval corpus.
- Roadmap: automation, compatible multi-host processing, wider regulatory coverage, extended assessment and OCR. No claim these are deployed.
- Service limits: preserve the existing live-policy wording. Existing examples remain illustrative.
- Layout: flex-based bottom alignment with existing hero-content padding; 27px vertical desktop padding, smaller responsive padding inherited from stylesheet. Source attribution simplified. Generator changed so subsequent refreshes preserve the design.
- Verification: Monitor unit tests and idempotent patch against actual local files before writing. Browser visual validation remains necessary.
