# %%
# Exploration entry point: use the reusable parser, retaining the local lab backup.
from pathlib import Path
from legal_parser import extract_articles, validate_articles
import json

# %%
root = Path(__file__).resolve().parent.parent if "__file__" in globals() else Path.cwd()
source = root / "data/active/legislation/REG-001_AI_Act_EN_consolidated_2026-07-27.html"
records = extract_articles(source)
print(validate_articles(records))

# %%
# Explore the complete Article 9 record.
print(next(r for r in records if r["article_id"] == "art_9"))

# %%
# Save the article-level dataset separately from the provision corpus.
output = root / "data/processed/ai_act_en_articles.json"
output.parent.mkdir(parents=True, exist_ok=True)
output.write_text(json.dumps(records, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print("JSON file created:", output)
