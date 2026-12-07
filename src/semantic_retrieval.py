"""TECREG B003: local BGE-M3 + Qdrant, with an immutable PostgreSQL benchmark."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import math
import os
import statistics
import subprocess
import time
import uuid

import httpx
from sqlalchemy import create_engine, select
from experiment_store import record_run, runs
from evaluate_retrieval import QUESTIONS

# 01 — Fix the comparison corpus and use only existing local services.
ROOT = Path(__file__).resolve().parent.parent
CORPUS_PATH = ROOT / "data/processed/ai_act_en_provisions.json"
EMBED_URL = "http://127.0.0.1:8001"
# Connect to the dedicated TECREG vector database.
# Allow the endpoint to be configured externally.

QDRANT_URL = os.environ.get(
    "TECREG_QDRANT_URL",
    "http://127.0.0.1:16333"
)

MODEL = "tecreg-bge-m3"
DIMENSION = 1024
BATCH = 16
TOP_K = 5
RUN_ID = "B003"


def sha_file(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def sha_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def request(client, method, url, **kwargs):
    # Stop on service errors rather than silently dropping a record.
    response = client.request(method, url, **kwargs)
    if response.is_error:
        raise RuntimeError(f"{method} {url}: HTTP {response.status_code}: {response.text[:600]}")
    return response.json()


# 02 — Embed precisely the same article number, title and text used by BM25.
# Retain the full input: no silent truncation or arbitrary chunk splitting.
def embedding_text(record):
    return " ".join(record[k] for k in ("article_number", "title", "text"))


def token_count(client, text):
    data = request(client, "POST", EMBED_URL + "/tokenize", json={
        "model": MODEL, "prompt": text, "add_special_tokens": True})
    return int(data["count"])


def embed(client, texts):
    data = request(client, "POST", EMBED_URL + "/v1/embeddings",
                   json={"model": MODEL, "input": texts})
    items = sorted(data["data"], key=lambda item: item["index"])
    if data["model"] != MODEL or [i["index"] for i in items] != list(range(len(texts))):
        raise ValueError("Embedding response model or order mismatch")
    vectors = [item["embedding"] for item in items]
    for vector in vectors:
        if len(vector) != DIMENSION or not all(math.isfinite(x) for x in vector) or not any(vector):
            raise ValueError("Invalid embedding vector")
    return vectors


# 03 — Identify the local model files and the corpus. Never reuse an index
# for a different corpus or encoder configuration.
def model_identity(client):
    cards = request(client, "GET", EMBED_URL + "/v1/models")["data"]
    card = next(c for c in cards if c["id"] == MODEL)
    root = Path(card["root"])
    # This deployment uses the verified local PyTorch model directory.
    names = ["pytorch_model.bin", "config.json", "tokenizer.json",
             "tokenizer_config.json", "1_Pooling/config.json"]
    hashes = {name: sha_file(root / name) for name in names if (root / name).is_file()}
    if not {"pytorch_model.bin", "config.json", "tokenizer.json"} <= hashes.keys():
        raise ValueError("Cannot fingerprint the expected local BGE-M3 files")
    identity = {"model": MODEL, "files_sha256": hashes,
                "max_model_len": int(card["max_model_len"]), "dimension": DIMENSION,
                "input_format": "article_number + title + text (space separated)"}
    identity["fingerprint"] = sha_text(json.dumps(identity, sort_keys=True))
    return identity


def point_id(record):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, record["record_id"]))


def point_payload(record, corpus_hash, identity):
    return {"record_id": record["record_id"], "legal_id": record["legal_id"],
            "provision_id": record["provision_id"], "article_id": record["article_id"],
            "title": record["title"], "text": record["text"],
            "corpus_sha256": corpus_hash, "model_fingerprint": identity["fingerprint"],
            "embedding_text_sha256": sha_text(embedding_text(record))}


# 04 — Inspect existing points, then add only missing points to our own collection.
# Qdrant stores vectors; the original JSON corpus remains the evidence source.
def scroll_points(client, base):
    points, offset = [], None
    while True:
        body = {"limit": 100, "with_payload": True, "with_vector": False}
        if offset is not None:
            body["offset"] = offset
        page = request(client, "POST", base + "/points/scroll", json=body)["result"]
        points.extend(page["points"])
        offset = page.get("next_page_offset")
        if offset is None:
            return points


def index_corpus(client, records, digest, identity):
    name = f"tecreg_ai_act_en_bge_m3_{digest[:12]}_{identity['fingerprint'][:8]}"
    base = QDRANT_URL + "/collections/" + name
    response = client.get(base)
    if response.status_code == 404:
        request(client, "PUT", base, json={"vectors": {"size": DIMENSION, "distance": "Cosine"}})
    info = request(client, "GET", base)["result"]
    config = info["config"]["params"]["vectors"]
    if config.get("size") != DIMENSION or config.get("distance", "").lower() != "cosine":
        raise ValueError("Unexpected collection vector configuration")
    expected = {point_id(r): point_payload(r, digest, identity) for r in records}
    if len(expected) != len(records):
        raise ValueError("Duplicate point IDs")

    def verify_points():
        stored = {}
        for p in scroll_points(client, base):
            pid = str(p["id"])
            if pid in stored or pid not in expected or p["payload"] != expected[pid]:
                raise ValueError("Unexpected existing point; collection left unchanged")
            stored[pid] = p
        return stored

    existing = verify_points()
    missing = [r for r in records if point_id(r) not in existing]
    print("Collection:", name, "| existing:", len(existing), "| missing:", len(missing), flush=True)
    # Check every missing input against the real tokenizer before embedding.
    counts = []
    for record in missing:
        n = token_count(client, embedding_text(record))
        if not 0 < n <= identity["max_model_len"]:
            raise ValueError(f"Input too long: {record['provision_id']} ({n} tokens); no truncation")
        counts.append(n)
    if counts:
        print("Token preflight passed. Longest missing input:", max(counts), flush=True)
    for start in range(0, len(missing), BATCH):
        batch = missing[start:start + BATCH]
        vectors = embed(client, [embedding_text(r) for r in batch])
        points = [{"id": point_id(r), "vector": v, "payload": expected[point_id(r)]}
                  for r, v in zip(batch, vectors)]
        request(client, "PUT", base + "/points?wait=true", json={"points": points})
        print(f"Indexed {len(existing) + start + len(batch)}/{len(records)}", flush=True)
    if set(verify_points()) != set(expected):
        raise ValueError("Incomplete collection")
    count = request(client, "POST", base + "/points/count", json={"exact": True})["result"]["count"]
    if count != len(records):
        raise ValueError("Qdrant count mismatch")
    print("Verified Qdrant points:", count, flush=True)
    return name


# 05 — Semantic retrieval is a reusable function for the subsequent RRF layer.
# Exact cosine search is inexpensive for 671 records and avoids ANN variation.
def semantic_search(client, question, collection, records_by_id, top_k=5):
    if not question.strip():
        return []
    vector = embed(client, [question])[0]
    data = request(client, "POST", f"{QDRANT_URL}/collections/{collection}/points/query", json={
        "query": vector, "limit": top_k, "with_payload": True, "with_vector": False,
        "params": {"exact": True}})
    found = []
    for point in data["result"]["points"]:
        record = records_by_id[point["payload"]["record_id"]]
        if str(point["id"]) != point_id(record):
            raise ValueError("Point identity mismatch")
        found.append({**record, "score": float(point["score"])})
    return found


# 06 — Evaluate the identical six questions at article level, recording the
# actual ranked provisions, cosine scores and measured query latency.
def evaluate(client, collection, records):
    by_id = {r["record_id"]: r for r in records}
    rows = []
    for n, (question, expected) in enumerate(QUESTIONS, 1):
        start = time.perf_counter()
        found = semantic_search(client, question, collection, by_id, TOP_K)
        elapsed = (time.perf_counter() - start) * 1000
        rank = next((i for i, r in enumerate(found, 1) if r["article_id"] == expected), None)
        row = {"question_id": f"Q{n:02d}", "question": question, "expected": expected,
               "rank": rank, "retrieved": [r["provision_id"] for r in found],
               "scores": [r["score"] for r in found], "latency_ms": round(elapsed, 2)}
        rows.append(row)
        print(row["question_id"], "expected:", expected, "rank:", rank,
              "retrieved:", row["retrieved"], f"{elapsed:.1f} ms", flush=True)
    n = len(rows)
    metrics = {"questions": n, "hit_at_1": sum(r["rank"] == 1 for r in rows) / n,
               "hit_at_5": sum(r["rank"] is not None for r in rows) / n,
               "mrr_at_5": sum(1 / r["rank"] if r["rank"] else 0 for r in rows) / n,
               "median_latency_ms": round(statistics.median(r["latency_ms"] for r in rows), 2)}
    return rows, metrics


# 07 — Preserve B003 as an immutable result. A failed database import can be
# retried using the saved JSON, without rerunning the six measured queries.
def main():
    digest = sha_file(CORPUS_PATH)
    records = json.loads(CORPUS_PATH.read_text(encoding="utf-8"))
    if len(records) != 671 or not digest.startswith("8431f35e41e1"):
        raise ValueError("Corpus differs from verified B002 baseline")
    corpus_info = {"corpus_id": digest, "sha256": digest, "record_count": len(records),
                   "manifest": {"document_id": "02024R1689-20260727", "language": "en",
                                "hash_verified": True,
                                "source_sha256": sorted({r["source_sha256"] for r in records})}}
    engine = create_engine(os.environ["TECREG_DATABASE_URL"], pool_pre_ping=True)
    report_path = ROOT / f"data/processed/evaluation/semantic_{RUN_ID}_671_{digest[:12]}.json"
    try:
        with engine.connect() as conn:
            prior = conn.execute(select(runs).where(runs.c.run_id == RUN_ID)).mappings().first()
            if prior:
                if prior["corpus_id"] != digest or prior["method"] != "BGE-M3 semantic":
                    raise ValueError("Existing run ID belongs to another experiment")
                print(RUN_ID, "already registered:", prior["metrics"])
                return
        if report_path.exists():
            report = json.loads(report_path.read_text(encoding="utf-8"))
            if report["corpus_sha256"] != digest or report["run"]["run_id"] != RUN_ID or report["run"]["method"] != "BGE-M3 semantic":
                raise ValueError("Saved report does not match B003")
        else:
            with httpx.Client(timeout=180, trust_env=False) as client:
                identity = model_identity(client)
                collection = index_corpus(client, records, digest, identity)
                rows, metrics = evaluate(client, collection, records)
            configuration = {"experiment_date": datetime.now(timezone.utc).isoformat(),
                             "git_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
                             "script_sha256": sha_file(__file__), "model_identity": identity,
                             "collection": collection, "distance": "cosine", "exact_search": True,
                             "top_k": TOP_K, "relevance_level": "article", "batch_size": BATCH,
                             "benchmark_type": "development", "latency_recorded": True,
                             "source_report": str(report_path.relative_to(ROOT))}
            run_info = {"run_id": RUN_ID, "corpus_id": digest, "method": "BGE-M3 semantic",
                        "configuration": configuration, "metrics": metrics}
            report = {"corpus_sha256": digest, "run": run_info, "results": rows}
            report_path.parent.mkdir(parents=True, exist_ok=True)
            # Never overwrite a historical experiment file.
            with report_path.open("x", encoding="utf-8") as f:
                json.dump(report, f, ensure_ascii=False, indent=2, allow_nan=False)
        record_run(engine, corpus_info, report["run"], report["results"])
        print(RUN_ID, "registered:", report["run"]["metrics"])
        print("Results:", report_path)
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
