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
       ('Base/Casters', 'Aluminum (Hard/Soft/Two Tone Hard) · Plastic (Hard/Soft/Two Tone Hard) · Plastic Low (Hard/Soft/Two Tone Hard) · Aluminum Low (Hard/Soft/Two Tone Hard)'),
       ('Fabric Treatment', 'None · Stain Repellent (solo con tela)'), ('Opcionales', 'Value Model · Headrest · Lumbar')]},
    {'pre': 'SCTC', 'rx': r'^SCTC-', 'n': 'Very Task Stool', 'feats': [('Seat', 'Fabric · Faux Leather · Leather'), ('Back', 'Mesh · Upholstered'),
       ('Arm', 'No Arms · Fixed · Height Adj. · 4D'), ('Back Lock', 'Back Lock'),
       ('Base/Casters', 'Aluminum (Hard/Soft/Two Tone Hard) · Plastic (Hard/Soft/Two Tone Hard)'),
       ('Fabric Treatment', 'None · Stain Repellent (solo con tela)'), ('Opcionales', 'Value Model · Headrest · Lumbar')]},
    {'pre': 'SCC', 'rx': r'^SCC-', 'n': 'Very Conference Chair', 'feats': [('Seat Pad', 'Opcional · Fabric · Faux Leather · Leather'), ('Back Pad', 'Opcional · Fabric · Faux Leather · Leather'),
       ('Arm', 'Opcional'), ('Base/Casters', 'Aluminum (Hard/Soft/Two Tone Hard) · Plastic (Hard/Soft/Two Tone Hard) · Plastic Low (Hard/Soft/Two Tone Hard) · Aluminum Low (Hard/Soft/Two Tone Hard)'), ('Fabric Treatment', 'None · Stain Repellent (solo con tela)')]},
    {'pre': 'SCF', 'rx': r'^SCF-', 'n': 'Very Conference Stool', 'feats': [('Seat Pad', 'Opcional · Fabric · Faux Leather · Leather'), ('Back Pad', 'Opcional · Fabric · Faux Leather · Leather'),
       ('Arm', 'Opcional'), ('Base/Casters', 'Aluminum (Hard/Soft/Two Tone Hard) · Plastic (Hard/Soft/Two Tone Hard)'), ('Fabric Treatment', 'None · Stain Repellent (solo con tela)')]},
  ], 'gn': 'Grado a cotizar según el material del asiento (y del respaldo si es tapizado).'},
  'HWSEATING_VERY_SIDE': {'sid': 'HWSEATING_VERY', 'file': 'hwseating.html', 'prov': 'HWSEATING', 'tipos': [
    {'pre': 'SCH', 'rx': r'^SC(H|W|WC)-', 'n': 'Very Wire Stacker', 'feats': []},
    {'pre': 'SCS', 'rx': r'^SC(S|L|LC)-', 'n': 'Very Side', 'feats': []},
    {'pre': 'SCM', 'rx': r'^SCM-', 'n': 'Very Seminar', 'feats': []},
  ], 'gn': ''},
  'HWSEATING_ZODY': {'file': 'hwseating.html', 'prov': 'HWSEATING', 'tipos': [
    {'pre': 'SZT', 'rx': r'^SZT-', 'n': 'Zody Task Chair', 'feats': [('Surface', 'Fabric · Leather · Faux Leather'), ('Back', 'Mesh'), ('Arm', 'None · Height adj. · 4D'),
       ('Lumbar', 'None · Lumbar · PAL'), ('Adjustments', 'Back Stop · Back Stop w. Forward Tilt'), ('Seat', 'Fixed · Adjustable'),
       ('Base', 'Plastic · Standard · Low'), ('Casters', 'Hard · Soft'), ('Fabric Treatment', 'None · Stain Repellent (solo con tela)'), ('Opcionales', 'Value Model')]},
    {'pre': 'SZTC', 'rx': r'^SZTC-', 'n': 'Zody Task Stool', 'feats': [('Surface', 'Fabric · Leather · Faux Leather'), ('Back', 'Mesh'), ('Arm', 'None · Height adj. · 4D'),
       ('Lumbar', 'None · Lumbar · PAL'), ('Seat', 'Fixed · Adjustable'),
       ('Base', 'Plastic · Standard'), ('Casters', 'Hard · Soft'), ('Fabric Treatment', 'None · Stain Repellent (solo con tela)'), ('Opcionales', 'Value Model')]},
  ], 'gn': 'Grado a cotizar según el material de Surface y del respaldo (malla o knit).'},
  'HWSEATING_SOJI': {'file': 'hwseating.html', 'prov': 'HWSEATING', 'tipos': [
    {'pre': 'SJT', 'rx': r'^SJT-', 'n': 'Soji Task Chair', 'feats': []},
    {'pre': 'SJTX', 'rx': r'^SJTX-', 'n': 'Soji XL Task Chair', 'feats': []},
    {'pre': 'SJTC', 'rx': r'^SJTC-', 'n': 'Soji Task Stool', 'feats': []},
  ]},
}
CSS = ('<style id="hw-cet">.card.cetcard .feats{margin-top:4px;padding-top:6px;border-top:1px solid var(--border);font-size:.72rem;line-height:1.4;color:var(--petrol,#001D34)}'
       '.card.cetcard .feats b{display:block;font-size:.6rem;letter-spacing:.1em;text-transform:uppercase;color:#4D6171;margin-bottom:3px}'
       '.card.cetcard .feats ul{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:2px}'
       '.card.cetcard .feats li span{font-weight:600;margin-right:4px}.card.cetcard .feats .gn{margin-top:4px;color:#4D6171;font-style:italic}</style>')
def inch(d):  # "Alto 39.5-46.2\"" -> mm
    return re.sub(r'(\d+(?:\.\d+)?)-(\d+(?:\.\d+)?)(?:"|&quot;)', lambda m: f'{round(float(m.group(1))*25.4)}-{round(float(m.group(2))*25.4)} mm', d)
for sid, F in FAMS.items():
    fn = f"{R}/{F['file']}"; s = open(fn).read()
    i = s.index(f'id="{F.get("sid", sid)}"'); i = s.rfind('<div class="section"', 0, i); j = s.find('<div class="section"', i + 10)
    if j < 0: j = s.index('</main>', i)
    sec = s[i:j]; ix = f'{R}/index.html'; t_ix = open(ix).read(); hechos = 0
    for t in F['tipos']:
        if f'id="p-{t["pre"]}" class="card cetcard"' in sec: continue
        rxt = t.get('rx', '^' + re.escape(t['pre']))
        blocks = [m for m in re.finditer(r'        <div id="p-([^"]+)" class="card"[^>]*>.*?\n          </div>\n        </div>\n?', sec, re.S) if re.search(rxt, m.group(1))]
        if not blocks: print(sid, t['pre'], 'sin tarjetas'); continue
        c = re.search(r'data-pg="(\d+)">\s*<div class="card-img"><img data-i="(\d+)"', blocks[0].group(0))
        dm = re.search(r'<div class="dims">(.*?)</div>', blocks[0].group(0)); dims = inch(dm.group(1)) if dm else ''
        fe = ''.join(f'<li><span>{html.escape(k)}</span>{html.escape(v)}</li>' for k, v in t['feats'])
        card = f'''        <div id="p-{t['pre']}" class="card cetcard" data-pg="{c.group(1)}">
          <div class="card-img"><img data-i="{c.group(2)}" alt="{t['pre']}" loading="lazy"></div>
          <div class="card-body">
            <span class="grupo-badge grupo-hws">HWS</span>
            <div class="nombre">{html.escape(t['n'])}</div>
            <div class="clave">{t['pre']}<button class="cp" data-clave="{t['pre']}" title="Copiar clave">⧉</button></div>
            <div class="dims">{dims}</div>
            <div class="feats"><b>Ajustes a elegir</b><ul>{fe}</ul><div class="gn">{F.get('gn', 'Grado a cotizar según el material de Seat y Back.')}</div></div>
          </div>
        </div>
'''
        ids = [b.group(1) for b in blocks]
        for b in reversed(blocks[1:]): sec = sec[:b.start()] + sec[b.end():]
        b0 = blocks[0]; sec = sec[:b0.start()] + card + sec[b0.end():]
        row = {'p': F['prov'], 'id': 'p-' + t['pre'], 't': ' '.join(v for _, v in t['feats']).lower(), 'n': t['n'], 'c': t['pre'], 'd': dims[:40]}
        rpat = lambda cid: re.compile(r'\{"p": "' + F['prov'] + r'", "id": "p-' + re.escape(cid) + r'", "t": "(?:[^"\\]|\\.)*", "n": "(?:[^"\\]|\\.)*", "c": "[^"]*", "d": "(?:[^"\\]|\\.)*"\}')
        primero = True
        for cid in ids:
            m = rpat(cid).search(t_ix)
            if not m: continue
            if primero: t_ix = t_ix[:m.start()] + json.dumps(row, ensure_ascii=False) + t_ix[m.end():]; primero = False
            else:
                a, b = m.start(), m.end()
                if t_ix[b:b + 2] == ', ': b += 2
                elif t_ix[a - 2:a] == ', ': a -= 2
                t_ix = t_ix[:a] + t_ix[b:]
        hechos += 1; print(sid, t['pre'], len(ids), '-> 1')
    n = len(re.findall(r'<div id="p-[^"]+" class="card', sec))
    sec = re.sub(r'section-count">\d+ productos', f'section-count">{n} productos', sec, count=1)
    s = s[:i] + sec + s[j:]
    if 'id="hw-cet"' not in s: s = s.replace('</head>', CSS + '</head>', 1)
    open(fn, 'w').write(s); open(ix, 'w').write(t_ix)
