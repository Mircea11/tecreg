"""Legal query interpretation over role-aware retrieval; no vector writes."""
import re
import json
import os
import statistics
import time
import subprocess
from datetime import datetime, timezone
from pathlib import Path

RUN = 'B008'
METHOD = 'Legal intent + role-aware hybrid'
ROOT = Path(__file__).resolve().parent.parent
# 01 — Recognise complete legal identifiers, not prefixes of ordinary words.
# French inserted numbers may have a separate suffix; English letters attach
# directly to the digits. Use the same canonical numbering as the corpus.
from legal_numbering import canonical_number, FR_SUFFIXES

SUFFIX = "|".join(FR_SUFFIXES)
NUMBER = rf"[0-9]+(?:(?:\s+(?:{SUFFIX}))|(?:[a-z]{{1,2}}|{SUFFIX}))?(?!\w)"
ARTICLE_REFERENCE = re.compile(
    rf"\b(?:article|art\.?)\s+({NUMBER}|premier\b)(?:\s*\(({NUMBER})\))?",
    re.I,
)
ANNEX = re.compile(r"\b(?:annex|annexe)\s+([IVXLCDM]+)\b", re.I)

# Distinguish a request for a definition from a request for obligations.
DEFINITION = re.compile(
    r"^\s*(?:define\b|definition of\b|where .+ defin(?:e|ed)\b|how .+ defin(?:e|ed)\b|what does .+ mean\s*\??$|"
    r"what is (?:an? |the (?:meaning|definition|term)\b)|"
    r"définition de\b|définir\b|que signifie\b|qu.est.ce que\b)", re.I
)
OBLIGATION = re.compile(
    r"\b(?:requirements?|obligations?|conditions?|procedures?|required|must|shall|"
    r"deadlines?|exigences?|obligatoire|doit|doivent|procédures?|délais?)\b", re.I
)

# Recognise legal timing concepts rather than treating every 'when' as a date.
TEMPORAL = re.compile(
    r"\b(?:from what date|as of when|by what date|deadline|entry into force|"
    r"transitional|application date|effective date|applicable on|already applicable|à partir de quand|"
    r"entrée en vigueur|date d.application|délai|transitoire)\b|"
    r"\b(?:when|quand)\b.*\b(?:apply|applies|applicable|comply|compliance|"
    r"enter(?:s)? into force|take(?:s)? effect|due|en vigueur|applicable|applique)\b", re.I
)
TEMP_TITLE = re.compile(r"entry into force|application|transitional|entrée en vigueur|transitoire", re.I)
DEF_TITLE = re.compile(r"^(?:definitions|définitions)\s*$", re.I)


def interpret(question):
    text = question.strip()
    if not text:
        return 'empty', []
    if text.isdigit():
        return 'clarify', []
    refs = []
    for match in ARTICLE_REFERENCE.finditer(text):
        article, paragraph = match.groups()
        number = '1' if article.casefold() == 'premier' else canonical_number(article)
        refs.append('art_' + number + ('_' + canonical_number(paragraph) if paragraph else ''))
    refs.extend('anx_' + m.group(1).upper() for m in ANNEX.finditer(text))
    refs = list(dict.fromkeys(refs))
    if TEMPORAL.search(text):
        return 'temporal', refs
    if refs:
        return 'reference', refs
    if DEFINITION.search(text) and not OBLIGATION.search(text):
        return 'definition', []
    return 'topical', []


def merge_candidates(targeted, ordinary, limit=5):
    # Keep the first occurrence and its rank when the two lists overlap.
    unique = {}
    for record in targeted + ordinary:
        unique.setdefault(record['record_id'], record)
    return list(unique.values())[:limit]


# 02 — Apply B006 search, adding a separate, bounded legal-heading search.
# Retain ordinary candidates: intent is a preference, not a legal conclusion.
def search(client, question, records, index, collection, groups):
    import role_aware_retrieval as role
    import semantic_retrieval as sem
    from retrieval import search as lexical_search
    from hybrid_retrieval import fuse_rankings
    route, refs = interpret(question)
    if route in {'empty', 'clarify'}:
        return route, {'operative': [], 'interpretative': []}
    # Explicit references are mandatory, not an exclusive search constraint.
    matches = [item for key in refs for item in groups['operative'] if item['provision_id'] == key]
    if refs and len(matches) != len(refs):
        return 'reference_not_found', {'operative': [], 'interpretative': []}
    # Only a bare reference or an unqualified request to reproduce a provision
    # requires no supplementary search. All other referenced questions retain context.
    remainder = ANNEX.sub('', ARTICLE_REFERENCE.sub('', question)).strip(' ?.,:;')
    if route == 'reference' and (not remainder or re.fullmatch(
            r'(?:what does\s+require|what does\s+say|what is covered by|which ai systems are covered by|show(?: me)?|quote|give(?: me)?(?: the text of)?|explain|summari[sz]e)',
            remainder, re.I)):
        return route, {'operative': matches, 'interpretative': [], 'mandatory': matches}
    if route == 'reference':
        route = 'reference_context'
    found = role.role_aware_search(client, question, records, index, collection, groups)
    pattern = TEMP_TITLE if route == 'temporal' else DEF_TITLE if route == 'definition' else None
    if pattern:
        # Search matching parent articles only, so general application headings
        # do not contribute many near-identical paragraph candidates.
        subset = [r for r in groups['operative'] if r['level'] == 'article' and pattern.search(r['title'])]
        if subset:
            ids = {r['record_id'] for r in subset}
            lex = [r for r in lexical_search(question, records, index, top_k=len(records)) if r['record_id'] in ids][:20]
            vec = sem.embed(client, [question])[0]
            dense = role.vector_candidates(client, vec, collection, {'operative': subset}, sem)['operative']
            targeted = fuse_rankings(lex, dense, top_k=2, k=60)
            # Reserve at most two places for heading-based candidates.
            found['operative'] = merge_candidates(targeted, found['operative'])
    # Preserve references separately; avoid dropping them when the rank budget is full.
    found['mandatory'] = matches
    found['operative'] = merge_candidates(found['operative'], matches, limit=5 + len(matches))
    return route, found


# 03 — Keep the six historical questions and article-level scoring unchanged.
def evaluate(client, collection, records, index):
    from evaluate_retrieval import QUESTIONS
    from role_aware_retrieval import partition
    groups = partition(records)
    rows = []
    for n, (question, expected) in enumerate(QUESTIONS, 1):
        start = time.perf_counter()
        route, found = search(client, question, records, index, collection, groups)
        op = found['operative']
        rank = next((i for i, r in enumerate(op, 1) if r['article_id'] == expected), None)
        elapsed = round((time.perf_counter()-start)*1000, 2)
        row = dict(question_id=f'Q{n:02d}', question=question, expected=expected, rank=rank,
                   route=route, retrieved=[r['provision_id'] for r in op],
                   operative_evidence=[r['legal_id'] for r in op],
                   interpretative_context=[r['legal_id'] for r in found['interpretative']], latency_ms=elapsed)
        rows.append(row)
        print(row['question_id'], route, 'rank:', rank, 'retrieved:', row['retrieved'], flush=True)
    n = len(rows)
    return rows, dict(questions=n, hit_at_1=sum(r['rank']==1 for r in rows)/n,
                      hit_at_5=sum(r['rank'] is not None for r in rows)/n,
                      mrr_at_5=sum(1/r['rank'] if r['rank'] else 0 for r in rows)/n,
                      median_latency_ms=round(statistics.median(r['latency_ms'] for r in rows),2))


# 04 — Verify the existing corpus and collection before evaluation.
def main():
    import httpx
    from sqlalchemy import create_engine, select
    from experiment_store import corpus, runs, record_run
    import semantic_retrieval as sem
    import extended_retrieval as ext
    from retrieval import build_index
    digest = sem.sha_file(ext.PATH)
    if digest != ext.DIGEST:
        raise ValueError('Corpus mismatch')
    records = json.loads(ext.PATH.read_text(encoding='utf-8'))
    ext.check_sources(records)
    engine = create_engine(os.environ['TECREG_DATABASE_URL'], pool_pre_ping=True)
    path = ROOT / f'data/processed/evaluation/legal_intent_{RUN}_912_{digest[:12]}.json'
    try:
        with engine.connect() as conn:
            prev = dict(conn.execute(select(runs).where(runs.c.run_id=='B006')).mappings().one())
            info = dict(conn.execute(select(corpus).where(corpus.c.corpus_id==digest)).mappings().one())
            prior = conn.execute(select(runs).where(runs.c.run_id==RUN)).mappings().first()
            if prior:
                if prior['corpus_id'] != digest or prior['method'] != METHOD:
                    raise ValueError('Run ID conflict')
                print(RUN, 'already registered:', prior['metrics']); return
        if prev['corpus_id'] != digest:
            raise ValueError('B006 corpus mismatch')
        config = prev['configuration']
        collection = config['collection']
        if path.exists():
            report = json.loads(path.read_text(encoding='utf-8'))
            if report['corpus_sha256'] != digest or report['run']['run_id'] != RUN or report['run']['method'] != METHOD:
                raise ValueError('Saved report mismatch')
        else:
            with httpx.Client(timeout=180, trust_env=False) as client:
                identity = sem.model_identity(client)
                if identity != config['model_identity']:
                    raise ValueError('Model fingerprint mismatch')
                base = f'{sem.QDRANT_URL}/collections/{collection}'
                vectors = sem.request(client,'GET',base)['result']['config']['params']['vectors']
                if vectors.get('size') != sem.DIMENSION or vectors.get('distance','').lower() != 'cosine':
                    raise ValueError('Vector configuration mismatch')
                points = sem.scroll_points(client,base)
                expected = {sem.point_id(r):sem.point_payload(r,digest,identity) for r in records}
                if len(points)!=len(records) or {str(p['id']):p['payload'] for p in points}!=expected:
                    raise ValueError('Collection mismatch')
                rows, metrics = evaluate(client,collection,records,build_index(records))
            configuration = {**config, 'baseline_run':'B006','experiment_date':datetime.now(timezone.utc).isoformat(),
                             'git_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
                             'script_sha256':sem.sha_file(__file__), 'role_script_sha256':sem.sha_file(ROOT/'src/role_aware_retrieval.py'),
                             'legal_numbering_sha256':sem.sha_file(ROOT/'src/legal_numbering.py'),
                             'intent_policy':'complete reference tokens; narrow definitions and timing; reserve up to two heading candidates' ,
                             'benchmark_type':'development; intent policy informed by prior failures', 'source_report':str(path.relative_to(ROOT))}
            report = {'corpus_sha256':digest,'run':dict(run_id=RUN,corpus_id=digest,method=METHOD,configuration=configuration,metrics=metrics),'results':rows}
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('x',encoding='utf-8') as f: json.dump(report,f,ensure_ascii=False,indent=2,allow_nan=False)
        record_run(engine,info,report['run'],report['results'])
        print(RUN,'registered:',report['run']['metrics']); print('Results:',path)
    finally:
        engine.dispose()


# 05 — Test routing independently, before connecting to any service.
def self_test():
    # Verify both the classification and every extracted legal identifier.
    cases = [
        ('Article 14(4)', 'reference', ['art_14_4']),
        ('What does Article 9 require?', 'reference', ['art_9']),
        ('Article 4 bis', 'reference', ['art_4a']),
        ('Article 5(1 ter)', 'reference', ['art_5_1b']),
        ('Article 4a applies', 'reference', ['art_4a']),
        ('Article premier', 'reference', ['art_1']),
        ('What is covered by Annex III?', 'reference', ['anx_III']),
        ('What are the requirements for a risk management system?', 'topical', []),
        ('What are the human oversight requirements?', 'topical', []),
        ('What are the transparency obligations for deepfakes?', 'topical', []),
        ('What is a provider required to do?', 'topical', []),
        ('What is an AI system?', 'definition', []),
        ('What does AI system mean?', 'definition', []),
        ('When does the AI Act apply?', 'temporal', []),
        ('When do providers need to comply?', 'temporal', []),
        ('When must a human intervene?', 'topical', []),
        ('Quand le règlement entre-t-il en vigueur ?', 'temporal', []),
        ('Describe human oversight requirements', 'topical', []),
        ('14', 'clarify', []),
        ('', 'empty', []),
    ]
    for question, route, ids in cases:
        actual = interpret(question)
        assert actual == (route, ids), (question, actual, (route, ids))
    assert interpret('When does Article 20 apply?') == ('temporal', ['art_20'])
    assert interpret('Where does the law define importer and distributor?') == ('definition', [])
    # Verify stable priority and deduplication independently of search services.
    a, b, c = ({'record_id': x} for x in ('A', 'B', 'C'))
    assert merge_candidates([a, b], [c, a, b]) == [a, b, c]
    assert merge_candidates([a], [b, c], limit=2) == [a, b]
    print(f'Routing self-test passed: {len(cases)} cases + 2 merge checks')

if __name__=='__main__':
    import sys
    self_test() if sys.argv[1:]==['--self-test'] else main()
