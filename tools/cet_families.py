"""Agrupa en el Catálogo de Producto las claves de una familia configurable en sus modelos base
(como CET Designer) y muestra los ajustes a elegir. Uso: python3 -I tools/cet_families.py
Edita FAMS para agregar familias. Reescribe la sección en <prov>.html y el índice de búsqueda de index.html."""
import re, json, html, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARMS = 'No Arms · Fixed · Height Adjustable · 4D'
SEAT = 'Fabric · Faux Leather · Leather'; BACK = 'Mesh · Fabric · Faux Leather · Leather'; LUMB = 'None · Asymmetrical · PAL'
FAMS = {
  'HWSEATING_ZODY_II': {'file': 'hwseating.html', 'prov': 'HWSEATING', 'tipos': [
    {'pre': 'S2TC', 'n': 'Zody II Task Chair', 'feats': [('Seat', SEAT), ('Back', BACK), ('Arms', ARMS), ('Lumbar', LUMB),
       ('Base', 'Aluminum (Hard/Soft) · Aluminum Low (Hard/Soft) · Plastic (Hard/Soft/Two-tone) · Aluminum Standard (Two-tone/White)'),
       ('Opcionales', 'Headrest · Backlock & Forward Tilt · Stain Repellent')]},
    {'pre': 'S2TD', 'n': 'Zody II Dual Posture', 'feats': [('Seat', SEAT), ('Back', BACK), ('Arms', 'Fixed · Height Adjustable · 4D'), ('Lumbar', LUMB),
       ('Base', 'Aluminum (Hard/Soft) · Aluminum Standard (Two-tone/White)'),
       ('Opcionales', 'Up Position · Headrest · Stain Repellent')]},
    {'pre': 'S2TS', 'n': 'Zody II Task Stool', 'feats': [('Seat', SEAT), ('Back', BACK), ('Arms', ARMS), ('Lumbar', LUMB),
       ('Base', 'Aluminum (Hard/Soft) · Plastic (Hard/Soft/Two-tone) · Aluminum Standard (Two-tone/White)'),
       ('Opcionales', 'Headrest · Stain Repellent')]},
  ]},
  'HWSEATING_ZODY_LX': {'file': 'hwseating.html', 'prov': 'HWSEATING', 'tipos': [
    {'pre': 'S2UC', 'n': 'Zody LX Task Chair', 'feats': [('Seat', SEAT), ('Back', SEAT), ('Arms', ARMS), ('Lumbar', 'None · Height Adjustable'),
       ('Base', 'Aluminum (Hard/Soft) · Aluminum Low (Hard/Soft) · Plastic (Hard/Soft/Two-tone) · Aluminum Standard (Two-tone/White)'),
       ('Opcionales', 'Backlock & Forward Tilt · Stain Repellent')]},
    {'pre': 'S2UD', 'n': 'Zody LX Dual Posture', 'feats': [('Seat', SEAT), ('Back', SEAT), ('Arms', 'Fixed · Height Adjustable · 4D'), ('Lumbar', 'None · Height Adjustable'),
       ('Base', 'Aluminum (Hard/Soft) · Aluminum Standard (Two-tone/White)'),
       ('Opcionales', 'Up Position · Stain Repellent')]},
    {'pre': 'S2US', 'n': 'Zody LX Task Stool', 'feats': [('Seat', SEAT), ('Back', SEAT), ('Arms', ARMS), ('Lumbar', 'None · Height Adjustable'),
       ('Base', 'Aluminum (Hard/Soft) · Plastic (Hard/Soft/Two-tone) · Aluminum Standard (Two-tone/White)'),
       ('Opcionales', 'Stain Repellent')]},
  ]},
  'HWSEATING_FERN': {'file': 'hwseating.html', 'prov': 'HWSEATING', 'tipos': [
    {'pre': 'SFT', 'rx': r'^SFT-', 'n': 'Fern Task Chair', 'feats': [('Modelo', 'Task · Exec Headrest'), ('Value Model', 'Standard · Option 1 (Fort) · Option 2 (Black)'),
       ('Seat', 'Fabric · Leather'), ('Back', 'Mesh · Upholstered'), ('Arm', 'None · Fixed · Height adjustable · 4D'),
       ('Adjustment', 'Pneumatic w/Back stop · Pneumatic w/Back stop and forward tilt'), ('Seat Adj.', 'Fixed · Adjustable'),
       ('Base and Casters', 'Aluminum (Hard/Soft/Two Tone Hard) · Plastic (Hard/Soft/Two Tone Hard) · Aluminum Low (Hard/Soft)'),
       ('Opcionales', 'Lumbar · Stain Repellent (Seat Only)')]},
    {'pre': 'SFS', 'rx': r'^SFS-', 'n': 'Fern Task Stool', 'feats': [('Value Model', 'Standard · Option 1 (Fort) · Option 2 (Black)'),
       ('Seat', 'Fabric · Leather'), ('Back', 'Mesh · Upholstered'), ('Arm', 'None · Fixed · Height adjustable · 4D'),
       ('Adjustment', 'Pneumatic w/Back stop'), ('Seat Adj.', 'Fixed · Adjustable'),
       ('Base and Casters', 'Aluminum (Hard/Soft/Two Tone Hard) · Plastic (Hard/Soft/Two Tone Hard)'),
       ('Opcionales', 'Lumbar · Stain Repellent (Seat Only)')]},
  ], 'gn': 'Grado a cotizar según el material del asiento (tela o piel).'},
  'HWSEATING_VERY': {'file': 'hwseating.html', 'prov': 'HWSEATING', 'tipos': [
    {'pre': 'SCT', 'rx': r'^SCT-2', 'n': 'Very Task Chair', 'feats': [('Seat', 'Fabric · Faux Leather · Leather'), ('Back', 'Mesh · Upholstered'),
       ('Arm', 'No Arms · Fixed · Height Adj. · 4D'), ('Back Lock', 'Back Lock · Forward Tilt'),
       ('Base/Casters', 'Aluminum (Hard/Soft/Two Tone Hard) · Plastic (Hard/Soft/Two Tone Hard) · Aluminum Low (Hard/Soft)'),
       ('Fabric Treatment', 'None · Stain Repellent'), ('Opcionales', 'Value Model · Headrest · Lumbar')]},
    {'pre': 'SCTC', 'rx': r'^SCTC-', 'n': 'Very Task Stool', 'feats': [('Seat', 'Fabric · Faux Leather · Leather'), ('Back', 'Mesh · Upholstered'),
       ('Arm', 'No Arms · Fixed · Height Adj. · 4D'), ('Back Lock', 'Back Lock'),
       ('Base/Casters', 'Aluminum (Hard/Soft/Two Tone Hard) · Plastic (Hard/Soft/Two Tone Hard)'),
       ('Fabric Treatment', 'None · Stain Repellent'), ('Opcionales', 'Value Model · Headrest · Lumbar')]},
  ], 'gn': 'Grado a cotizar según el material del asiento (y del respaldo si es tapizado).'},
  'HWSEATING_ZODY': {'file': 'hwseating.html', 'prov': 'HWSEATING', 'tipos': [
    {'pre': 'SZT', 'rx': r'^SZT-', 'n': 'Zody Task Chair', 'feats': [('Surface', 'Fabric · Leather · Faux Leather'), ('Back', 'Mesh'), ('Arm', 'None · Height adj. · 4D'),
       ('Lumbar', 'None · Lumbar · PAL'), ('Adjustments', 'Back Stop · Back Stop w. Forward Tilt'), ('Seat', 'Fixed · Adjustable'),
       ('Base', 'Plastic · Standard · Low'), ('Casters', 'Hard · Soft'), ('Fabric Treatment', 'None · Stain Repellent'), ('Opcionales', 'Value Model')]},
    {'pre': 'SZTC', 'rx': r'^SZTC-', 'n': 'Zody Task Stool', 'feats': [('Surface', 'Fabric · Leather · Faux Leather'), ('Back', 'Mesh'), ('Arm', 'None · Height adj. · 4D'),
       ('Lumbar', 'None · Lumbar · PAL'), ('Seat', 'Fixed · Adjustable'),
       ('Base', 'Plastic · Standard'), ('Casters', 'Hard · Soft'), ('Fabric Treatment', 'None · Stain Repellent'), ('Opcionales', 'Value Model')]},
  ], 'gn': 'Grado a cotizar según el material de Surface y del respaldo (malla o knit).'},
}
CSS = ('<style id="hw-cet">.card.cetcard .feats{margin-top:4px;padding-top:6px;border-top:1px solid var(--border);font-size:.72rem;line-height:1.4;color:var(--petrol,#001D34)}'
       '.card.cetcard .feats b{display:block;font-size:.6rem;letter-spacing:.1em;text-transform:uppercase;color:#4D6171;margin-bottom:3px}'
       '.card.cetcard .feats ul{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:2px}'
       '.card.cetcard .feats li span{font-weight:600;margin-right:4px}.card.cetcard .feats .gn{margin-top:4px;color:#4D6171;font-style:italic}</style>')
def inch(d):  # "Alto 39.5-46.2\"" -> mm
    return re.sub(r'(\d+(?:\.\d+)?)-(\d+(?:\.\d+)?)(?:"|&quot;)', lambda m: f'{round(float(m.group(1))*25.4)}-{round(float(m.group(2))*25.4)} mm', d)
for sid, F in FAMS.items():
    fn = f"{R}/{F['file']}"; s = open(fn).read()
    i = s.index(f'id="{sid}"'); i = s.rfind('<div class="section"', 0, i); j = s.find('<div class="section"', i + 10)
    if j < 0: j = s.index('</main>', i)
    sec = s[i:j]
    if 'cetcard' in sec: print(sid, 'ya agrupada'); continue
    raw = re.findall(r'        <div id="p-([^"]+)" class="card[^"]*"[^>]*>.*?\n          </div>\n        </div>', sec, re.S)
    blocks = re.findall(r'(        <div id="p-([^"]+)" class="card[^"]*"[^>]*>.*?\n          </div>\n        </div>)', sec, re.S)
    tipo_of = lambda cid: next((t for t in F['tipos'] if re.search(t.get('rx', '^' + re.escape(t['pre'])), cid)), None)
    otros = [b for b, cid in blocks if not tipo_of(cid)]
    cards = re.findall(r'<div id="p-([^"]+)" class="card[^"]*" data-pg="(\d+)">\s*<div class="card-img"><img data-i="(\d+)"[^>]*></div>.*?<div class="dims">(.*?)</div>', sec, re.S)
    out = []; rows = []
    for t in F['tipos']:
        c = next(x for x in cards if tipo_of(x[0]) is t)
        dims = inch(c[3]); fe = ''.join(f'<li><span>{html.escape(k)}</span>{html.escape(v)}</li>' for k, v in t['feats'])
        out.append(f'''        <div id="p-{t['pre']}" class="card cetcard" data-pg="{c[1]}">
          <div class="card-img"><img data-i="{c[2]}" alt="{t['pre']}" loading="lazy"></div>
          <div class="card-body">
            <span class="grupo-badge grupo-hws">HWS</span>
            <div class="nombre">{html.escape(t['n'])}</div>
            <div class="clave">{t['pre']}<button class="cp" data-clave="{t['pre']}" title="Copiar clave">⧉</button></div>
            <div class="dims">{dims}</div>
            <div class="feats"><b>Ajustes a elegir</b><ul>{fe}</ul><div class="gn">{F.get('gn', 'Grado a cotizar según el material de Seat y Back.')}</div></div>
          </div>
        </div>''')
        rows.append({'p': F['prov'], 'id': 'p-' + t['pre'], 't': ' '.join(v for _, v in t['feats']).lower(), 'n': t['n'], 'c': t['pre'], 'd': dims[:40]})
    head = re.search(r'^.*?<div class="grid">\n', sec, re.S).group(0)
    out += otros
    head = re.sub(r'section-count">\d+ productos', f'section-count">{len(out)} productos', head)
    s = s[:i] + head + '\n'.join(out) + '\n      </div>\n    </div>\n\n    ' + s[j:]
    if 'id="hw-cet"' not in s: s = s.replace('</head>', CSS + '</head>', 1)
    open(fn, 'w').write(s)
    # índice global
    ix = f'{R}/index.html'; t = open(ix).read()
    pres = '|'.join(x.get('rx', '^' + re.escape(x['pre'])).lstrip('^') for x in F['tipos'])
    pat = re.compile(r'\{"p": "' + F['prov'] + r'", "id": "p-(?:' + pres + r')[^"]*", "t": "(?:[^"\\]|\\.)*", "n": "(?:[^"\\]|\\.)*", "c": "[^"]*", "d": "(?:[^"\\]|\\.)*"\}(?:, )?')
    ms = list(pat.finditer(t))
    if ms:
        a, b = ms[0].start(), ms[-1].end(); tail = ', ' if t[ms[-1].end() - 2:ms[-1].end()] == ', ' else ''
        new = ', '.join(json.dumps(r, ensure_ascii=False) for r in rows) + tail
        t = t[:a] + new + t[b:]; open(ix, 'w').write(t)
    print(sid, 'tarjetas', len(cards), '->', len(out), '| índice', len(ms), '->', len(rows))
