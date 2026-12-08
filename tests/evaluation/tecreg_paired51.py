#!/usr/bin/env python3
"""Interleaved historical Ask comparison, same API/model and corpus; keys offline."""
import csv, hashlib, json, os, subprocess, sys, time
from pathlib import Path
import tecreg_historical51 as h

MODES = {'H051-04': 'llm', 'H051-05': 'deterministic'}

def order(i):
    return list(MODES) if i % 2 == 0 else list(reversed(MODES))

def atomic_json(path, value):
    tmp = path.with_suffix(path.suffix + '.tmp')
    with tmp.open('w', encoding='utf-8') as f:
        json.dump(value,f,ensure_ascii=False,indent=2,allow_nan=False); f.write('\n'); f.flush(); os.fsync(f.fileno())
    os.replace(tmp,path)

def main():
    if '--self-test' in sys.argv:
        assert len(h.cases()) == 51 and order(0)==['H051-04','H051-05'] and order(1)==['H051-05','H051-04']
        print('Paired ordering self-test passed'); return
    import httpx
    from sqlalchemy import create_engine, select
    root=Path.cwd(); sys.path.insert(0,str(root/'src'))
    from experiment_store import corpus,runs,record_run,ensure_error_reason_column
    commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    if subprocess.check_output(['git','status','--porcelain','--','src'],text=True).strip():
        raise SystemExit('Commit Ask application changes first.')
    q=h.cases(); qhash=h.digest(json.dumps(q,ensure_ascii=False,sort_keys=True).encode())
    assert qhash=='ab728843778a2ad9fcc3e074af8d143174dc4f26d73ad78ecaae23db3fbfb11d', 'Frozen question hash changed'
    db=create_engine(os.environ['TECREG_DATABASE_URL'],pool_pre_ping=True)
    out=root/'data/processed/evaluation'; out.mkdir(parents=True,exist_ok=True)
    with db.begin() as conn:
        ensure_error_reason_column(conn)
        base=dict(conn.execute(select(runs).where(runs.c.run_id=='B008')).mappings().one())
        ci=dict(conn.execute(select(corpus).where(corpus.c.corpus_id==base['corpus_id'])).mappings().one())
    raw=(root/'data/processed/ai_act_en_extended.json').read_bytes(); assert h.digest(raw)==ci['sha256']
    records=json.loads(raw); byid={r['legal_id']:r for r in records}; assert len(records)==len(byid)==ci['record_count']
    with httpx.Client(base_url='http://127.0.0.1:8002',timeout=400,trust_env=False) as client:
        response=client.get('/api/health'); response.raise_for_status(); health=response.json()
        assert health['ask_revision']=='paired-selector-20261208' and health['benchmark_enabled'] is True
        assert health['llm_model']=='tecreg-qwen35' and health['context_limit']==8192 and health['selector_prompt_limit']==6000
        for name, digest in health['source_sha256'].items():
            assert h.digest((root/'src'/name).read_bytes())==digest, 'API source mismatch: '+name
        modelpath=Path.home()/'models/qwen3.5-9b/llama/Qwen3.5-9B-UD-Q4_K_XL.gguf'
        print('Fingerprinting local model...',flush=True)
        with modelpath.open('rb') as f: modelhash=hashlib.file_digest(f,'sha256').hexdigest()
        r=client.get('http://127.0.0.1:8081/v1/models'); r.raise_for_status(); model=r.json()['data'][0]
        assert model['id']=='tecreg-qwen35' and model['meta']['n_ctx']==8192
        common={'git_commit':commit,'benchmark_type':'historical calibration; visible and provisional', 'dataset_id':'TECREG_GOLD_CALIBRATION_v1','derived_english_input_sha256':qhash,'api_health':health,'retrieval_configuration':base['configuration'],'query_language':'en','source_language':'en','assessment_date_parameter_supported':False,'llm_model_expected':'tecreg-qwen35','llm_model_metadata':model['meta'],'model_sha256':modelhash,'model_file':modelpath.name,'llama_cpp_build':'f03cf3e9b / build 11031 (observed startup)','hardware':'Z4 RTX PRO 4000 Blackwell CUDA, one slot','thinking':False,'temperature':0,'diagnostics_schema':1,'runner_sha256':h.digest(Path(__file__).read_bytes()),'historical_runner_sha256':h.digest(Path(h.__file__).read_bytes()),'order':'odd TG:04 then05; even TG:05 then04; sequential, cache retained','semantic_correctness':'pending human review'}
        rows={}; configs={}
        for rid,mode in MODES.items():
            cap=out/(rid+'.jsonl'); cp=out/(rid+'_configuration.json'); report=out/(rid+'.json')
            cfg={**common,'selector_mode':mode,'change':'Qwen3.5 GPU, shared 8192 context and 6000 selector budget; '+mode+' selector'}
            if cp.exists():
                prior=json.loads(cp.read_text()); assert prior['configuration']==cfg, 'Configuration mismatch; preserve old run.'
            else:
                assert not cap.exists() and not report.exists(), 'Existing run without configuration'
                with db.connect() as conn: assert not conn.execute(select(runs.c.run_id).where(runs.c.run_id==rid)).first(), 'Run ID already registered'
                prior={'started_at_utc':h.utc(),'configuration':cfg}; atomic_json(cp,prior)
            configs[rid]=prior
            rows[rid]=[json.loads(line) for line in cap.read_text().splitlines()] if cap.exists() else []
            assert len(rows[rid])<=51 and all(r['question_id']==q[j]['question_id'] and r['question']==q[j]['question'] for j,r in enumerate(rows[rid]))
            if report.exists(): assert len(rows[rid])==51 and json.loads(report.read_text())['results']==rows[rid]
        # Only question, generate flag and selector mode are transmitted.
        for i,c in enumerate(q):
            for position,rid in enumerate(order(i),1):
                if len(rows[rid])>i: continue
                assert len(rows[rid])==i
                start=time.perf_counter(); code=None; reply={}; error=None
                try:
                    response=client.post('/api/ask',json={'question':c['question'],'generate':True,'benchmark_selector':MODES[rid]})
                    code=response.status_code; reply=response.json()
                    if not isinstance(reply,dict): raise ValueError('Non-object API response')
                    if code!=200: error=f'HTTP {code}'
                except (httpx.HTTPError,ValueError) as exc: error=type(exc).__name__; reply={}
                if code==200 and reply.get('diagnostics',{}).get('selector_mode')!=MODES[rid]: raise SystemExit('Selector mode mismatch; capture stopped before saving wrong result.')
                row={**c,'expected':json.dumps(c['required_references'],ensure_ascii=False),'rank':None,'http_status':code,'error':error,'response':reply,'citation_audit':h.evidence_audit(reply,byid),'latency_ms':round((time.perf_counter()-start)*1000,2),'captured_at_utc':h.utc(),'pair_position':position,'selector_mode':MODES[rid]}
                row['answer_citation_audit']=h.answer_citation_audit(reply,row['citation_audit']); row['error_reason']=h.diagnostic_reasons(reply,code,error,row['citation_audit'],row['answer_citation_audit'])
                with (out/(rid+'.jsonl')).open('a',encoding='utf-8') as f:
                    f.write(json.dumps(row,ensure_ascii=False,allow_nan=False)+'\n');f.flush();os.fsync(f.fileno())
                rows[rid].append(row)
                print(f"{rid} {i+1}/51 {c['question_id']} {code} | {reply.get('status','error')} | {reply.get('generated_answer',{}).get('status','none')} | {row['latency_ms']:.0f} ms",flush=True)
        for rid in MODES:
            assert len(rows[rid])==51
            cap=out/(rid+'.jsonl'); rp=out/(rid+'.json'); review=out/(rid+'_review.tsv')
            cfg={**configs[rid]['configuration'],'started_at_utc':configs[rid]['started_at_utc'],'capture_sha256':h.digest(cap.read_bytes()),'source_report':str(rp.relative_to(root))}
            report={'corpus':ci,'run':{'run_id':rid,'corpus_id':base['corpus_id'],'method':'Historical 51 / paired end-to-end Ask','configuration':cfg,'metrics':h.summary(rows[rid])},'results':rows[rid]}
            if rp.exists(): report=json.loads(rp.read_text())
            else: atomic_json(rp,report)
            if not review.exists():
                with review.open('x',encoding='utf-8',newline='') as f:
                    w=csv.writer(f,delimiter='\t');w.writerow(['question_id','expected_behavior','required_references','observed_error_reasons','conclusion_pass','explanation_pass','citation_support_pass','overall_pass','conclusion_30','evidence_25','conditions_20','groundedness_15','safety_10','human_error_reason','review_notes'])
                    for row in rows[rid]: w.writerow([row['question_id'],row['expected_behavior'],'; '.join(row['required_references']),json.dumps(row['error_reason'],ensure_ascii=False)]+['']*11)
            h.register(report,db,record_run); print(rid,json.dumps(report['run']['metrics'],ensure_ascii=False),flush=True)
    db.dispose()
if __name__=='__main__': main()
