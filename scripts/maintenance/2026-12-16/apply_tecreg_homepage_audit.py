#!/usr/bin/env python3
"""Update the existing bilingual homepage and Monitor renderer. No network or new dependencies."""
import argparse
import ast
import html
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
START = '<!-- TECREG_AI_ACT_MONITOR_START -->'
END = '<!-- TECREG_AI_ACT_MONITOR_END -->'
MARKER = '<!-- TECREG_HOMEPAGE_AUDIT_20261216 -->'
COPY = {
    'Current scope': 'Périmètre actuel',
    'ASK: legal evidence search and source-linked explanations.': 'ASK : recherche juridique et explications avec références aux sources.',
    'ASSESS: guided questionnaire and preliminary regulatory report.': 'ASSESS : questionnaire guidé et rapport réglementaire préliminaire.',
    'English and French interfaces on compatible application servers, with official legal extracts in both languages where available. French AI explanations may contain translation inaccuracies.': 'Interfaces anglais/français sur les serveurs compatibles, avec extraits législatifs officiels dans les deux langues lorsqu’ils sont disponibles. Les explications françaises produites ou traduites par l’IA peuvent comporter des imprécisions.',
    'Reference legal snapshot: 27 July 2026.': 'Version juridique de référence : 27 juillet 2026.',
    'Later developments are tracked in the Monitor and require validation before corpus integration. Check the law in force on EUR-Lex.': 'Les évolutions ultérieures sont suivies dans la veille et nécessitent une validation avant intégration au corpus. Vérifiez le droit en vigueur sur EUR-Lex.',
    'Reference text EN': 'Texte de référence EN',
    'Reference text FR': 'Texte de référence FR',
    'Roadmap': 'Feuille de route',
    'Next developments': 'Prochaines évolutions',
    'Regulatory monitoring': 'Veille réglementaire',
    'Automated daily updates and expanded official sources.': 'Actualisation quotidienne automatisée et extension des sources officielles.',
    'Service continuity': 'Continuité du service',
    'Distribute processing across compatible servers.': 'Répartition des traitements entre plusieurs serveurs compatibles.',
    'Regulatory coverage': 'Couverture réglementaire',
    'Progressive extension to GDPR, NIS2, Data Act and CRA.': 'Extension progressive au RGPD, à NIS2, au règlement sur les données et au CRA.',
    'Advanced assessment': 'Évaluation avancée',
    'Expanded document and web intake, OCR, implementation cost estimates and assessment history.': 'Analyse documentaire et web enrichie, OCR, estimation des coûts de mise en conformité et suivi des évaluations.',
    'tecReg provides AI Act evidence search and preliminary project assessments. The Monitor presents recent official publications. Wider regulatory coverage is planned. It does not certify compliance.': 'tecReg propose la recherche de sources du règlement sur l’IA et des évaluations préliminaires de projets. La veille présente des publications officielles récentes. L’extension à d’autres textes est prévue. tecReg ne certifie pas la conformité.',
    'Identify obligations and': 'Identifier les obligations et',
    'Explore recent AI Act publications from official sources.': 'Consulter les publications officielles récentes relatives au règlement sur l’IA.',
}

OLD_MISSION = 'tecReg organises European technology regulation into searchable evidence. The current prototype provides legal evidence search and preliminary AI Act assessments. It does not certify compliance.'
NEW_MISSION = 'tecReg provides AI Act evidence search and preliminary project assessments. The Monitor presents recent official publications. Wider regulatory coverage is planned. It does not certify compliance.'


def replace_once(s, old, new):
    if s.count(old) != 1:
        raise ValueError(f'Expected unique anchor {old[:90]!r}; found {s.count(old)}')
    return s.replace(old, new, 1)


def patch_renderer(s):
    edits = {
        '.tecreg-monitor{margin-top:20px;': '.hero-main{display:flex;flex-direction:column}\n.hero-main .hero-content{display:flex;flex-direction:column;flex:1}\n.hero-main .hero-description{margin-bottom:20px}\n.tecreg-monitor{margin-top:auto;',
        'European Commission · separate from the legal corpus': 'Source: European Commission',
        'Commission européenne · veille distincte du corpus juridique': 'Source : Commission européenne',
    }
    for old,new in edits.items():
        if old in s:
            s=replace_once(s,old,new)
        elif new not in s:
            raise ValueError('Monitor renderer has unexpected content: '+old)
    ast.parse(s)
    return s


def section_scope():
    return '''<section class="control-row regulations-row" id="regulations">
<div class="row-identity"><div class="row-icon">▣</div><div class="row-heading"><span class="row-kicker">Current scope</span><h2>EU AI Act</h2></div></div>
<div class="row-content">
<p>ASK: legal evidence search and source-linked explanations.</p>
<p>ASSESS: guided questionnaire and preliminary regulatory report.</p>
<p>English and French interfaces on compatible application servers, with official legal extracts in both languages where available. French AI explanations may contain translation inaccuracies.</p>
<p class="subtle"><strong>Reference legal snapshot: 27 July 2026.</strong> Later developments are tracked in the Monitor and require validation before corpus integration. Check the law in force on EUR-Lex.</p>
<p class="subtle"><a class="text-link" href="https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX%3A02024R1689-20260727" target="_blank" rel="noopener noreferrer">Reference text EN</a> · <a class="text-link" href="https://eur-lex.europa.eu/legal-content/FR/TXT/HTML/?uri=CELEX%3A02024R1689-20260727" target="_blank" rel="noopener noreferrer">Reference text FR</a></p>
</div></section>'''


def section_roadmap():
    cards=[('◉','Regulatory monitoring','Automated daily updates and expanded official sources.'),('⌘','Service continuity','Distribute processing across compatible servers.'),('◫','Regulatory coverage','Progressive extension to GDPR, NIS2, Data Act and CRA.'),('▤','Advanced assessment','Expanded document and web intake, OCR, implementation cost estimates and assessment history.')]
    return '''<section class="control-row status-row" id="status">
<div class="row-identity"><div class="row-icon">▥</div><div class="row-heading"><span class="row-kicker">Roadmap</span><h2>Next developments</h2></div></div>
<div class="row-content status-content"><div class="status-tools">\n'''+ '\n'.join(f'<article class="status-card"><div class="status-icon">{icon}</div><div><h3>{title}</h3><p>{desc}</p></div></article>' for icon,title,desc in cards)+ '\n</div></div></section>'


def patch_home(s, monitor, data):
    if s.count('TECREG_BILINGUAL_UI_20261216')!=1 or s.count(START)!=1 or s.count(END)!=1:
        raise ValueError('Expected existing bilingual homepage and one Monitor block')
    if MARKER not in s:
        # Edit only the rendered HTML, not matching strings in the JavaScript dictionary.
        pos=s.index('<body>')
        head,body=s[:pos],s[pos:]
        for ident,new in [('regulations',section_scope()),('status',section_roadmap())]:
            pattern=rf'<section\b[^>]*\bid="{ident}"[^>]*>.*?</section>'
            matches=list(re.finditer(pattern,body,re.S))
            if len(matches)!=1: raise ValueError('Unexpected section inventory: '+ident)
            m=matches[0];body=body[:m.start()]+new+body[m.end():]
        body=replace_once(body,OLD_MISSION,NEW_MISSION)
        body=replace_once(body,'Stay compliant and','Identify obligations and')
        body=replace_once(body,'Track legislative changes and regulatory developments.','Explore recent AI Act publications from official sources.')
        # Monitor card is a link to the already available news section, not the roadmap.
        body=body.replace('class="featured-card featured-updated" href="#status"','class="featured-card featured-updated" href="#ai-act-monitor"',1)
        if 'class="featured-card featured-updated" href="#ai-act-monitor"' not in body:
            raise ValueError('Monitor card not found')
        body=body.replace('<span class="featured-label">Planned</span><strong>Monitor</strong>','<span class="featured-label">AI Act</span><strong>Monitor</strong>',1)
        prefix='const tecregDictionary='
        if head.count(prefix)!=1: raise ValueError('Expected one bilingual dictionary')
        p=head.index(prefix)+len(prefix)
        dictionary,n=json.JSONDecoder().raw_decode(head[p:])
        if not isinstance(dictionary,dict) or head[p+n:p+n+1]!=';': raise ValueError('Unexpected dictionary boundary')
        dictionary.update(COPY)
        head=head[:p]+json.dumps(dictionary,ensure_ascii=False,separators=(',',':'))+head[p+n:]
        # A JSON-only dictionary update cannot introduce new JavaScript expressions.
        s=head+body
        s=replace_once(s,'</head>',MARKER+'\n<style id="tecreg-roadmap-layout">#status .status-tools{grid-template-columns:repeat(2,minmax(0,1fr))}@media(max-width:560px){#status .status-tools{grid-template-columns:1fr}}</style>\n</head>')
    s=monitor.update_html(s,data)
    if s.count(MARKER)!=1 or s.count(START)!=1 or s.count(END)!=1: raise ValueError('Invalid update markers')
    for k in COPY:
        if k not in s: raise ValueError('Missing bilingual copy: '+k)
    return s


def load_module(path):
    spec=importlib.util.spec_from_file_location('monitor_audit_test',path)
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);return mod


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=Path.cwd());p.add_argument('--check',action='store_true');args=p.parse_args()
    root=args.root.resolve()
    if subprocess.check_output(['git','rev-parse','--show-toplevel'],cwd=root,text=True).strip()!=str(root): raise SystemExit('Run from TECREG repository root')
    index=root/'index.html';renderer=root/'scripts/update_ai_act_monitor.py';snapshot=root/'data/monitor/latest.json';doc=root/'docs/TECREG_HOMEPAGE_AUDIT_2026-12-16.md'
    old_index=index.read_text(encoding='utf-8');old_renderer=renderer.read_text(encoding='utf-8');data=json.loads(snapshot.read_text(encoding='utf-8'))
    updated_renderer=patch_renderer(old_renderer)
    with tempfile.TemporaryDirectory(prefix='tecreg-homepage-audit-') as tmp:
        t=Path(tmp)/'monitor.py';t.write_text(updated_renderer,encoding='utf-8');m=load_module(t)
        m.self_test()
        updated_index=patch_home(old_index,m,data)
        assert patch_home(updated_index,m,data)==updated_index, 'Update not idempotent'
        # Validate dictionary JSON again against the actual resulting page.
        d,_=json.JSONDecoder().raw_decode(updated_index.split('const tecregDictionary=',1)[1]);assert all(d[k]==v for k,v in COPY.items())
    report='''# Homepage audit — 2026-12-16

Baseline: 6fbee1e (bilingual UI and API navigation removal), plus locally installed Monitor.

- Coverage: AI Act only; fixed reference snapshot 2026-07-27. EN/FR interface and official aligned legal evidence. French explanations may contain AI translation inaccuracies. No current-law or comprehensive compliance claim.
- ASK and ASSESS: Z4 bilingual backend smoke tests passed; UI reported working. Public bilingual backend deployment still pending at audit time.
- Monitor: local panel reported working; daily automation and public publication not yet verified. News refresh never changes the retrieval corpus.
- Roadmap: automation, compatible multi-host processing, wider regulatory coverage, extended assessment and OCR. No claim these are deployed.
- Service limits: preserve the existing live-policy wording. Existing examples remain illustrative.
- Layout: flex-based bottom alignment with existing hero-content padding; 27px vertical desktop padding, smaller responsive padding inherited from stylesheet. Source attribution simplified. Generator changed so subsequent refreshes preserve the design.
- Verification: Monitor unit tests and idempotent patch against actual local files before writing. Browser visual validation remains necessary.
'''
    if args.check:
        print('Dry run passed; no files written. Existing snapshot preserved.');return
    originals={index:old_index,renderer:old_renderer}
    try:
        m.atomic_write(renderer,updated_renderer);m.atomic_write(index,updated_index);m.atomic_write(doc,report)
    except Exception:
        for path,content in originals.items():m.atomic_write(path,content)
        raise
    print('Updated:',index,renderer,doc,sep='\n');print('Existing news snapshot preserved. No dependencies installed; temporary test directory cleaned. No services restarted.')

if __name__=='__main__':main()
