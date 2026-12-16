#!/usr/bin/env python3
"""TECREG homepage Monitor: bounded official-source discovery, no AI calls."""
import argparse
import datetime as dt
import html
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import tempfile
from urllib.parse import urljoin, urlsplit
from urllib.request import build_opener, HTTPRedirectHandler, Request

HOST = 'digital-strategy.ec.europa.eu'
BASE = 'https://' + HOST
LISTINGS = [BASE + '/en/news', BASE + '/en/consultations',
            BASE + '/en/related-content?topic=119']
ARTICLE = re.compile(r'^/(en|fr)/(news|consultations|library)/[a-z0-9][a-z0-9-]+/?$')
RELEVANT = re.compile(r'\bAI Act\b|\bAI Omnibus\b|artificial intelligence act|nudification|prohibited (?:AI )?practices|(?:AI|artificial intelligence).*transparency obligations|transparency obligations.*(?:AI|artificial intelligence)', re.I)
START = '<!-- TECREG_AI_ACT_MONITOR_START -->'
END = '<!-- TECREG_AI_ACT_MONITOR_END -->'
ANCHOR = '<p class="hero-description">Explore European technology legislation and prepare evidence-supported preliminary assessments of AI systems.</p>'
SEED = {'schema': 1, 'checked_on': '2026-12-16', 'check_method': 'manual_verified_sources', 'items': [
    {'published': '2026-12-02', 'kind': 'news', 'title_en': 'EU ban on AI nudification apps takes effect', 'title_fr': 'Entrée en application de l’interdiction des applications de dénudation par IA', 'fr_origin': 'editorial', 'url': BASE + '/en/news/eu-ban-ai-nudification-apps-starts-apply', 'url_fr': BASE + '/fr/news/eu-ban-ai-nudification-apps-starts-apply'},
    {'published': '2026-12-02', 'kind': 'consultations', 'title_en': 'Draft guidelines on new prohibited practices: public consultation', 'title_fr': 'Projet de lignes directrices sur les nouvelles pratiques interdites : consultation publique', 'fr_origin': 'editorial', 'url': BASE + '/en/consultations/consultation-draft-guidelines-prohibited-practices-ai-systems-generating-non-consensual-intimate', 'url_fr': BASE + '/fr/consultations/consultation-draft-guidelines-prohibited-practices-ai-systems-generating-non-consensual-intimate', 'closing': '2027-01-08'}]}

def official(url, article=False):
    p = urlsplit(url)
    return (p.scheme == 'https' and p.netloc == HOST and not p.fragment
            and (not article or (ARTICLE.fullmatch(p.path) is not None and not p.query)))

class SafeRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not official(newurl):
            raise ValueError('Refusing redirect outside the official Commission site')
        return super().redirect_request(req, fp, code, msg, headers, newurl)

def fetch(url):
    if not official(url): raise ValueError('Unapproved source URL')
    with build_opener(SafeRedirect()).open(Request(url, headers={'User-Agent':'TECREG-Monitor/1.0 (daily official publication check)', 'Accept':'text/html'}), timeout=12) as res:
        if not official(res.geturl()): raise ValueError('Unexpected final URL')
        if res.headers.get_content_type() != 'text/html': raise ValueError('Expected HTML')
        raw = res.read(5_000_001)
        if len(raw) > 5_000_000: raise ValueError('Response exceeds limit')
        return raw.decode(res.headers.get_content_charset() or 'utf-8', errors='replace')

class Page(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.links=[]; self.text=[]; self.h1=[]; self.in_h1=False; self.href=None; self.label=[]; self.skip=0
        self.feed(source)
    def handle_starttag(self, tag, attrs):
        if tag in ('script','style'): self.skip += 1
        if tag == 'h1': self.in_h1 = True
        if tag == 'a': self.href = dict(attrs).get('href'); self.label=[]
    def handle_endtag(self, tag):
        if tag in ('script','style') and self.skip: self.skip -= 1
        if tag == 'h1': self.in_h1=False
        if tag == 'a' and self.href:
            self.links.append((self.href,' '.join(' '.join(self.label).split())))
            self.href=None; self.label=[]
    def handle_data(self, data):
        if self.skip: return
        self.text.append(data)
        if self.in_h1: self.h1.append(data)
        if self.href: self.label.append(data)
    @property
    def title(self): return ' '.join(' '.join(self.h1).split())
    @property
    def body(self): return ' '.join(' '.join(self.text).split())

MONTHS = ['January','February','March','April','May','June','July','August','September','October','November','December']
DATE_PATTERN = r'(\d{1,2})\s+(' + '|'.join(MONTHS) + r')\s+(20\d{2})'
def labelled_date(text, label):
    m = re.search(r'\b' + label + r'\s*:?\s*' + DATE_PATTERN, text, re.I)
    if not m: return None
    return dt.date(int(m[3]), MONTHS.index(m[2].capitalize())+1, int(m[1])).isoformat()

def article_links(page):
    out = {}
    for path, title in page.links:
        url = urljoin(BASE, path)
        if official(url, True) and urlsplit(url).path.startswith('/en/') and title and RELEVANT.search(title):
            out[url] = title
    return out

def collect(url, today):
    p = Page(fetch(url))
    published = labelled_date(p.body, 'Publication')
    if not published or not p.title: raise ValueError('Missing explicit publication date or headline: '+url)
    if not (RELEVANT.search(p.title) or RELEVANT.search(p.body[:3500])): return None
    if dt.date.fromisoformat(published) > today: raise ValueError('Unexpected future publication date')
    item = {'published':published,'kind':urlsplit(url).path.split('/')[2], 'title_en':p.title,'url':url}
    closing = labelled_date(p.body,'Closing')
    if item['kind']=='consultations' and closing: item['closing']=closing
    # The Commission may supply eTranslation. Never label that as authentic legal text.
    fr = url.replace('/en/', '/fr/', 1)
    try:
        page = Page(fetch(fr))
        if page.title and page.title != p.title:
            item.update(title_fr=page.title, url_fr=fr, fr_origin='commission_page')
    except (OSError, ValueError): pass
    return item

def validate(data):
    if data['schema']!=1: raise ValueError('Unknown snapshot schema')
    dt.date.fromisoformat(data['checked_on'])
    seen=set()
    for i in data['items']:
        if not official(i['url'],True) or not urlsplit(i['url']).path.startswith('/en/') or i['url'] in seen:
            raise ValueError('Invalid or duplicate original source')
        seen.add(i['url']); dt.date.fromisoformat(i['published'])
        if i['kind'] not in {'news','consultations','library'} or not isinstance(i['title_en'],str) or not i['title_en'].strip(): raise ValueError('Invalid headline')
        if 'closing' in i: dt.date.fromisoformat(i['closing'])
        if 'url_fr' in i and (not official(i['url_fr'],True) or urlsplit(i['url_fr']).path.replace('/fr/','/en/',1)!=urlsplit(i['url']).path): raise ValueError('Invalid French counterpart')
    return data

def refresh(previous):
    today=dt.date.today()
    candidates={}
    for url in LISTINGS:
        page=Page(fetch(url))
        if not page.title or not any(official(urljoin(BASE,p),True) for p,_ in page.links):
            raise ValueError('Unexpected listing format: '+url)
        candidates.update(article_links(page))
    # Never discard the existing list on incomplete discovery or a failed source.
    # Existing verified headlines remain, and at most eight new detail pages are checked.
    prior={x['url']:x for x in previous['items']}
    for url in list(candidates)[:8]:
        new=collect(url,today)
        if new:
            if url in prior and prior[url].get('fr_origin')=='editorial':
                new.update({k:v for k,v in prior[url].items() if k in ('title_fr','url_fr','fr_origin')})
            prior[url]=new
    if not prior: raise ValueError('No verified headlines; retaining previous snapshot')
    items=sorted(prior.values(),key=lambda i:(i['published'],i['url']),reverse=True)[:3]
    return validate({'schema':1,'checked_on':today.isoformat(),'check_method':'bounded_official_listing_scan','items':items})

def esc(s): return html.escape(str(s),quote=True)
def short(s): return s if len(s)<=150 else s[:147].rsplit(' ',1)[0]+'…'

def render(data):
    validate(data)
    d=data['checked_on']; out=[START, '''<style>
.hero-main{display:flex;flex-direction:column}
.hero-main .hero-content{display:flex;flex-direction:column;flex:1}
.hero-main .hero-description{margin-bottom:20px}
.tecreg-monitor{margin-top:auto;padding:12px 15px;border:1px solid rgba(151,192,218,.35);border-radius:10px;background:rgba(7,22,39,.79);max-width:670px;color:#e4eef9;font-size:13px;line-height:1.4}
.tecreg-monitor h2{font-size:16px;margin:0 0 5px;color:#d0f0b5}.tecreg-monitor ul{list-style:none;padding:0;margin:6px 0}.tecreg-monitor li{margin:5px 0}.tecreg-monitor a{color:#d9ecff;text-decoration:underline;text-underline-offset:2px}.tecreg-monitor time,.tecreg-monitor small{color:#b4cadf;font-size:12px}.tecreg-monitor [lang=fr]{display:none}html[lang=fr] .tecreg-monitor [lang=en]{display:none}html[lang=fr] .tecreg-monitor [lang=fr]{display:initial}.tecreg-monitor .monitor-language{font-size:11px}
</style><section class="tecreg-monitor" id="ai-act-monitor" aria-label="AI Act Monitor"><h2><span lang="en">AI Act regulatory updates</span><span lang="fr">Actualités réglementaires · Règlement sur l’IA</span></h2>''']
    out.append(f'<small><span lang="en">Sources checked: {esc(d)} · Recent publications, not a live feed</span><span lang="fr">Sources vérifiées : {esc(d)} · Publications récentes, pas un flux en direct</span></small><ul>')
    for i in data['items'][:3]:
        pub=esc(i['published']); url=esc(i['url']); en=esc(short(i['title_en'])); fr=esc(short(i.get('title_fr',i['title_en'])))
        label_en='Consultation' if i['kind']=='consultations' else 'Publication'
        label_fr='Consultation' if i['kind']=='consultations' else 'Publication'
        out.append(f'<li><time datetime="{pub}">{pub}</time> · <span lang="en"><a href="{url}" target="_blank" rel="noopener noreferrer">{en}</a> <small>({label_en})</small></span><span lang="fr"><a href="{url}" target="_blank" rel="noopener noreferrer">{fr}</a> <small>({label_fr}; source EN)</small>')
        if 'title_fr' not in i: out.append(' <small>— titre original anglais</small>')
        elif i.get('fr_origin')=='commission_page': out.append(' <small>— titre de la page FR de la Commission, traduction possible</small>')
        if i.get('url_fr'): out.append(f' · <a href="{esc(i["url_fr"])}" target="_blank" rel="noopener noreferrer">FR</a>')
        out.append('</span>')
        if 'closing' in i:
            close=esc(i['closing']); out.append(f' <small><span lang="en">· closes {close}</span><span lang="fr">· clôture {close}</span></small>')
        out.append('</li>')
    out.append('</ul><small><span lang="en">Source: European Commission</span><span lang="fr">Source : Commission européenne</span></small></section>\n'+END)
    return '\n'.join(out)

def update_html(source, data, install=False):
    block=render(data)
    if START in source or END in source:
        if source.count(START)!=1 or source.count(END)!=1 or source.index(END)<source.index(START): raise ValueError('Invalid monitor markers')
        return source[:source.index(START)]+block+source[source.index(END)+len(END):]
    if not install or source.count(ANCHOR)!=1: raise ValueError('Missing unique homepage anchor; no change made')
    source = source.replace(ANCHOR,ANCHOR+'\n'+block,1)
    # Activate the existing Monitor card without changing its translated description.
    card = '<a class="featured-card featured-updated" href="#status"><div class="featured-content"><span class="featured-label">Planned</span>'
    replacement = '<a class="featured-card featured-updated" href="#ai-act-monitor"><div class="featured-content"><span class="featured-label">AI Act</span>'
    if source.count(card) == 1:
        source = source.replace(card, replacement, 1)
    return source

def atomic_write(path, text):
    path.parent.mkdir(parents=True,exist_ok=True)
    temp=None
    try:
        with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=path.parent,delete=False) as f:
            temp=Path(f.name); f.write(text)
        if path.exists(): temp.chmod(path.stat().st_mode & 0o777)
        else: temp.chmod(0o644)
        temp.replace(path)
    finally:
        if temp and temp.exists(): temp.unlink()

DOC = '''# TECREG — AI Act Monitor

Initial verified snapshot: 2026-12-16. The dated links are Commission publications, not new events on the day they are displayed. The consultation was published on 2 December 2026 and closes on 8 January 2027.

## Operation

- `python3 scripts/update_ai_act_monitor.py --self-test` — offline tests.
- `python3 scripts/update_ai_act_monitor.py --install` — insert initial panel once; no network request.
- `python3 scripts/update_ai_act_monitor.py --refresh` — bounded check of Commission news, consultations and AI topic listing; validate dates and exact source domain; update snapshot and embedded homepage panel. On failure before writing, retain the previous snapshot and report an error.
- `data/monitor/latest.json` is the dated snapshot; `index.html` embeds it so the public static site and local application do not require new asset routes.

The discovery rule is deliberately narrow; it is not exhaustive regulatory monitoring. Only the first listing pages and up to eight relevant detail pages are checked per run. It does not retrieve or modify the legal RAG corpus, execute inference, or send user data. French titles are editorial translations or Commission page titles (possibly eTranslation); the original English publication is linked. Dates are publication dates, not automatically inferred legal application dates.

A daily GitHub Actions schedule and public Pages publication are **not yet installed**. They require a separate verified deployment step. Do not schedule automatic edits to a shared development checkout. Preserve the existing GitHub Pages publishing method and test the refresh on the actual network first.
'''

def self_test():
    import unittest
    class Tests(unittest.TestCase):
        def test_date(self): self.assertEqual(labelled_date('Publication 02 December 2026 Closing: 08 January 2027','Publication'),'2026-12-02')
        def test_source(self):
            self.assertTrue(official(SEED['items'][0]['url'],True)); self.assertFalse(official('https://'+HOST+'.evil.example/en/news/ai-act',True))
        def test_discovery(self):
            page=Page('<h1>News</h1><a href="/en/news/ai-act-test">AI Act update</a><a href="https://evil.example/en/news/ai-act">AI Act</a><a href="/en/news/unrelated">Other news</a>')
            self.assertEqual(list(article_links(page)),[BASE+'/en/news/ai-act-test'])
        def test_escaping(self):
            from copy import deepcopy
            data=deepcopy(SEED); data['items'][0]['title_en']='<script>alert(1)</script>'
            self.assertNotIn('<script>',render(data)); self.assertIn('&lt;script&gt;',render(data))
        def test_patch(self):
            p=update_html('<main>'+ANCHOR+'</main>',SEED,True)
            self.assertEqual(p,update_html(p,SEED)); self.assertEqual(p.count(START),1)
        def test_missing_anchor(self):
            with self.assertRaises(ValueError): update_html('<main/>',SEED,True)
        def test_invalid_french(self):
            from copy import deepcopy
            data=deepcopy(SEED); data['items'][0]['url_fr']=BASE+'/fr/news/other'
            with self.assertRaises(ValueError): validate(data)
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(Tests)
    if not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful(): raise SystemExit(1)

def main():
    ap=argparse.ArgumentParser(description=__doc__); g=ap.add_mutually_exclusive_group(required=True)
    for action in ('install','refresh','self-test'): g.add_argument('--'+action,action='store_true')
    ap.add_argument('--root',type=Path,default=Path.cwd())
    args=ap.parse_args()
    if args.self_test: self_test(); return
    root=args.root.resolve(); index=root/'index.html'; snapshot=root/'data/monitor/latest.json'; doc=root/'docs/TECREG_AI_ACT_MONITOR.md'
    source=index.read_text(encoding='utf-8')
    if 'TECREG_BILINGUAL_UI_20261216' not in source: raise SystemExit('Bilingual homepage not found; no files written.')
    if args.install:
        if snapshot.exists() or START in source: raise SystemExit('Monitor already installed; use --refresh.')
        data=SEED
    else:
        data=refresh(validate(json.loads(snapshot.read_text(encoding='utf-8'))))
    updated=update_html(source,data,args.install)
    # Validate all content before writing either target. Each replacement is atomic.
    atomic_write(snapshot,json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    atomic_write(index,updated)
    if args.install and not doc.exists(): atomic_write(doc,DOC)
    print('Monitor snapshot:',data['checked_on'], '·',len(data['items']),'headlines')
    for i in data['items']: print(i['published'],i['title_en'])
    print('Updated:',index,'and',snapshot)
    print('No services restarted; no AI calls; daily scheduling not yet configured.')

if __name__=='__main__': main()
