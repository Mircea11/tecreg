# Assess C05.4 — description intake

This is a local CLI checkpoint before the browser interface. It uses the existing Qwen3.5 endpoint on port 8081, not the Ask generation pathway. No corpus, Ask API or benchmark database changes. The model proposes structured values with verbatim source quotes; quote matching is not semantic verification. Legal judgments are not inferred by the model. The user manually confirms or supplies values; omitted values remain unknown. No website fetching, independent evidence verification, legal sign-off or persistence beyond local JSON yet.

From the repository root:

```bash
mkdir -p data/processed/assess
python src/assessment_intake.py propose docs/assess_tecreg_description.txt --out data/processed/assess/tecreg_intake_01.json
```

Inspect proposals. Edit only the `review` object, set `acknowledged` true after review, and populate `facts` and `context` with confirmed values (not automatic copies). For example, `{"acknowledged": true, "facts": {"intended_purpose": "confirmed description"}, "context": {}}`. Missing values remain unknown. The source description hash protects against accidental edits, not malicious tampering.

```bash
python src/assessment_intake.py report data/processed/assess/tecreg_intake_01.json --as-of 2026-12-08 --out data/processed/assess/tecreg_report_01.json
```

Second example: `docs/assess_calorvia_description.txt` (fictional training project). Review these descriptions for factual accuracy before using them publicly. Both intentionally omit unknown operational roles and facts. Reports are preliminary and use the existing incomplete legal snapshot/rule mapping. No automatic evidence grading; unknowns remain grey. The next checkpoint is the minimal FastAPI and HTML interface, including user confirmation and targeted questions based on the engine's missing facts. No autonomous classification or external web request is introduced here.
