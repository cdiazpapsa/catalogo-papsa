"""Acabados (acabados.html): aplica avisos de proveedor. Idempotente.
- WeMeeT (EZ Series): TXRI-022 Reyna Humo y TXAD-016 Addison Brown descontinuados; TR-WH White descontinuado y sustituido por
  TR-NW Natural White (nuevo, con imagen del aviso).
- Forma (Mexico EZ Series 2026): Neomatt LPL grado B L-TURN, L-NQN, L-TULN, L-ROMN con clave, tiempo de entrega y pedido mínimo.
Correr después de tools/wemeet_telas.py y antes de tools/acabados_subgrupos.py."""
import json, os, re, base64
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
DESCONT = {'TXRI-022': 'Descontinuado: no especificar en pedidos nuevos.',
           'TXAD-016': 'Descontinuado: no especificar en pedidos nuevos.',
           'TR-WH': 'Descontinuado: usar TR-NW Natural White en pedidos nuevos.'}
NEOMATT = {'Turmalina': 'L-TURN', 'Niquel': 'L-NQN', 'Tulum': 'L-TULN', 'Romero': 'L-ROMN'}
NOTA_NEO = 'Tiempo de entrega 10 a 12 semanas · pedido mínimo equivalente a 50 cubiertas laminadas.'
CSS = ('<style id="aviso-css">.card.descont .card-img img{opacity:.45;filter:grayscale(1)}.card.descont .nombre{text-decoration:line-through;color:#4D6171}'
       '.av-nota{margin-top:6px;font-size:.72rem;line-height:1.35;font-weight:600;color:#E51938}.av-nota.nuevo{color:#006B66}.av-nota.cond{color:#001D34}</style>')

def main():
    p = R + 'acabados.html'; h = open(p, encoding='utf-8').read()
    a = h.find('<script id="imgdata" type="application/json">') + len('<script id="imgdata" type="application/json">'); b = h.find('</script>', a)
    I = json.loads(h[a:b]); body = h[:a - len('<script id="imgdata" type="application/json">')]
    # limpiar corrida anterior
    body = re.sub(r'\s*<div class="av-nota[^"]*">[^<]*</div>', '', body)
    body = re.sub(r'(<div id="[^"]+" class="card[^"]*?) descont"', r'\1"', body)
    body = re.sub(r'\s*<div id="wemeet--p-WMA-TR-(?:NW|RBM|RSG|RWM|ROG|RMB|RMW)" class="card.*?\n\s*</div>\n\s*</div>(?=\n)', '', body, flags=re.S)
    body = re.sub(r'<div class="clave neo">[^<]*<button[^>]*>⧉</button></div>', '', body)
    body = re.sub(r'<style id="aviso-css">.*?</style>', '', body, flags=re.S)
    # Silvertex: se indica «(vinil PVC)» en nombre, línea y nota de la sección
    body = body.replace('Silvertex (vinil PVC), vinil PVC', 'Silvertex').replace('grado C (Silvertex, vinil PVC)', 'grado C (Silvertex)')
    body = body.replace('Silvertex (vinipiel)', 'Silvertex').replace('grado C (Silvertex, vinipiel)', 'grado C (Silvertex)')
    body = re.sub(r'Silvertex(?! \(vinil PVC\))', 'Silvertex (vinil PVC)', body)
    body = body.replace('grado C (Silvertex (vinil PVC))', 'grado C (Silvertex, vinil PVC)')
    body = body.replace('Línea Silvertex (vinil PVC) · 100% poliéster', 'Línea Silvertex (vinil PVC) · PVC con respaldo 100% poliéster')
    n = 0
    for cl, txt in DESCONT.items():
        pat = re.compile(r'(<div id="wemeet--p-WMA-' + re.escape(cl) + r'" class="card[^"]*)(".*?<div class="dims">[^<]*</div>)', re.S)
        body, k = pat.subn(lambda m: m.group(1) + ' descont' + m.group(2) + f'\n            <div class="av-nota">{txt}</div>', body, count=1); n += k
    # TR-NW Natural White, después de TR-WH
    m = re.search(r'<div id="wemeet--p-WMA-TR-WH" class="card.*?\n          </div>\n        </div>', body, re.S)
    if m:
        img = 'data:image/jpeg;base64,' + base64.b64encode(open(R + 'tools/wemeet_telas/remate-tr-nw.jpg', 'rb').read()).decode()
        if img in I: i = I.index(img)
        else: I.append(img); i = len(I) - 1
        nw = (f'\n        <div id="wemeet--p-WMA-TR-NW" class="card acab-card" data-pg="1033">\n          <div class="card-img"><img data-i="{i}" alt="Remate Natural White" loading="lazy"></div>\n'
              '          <div class="card-body">\n            <span class="grupo-badge grupo-wmt">REMATE GR A</span>\n            <div class="nombre">Remate Natural White</div>\n'
              '            <div class="clave">TR-NW<button class="cp" data-clave="TR-NW" title="Copiar clave">⧉</button></div>\n'
              '            <div class="dims">Remate (trim) grado A · Pintura en polvo, acabado microtexturizado · Mexico EZ Series</div>\n'
              '            <div class="av-nota nuevo">Nuevo: sustituye a TR-WH White, disponible de inmediato.</div>\n          </div>\n        </div>')
        # remates exclusivos para patas de sofás Nuqui y London (LATAM Color Collection Dic 2026, pág. 24)
        for cl, nom, tex in [('TR-RBM', 'Matte Black', 'microtexturizado'), ('TR-RSG', 'Star Gray', 'microtexturizado'),
                             ('TR-RWM', 'Matte White', 'microtexturizado'), ('TR-ROG', 'Oxford Gray', 'liso mate')]:
            img = 'data:image/jpeg;base64,' + base64.b64encode(open(R + f'tools/epure_acab/{cl}.jpg', 'rb').read()).decode()
            if img in I: i = I.index(img)
            else: I.append(img); i = len(I) - 1
            nw += (f'\n        <div id="wemeet--p-WMA-{cl}" class="card acab-card" data-pg="1033">\n          <div class="card-img"><img data-i="{i}" alt="Remate {nom}" loading="lazy"></div>\n'
                   f'          <div class="card-body">\n            <span class="grupo-badge grupo-wmt">REMATE GR A</span>\n            <div class="nombre">Remate {nom}</div>\n'
                   f'            <div class="clave">{cl}<button class="cp" data-clave="{cl}" title="Copiar clave">⧉</button></div>\n'
                   f'            <div class="dims">Remate (trim) grado A · metálico, {tex} · Mexico EZ Series</div>\n'
                   '            <div class="av-nota cond">Exclusivo para patas de los sofás Nuqui y London.' + (f' Antes {"TR-RMB" if cl == "TR-RBM" else "TR-RMW"}.' if cl in ('TR-RBM', 'TR-RWM') else '') + '</div>\n          </div>\n        </div>')
        body = body[:m.end()] + nw + body[m.end():]; n += 1
    # muestras de remates WeMeeT existentes (colección Dic 2026)
    for cl in ('TR-BL', 'TR-GS', 'TR-MXJ'):
        img = 'data:image/jpeg;base64,' + base64.b64encode(open(R + f'tools/epure_acab/{cl}.jpg', 'rb').read()).decode()
        mm = re.search(r'<div id="wemeet--p-WMA-' + cl + r'" class="card[^"]*"[^>]*>\s*(<div class="card-img"><img data-i="(\d+)")?', body)
        if not mm: continue
        if mm.group(2): I[int(mm.group(2))] = img
        else:
            I.append(img)
            body = body[:mm.end()] + f'\n          <div class="card-img"><img data-i="{len(I) - 1}" alt="Remate {cl}" loading="lazy"></div>' + body[mm.end():]
    # Forma Neomatt
    for nom, cl in NEOMATT.items():
        pat = re.compile(r'(<div id="forma--p-[^"]+" class="card"[^>]*>(?:(?!<div id=).)*?<div class="nombre">' + nom + r'</div>)(\s*)((?:(?!<div id=).)*?<div class="dims">[^<]*</div>)', re.S)
        body, k = pat.subn(lambda m: m.group(1) + f'\n            <div class="clave neo">{cl}<button class="cp" data-clave="{cl}" title="Copiar clave">⧉</button></div>' + m.group(2) + m.group(3)
                           + f'\n            <div class="av-nota cond">{NOTA_NEO}</div>', body, count=1); n += k
    nwc = len(re.findall(r'<div id="wemeet--p-[^"]+" class="card', body))
    body = re.sub(r'(id="wemeet--WEMEET_ACABADOS".*?<span class="section-count">)\d+( productos)', lambda m: m.group(1) + str(nwc) + m.group(2), body, count=1, flags=re.S)
    body = body.replace('</head>', CSS + '</head>', 1)
    open(p, 'w', encoding='utf-8').write(body + '<script id="imgdata" type="application/json">' + json.dumps(I) + h[b:])
    # portada: TR-NW en el índice de búsqueda
    ip = R + 'index.html'; s = open(ip, encoding='utf-8').read()
    a = s.find('<script id="idx" type="application/json">') + len('<script id="idx" type="application/json">'); b = s.find('</script>', a)
    X = [r for r in json.loads(s[a:b]) if r['id'] != 'p-WMA-TR-NW']
    k = next((j for j, r in enumerate(X) if r['id'] == 'p-WMA-TR-WH'), None)
    if k is not None:
        X = [r for r in X if r['id'] not in ('p-WMA-TR-RBM', 'p-WMA-TR-RSG', 'p-WMA-TR-RWM', 'p-WMA-TR-ROG', 'p-WMA-TR-RMB', 'p-WMA-TR-RMW')]
        for cl, nom in [('TR-ROG', 'Oxford Gray'), ('TR-RWM', 'Matte White'), ('TR-RSG', 'Star Gray'), ('TR-RBM', 'Matte Black')]:
            X.insert(k + 1, {'p': 'WEMEET', 'id': f'p-WMA-{cl}', 't': f'acabado remate {nom.lower()} {cl.lower()} grado a patas nuqui london' + (' tr-rmb' if cl == 'TR-RBM' else ' tr-rmw' if cl == 'TR-RWM' else ''), 'n': f'Remate {nom}', 'c': cl, 'd': 'Remate (trim) grado A · patas Nuqui y London', 'a': 1})
        X.insert(k + 1, {'p': 'WEMEET', 'id': 'p-WMA-TR-NW', 't': 'acabado remate natural white tr-nw grado a pintura en polvo nuevo', 'n': 'Remate Natural White', 'c': 'TR-NW', 'd': 'Remate (trim) grado A · Pintura en polvo', 'a': 1})
        for r in X:
            if r['p'] == 'WEMEET' and r.get('a'):
                for k in ('n', 'd'):
                    if 'Silvertex' in r.get(k, ''): r[k] = r[k].replace('Silvertex (vinipiel)', 'Silvertex').replace('Silvertex (vinil PVC)', 'Silvertex').replace('Silvertex', 'Silvertex (vinil PVC)')
                if 'silvertex' in r['t'] and 'vinil pvc' not in r['t']: r['t'] += ' vinil pvc'
            if r['p'] == 'FORMA' and r.get('a') and r['n'] in NEOMATT and NEOMATT[r['n']].lower() not in r['t']: r['t'] += ' ' + NEOMATT[r['n']].lower()
        s = s[:a] + json.dumps(X, ensure_ascii=False) + s[b:]
        open(ip, 'w', encoding='utf-8').write(s)
    S = json.load(open(R + 'tools/split_summary.json', encoding='utf-8'))
    nw = len(re.findall(r'<div id="wemeet--p-[^"]+" class="card', body))
    if S['wemeet'][2] != nw:
        S['wemeet'][2] = nw; json.dump(S, open(R + 'tools/split_summary.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'acabados.html: {n} avisos aplicados · WeMeeT {nw} acabados')

if __name__ == '__main__':
    main()
