"""TECREG B004: fuse lexical and semantic rankings; preserve measured evidence."""
from pathlib import Path
from datetime import datetime, timezone
import json
import os
import statistics
import subprocess
import sys
import time

# 01 — Fix the first hybrid experiment parameters before evaluating it.
# Retrieve 20 candidates per method, fuse with equal weights, return five.
ROOT = Path(__file__).resolve().parent.parent
RUN_ID = "B004"
CANDIDATES = 20
TOP_K = 5
RRF_K = 60


# 02 — Fuse rankings by stable record ID, not by comparing raw scores.
# A record contributes 1/(k + rank) for each ranking in which it appears.
# Preserve both original ranks and scores for inspection in the Lab.
def fuse_rankings(lexical, semantic, top_k=TOP_K, k=RRF_K):
    if k <= 0 or top_k <= 0:
        raise ValueError("Positive fusion parameters required")
    merged = {}
    for method, ranking in (("bm25", lexical), ("semantic", semantic)):
        seen = set()
        for rank, record in enumerate(ranking, start=1):
            key = record["record_id"]
            if key in seen:
                raise ValueError(f"Duplicate candidate: {key}")
            seen.add(key)
            item = merged.setdefault(key, {
                **record, "score": 0.0,
                "bm25_rank": None, "semantic_rank": None,
                "bm25_score": None, "semantic_score": None,
            })
            item["score"] += 1 / (k + rank)
            item[f"{method}_rank"] = rank
            item[f"{method}_score"] = float(record["score"])
    # Stable record ID breaks equal-score ties reproducibly.
    return sorted(merged.values(), key=lambda r: (-r["score"], r["record_id"]))[:top_k]


# 03 — Keep a single reusable hybrid search function.
# Execute the two independent searches sequentially for this baseline.
def hybrid_search(client, question, records, index, collection, records_by_id,
                  top_k=TOP_K, candidates=CANDIDATES, k=RRF_K):
    from retrieval import search
    from semantic_retrieval import semantic_search
    lexical = search(question, records, index, top_k=candidates)
    semantic = semantic_search(client, question, collection, records_by_id, top_k=candidates)
    return fuse_rankings(lexical, semantic, top_k, k)


# 04 — Repeat the six development questions and preserve candidate evidence.
def evaluate(client, collection, records, index):
    from evaluate_retrieval import QUESTIONS
    by_id = {r["record_id"]: r for r in records}
    rows = []
    for n, (question, expected) in enumerate(QUESTIONS, 1):
        start = time.perf_counter()
        found = hybrid_search(client, question, records, index, collection, by_id)
        elapsed = (time.perf_counter() - start) * 1000
        rank = next((i for i, r in enumerate(found, 1) if r["article_id"] == expected), None)
        row = {"question_id": f"Q{n:02d}", "question": question, "expected": expected,
               "rank": rank, "retrieved": [r["provision_id"] for r in found],
               "scores": [r["score"] for r in found], "latency_ms": round(elapsed, 2),
               "fusion_details": [{key: r[key] for key in (
                   "record_id", "provision_id", "score", "bm25_rank", "semantic_rank",
                   "bm25_score", "semantic_score")} for r in found]}
        rows.append(row)
        print(row["question_id"], "expected:", expected, "rank:", rank,
              "retrieved:", row["retrieved"], f"{elapsed:.1f} ms", flush=True)
    n = len(rows)
    metrics = {"questions": n, "hit_at_1": sum(r["rank"] == 1 for r in rows) / n,
               "hit_at_5": sum(r["rank"] is not None for r in rows) / n,
               "mrr_at_5": sum(1 / r["rank"] if r["rank"] else 0 for r in rows) / n,
               "median_latency_ms": round(statistics.median(r["latency_ms"] for r in rows), 2)}
    return rows, metrics


# 05 — Read B003's recorded corpus and model identities. No new vectors are
# generated for documents and no Qdrant collection is created or modified.
def main():
    import httpx
    from sqlalchemy import create_engine, select
    from experiment_store import corpus, runs, record_run
    import semantic_retrieval as sem
    from retrieval import build_index

    sem.QDRANT_URL = os.getenv("TECREG_QDRANT_URL", "http://127.0.0.1:16333")
    database_url = os.getenv("TECREG_DATABASE_URL")
    if not database_url:
        raise RuntimeError("Load .env.tecreg in this terminal before running.")
    digest = sem.sha_file(sem.CORPUS_PATH)
    records = json.loads(sem.CORPUS_PATH.read_text(encoding="utf-8"))
    if len(records) != 671 or not digest.startswith("8431f35e41e1"):
        raise ValueError("Corpus differs from B002/B003")
    engine = create_engine(database_url, pool_pre_ping=True)
    report_path = ROOT / f"data/processed/evaluation/hybrid_{RUN_ID}_671_{digest[:12]}.json"
    try:
        with engine.connect() as conn:
            baseline = dict(conn.execute(select(runs).where(runs.c.run_id == "B003")).mappings().one())
            corpus_info = dict(conn.execute(select(corpus).where(corpus.c.corpus_id == digest)).mappings().one())
            prior = conn.execute(select(runs).where(runs.c.run_id == RUN_ID)).mappings().first()
            if prior:
                if prior["corpus_id"] != digest or prior["method"] != "Hybrid RRF":
                    raise ValueError("Existing run ID belongs to another experiment")
                print(RUN_ID, "already registered:", prior["metrics"])
                return
        if baseline["corpus_id"] != digest or baseline["method"] != "BGE-M3 semantic":
            raise ValueError("B003 corpus/method mismatch")
        config = baseline["configuration"]
        collection = config["collection"]
        # If interrupted after saving the report, import it without a new measurement.
        if report_path.exists():
            report = json.loads(report_path.read_text(encoding="utf-8"))
            if (report["corpus_sha256"] != digest or report["run"]["run_id"] != RUN_ID
                    or report["run"]["method"] != "Hybrid RRF"
                    or report["run"]["configuration"]["collection"] != collection
                    or report["run"]["configuration"]["rrf_k"] != RRF_K
                    or report["run"]["configuration"]["candidates_per_method"] != CANDIDATES):
                raise ValueError("Saved report does not match B004")
        else:
            with httpx.Client(timeout=180, trust_env=False) as client:
                identity = sem.model_identity(client)
                if identity != config["model_identity"]:
                    raise ValueError("Encoder identity differs from B003")
                base = sem.QDRANT_URL + "/collections/" + collection
                info = sem.request(client, "GET", base)["result"]["config"]["params"]["vectors"]
                if info.get("size") != sem.DIMENSION or info.get("distance", "").lower() != "cosine":
                    raise ValueError("Vector configuration differs from B003")
                expected = {sem.point_id(r): sem.point_payload(r, digest, identity) for r in records}
                points = sem.scroll_points(client, base)
                actual = {str(p["id"]): p["payload"] for p in points}
                if len(points) != len(records) or actual != expected:
                    raise ValueError("Vector collection payload/identity mismatch")
                print("Verified existing collection:", collection, "| points:", len(points), flush=True)
                index = build_index(records)
                rows, metrics = evaluate(client, collection, records, index)
            configuration = {"experiment_date": datetime.now(timezone.utc).isoformat(),
                             "git_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
                             "script_sha256": sem.sha_file(__file__),
                             "semantic_script_sha256": sem.sha_file(sem.__file__),
                             "retrieval_script_sha256": sem.sha_file(ROOT / "src/retrieval.py"),
                             "baseline_run": "B003", "collection": collection, "model_identity": identity,
                             "distance": "cosine", "exact_search": True,
                             "rrf_k": RRF_K, "candidates_per_method": CANDIDATES,
                             "top_k": TOP_K, "weights": [1, 1], "execution": "sequential",
                             "relevance_level": "article", "benchmark_type": "development",
                             "source_report": str(report_path.relative_to(ROOT))}
            report = {"corpus_sha256": digest, "run": {"run_id": RUN_ID, "corpus_id": digest,
                      "method": "Hybrid RRF", "configuration": configuration, "metrics": metrics}, "results": rows}
            report_path.parent.mkdir(parents=True, exist_ok=True)
            with report_path.open("x", encoding="utf-8") as file:
                json.dump(report, file, ensure_ascii=False, indent=2, allow_nan=False)
        record_run(engine, corpus_info, report["run"], report["results"])
        print(RUN_ID, "registered:", report["run"]["metrics"])
        print("Results:", report_path)
    finally:
        engine.dispose()


# 06 — Verify the mathematical operation independently of the live services.
def self_test():
    def record(key, score):
        return {"record_id": key, "score": score}
    lexical = [record("A", 20), record("B", 15), record("C", 10)]
    semantic = [record("B", .9), record("D", .8), record("A", .7)]
    result = fuse_rankings(lexical, semantic)
    assert [r["record_id"] for r in result] == ["B", "A", "D", "C"]
    assert abs(result[0]["score"] - (1/62 + 1/61)) < 1e-12
    assert result[0]["bm25_rank"] == 2 and result[0]["semantic_rank"] == 1
    assert fuse_rankings([], []) == []
    assert len(fuse_rankings(lexical, [], top_k=1)) == 1
    try:
        fuse_rankings([lexical[0], lexical[0]], [])
    except ValueError:
        pass
    else:
        raise AssertionError("Duplicate ranking candidate accepted")
    print("Fusion self-test: PASSED (ranking, formula, evidence, empty input, limit, duplicate rejection)")


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        self_test()
    else:
        main()
