"""Aplica el look Haworth 2026 y la navegación por secciones a todas las páginas del catálogo.
- Inserta/actualiza <style id="hw-2026"> con tools/hw2026.css (capa sobre el estilo base).
- Encabezado como haworth.com: barra utilitaria crema, logo Petrol centrado, navegación
  CATÁLOGOS · ACABADOS · LISTAS DE PRECIOS y franja café de accesos.
- Proveedor: título con semáforo de vigencia (tools/vigencias.json), sin pestañas; la ficha avisa si la
  lista está vencida o por revisar y liga a sus acabados.
- Titulares de sección y categorías en tipo título cuando vienen en MAYÚSCULAS.
Orden: python3 tools/build_hubs.py && python3 tools/brand_2026.py   (idempotente)"""
import re, sys, os, glob, json, html as H
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
CSS = open(R + 'tools/hw2026.css', encoding='utf-8').read()
VJS = open(R + 'tools/vig.js', encoding='utf-8').read()
S = json.load(open(R + 'tools/split_summary.json', encoding='utf-8'))
V = {k: v for k, v in json.load(open(R + 'tools/vigencias.json', encoding='utf-8')).items() if not k.startswith('_')}
ENTRADA = 'https://claude.ai/artifact/VUAyMPupePWpr486zVaUw2'

SPECIAL = {'TODO': 'ToDo'}
KEEP = {'BMW','USA','II','III','IV','LX','XL','XXL','SS','HWS','HWMX','NOW','CET','MTY','CDMX','GDL','QRO','LED','USB','HPL','MDF','PVC','TV','UV','3D','2D','PET','CNC','OS','PB'}
LOW = {'BY','Y','E','DE','DEL','LA','LAS','LOS','EL','EN','CON','PARA','POR','A','O','U','AL','SIN','AND','OF','THE','FOR','WITH'}
def tc(t):
    if not re.search(r'[A-ZÁÉÍÓÚÑ]', t) or re.search(r'[a-záéíóúñ]', t): return t
    out = []; parts = re.split(r'(\s+|[/—\-–&+,()])', t); last = max(i for i, w in enumerate(parts) if w.strip())
    for i, w in enumerate(parts):
        if not w or not re.search(r'[A-ZÁÉÍÓÚÑ]', w): out.append(w); continue
        if w in SPECIAL: out.append(SPECIAL[w])
        elif w in KEEP or re.search(r'\d', w): out.append(w)
        elif w in LOW and 0 < i < last: out.append(w.lower())
        else: out.append(w[0] + w[1:].lower())
    return ''.join(out)

def has_pdf(p):
    d = R + 'lp/' + p
    return os.path.isdir(d) and any(x.lower().endswith('.pdf') for x in os.listdir(d))

def kind_of(fn):
    b = os.path.basename(fn)[:-5]
    if b in ('index', 'acabados', 'listas', 'stock'): return b, None
    if b in S: return 'prov', b
    m = re.match(r'(.+)-lp$', b)
    if m and m.group(1) in S: return 'provlp', m.group(1)
    return None, None

def links(L):
    return ''.join(f'<a href="{u}"' + (' target="_blank" rel="noopener"' if u.startswith('http') else '') + f'>{t}</a>' for t, u in L)

def header(h, kind, prov):
    cur = re.search(r'<span class="prov-current"[^>]*>([^<]*)</span>', h)
    label = S[prov][0] if prov else (cur.group(1) if cur else '')
    if kind == 'provlp': label += ' · Lista de precios'
    yr = re.search(r'<span class="badge-year">([^<]*)</span>', h)
    act = {'index': 0, 'prov': 0, 'acabados': 1, 'listas': 2, 'provlp': 2, 'stock': 3}[kind]
    u_acab, u_lp = 'acabados.html', 'listas.html'
    if prov:  # en un proveedor, las pestañas llevan a sus acabados y a su lista
        if S[prov][2]: u_acab = f'acabados.html#g-{prov}'
        u_lp = f'{prov}-lp.html' if has_pdf(prov) else f'listas.html#{prov}'
    sec = ''.join(f'<a href="{u}"' + (' class="active"' if i == act else '') + f'>{t}</a>'
                  for i, (t, u) in enumerate([('Catálogos', 'index.html'), ('Acabados', u_acab), ('Listas de precios', u_lp), ('Stock', 'stock.html')]))
    sec += f'<span class="prov-current" hidden>{label}</span>'
    if kind == 'index':
        band = [('Good', '#tier-1'), ('Better', '#tier-2'), ('Best', '#tier-3'), ('Especiales', '#tier-4'), ('Buscar', '#search')]
    elif kind == 'acabados':
        band = [(S[p][0], f'#g-{p}') for p in S if S[p][2]] + [('Buscar', '#search')]
    elif kind == 'listas':
        band = [('Vigentes', '#f-verde'), ('Por revisar', '#f-amarillo'), ('Vencidas', '#f-rojo'), ('Por cotización', '#f-cot'), ('Todas', '#f-')]
    elif kind == 'stock':
        band = [(t, '#g-silleria-' + a) for t, a in [('Charles', 'charles'), ('James', 'james'), ('Andy', 'andy'), ('Very', 'very'), ('Zody Basic', 'zody-basic'), ('Zody I', 'zody-i-std-kits'), ('Zody II', 'zody-ii'), ('Bolton', 'bolton')]] + [('Varios', '#g-varios'), ('Buscar', '#search')]
    else:
        band = [('Todos los catálogos', 'index.html')] + ([('Buscar', '#search')] if kind == 'prov' else [])
    right = f'<span class="badge-year">{yr.group(1)}</span>' if yr and kind in ('prov', 'provlp') else '<span>Haworth by Papsa</span>'
    return ('<header class="masthead hw26">\n'
            '  <div class="hw-util"><div class="hw-util-l"><a class="hw-tab" href="index.html">Catálogos de Proveedores</a>'
            f'<a class="hw-tab" href="{ENTRADA}" target="_blank" rel="noopener">Entrada de Proyecto</a></div><div class="hw-util-r">{right}</div></div>\n'
            '  <div class="hw-logo-bar"><a class="logo-chip" href="index.html"><img src="brand/logo-papsa-petrol.png" alt="Haworth by Papsa"></a></div>\n'
            f'  <nav class="hw-sec">{sec}</nav>\n'
            f'  <div class="hw-band"><nav class="hw-band-links">{links(band)}</nav></div>\n</header>')

def run(fn):
    kind, prov = kind_of(fn)
    s = open(fn, encoding='utf-8').read(); o = s
    if kind is None or '<header class="masthead' not in s: return False
    blk = f'<style id="hw-2026">{CSS}</style>'
    if '<style id="hw-2026">' in s: s = re.sub(r'<style id="hw-2026">.*?</style>', lambda m: blk, s, flags=re.S)
    else: s = s.replace('</head>', blk + '</head>', 1)
    s = re.sub(r'<header class="masthead[^"]*">.*?</header>', lambda m: header(m.group(0), kind, prov), s, count=1, flags=re.S)
    s = re.sub(r'(<span class="section-title">)([^<]+)', lambda m: m.group(1) + tc(m.group(2)), s)
    s = re.sub(r'(class="nav-pill"[^>]*>)([^<]+)', lambda m: m.group(1) + tc(m.group(2)), s)
    s = re.sub(r'\s*<nav class="prov-tabs">.*?</nav>\n?', '\n', s, flags=re.S)
    s = re.sub(r'\s*<div class="prov-head">.*?</div><!--/prov-head-->', '', s, flags=re.S)
    if prov:
        v = V[prov]; n_acab = S[prov][2]
        attr = f' data-prov="{prov}" data-fecha="{v["fecha"]}" data-tipo="{v["tipo"]}"' + (f' data-acab="{n_acab}"' if n_acab and kind == 'prov' else '')
        s = re.sub(r'<body[^>]*>', f'<body{attr}>', s, count=1)
        title = S[prov][0] + (' · Lista de precios' if kind == 'provlp' else '')
        ph = (f'\n    <div class="prov-head"><h1 class="prov-title">{H.escape(title)}</h1>'
              f'<a class="vig-link" href="listas.html#{prov}" title="Ver vigencia de listas"><span class="vig-chip"></span><span class="vig-doc">{H.escape(v["doc"])}</span></a></div><!--/prov-head-->')
        s = s.replace('<main class="main">', '<main class="main">' + ph, 1)
    if kind == 'index':
        s = re.sub(r'<div class="tier-head (tier-\d)">', r'<div class="tier-head \1" id="\1">', s)
        s = s.replace("(r.a ? PAGES[r.p].replace('.html', '-acabados.html') : PAGES[r.p]) + '#' + r.id",
                      "(r.a ? 'acabados.html#' + PAGES[r.p].replace('.html', '') + '--' + r.id : PAGES[r.p] + '#' + r.id)")
        def hb(m):
            p, suf = m.group(1), m.group(2)
            if p not in S: return m.group(0)
            if suf == '-acabados':
                return f'<a class="hbtn" href="acabados.html#g-{p}" onclick="event.stopPropagation()">Acabados</a>' if S[p][2] else ''
            return f'<a class="hbtn" href="{p + "-lp.html" if has_pdf(p) else "listas.html#" + p}" onclick="event.stopPropagation()">Lista de precios</a>'
        s = re.sub(r'<a class="hbtn[^"]*" href="([a-z]+)(-acabados|-lp)\.html"[^>]*>[^<]*</a>', hb, s)
        s = re.sub(r'<div class="home-actions">(?:<a class="hbtn[^"]*"[^>]*>[^<]*</a>)*</div>', '', s)  # la tarjeta entera liga al catálogo
        s = re.sub(r'<a class="hbtn" href="(?:acabados\.html#g-[a-z]+|listas\.html#[a-z]+|[a-z]+-lp\.html)"[^>]*>[^<]*</a>', '', s)
        # aviso «Lista ya cargada en Cerulean» (tools/cerulean.json)
        CER = json.load(open(R + 'tools/cerulean.json', encoding='utf-8'))['cargadas']
        s = re.sub(r'<span class="hc-cer">.*?</span></span>', '', s)
        for p in CER:
            s = re.sub(r'(<div class="home-card" data-prov-card="' + p.upper() + r'"[^>]*>.*?)(<div class="home-card-desc">)', lambda m: m.group(1) +
                       '<span class="hc-cer"><span class="hc-cer-ic" aria-hidden="true">✓</span><span>Lista ya cargada en Cerulean</span></span>' + m.group(2), s, count=1, flags=re.S)
    vjs = f'<script id="hw-vig">window.HW_VIG={json.dumps(V, ensure_ascii=False)};\n{VJS}</script>'
    if '<script id="hw-vig">' in s: s = re.sub(r'<script id="hw-vig">.*?</script>', lambda m: vjs, s, flags=re.S)
    else: s = s.replace('</body>', vjs + '\n</body>', 1)
    if s != o: open(fn, 'w', encoding='utf-8').write(s); return True
    return False

if __name__ == '__main__':
    fs = sys.argv[1:] or sorted(glob.glob(R + '*.html'))
    print(sum(run(f) for f in fs), 'de', len(fs), 'archivos actualizados')
