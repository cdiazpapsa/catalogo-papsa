"""Liga allermuir.html con las claves de Cerulean (pricebook 2026 V6 completo, CSV de 5 columnas).
- Cada tarjeta lleva en su ficha la descripción en español y TODAS sus claves de Cerulean (grados de tela, acabados), sin precios.
- Agrega tarjetas para claves base de Cerulean que no estaban en el catálogo; quita MEDTB11/12 (ahora MTEMEDTB11/12).
Uso: python3 tools/allermuir_cerulean.py <csv> <guia_v6.pdf>
Después: python3 tools/build_hubs.py && python3 tools/brand_2026.py"""
import csv, re, json, sys, os, io, base64, collections, html as H
import pymupdf
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
rows = list(csv.DictReader(open(sys.argv[1], encoding='utf-8-sig'))); d = pymupdf.open(sys.argv[2])
h = open(R + 'allermuir.html', encoding='utf-8').read()
CARD = r'\n        <div id="p-[^"]+" class="card"[^>]*>.*?\n        </div>'
# 1) quitar claves renombradas
for c in ('MEDTB11', 'MEDTB12'):
    h = re.sub(r'\n        <div id="p-[^"]+" class="card"[^>]*>(?:(?!\n        </div>).)*?class="clave">' + c + r'<.*?\n        </div>', '', h, flags=re.S)
cat = set(re.findall(r'class="clave">([^<]*)<', h))
def base(p):
    q = p
    while True:
        if q in cat: return q
        if '-' not in q: return None
        q = q.rsplit('-', 1)[0]
# 2) tarjetas nuevas para claves base que faltan
m = re.search(r'(<script id="imgdata" type="application/json">)(.*?)(</script>)', h, re.S); imgs = json.loads(m.group(2))
fam_img = {}
for blk in re.findall(CARD, h, re.S):
    f = re.search(r'class="nombre">([^<]*)<', blk).group(1); i = re.search(r'data-i="(\d+)"', blk)
    if i and f not in fam_img: fam_img[f] = int(i.group(1))
def crop(name):
    for pg in d:
        if re.search(r'\n' + re.escape(name) + r'\s*\n', pg.get_text()) and pg.get_image_info():
            best = max((pymupdf.Rect(x['bbox']) & pg.rect for x in pg.get_image_info()), key=lambda r: r.get_area())
            im = Image.open(io.BytesIO(pg.get_pixmap(dpi=150, clip=best).tobytes('png'))).convert('RGB'); im.thumbnail((480, 480))
            b = io.BytesIO(); im.save(b, 'JPEG', quality=82); imgs.append('data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode())
            return len(imgs) - 1
SECFAM = {}
for sid in re.findall(r'<div class="section" id="(ALLERMUIR_[A-Z_]+)"', h):
    s = h.find(f'id="{sid}"'); e = h.find('<div class="section"', s + 10); e = e if e > 0 else len(h)
    for f in re.findall(r'class="nombre">([^<]*)<', h[s:e]): SECFAM.setdefault(f, sid)
newb = collections.OrderedDict()
for r in rows:
    if base(r['Part Number']) is None:
        b = re.sub(r'-(G\d+|G[A-Z])$', '', r['Part Number']); newb.setdefault(b, r)
added = []
for b, r in newb.items():
    parts = r['Catalog Code'].split(' | '); fam = parts[0]; model = ' · '.join(p for p in parts[1:] if not p.startswith('Gdo'))
    i = fam_img.get(fam)
    if i is None: i = crop(fam); fam_img[fam] = i
    sid = SECFAM.get(fam, 'ALLERMUIR_CHAIRS_STOOLS')
    imgh = f'<img data-i="{i}" alt="{H.escape(b)}" loading="lazy">' if i is not None else '<div class="no-img">—</div>'
    card = (f'\n        <div id="p-{re.sub(r"[^A-Za-z0-9-]", "-", b)}" class="card" data-pg="0">\n          <div class="card-img">{imgh}</div>\n          <div class="card-body">\n'
            f'            <span class="grupo-badge grupo-alm">ALL</span>\n            <div class="nombre">{H.escape(fam)}</div>\n'
            f'            <div class="clave">{H.escape(b)}<button class="cp" data-clave="{H.escape(b)}" title="Copiar clave">⧉</button></div>\n'
            f'            <div class="dims">{H.escape(model)}</div>\n          </div>\n        </div>')
    s = h.find(f'id="{sid}"'); e = h.find('<div class="section"', s + 10); e = e if e > 0 else h.find('<p class="pie-vigencia">', s)
    same = [mm for mm in re.finditer(CARD, h[s:e], re.S) if f'class="nombre">{H.escape(fam)}<' in mm.group(0)]
    allc = list(re.finditer(CARD, h[s:e], re.S)); pos = s + (same[-1] if same else allc[-1]).end()
    h = h[:pos] + card + h[pos:]; cat.add(b); added.append((b, fam, model))
h = re.sub(r'(<script id="imgdata" type="application/json">)(.*?)(</script>)', lambda mm: mm.group(1) + json.dumps(imgs) + mm.group(3), h, count=1, flags=re.S)
# 3) claves de Cerulean en cada tarjeta
g = collections.defaultdict(list)
for r in rows: g[base(r['Part Number'])].append(r)
def feats(c):
    rs = g.get(c)
    if not rs: return ''
    desc = rs[0]['Part Description']
    tr = ''.join(f'<tr><td>{H.escape(" · ".join(r["Catalog Code"].split(" | ")[1:]) or c)}</td><td>{H.escape(r["Part Number"])}</td></tr>' for r in rs)
    return (f'<div class="feats"><b>Descripción</b><div class="ds">{H.escape(desc)}</div>'
            f'<div class="claves"><b>Claves Cerulean ({len(rs)})</b><div class="cl-wrap"><table>{tr}</table></div></div></div>')
def addf(mm):
    blk = re.sub(r'\n            <div class="feats">.*?</div></div></div></div>', '', mm.group(0), flags=re.S)
    c = re.search(r'class="clave">([^<]*)<', blk).group(1); f = feats(c)
    return blk.replace('\n          </div>\n        </div>', ('\n            ' + f if f else '') + '\n          </div>\n        </div>', 1) if f else blk
h = re.sub(CARD, addf, h, flags=re.S)
# 4) estilo y ficha
CSS = ('<style id="hw-ficha-feats">.card .feats{display:none}#f-feats{margin-top:10px;padding-top:10px;border-top:1px solid var(--border);font-size:.82rem;line-height:1.45;color:var(--petrol,#001D34)}'
       '#f-feats:empty{display:none}#f-feats b{display:block;font-size:.62rem;letter-spacing:.1em;text-transform:uppercase;color:#4D6171;margin-bottom:4px}'
       '#f-feats .ds{margin-bottom:10px}#ficha:has(#f-feats:not(:empty)) .ficha-img img{max-height:30vh}'
       '.claves{margin-top:10px}.claves .cl-wrap{max-height:340px;overflow:auto;border-top:1px solid #BFC6CC}.claves table{width:100%;border-collapse:collapse;font-size:.72rem}'
       '.claves td{padding:4px 6px;border-bottom:1px solid #E6E7E8;vertical-align:top}.claves td:last-child{white-space:nowrap;color:#001D34;font-weight:600}.claves td:first-child{color:#4D6171}</style>')
h = re.sub(r'<style id="hw-ficha-feats">.*?</style>', '', h, flags=re.S).replace('</head>', CSS + '</head>', 1)
if 'id="f-feats"' not in h:
    h = h.replace("'<div class=\"ficha-dims\" id=\"f-dims\"></div>' +", "'<div class=\"ficha-dims\" id=\"f-dims\"></div>' +   '<div id=\"f-feats\"></div>' +", 1)
    h = re.sub(r"(document\.getElementById\('f-dims'\)\.textContent = [^;]*;)", r"\1   document.getElementById('f-feats').innerHTML = card.querySelector('.feats')?.innerHTML || '';", h, count=1)
# contadores
def fixcount(mm):
    sid = mm.group(1); s = h.find(f'id="{sid}"'); e = h.find('<div class="section"', s + 10); e = e if e > 0 else len(h)
    return mm.group(0).split('<span class="section-count">')[0] + f'<span class="section-count">{len(re.findall(r"<div id=\"[^\"]+\" class=\"card\"", h[s:e]))} productos'
h = re.sub(r'<div class="section" id="(ALLERMUIR_[A-Z_]+)".*?<span class="section-count">\d+ productos', fixcount, h, flags=re.S)
open(R + 'allermuir.html', 'w', encoding='utf-8').write(h)
total = len(re.findall(r'<div id="[^"]+" class="card"', h))
# portada: buscador y contadores
x = open(R + 'index.html', encoding='utf-8').read()
a = x.find('<script id="idx" type="application/json">') + len('<script id="idx" type="application/json">'); bb = x.find('</script>', a)
ix = [r for r in json.loads(x[a:bb]) if not (r['p'] == 'ALLERMUIR' and r['c'] in ('MEDTB11', 'MEDTB12'))]
for b, fam, model in added:
    ix.append({'p': 'ALLERMUIR', 'id': 'p-' + re.sub(r'[^A-Za-z0-9-]', '-', b), 't': f'{fam} {model}'.lower(), 'n': fam, 'c': b, 'd': model[:40]})
x = x[:a] + json.dumps(ix, ensure_ascii=False) + x[bb:]
x = re.sub(r'Buscar en los [\d,]+', f'Buscar en los {len(ix):,}', x)
open(R + 'index.html', 'w', encoding='utf-8').write(x)
S = json.load(open(R + 'tools/split_summary.json')); S['allermuir'][1] = total; json.dump(S, open(R + 'tools/split_summary.json', 'w'), ensure_ascii=False, indent=1)
import glob
for f in glob.glob(R + '*.html'):
    t = open(f, encoding='utf-8').read(); t2 = re.sub(r'(href="allermuir\.html">Allermuir<span class="pi-n">)\d+', rf'\g<1>{total}', t)
    if t2 != t: open(f, 'w', encoding='utf-8').write(t2)
sin = sorted(c for c in cat if c not in g)
json.dump({'agregadas': added, 'sin_cerulean': sin, 'total': total, 'claves_ligadas': sum(len(v) for k, v in g.items() if k)}, open('/home/claude/work/alm/cer.json', 'w'), ensure_ascii=False, indent=1)
print('tarjetas', total, 'agregadas', len(added), 'claves ligadas', sum(len(v) for k, v in g.items() if k), 'tarjetas sin Cerulean', len(sin))
