"""Integrated checks against the generated EN/FR datasets."""
from pathlib import Path
from retrieval import load_corpus, build_index, retrieve

ROUTER_CASES = [
    ("Article 3", "reference", "art_3"),
    ("Article 14(4)", "reference", "art_14_4"),
    ("Article 4a", "reference", "art_4a"),
    ("Article 5(1b)", "reference", "art_5_1b"),
    ("Article 5(1 ter)", "reference", "art_5_1b"),
    ("Article 4 bis", "reference", "art_4a"),
    ("Article premier", "reference", "art_1"),
    ("Article 9999", "reference", "art_9999"),
    ("3", "clarify", None),
    ("", "empty", None),
    ("xyzabcdef", "topical", None),
]


def main():
    root = Path(__file__).resolve().parent.parent
    records = load_corpus(root / "data/processed/ai_act_en_provisions.json")
    french = load_corpus(root / "data/processed/ai_act_fr_provisions.json")
    index = build_index(records)
    for question, expected_route, key in ROUTER_CASES:
        route, results = retrieve(question, records, index)
        assert route == expected_route
        expected = key if key != "art_9999" else None
        assert [r["provision_id"] for r in results] == ([expected] if expected else [])
        print("PASS:", repr(question), route)
    en_ids = {r["legal_id"] for r in records}
    fr_ids = {r["legal_id"] for r in french}
    assert len(records) == len(french) == len(en_ids) == len(fr_ids) == 671
    assert en_ids == fr_ids
    print("All integrated retrieval tests passed; bilingual IDs:", len(en_ids), "/", len(fr_ids))


if __name__ == "__main__":
    main()
