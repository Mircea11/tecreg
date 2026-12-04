"""Regression inventories for the three source documents inspected on 4 December."""
from pathlib import Path
from legal_parser import extract_articles, validate_articles


def main():
    source = Path(__file__).resolve().parent.parent / "data/active/legislation"
    cases = [
        ("REG-001_AI_Act_EN_consolidated_2026-07-27.html", 119),
        ("REG-001_AI_Act_FR_consolidated_2026-07-27.html", 119),
        ("REG-001_AI_Act_2024-1689_EN_OJ.html", 113),
    ]
    for filename, expected in cases:
        records = extract_articles(source / filename)
        assert len(records) == expected
        print(filename, validate_articles(records))
        print(next(r["title"] for r in records if r["article_id"] == "art_9"))


if __name__ == "__main__":
    main()
