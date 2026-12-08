"""Genera el catálogo de Senator (tier Best, etiqueta SEN) desde la US Price List 2026 v6 (USD).
Datos: tools/senator/rows_2026v6.json (clave → página, familia, descripción; extraídos de las tablas de precio con viñetas)
       tools/senator/imgs_2026v6.json (imagen por clave tomada del PDF, sin texto encima).
Incluye sillería (Task, Executive & Conference, Multi-Purpose), Colab, Ad-Lib Tables y Hideaway (299 claves).
Las claves de estaciones de trabajo y almacenaje (Chemistry, Play, Array, Universal Storage, Framed, Sense iQ, WallStreet, Adapt)
vienen en tablas de configurador y quedan pendientes.
Después: python3 tools/build_lp.py && python3 tools/build_hubs.py && python3 tools/brand_2026.py"""
import re, json, os, html as H
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
P, KEY, LABEL, BADGE = 'senator', 'SENATOR', 'Senator', 'SEN'
PDF = 'senator_us_price_list_2026_v6.pdf'
ACC = '#004A78'
rows = json.load(open(R + 'tools/senator/rows_2026v6.json', encoding='utf-8'))
imgs_by = json.load(open(R + 'tools/senator/imgs_2026v6.json', encoding='utf-8'))
e = H.escape
def read(p): return open(R + p, encoding='utf-8').read()
def write(p, s): open(R + p, 'w', encoding='utf-8').write(s)
SECS = [('TASK', 'Task Seating', 1, 19), ('EXEC', 'Executive & Conference', 20, 27), ('MULTI', 'Multi-Purpose', 28, 62),
        ('COLAB', 'Colab — Beam Seating & Tables', 63, 99), ('TABLES', 'Ad-Lib Tables', 200, 260), ('HIDEAWAY', 'Hideaway — Pods', 300, 332)]
def sec_of(p): return next(s for s in SECS if s[2] <= p <= s[3])
SMALL = {'with', 'and', 'without', 'or', '&', 'of'}
def tcase(s):
    s = s.replace('I-WORKCHAIR', 'i-Workchair').replace('AD-LIB', 'Ad-Lib')
    return ' '.join(w if re.search(r'[a-z]', w) else (w.lower() if w.lower() in SMALL else w.capitalize()) for w in s.split())
def family(c, v):
    f = v['fam']
    if f == 'AD-LIB':
        if c.startswith('ADLWL'): return 'Ad-Lib Work Lounge'
        if c.startswith('ADLED'): return 'Ad-Lib Scholar'
        if v['pg'] <= 27: return 'Ad-Lib LiteWork'
        return 'Ad-Lib Motion' if re.match(r'ADL\d+A?C$', c) else 'Ad-Lib Four Leg'
    if f.startswith('AD-LIB TABLES'): return 'Ad-Lib Tables – Power & Cable Management'
    return tcase(f)
T = read('quinti.html')
head = T[:T.find('<div class="layout">')]
head = re.sub(r'<title>[^<]*</title>', f'<title>{LABEL} — Catálogos de Proveedores Papsa</title>', head)
head = re.sub(r'<span class="prov-current"[^>]*>[^<]*</span>', f'<span class="prov-current" hidden>{LABEL}</span>', head)
head = re.sub(r'<span class="badge-year">[^<]*</span>', '<span class="badge-year">US Price List 2026 v6 · USD</span>', head)
head = re.sub(r'<style id="hw-sen">.*?</style>', '', head, flags=re.S).replace('</head>', '<style id="hw-sen">.grupo-sen{background:#DFE8EE;color:#003054}.card.sencard .card-img img{object-fit:contain;background:#fff}</style></head>', 1)
side_prov = re.search(r'    <div class="sidebar-label">Proveedores</div>\n(.*?)\n\n', T, re.S).group(1)
tail_js = T[T.find('</script>', T.find('<script id="imgdata"')) + 9:]
tail_js = re.sub(r'const PROV_LABEL = "[^"]*";', f'const PROV_LABEL = "{LABEL}";', tail_js)
grp = {}
for c, v in rows.items(): grp.setdefault(sec_of(v['pg'])[0], []).append(c)
imgs, imgidx, secs, pills, idx = [], {}, '', '', []
for sid0, stit, _, _ in SECS:
    cs = grp.get(sid0, [])
    if not cs: continue
    sid = f'{KEY}_{sid0}'
    pills += f'    <a href="#{sid}" class="nav-pill" style="--accent:{ACC}">{e(stit)}</a>\n'
    cards = ''
    for c in cs:
        v = rows[c]; fam = family(c, v); desc = v['desc'] or fam
        u = imgs_by.get(c)
        if u:
            if u not in imgidx: imgidx[u] = len(imgs); imgs.append(u)
            imgh = f'<img data-i="{imgidx[u]}" alt="{e(c)}" loading="lazy">'
        else: imgh = '<div class="no-img">—</div>'
        pid = 'p-' + re.sub(r'[^A-Za-z0-9-]', '-', c)
        feats = (f'<div class="feats"><b>Lista de precios</b><ul><li><span>Familia</span>{e(fam)}</li><li><span>Lista</span>US Price List 2026 v6 · pág. {v["pg"]}</li></ul>'
                 '<div class="gn">Precio por grado de tela, opciones y acabados en la lista de precios.</div></div>')
        cards += (f'        <div id="{pid}" class="card sencard" data-pg="{v["pg"]}">\n'
                  f'          <div class="card-img">{imgh}</div>\n          <div class="card-body">\n'
                  f'            <span class="grupo-badge grupo-sen">{BADGE}</span>\n'
                  f'            <div class="nombre">{e(fam)}</div>\n'
                  f'            <div class="clave">{e(c)}<button class="cp" data-clave="{e(c)}" title="Copiar clave">⧉</button></div>\n'
                  f'            <div class="dims">{e(desc)}</div>\n          </div>\n        </div>\n')
        idx.append({'p': KEY, 'id': pid, 't': f'{fam} {desc}'.lower()[:120], 'n': fam, 'c': c, 'd': desc[:40]})
    secs += (f'    <div class="section" id="{sid}" data-proveedor="{KEY}">\n      <div class="section-header" style="background:{ACC}">\n'
             f'        <span class="section-title">{e(stit)}</span>\n        <span class="section-count">{len(cs)} productos</span>\n      </div>\n'
             f'      <div class="grid">\n{cards}      </div>\n    </div>\n\n')
N = len(idx)
def sidebar_with(lines, active):
    items = re.findall(r'<a class="prov-item[^"]*" href="([a-z]+)\.html">([^<]*)<span class="pi-n">([^<]*)</span></a>', lines)
    items = [x for x in items if x[0] != P] + [(P, LABEL, str(N))]
    items.sort(key=lambda x: x[1].lower())
    return '\n'.join(f'<a class="prov-item{" active" if p == active else ""}" href="{p}.html">{e(l)}<span class="pi-n">{n}</span></a>' for p, l, n in items)
SEARCH = re.search(r'    <div class="search-wrap">.*?    </div>\n\n', T, re.S).group(0)
SEARCH = re.sub(r'placeholder="[^"]*"', f'placeholder="Buscar en {LABEL} por clave, familia o descripción…"', SEARCH)
page = (head + '<div class="layout">\n  <nav class="sidebar">\n    <div class="sidebar-label">Proveedores</div>\n' + sidebar_with(side_prov, P)
        + '\n\n    <div class="sidebar-label">Categorías</div>\n    <div class="nav-group active">\n' + pills + '    </div>\n  </nav>\n  <main class="main">\n'
        + SEARCH + secs + f'    <p class="pie-vigencia">{LABEL} — US Price List 2026 v6 (USD). Catálogo interno Haworth by Papsa; precios y disponibilidad sujetos a confirmación con el proveedor.</p>\n  </main>\n</div>\n'
        + '<script id="imgdata" type="application/json">' + json.dumps(imgs) + '</script>' + tail_js)
write(P + '.html', page)
S = json.load(open(R + 'tools/split_summary.json', encoding='utf-8')); S[P] = [LABEL, N, 0, []]
S = dict(sorted(S.items(), key=lambda kv: kv[1][0].lower())); json.dump(S, open(R + 'tools/split_summary.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
vt = read('tools/vigencias.json')
if f'"{P}"' not in vt:
    vt = vt.replace('\n "stockmerx"', f'\n "{P}":        {{"fecha": "2026-08",    "tipo": "lista",      "doc": "US Price List 2026 v6 · USD"}},\n "stockmerx"', 1); write('tools/vigencias.json', vt)
os.makedirs(R + 'lp/' + P, exist_ok=True)
json.dump({PDF: {'titulo': 'Senator — US Price List 2026 v6', 'vigencia': 'USD · 332 págs.', 'tag': 'Vigente'}}, open(R + f'lp/{P}/meta.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for fn in os.listdir(R):
    if not fn.endswith('.html') or fn.startswith(P + '.') or fn.startswith(P + '-'): continue
    s = read(fn)
    if f'href="{P}.html"' in s:
        s2 = re.sub(rf'(href="{P}\.html">{LABEL}<span class="pi-n">)[^<]*(</span>)', lambda m: m.group(1) + str(N) + m.group(2), s)
        if s2 != s: write(fn, s2)
        continue
    m = re.search(r'<a class="prov-item[^"]*" href="stockmerx\.html">', s)
    if not m: continue
    write(fn, s[:m.start()] + f'<a class="prov-item" href="{P}.html">{LABEL}<span class="pi-n">{N}</span></a>\n' + s[m.start():])
s = read('index.html')
if f'"{KEY}": "{P}.html"' not in s: s = s.replace('"QUINTI": "quinti.html", ', f'"QUINTI": "quinti.html", "{KEY}": "{P}.html", ', 1)
if f'"{KEY}": "{LABEL}"' not in s: s = s.replace('"QUINTI": "Quinti", ', f'"QUINTI": "Quinti", "{KEY}": "{LABEL}", ', 1)
assert f'"{KEY}": "{P}.html"' in s and f'"{KEY}": "{LABEL}"' in s
a = s.find('<script id="idx" type="application/json">') + len('<script id="idx" type="application/json">'); b = s.find('</script>', a)
I = [r for r in json.loads(s[a:b]) if r['p'] != KEY]
pos = max(k for k, r in enumerate(I) if r['p'] == 'QUINTI') + 1
I = I[:pos] + idx + I[pos:]
s = s[:a] + json.dumps(I, ensure_ascii=False) + s[b:]
th = [imgs_by[c] for c in ('FLX840HA', 'ADLWL04', 'CTR201A')]
chips = ''.join(f'<a class="home-chip" href="{P}.html#{KEY}_{sid}" onclick="event.stopPropagation()">{e(t)}</a>' for sid, t, _, _ in SECS if sid in grp)
card = (f'<div class="home-card" data-prov-card="{KEY}" onclick="location.href=\'{P}.html\'"><div class="home-thumbs">' + ''.join(f'<img src="{u}" alt="" loading="lazy">' for u in th) + '</div>'
        f'<div class="home-card-top"><span class="home-card-name">{LABEL}<span class="card-tier">$$$</span></span><span class="home-card-sub">US Price List 2026 v6</span></div>'
        '<div class="home-card-desc">Sillería británica de trabajo, conferencia y multiusos (Freeflex, Ad-Lib, Contour, Trillipse, Densiti), bancas Colab, mesas Ad-Lib y pods Hideaway.</div>'
        f'<div class="home-chips">{chips}</div><div class="home-card-foot"><span class="home-card-cta"></span><span class="home-hits" data-prov-hits="{KEY}"></span></div></div>')
a = s.find(f'<div class="home-card" data-prov-card="{KEY}"')
if a >= 0:
    b2 = s.find('<div class="home-card-foot">', a); b2 = s.find('</div></div>', b2) + len('</div></div>')
    s = s[:a] + s[b2:].lstrip('\n')
m = s.find('</div>\n<div class="tier-head tier-4"')  # al final del tier Best, antes de Especiales
s = s[:m] + card + '\n' + s[m:]
s = re.sub(r'Buscar en los [\d,]+', f'Buscar en los {len(I):,}', s)
write('index.html', s)
print(f'{P}.html: {N} claves · {len(imgs)} imágenes · {sum(1 for c in rows if c not in imgs_by)} sin imagen')
