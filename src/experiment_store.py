"""TECREG experiment store: three PostgreSQL tables, immutable run imports."""
import argparse
import hashlib
import json
import os
from pathlib import Path

from sqlalchemy import (Column, DateTime, ForeignKey, Integer, MetaData,
                        String, Table, Text, create_engine, func, inspect, select, text)
from sqlalchemy.dialects.postgresql import JSONB, insert

# 01 — Declare the relational schema. JSONB holds flexible experimental metadata.
ROOT = Path(__file__).resolve().parent.parent
metadata = MetaData()
corpus = Table(
    "corpus", metadata,
    Column("corpus_id", String, primary_key=True),
    Column("sha256", String(64)),
    Column("record_count", Integer, nullable=False),
    Column("manifest", JSONB, nullable=False),
)
runs = Table(
    "runs", metadata,
    Column("run_id", String, primary_key=True),
    Column("corpus_id", ForeignKey("corpus.corpus_id"), nullable=False),
    Column("method", String, nullable=False),
    Column("configuration", JSONB, nullable=False),
    Column("metrics", JSONB, nullable=False),
    Column("recorded_at", DateTime(timezone=True), server_default=func.now(), nullable=False),
)
results = Table(
    "results", metadata,
    Column("run_id", ForeignKey("runs.run_id"), primary_key=True),
    Column("question_id", String, primary_key=True),
    Column("question", Text),
    Column("expected", String),
    Column("rank", Integer),
    Column("evidence", JSONB, nullable=False),
    Column("reviews", JSONB, nullable=False, server_default="[]"),
    # H051-02: machine-observed diagnostic reasons, separate from human reviews.
    # NULL means the original run did not record reasons; [] means the new
    # diagnostic collector found no recorded issue. Never backfill guesses.
    Column("error_reason", JSONB, nullable=True),
)


# 02 — Read existing evidence. Do not silently substitute a different benchmark.
def read_json(path):
    return path, json.loads(path.read_text(encoding="utf-8"))


# 03 — Insert only missing rows. An existing ID must match its original evidence.
# This makes re-imports safe without overwriting earlier experimental results.
def save_once(conn, table, values):
    keys = [col.name for col in table.primary_key.columns]
    conn.execute(insert(table).values(**values).on_conflict_do_nothing(index_elements=keys))
    statement = select(table).where(*(table.c[key] == values[key] for key in keys))
    stored = conn.execute(statement).mappings().one()
    if any(stored[key] != value for key, value in values.items()):
        raise ValueError(f"Existing {table.name} record differs: {[values[key] for key in keys]}")


# 03b — Add a nullable JSONB column to the existing PostgreSQL table.
# SQLAlchemy create_all() creates absent tables, but does NOT migrate existing
# tables. Inspect first to avoid taking an unnecessary DDL lock every run.
# DDL = Data Definition Language; IF NOT EXISTS makes this migration repeatable.
# The caller owns the transaction; existing rows, keys and reviews are unchanged.
def ensure_error_reason_column(conn):
    columns = {c["name"]: c for c in inspect(conn).get_columns("results")}
    if "error_reason" not in columns:
        conn.execute(text("ALTER TABLE results ADD COLUMN IF NOT EXISTS error_reason JSONB"))
        columns = {c["name"]: c for c in inspect(conn).get_columns("results")}
    column = columns.get("error_reason")
    if not column or not isinstance(column["type"], JSONB) or not column["nullable"]:
        raise ValueError("results.error_reason must be nullable JSONB; inspect schema before continuing")


def result_values(run_id, row):
    # Preserve the old row mapping exactly; add diagnostics only when captured.
    # This permits immutable re-import of B001–B008 and H051-01 after migration.
    values = {"run_id": run_id, "question_id": row["question_id"],
              "question": row.get("question"), "expected": row.get("expected"),
              "rank": row.get("rank"), "evidence": row}
    if "error_reason" in row:
        reasons = row["error_reason"]
        if not isinstance(reasons, list) or not all(isinstance(r, dict) for r in reasons):
            raise ValueError("Captured error_reason must be a list of diagnostic objects")
        values["error_reason"] = reasons
    return values


# 04 — Register a corpus and its run/results in a single transaction.
# Future semantic and hybrid evaluations can reuse this entry point.
def record_run(engine, corpus_info, run_info, rows):
    if run_info["corpus_id"] != corpus_info["corpus_id"]:
        raise ValueError("Run/corpus mismatch")
    if len(rows) != run_info["metrics"]["questions"]:
        raise ValueError("Question count mismatch")
    if len({row["question_id"] for row in rows}) != len(rows):
        raise ValueError("Duplicate question IDs")
    with engine.begin() as conn:
        ensure_error_reason_column(conn)
        save_once(conn, corpus, corpus_info)
        save_once(conn, runs, run_info)
        for row in rows:
            save_once(conn, results, result_values(run_info["run_id"], row))


# 05 — Import the two measured BM25 baselines from Friday, 4 December.
# The initial corpus has no verified hash. Never invent one.
def import_baselines(engine):
    current_path = ROOT / "data/processed/ai_act_en_provisions.json"
    current_sha = hashlib.sha256(current_path.read_bytes()).hexdigest()
    current_records = json.loads(current_path.read_text(encoding="utf-8"))
    if len(current_records) != 671 or not current_sha.startswith("8431f35e41e1"):
        raise ValueError("Current corpus differs from verified Friday B002 checkpoint")
    baseline_paths = [
        ("B001", ROOT / "tests/evaluation/bm25_baseline.json", 675, None, None),
        ("B002", ROOT / "data/processed/evaluation/bm25_671_8431f35e41e1.json", 671,
         current_sha, "722b7f8c5a8b1f1ca13f0e9a2668b4ed96465034"),
    ]
    for run_id, path, count, digest, commit in baseline_paths:
        path, report = read_json(path)
        if report["corpus_size"] != count or report["method"] != "BM25":
            raise ValueError(f"Unexpected benchmark: {path}")
        if digest and report.get("corpus_sha256") != digest:
            raise ValueError("B002 report/corpus hash mismatch")
        corpus_id = digest or "historical-en-675-20261204"
        manifest = {"document_id": "02024R1689-20260727", "language": "en",
                    "hash_verified": digest is not None}
        if digest:
            manifest["source_sha256"] = sorted({r["source_sha256"] for r in current_records})
        record_run(engine, {
            "corpus_id": corpus_id, "sha256": digest,
            "record_count": count, "manifest": manifest,
        }, {
            "run_id": run_id, "corpus_id": corpus_id, "method": "BM25",
            "configuration": {"experiment_date": "2026-12-04", "git_commit": commit,
                              "top_k": 5, "relevance_level": "article",
                              "source_report": str(path.relative_to(ROOT)),
                              "report_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                              "benchmark_type": "development", "latency_recorded": False},
            "metrics": report["metrics"],
        }, report["results"])
        print(run_id, "registered:", report["metrics"])


# 06 — Create missing tables, import evidence, and display the stored runs.
def self_test():
    # These pure tests exercise the mapping without a live database or secrets.
    # The migration itself is verified against the real PostgreSQL server on Z4.
    old = {"question_id": "Q1", "rank": 1}
    new = {**old, "error_reason": [{"stage": "generation", "code": "invalid_json"}]}
    assert "error_reason" not in result_values("old", old)
    assert result_values("new", new)["error_reason"] == new["error_reason"]
    assert result_values("new", {**old, "error_reason": []})["error_reason"] == []
    assert isinstance(results.c.error_reason.type, JSONB) and results.c.error_reason.nullable
    # Verify both first application and repeat migration with a mocked connection.
    from unittest.mock import Mock, patch
    col = {"name": "error_reason", "type": JSONB(), "nullable": True}
    conn = Mock()
    with patch(__name__ + ".inspect") as inspection:
        inspection.return_value.get_columns.side_effect = [[], [col], [col]]
        ensure_error_reason_column(conn)
        ensure_error_reason_column(conn)
        assert conn.execute.call_count == 1
    print("Experiment diagnostics schema/mapping self-test: PASSED (mocked migration; no live DB)")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--migrate-diagnostics", action="store_true", help="Add nullable error_reason JSONB only; no benchmark imports")
    parser.add_argument("--self-test", action="store_true", help="Run deterministic mapping/migration tests")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    engine = create_engine(os.environ["TECREG_DATABASE_URL"], pool_pre_ping=True)
    try:
        if args.migrate_diagnostics:
            with engine.begin() as conn:
                ensure_error_reason_column(conn)
            print("PostgreSQL verified: results.error_reason nullable JSONB; historical rows unchanged")
            return
        metadata.create_all(engine)
        import_baselines(engine)
        with engine.connect() as conn:
            for table in (corpus, runs, results):
                count = conn.scalar(select(func.count()).select_from(table))
                print(f"{table.name}: {count} rows")
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
