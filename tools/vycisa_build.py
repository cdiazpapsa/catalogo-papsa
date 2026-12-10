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

# (id de sección, título, color Haworth, prueba sobre la clave)
SECS = [('CRISTAL_TEMPLADO_CLARO', 'Cristal Templado Claro 6 mm', '#004A78', lambda c: c.startswith('CR6-') and c.endswith('-C')),
        ('CRISTAL_TEMPLADO_SATINADO', 'Cristal Templado Satinado 6 mm', '#006B66', lambda c: c.startswith('CR6-') and c.endswith('-S')),
        ('CRISTAL_TEMPLADO_9MM', 'Cristal Templado Claro 9 mm', '#001D34', lambda c: c.startswith('CR9-')),
        ('CRISTAL_LAMINADO_3_3', 'Cristal Laminado 3+3', '#4D6171', lambda c: c.startswith('CR3-')),
        ('CRISTAL_LAMINADO_4_4', 'Cristal Laminado 4+4 Templado', '#001D34', lambda c: c.startswith('CR4-'))]

def medidas(r):
    m = re.search(r'(\d\.\d+)\s*[x×]\s*(\d\.\d+)\s*m', r['nombre'])
    return round(float(m.group(1)) * 1000), round(float(m.group(2)) * 1000)

def ficha(r):
    w, l = medidas(r)
    nombre = re.sub(r'\s*\|\s*\d\.\d+\s*[x×]\s*\d\.\d+\s*m\s*$', '', r['nombre']).replace(' | ', ' · ')
    cuerpo = r['desc'].split('\n')[0].strip().rstrip('.')
    mat, _, canto = cuerpo.partition(';')
    canto = canto.strip()
    canto = canto[:1].upper() + canto[1:].replace(', con ', ' · ') if canto else ''
    dims = f'{w} × {l} mm · {mat.strip()}' + (f' · {canto}' if canto else '')
    feats = (f'<div class="feats"><b>Especificación</b><ul><li><span>Cristal</span>{e(mat.strip())}</li>'
             + (f'<li><span>Canto</span>{e(canto)}</li>' if canto else '')
             + f'<li><span>Medida</span>{w} × {l} mm</li><li><span>Lista</span>Vycisa · {LISTA}</li></ul></div>')
    return nombre, dims, feats, (w, l)

def main():
    h = read(P + '.html')
    claves = [r['clave'] for r in rows]
    assert len(claves) == len(set(claves)), 'claves repetidas en el pricebook'
    secs, pills, chips, idx, usadas = '', '', '', [], set()
    for sid0, tit, col, ok in SECS:
        rs = [r for r in rows if ok(r['clave'])]
        if not rs: continue
        rs.sort(key=lambda r: (r['clave'].rsplit('-', 1)[-1] if r['clave'].count('-') > 1 else '', medidas(r)))
        sid = f'{KEY}_{sid0}'
        pills += f'      <a href="#{sid}" class="nav-pill" style="--accent:{col}">{e(tit)}</a>\n'
        chips += f'<a class="home-chip" href="{P}.html#{sid}" onclick="event.stopPropagation()">{e(tit)}</a>'
        cards = ''
        for r in rs:
            c = r['clave']; usadas.add(c)
            nombre, dims, feats, _ = ficha(r)
            pid = 'p-' + re.sub(r'[^A-Za-z0-9-]', '-', c)
            cards += (f'        <div id="{pid}" class="card">\n          <div class="card-img"><div class="no-img">—</div></div>\n'
                      f'          <div class="card-body">\n            <span class="grupo-badge grupo-vyc">VYC</span>\n'
                      f'            <div class="nombre">{e(nombre)}</div>\n'
                      f'            <div class="clave">{e(c)}<button class="cp" data-clave="{e(c)}" title="Copiar clave">⧉</button></div>\n'
                      f'            <div class="dims">{e(dims)}</div>\n          </div>\n        </div>\n')
            idx.append({'p': KEY, 'id': pid, 't': f'vyc {nombre} {dims} {r["desc"]}'.lower().replace('\n', ' ')[:220], 'n': nombre, 'c': c, 'd': dims[:40]})
        secs += (f'    <div class="section" id="{sid}" data-proveedor="{KEY}">\n      <div class="section-header" style="background:{col}">\n'
                 f'        <span class="section-title">{e(tit)}</span>\n        <span class="section-count">{len(rs)} productos</span>\n      </div>\n'
                 f'      <div class="grid">\n{cards}      </div>\n    </div>\n\n')
    falt = set(claves) - usadas
    assert not falt, f'claves sin sección: {sorted(falt)}'
    N = len(idx)
    a = h.find('    <div class="section"'); b = h.find('    <p class="pie-vigencia">')
    h = h[:a] + secs + h[b:]
    h = re.sub(r'<p class="pie-vigencia">[^<]*</p>', f'<p class="pie-vigencia">{LABEL} — {LISTA}. Catálogo interno Haworth by Papsa; precios y disponibilidad sujetos a confirmación con el proveedor.</p>', h)
    h = re.sub(r'(<div class="sidebar-label">Categorías</div>\s*<div class="nav-group active">\n).*?(\s*</div>)', lambda m: m.group(1) + pills.rstrip('\n') + m.group(2), h, count=1, flags=re.S)
    h = re.sub(r'data-fecha="[^"]*"', f'data-fecha="{FECHA}"', h)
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
    s = re.sub(r'(data-prov-card="VYCISA".*?<div class="home-chips">).*?(</div>)', lambda m: m.group(1) + chips + m.group(2), s, count=1, flags=re.S)
    s = re.sub(r'Buscar en los [\d,]+', f'Buscar en los {len(I):,}', s)
    write('index.html', s)
    print(f'{P}.html: {N} claves en {sum(1 for x in SECS if any(x[3](c) for c in claves))} secciones · índice portada {len(I):,}')

if __name__ == '__main__':
    main()
