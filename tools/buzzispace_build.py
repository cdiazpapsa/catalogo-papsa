"""Genera el catálogo de BuzziSpace (tier Best) a partir de tools/buzzispace_2027.json
(familias de la Recommended Retail Price List 2027 · USD, con dibujo de línea tomado del PDF).
- buzzispace.html: una tarjeta por familia del pricebook completo, con foto de producto de buzzi.space (tools/buzzispace_claves_2027.json, 5,097 claves,
  sin precios); en la ficha se listan modelos, materiales y TODAS las claves de la familia. Solo se publican las
  familias que están en el pricebook (las que faltan están por descontinuarse y se excluyen a propósito); las subfamilias de BuzziPicNic usan el dibujo de BuzziPicNic.
- buzzispace-acabados.html: 24 colecciones y 546 colores de buzzi.space/fabrics (fieltros, telas Gdo A–E, piel y cortinas),
  con miniatura y ficha técnica (tools/buzzispace_telas_2027.json y tools/buzzi_telas/).
- Registra el proveedor en split_summary, vigencias, lp/buzzispace/meta.json, portada, búsqueda y barras laterales.
Después: python3 tools/build_lp.py && python3 tools/build_hubs.py && python3 tools/brand_2026.py"""
import re, json, os, io, base64, html as H
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
P, KEY, LABEL, BADGE = 'buzzispace', 'BUZZISPACE', 'BuzziSpace', 'BZS'
PDF = 'pricelist2027_q1_usd_20261120.pdf'
PICNIC = {  # nombre de tarjeta de las subfamilias BuzziPicNic (tomado de la descripción del pricebook)
    'BuzziPicNic Desk Low Wood': 'Mesa de trabajo multifuncional en madera sólida de roble',
    'BuzziPicNic Desk Low HPL': 'Mesa de trabajo multifuncional con cubierta en laminado HPL blanco o negro',
    'BuzziPicNic Desk High Wood': 'Mesa de trabajo multifuncional alta en madera sólida de roble',
    'BuzziPicNic Desk High HPL': 'Mesa de trabajo multifuncional alta con cubierta en laminado HPL blanco o negro',
    'BuzziPicNic Desk High Connect Panel': 'Panel de conexión de roble para mesa BuzziPicNic Desk High',
    'BuzziPicNic Meet Low Wood': 'Mesa de reunión multifuncional en madera sólida de roble',
    'BuzziPicNic Meet Low HPL': 'Mesa de reunión multifuncional con cubierta en laminado HPL blanco o negro',
    'BuzziPicNic Meet High Wood': 'Mesa de reunión multifuncional alta en madera sólida de roble',
    'BuzziPicNic Meet High HPL': 'Mesa de reunión multifuncional alta con cubierta en laminado HPL blanco o negro',
    'BuzziPicNic Side Low Wood': 'Mesa auxiliar multifuncional en madera sólida de roble',
    'BuzziPicNic Side Low HPL': 'Mesa auxiliar multifuncional con cubierta en laminado HPL blanco o negro',
    'BuzziPicNic Side High Wood': 'Mesa auxiliar multifuncional alta en madera sólida de roble',
    'BuzziPicNic Side High HPL': 'Mesa auxiliar multifuncional alta con cubierta en laminado HPL blanco o negro',
    'BuzziPicNic WorkBench Wood': 'Estación de trabajo multifuncional en madera sólida de roble',
    'BuzziPicNic WorkBench HPL': 'Estación de trabajo multifuncional con cubierta en laminado HPL blanco o negro',
    'BuzziPicNic Bench': 'Banca en madera sólida de roble',
    'BuzziPicNic Round': 'Mesa redonda multifuncional en madera sólida de roble'}
D = json.load(open(R + 'tools/buzzispace_2027.json', encoding='utf-8'))
C, F0 = D['C'], D['F']
K = json.load(open(R + 'tools/buzzispace_claves_2027.json', encoding='utf-8'))['claves']
from collections import OrderedDict
FAM = OrderedDict()
for cc, pn in K:
    seg = [x.strip() for x in cc.split(' | ')]
    FAM.setdefault(seg[0], []).append((seg[1:], pn))
byfam = {f['fam']: f for f in F0}
def _uniq(xs):
    out = []
    for x in xs:
        if x and x not in out: out.append(x)
    return out
F, SIN_PDF = [], []
for f in F0:  # orden del catálogo; se quitan las familias que no están en el pricebook
    if f['fam'] not in FAM: SIN_PDF.append(f['fam']); continue
    F.append(f)
    if f['fam'] == 'BuzziPicNic':  # subfamilias del pricebook con el dibujo de BuzziPicNic
        for sub in [x for x in FAM if x.startswith('BuzziPicNic ') and x not in byfam]:
            F.append(dict(f, fam=sub, n=PICNIC.get(sub, f['n']), models=[], mats=[]))
for f in F:
    rows = FAM[f['fam']]
    f['claves'] = rows
    mods = _uniq(r[0][0] for r in rows if len(r[0]) > 1)
    f['models'] = mods if len(mods) <= 12 else mods[:12] + [f'+{len(mods) - 12}']
    if not f['mats']: f['mats'] = _uniq(r[0][-1] for r in rows)[:6]
# foto de producto de buzzi.space (tools/buzzispace_fotos.json + tools/buzzi_productos/); si no hay, se queda el dibujo del PDF
FOTOS = json.load(open(R + 'tools/buzzispace_fotos.json', encoding='utf-8'))
for f in F:
    k = f['fam'] if f['fam'] in FOTOS else ('BuzziPicNic' if f['fam'].startswith('BuzziPicNic') else None)
    if k in FOTOS:
        f['img'] = 'data:image/jpeg;base64,' + base64.b64encode(open(R + 'tools/buzzi_productos/' + FOTOS[k]['archivo'], 'rb').read()).decode()
FALTAN = [x for x in FAM if x not in [f['fam'] for f in F]]
assert not FALTAN, FALTAN
ORDER = ['MURO', 'TECHO', 'LUZ', 'DIV', 'ESC', 'CAB', 'ASI', 'MES', 'ACC']
ACC = '#004A78'
def read(p): return open(R + p, encoding='utf-8').read()
def write(p, s): open(R + p, 'w', encoding='utf-8').write(s)
e = H.escape

# ── plantilla (Haworth Seating ya trae la ficha con "Ajustes a elegir") ──
T = read('hwseating.html')
head = T[:T.find('<div class="layout">')]
head = re.sub(r'<title>[^<]*</title>', f'<title>{LABEL} — Catálogos de Proveedores Papsa</title>', head)
head = re.sub(r'<span class="prov-current"[^>]*>[^<]*</span>', f'<span class="prov-current" hidden>{LABEL}</span>', head)
head = re.sub(r'<span class="badge-year">[^<]*</span>', '<span class="badge-year">Price List 2027 · USD</span>', head)
head = head.replace('</head>', '<style id="hw-bzs">.grupo-bzs{background:#E9E4DA;color:#3B3B3B}.card.cetcard .card-img img{object-fit:contain;background:#fff}.claves{margin-top:10px}.claves .cl-wrap{max-height:340px;overflow:auto;border-top:1px solid #BFC6CC}.claves table{width:100%;border-collapse:collapse;font-size:.72rem}.claves td{padding:4px 6px;border-bottom:1px solid #E6E9EC;vertical-align:top}.claves td:last-child{font-family:var(--sans,inherit);white-space:nowrap;color:#001D34;font-weight:600}.claves td:first-child{color:#4D6171}</style></head>', 1)
side_prov = re.search(r'    <div class="sidebar-label">Proveedores</div>\n(.*?)\n\n', T, re.S).group(1)
tail_js = T[T.find('</script>', T.find('<script id="imgdata"')) + 9:]
tail_js = tail_js.replace('const PROV_LABEL = "Haworth | Seating";', f'const PROV_LABEL = "{LABEL}";')

def sidebar_with(lines, active):
    items = re.findall(r'<a class="prov-item[^"]*" href="([a-z]+)\.html">([^<]*)<span class="pi-n">([^<]*)</span></a>', lines)
    items = [x for x in items if x[0] != P] + [(P, LABEL, str(len(F)))]
    items.sort(key=lambda x: x[1].lower())
    return '\n'.join(f'<a class="prov-item{" active" if p == active else ""}" href="{p}.html">{e(l)}<span class="pi-n">{n}</span></a>' for p, l, n in items)

# ── productos ──
imgs, secs, pills, idx = [], '', '', []
for ck in ORDER:
    fs = [f for f in F if f['cat'] == ck]
    if not fs: continue
    sid = f'{KEY}_{ck}'
    pills += f'    <a href="#{sid}" class="nav-pill" style="--accent:{ACC}">{e(C[ck])}</a>\n'
    cards = ''
    for f in fs:
        i = len(imgs); imgs.append(f['img'])
        clave = f['fam']; pid = 'p-' + re.sub(r'[^A-Za-z0-9]+', '-', clave).strip('-')
        mods = ' · '.join(f['models'])
        mats = ' · '.join(f['mats'])
        nk = len(f['claves'])
        dims = ' · '.join(x for x in [f'{len(f["models"])} modelo{"s" if len(f["models"]) != 1 else ""}' if len(f['models']) > 1 else (f['models'][0] if f['models'] else ''), mats, f'{nk} clave{"s" if nk != 1 else ""}'] if x)
        tabla = ''.join(f'<tr><td>{e(" · ".join(c) or f["fam"])}</td><td>{e(pn)}</td></tr>' for c, pn in f['claves'])
        claves_html = f'<div class="claves"><b>Claves ({nk})</b><div class="cl-wrap"><table>{tabla}</table></div></div>'
        feats = (f'<div class="feats"><b>Modelos y materiales</b><ul>'
                 + (f'<li><span>Modelos</span>{e(mods)}</li>' if mods else '')
                 + (f'<li><span>Materiales</span>{e(mats)}</li>' if mats else '')
                 + f'<li><span>Lista</span>{e(f["en"])} · pág. {f["pg"]}</li></ul>'
                 + '<div class="gn">Medidas, opciones y precio por categoría de tela en la lista de precios 2027.</div>' + claves_html + '</div>')
        cards += (f'        <div id="{pid}" class="card cetcard" data-pg="{f["pg"]}">\n'
                  f'          <div class="card-img"><img data-i="{i}" alt="{e(clave)}" loading="lazy"></div>\n'
                  f'          <div class="card-body">\n'
                  f'            <span class="grupo-badge grupo-bzs">{BADGE}</span>\n'
                  f'            <div class="nombre">{e(f["n"])}</div>\n'
                  f'            <div class="clave">{e(clave)}<button class="cp" data-clave="{e(clave)}" title="Copiar clave">⧉</button></div>\n'
                  f'            <div class="dims">{e(dims)}</div>\n'
                  f'            {feats}\n'
                  f'          </div>\n        </div>\n')
        idx.append({'p': KEY, 'id': pid, 't': f'data-pg="{f["pg"]}"> {BADGE.lower()} ⧉ {mods.lower()} {mats.lower()} {f["en"].lower()} ' + ' '.join(pn.lower() for _, pn in f['claves']),
                    'n': f['n'], 'c': clave, 'd': dims[:60]})
    secs += (f'    <div class="section" id="{sid}" data-proveedor="{KEY}">\n'
             f'      <div class="section-header" style="background:{ACC}">\n'
             f'        <span class="section-title">{e(C[ck])}</span>\n'
             f'        <span class="section-count">{len(fs)} productos</span>\n      </div>\n'
             f'      <div class="grid">\n{cards}      </div>\n    </div>\n\n')

SEARCH = ('    <div class="search-wrap">\n      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">\n'
          '        <circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/>\n      </svg>\n'
          f'      <input type="text" id="search" placeholder="Buscar en {LABEL} por familia, modelo o material…" oninput="filterCards()">\n'
          '      <span id="result-count"></span>\n'
          '      <button id="viewtoggle" onclick="toggleView()" title="Cambiar vista tarjetas/tabla">\n'
          '        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">\n'
          '          <line x1="3" y1="6" x2="21" y2="6"/><line x1="3" y1="12" x2="21" y2="12"/><line x1="3" y1="18" x2="21" y2="18"/>\n'
          '        </svg>\n      </button>\n    </div>\n\n')

def page(sections, pills_html, imgs_, extra_head=''):
    return (head.replace('</head>', extra_head + '</head>', 1) + '<div class="layout">\n  <nav class="sidebar">\n    <div class="sidebar-label">Proveedores</div>\n'
            + sidebar_with(side_prov, P) + '\n\n    <div class="sidebar-label">Categorías</div>\n    <div class="nav-group active">\n' + pills_html
            + '    </div>\n  </nav>\n  <main class="main">\n' + SEARCH + sections
            + f'    <p class="pie-vigencia">{LABEL} — Recommended Retail Price List 2027 (USD, vigente del 1 de enero al 31 de diciembre de 2027). '
              'Catálogo interno Haworth by Papsa; precios y disponibilidad sujetos a confirmación con el proveedor.</p>\n  </main>\n</div>\n'
            + '<script id="imgdata" type="application/json">' + json.dumps(imgs_) + '</script>' + tail_js)
write(P + '.html', page(secs, pills, imgs))

# ── acabados: colecciones y colores de buzzi.space/fabrics (tools/buzzispace_telas_2027.json + tools/buzzi_telas/) ──
TEL = json.load(open(R + 'tools/buzzispace_telas_2027.json', encoding='utf-8'))
GRUPOS = [  # (id de sección, título, colecciones en orden)
    ('FIELTRO', 'Fieltros', ['buzzifelt', 'pet-felt', 'buzzifelt-printed', 'sliced-buzzifelt']),
    ('GDO_A', 'Telas Gdo A (CAT A)', ['cat-a-fabric', 'cat-a-kvadrat-reflect', 'cat-a-trevira-cs', 'cat-a-kvadrat-revive-1']),
    ('GDO_B', 'Telas Gdo B (CAT B)', ['cat-b-velvet', 'cat-b-kvadrat-clara-2', 'cat-b-kvadrat-remix-3']),
    ('GDO_C', 'Telas Gdo C (CAT C)', ['cat-c-kvadrat-hero-2']),
    ('GDO_D', 'Telas Gdo D (CAT D)', ['cat-d-kvadrat-tonus-4']),
    ('GDO_E', 'Telas Gdo E (CAT E)', ['cat-e-kvadrat-arda', 'cat-e-kvadrat-memory-2']),
    ('PIEL', 'Piel', ['vegetal-leather']),
    ('CORTINAS', 'Cortinas (CUR A–F)', ['cur-a-kvadrat-noon', 'cur-b-kvadrat-daybreak-2', 'cur-b-velvet', 'cur-c-kvadrat-dawn-2',
                                        'cur-c-kvadrat-zulu-2', 'cur-d-kvadrat-drops', 'cur-d-kvadrat-mi-casa', 'cur-f-kvadrat-drops-acoustic'])]
assert sorted(x for g in GRUPOS for x in g[2]) == sorted(TEL), 'colección sin grupo'
ETQ = {'Composition': 'Composición', 'Weight': 'Peso', 'Width': 'Ancho', 'Thickness': 'Espesor', 'Abrasion resistance': 'Abrasión',
       'Flammability': 'Retardancia al fuego', 'Fastness to light': 'Solidez a la luz', 'Maintenance': 'Mantenimiento'}
def coleccion(t):  # «CAT A - Kvadrat Reflect» → «Kvadrat Reflect»
    return re.sub(r'^(CAT|CUR) [A-F]\s*[-–]\s*', '', t).strip()
def b64(fn):
    return 'data:image/jpeg;base64,' + base64.b64encode(open(R + 'tools/buzzi_telas/' + fn, 'rb').read()).decode()
aimgs, asecs, apills, n_acab, ACAB_IDS = [], '', '', 0, []
for gid, gtit, cols in GRUPOS:
    sid = f'{KEY}_TELAS_{gid}'; ACAB_IDS.append(sid)
    apills += f'    <a href="#{sid}" class="nav-pill" style="--accent:{ACC}">{e(gtit)}</a>\n'
    cards, n_sec = '', 0
    for slug in cols:
        t = TEL[slug]; col = coleccion(t['titulo']); sp = t['specs']
        grado = re.match(r'^(CAT|CUR) ([A-F])', t['titulo'])
        gtxt = (('Gdo ' if grado.group(1) == 'CAT' else 'Cortina ') + grado.group(2)) if grado else gtit.split(' (')[0]
        def _v(k): return re.split(r'[|│]', sp.get(k, ''))[0].strip()
        corto = ' · '.join(x for x in [gtxt, _v('Composition')[:70], ('ancho ' + _v('Width')) if _v('Width') else '',
                                       ('espesor ' + _v('Thickness')) if _v('Thickness') else '',
                                       _v('Abrasion resistance').split(',')[0] if _v('Abrasion resistance') else ''] if x)
        feats = ''
        for nom, fn in t['colores']:
            i = len(aimgs); aimgs.append(b64(fn))
            color = nom[len(col):].strip() if nom.lower().startswith(col.lower()) else re.sub(r'^(Kvadrat \S+( \d)?|TRCS|BuzziFelt( Printed)?|PET Felt|Sliced Felt|Fabric|Velvet|Vegetal Leather)\s+', '', nom)
            pid = 'p-' + re.sub(r'[^A-Za-z0-9]+', '-', f'{slug}-{nom}').strip('-')
            cards += (f'        <div id="{pid}" class="card">\n'
                      f'          <div class="card-img"><img data-i="{i}" alt="{e(nom)}" loading="lazy"></div>\n'
                      f'          <div class="card-body">\n            <span class="grupo-badge grupo-bzs">{BADGE}</span>\n'
                      f'            <div class="nombre">{e(color or nom)}</div>\n'
                      f'            <div class="clave">{e(nom)}<button class="cp" data-clave="{e(nom)}" title="Copiar clave">⧉</button></div>\n'
                      f'            <div class="dims">{e(col)} · {e(corto)}</div>\n          </div>\n        </div>\n')
            idx.append({'p': KEY, 'id': pid, 't': f'{BADGE.lower()} ⧉ {col.lower()} {gtxt.lower()} {nom.lower()}', 'n': color or nom, 'c': nom, 'd': f'{col} · {gtxt}'[:60], 'a': 1})
            n_sec += 1; n_acab += 1
    asecs += (f'    <div class="section" id="{sid}" data-proveedor="{KEY}">\n'
              f'      <div class="section-header" style="background:{ACC}">\n'
              f'        <span class="section-title">{e(gtit)}</span>\n'
              f'        <span class="section-count">{n_sec} acabados</span>\n      </div>\n'
              f'      <div class="grid">\n{cards}      </div>\n    </div>\n\n')
write(P + '-acabados.html', page(asecs, apills, aimgs))

# ── registro ──
S = json.load(open(R + 'tools/split_summary.json', encoding='utf-8'))
S[P] = [LABEL, len(F), n_acab, ACAB_IDS]
S = dict(sorted(S.items(), key=lambda kv: kv[1][0].lower()))
json.dump(S, open(R + 'tools/split_summary.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
vt = read('tools/vigencias.json')
if f'"{P}"' not in vt:
    vt = vt.replace('\n "byrneesp"', f'\n "{P}":     {{"fecha": "2027-01",    "tipo": "lista",      "doc": "Price List 2027 · USD"}},\n "byrneesp"', 1)
    write('tools/vigencias.json', vt)
os.makedirs(R + 'lp/' + P, exist_ok=True)
json.dump({PDF: {'titulo': 'BuzziSpace — Recommended Retail Price List 2027', 'vigencia': 'Ene–Dic 2027 · USD · 150 págs.', 'tag': 'Vigente'}},
          open(R + f'lp/{P}/meta.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# ── barras laterales de las demás páginas ──
for fn in os.listdir(R):
    if not fn.endswith('.html') or fn.startswith(P): continue
    s = read(fn)
    if f'href="{P}.html"' in s:
        s2 = re.sub(rf'(href="{P}\.html">{LABEL}<span class="pi-n">)[^<]*(</span>)', lambda m: m.group(1) + str(len(F)) + m.group(2), s)
        if s2 != s: write(fn, s2)
        continue
    if 'href="andreuworld.html">Andreu World' not in s: continue
    s = re.sub(r'(<a class="prov-item[^"]*" href="andreuworld\.html">Andreu World<span class="pi-n">[^<]*</span></a>\n)',
               lambda m: m.group(1) + f'<a class="prov-item" href="{P}.html">{LABEL}<span class="pi-n">{len(F)}</span></a>\n', s, count=1)
    write(fn, s)

# ── portada: tarjeta en Best y búsqueda ──
s = read('index.html')
s = s.replace('"ANDREUWORLD": "andreuworld.html", ', f'"ANDREUWORLD": "andreuworld.html", "{KEY}": "{P}.html", ', 1) if f'"{KEY}"' not in s else s
s = s.replace('"ANDREUWORLD": "Andreu World", ', f'"ANDREUWORLD": "Andreu World", "{KEY}": "{LABEL}", ', 1) if f'"{KEY}": "{LABEL}"' not in s else s
a = s.find('<script id="idx" type="application/json">') + len('<script id="idx" type="application/json">'); b = s.find('</script>', a)
I = [r for r in json.loads(s[a:b]) if r['p'] != KEY]
pos = max(k for k, r in enumerate(I) if r['p'] == 'ANDREUWORLD') + 1 if any(r['p'] == 'ANDREUWORLD' for r in I) else \
      min(k for k, r in enumerate(I) if r['p'] == 'BYRNEESP')
I = I[:pos] + idx + I[pos:]
s = s[:a] + json.dumps(I, ensure_ascii=False) + s[b:]
thumbs = ''.join(f'<img src="{F[k]["img"]}" alt="" loading="lazy">' for k in [ [x['fam'] for x in F].index(n) for n in ('BuzziHug', 'BuzziHub', 'BuzziDome') ])
chips = ''.join(f'<a class="home-chip" href="{P}.html#{KEY}_{ck}" onclick="event.stopPropagation()">{e(C[ck])}</a>' for ck in ORDER)
card = (f'<div class="home-card" data-prov-card="{KEY}" onclick="location.href=\'{P}.html\'"><div class="home-thumbs">{thumbs}</div>'
        f'<div class="home-card-top"><span class="home-card-name">{LABEL}<span class="card-tier">$$$</span></span><span class="home-card-sub">Price List 2027</span></div>'
        '<div class="home-card-desc">Soluciones acústicas belgas: paneles de muro y techo, luminarias, divisores, cabinas y pods, poufs y lounge en fieltro y telas CAT A–E.</div>'
        f'<div class="home-chips">{chips}</div></div>')
a = s.find(f'<div class="home-card" data-prov-card="{KEY}"')
if a >= 0: s = s[:a] + s[s.find('<div class="home-card" data-prov-card="HWSEATING"'):]  # se rehace (siempre va justo antes de Haworth Seating)
m = re.search(r'<div class="home-card" data-prov-card="HWSEATING"', s)
s = s[:m.start()] + card + s[m.start():]
write('index.html', s)
print(f'{P}.html: {len(F)} familias · {sum(len(f["claves"]) for f in F)} claves · {n_acab} acabados · índice +{len(idx)}')
print('Quitadas (no están en el pricebook):', ', '.join(SIN_PDF))
