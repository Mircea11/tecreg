"""B006: rank operative evidence and interpretative context independently."""
from datetime import datetime, timezone
from pathlib import Path
import json
import os
import statistics
import subprocess
import sys
import time

RUN = 'B006'
METHOD = 'Hybrid RRF separated legal roles'
TOP_K = 5
CONTEXT_K = 3
CANDIDATES = 20
RRF_K = 60


# 01 — Partition the corpus according to its legal role, not query keywords.
def partition(records):
    groups = {'operative': [], 'interpretative': []}
    for record in records:
        role = record['legal_role']
        expected = 'interpretative' if record['level'] == 'recital' else 'operative'
        if role != expected or record['level'] not in {'article', 'paragraph', 'annex', 'recital'}:
            raise ValueError(f"Invalid legal role: {record['record_id']}")
        groups[role].append(record)
    if len({r['record_id'] for r in records}) != len(records):
        raise ValueError('Duplicate record IDs')
    return groups


# 02 — Apply the same lexical scoring to the complete corpus, but select
# candidates independently for each role. No new lexical weighting is introduced.
def lexical_candidates(question, records, index, search):
    ranked = search(question, records, index, top_k=len(records))
    groups = partition(ranked)
    return {role: items[:CANDIDATES] for role, items in groups.items()}


# 03 — Ask Qdrant for exact cosine rankings restricted to the appropriate IDs.
# Generate the question vector once; reuse it for both queries.
def vector_candidates(client, question_vector, collection, groups, sem):
    output = {}
    for role, records in groups.items():
        by_point = {sem.point_id(r): r for r in records}
        if not by_point:
            output[role] = []
            continue
        body = {'query': question_vector, 'limit': CANDIDATES,
                'filter': {'must': [{'has_id': list(by_point)}]},
                'params': {'exact': True}, 'with_payload': True, 'with_vector': False}
        data = sem.request(client, 'POST',
                           f'{sem.QDRANT_URL}/collections/{collection}/points/query', json=body)
        candidates = []
        for p in data['result']['points']:
            record = by_point[str(p['id'])]
            if p['payload']['record_id'] != record['record_id']:
                raise ValueError('Retrieved point identity mismatch')
            candidates.append({**record, 'score': float(p['score'])})
        output[role] = candidates
    return output


# 04 — Fuse lexical and vector rankings separately. Recitals cannot displace
# a binding provision in the operative result list. Context remains available.
def role_aware_search(client, question, records, index, collection, groups=None):
    import semantic_retrieval as sem
    from retrieval import search
    from hybrid_retrieval import fuse_rankings
    if not question.strip():
        return {'operative': [], 'interpretative': []}
    groups = partition(records) if groups is None else groups
    lexical = lexical_candidates(question, records, index, search)
    vector = sem.embed(client, [question])[0]
    semantic = vector_candidates(client, vector, collection, groups, sem)
    return {role: fuse_rankings(lexical[role], semantic[role],
                               top_k=TOP_K if role == 'operative' else CONTEXT_K,
                               k=RRF_K)
            for role in groups}


# 05 — Measure the same six development questions on operative evidence.
# Record contextual passages separately, with full IDs to distinguish recitals
# of the original regulation from recitals of the amending regulation.
def evaluate(client, collection, records, index):
    from evaluate_retrieval import QUESTIONS
    groups = partition(records)
    rows = []
    for n, (question, expected) in enumerate(QUESTIONS, 1):
        start = time.perf_counter()
        found = role_aware_search(client, question, records, index, collection, groups)
        elapsed = round((time.perf_counter() - start) * 1000, 2)
        operative = found['operative']
        rank = next((i for i, r in enumerate(operative, 1) if r['article_id'] == expected), None)
        def evidence(items):
            return [{k: r[k] for k in ('record_id', 'legal_id', 'provision_id', 'legal_role',
                                       'score', 'bm25_rank', 'semantic_rank', 'bm25_score',
                                       'semantic_score')} for r in items]
        row = {'question_id': f'Q{n:02d}', 'question': question, 'expected': expected,
               'rank': rank, 'retrieved': [r['provision_id'] for r in operative],
               'scores': [r['score'] for r in operative], 'latency_ms': elapsed,
               'operative_evidence': evidence(operative),
               'interpretative_context': evidence(found['interpretative'])}
        rows.append(row)
        print(row['question_id'], 'expected:', expected, 'rank:', rank,
              'operative:', row['retrieved'], 'context:',
              [r['legal_id'] for r in found['interpretative']], f'{elapsed:.1f} ms', flush=True)
    n = len(rows)
    metrics = {'questions': n, 'hit_at_1': sum(r['rank'] == 1 for r in rows) / n,
               'hit_at_5': sum(r['rank'] is not None for r in rows) / n,
               'mrr_at_5': sum(1 / r['rank'] if r['rank'] else 0 for r in rows) / n,
               'median_latency_ms': round(statistics.median(r['latency_ms'] for r in rows), 2)}
    return rows, metrics


# 06 — Verify C003 and B005 before running. Never create or modify a vector
# collection; preserve the B006 report before importing the database transaction.
def main():
    import httpx
    from sqlalchemy import create_engine, select
    from experiment_store import corpus, runs, record_run
    import semantic_retrieval as sem
    import extended_retrieval as ext
    from retrieval import build_index
    digest = sem.sha_file(ext.PATH)
    if digest != ext.DIGEST:
        raise ValueError('Corpus differs from verified B005')
    records = json.loads(ext.PATH.read_text(encoding='utf-8'))
    groups = partition(records)
    if {k: len(v) for k, v in groups.items()} != {'operative': 685, 'interpretative': 227}:
        raise ValueError('Unexpected legal role inventory')
    ext.check_sources(records)
    database_url = os.getenv('TECREG_DATABASE_URL')
    if not database_url:
        raise RuntimeError('Load .env.tecreg in this terminal before running')
    engine = create_engine(database_url, pool_pre_ping=True)
    report_path = sem.ROOT / f'data/processed/evaluation/role_aware_{RUN}_912_{digest[:12]}.json'
    try:
        with engine.connect() as conn:
            previous = dict(conn.execute(select(runs).where(runs.c.run_id == 'B005')).mappings().one())
            corpus_info = dict(conn.execute(select(corpus).where(corpus.c.corpus_id == digest)).mappings().one())
            prior = conn.execute(select(runs).where(runs.c.run_id == RUN)).mappings().first()
            if prior:
                if prior['corpus_id'] != digest or prior['method'] != METHOD:
                    raise ValueError('Run ID conflict')
                print(RUN, 'already registered:', prior['metrics']); return
        if previous['corpus_id'] != digest or previous['method'] != ext.METHOD:
            raise ValueError('B005 corpus/method mismatch')
        config = previous['configuration']
        collection = config['collection']
        if report_path.exists():
            report = json.loads(report_path.read_text(encoding='utf-8'))
            if (report['corpus_sha256'] != digest or report['run']['run_id'] != RUN
                    or report['run']['method'] != METHOD or report['run']['configuration']['collection'] != collection):
                raise ValueError('Saved report mismatch')
        else:
            with httpx.Client(timeout=180, trust_env=False) as client:
                identity = sem.model_identity(client)
                if identity != config['model_identity']:
                    raise ValueError('Encoder differs from B005')
                base = f'{sem.QDRANT_URL}/collections/{collection}'
                info = sem.request(client, 'GET', base)['result']['config']['params']['vectors']
                if info.get('size') != sem.DIMENSION or info.get('distance', '').lower() != 'cosine':
                    raise ValueError('Vector configuration mismatch')
                points = sem.scroll_points(client, base)
                expected = {sem.point_id(r): sem.point_payload(r, digest, identity) for r in records}
                if len(points) != len(records) or {str(p['id']): p['payload'] for p in points} != expected:
                    raise ValueError('Collection does not match B005')
                print('Verified existing collection:', collection, '| points:', len(points), flush=True)
                rows, metrics = evaluate(client, collection, records, build_index(records))
            configuration = {'experiment_date': datetime.now(timezone.utc).isoformat(),
                             'git_commit': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=sem.ROOT, text=True).strip(),
                             'script_sha256': sem.sha_file(__file__),
                             'semantic_script_sha256': sem.sha_file(sem.__file__),
                             'hybrid_script_sha256': sem.sha_file(sem.ROOT / 'src/hybrid_retrieval.py'),
                             'retrieval_script_sha256': sem.sha_file(sem.ROOT / 'src/retrieval.py'),
                             'collection': collection, 'model_identity': identity, 'baseline_run': 'B005',
                             'candidates_per_method_per_role': CANDIDATES, 'rrf_k': RRF_K, 'weights': [1, 1],
                             'top_k': TOP_K, 'context_k': CONTEXT_K, 'exact_search': True,
                             'lexical_idf_scope': 'complete corpus', 'relevance_level': 'article',
                             'benchmark_type': 'development', 'source_report': str(report_path.relative_to(sem.ROOT))}
            report = {'corpus_sha256': digest, 'run': {'run_id': RUN, 'corpus_id': digest,
                      'method': METHOD, 'configuration': configuration, 'metrics': metrics}, 'results': rows}
            report_path.parent.mkdir(parents=True, exist_ok=True)
            with report_path.open('x', encoding='utf-8') as f:
                json.dump(report, f, ensure_ascii=False, indent=2, allow_nan=False)
        record_run(engine, corpus_info, report['run'], report['results'])
        print(RUN, 'registered:', report['run']['metrics']); print('Results:', report_path)
    finally:
        engine.dispose()


# 07 — Test partition and independent lexical candidate selection without services.
def self_test():
    records = [{'record_id': 'a', 'level': 'article', 'legal_role': 'operative'},
               {'record_id': 'b', 'level': 'annex', 'legal_role': 'operative'},
               {'record_id': 'r', 'level': 'recital', 'legal_role': 'interpretative'}]
    groups = partition(records)
    assert [r['record_id'] for r in groups['operative']] == ['a', 'b']
    assert [r['record_id'] for r in groups['interpretative']] == ['r']
    ranked = lexical_candidates('question', records, None,
                                lambda q, rs, idx, top_k: [rs[2], rs[1], rs[0]])
    assert [r['record_id'] for r in ranked['operative']] == ['b', 'a']
    assert [r['record_id'] for r in ranked['interpretative']] == ['r']
    class MockSem:
        QDRANT_URL = 'local'
        @staticmethod
        def point_id(r): return r['record_id']
        @staticmethod
        def request(client, method, url, json):
            ids = json['filter']['must'][0]['has_id']
            assert json['query'] == [1.0] and json['params']['exact']
            return {'result': {'points': [{'id': i, 'payload': {'record_id': i}, 'score': .9} for i in ids]}}
    got = vector_candidates(None, [1.0], 'test', groups, MockSem)
    assert [r['record_id'] for r in got['operative']] == ['a', 'b']
    assert [r['record_id'] for r in got['interpretative']] == ['r']
    try:
        partition([dict(records[2], legal_role='operative')])
    except ValueError:
        pass
    else:
        raise AssertionError('Invalid role accepted')
    print('Role separation self-test: PASSED (partition, lexical ranks, simulated vector filtering, invalid role rejection)')


if __name__ == '__main__':
    if sys.argv[1:] == ['--self-test']:
        self_test()
    else:
        main()
