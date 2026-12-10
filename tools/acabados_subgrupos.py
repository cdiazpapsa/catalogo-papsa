"""Acabados (acabados.html): dentro de cada sección de telas y tapices, ordena y separa las tarjetas por grado y por
nombre de tela con subtítulos («Grado A · Crepe · 12»). Madera y pintura conservan su orden.
Idempotente. Correr después de tools/build_hubs.py y tools/wemeet_telas.py, antes de tools/brand_2026.py."""
import os, re, html as H
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'

def txt(s): return H.unescape(re.sub(r'<[^>]+>', '', s)).strip()

def grado(sec_tit, badge, nombre, dims):
    if re.search(r'remate', dims + nombre, re.I): return 'Remates'
    if re.search(r'grado papsa', sec_tit + dims, re.I): return 'Grado Papsa'
    for s in (dims, badge, nombre, sec_tit):
        m = re.search(r'\b(?:Gdo|grado|Grado|GR\.?|CAT)\s*([A-F])\b', s)
        if m: return f'Grado {m.group(1)}'
        m = re.search(r'\bCortina ([A-F])\b', s)
        if m: return f'Cortina {m.group(1)}'
    t = re.sub(r'\s*\(.*?\)|\s*[—·-]\s*Grado.*$', '', sec_tit).strip()
    return t or 'Sin grado'

def tela(prov, nombre, dims, clave):
    m = re.search(r'Línea ([^·]+)', dims)
    if m: return m.group(1).strip()
    m = re.match(r'Tela ([^·]+?) ·', dims + ' ·')
    if m and prov != 'labenze' and prov != 'panorama': return m.group(1).strip()
    m = re.match(r'(?:Tela|Remate)\s+([^·]+?)\s*·', nombre)
    if m: return m.group(1).strip()
    if prov in ('buzzispace', 'hwmx'): return dims.split(' · ')[0].strip()
    if prov == 'emeco': return nombre
    if re.search(r'remate', nombre, re.I): return 'Pintura en polvo'
    return dims.split(' · ')[0].strip() or nombre

ORD_G = lambda g: (0 if g.startswith('Grado') else 1 if g.startswith('Cortina') else 3 if g == 'Remates' else 2, g)

CSS = ('<style id="subg-css">.grid > .subg{grid-column:1/-1;display:flex;align-items:center;gap:10px;margin:30px 0 6px;padding:10px 16px;'
       'background:#4D6171;color:#fff;border-radius:3px;font-size:.8rem;letter-spacing:.08em;text-transform:uppercase;font-weight:600}'
       '.grid > .subg:first-child{margin-top:4px}.grid > .subg b{color:#fff;font-weight:700}.grid > .subg span{margin-left:auto;font-weight:400;letter-spacing:.02em;text-transform:none;opacity:.85}'
       '.grid > .subg.vacio{display:none}.main.tableview .grid > .subg{display:none}</style>')
JS = ('<script id="subg-js">(function(){function upd(){document.querySelectorAll(".grid").forEach(function(g){var h=null,n=0;'
      '[].forEach.call(g.children,function(el){if(el.classList.contains("subg")){if(h)h.classList.toggle("vacio",!n);h=el;n=0;}'
      'else if(el.classList.contains("card")&&el.style.display!=="none"&&!el.hidden)n++;});if(h)h.classList.toggle("vacio",!n);});}'
      'var f=window.filterCards;if(f){window.filterCards=function(){var r=f.apply(this,arguments);upd();return r;};}'
      'document.addEventListener("click",function(e){if(e.target.closest(".chip"))setTimeout(upd,0);});})();</script>')

def main():
    p = R + 'acabados.html'; h = open(p, encoding='utf-8').read()
    h = re.sub(r'\s*<div class="subg">.*?</div><!--/subg-->', '', h)
    h = re.sub(r'<style id="subg-css">.*?</style>', '', h, flags=re.S); h = re.sub(r'<script id="subg-js">.*?</script>', '', h, flags=re.S)
    resumen = []
    def seccion(m):
        blk = m.group(0)
        prov = m.group(1); mat = m.group(2)
        sec_tit = txt(re.search(r'section-title">(.*?)</span>', blk).group(1))
        if mat != 'telas' and not (prov == 'wemeet'): return blk
        g0 = blk.find('<div class="grid">') + len('<div class="grid">'); g1 = blk.rfind('</div>', 0, blk.rfind('</div>'))
        inner = blk[g0:g1]
        cards = re.findall(r'\s*<div id="[^"]+" class="card.*?\n\s*</div>\n\s*</div>(?=\n)', inner, re.S)
        if len(cards) < 2 or ''.join(cards).strip() != inner.strip().rstrip() and len(''.join(cards)) < len(inner.strip()) * 0.95:
            return blk
        info = []
        for k, c in enumerate(cards):
            badge = txt((re.search(r'grupo-badge[^"]*">(.*?)</span>', c) or [None, ''])[1] if re.search(r'grupo-badge[^"]*">(.*?)</span>', c) else '')
            nombre = txt(re.search(r'class="nombre">(.*?)</div>', c).group(1)) if 'class="nombre"' in c else ''
            dims = txt(re.search(r'class="dims">(.*?)</div>', c).group(1)) if 'class="dims"' in c else ''
            clave = txt(re.search(r'class="clave">(.*?)<', c).group(1)) if 'class="clave"' in c else ''
            info.append((grado(sec_tit, badge, nombre, dims), tela(prov, nombre, dims, clave), k, c))
        orden_t = {}
        for g, t, k, c in info: orden_t.setdefault((g, t), k)
        info.sort(key=lambda x: (ORD_G(x[0]), orden_t[(x[0], x[1])], x[2]))
        out, prev = '', None
        cuenta = {}
        for g, t, k, c in info: cuenta[(g, t)] = cuenta.get((g, t), 0) + 1
        for g, t, k, c in info:
            if (g, t) != prev:
                out += f'\n        <div class="subg"><b>{H.escape(g)} · {H.escape(t)}</b><span>{cuenta[(g, t)]} {"color" if cuenta[(g, t)] == 1 else "colores"}</span></div><!--/subg-->'
                prev = (g, t)
            out += c
        resumen.append(f'{prov}: {sec_tit} → {len(cuenta)} subgrupos')
        return blk[:g0] + out + '\n      ' + blk[g1:]
    h = re.sub(r'    <div class="section" id="([a-z]+)--[^"]+" data-mat="([a-z]+)".*?(?=    <div class="section" id=|    </div>\n    <div class="prov-group"|    </div>\n    <p class="pie-vigencia">|    </div>\n  </main>)',
               seccion, h, flags=re.S)
    h = h.replace('</head>', CSS + '</head>', 1)
    h = h.replace('</body>', JS + '</body>', 1)
    open(p, 'w', encoding='utf-8').write(h)
    print('\n'.join(resumen))

if __name__ == '__main__':
    main()
