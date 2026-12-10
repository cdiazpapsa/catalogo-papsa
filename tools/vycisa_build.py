"""Regenera las secciones de vycisa.html desde el pricebook completo de Vycisa (Lista Dic 2026, R01).
Datos: tools/vycisa_claves.json (clave, nombre, descripción; SIN precios: el catálogo no publica precios).
Actualiza: vycisa.html (secciones, menú, pie), conteos del menú en todas las páginas, tools/split_summary.json,
tools/vigencias.json, índice y tarjeta de la portada.
Uso: python3 tools/vycisa_build.py [pricebook.csv]   (con CSV, primero refresca tools/vycisa_claves.json)
Después: python3 tools/build_hubs.py && python3 tools/brand_2026.py"""
import csv, json, os, re, sys, html as H
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
P, KEY, LABEL = 'vycisa', 'VYCISA', 'Vycisa'
LISTA, FECHA = 'Lista Dic 2026', '2026-12'
e = H.escape
def read(p): return open(R + p, encoding='utf-8').read()
def write(p, s): open(R + p, 'w', encoding='utf-8').write(s)

J = R + 'tools/vycisa_claves.json'
if len(sys.argv) > 1:
    rows = [{'clave': r['Part Number'].strip(), 'nombre': r['Catalog Code'].strip(), 'desc': r['Part Description'].strip()}
            for r in csv.DictReader(open(sys.argv[1], encoding='utf-8-sig'))]
    json.dump(rows, open(J, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
rows = json.load(open(J, encoding='utf-8'))

# Tipos (secciones) → una tarjeta por altura con la tabla de medidas y claves en la ficha.
SECS = [('CRISTAL_TEMPLADO_CLARO', 'Cristal Templado Claro 6 mm', '#004A78', lambda c: c.startswith('CR6-') and c.endswith('-C')),
        ('CRISTAL_TEMPLADO_SATINADO', 'Cristal Templado Satinado 6 mm', '#006B66', lambda c: c.startswith('CR6-') and c.endswith('-S')),
        ('CRISTAL_TEMPLADO_9MM', 'Cristal Templado Claro 9 mm', '#001D34', lambda c: c.startswith('CR9-')),
        ('CRISTAL_LAMINADO_3_3_BLANCA', 'Cristal Laminado 3+3 · Intercapa Blanca', '#4D6171', lambda c: c.startswith('CR3-') and c.endswith('-B')),
        ('CRISTAL_LAMINADO_3_3_COLOR', 'Cristal Laminado 3+3 · Pintado a Color', '#4D6171', lambda c: c.startswith('CR3-') and c.endswith('-CO')),
        ('CRISTAL_LAMINADO_4_4', 'Cristal Laminado 4+4 Templado', '#001D34', lambda c: c.startswith('CR4-'))]
# miniatura por tipo (tools/vycisa_img/) y notas por tipo
IMG = {'CRISTAL_TEMPLADO_CLARO': 'transparente', 'CRISTAL_TEMPLADO_SATINADO': 'satinado', 'CRISTAL_TEMPLADO_9MM': 'transparente',
       'CRISTAL_LAMINADO_3_3_BLANCA': 'blanco', 'CRISTAL_LAMINADO_3_3_COLOR': 'color', 'CRISTAL_LAMINADO_4_4': 'transparente'}
NOTA = {'CRISTAL_LAMINADO_3_3_COLOR': 'Importante: definir el color con referencia Pantone o Comex al ingresar el pedido.'}

def medidas(r):
    m = re.search(r'(\d\.\d+)\s*[x×]\s*(\d\.\d+)\s*m', r['nombre'])
    return round(float(m.group(1)) * 1000), round(float(m.group(2)) * 1000)

def spec(r):
    cuerpo = r['desc'].split('\n')[0].strip().rstrip('.')
    mat, _, canto = cuerpo.partition(';')
    canto = canto.strip()
    return mat.strip(), (canto[:1].upper() + canto[1:].replace(', con ', ' · ') if canto else '')

CSS = ('<style id="hw-ficha-feats">.card .feats{display:none}#f-feats{margin-top:10px;padding-top:10px;border-top:1px solid var(--border);font-size:.82rem;line-height:1.45;color:var(--petrol,#001D34)}'
       '#f-feats:empty{display:none}#f-feats b{display:block;font-size:.62rem;letter-spacing:.1em;text-transform:uppercase;color:#4D6171;margin-bottom:4px}'
       '#f-feats .ds{margin-bottom:10px}.claves{margin-top:6px}.claves .cl-wrap{max-height:52vh;overflow:auto;border-top:1px solid #BFC6CC}'
       '.claves table{width:100%;border-collapse:collapse;font-size:.8rem}.claves th{text-align:left;font-weight:600;font-size:.62rem;letter-spacing:.08em;text-transform:uppercase;color:#4D6171;padding:6px;border-bottom:1px solid #BFC6CC}'
       '.card-img{position:relative}.vyc-alto{position:absolute;right:10px;bottom:8px;font-size:.7rem;font-weight:600;color:#001D34;background:rgba(255,255,255,.85);padding:2px 6px;border-radius:2px}'
       '.vyc-nota{margin:6px 0 2px;font-size:.74rem;line-height:1.35;color:#E51938;font-weight:600}#f-feats .vyc-nota{margin:0 0 10px;font-size:.84rem}'
       '.claves td{padding:5px 6px;border-bottom:1px solid #E6E7E8}.claves td:last-child{white-space:nowrap;color:#001D34;font-weight:600}.claves .cp{margin-left:6px}</style>')

def main():
    import base64
    h = read(P + '.html')
    imgs = sorted(set(IMG.values()))
    data = ['data:image/jpeg;base64,' + base64.b64encode(open(R + f'tools/vycisa_img/{n}.jpg', 'rb').read()).decode() for n in imgs]
    claves = [r['clave'] for r in rows]
    assert len(claves) == len(set(claves)), 'claves repetidas en el pricebook'
    secs, pills, chips, idx, usadas, ncards = '', '', '', [], set(), 0
    for sid0, tit, col, ok in SECS:
        rs = [r for r in rows if ok(r['clave'])]
        if not rs: continue
        sid = f'{KEY}_{sid0}'
        pills += f'      <a href="#{sid}" class="nav-pill" style="--accent:{col}">{e(tit)}</a>\n'
        chips += f'<a class="home-chip" href="{P}.html#{sid}" onclick="event.stopPropagation()">{e(tit)}</a>'
        alturas = {}
        for r in rs: alturas.setdefault(medidas(r)[0], []).append(r)
        cards = ''
        for alt in sorted(alturas):
            grp = sorted(alturas[alt], key=lambda r: medidas(r)[1]); ncards += 1
            mat, canto = spec(grp[0])
            largos = [medidas(r)[1] for r in grp]
            pid = f'p-{sid0.lower().replace("_", "-")}-{alt}'
            filas = ''.join(f'<tr><td>{alt} × {medidas(r)[1]} mm</td><td>{e(r["clave"])}<button class="cp" data-clave="{e(r["clave"])}" title="Copiar clave">⧉</button></td></tr>' for r in grp)
            nota = NOTA.get(sid0, '')
            nota_html = f'<div class="vyc-nota">⚠ {e(nota)}</div>' if nota else ''
            feats = (f'<div class="feats">{nota_html}<div class="ds"><b>Especificación</b>{e(mat)}' + (f' · {e(canto)}' if canto else '') + '</div>'
                     f'<div class="claves"><b>Medidas disponibles · {len(grp)} claves</b><div class="cl-wrap"><table><tr><th>Medida (alto × largo)</th><th>Clave</th></tr>{filas}</table></div></div></div>')
            dims = f'{len(grp)} medidas · largo de {min(largos)} a {max(largos)} mm' + (f' · {canto}' if canto else '')
            cards += (f'        <div id="{pid}" class="card">\n          <div class="card-img"><img data-i="{imgs.index(IMG[sid0])}" alt="{e(tit)}" loading="lazy"><span class="vyc-alto">{alt} mm</span></div>\n'
                      f'          <div class="card-body">\n            <span class="grupo-badge grupo-vyc">VYC</span>\n'
                      f'            <div class="nombre">{e(tit)}</div>\n'
                      f'            <div class="clave">Alto {alt} mm</div>\n'
                      f'            <div class="dims">{e(dims)}</div>\n            {nota_html}\n            {feats}\n          </div>\n        </div>\n')
            for r in grp:
                usadas.add(r['clave']); w, l = medidas(r)
                idx.append({'p': KEY, 'id': pid, 't': f'vyc {tit} {w} x {l} mm {r["desc"]}'.lower().replace('\n', ' ')[:220],
                            'n': f'{tit} · {w} × {l} mm', 'c': r['clave'], 'd': f'{w} × {l} mm'})
        secs += (f'    <div class="section" id="{sid}" data-proveedor="{KEY}">\n      <div class="section-header" style="background:{col}">\n'
                 f'        <span class="section-title">{e(tit)}</span>\n        <span class="section-count">{len(alturas)} alturas · {len(rs)} claves</span>\n      </div>\n'
                 f'      <div class="grid">\n{cards}      </div>\n    </div>\n\n')
    falt = set(claves) - usadas
    assert not falt, f'claves sin sección: {sorted(falt)}'
    N = ncards
    a = h.find('    <div class="section"'); b = h.find('    <p class="pie-vigencia">')
    h = h[:a] + secs + h[b:]
    h = re.sub(r'<p class="pie-vigencia">[^<]*</p>', f'<p class="pie-vigencia">{LABEL} — {LISTA}. Catálogo interno Haworth by Papsa; precios y disponibilidad sujetos a confirmación con el proveedor.</p>', h)
    h = re.sub(r'(<div class="sidebar-label">Categorías</div>\s*<div class="nav-group active">\n).*?(\s*</div>)', lambda m: m.group(1) + pills.rstrip('\n') + m.group(2), h, count=1, flags=re.S)
    h = re.sub(r'data-fecha="[^"]*"', f'data-fecha="{FECHA}"', h)
    h = re.sub(r'<span class="badge-year">[^<]*</span>', f'<span class="badge-year">{LISTA}</span>', h)
    h = re.sub(r'<style id="hw-ficha-feats">.*?</style>', '', h, flags=re.S).replace('</head>', CSS + '</head>', 1)
    h = re.sub(r'<script id="imgdata" type="application/json">.*?</script>', lambda m: '<script id="imgdata" type="application/json">' + json.dumps(data) + '</script>', h, count=1, flags=re.S)
    if 'id="f-feats"' not in h:
        h = h.replace("""'<div class="ficha-dims" id="f-dims"></div>' +""", """'<div class="ficha-dims" id="f-dims"></div>' +   '<div id="f-feats"></div>' +""", 1)
        h = re.sub(r"(document\.getElementById\('f-dims'\)\.textContent = [^;]*;)", r"\1   document.getElementById('f-feats').innerHTML = card.querySelector('.feats')?.innerHTML || '';", h, count=1)
    assert 'id="f-feats"' in h, 'no se pudo agregar la tabla a la ficha'
    write(P + '.html', h)
    # conteo en menús de todas las páginas
    for fn in os.listdir(R):
        if not fn.endswith('.html'): continue
        s = read(fn)
        s2 = re.sub(rf'(href="{P}\.html">{LABEL}<span class="pi-n">)[^<]*(</span>)', lambda m: m.group(1) + str(N) + m.group(2), s)
        if s2 != s: write(fn, s2)
    S = json.load(open(R + 'tools/split_summary.json', encoding='utf-8')); S[P][1] = N
    json.dump(S, open(R + 'tools/split_summary.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    vt = read('tools/vigencias.json')
    vt = re.sub(r'("vycisa":\s*\{"fecha": )"[^"]*",(\s*"tipo": "lista",\s*"doc": )"[^"]*"', lambda m: f'{m.group(1)}"{FECHA}",{m.group(2)}"{LISTA}"', vt)
    write('tools/vigencias.json', vt)
    # portada: índice de búsqueda y tarjeta
    s = read('index.html')
    a = s.find('<script id="idx" type="application/json">') + len('<script id="idx" type="application/json">'); b = s.find('</script>', a)
    I = json.loads(s[a:b]); pos = next(k for k, r in enumerate(I) if r['p'] == KEY)
    I = [r for r in I if r['p'] != KEY]; I = I[:pos] + idx + I[pos:]
    s = s[:a] + json.dumps(I, ensure_ascii=False) + s[b:]
    s = re.sub(r'(data-prov-card="VYCISA".*?<span class="home-card-sub">)[^<]*(</span>)', lambda m: m.group(1) + LISTA + m.group(2), s, count=1, flags=re.S)
    s = re.sub(r'(data-prov-card="VYCISA".*?<div class="home-card-desc">)[^<]*(</div>)',
               lambda m: m.group(1) + 'Vidrios y Cristales Industrializados: cristal templado claro y satinado de 6 mm, templado de 9 mm y laminado 3+3 y 4+4, con canto recto pulido y esquinas redondeadas, en medidas estándar para pantallas y mamparas.' + m.group(2), s, count=1, flags=re.S)
    from PIL import Image; import io
    th = ''
    for n in ('transparente', 'satinado', 'color'):
        im = Image.open(R + f'tools/vycisa_img/{n}.jpg'); im.thumbnail((240, 180)); buf = io.BytesIO(); im.save(buf, 'JPEG', quality=80)
        th += f'<img src="data:image/jpeg;base64,{base64.b64encode(buf.getvalue()).decode()}" alt="" loading="lazy">'
    s = re.sub(r'(data-prov-card="VYCISA"[^>]*><div class="home-thumbs">).*?(</div>)', lambda m: m.group(1) + th + m.group(2), s, count=1, flags=re.S)
    s = re.sub(r'(data-prov-card="VYCISA".*?<div class="home-chips">).*?(</div>)', lambda m: m.group(1) + chips + m.group(2), s, count=1, flags=re.S)
    s = re.sub(r'Buscar en los [\d,]+', f'Buscar en los {len(I):,}', s)
    write('index.html', s)
    print(f'{P}.html: {N} tarjetas por alto · {len(idx)} claves en {sum(1 for x in SECS if any(x[3](c) for c in claves))} secciones · índice portada {len(I):,}')

if __name__ == '__main__':
    main()
