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
         (r'EPST-', 'Larguero de refuerzo (Stiffener)', 'ACCESORIOS', 'larguero', 9),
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

# acabados: Haworth LATAM Color Collection Dic 2026, solo México (págs. 19, 20 y 24). Imágenes en tools/epure_acab/<clave>.jpg
ACAB = [('MADERA_LPL_A', 'LPL sólido grado A', 'Laminado LPL grado A · textura Neomatt', [
            ('L-AW', 'Blanco Ártico', 'Laminado LPL grado A · textura estándar'), ('L-BAN', 'Blanco Absoluto', ''), ('L-BFN', 'Blanco Frosty', ''),
            ('L-AZN', 'Azul Zafiro', ''), ('L-GRN', 'Gris', ''), ('L-GCN', 'Gris Claro', ''), ('L-NGN', 'Negro', ''), ('L-OXN', 'Oxford', ''), ('L-VIN', 'Visión', '')]),
        ('MADERA_LPL_B', 'LPL texturizado grado B', 'Laminado LPL grado B · textura Foresta', [
            ('L-DU', 'Durango', ''), ('L-EI', 'Ébano Indi', ''), ('L-EP', 'Encino Polar', ''), ('L-FB', 'Fresno Bruma', ''), ('L-MO', 'Monarca', ''),
            ('L-NB', 'Nogal Británico', ''), ('L-NN', 'Nogal Neo', ''), ('L-PC', 'Precompuesto Ceniza', ''), ('L-RM', 'Roble Mérida', ''), ('L-RS', 'Roble Santana', ''),
            ('L-TURN', 'Turmalina', 'NEO'), ('L-NQN', 'Niquel', 'NEO'), ('L-TULN', 'Tulum', 'NEO'), ('L-ROMN', 'Romero', 'NEO')]),
        ('PINTURA_TRIM_MTX', 'Remate metálico microtexturizado grado A', 'Remate metálico grado A · microtexturizado', [
            ('TR-BL', 'Black', ''), ('TR-GS', 'Metallic Gray', ''), ('TR-NW', 'Natural White', '')]),
        ('PINTURA_TRIM_MATE', 'Remate metálico liso mate grado A', 'Remate metálico grado A · liso mate', [('TR-MXJ', 'Graphite', '')]),
        ('PINTURA_TRIM_BRILLO', 'Remate metálico liso brillante grado A', 'Remate metálico grado A · liso brillante', [
            ('TR-VJ', 'Met Green', ''), ('TR-AP', 'Polar Blue', ''), ('TR-AD', 'Nordic Blue', ''), ('TR-AX', 'Extra Blue', ''), ('TR-MR', 'Wine', ''), ('TR-RD', 'Red', '')])]
NOTA_NEO = 'Textura Neomatt · entrega 10 a 12 semanas y pedido mínimo equivalente a 50 cubiertas laminadas; confirmar disponibilidad.'
NOTA_ACAB_SEC = {'MADERA_LPL_A': 'Todos en textura Arauco Neomatt, excepto Blanco Ártico (textura estándar). Medidas especiales de cubierta: confirmar disponibilidad.',
                 'PINTURA_TRIM_MTX': 'En Epure, charolas de cableado, larguero (Stiffener) y placa de unión se surten solo en Black (TR-BL).'}

# agrupación: una tarjeta por tipo (y por profundidad en cubiertas); la ficha lista las medidas con su clave
def grupo(r):
    c = r['clave']; nom, sec, im, pg = tipo(c)
    m = re.match(r'WKTL-(\d{3,4})(\d{4})-', c)
    if m and not c.startswith('WKTL-12001200') and not c.startswith('WKTL-15001500'):
        prof = int(m.group(1)) / 1000
        return f'{nom} · {prof:.2f} m de profundidad', f'{nom}-{m.group(1)}', sec, im, pg
    return nom, nom, sec, im, pg

def opcion(r):
    c = r['clave']
    if c.startswith('EPST-'): return 'Estación doble de 1.20 m de fondo'
    m = re.match(r'WKTL-(\d{3,4})(\d{4})-', c)
    if m and not (c.startswith('WKTL-12001200') or c.startswith('WKTL-15001500')):
        return f'{int(m.group(2)) / 1000:.2f} m de ancho'
    return medida(r) or '—'

def tipo(c):
    for rx, nom, sec, img, pg in TIPOS:
        if re.match(rx, c): return nom, sec, img, pg
    raise ValueError(c)

def medida(r):
    m = re.search(r'\|\s*([^|]+)$', r['nombre'])
    return m.group(1).strip() if m and re.search(r'\d', m.group(1)) else ''

CSS = ('<style id="hw-ficha-feats">.card .feats{display:none}#f-feats{margin-top:10px;padding-top:10px;border-top:1px solid var(--border);font-size:.82rem;line-height:1.45;color:var(--petrol,#001D34)}'
       '#f-feats:empty{display:none}#f-feats b{display:block;font-size:.62rem;letter-spacing:.1em;text-transform:uppercase;color:#4D6171;margin-bottom:4px}'
       '#f-feats .ds{margin-bottom:10px}.card.epcard .card-img img{object-fit:contain;background:#fff;padding:6px}.ep-nota{font-size:.8rem;color:#4D6171;margin:-4px 0 14px}'
       '.claves table{width:100%;border-collapse:collapse;font-size:.8rem}.claves th{text-align:left;font-weight:600;font-size:.62rem;letter-spacing:.08em;text-transform:uppercase;color:#4D6171;padding:6px;border-bottom:1px solid #BFC6CC}'
       '.claves td{padding:5px 6px;border-bottom:1px solid #E6E7E8;vertical-align:top}.claves td:nth-child(2){white-space:nowrap;color:#001D34;font-weight:600}.claves td.nt{color:#4D6171;font-size:.74rem}.claves .cp{margin-left:6px}</style>')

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
    for r in rows:
        g = grupo(r); grp.setdefault(g[2], {}).setdefault(g[1], [g, []])[1].append(r)
    secs, pills, chips, idx, ncards = '', '', '', [], 0
    for sid0, tit, col in SECS:
        gs = grp.get(sid0, {})
        if not gs: continue
        sid = f'{KEY}_{sid0}'
        pills += f'      <a href="#{sid}" class="nav-pill" style="--accent:{col}">{e(tit)}</a>\n'
        chips += f'<a class="home-chip" href="{P}.html#{sid}" onclick="event.stopPropagation()">{e(tit)}</a>'
        cards = ''; nclaves = 0
        for gk, ((titulo, _, _, im, pg), rs) in gs.items():
            rs = sorted(rs, key=lambda r: [float(x) for x in re.findall(r'\d+\.\d+', opcion(r))] or [0])
            ncards += 1; nclaves += len(rs)
            r0 = rs[0]; desc = r0['desc'].split('\n')[0].strip()
            desc = re.sub(r' de (1\.20|1\.50) m(?=[,.;])', '', desc)
            desc = re.sub(r'\s*En [23] secciones(?: de \d+\.\d+ × \d+\.\d+ m| \(una pieza solo en Blanco Ártico\))?\.', '', desc).strip()
            filas = ''
            for r in rs:
                ex = re.findall(r'(En [23] secciones(?: de \d+\.\d+ × \d+\.\d+ m)?|una pieza solo en Blanco Ártico|solo grado A, Blanco Ártico)', r['desc'] + ' ' + r['nombre'])
                nota = ' · '.join(dict.fromkeys(x.rstrip('.').replace('una pieza solo en Blanco Ártico', 'en una pieza solo en Blanco Ártico').replace('solo grado A, Blanco Ártico', 'solo Blanco Ártico grado A') for x in ex))
                filas += (f'<tr><td>{e(opcion(r))}</td><td>{e(r["clave"])}<button class="cp" data-clave="{e(r["clave"])}" title="Copiar clave">⧉</button></td>'
                          f'<td class="nt">{e(nota)}</td></tr>')
            ops = [opcion(r) for r in rs]
            cl_txt = rs[0]['clave'] if len(rs) == 1 else f'{len(rs)} medidas'
            dims = (' / '.join(o.replace(' m de ancho', ' m') for o in ops) + (' de ancho' if 'de ancho' in ops[0] else '')) if len(rs) > 1 else (ops[0] if ops[0] != '—' else '')
            dimx = next((l.replace('Dimensiones:', '').strip().rstrip('.') for l in r0['desc'].split('\n')[1:] if 'Dimensiones' in l), '')
            if len(rs) == 1 and dimx: dims = dimx
            extra = 'Laminado LPL 28 mm' if r0['clave'].startswith(('WKTL', 'WTLK')) else 'Color negro' if 'negro' in desc.lower() else ''
            dims = ' · '.join(x for x in (dims, extra) if x)
            pid = 'p-' + re.sub(r'[^A-Za-z0-9]+', '-', gk).strip('-').lower()
            tabla = (f'<div class="claves"><b>Medidas disponibles · {len(rs)}</b><table><tr><th>Medida</th><th>Clave</th><th></th></tr>{filas}</table></div>')
            feats = (f'<div class="feats"><div class="ds"><b>Familia (generic code)</b>{e(r0["sc"])}</div><div class="ds"><b>Descripción</b>{e(desc)}</div>'
                     f'{tabla}<div class="ds" style="margin-top:10px"><b>Lista</b>Epure Mexico Blending Program · {LISTA} · pág. {pg}</div></div>')
            clave_html = (f'{e(cl_txt)}<button class="cp" data-clave="{e(cl_txt)}" title="Copiar clave">⧉</button>' if len(rs) == 1 else e(cl_txt))
            cards += (f'        <div id="{pid}" class="card epcard" data-pg="{pg}">\n'
                      f'          <div class="card-img"><img data-i="{img(im)}" alt="{e(titulo)}" loading="lazy"></div>\n          <div class="card-body">\n'
                      f'            <span class="grupo-badge grupo-wmt">{e(r0["sc"])}</span>\n'
                      f'            <div class="nombre">{e(titulo)}</div>\n'
                      f'            <div class="clave">{clave_html}</div>\n'
                      f'            <div class="dims">{e(dims)}</div>\n            {feats}\n          </div>\n        </div>\n')
            for r in rs:
                idx.append({'p': KEY, 'id': pid, 't': f'epure {r["sc"].lower()} {titulo} {opcion(r)} {desc} {r["nombre"]}'.lower()[:240],
                            'n': f'{titulo} · {opcion(r)}', 'c': r['clave'], 'd': dims[:40]})
        nota = f'      <p class="ep-nota">{e(NOTA_SEC[sid0])}</p>\n' if sid0 in NOTA_SEC else ''
        secs += (f'    <div class="section" id="{sid}" data-proveedor="{KEY}">\n      <div class="section-header" style="background:{col}">\n'
                 f'        <span class="section-title">{e(tit)}</span>\n        <span class="section-count">{len(gs)} productos · {nclaves} claves</span>\n      </div>\n{nota}'
                 f'      <div class="grid">\n{cards}      </div>\n    </div>\n\n')
    N = ncards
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
    for sid0, tit, txt0, cols in ACAB:
        sid = f'{KEY}_{sid0}'; ids.append(sid); cards = ''
        for cl, nom, flag in cols:
            aimgs.append('data:image/jpeg;base64,' + base64.b64encode(open(R + f'tools/epure_acab/{cl}.jpg', 'rb').read()).decode())
            txt = 'Laminado LPL grado B · textura Neomatt' if flag == 'NEO' else (flag or txt0)
            grado = 'GR. B' if '_B' in sid0 else 'GR. A'
            nota = f'\n            <div class="av-nota cond">{e(NOTA_NEO)}</div>' if flag == 'NEO' else ''
            cards += (f'        <div id="p-{cl}" class="card">\n          <div class="card-img"><img data-i="{len(aimgs) - 1}" alt="{e(nom)}" loading="lazy"></div>\n          <div class="card-body">\n'
                      f'            <span class="grupo-badge grupo-acab">{grado}</span>\n            <div class="nombre">{e(nom)}</div>\n'
                      f'            <div class="clave">{e(cl)}<button class="cp" data-clave="{e(cl)}" title="Copiar clave">⧉</button></div>\n'
                      f'            <div class="dims">{e(txt)}</div>{nota}\n          </div>\n        </div>\n')
            aidx.append({'p': KEY, 'id': f'p-{cl}', 't': f'epure acabado {nom} {cl} {txt}'.lower(), 'n': nom, 'c': cl, 'd': txt[:60], 'a': 1}); na += 1
        nsec = f'      <p class="ep-nota" style="font-size:.8rem;color:#4D6171;margin:-4px 0 14px">{e(NOTA_ACAB_SEC[sid0])}</p>\n' if sid0 in NOTA_ACAB_SEC else ''
        asecs += (f'    <div class="section" id="{sid}" data-proveedor="{KEY}">\n      <div class="section-header" style="background:#004A78">\n'
                  f'        <span class="section-title">{e(tit)}</span>\n        <span class="section-count">{len(cols)} acabados</span>\n      </div>\n{nsec}'
                  f'      <div class="grid">\n{cards}      </div>\n    </div>\n\n')
    x0 = page.find('    <div class="section"'); x1 = page.find('    <p class="pie-vigencia">')
    acab = (page[:x0] + asecs + '    <p class="pie-vigencia">HWMX Epure — Acabados Haworth México, LATAM Color Collection Dic 2026. Un acabado con textura distinta a la estándar se pide como especial '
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
    print(f'{P}.html: {N} productos · {len(idx)} claves · {na} acabados')

if __name__ == '__main__':
    main()
