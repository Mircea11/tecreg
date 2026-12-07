"""B005: extend the English hybrid baseline without changing historical runs."""
from collections import Counter
from datetime import datetime, timezone
import csv
import json
import math
import os
import subprocess

import httpx
from sqlalchemy import create_engine, select
import semantic_retrieval as sem
import hybrid_retrieval as hybrid
from experiment_store import runs, record_run
from retrieval import build_index

# 01 — Fix the verified corpus version and experimental parameters.
ROOT = sem.ROOT
PATH = ROOT / 'data/processed/ai_act_en_extended.json'
DIGEST = 'cba5c6b49a82721ac22f61c4f99a7291dda7df0a2a16200a2ca4e996e84a7000'
RUN = 'B005'
METHOD = 'Hybrid RRF extended'

# 02 — Check source eligibility and local source identity before indexing.
def check_sources(records):
    with (ROOT / 'data/source_register.csv').open(encoding='utf-8-sig', newline='') as f:
        register = list(csv.DictReader(f))
    sources = {}
    for r in records:
        path = ROOT / 'data/active/legislation' / r['source_file']
        relative = str(path.relative_to(ROOT))
        if relative not in sources:
            matches = [s for s in register if relative in [p.strip() for p in s['local_path'].split(';')]]
            if len(matches) != 1:
                raise ValueError(f'Unregistered or ambiguous source: {relative}')
            s = matches[0]
            if s['corpus_tier'] != 'active' or s['index_policy'] != 'versioned_xhtml_only' or path.suffix != '.html':
                raise ValueError(f'Source not eligible: {relative}')
            sources[relative] = {'source_id': s['source_id'], 'sha256': sem.sha_file(path)}
        if sources[relative]['sha256'] != r['source_sha256']:
            raise ValueError(f'Source changed: {relative}')
    return sources

# 03 — Verify old vectors and copy only missing, identical embedding inputs.
def reuse_vectors(client, old, new, identity, old_digest, old_name):
    old_base = f'{sem.QDRANT_URL}/collections/{old_name}'
    new_name = f'tecreg_ai_act_en_bge_m3_{DIGEST[:12]}_{identity["fingerprint"][:8]}'
    new_base = f'{sem.QDRANT_URL}/collections/{new_name}'
    old_expected = {sem.point_id(r): sem.point_payload(r, old_digest, identity) for r in old}
    new_expected = {sem.point_id(r): sem.point_payload(r, DIGEST, identity) for r in new}
    old_by_id = {sem.point_id(r): r for r in old}
    new_by_id = {sem.point_id(r): r for r in new}
    if len(new_expected) != len(new) or len(old_expected) != len(old):
        raise ValueError('Duplicate point identity')
    for pid, r in old_by_id.items():
        if pid not in new_by_id or sem.embedding_text(r) != sem.embedding_text(new_by_id[pid]):
            raise ValueError('Baseline embedding input changed')
    def verify_config(base):
        config = sem.request(client, 'GET', base)['result']['config']['params']['vectors']
        if config.get('size') != sem.DIMENSION or config.get('distance','').lower() != 'cosine':
            raise ValueError('Incompatible vector configuration')
    verify_config(old_base)
    old_points = sem.scroll_points(client, old_base)
    if len(old_points) != len(old) or {str(p['id']):p['payload'] for p in old_points} != old_expected:
        raise ValueError('Original collection does not match B003')
    if client.get(new_base).status_code == 404:
        sem.request(client, 'PUT', new_base, json={'vectors': {'size':sem.DIMENSION,'distance':'Cosine'}})
    verify_config(new_base)
    existing = {}
    for p in sem.scroll_points(client, new_base):
        pid = str(p['id'])
        if pid in existing or pid not in new_expected or p['payload'] != new_expected[pid]:
            raise ValueError('Unexpected destination point; no copy performed')
        existing[pid] = p
    missing = [pid for pid in old_expected if pid not in existing]
    # Retrieve stored numerical vectors, not just their metadata.
    for start in range(0, len(missing), 32):
        ids = missing[start:start+32]
        points = sem.request(client,'POST',old_base+'/points',json={'ids':ids,'with_vector':True,'with_payload':True})['result']
        if len(points) != len(ids) or {str(p['id']) for p in points} != set(ids):
            raise ValueError('Incomplete original vector retrieval')
        copies = []
        for p in points:
            pid = str(p['id']); v = p['vector']
            if p['payload'] != old_expected[pid] or len(v) != sem.DIMENSION or not all(math.isfinite(x) for x in v) or not any(v):
                raise ValueError('Invalid original vector')
            copies.append({'id':pid,'vector':v,'payload':new_expected[pid]})
        sem.request(client,'PUT',new_base+'/points?wait=true',json={'points':copies})
        print(f'Copied {start+len(ids)}/{len(missing)} missing baseline vectors',flush=True)
    # Existing index builder validates all payloads and encodes only missing records.
    return sem.index_corpus(client,new,DIGEST,identity)

# 04 — Keep B005 independent; recover a saved report rather than remeasure it.
def main():
    if sem.sha_file(PATH) != DIGEST:
        raise ValueError('Extended corpus differs from verified C003')
    new = json.loads(PATH.read_text(encoding='utf-8'))
    old = json.loads(sem.CORPUS_PATH.read_text(encoding='utf-8'))
    old_digest = sem.sha_file(sem.CORPUS_PATH)
    if len(old) != 671 or not old_digest.startswith('8431f35e41e1') or Counter(r['level'] for r in new) != {'article':119,'paragraph':552,'annex':14,'recital':227}:
        raise ValueError('Unexpected corpus inventory')
    sources = check_sources(new)
    corpus_info = {'corpus_id':DIGEST,'sha256':DIGEST,'record_count':len(new),'manifest':{'language':'en','hash_verified':True,'sources':sources,'inventory':dict(Counter(r['level'] for r in new))}}
    engine = create_engine(os.environ['TECREG_DATABASE_URL'],pool_pre_ping=True)
    report_path = ROOT / f'data/processed/evaluation/hybrid_{RUN}_912_{DIGEST[:12]}.json'
    try:
        with engine.connect() as conn:
            baseline = dict(conn.execute(select(runs).where(runs.c.run_id=='B003')).mappings().one())
            prior = conn.execute(select(runs).where(runs.c.run_id==RUN)).mappings().first()
            if prior:
                if prior['corpus_id'] != DIGEST or prior['method'] != METHOD:
                    raise ValueError('Run ID conflict')
                print(RUN,'already registered:',prior['metrics']); return
        if baseline['corpus_id'] != old_digest or baseline['method'] != 'BGE-M3 semantic':
            raise ValueError('B003 mismatch')
        if report_path.exists():
            report = json.loads(report_path.read_text(encoding='utf-8'))
            if report['corpus_sha256'] != DIGEST or report['run']['run_id'] != RUN or report['run']['method'] != METHOD:
                raise ValueError('Saved report mismatch')
        else:
            with httpx.Client(timeout=180,trust_env=False) as client:
                identity = sem.model_identity(client)
                if identity != baseline['configuration']['model_identity']:
                    raise ValueError('Encoder differs from B003')
                collection = reuse_vectors(client,old,new,identity,old_digest,baseline['configuration']['collection'])
                rows,metrics = hybrid.evaluate(client,collection,new,build_index(new))
            configuration = {'experiment_date':datetime.now(timezone.utc).isoformat(),'git_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),'script_sha256':sem.sha_file(__file__),'semantic_script_sha256':sem.sha_file(sem.__file__),'hybrid_script_sha256':sem.sha_file(hybrid.__file__),'collection':collection,'model_identity':identity,'baseline_run':'B004','vector_source_run':'B003','rrf_k':hybrid.RRF_K,'candidates_per_method':hybrid.CANDIDATES,'top_k':hybrid.TOP_K,'weights':[1,1],'relevance_level':'article','benchmark_type':'development','source_report':str(report_path.relative_to(ROOT))}
            report = {'corpus_sha256':DIGEST,'run':{'run_id':RUN,'corpus_id':DIGEST,'method':METHOD,'configuration':configuration,'metrics':metrics},'results':rows}
            report_path.parent.mkdir(parents=True,exist_ok=True)
            with report_path.open('x',encoding='utf-8') as f:
                json.dump(report,f,ensure_ascii=False,indent=2,allow_nan=False)
        record_run(engine,corpus_info,report['run'],report['results'])
        print(RUN,'registered:',report['run']['metrics']); print('Results:',report_path)
    finally:
        engine.dispose()

if __name__ == '__main__':
    main()
