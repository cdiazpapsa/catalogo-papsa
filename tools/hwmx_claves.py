"""HWMX Metropolitan (hwmx.html): agrega a cada modelo la descripción en español, su familia (generic code)
en la etiqueta y sus claves por tapizado (-GA tela grado A, -BL-GE piel reconstituida grado E), del pricebook MKSS. Sin precios. Idempotente.
Uso: python3 tools/hwmx_claves.py [MKSS.csv]   (con CSV, refresca tools/hwmx_claves.json)
Después: python3 tools/build_hubs.py && python3 tools/brand_2026.py"""
import csv, json, os, re, sys, html as H
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
J = R + 'tools/hwmx_claves.json'
P, KEY = 'hwmx', 'HWMX'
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
    open(p, 'w', encoding='utf-8').write(h)
    ip = R + 'index.html'; s = open(ip, encoding='utf-8').read()
    def idx(m):
        t = json.loads(m.group(3)); t = re.sub(r' \[g\].*$', '', t)
        rs = POR.get(base(m.group(2)[2:]), [])
        if rs: t += ' [g] ' + rs[0]['sc'].lower() + ' ' + ' '.join(r['clave'].lower() for r in rs)
        return m.group(1) + json.dumps(t, ensure_ascii=False)
    s = re.sub(rf'(\{{"p": "{KEY}", "id": "(p-[^"]*)", "t": )("(?:[^"\\]|\\.)*")', idx, s)
    open(ip, 'w', encoding='utf-8').write(s)
    sin = sorted(set(POR) - usados)
    print(f'{P}.html: {len(usados)} modelos con claves · {len(rows)} claves del pricebook'
          + (f' · modelos sin claves: {faltan}' if faltan else '') + (f' · claves sin modelo: {sin}' if sin else ''))

if __name__ == '__main__':
    main()
