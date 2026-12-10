"""WeMeeT · Acabados: pone miniatura a las telas Crepe, Stella y Addison (tedesa.com.mx) y Silvertex por clave (sancal.com) en acabados.html.
Imágenes en tools/wemeet_telas/<línea>-<color>.jpg. Idempotente: si la tarjeta ya tiene imagen, la reemplaza.
Correr después de tools/build_hubs.py (que conserva las imágenes) y antes de tools/brand_2026.py."""
import json, os, re, base64, unicodedata
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
LINEA = {'TXCR': 'crepe', 'TXST': 'stella', 'TXAD': 'addison', '122-': 'silvertex', 'TXRI': 'reyna', 'CUZ': 'blazer'}
ALIAS = {('addison', 'promo'): 'plomo'}  # el catálogo dice «Promo»; Tedesa lo llama «Plomo»

def slug(t):
    t = unicodedata.normalize('NFKD', t).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', t).strip('-')

def main():
    p = R + 'acabados.html'; h = open(p, encoding='utf-8').read()
    a = h.find('<script id="imgdata" type="application/json">') + len('<script id="imgdata" type="application/json">'); b = h.find('</script>', a)
    I = json.loads(h[a:b]); body = h[:a - len('<script id="imgdata" type="application/json">')]
    hechas, faltan, sin_stx = 0, [], []
    def card(m):
        nonlocal hechas
        blk, cl = m.group(0), m.group(2)
        lin = LINEA.get(cl[:4]) or LINEA[cl[:3]]
        color = re.search(r'<div class="nombre">[^<]*·\s*([^<]*)</div>', blk).group(1).strip()
        s = cl.lower() if lin == 'blazer' else cl if lin == 'silvertex' else ALIAS.get((lin, slug(color)), slug(color))  # Silvertex por clave (122-xxxx, imágenes de sancal.com)
        f = R + f'tools/wemeet_telas/{lin}-{s}.jpg'
        if not os.path.exists(f):
            if lin in ('crepe', 'stella', 'addison'): faltan.append(f'{cl} {color}')
            elif lin == 'silvertex': sin_stx.append(color)
            return blk
        data = 'data:image/jpeg;base64,' + base64.b64encode(open(f, 'rb').read()).decode()
        old = re.search(r'<div class="card-img"><img data-i="(\d+)"', blk)
        if old: I[int(old.group(1))] = data
        else:
            I.append(data)
            blk = blk.replace('<div class="card-body">', f'<div class="card-img"><img data-i="{len(I) - 1}" alt="{color}" loading="lazy"></div>\n          <div class="card-body">', 1)
        hechas += 1
        return blk
    body = re.sub(r'<div id="wemeet--p-WMA-((?:TXCR|TXST|TXAD|TXRI|122)-\d+|CUZ\w+)" class="card.*?\n\s*</div>\n\s*</div>\n', lambda m: card(type('M', (), {'group': lambda self, k: {0: m.group(0), 2: m.group(1)}[k]})()), body, flags=re.S)
    # Forma (Tapicería MOES) usa las mismas telas Addison: mismas miniaturas de Tedesa
    FALIAS = {'gray': 'grey', 'hoja': 'verde-hoja'}
    def forma(m):
        nonlocal hechas
        blk = m.group(0)
        color = re.search(r'<div class="nombre">Addison ([^<]*)</div>', blk).group(1).strip()
        s_ = FALIAS.get(slug(color), slug(color))
        f = R + f'tools/wemeet_telas/addison-{s_}.jpg'
        if not os.path.exists(f): faltan.append(f'Forma Addison {color}'); return blk
        data = 'data:image/jpeg;base64,' + base64.b64encode(open(f, 'rb').read()).decode()
        old = re.search(r'<div class="card-img"><img data-i="(\d+)"', blk)
        if old: I[int(old.group(1))] = data
        else:
            I.append(data); blk = blk.replace('<div class="card-body">', f'<div class="card-img"><img data-i="{len(I) - 1}" alt="Addison {color}" loading="lazy"></div>\n          <div class="card-body">', 1)
        hechas += 1
        return blk
    body = re.sub(r'<div id="forma--p-[^"]+" class="card[^"]*"[^>]*>(?:(?!<div id=).)*?<div class="nombre">Addison [^<]*</div>(?:(?!<div id=).)*?Tela Addison(?:(?!<div id=).)*?\n\s*</div>\n\s*</div>\n', forma, body, flags=re.S)
    h = body + '<script id="imgdata" type="application/json">' + json.dumps(I) + h[b:]
    open(p, 'w', encoding='utf-8').write(h)
    print(f'acabados.html: {hechas} telas WeMeeT y Forma con miniatura' + (f' · sin imagen: {faltan}' if faltan else '') + (f' · Silvertex sin imagen en spradling ({len(sin_stx)}): {sin_stx}' if sin_stx else ''))

if __name__ == '__main__':
    main()
