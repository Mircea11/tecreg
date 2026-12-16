#!/usr/bin/env python3
"""Targeted homepage and ASSESS styling alignment. Standard library only."""
import argparse
import ast
import json
from pathlib import Path
import re
import subprocess
import tempfile
import os

MARK = '<!-- TECREG_MISSION_ALIGNMENT_20261216 -->'
TERM_MARK = '## FR-T05 — Legislative structure: terminology review (16 December 2026)'
OLD_MISSION = 'tecReg provides AI Act evidence search and preliminary project assessments. The Monitor presents recent official publications. Wider regulatory coverage is planned. It does not certify compliance.'
COPY = {
    'tecReg aims to reduce the regulatory burden on developers, companies, auditors and compliance professionals.': 'tecReg vise à alléger la charge réglementaire des développeurs, des entreprises et des professionnels de l’audit et de la conformité.',
    'makes applicable obligations and official sources easier to find.': 'facilite l’identification des obligations applicables et l’accès aux sources officielles.',
    'supports preliminary project assessment.': 'facilite l’évaluation préliminaire des projets.',
    'The aim is to free up resources for development and innovation.': 'L’objectif est de libérer des ressources pour le développement et l’innovation.',
    'Current scope: EU AI Act. Decision support, not compliance certification.': 'Périmètre actuel : règlement européen sur l’IA. Outil d’aide à la décision, sans certification de conformité.',
    'Reduce complexity': 'Réduire la complexité',
    'Traceable evidence': 'Sources traçables',
    'Support decisions': 'Faciliter la décision',
    'Auditors and specialists': 'Auditeurs et spécialistes',
    'AI Act regulatory updates': 'Actualités réglementaires · Règlement sur l’IA',
}
MISSION = '''<p class="mission-statement">tecReg aims to reduce the regulatory burden on developers, companies, auditors and compliance professionals.</p>
<p><a class="text-link" href="workspace.html">ASK</a> <span>makes applicable obligations and official sources easier to find.</span> <a class="text-link" href="assess.html">ASSESS</a> <span>supports preliminary project assessment.</span> <span>The aim is to free up resources for development and innovation.</span></p>
<p class="subtle">Current scope: EU AI Act. Decision support, not compliance certification.</p>'''
ASSESS_STYLE = '''<style id="tecreg-assess-input-theme">
.assess-main textarea,.assess-main input:not([type=checkbox]):not([type=radio]):not([type=hidden]),.assess-main select{background:#102943;color:#f4f8ff;border-color:#48729b;color-scheme:dark}
.assess-main #description{background:#173b60;border-color:#5484af;border-radius:8px;line-height:1.5}
.assess-main textarea::placeholder,.assess-main input::placeholder{color:#b4cadf;opacity:1}
.assess-main textarea:focus-visible,.assess-main input:focus-visible,.assess-main select:focus-visible{outline:2px solid #65c0ff;outline-offset:2px}
.assess-main input::file-selector-button{background:#244d73;color:#f4f8ff;border:1px solid #5484af;border-radius:4px;padding:5px 9px;margin-right:8px}
</style>'''
TERMS = '''

## FR-T05 — Legislative structure: terminology review (16 December 2026)

**Status: source-verified terminology, not an observed translation failure.** The current 11-slide presentation uses both *dispositions* and *considérants* correctly. No correction to those two terms is needed. The official French equivalent of *enacting terms* is *dispositif* (the normative body of the act), not the singular *disposition* (an individual provision). Articles, paragraphs and annexes can be retrieval units; they are not necessarily individual obligations, and nested units can overlap.

| English | French | Regression / presentation check |
|---|---|---|
| provision / operative provision | disposition / disposition normative | Do not automatically equate a provision with an obligation; definitions and exceptions also belong to the normative text. |
| enacting terms / operative part | dispositif | Distinguish the body of an act from a single provision. |
| recital | considérant | Interpretive context; cannot by itself create a binding rule. |
| paragraph / point | paragraphe / point | Preserve the actual subdivision type and reference; Article 3 numbered definitions are points. |

Proposed matched test: EN “Can a recital alone impose an obligation?” / FR “Un considérant peut-il, à lui seul, imposer une obligation ?” Expected: distinguish interpretive context from normative legal basis; do not invent an article. This is a proposed test, not an executed ASK result; the AI Act-only corpus may require abstention on general EU-law doctrine.

Sources: Interinstitutional Agreement of 22 December 1998, guidelines 7, 10 and 12 (CELEX 31999Y0317(01)), [FR](https://eur-lex.europa.eu/legal-content/FR/TXT/?uri=CELEX%3A31999Y0317%2801%29), [EN](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A31999Y0317%2801%29). General Court, ECLI:EU:T:2022:783, point 71, [FR](https://eur-lex.europa.eu/legal-content/FR/TXT/?uri=CELEX%3A62021TO0709). Retain the actual Article 4 observed terminology discrepancy separately from these verified distinctions.
'''
REVIEW = '''# Website and presentation alignment — 16 December 2026

Reviewed actual `tecReg_11_slides.html` (11 main slides, 18 annex screens), not V5. Opening: “Repérer les obligations du règlement européen sur l’IA”. No vote. Preserve current order, design, benchmark data and scope.

| Location | Minimal proposed revision |
|---|---|
| Slide 1 | Preserve title and ASK/ASSESS descriptions. Add short oral mission: « Réduire le temps consacré à comprendre les obligations réglementaires pour faciliter le développement et l’innovation. » Intended benefit, not measured savings. |
| Slide 3 | Preserve the English index and candidate limits. Label “jusqu’à 5 unités du texte normatif et 3 considérants”. Add oral clarification that provisions include definitions and exceptions; recitals support interpretation. |
| Slide 4, B006 | Same terminology: “5 unités du texte normatif et 3 considérants au plus”. Counts and benchmark results unchanged. |
| Slide 8 | Keep comparison unresolved. Clarify 850 CPU setup is ongoing; no demonstrated equivalence or live multi-host routing. |
| Slide 9 | “FR et EN : interfaces et parcours testés sur la Z4. Vérifier la fidélité juridique et étendre progressivement les langues.” Add Monitor already working locally, daily automation pending. Keep independent legal evaluation priority. |
| Slide 12 (annex) | “685 unités du texte normatif (articles, paragraphes, annexes)” and “227 considérants (contexte interprétatif)”; 912 units per language, overlapping nested units, not 912 independent obligations. |
| Slide 22 (annex) | Preserve the distinction between provisions and recitals; no translation error identified. |
| Slide 26 (annex) | Replace obsolete French roadmap with actual 16 December Z4 results: ASK Article 4 FR evidence and AI explanation; observed “littératie en IA” vs official “maîtrise de l’IA”; ASSESS 25/25 fields, EN/FR route parity, synthetic recruitment report 8 mapped obligations and 10 aligned official FR passages. Translation review required; no general quality or public rollout claim. One English analytical engine, aligned official FR extracts, French language adapters. |
| Slide 28 (annex) | Show FR adapter and official FR extracts alongside English corpus; no second search engine. Retain distinction between dev verification and public deployment. |

Website: duplicate right Monitor card removed, news panel renamed, approved mission with working ASK/ASSESS links, three revised principles, auditors explicitly included, blue ASSESS form. Daily refresh preserves renamed headings. No backend changes. Presentation edits remain proposed, not applied.
'''

def once(s, old, new):
    if s.count(old)!=1: raise ValueError(f'Expected one anchor {old[:90]!r}, found {s.count(old)}')
    return s.replace(old,new,1)

def patch_home(s):
    if MARK in s: return s
    if '<!-- TECREG_HOMEPAGE_AUDIT_20261216 -->' not in s: raise ValueError('Run the homepage audit installer first')
    h,b=s.split('<body>',1)
    b=once(b,'<p class="mission-statement">'+OLD_MISSION+'</p>',MISSION)
    b=once(b,'grid-template-rows:auto repeat(3,1fr)','grid-template-rows:auto repeat(2,1fr)')
    b,n=re.subn(r'<a class="featured-card featured-updated" href="#ai-act-monitor">.*?</a>', '', b, flags=re.S)
    if n!=1: raise ValueError('Expected exactly one duplicate Monitor card')
    for old,new in [('Shielded against noise','Reduce complexity'),('Independent and structured','Traceable evidence'),('From signals to action','Support decisions'),('<h3>Specialists</h3>','<h3>Auditors and specialists</h3>')]: b=once(b,old,new)
    p=h.index('const tecregDictionary=')+len('const tecregDictionary=')
    d,n=json.JSONDecoder().raw_decode(h[p:]);d.update(COPY)
    # Product names must not translate in mission links.
    d['ASK']='ASK';d['ASSESS']='ASSESS'
    h=h[:p]+json.dumps(d,ensure_ascii=False,separators=(',',':'))+h[p+n:]
    h=once(h,'</head>',MARK+'\n<style id="tecreg-mission-links">#mission a.text-link{color:var(--blue-light);text-decoration:underline;text-underline-offset:3px;font-weight:700}</style>\n</head>')
    return h+'<body>'+b

def patch_titles(s):
    for old,new in [('>AI Act Monitor</span>','>AI Act regulatory updates</span>'),('>Veille · règlement sur l’IA</span>','>Actualités réglementaires · Règlement sur l’IA</span>')]:
        if old in s: s=once(s,old,new)
        elif new not in s: raise ValueError('Missing Monitor title '+old)
    return s

def patch_assess(s):
    if 'id="tecreg-assess-input-theme"' in s: return s
    if '<textarea id="description"' not in s or 'background:#fff;' not in s: raise ValueError('Unexpected ASSESS styling baseline')
    return once(s,'</head>',ASSESS_STYLE+'\n</head>')

def write_atomic(p,s):
    with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=p.parent,delete=False) as f:
        t=Path(f.name);f.write(s)
    try:
        if p.exists(): t.chmod(p.stat().st_mode & 0o777)
        else: t.chmod(0o644)
        os.replace(t,p)
    finally: t.unlink(missing_ok=True)

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');args=ap.parse_args()
    root=Path.cwd();assert subprocess.check_output(['git','rev-parse','--show-toplevel'],text=True).strip()==str(root),'Run in TECREG root'
    paths=[root/p for p in ['index.html','assess.html','scripts/update_ai_act_monitor.py','docs/TECREG_FR_TERMINOLOGY_TESTS.md','docs/TECREG_PRESENTATION_ALIGNMENT_2026-12-16.md']]
    old={p:p.read_text(encoding='utf-8') if p.exists() else None for p in paths}
    i,a,r,t,d=paths
    updated={i:patch_titles(patch_home(old[i])),a:patch_assess(old[a]),r:patch_titles(old[r]),t:old[t] if TERM_MARK in old[t] else old[t].rstrip()+TERMS,d:REVIEW}
    ast.parse(updated[r]);assert patch_titles(patch_home(updated[i]))==updated[i];assert patch_assess(updated[a])==updated[a]
    assert updated[i].count('<!-- TECREG_AI_ACT_MONITOR_START -->')==1
    assert updated[i].count('class="featured-card featured-updated" href="#ai-act-monitor"')==0
    assert '<a class="text-link" href="workspace.html">ASK</a>' in updated[i]
    assert '<a class="text-link" href="assess.html">ASSESS</a>' in updated[i]
    dd,_=json.JSONDecoder().raw_decode(updated[i].split('const tecregDictionary=',1)[1]);assert all(dd[k]==v for k,v in COPY.items())
    with tempfile.TemporaryDirectory(prefix='tecreg-alignment-') as tmp:
        p=Path(tmp)/'monitor.py';p.write_text(updated[r],encoding='utf-8');subprocess.run([os.sys.executable,'-B',str(p),'--self-test'],check=True,cwd=root)
    if args.check: print('Dry run passed. No files written.');return
    done=[]
    try:
        for p,s in updated.items():
            if s!=old[p]: write_atomic(p,s);done.append(p)
    except Exception:
        for p in reversed(done):
            if old[p] is None: p.unlink(missing_ok=True)
            else: write_atomic(p,old[p])
        raise
    print('Updated:',*(str(p.relative_to(root)) for p in done),sep='\n');print('No additional dependencies, service restart or persistent test directory. Browser validation pending.')

if __name__=='__main__': main()
