"""WeMeeT: agrega a cada modelo de wemeet.html la descripción en español y sus claves por grado de tela
(-GA, -GC, -GD) tomadas de los pricebooks MFWM y MFUR. Sin precios. Idempotente.
Uso: python3 tools/wemeet_claves.py [MFWM.csv MFUR.csv]   (con CSVs, refresca tools/wemeet_claves.json)
Después: python3 tools/build_hubs.py && python3 tools/brand_2026.py"""
import csv, json, os, re, sys, html as H
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
J = R + 'tools/wemeet_claves.json'
e = H.escape
LISTA, FECHA = 'Lista Dic 2026', '2026-12'
NOTA_QGK = 'El ganging bracket (kit de unión) es el mismo para Nuqui y Urban: familia MFWM.'
GRADO = {'GA': 'Grado A', 'GC': 'Grado C', 'GD': 'Grado D'}

if len(sys.argv) > 1:
    rows = []
    for f in sys.argv[1:]:
        for r in csv.DictReader(open(f, encoding='utf-8-sig')):
            rows.append({'clave': r['Part Number'].strip(), 'nombre': r['Catalog Code'].strip(), 'desc': r['Part Description'].strip(), 'sc': r['Generic Code'].strip()})
    json.dump(rows, open(J, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
rows = json.load(open(J, encoding='utf-8'))

def base(c):  # clave del modelo sin grado; O/0 normalizados (la lista dice QOC90NNB, el pricebook Q0C90NNB)
    return re.sub(r'-G[A-D]$', '', c).replace('Q0C', 'QOC')

POR = {}
for r in rows: POR.setdefault(base(r['clave']), []).append(r)

CSS = ('<style id="hw-ficha-feats">.card .feats{display:none}#f-feats{margin-top:10px;padding-top:10px;border-top:1px solid var(--border);font-size:.82rem;line-height:1.45;color:var(--petrol,#001D34)}'
       '#f-feats:empty{display:none}#f-feats b{display:block;font-size:.62rem;letter-spacing:.1em;text-transform:uppercase;color:#4D6171;margin-bottom:4px}'
       '#f-feats .ds{margin-bottom:10px}.claves table{width:100%;border-collapse:collapse;font-size:.8rem}'
       '.claves th{text-align:left;font-weight:600;font-size:.62rem;letter-spacing:.08em;text-transform:uppercase;color:#4D6171;padding:6px;border-bottom:1px solid #BFC6CC}'
       '.wm-fam{display:inline-block!important;width:auto!important;align-self:flex-start;margin:2px 0 0;font-size:.6rem;font-weight:700;letter-spacing:.08em;color:#4D6171;border:1px solid #BFC6CC;border-radius:2px;padding:1px 5px;vertical-align:middle}'
       '.wm-nota{margin:6px 0 2px;font-size:.74rem;line-height:1.35;color:#E51938;font-weight:600}#f-feats .wm-nota{margin:0 0 10px;font-size:.84rem}'
       '.claves td{padding:5px 6px;border-bottom:1px solid #E6E7E8}.claves td:last-child{white-space:nowrap;color:#001D34;font-weight:600}.claves .cp{margin-left:6px}</style>')

def main():
    p = R + 'wemeet.html'; h = open(p, encoding='utf-8').read()
    h = re.sub(r'\s*<div class="feats wm">.*?</div><!--/wm-->', '', h, flags=re.S)
    h = re.sub(r'<span class="wm-fam">[^<]*</span>', '', h)
    h = re.sub(r'\s*<div class="wm-nota">[^<]*</div>', '', h)
    usados, faltan = set(), []
    def card(m):
        blk = m.group(0)
        c = re.search(r'<div class="clave">([^<]*)', blk).group(1).strip()
        rs = POR.get(base(c))
        if not rs: faltan.append(c); return blk
        usados.add(base(c))
        desc = rs[0]['desc'].split('\n')[0].strip()
        desc = re.sub(r'tela grado [A-D]', 'tela del grado elegido', desc)
        fam = rs[0]['sc']
        nota = NOTA_QGK if base(c) == 'EZWM-QGK' else ''
        filas = ''.join(f'<tr><td>{GRADO.get(r["clave"][-2:], "Única")}</td><td>{e(r["clave"])}<button class="cp" data-clave="{e(r["clave"])}" title="Copiar clave">⧉</button></td></tr>' for r in rs)
        feats = (f'\n            <div class="feats wm">' + (f'<div class="wm-nota">⚠ {e(nota)}</div>' if nota else '') +
                 f'<div class="ds"><b>Familia (generic code)</b>{e(fam)}</div><div class="ds"><b>Descripción</b>{e(desc)}</div>'
                 f'<div class="claves"><b>Claves por grado · {len(rs)}</b><table><tr><th>Grado de tela</th><th>Clave</th></tr>{filas}</table></div></div><!--/wm-->')
        blk = re.sub(r'(<span class="grupo-badge[^"]*">)[^<]*(</span>)', lambda b: b.group(1) + fam + b.group(2), blk, count=1)
        if nota: blk = re.sub(r'(<div class="dims">.*?</div>)', lambda d: d.group(1) + f'\n            <div class="wm-nota">⚠ {e(nota)}</div>', blk, count=1, flags=re.S)
        return re.sub(r'(<div class="dims">.*?</div>(?:\s*<div class="wm-nota">.*?</div>)?)', lambda d: d.group(1) + feats, blk, count=1, flags=re.S)
    h = re.sub(r'<div id="p-[^"]*" class="card".*?\n        </div>\n', card, h, flags=re.S)
    h = re.sub(r'<style id="hw-ficha-feats">.*?</style>', '', h, flags=re.S).replace('</head>', CSS + '</head>', 1)
    if 'id="f-feats"' not in h:
        h = h.replace("""'<div class="ficha-dims" id="f-dims"></div>' +""", """'<div class="ficha-dims" id="f-dims"></div>' +   '<div id="f-feats"></div>' +""", 1)
        h = re.sub(r"(document\.getElementById\('f-dims'\)\.textContent = [^;]*;)", r"\1   document.getElementById('f-feats').innerHTML = card.querySelector('.feats')?.innerHTML || '';", h, count=1)
    assert 'id="f-feats"' in h
    h = re.sub(r'data-fecha="[^"]*"', f'data-fecha="{FECHA}"', h)
    h = re.sub(r'<span class="badge-year">[^<]*</span>', f'<span class="badge-year">{LISTA}</span>', h)
    h = re.sub(r'(<p class="pie-vigencia">HWMX WeMeet — )Lista [^.]*\.', lambda m: m.group(1) + LISTA + '.', h)
    open(p, 'w', encoding='utf-8').write(h)
    vp = R + 'tools/vigencias.json'; vt = open(vp, encoding='utf-8').read()
    vt = re.sub(r'("wemeet":\s*\{"fecha": )"[^"]*"', lambda m: f'{m.group(1)}"{FECHA}"', vt); open(vp, 'w', encoding='utf-8').write(vt)
    mp = R + 'lp/wemeet/meta.json'
    if os.path.exists(mp):
        M = json.load(open(mp, encoding='utf-8'))
        for v in M.values(): v['vigencia'] = f'MXN · {LISTA} · v16-10-2026 · 19 págs.'
        json.dump(M, open(mp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    # portada: claves por grado en el texto de búsqueda
    ip = R + 'index.html'; s = open(ip, encoding='utf-8').read()
    def idx(m):
        t = json.loads(m.group(3)); t = re.sub(r' \[g\].*$', '', t)
        rs = POR.get(base(m.group(2).replace('p-', '').replace('-2', '') if m.group(2).endswith('QGK-2') else m.group(2)[2:]), [])
        if rs: t += ' [g] ' + rs[0]['sc'].lower() + ' ' + ' '.join(r['clave'].lower() for r in rs)
        return m.group(1) + json.dumps(t, ensure_ascii=False)
    s = re.sub(r'(\{"p": "WEMEET", "id": "(p-[^"]*)", "t": )("(?:[^"\\]|\\.)*")', idx, s)
    s = re.sub(r'(data-prov-card="WEMEET".*?<span class="home-card-sub">)[^<]*(</span>)', lambda m: m.group(1) + LISTA + m.group(2), s, count=1, flags=re.S)
    open(ip, 'w', encoding='utf-8').write(s)
    sin = sorted(set(POR) - usados)
    print(f'wemeet.html: {len(usados)} modelos con claves por grado · {len(rows)} claves del pricebook'
          + (f' · modelos sin claves: {faltan}' if faltan else '') + (f' · claves sin modelo: {sin}' if sin else ''))

if __name__ == '__main__':
    main()
