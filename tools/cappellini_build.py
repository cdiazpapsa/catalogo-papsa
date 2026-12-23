"""Genera el catálogo Cappellini x Cassina (tier Best) desde el pricebook Cappellini_Cassina_pricebook_2027.csv (SIN precios)
y la lista Cassina Price List € Export · Enero 2027. Crea cappellini.html (una tarjeta por modelo; la ficha lista variantes y claves),
la lista en lp/cappellini/, tarjeta en la portada, índice de búsqueda y entrada en el menú de todas las páginas.
Datos: tools/cappellini_claves.json (clave, nombre, descripción, generic code; SIN precios), tools/cappellini_img/pNN.jpg (fotos de la lista).
Uso: python3 tools/cappellini_build.py [pricebook.csv]
Después: python3 tools/build_lp.py && python3 tools/build_hubs.py && (tools/wemeet_telas.py, acabados_avisos.py,
acabados_subgrupos.py) && python3 tools/brand_2026.py"""
import csv, json, os, re, sys, base64, html as H
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
P, KEY, LABEL = 'cappellini', 'CAPPELLINI', 'Cappellini x Cassina'
LISTA, FECHA = 'Lista Ene 2027', '2027-01'
PDF = 'cappellini_cassina_pricelist_ene2027.pdf'
e = H.escape
def read(p): return open(R + p, encoding='utf-8').read()
def write(p, s): open(R + p, 'w', encoding='utf-8').write(s)

J = R + 'tools/cappellini_claves.json'
if len(sys.argv) > 1:
    rows = [{'clave': r['Part Number'].strip(), 'nombre': r['Catalog Code'].strip(), 'desc': r['Part Description'].strip(), 'sc': r['Generic Code'].strip()}
            for r in csv.DictReader(open(sys.argv[1], encoding='utf-8-sig'))]
    json.dump(rows, open(J, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
rows = json.load(open(J, encoding='utf-8'))

SECS = [('SILLONES', 'Sillones y sofás', '#001D34'), ('SILLAS', 'Sillas', '#4D6171'), ('MESAS', 'Mesas y mesas laterales', '#004A78'),
        ('ALMACEN', 'Almacenamiento y libreros', '#006B66'), ('RECAMARA', 'Recámara', '#001D34'), ('DECORACION', 'Floreros, objetos y espejos', '#4D6171'),
        ('TAPETES', 'Tapetes', '#004A78'), ('ACCESORIOS', 'Accesorios', '#006B66'), ('EXTERIOR', 'Exterior', '#001D34')]

TAP = 'Tapizado en tela grado E, F, L u O, piel Extra grado Y o piel natural grado Z, según el modelo (ver claves). Telas de la colección Cassina Indoor Ene 2027.'
LACA = ('18 colores de laca, en mate (LO) o brillante (LP): comfort 332, marron glacé 327, rosso cina 303, rosso amaranto 305, blu notte 306, nero 314, '
        'petrolio 339, polvere 342, crema 343, grigio cenere 344, pinot noir 345, apricot 350, dark aubergine 352, dark sepia 349, nuvola 353, zucca 354, '
        'rosso mattone 346, verde scuro 347.')
BIEL = 'Tela bielástica en blanco (/C01), naranja (/C16) o negro (/C54).'
FIBRA = 'Fibra de vidrio en rojo (/803), azul (/805), blanco (/806) o negro (/807).'
EXT = 'Estructura en terracota (/3) o blanco panna (/6).'
# modelo: (sección, imagen, página, tipo corto, diseño, año, acabados/colores, regex de clave para separar tarjetas)
M = [('Embryo Chair', 'SILLONES', 'p11', 11, 'Sillón pequeño', 'Marc Newson', 1988, BIEL),
     ('Felt Chair', 'SILLONES', 'p12', 12, 'Sillón pequeño', 'Marc Newson', 1993, FIBRA),
     ('InOut', 'SILLONES', 'p13', 13, 'Banca', 'Jean-Marie Massaud', 2001, FIBRA),
     ('Peacock', 'SILLONES', 'p14', 14, 'Sillón', 'Dror', 2009, 'Fieltro en rojo (/715), índigo (/716) o verde pino (/717).'),
     ('Proust', 'SILLONES', 'p15', 15, 'Sillón', 'Alessandro Mendini', 1978, 'Tela multicolor con patrón de puntos azul, gris y amarillo.'),
     ('Proust Geometrica', 'SILLONES', 'p16', 16, 'Sillón', 'Alessandro Mendini', 2009, 'Tela multicolor con patrón geométrico.'),
     ('Sofa with Arms', 'SILLONES', 'p17', 17, 'Sillón', 'Shiro Kuramata', 1982, TAP),
     ("Thinking Man's Chair", 'SILLONES', 'p18', 18, 'Sillón de metal', 'Jasper Morrison', 1988, EXT + ' La versión con rotulación solo se surte en terracota.'),
     ('Tube Chair', 'SILLONES', 'p19', 19, 'Sillón modular', 'Joe Colombo', 2016, BIEL + ' También en piel Extra grado Y.'),
     ('Wooden Chair', 'SILLONES', 'p20', 20, 'Sillón de madera', 'Marc Newson', 1992, ''),
     ('01 Chair', 'SILLAS', 'p22', 22, 'Silla', 'Shiro Kuramata', 1979, 'Piel Extra grado Y.'),
     ('S-Chair', 'SILLAS', 'p23', 23, 'Silla', 'Tom Dixon', 1991, 'Tejida en mimbre o paja, o tapizada en tela grado L, piel Extra grado Y o piel natural grado Z.'),
     ('Dolmen', 'MESAS', 'p25', 25, 'Mesa de mármol', 'Giulio Cappellini', 2019, 'Travertino o mármol Verde Alpi.'),
     ('Dolmen Color', 'MESAS', 'p26', 26, 'Mesa', 'Giulio Cappellini', 2025, LACA),
     ('DueVolte', 'MESAS', 'p28', 28, 'Mesa lateral', 'Antrei Hartikainen', 2026, 'Cemento texturizado en negro (/FM4) o mostaza (/FM5), o peltre pulido.'),
     ('Giunto', 'MESAS', 'p29', 29, 'Mesa lateral giratoria', 'Antrei Hartikainen', 2025, LACA),
     ('Ko-Ko', 'MESAS', 'p30', 30, 'Mesa lateral', 'Shiro Kuramata', 1986, 'Fresno teñido negro y asa cromada.'),
     ('Luce', 'MESAS', 'p31', 31, 'Mesa lateral de cristal', 'Giulio Cappellini, Antonio Facco', 2017, ''),
     ('A.B.C.', 'ALMACEN', 'p33', 33, 'Sistema de repisas', 'Alberto Meda', 2026,
      'Aluminio anodizado natural o pintura mate en negro gofrado (/OC4), rojo gofrado (/OC6) o champaña (/O74).'),
     ('Bookshelf', 'ALMACEN', 'p35', 35, 'Librero de doble vista', 'Shiro Kuramata', 1970, 'Madera laqueada blanco mate.'),
     ('Dinah', 'ALMACEN', 'p36', 36, 'Columna de cajones', 'Shiro Kuramata', 1970, 'Estructura negro mate y cajones blanco mate.'),
     ('Drop', 'ALMACEN', 'p37', 37, 'Librero de doble vista', 'Nendo', 2013, 'Metal pintado mate en blanco (/O01), negro (/O04) o lodo (/O71).'),
     ('Homage to Mondrian', 'ALMACEN', 'p38', 38, 'Gabinete', 'Shiro Kuramata', 1975, ''),
     ('Out Of Scale', 'ALMACEN', 'p39', 39, 'Credenza', 'Elena Salmistraro', 2026, 'Entrepaños en laca mate (LO), 18 colores; ver lista.'),
     ('Progetti Compiuti', 'ALMACEN', 'p40', 40, 'Cajonera', 'Shiro Kuramata', 1970, 'Fresno teñido negro; cajones laqueados blanco mate o de fresno según modelo.'),
     ('Pyramid', 'ALMACEN', 'p41', 41, 'Cajonera piramidal', 'Shiro Kuramata', 1968, 'Metacrilato transparente con cajones negros.'),
     ('Reti-co', 'ALMACEN', 'p42', 42, 'Credenza', 'Daisuke Kitagawa', 2025, 'Roble natural (/133) o roble teñido negro (/158).'),
     ('Revolving Cabinet', 'ALMACEN', 'p43', 43, 'Cajonera giratoria', 'Shiro Kuramata', 1970, 'Metacrilato rojo brillante.'),
     ('Uni', 'ALMACEN', 'p44', 44, 'Gabinete y credenza', 'Piero Lissoni', 2000, LACA),
     ('Uni Notte', 'ALMACEN', 'p46', 46, 'Cajonera', 'Piero Lissoni', 2025, LACA),
     ('Uni System', 'ALMACEN', 'p48', 48, 'Gabinete de pared y repisas', 'Piero Lissoni', 2025, LACA),
     ('Bed', 'RECAMARA', 'p51', 51, 'Cama tapizada', 'Jasper Morrison', 1991, TAP),
     ('Arya Vase', 'DECORACION', 'p54', 54, 'Florero de cristal soplado', 'Giulio Cappellini, Antonio Facco', 2020,
      'Cristal blanco (/VBI), chocolate (/VCI) o azul fuerza aérea (/VBL).'),
     ('Diavoletti Family', 'DECORACION', 'p55', 55, 'Florero de cerámica', 'Daniel Eltner, Alessandro Mendini', 2018, ''),
     ('Monofiore', 'DECORACION', 'p56', 56, 'Florero', 'Ronan Bouroullec', 1999, 'Policarbonato blanco.'),
     ('TassTumu', 'DECORACION', 'p56_2', 56, 'Juego de 4 floreros', 'Nendo', 2025, 'Cerámica mate: hiedra, salvia, raíz y cebolla.'),
     ('Trace', 'DECORACION', 'p57', 57, 'Florero y cuenco de cerámica', 'Francesco Forcellini', 2021, 'Cerámica blanca.'),
     ('Cross', 'DECORACION', 'p59', 59, 'Contenedor de pared', 'Thomas Eriksson', 1992, 'Blanco (/OC1), azul (/OC5) o rojo (/OC6).'),
     ('9217 EraOra', 'DECORACION', 'p60', 60, 'Reloj de pared', 'James Irvine', 1992, ''),
     ('Mirror', 'DECORACION', 'p62', 62, 'Espejo de piso', 'Jasper Morrison', 1997, ''),
     ('A-Punti Collection', 'TAPETES', 'p64', 64, 'Tapete', 'Carlotta Fortuna', 2026,
      'Yute natural (/JT1) o azul marino (/JT2); lana natural (/LN4) o café (/LN5).'),
     ('Hangman', 'ACCESORIOS', 'p67', 67, 'Perchero', 'Marc Newson', 1993, ''),
     ('POH - Patchwork Oval Hemisphere', 'ACCESORIOS', 'p67_2', 67, 'Banca de edición numerada', 'Raphael Navot', 2012, ''),
     ('Steel Pipe Drink Trolley', 'ACCESORIOS', 'p68', 68, 'Carrito', '', 0, ''),
     ("Thinking Man's Chair Lido", 'EXTERIOR', 'p70', 70, 'Sillón de exterior', 'Jasper Morrison', 2023, EXT),
     ('Vendicari Lido · Silla', 'EXTERIOR', 'p71', 71, 'Silla de exterior', 'Jangir Maddadi', 2023, EXT),
     ('Vendicari Lido · Sillón', 'EXTERIOR', 'p72', 72, 'Sillón de exterior', 'Jangir Maddadi', 2023, EXT),
     ('Vendicari Lido · Mesa', 'EXTERIOR', 'p73', 73, 'Mesa de exterior', 'Jangir Maddadi', 2023, EXT)]
MD = {m[0]: m for m in M}

def modelo(r):
    l = r['nombre'].split(' | ')[0].strip()
    if l == 'Vendicari Lido':
        return 'Vendicari Lido · ' + ('Silla' if r['clave'].startswith('VN-5') else 'Sillón' if r['clave'].startswith('VN-1') else 'Mesa')
    return l

def partes(r):
    """(variante en español, medidas) a partir de la descripción del pricebook."""
    ls = r['desc'].split('\n')
    v = re.sub(r'^De la línea .*? de Cappellini\.\s*', '', ls[0]).strip()
    dm = next((l.replace('Dimensiones:', '').strip().rstrip('.') for l in ls[1:] if 'Dimensiones' in l), '')
    return v, dm

CSS = ('<style id="hw-ficha-feats">.card .feats{display:none}#f-feats{margin-top:10px;padding-top:10px;border-top:1px solid var(--border);font-size:.82rem;line-height:1.45;color:var(--petrol,#001D34)}'
       '#f-feats:empty{display:none}#f-feats b{display:block;font-size:.62rem;letter-spacing:.1em;text-transform:uppercase;color:#4D6171;margin-bottom:4px}'
       '#f-feats .ds{margin-bottom:10px}.card.cpcard .card-img img{object-fit:contain;background:#fff;padding:6px}'
       '.claves table{width:100%;border-collapse:collapse;font-size:.8rem}.claves th{text-align:left;font-weight:600;font-size:.62rem;letter-spacing:.08em;text-transform:uppercase;color:#4D6171;padding:6px;border-bottom:1px solid #BFC6CC}'
       '.claves td{padding:5px 6px;border-bottom:1px solid #E6E7E8;vertical-align:top}.claves td:nth-child(3){white-space:nowrap;color:#001D34;font-weight:600}.claves td.md{white-space:nowrap;color:#4D6171;font-size:.74rem}.claves .cp{margin-left:6px}</style>')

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
    SEARCH = re.sub(r'placeholder="[^"]*"', f'placeholder="Buscar en {LABEL} por modelo, clave, diseñador o medida…"', SEARCH)
    SEARCH = re.sub(r'<button id="qs-toggle".*?</button>', '', SEARCH)
    imgs, imgidx = [], {}
    def img(nombre):
        if nombre not in imgidx:
            imgidx[nombre] = len(imgs)
            imgs.append('data:image/jpeg;base64,' + base64.b64encode(open(R + f'tools/cappellini_img/{nombre}.jpg', 'rb').read()).decode())
        return imgidx[nombre]
    grp = {}
    for r in rows:
        mo = modelo(r)
        if mo not in MD: raise ValueError(f'Modelo sin mapear: {mo} ({r["clave"]})')
        grp.setdefault(MD[mo][1], {}).setdefault(mo, []).append(r)
    faltan = [m[0] for m in M if not any(m[0] in g for g in grp.values())]
    assert not faltan, faltan
    secs, pills, chips, idx, ncards = '', '', '', [], 0
    for sid0, tit, col in SECS:
        gs = grp.get(sid0, {})
        if not gs: continue
        sid = f'{KEY}_{sid0}'
        pills += f'      <a href="#{sid}" class="nav-pill" style="--accent:{col}">{e(tit)}</a>\n'
        chips += f'<a class="home-chip" href="{P}.html#{sid}" onclick="event.stopPropagation()">{e(tit)}</a>'
        cards = ''; nclaves = 0
        for mo in [m[0] for m in M if m[0] in gs]:
            rs = gs[mo]; _, _, im, pg, tipo, dis, an, col_txt = MD[mo]
            ncards += 1; nclaves += len(rs)
            filas = ''
            for r in rs:
                v, dm = partes(r)
                filas += (f'<tr><td>{e(v)}</td><td class="md">{e(dm)}</td><td>{e(r["clave"])}<button class="cp" data-clave="{e(r["clave"])}" title="Copiar clave">⧉</button></td></tr>')
            v0, dm0 = partes(rs[0])
            if len(rs) == 1:
                cl_txt = rs[0]['clave']; dims = ' · '.join(x for x in (tipo, dm0) if x)
            else:
                cl_txt = f'{len(rs)} claves'; dims = f'{tipo} · {len(rs)} opciones'
            pid = 'p-' + re.sub(r'[^A-Za-z0-9]+', '-', mo).strip('-').lower()
            diseno = f'{dis} · {an}' if dis else ''
            tabla = (f'<div class="claves"><b>Opciones y claves · {len(rs)}</b><table><tr><th>Descripción</th><th>Medidas</th><th>Clave</th></tr>{filas}</table></div>')
            feats = ('<div class="feats">' + (f'<div class="ds"><b>Diseño</b>{e(diseno)}</div>' if diseno else '')
                     + (f'<div class="ds"><b>Acabados y colores</b>{e(col_txt)}</div>' if col_txt else '')
                     + f'{tabla}<div class="ds" style="margin-top:10px"><b>Lista</b>Cassina Price List € (Export) · {LISTA} · pág. {pg}</div></div>')
            clave_html = (f'{e(cl_txt)}<button class="cp" data-clave="{e(cl_txt)}" title="Copiar clave">⧉</button>' if len(rs) == 1 else e(cl_txt))
            cards += (f'        <div id="{pid}" class="card cpcard">\n'
                      f'          <div class="card-img"><img data-i="{img(im)}" alt="{e(mo)}" loading="lazy"></div>\n          <div class="card-body">\n'
                      f'            <span class="grupo-badge grupo-wmt">{e(rs[0]["sc"])}</span>\n'
                      f'            <div class="nombre">{e(mo)}</div>\n'
                      f'            <div class="clave">{clave_html}</div>\n'
                      f'            <div class="dims">{e(dims)}</div>\n            {feats}\n          </div>\n        </div>\n')
            for r in rs:
                v, dm = partes(r)
                idx.append({'p': KEY, 'id': pid, 't': f'cappellini cassina {mo} {tipo} {dis} {v} {dm} {r["nombre"]} {r["clave"].replace("-", "_")}'.lower()[:260],
                            'n': f'{mo} · {v}'[:90], 'c': r['clave'], 'd': (dm or tipo)[:40]})
        secs += (f'    <div class="section" id="{sid}" data-proveedor="{KEY}">\n      <div class="section-header" style="background:{col}">\n'
                 f'        <span class="section-title">{e(tit)}</span>\n        <span class="section-count">{len(gs)} modelos · {nclaves} claves</span>\n      </div>\n'
                 f'      <div class="grid">\n{cards}      </div>\n    </div>\n\n')
    N = ncards
    pie = (f'    <p class="pie-vigencia">{LABEL} — Cassina Price List € (Export, sin IVA), {LISTA}. En la lista de Cassina las claves se escriben con guion bajo '
           f'(EC_1 = EC-1). Tela del cliente (COM) se cotiza en grado E y piel del cliente (COL) en grado F. Catálogo interno Haworth by Papsa; '
           f'precios y disponibilidad sujetos a confirmación con el proveedor.</p>\n')
    page = (head + '<div class="layout">\n  <nav class="sidebar">\n    <div class="sidebar-label">Proveedores</div>\n' + sidebar_with(side_prov, P, N)
            + '\n\n    <div class="sidebar-label">Categorías</div>\n    <div class="nav-group active">\n' + pills + '    </div>\n  </nav>\n  <main class="main">\n'
            + SEARCH + secs + pie + '  </main>\n</div>\n'
            + '<script id="imgdata" type="application/json">' + json.dumps(imgs) + '</script>' + tail_js)
    page = re.sub(r'<script id="qs-js">.*?</script>', '', page, flags=re.S)
    if 'id="f-feats"' not in page:
        page = page.replace("""'<div class="ficha-dims" id="f-dims"></div>' +""", """'<div class="ficha-dims" id="f-dims"></div>' +   '<div id="f-feats"></div>' +""", 1)
        page = re.sub(r"(document\.getElementById\('f-dims'\)\.textContent = [^;]*;)", r"\1   document.getElementById('f-feats').innerHTML = card.querySelector('.feats')?.innerHTML || '';", page, count=1)
    write(P + '.html', page)

    # resumen, vigencia, lista PDF (no está cargada en Cerulean)
    S = json.load(open(R + 'tools/split_summary.json', encoding='utf-8')); S[P] = [LABEL, N, 0, []]
    S = dict(sorted(S.items(), key=lambda kv: kv[1][0].lower())); json.dump(S, open(R + 'tools/split_summary.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    vt = read('tools/vigencias.json')
    if f'"{P}"' not in vt:
        vt = vt.replace('\n "dimob"', f'\n "{P}":      {{"fecha": "{FECHA}",    "tipo": "lista",      "doc": "Price List Ene 2027 · EUR"}},\n "dimob"', 1)
    assert f'"{P}"' in vt
    write('tools/vigencias.json', vt); json.loads(vt)
    json.dump({PDF: {'titulo': 'Cappellini x Cassina — Price List € (Export, sin IVA)', 'vigencia': f'EUR · Enero 2027 · 75 págs.', 'tag': 'Vigente'}},
              open(R + f'lp/{P}/meta.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

    # menú de proveedores en todas las páginas (orden alfabético)
    for fn in os.listdir(R):
        if not fn.endswith('.html') or fn == P + '.html': continue
        s = read(fn)
        if f'href="{P}.html"' in s:
            s2 = re.sub(rf'(href="{P}\.html">{re.escape(LABEL)}<span class="pi-n">)[^<]*(</span>)', lambda m: m.group(1) + str(N) + m.group(2), s)
            if s2 != s: write(fn, s2)
            continue
        its = list(re.finditer(r'<a class="prov-item[^"]*" href="([a-z]+)\.html">([^<]*)<span', s))
        if not its: continue
        nxt = next((m for m in its if H.unescape(m.group(2)).lower() > LABEL.lower()), None)
        if not nxt: continue
        write(fn, s[:nxt.start()] + f'<a class="prov-item" href="{P}.html">{LABEL}<span class="pi-n">{N}</span></a>\n' + s[nxt.start():])

    # portada: mapas, índice, tarjeta (tier Best)
    s = read('index.html')
    if f'"{KEY}": "{P}.html"' not in s: s = s.replace('"BUZZISPACE": "buzzispace.html", ', f'"BUZZISPACE": "buzzispace.html", "{KEY}": "{P}.html", ', 1)
    if f'"{KEY}": "{LABEL}"' not in s: s = s.replace('"BUZZISPACE": "BuzziSpace", ', f'"BUZZISPACE": "BuzziSpace", "{KEY}": "{LABEL}", ', 1)
    assert f'"{KEY}": "{P}.html"' in s and f'"{KEY}": "{LABEL}"' in s
    a = s.find('<script id="idx" type="application/json">') + len('<script id="idx" type="application/json">'); b = s.find('</script>', a)
    I = [r for r in json.loads(s[a:b]) if r['p'] != KEY]
    pos = max(k for k, r in enumerate(I) if r['p'] == 'BUZZISPACE') + 1
    I = I[:pos] + idx + I[pos:]
    s = s[:a] + json.dumps(I, ensure_ascii=False) + s[b:]
    th = [imgs[imgidx[k]] for k in ('p11', 'p26', 'p15')]
    card = (f'<div class="home-card" data-prov-card="{KEY}" onclick="location.href=\'{P}.html\'"><div class="home-thumbs">' + ''.join(f'<img src="{u}" alt="" loading="lazy">' for u in th) + '</div>'
            f'<div class="home-card-top"><span class="home-card-name">{LABEL}<span class="card-tier">$$$</span></span><span class="home-card-sub">{LISTA}</span></div>'
            '<div class="home-card-desc">Mobiliario de autor de Cappellini (grupo Cassina): sillones, sillas, mesas, almacenamiento, recámara, decoración y exterior. Lista en euros.</div>'
            f'<div class="home-chips">{chips}</div><div class="home-card-foot"><span class="home-card-cta"></span><span class="home-hits" data-prov-hits="{KEY}"></span></div></div>')
    a = s.find(f'<div class="home-card" data-prov-card="{KEY}"')
    if a >= 0:
        b2 = s.find('<div class="home-card-foot">', a); b2 = s.find('</div></div>', b2) + len('</div></div>')
        s = s[:a] + s[b2:].lstrip('\n')
    m = s.find('<div class="home-card" data-prov-card="HWSEATING"')
    s = s[:m] + card + '\n' + s[m:]
    s = re.sub(r'Buscar en los [\d,]+', f'Buscar en los {len(I):,}', s)
    write('index.html', s)
    print(f'{P}.html: {N} modelos · {len(idx)} claves')

if __name__ == '__main__':
    main()
