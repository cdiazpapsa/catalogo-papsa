"""HWMX Metropolitan (hwmx.html): agrega a cada modelo la descripción en español, su familia (generic code)
en la etiqueta y sus claves por tapizado (-GA tela grado A, -BL-GE piel reconstituida grado E), del pricebook MKSS. Sin precios. Idempotente.
Uso: python3 tools/hwmx_claves.py [MKSS.csv]   (con CSV, refresca tools/hwmx_claves.json)
Después: python3 tools/build_hubs.py && python3 tools/brand_2026.py"""
import csv, json, os, re, sys, html as H
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
J = R + 'tools/hwmx_claves.json'
P, KEY = 'hwmx', 'HWMX'
LISTA, FECHA = 'Social Spaces · Dic 2026', '2026-12'
# acabados del brochure Metropolitan Sourcing Program 2025, pág. 5 (tools/hwmx_acabados/)
ACAB = [('TELAS_TELA', 'Tapizado en tela · grado A', [
            ('Atenea', ['Carmin', 'Latte', 'Navy', 'Silver', 'Snow', 'Stone']), ('Element', ['Emerald', 'Mustard']),
            ('Montreal', ['Rose', 'Sand', 'Ash', 'Charcoal', 'Ocean']), ('Velvet', ['Terracota']),
            ('Victory', ['Grey', 'Ivory', 'Orion Blue', 'Teal', 'Thunder'])], 'Tela grado A'),
        ('TELAS_PIEL', 'Tapizado en piel reconstituida · grado E', [('B. Leather', ['Palomino', 'Gris', 'Beige'])], 'Piel reconstituida (bonded leather) grado E · solo Verona'),
        ('MADERA_PATAS', 'Acabados de patas', [('Madera', ['Natural', 'Negra', 'Nogal'])], 'Solo para patas')]
# claves de la lista LATAM Social Spaces (Mar 2025), pág. 7
CLAVE_ACAB = {'Atenea Carmin': 'AT-CAR', 'Atenea Latte': 'AT-LAT', 'Atenea Navy': 'AT-NAV', 'Atenea Silver': 'AT-SIL', 'Atenea Snow': 'AT-SN', 'Atenea Stone': 'AT-ST',
              'Element Emerald': 'EL-EME', 'Element Mustard': 'EL-MUS', 'Montreal Ash': 'MO-ASH', 'Montreal Charcoal': 'MO-CHA', 'Montreal Ocean': 'MO-OCE',
              'Montreal Rose': 'MO-ROS', 'Montreal Sand': 'MO-SAN', 'Velvet Terracota': 'VE-TER', 'Victory Ivory': 'VI-IVO', 'Victory Grey': 'VI-GRE',
              'Victory Orion Blue': 'VI-ORI', 'Victory Teal': 'VI-TEA', 'Victory Thunder': 'VI-THU', 'B. Leather Palomino': 'BL-PA', 'B. Leather Gris': 'BL-GR',
              'B. Leather Beige': 'BL-BE', 'Natural': 'WO-NAT', 'Nogal': 'WO-NOG', 'Negra': 'WO-NEG'}
NOTA_ACAB = 'Los acabados pueden variar según el sofá: confirmar disponibilidad antes de ingresar el pedido.'
e = H.escape

if len(sys.argv) > 1:
    rows = [{'clave': r['Part Number'].strip(), 'nombre': r['Catalog Code'].strip(), 'desc': r['Part Description'].strip(), 'sc': r['Generic Code'].strip()}
            for r in csv.DictReader(open(sys.argv[1], encoding='utf-8-sig'))]
    json.dump(rows, open(J, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
rows = json.load(open(J, encoding='utf-8'))

def base(c): return re.sub(r'(-BL)?-G[A-E]$', '', c)
def tapiz(c):
    m = re.search(r'(-BL)?-G([A-E])$', c)
    return (f'Piel reconstituida grado {m.group(2)}' if m.group(1) else f'Tela grado {m.group(2)}') if m else 'Única'

POR = {}
for r in rows: POR.setdefault(base(r['clave']), []).append(r)

CSS = ('<style id="hw-ficha-feats">.card .feats{display:none}#f-feats{margin-top:10px;padding-top:10px;border-top:1px solid var(--border);font-size:.82rem;line-height:1.45;color:var(--petrol,#001D34)}'
       '#f-feats:empty{display:none}#f-feats b{display:block;font-size:.62rem;letter-spacing:.1em;text-transform:uppercase;color:#4D6171;margin-bottom:4px}'
       '#f-feats .ds{margin-bottom:10px}.claves table{width:100%;border-collapse:collapse;font-size:.8rem}'
       '.claves th{text-align:left;font-weight:600;font-size:.62rem;letter-spacing:.08em;text-transform:uppercase;color:#4D6171;padding:6px;border-bottom:1px solid #BFC6CC}'
       '.claves td{padding:5px 6px;border-bottom:1px solid #E6E7E8}.claves td:last-child{white-space:nowrap;color:#001D34;font-weight:600}.claves .cp{margin-left:6px}</style>')

def acabados(h):
    import base64
    imgs, secs, ids, n, aidx = [], '', [], 0, []
    for sid0, tit, cols, txt in ACAB:
        sid = f'{KEY}_{sid0}'; ids.append(sid); cards = ''; k = 0
        for col, colores in cols:
            for c in colores:
                nom = f'{col} {c}' if col != 'Madera' else c
                cl = CLAVE_ACAB[nom]
                slug = re.sub(r'[^a-z0-9]+', '-', (nom if col != 'B. Leather' else f'b. leather {c}').lower()).strip('-')
                i = len(imgs); imgs.append('data:image/jpeg;base64,' + base64.b64encode(open(R + f'tools/hwmx_acabados/{slug}.jpg', 'rb').read()).decode())
                pid = 'p-' + re.sub(r'[^A-Za-z0-9]+', '-', f'{sid0}-{nom}').strip('-')
                cards += (f'        <div id="{pid}" class="card">\n          <div class="card-img"><img data-i="{i}" alt="{e(nom)}" loading="lazy"></div>\n'
                          f'          <div class="card-body">\n            <span class="grupo-badge grupo-hwmx">MKSS</span>\n'
                          f'            <div class="nombre">{e(nom if col != "Madera" else "Madera " + c.lower())}</div>\n'
                          f'            <div class="clave">{e(cl)}<button class="cp" data-clave="{e(cl)}" title="Copiar clave">⧉</button></div>\n'
                          f'            <div class="dims">{e(col if col != "Madera" else "Madera")} · {e(txt)} · Milano, Verona y Palermo</div>\n          </div>\n        </div>\n'
                          .replace(' · solo Verona · Milano, Verona y Palermo', ' · solo Verona').replace('Madera · Solo para patas · Milano, Verona y Palermo', 'Madera · solo para patas · Milano, Verona y Palermo'))
                aidx.append({'p': KEY, 'id': pid, 't': f'mkss ⧉ {nom.lower()} {cl.lower()} {txt.lower()}', 'n': nom, 'c': cl, 'd': txt[:60], 'a': 1})
                k += 1; n += 1
        secs += (f'    <div class="section" id="{sid}" data-proveedor="{KEY}">\n      <div class="section-header" style="background:#004A78">\n'
                 f'        <span class="section-title">{e(tit)}</span>\n        <span class="section-count">{k} acabados</span>\n      </div>\n'
                 f'      <div class="grid">\n{cards}      </div>\n    </div>\n\n')
    a = h.find('    <div class="section"'); b = h.find('    <p class="pie-vigencia">')
    out = h[:a] + secs + f'    <p class="pie-vigencia">HWMX Metropolitan — Acabados del Metropolitan Sourcing Program (México). {NOTA_ACAB}</p>\n' + h[h.find('  </main>', b):]
    out = re.sub(r'<script id="imgdata" type="application/json">.*?</script>', lambda m: '<script id="imgdata" type="application/json">' + json.dumps(imgs) + '</script>', out, count=1, flags=re.S)
    open(R + P + '-acabados.html', 'w', encoding='utf-8').write(out)
    S = json.load(open(R + 'tools/split_summary.json', encoding='utf-8')); S[P][2] = n; S[P][3] = ids
    json.dump(S, open(R + 'tools/split_summary.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return aidx

def main():
    p = R + P + '.html'; h = open(p, encoding='utf-8').read()
    h = re.sub(r'\s*<div class="feats hx">.*?</div><!--/hx-->', '', h, flags=re.S)
    usados, faltan = set(), []
    def card(m):
        blk = m.group(0)
        c = re.search(r'<div class="clave">([^<]*)', blk).group(1).strip()
        rs = POR.get(base(c))
        if not rs: faltan.append(c); return blk
        usados.add(base(c))
        fam = rs[0]['sc']
        desc = rs[0]['desc'].split('\n')[0].strip()
        if len(rs) > 1: desc = re.sub(r'tela grado [A-E]', 'tela o piel según la clave', desc)
        filas = ''.join(f'<tr><td>{tapiz(r["clave"])}</td><td>{e(r["clave"])}<button class="cp" data-clave="{e(r["clave"])}" title="Copiar clave">⧉</button></td></tr>' for r in rs)
        feats = (f'\n            <div class="feats hx"><div class="ds"><b>Familia (generic code)</b>{e(fam)}</div><div class="ds"><b>Descripción</b>{e(desc)}</div>'
                 f'<div class="claves"><b>Claves por tapizado · {len(rs)}</b><table><tr><th>Tapizado</th><th>Clave</th></tr>{filas}</table></div></div><!--/hx-->')
        blk = re.sub(r'(<span class="grupo-badge[^"]*">)[^<]*(</span>)', lambda b: b.group(1) + fam + b.group(2), blk, count=1)
        return re.sub(r'(<div class="dims">.*?</div>)', lambda d: d.group(1) + feats, blk, count=1, flags=re.S)
    h = re.sub(r'<div id="p-[^"]*" class="card".*?\n        </div>\n', card, h, flags=re.S)
    h = re.sub(r'<style id="hw-ficha-feats">.*?</style>', '', h, flags=re.S).replace('</head>', CSS + '</head>', 1)
    if 'id="f-feats"' not in h:
        h = h.replace("""'<div class="ficha-dims" id="f-dims"></div>' +""", """'<div class="ficha-dims" id="f-dims"></div>' +   '<div id="f-feats"></div>' +""", 1)
        h = re.sub(r"(document\.getElementById\('f-dims'\)\.textContent = [^;]*;)", r"\1   document.getElementById('f-feats').innerHTML = card.querySelector('.feats')?.innerHTML || '';", h, count=1)
    assert 'id="f-feats"' in h
    h = h.replace('1.47m x D 0.87m x H 0.78m', '1.46m x D 0.87m x H 0.78m')  # MI02A: lista y pricebook dicen 146 cm
    h = re.sub(r'data-fecha="[^"]*"', f'data-fecha="{FECHA}"', h)
    h = re.sub(r'<span class="badge-year">[^<]*</span>', f'<span class="badge-year">{LISTA}</span>', h)
    h = re.sub(r'(<p class="pie-vigencia">HWMX Metropolitan — )[^.]*\.', lambda m: m.group(1) + LISTA + '.', h)
    open(p, 'w', encoding='utf-8').write(h)
    aidx = acabados(h)
    vp = R + 'tools/vigencias.json'; vt = open(vp, encoding='utf-8').read()
    vt = re.sub(r'("hwmx":\s*\{"fecha": )"[^"]*"', lambda m: f'{m.group(1)}"{FECHA}"', vt); open(vp, 'w', encoding='utf-8').write(vt)
    ip = R + 'index.html'; s = open(ip, encoding='utf-8').read()
    def idx(m):
        t = json.loads(m.group(3)); t = re.sub(r' \[g\].*$', '', t)
        rs = POR.get(base(m.group(2)[2:]), [])
        if rs: t += ' [g] ' + rs[0]['sc'].lower() + ' ' + ' '.join(r['clave'].lower() for r in rs)
        return m.group(1) + json.dumps(t, ensure_ascii=False)
    s = re.sub(rf'(\{{"p": "{KEY}", "id": "(p-[^"]*)", "t": )("(?:[^"\\]|\\.)*")', idx, s)
    a = s.find('<script id="idx" type="application/json">') + len('<script id="idx" type="application/json">'); b = s.find('</script>', a)
    I = [r for r in json.loads(s[a:b]) if not (r['p'] == KEY and r.get('a'))]
    pos = max(k for k, r in enumerate(I) if r['p'] == KEY) + 1
    I = I[:pos] + aidx + I[pos:]
    s = s[:a] + json.dumps(I, ensure_ascii=False) + s[b:]
    s = re.sub(r'Buscar en los [\d,]+', f'Buscar en los {len(I):,}', s)
    s = re.sub(r'(data-prov-card="HWMX".*?<span class="home-card-sub">)[^<]*(</span>)', lambda m: m.group(1) + LISTA + m.group(2), s, count=1, flags=re.S)
    open(ip, 'w', encoding='utf-8').write(s)
    sin = sorted(set(POR) - usados)
    print(f'{P}.html: {len(usados)} modelos con claves · {len(rows)} claves del pricebook'
          + (f' · modelos sin claves: {faltan}' if faltan else '') + (f' · claves sin modelo: {sin}' if sin else ''))

if __name__ == '__main__':
    main()
