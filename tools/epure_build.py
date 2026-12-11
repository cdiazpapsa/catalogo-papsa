"""Genera el catálogo HWMX Epure (tier Good) desde el pricebook Epure (CSV R01, sin precios) y la lista
LATAM-MX-010 Epure Mexico Blending Program (Lista Dic 2026). Crea epure.html, epure-acabados.html (LPL grado A/B y remates),
la lista en lp/epure/, tarjeta en la portada, índice de búsqueda y entrada en el menú de todas las páginas.
Datos: tools/epure_claves.json (clave, nombre, descripción, generic code; SIN precios), tools/epure_img/ (dibujos de la lista).
Uso: python3 tools/epure_build.py [pricebook.csv]
Después: python3 tools/build_lp.py && python3 tools/build_hubs.py && (tools/wemeet_telas.py, acabados_avisos.py,
acabados_subgrupos.py) && python3 tools/brand_2026.py"""
import csv, json, os, re, sys, base64, html as H
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
P, KEY, LABEL = 'epure', 'EPURE', 'HWMX Epure'
LISTA, FECHA = 'Lista Dic 2026', '2026-12'
PDF = 'epure_latam_mx_010_2026.pdf'
e = H.escape
def read(p): return open(R + p, encoding='utf-8').read()
def write(p, s): open(R + p, 'w', encoding='utf-8').write(s)

J = R + 'tools/epure_claves.json'
if len(sys.argv) > 1:
    rows = [{'clave': r['Part Number'].strip(), 'nombre': r['Catalog Code'].strip(), 'desc': r['Part Description'].strip(), 'sc': r['Generic Code'].strip()}
            for r in csv.DictReader(open(sys.argv[1], encoding='utf-8-sig'))]
    json.dump(rows, open(J, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
rows = json.load(open(J, encoding='utf-8'))

# (prefijo/regex de clave, nombre en español, sección, imagen, página de la lista)
TIPOS = [(r'EPFCS-', 'Charola para cableado sencilla', 'CABLEADO', 'charola-sencilla', 6),
         (r'EPFCD-', 'Charola para cableado doble', 'CABLEADO', 'charola-doble', 7),
         (r'EPST-', 'Larguero de refuerzo', 'ACCESORIOS', 'larguero', 9),
         (r'USAM-', 'Tapa intermedia 44 mm', 'ACCESORIOS', 'tapa-intermedia', 10),
         (r'USAE-', 'Tapa de remate 44 mm', 'ACCESORIOS', 'tapa-remate', 10),
         (r'EPLP$', 'Placa de unión', 'ACCESORIOS', 'placa-union', 10),
         (r'WKTL-\d+-EP$', 'Cubierta rectangular con corte FlipTop', 'CUBIERTAS_ESTACION', 'cubierta-corte', 12),
         (r'WKTL-\d+-EP-N$', 'Cubierta rectangular sin corte', 'CUBIERTAS_ESTACION', 'cubierta-sin-corte', 13),
         (r'WKTL-(12001200|15001500)-MEP$', 'Cubierta cuadrada para juntas', 'CUBIERTAS_JUNTAS', 'cubierta-cuadrada', 15),
         (r'WTLK-\d+-MEP$', 'Cubierta circular para juntas', 'CUBIERTAS_JUNTAS', 'cubierta-circular', 16),
         (r'WKTL-\d+-MEP$', 'Cubierta rectangular para juntas', 'CUBIERTAS_JUNTAS', 'cubierta-rectangular', 17)]
SECS = [('CABLEADO', 'Manejo de cables', '#004A78'), ('ACCESORIOS', 'Accesorios de soporte', '#4D6171'),
        ('CUBIERTAS_ESTACION', 'Cubiertas para estación de trabajo', '#006B66'), ('CUBIERTAS_JUNTAS', 'Cubiertas para mesa de juntas', '#001D34')]
NOTA_SEC = {'CUBIERTAS_ESTACION': 'Laminado LPL de 28 mm grado A o B; las cubiertas no incluyen estructura metálica.',
            'CUBIERTAS_JUNTAS': 'Laminado LPL de 28 mm grado A o B; no incluyen estructura metálica (ver guía de patas, vigas y placas en la lista, pág. 19).'}

# acabados (lista pág. 20). Imagen tomada de los acabados de Forma (misma melamina Arauco) cuando el nombre coincide.
ACAB = [('MADERA_LPL_A', 'LPL grado A', [('L-AZ', 'Azul Zafiro', None), ('L-AW', 'Blanco Ártico', None), ('L-GC', 'Gris Claro', 'forma--p-3159-65'),
                                          ('L-GR', 'Gris', 'forma--p-3155-65'), ('L-OX', 'Oxford', 'forma--p-0103'), ('L-VI', 'Visión', None), ('L-NG', 'Negro', None)]),
        ('MADERA_LPL_B', 'LPL grado B · textura Foresta', [('L-EP', 'Encino Polar', 'forma--p-16708-60'), ('L-MO', 'Monarca', 'forma--p-i777'),
                                          ('L-NB', 'Nogal Británico', 'forma--p-i769'), ('L-NN', 'Nogal Neo', 'forma--p-16723'),
                                          ('L-PC', 'Precompuesto Ceniza', 'forma--p-i782'), ('L-RM', 'Roble Mérida', 'forma--p-16737'), ('L-RS', 'Roble Santana', 'forma--p-i770')]),
        ('PINTURA_TRIM', 'Remate (trim) grado A · microtexturizado', [('TR-BL', 'Black', 'wemeet--p-WMA-TR-BL'), ('TR-WH', 'White', 'wemeet--p-WMA-TR-WH')])]

def tipo(c):
    for rx, nom, sec, img, pg in TIPOS:
        if re.match(rx, c): return nom, sec, img, pg
    raise ValueError(c)

def medida(r):
    m = re.search(r'\|\s*([^|]+)$', r['nombre'])
    return m.group(1).strip() if m and re.search(r'\d', m.group(1)) else ''

CSS = ('<style id="hw-ficha-feats">.card .feats{display:none}#f-feats{margin-top:10px;padding-top:10px;border-top:1px solid var(--border);font-size:.82rem;line-height:1.45;color:var(--petrol,#001D34)}'
       '#f-feats:empty{display:none}#f-feats b{display:block;font-size:.62rem;letter-spacing:.1em;text-transform:uppercase;color:#4D6171;margin-bottom:4px}'
       '#f-feats .ds{margin-bottom:10px}.card.epcard .card-img img{object-fit:contain;background:#fff;padding:6px}.ep-nota{font-size:.8rem;color:#4D6171;margin:-4px 0 14px}</style>')

def sidebar_with(lines, active, n):
    items = re.findall(r'<a class="prov-item[^"]*" href="([a-z]+)\.html">([^<]*)<span class="pi-n">([^<]*)</span></a>', lines)
    items = [x for x in items if x[0] != P] + [(P, LABEL, str(n))]
    items.sort(key=lambda x: H.unescape(x[1]).lower())
    return '\n'.join(f'<a class="prov-item{" active" if p == active else ""}" href="{p}.html">{l}<span class="pi-n">{k}</span></a>' for p, l, k in items)

def main():
    T = read('wemeet.html')
    head = T[:T.find('<div class="layout">')]
    head = re.sub(r'<title>[^<]*</title>', f'<title>{LABEL} — Catálogos de Proveedores Papsa</title>', head)
    head = re.sub(r'<span class="prov-current"([^>]*)>[^<]*</span>', lambda m: f'<span class="prov-current"{m.group(1)}>{LABEL}</span>', head)
    head = re.sub(r'<span class="badge-year">[^<]*</span>', f'<span class="badge-year">{LISTA}</span>', head)
    head = re.sub(r'data-fecha="[^"]*"', f'data-fecha="{FECHA}"', head)
    head = re.sub(r'<style id="hw-ficha-feats">.*?</style>', '', head, flags=re.S).replace('</head>', CSS + '</head>', 1)
    side_prov = re.search(r'    <div class="sidebar-label">Proveedores</div>\n(.*?)\n\n', T, re.S).group(1)
    tail_js = T[T.find('</script>', T.find('<script id="imgdata"')) + 9:]
    tail_js = re.sub(r'const PROV_LABEL = "[^"]*";', f'const PROV_LABEL = "{LABEL}";', tail_js)
    SEARCH = re.search(r'    <div class="search-wrap">.*?    </div>\n\n', T, re.S).group(0)
    SEARCH = re.sub(r'placeholder="[^"]*"', f'placeholder="Buscar en {LABEL} por clave, tipo o medida…"', SEARCH)
    SEARCH = re.sub(r'<button id="qs-toggle".*?</button>', '', SEARCH)
    imgs, imgidx = [], {}
    def img(nombre):
        if nombre not in imgidx:
            imgidx[nombre] = len(imgs)
            imgs.append('data:image/jpeg;base64,' + base64.b64encode(open(R + f'tools/epure_img/{nombre}.jpg', 'rb').read()).decode())
        return imgidx[nombre]
    grp = {}
    for r in rows: grp.setdefault(tipo(r['clave'])[1], []).append(r)
    secs, pills, chips, idx = '', '', '', []
    for sid0, tit, col in SECS:
        rs = grp.get(sid0, [])
        if not rs: continue
        sid = f'{KEY}_{sid0}'
        pills += f'      <a href="#{sid}" class="nav-pill" style="--accent:{col}">{e(tit)}</a>\n'
        chips += f'<a class="home-chip" href="{P}.html#{sid}" onclick="event.stopPropagation()">{e(tit)}</a>'
        cards = ''
        for r in rs:
            c = r['clave']; nom, _, im, pg = tipo(c); med = medida(r)
            lineas = r['desc'].split('\n'); desc = lineas[0].strip()
            dimtxt = next((l.replace('Dimensiones:', '').strip().rstrip('.') for l in lineas[1:] if 'Dimensiones' in l), '')
            dims = ' · '.join(x for x in (dimtxt or med, 'Laminado LPL 28 mm' if c.startswith(('WKTL', 'WTLK')) else 'Color negro' if 'negro' in desc.lower() else '') if x)
            pid = 'p-' + re.sub(r'[^A-Za-z0-9-]', '-', c)
            feats = (f'<div class="feats"><div class="ds"><b>Familia (generic code)</b>{e(r["sc"])}</div><div class="ds"><b>Descripción</b>{e(desc)}</div>'
                     f'<div class="ds"><b>Lista</b>Epure Mexico Blending Program · {LISTA} · pág. {pg}</div></div>')
            cards += (f'        <div id="{pid}" class="card epcard" data-pg="{pg}">\n'
                      f'          <div class="card-img"><img data-i="{img(im)}" alt="{e(nom)}" loading="lazy"></div>\n          <div class="card-body">\n'
                      f'            <span class="grupo-badge grupo-wmt">{e(r["sc"])}</span>\n'
                      f'            <div class="nombre">{e(nom)}{(" · " + e(med)) if med else ""}</div>\n'
                      f'            <div class="clave">{e(c)}<button class="cp" data-clave="{e(c)}" title="Copiar clave">⧉</button></div>\n'
                      f'            <div class="dims">{e(dims)}</div>\n            {feats}\n          </div>\n        </div>\n')
            idx.append({'p': KEY, 'id': pid, 't': f'epure {r["sc"].lower()} {nom} {med} {desc} {r["nombre"]}'.lower()[:240], 'n': f'{nom}{(" · " + med) if med else ""}', 'c': c, 'd': dims[:40]})
        nota = f'      <p class="ep-nota">{e(NOTA_SEC[sid0])}</p>\n' if sid0 in NOTA_SEC else ''
        secs += (f'    <div class="section" id="{sid}" data-proveedor="{KEY}">\n      <div class="section-header" style="background:{col}">\n'
                 f'        <span class="section-title">{e(tit)}</span>\n        <span class="section-count">{len(rs)} productos</span>\n      </div>\n{nota}'
                 f'      <div class="grid">\n{cards}      </div>\n    </div>\n\n')
    N = len(idx)
    pie = (f'    <p class="pie-vigencia">{LABEL} — Epure Mexico Blending Program (LATAM-MX-010), {LISTA}. Componentes metálicos (MBEP) ExWorks Toluca y '
           f'cubiertas (MNEP) ExWorks Naucalpan. Catálogo interno Haworth by Papsa; precios y disponibilidad sujetos a confirmación con el proveedor.</p>\n')
    page = (head + '<div class="layout">\n  <nav class="sidebar">\n    <div class="sidebar-label">Proveedores</div>\n' + sidebar_with(side_prov, P, N)
            + '\n\n    <div class="sidebar-label">Categorías</div>\n    <div class="nav-group active">\n' + pills + '    </div>\n  </nav>\n  <main class="main">\n'
            + SEARCH + secs + pie + '  </main>\n</div>\n'
            + '<script id="imgdata" type="application/json">' + json.dumps(imgs) + '</script>' + tail_js)
    page = re.sub(r'<script id="qs-js">.*?</script>', '', page, flags=re.S)
    if 'id="f-feats"' not in page:
        page = page.replace("""'<div class="ficha-dims" id="f-dims"></div>' +""", """'<div class="ficha-dims" id="f-dims"></div>' +   '<div id="f-feats"></div>' +""", 1)
        page = re.sub(r"(document\.getElementById\('f-dims'\)\.textContent = [^;]*;)", r"\1   document.getElementById('f-feats').innerHTML = card.querySelector('.feats')?.innerHTML || '';", page, count=1)
    write(P + '.html', page)

    # acabados
    ah = read('acabados.html')
    a = ah.find('<script id="imgdata" type="application/json">') + len('<script id="imgdata" type="application/json">'); b = ah.find('</script>', a)
    AI = json.loads(ah[a:b])
    aimgs, asecs, ids, na, aidx = [], '', [], 0, []
    for sid0, tit, cols in ACAB:
        sid = f'{KEY}_{sid0}'; ids.append(sid); cards = ''
        for cl, nom, src in cols:
            imh = '<div class="no-img">—</div>'
            if src:
                m = re.search(r'<div id="' + re.escape(src) + r'" class="card[^"]*"[^>]*>\s*<div class="card-img"><img data-i="(\d+)"', ah)
                if m: aimgs.append(AI[int(m.group(1))]); imh = f'<img data-i="{len(aimgs) - 1}" alt="{e(nom)}" loading="lazy">'
            pid = 'p-' + cl
            grado = 'GR. B' if sid0.endswith('_B') else 'GR. A'
            txt = ('Laminado LPL grado B · textura Foresta · cubiertas Epure' if sid0.endswith('_B') else
                   'Laminado LPL grado A · cubiertas Epure' if sid0.endswith('_A') else 'Remate grado A · microtexturizado · componentes metálicos Epure')
            cards += (f'        <div id="{pid}" class="card">\n          <div class="card-img">{imh}</div>\n          <div class="card-body">\n'
                      f'            <span class="grupo-badge grupo-acab">{grado}</span>\n            <div class="nombre">{e(nom)}</div>\n'
                      f'            <div class="clave">{e(cl)}<button class="cp" data-clave="{e(cl)}" title="Copiar clave">⧉</button></div>\n'
                      f'            <div class="dims">{e(txt)}</div>\n          </div>\n        </div>\n')
            aidx.append({'p': KEY, 'id': pid, 't': f'epure acabado {nom} {cl} {txt}'.lower(), 'n': nom, 'c': cl, 'd': txt[:60], 'a': 1}); na += 1
        asecs += (f'    <div class="section" id="{sid}" data-proveedor="{KEY}">\n      <div class="section-header" style="background:#004A78">\n'
                  f'        <span class="section-title">{e(tit)}</span>\n        <span class="section-count">{len(cols)} acabados</span>\n      </div>\n'
                  f'      <div class="grid">\n{cards}      </div>\n    </div>\n\n')
    x0 = page.find('    <div class="section"'); x1 = page.find('    <p class="pie-vigencia">')
    acab = (page[:x0] + asecs + '    <p class="pie-vigencia">HWMX Epure — Acabados de la lista LATAM-MX-010 (pág. 20). Un acabado con textura distinta a la estándar se pide como especial '
            '(mínimo 5 paquetes, aprox. 125 hojas de material) y puede no ser factible.</p>\n' + page[page.find('  </main>', x1):])
    acab = re.sub(r'<script id="imgdata" type="application/json">.*?</script>', lambda m: '<script id="imgdata" type="application/json">' + json.dumps(aimgs) + '</script>', acab, count=1, flags=re.S)
    write(P + '-acabados.html', acab)

    # resumen, vigencia, Cerulean, lista PDF
    S = json.load(open(R + 'tools/split_summary.json', encoding='utf-8')); S[P] = [LABEL, N, na, ids]
    S = dict(sorted(S.items(), key=lambda kv: kv[1][0].lower())); json.dump(S, open(R + 'tools/split_summary.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    vt = read('tools/vigencias.json')
    if f'"{P}"' not in vt:
        vt = vt.replace('\n "wemeet"', f'\n "{P}":          {{"fecha": "{FECHA}",    "tipo": "lista",      "doc": "Lista de precios"}},\n "wemeet"', 1)
    write('tools/vigencias.json', vt)
    C = json.load(open(R + 'tools/cerulean.json', encoding='utf-8'))
    if P not in C['cargadas']: C['cargadas'].append(P); json.dump(C, open(R + 'tools/cerulean.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    os.makedirs(R + f'lp/{P}', exist_ok=True)
    json.dump({PDF: {'titulo': 'Epure Mexico Blending Program — Price List / Specification Guide (LATAM-MX-010)', 'vigencia': f'MXN · {LISTA} · 21 págs.', 'tag': 'Vigente'}},
              open(R + f'lp/{P}/meta.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

    # menú de proveedores en todas las páginas
    for fn in os.listdir(R):
        if not fn.endswith('.html') or fn == P + '.html' or fn == P + '-acabados.html': continue
        s = read(fn)
        if f'href="{P}.html"' in s:
            s2 = re.sub(rf'(href="{P}\.html">{LABEL}<span class="pi-n">)[^<]*(</span>)', lambda m: m.group(1) + str(N) + m.group(2), s)
            if s2 != s: write(fn, s2)
            continue
        m = re.search(r'<a class="prov-item[^"]*" href="hwmx\.html">', s)
        if not m: continue
        write(fn, s[:m.start()] + f'<a class="prov-item" href="{P}.html">{LABEL}<span class="pi-n">{N}</span></a>\n' + s[m.start():])

    # portada: mapas, índice, tarjeta (tier Good)
    s = read('index.html')
    if f'"{KEY}": "{P}.html"' not in s: s = s.replace('"WEMEET": "wemeet.html", ', f'"WEMEET": "wemeet.html", "{KEY}": "{P}.html", ', 1)
    if f'"{KEY}": "{LABEL}"' not in s: s = s.replace('"WEMEET": "HWMX WeMeet", ', f'"WEMEET": "HWMX WeMeet", "{KEY}": "{LABEL}", ', 1)
    assert f'"{KEY}": "{P}.html"' in s and f'"{KEY}": "{LABEL}"' in s
    a = s.find('<script id="idx" type="application/json">') + len('<script id="idx" type="application/json">'); b = s.find('</script>', a)
    I = [r for r in json.loads(s[a:b]) if r['p'] != KEY]
    pos = max(k for k, r in enumerate(I) if r['p'] == 'WEMEET') + 1
    I = I[:pos] + idx + aidx + I[pos:]
    s = s[:a] + json.dumps(I, ensure_ascii=False) + s[b:]
    th = [imgs[imgidx[k]] for k in ('cubierta-rectangular', 'charola-doble', 'cubierta-circular')]
    card = (f'<div class="home-card" data-prov-card="{KEY}" onclick="location.href=\'{P}.html\'"><div class="home-thumbs">' + ''.join(f'<img src="{u}" alt="" loading="lazy">' for u in th) + '</div>'
            f'<div class="home-card-top"><span class="home-card-name">{LABEL}<span class="card-tier">$</span></span><span class="home-card-sub">{LISTA}</span></div>'
            '<div class="home-card-desc">Programa Epure de Haworth México: cubiertas LPL de 28 mm para estaciones y mesas de juntas, charolas de cableado y accesorios de soporte.</div>'
            f'<div class="home-chips">{chips}</div><div class="home-card-foot"><span class="home-card-cta"></span><span class="home-hits" data-prov-hits="{KEY}"></span></div></div>')
    a = s.find(f'<div class="home-card" data-prov-card="{KEY}"')
    if a >= 0:
        b2 = s.find('<div class="home-card-foot">', a); b2 = s.find('</div></div>', b2) + len('</div></div>')
        s = s[:a] + s[b2:].lstrip('\n')
    m = s.find('<div class="home-card" data-prov-card="FORMA"')
    s = s[:m] + card + '\n' + s[m:]
    s = re.sub(r'Buscar en los [\d,]+', f'Buscar en los {len(I):,}', s)
    write('index.html', s)
    print(f'{P}.html: {N} claves · {na} acabados ({sum(1 for _, _, cs in ACAB for x in cs if x[2])} con imagen)')

if __name__ == '__main__':
    main()
