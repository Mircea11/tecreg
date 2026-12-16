#!/usr/bin/env python3
"""Reuse the approved local tecReg parrot preview; no server or gateway changes.
Run from ~/TecReg using .venv/bin/python (Pillow required). --choose N selects
an image from the gallery if the preview has multiple possible parrot assets.
"""
import argparse
import base64
import io
import re
import subprocess
from html.parser import HTMLParser
from pathlib import Path
from PIL import Image, ImageOps

ROOT = Path.cwd()
PAGES = ('index.html', 'workspace.html', 'assess.html')
ASSETS = ('favicon.ico', 'favicon.png', 'assets/tecreg-parrot.png')
MARKER = 'TECREG_BRAND_20261216'


def git(*args):
    return subprocess.check_output(['git', *args], text=True).strip()


class Images(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.labels = {}

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ('img', 'link'):
            src = a.get('src') or a.get('href') or ''
            if src.startswith('data:image/'):
                self.labels[src] = ' '.join(a.get(k, '') or '' for k in ('alt','class','id','title','rel'))


def candidates(html):
    p = Images(); p.feed(html)
    found = []
    for match in dict.fromkeys(re.findall(r'data:image/[\w.+-]+;base64,[A-Za-z0-9+/=\r\n]+', html)):
        src = match.rstrip('\r\n')
        try:
            im = Image.open(io.BytesIO(base64.b64decode(src.split(',', 1)[1]))).convert('RGBA')
            # Bound decoding and inspect the thumbnail, not the full image.
            small = im.copy(); small.thumbnail((100, 100))
            pixels = [v for v in small.getdata() if v[3] > 64]
            green = sum(g > 1.15*r and g > 1.13*b and g > 65 for r,g,b,a in pixels)/max(1,len(pixels))
            label = p.labels.get(src, '')
            tagged = bool(re.search(r'parrot|perroquet|origami|brand|logo|icon', label, re.I))
            found.append((im, label, green, tagged))
        except (ValueError, OSError):
            continue
    return found


def png_bytes(im):
    buf = io.BytesIO(); im.save(buf, format='PNG', optimize=True); return buf.getvalue()


def square(im, size):
    if im.getextrema()[3][0] < 255:
        bbox = im.getchannel('A').getbbox()
        if bbox: im = im.crop(bbox)
    fitted = ImageOps.contain(im, (round(size*.90), round(size*.90)), Image.Resampling.LANCZOS)
    out = Image.new('RGBA', (size,size), (0,0,0,0))
    out.alpha_composite(fitted, ((size-fitted.width)//2,(size-fitted.height)//2))
    return out


def patch(text, page, icon_uri, logo_uri):
    if MARKER in text:
        raise ValueError(f'{page}: branding already installed')
    if re.search(r'<link\b[^>]*\brel=["\'][^"\']*\bicon\b', text, re.I):
        raise ValueError(f'{page}: existing favicon declaration; review manually')
    if text.count('</head>') != 1: raise ValueError(f'{page}: expected exactly one head')
    favicon = ('<link rel="icon" type="image/x-icon" href="favicon.ico">\n' if page=='index.html' else '')
    favicon += f'<link rel="icon" type="image/png" sizes="64x64" href="{icon_uri}">\n'
    if page=='index.html': favicon += '<link rel="apple-touch-icon" href="favicon.png">\n'
    styles = ('<style>.brand .tecreg-parrot{width:34px;height:34px;object-fit:contain;vertical-align:middle;'
              'margin-right:7px;display:inline-block;flex:none}.brand{white-space:nowrap}</style>\n')
    text = text.replace('</head>', f'<!-- {MARKER} -->\n'+favicon+styles+'</head>',1)
    pat = r'(<a\s+class="brand"[^>]*>\s*)(<span class="brand-tec">)'
    image = f'<img class="tecreg-parrot" src="{logo_uri}" alt="" width="34" height="34">'
    text,n = re.subn(pat,lambda m:m[1]+image+m[2],text,count=1)
    if n!=1: raise ValueError(f'{page}: brand markup not found')
    return text


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--choose', type=int, help='candidate number (1-based)')
    ap.add_argument('--preview-only', action='store_true')
    args=ap.parse_args()
    if git('rev-parse','--show-toplevel') != str(ROOT): raise SystemExit('Run from ~/TecReg.')
    if git('branch','--show-current') != 'assess-progressive-20261209': raise SystemExit('Unexpected branch. No changes.')
    if git('status','--porcelain','--',*PAGES,*ASSETS): raise SystemExit('Branding files have local changes. No files overwritten.')
    if any((ROOT/p).exists() for p in ASSETS): raise SystemExit('An asset already exists. No files overwritten.')
    preview=ROOT/'tests/tecReg_Logo_preview.html'
    if not preview.is_file(): raise SystemExit(f'Missing {preview}')
    imgs=candidates(preview.read_text(encoding='utf-8'))
    gallery=Path.home()/'.cache/tecreg-brand-20261216'; gallery.mkdir(parents=True,exist_ok=True)
    for i,(im,label,green,tagged) in enumerate(imgs,1):
        square(im,256).save(gallery/f'candidate-{i}.png')
        print(f'{i}: {im.width}x{im.height}; green={green:.1%}; label={label[:100]}')
    print('Preview images:', gallery)
    if not imgs: raise SystemExit('No supported embedded raster image found. No changes.')
    if args.preview_only: return
    named=[i for i,(_,label,g,t) in enumerate(imgs) if re.search(r'parrot|perroquet|origami',label,re.I)]
    green=[i for i,(_,label,g,t) in enumerate(imgs) if g>=.08]
    if args.choose is not None:
        if not 1<=args.choose<=len(imgs): raise SystemExit('Invalid candidate number. No changes.')
        idx=args.choose-1
    elif len(named)==1: idx=named[0]
    elif len(green)==1: idx=green[0]
    else:
        raise SystemExit('Selection ambiguous. View the candidate images and rerun with --choose N. No changes.')
    im=imgs[idx][0]
    logo=square(im,128); icon=square(im,64); touch=square(im,180)
    icon_uri='data:image/png;base64,'+base64.b64encode(png_bytes(icon)).decode('ascii')
    logo_uri='data:image/png;base64,'+base64.b64encode(png_bytes(logo)).decode('ascii')
    # Validate all HTML transformations before writing any file.
    edited={p:patch((ROOT/p).read_text(encoding='utf-8'),p,icon_uri,logo_uri) for p in PAGES}
    ico=io.BytesIO(); square(im,128).save(ico,format='ICO',sizes=[(16,16),(32,32),(48,48),(64,64)])
    output={'favicon.ico':ico.getvalue(),'favicon.png':png_bytes(touch),'assets/tecreg-parrot.png':png_bytes(logo)}
    for p,s in edited.items(): (ROOT/p).write_text(s,encoding='utf-8')
    for p,b in output.items(): (ROOT/p).write_bytes(b)
    print(f'Applied candidate {idx+1} to homepage, ASK and ASSESS. No services restarted.')
    print(git('diff','--stat')); print(git('status','--short','--',*PAGES,*ASSETS))
    print('Review http://127.0.0.1:8002/ and the two application pages before committing.')

if __name__=='__main__': main()
