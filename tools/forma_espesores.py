"""Acabados (acabados.html) · Forma (MOES): resalta los espesores disponibles por acabado de madera y agranda las tarjetas.
Cada acabado de melamina muestra los espesores estándar 16 / 19 / 28 mm (en Petrol los disponibles, en gris tachado los que no se surten)
más los extra (12 mm; MDF 15 y 18 mm). Sin dato → «Espesor: consultar». El texto original de .dims se guarda en un comentario <!--d0:…-->.
Idempotente. Correr después de tools/acabados_subgrupos.py."""
import os, re, html as H
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
P = R + 'acabados.html'
BASE = ('16', '19', '28')

CSS = ('<style id="esp-css">'
       '#g-forma .grid{grid-template-columns:repeat(auto-fill,minmax(240px,1fr))!important}'
       '#g-forma .card-img{height:210px!important;padding:12px 12px 4px!important}'
       '#g-forma .card-img img{max-height:196px!important;width:100%;object-fit:cover;border:1px solid #BFC6CC}'
       '#g-forma .nombre{font-size:1rem!important}#g-forma .dims{font-size:.72rem!important;line-height:1.4}'
       '.esp{display:flex;flex-wrap:wrap;align-items:center;gap:5px;margin:8px 0 6px}'
       '.esp-l{width:100%;font-size:.6rem;letter-spacing:.1em;text-transform:uppercase;color:#4D6171;font-weight:600}'
       '.mm{display:inline-block;padding:4px 9px;border-radius:3px;font-size:.82rem;font-weight:700;line-height:1;border:1.5px solid #001D34}'
       '.mm.on{background:#001D34;color:#fff}'
       '.mm.off{border-color:#BFC6CC;color:#BFC6CC;text-decoration:line-through;font-weight:500}'
       '.mm.mdf{background:#004A78;border-color:#004A78;color:#fff}'
       '.mm.nd{border-color:#E51938;color:#E51938;font-size:.72rem}'
       '.esp-ley{margin:0 0 14px;padding:10px 14px;background:#F2EFDE;border-left:4px solid #001D34;font-size:.8rem;color:#001D34;line-height:1.5}'
       '.esp-ley .mm{font-size:.7rem;padding:2px 6px;margin:0 2px}'
       '</style>')
LEY = ('<div class="esp-ley"><!--esp-ley--><b>Espesores de melamina:</b> cada acabado muestra los espesores en que se surte. '
       '<span class="mm on">16 mm</span> disponible · <span class="mm off">19 mm</span> no se surte en ese acabado · '
       '<span class="mm mdf">MDF 15 mm</span> solo en MDF · <span class="mm nd">Consultar</span> sin dato en la lista. '
       'Confirma el espesor antes de cotizar cubiertas y muebles.</div>')

def limpia(d):
    """Texto de la tarjeta sin la lista de espesores (ya van en los chips)."""
    mat = 'MDF melamínico' if 'MDF' in d else 'Melamina PBO'
    tex = re.search(r'Textura (NEOMATT|FORESTA)', d, re.I)
    ct = re.search(r'Contratipo\s+(.*)$', d)
    partes = [mat + (f' · textura {tex.group(1).capitalize()}' if tex else ''), 'cubiertas y muebles de madera']
    if ct:
        c = re.sub(r'\s+', ' ', ct.group(1)).strip()
        c = re.sub(r'^RW\s*', '', c).strip()
        partes.append('Contratipo Ralph Wilson' + (f' {c}' if c and c.upper() != 'RW' else ''))
    return ' · '.join(partes)

def chips(d):
    mm = re.findall(r'(\d{2})\s*mm', d)
    if 'MDF' in d:
        return '<span class="esp-l">Espesores</span>' + ''.join(f'<span class="mm mdf">MDF {x} mm</span>' for x in mm)
    if not mm:
        return '<span class="esp-l">Espesores</span><span class="mm nd">Espesor: consultar</span>'
    out = [f'<span class="mm on">{x} mm</span>' for x in mm if x not in BASE]
    out += [f'<span class="mm {"on" if x in mm else "off"}">{x} mm</span>' for x in BASE]
    return '<span class="esp-l">Espesores</span>' + ''.join(out)

def main():
    s = open(P, encoding='utf-8').read()
    i = s.find('<script id="imgdata"'); body, tail = s[:i], s[i:]
    body = re.sub(r'<style id="esp-css">.*?</style>', '', body, flags=re.S)
    body = re.sub(r'\s*<div class="esp">.*?</div><!--/esp-->', '', body, flags=re.S)
    body = re.sub(r'\s*<div class="esp-ley"><!--esp-ley-->.*?</div>', '', body, flags=re.S)
    # restaurar el texto original
    body = re.sub(r'<!--d0:(.*?)--><div class="dims">[^<]*</div>', lambda m: f'<div class="dims">{H.escape(H.unescape(m.group(1)), quote=False)}</div>', body)
    a = body.find('id="g-forma"'); b = body.find('<div class="prov-group" id=', a + 20); b = len(body) if b < 0 else b
    g = body[a:b]; n = 0
    def card(m):
        nonlocal n
        sec, d = m.group(1), H.unescape(m.group(3))
        if 'Panel Melaminico' not in d and 'MDF' not in d: return m.group(0)
        n += 1
        return (m.group(1) + m.group(2) + f'<!--d0:{H.escape(d, quote=False).replace("--", "- -")}--><div class="dims">{H.escape(limpia(d), quote=False)}</div>'
                + f'\n            <div class="esp">{chips(d)}</div><!--/esp-->')
    g = re.sub(r'(<div id="forma--p-[^"]+" class="card"[^>]*>(?:(?!<div id=).)*?)(\s*)<div class="dims">([^<]*)</div>', card, g, flags=re.S)
    g = g.replace('</div>\n    <div class="section" id="forma--FORMA_ACABADOS_DE_MADERA_GRADO_A"',
                  '</div>\n    ' + LEY + '\n    <div class="section" id="forma--FORMA_ACABADOS_DE_MADERA_GRADO_A"', 1)
    assert 'esp-ley' in g, 'no se encontró la sección Madera Grado A de Forma'
    body = body[:a] + g + body[b:]
    body = body.replace('</head>', CSS + '</head>', 1)
    open(P, 'w', encoding='utf-8').write(body + tail)
    print(f'acabados.html: espesores en {n} acabados de Forma')

if __name__ == '__main__':
    main()
