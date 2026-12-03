"""Haworth Seating: quita las medidas de las tarjetas del Catálogo de Producto y muestra la clase de tapiz
como Generic Code (ej. "Generic Code ZD1"). Los ajustes a elegir (.feats) se ocultan en la tarjeta y se
muestran en la ficha al dar clic. Idempotente. Uso: python3 -I tools/hws_dims.py"""
import re, json, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FN, IX = f'{R}/hwseating.html', f'{R}/index.html'
MED = re.compile(r'^(Alto|Fondo|Ancho|Diámetro|Largo)\b|^[\d.]+\s*(?:”|"|&quot;)\s*\(\d+\s*mm\)(\s*[\d.]+\s*(?:”|"|&quot;)\s*\(\d+\s*mm\))*$', re.I)
def clean(d):
    out = []
    for t in (x.strip() for x in d.split(' · ')):
        if not t or MED.search(t): continue
        out.append(re.sub(r'^Clase\s+', 'Generic Code ', t))
    return ' · '.join(out)
s = open(FN).read(); cl = {}
def card(m):
    blk = m.group(0); cid = m.group(1)
    def dm(x):
        c = clean(x.group(1)); cl[cid] = c
        return f'<div class="dims">{c}</div>' if c else ''
    return re.sub(r'\n?\s*<div class="dims">(.*?)</div>', lambda x: ('\n            ' if x.group(0).startswith('\n') else '') + dm(x) if clean(x.group(1)) else (cl.__setitem__(cid, '') or ''), blk, count=1)
s = re.sub(r'<div id="(p-[^"]+)" class="card[^"]*"[^>]*>.*?</div>\s*</div>\s*</div>', card, s, flags=re.S)
# tarjetas agrupadas (cetcard): solo el Generic Code; las variantes se eligen en los ajustes
def solo_gc(m):
    return re.sub(r'<div class="dims">(.*?)</div>', lambda x: '<div class="dims">' + ' · '.join(t for t in x.group(1).split(' · ') if t.startswith('Generic Code')) + '</div>', m.group(0), count=1)
s = re.sub(r'<div id="p-[^"]+" class="card cetcard"[^>]*>.*?<div class="dims">.*?</div>', solo_gc, s, flags=re.S)
CSS = ('<style id="hw-ficha-feats">.card .feats{display:none}'
       '#f-feats{margin-top:10px;padding-top:10px;border-top:1px solid var(--border);font-size:.82rem;line-height:1.45;color:var(--petrol,#001D34)}'
       '#f-feats:empty{display:none}#f-feats b{display:block;font-size:.62rem;letter-spacing:.1em;text-transform:uppercase;color:#4D6171;margin-bottom:4px}'
       '#f-feats ul{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:3px}#f-feats li span{font-weight:600;margin-right:5px}'
       '#f-feats .gn{margin-top:6px;color:#4D6171;font-style:italic}'
       '#ficha:has(#f-feats:not(:empty)) .ficha-img img{max-height:30vh}</style>')
s = re.sub(r'<style id="hw-ficha-feats">.*?</style>', '', s, flags=re.S).replace('</head>', CSS + '</head>', 1)
a = "'<div class=\"ficha-dims\" id=\"f-dims\"></div>' +"
if 'id="f-feats"' not in s:
    assert s.count(a) == 1; s = s.replace(a, a + "\n  '<div id=\"f-feats\"></div>' +")
    b = "document.getElementById('f-dims').textContent = card.querySelector('.dims')?.textContent || '';"
    assert s.count(b) == 1; s = s.replace(b, b + "\n  document.getElementById('f-feats').innerHTML = card.querySelector('.feats')?.innerHTML || '';")
open(FN, 'w').write(s)
t = open(IX).read()
def row(m):
    r = json.loads(m.group(0))
    if r.get('id') in cl: r['d'] = cl[r['id']][:40]
    return json.dumps(r, ensure_ascii=False)
t = re.sub(r'\{"p": "HWSEATING", "id": "[^"]+", "t": "(?:[^"\\]|\\.)*", "n": "(?:[^"\\]|\\.)*", "c": "[^"]*", "d": "(?:[^"\\]|\\.)*"\}', row, t)
open(IX, 'w').write(t)
print('tarjetas', len(cl), 'sin texto', sum(1 for v in cl.values() if not v))
# conteo de productos de Haworth Seating en todas las páginas
import glob
n = len(re.findall(r'<div id="p-[^"]+" class="card', open(FN).read()))
for f in glob.glob(f'{R}/*.html'):
    x = open(f).read()
    y = re.sub(r'(href="hwseating\.html">Haworth \| Seating<span class="pi-n">)\d+(</span>)', lambda m: m.group(1) + str(n) + m.group(2), x)
    y = re.sub(r'(href="hwseating\.html">Catálogo de productos<span class="ptab-n">)\d+(</span>)', lambda m: m.group(1) + str(n) + m.group(2), y)
    if y != x: open(f, 'w').write(y)
print('productos Haworth Seating:', n)
