"""Repeat the six development questions, preserving each corpus version."""
from pathlib import Path
import hashlib
import json
from retrieval import load_corpus, build_index, search

QUESTIONS = [
    ("What are the requirements for a risk management system?", "art_9"),
    ("Which AI practices are prohibited?", "art_5"),
    ("What are the human oversight requirements?", "art_14"),
    ("What are the transparency obligations for deepfakes?", "art_50"),
    ("When does the AI Act apply?", "art_113"),
    ("Can a person intervene and stop an automated system?", "art_14"),
]


def main():
    root = Path(__file__).resolve().parent.parent
    path = root / "data/processed/ai_act_en_provisions.json"
    records = load_corpus(path)
    index = build_index(records)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    rows = []
    for n, (question, expected) in enumerate(QUESTIONS, 1):
        results = search(question, records, index, 5)
        rank = next((i for i, r in enumerate(results, 1) if r["article_id"] == expected), None)
        rows.append(dict(question_id=f"Q{n:02d}", question=question, expected=expected, rank=rank,
                         retrieved=[r["provision_id"] for r in results]))
    metrics = {"questions": len(rows), "hit_at_1": sum(r["rank"] == 1 for r in rows) / len(rows),
               "hit_at_5": sum(r["rank"] is not None for r in rows) / len(rows),
               "mrr_at_5": sum(1 / r["rank"] if r["rank"] else 0 for r in rows) / len(rows)}
    assert not search("xyzabcdef", records, index)
    output = root / f"data/processed/evaluation/bm25_{len(records)}_{digest[:12]}.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    payload = dict(method="BM25", corpus_size=len(records), corpus_sha256=digest, metrics=metrics, results=rows)
    if not output.exists():
        output.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    elif json.loads(output.read_text(encoding="utf-8")) != payload:
        raise ValueError(f"Existing baseline differs: {output}")
    print(metrics, "\nNegative test passed.\nResults:", output)


if __name__ == "__main__":
    main()
