"""BM25 and deterministic retrieval, with an import-safe CLI."""
from pathlib import Path
import json
import re
from query_router import route_query, lookup_reference


def tokenize(text):
    # Apply the same lexical representation to queries and documents.
    return re.findall(r"\b\w+\b", text.lower())


def load_corpus(corpus_path):
    records = json.loads(Path(corpus_path).read_text(encoding="utf-8"))
    if not records:
        raise ValueError("Empty corpus")
    return records


def build_index(records):
    # Preserve today's BM25 configuration for a comparable corrected baseline.
    from rank_bm25 import BM25Okapi
    return BM25Okapi([tokenize(r["article_number"] + " " + r["title"] + " " + r["text"]) for r in records])


def search(question, records, index, top_k=5):
    tokens = tokenize(question)
    if not tokens:
        return []
    scores = index.get_scores(tokens)
    ranked = sorted((i for i in range(len(scores)) if scores[i] > 0), key=lambda i: scores[i], reverse=True)
    return [{**records[i], "score": float(scores[i])} for i in ranked[:top_k]]


def retrieve(question, records, index, top_k=5):
    # Centralize routing for both CLI and future API.
    route, key = route_query(question)
    if route in {"empty", "clarify"}:
        return route, []
    if route == "reference":
        return route, lookup_reference(key, records)
    return route, search(question, records, index, top_k)


def main():
    root = Path(__file__).resolve().parent.parent
    records = load_corpus(root / "data/processed/ai_act_en_provisions.json")
    index = build_index(records)
    print("TECREG — BM25 Legal Search; indexed records:", len(records))
    while True:
        try:
            question = input("\nQuestion (exit to quit): ")
        except (EOFError, KeyboardInterrupt):
            break
        if question.strip().lower() in {"exit", "quit", "quite"}:
            break
        route, results = retrieve(question, records, index)
        print("Retrieval mode:", route)
        if route == "clarify":
            print("Please specify an article, for example Article 3.")
        elif route != "empty" and not results:
            print("No matching legal provisions found.")
        for rank, result in enumerate(results, start=1):
            print("\n" + "=" * 60, "\nRank:", rank)
            print("Provision:", result["provision_id"], "\nTitle:", result["title"])
            print("Score:", round(result["score"], 3) if "score" in result else "Not applicable — direct lookup")
            print(result["text"][:500])


if __name__ == "__main__":
    main()
