"""Genera stock.html (sección STOCK) a partir de los archivos en vivo de Toluca:
  'Stock Sillería Toluca (En Vivo).xlsx' y 'Stock Varios Toluca (En Vivo).xlsx' (hoja STOCK ACTUAL).
No publica precios ni costos (P. Lista, Dealer Discount, Dealer Net, Valor Stock): el sitio es público.
En tránsito = celda de existencia con el relleno rosa de la leyenda «En Tránsito».
Cantidades REALES: cada (clave, PO) se recalcula desde las pestañas de detalle (tools/stock_real.py), porque Stock Actual
puede jalar una celda desactualizada. Una fila oculta en Stock Actual se publica solo si su existencia real es mayor que 0,
y un PO con existencia real que no aparece en Stock Actual se agrega a su modelo (marcado «no aparece en Stock Actual»).
Uso: python3 tools/build_stock.py <Stock Sillería.xlsx> <Stock Varios.xlsx>   y después tools/brand_2026.py"""
import re, os, sys, json, glob, datetime as dt, html as H
import openpyxl
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stock_real import real_por_po
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
TRANSITO = {'FFF9E7F7', 'FFFFE1FF'}

def norm(v): return re.sub(r'\s+', ' ', str(v)).strip() if v is not None else ''

AJUSTES = []  # (grupo, modelo, clave, po, en Stock Actual, real) para el reporte

def leer(path, grupo):
    real = real_por_po(path)
    rk = {}
    for (hoja, cl, po), q in real.items():
        rk.setdefault((cl, po), []).append((hoja, q))
    vistos, pos_vistos = set(), set()
    wb = openpyxl.load_workbook(path, data_only=True)
    ws = [w for w in wb.worksheets if 'stock actual' in w.title.lower()][0]
    corte, hdr, cols = None, None, {}
    for row in ws.iter_rows(min_row=1, max_row=12):
        for c in row:
            if isinstance(c.value, dt.datetime) and corte is None: corte = c.value.date()
            if norm(c.value).upper() == 'CLAVE': hdr = c.row
        if hdr: break
    for c in ws[hdr]:
        k = norm(c.value).upper()
        if k.startswith('MODELO'): cols['modelo'] = c.column
        elif k == 'CLAVE': cols['clave'] = c.column
        elif k.startswith('DESCRIPCI'): cols['desc'] = c.column
        elif k.startswith('ACABADO'): cols['acab'] = c.column
        elif k.startswith('PO'): cols['po'] = c.column
        elif 'DISPONIBLE' in k or 'EXISTENCIA' in k: cols['qty'] = c.column
        elif 'LLEGADA' in k: cols['eta'] = c.column
    def color(c):
        f = c.fill.fgColor if c.fill and c.fill.fill_type == 'solid' else None
        if f is None: return None
        return ('theme', f.theme, round(f.tint or 0, 2)) if f.type == 'theme' else ('rgb', f.rgb)
    # leyenda del archivo: celda «En Bodega» y celda «En Tránsito»
    ley = {}
    for row in ws.iter_rows(min_row=1, max_row=hdr):
        for c in row:
            t = norm(c.value).lower()
            if t == 'en tránsito': ley['tr'] = color(c)
            if t == 'en bodega': ley['bo'] = color(c)
    cur = {'modelo': '', 'clave': '', 'desc': '', 'acab': ''}
    filas = []
    for r in range(hdr + 1, ws.max_row + 1):
        g = lambda k: ws.cell(r, cols[k]) if k in cols else None
        q = g('qty')
        if all(ws.cell(r, c).value in (None, '') for c in range(2, 9)):  # fila en blanco: termina la sección
            cur = {'modelo': '', 'clave': '', 'desc': '', 'acab': ''}; continue
        if q is None or not isinstance(q.value, (int, float)):
            continue
        for k in ('modelo', 'clave', 'desc', 'acab'):
            v = norm(g(k).value) if g(k) is not None else ''
            if v:
                if k == 'clave' and v != cur['clave']: cur['acab'] = ''
                if k == 'modelo' and v != cur['modelo']: cur.update(clave='', desc='', acab='')
                cur[k] = v
        if not cur['clave']: continue
        po = norm(g('po').value) if g('po') is not None else ''
        clave = cur['clave'].split(',')[0].strip()
        key = (cur['clave'].upper(), po); vistos.add(key); pos_vistos.add((re.sub(r'\s+', ' ', cur['modelo']).strip().upper(), po))
        qty = int(q.value)
        if key in rk:
            qr = int(sum(x for _, x in rk[key]))
            if qr != qty and (qr > 0 or not ws.row_dimensions[r].hidden):
                AJUSTES.append((grupo, cur['modelo'].replace('\n', ' '), clave, po, qty if not ws.row_dimensions[r].hidden else f'{qty} (fila oculta)', qr))
            qty = qr
        if ws.row_dimensions[r].hidden and qty <= 0: continue  # fila oculta sin existencia real: no se publica
        if ws.row_dimensions[r].hidden and not any(a[2] == clave and a[3] == po for a in AJUSTES):
            AJUSTES.append((grupo, cur['modelo'].replace('\n', ' '), clave, po, f'{qty} (fila oculta)', qty))
        eta = g('eta').value if g('eta') is not None else None
        col = color(q)
        rosa = col == ley.get('tr') or (col and col[0] == 'rgb' and col[1] in TRANSITO) or (col and col[0] == 'theme' and col[1] == 8)
        tr = bool(rosa)
        filas.append(dict(grupo=grupo, po=po, modelo=cur['modelo'].replace('\n', ' '), clave=clave,
                          desc=cur['desc'], acab=cur['acab'], qty=qty, transito=tr,
                          eta=eta.date().isoformat() if isinstance(eta, dt.datetime) and tr else (eta if isinstance(eta, str) and eta.strip().upper() == 'TBD' else '')))
    # POs con existencia real que no aparecen en Stock Actual: se agregan al modelo de su pestaña
    modelos = {re.sub(r'\s+', ' ', f['modelo']).strip().upper(): f['modelo'] for f in filas}
    for (cl, po), lst in rk.items():
        q = int(sum(x for _, x in lst))
        if (cl, po) in vistos or q <= 0 or not cl or not po: continue
        hoja = re.sub(r'\s+', ' ', lst[0][0]).strip().upper()
        if hoja not in modelos or (hoja, po) in pos_vistos: continue  # el PO ya está en Stock Actual (con otra clave)
        ref = next((f for f in filas if f['clave'].upper() == cl.split(',')[0]), None) or next(f for f in filas if re.sub(r'\s+', ' ', f['modelo']).strip().upper() == hoja)
        filas.append(dict(grupo=grupo, po=po, modelo=modelos[hoja], clave=cl.split(',')[0] if ref['clave'].upper() != cl.split(',')[0] else ref['clave'],
                          desc=ref['desc'] if ref['clave'].upper() == cl.split(',')[0] else '', acab=ref['acab'] if ref['clave'].upper() == cl.split(',')[0] else '',
                          qty=q, transito=False, eta='', nota='No aparece en Stock Actual'))
        AJUSTES.append((grupo, modelos[hoja], cl, po, 'no aparece', q))
    return corte, filas

def agrupar(filas):
    items = {}
    for f in filas:
        k = (f['grupo'], f['modelo'], f['clave'], f['acab'], f['po'])
        it = items.setdefault(k, dict(grupo=f['grupo'], modelo=f['modelo'], clave=f['clave'], desc=f['desc'], acab=f['acab'], po=f['po'], bodega=0, transito=0, etas=[], nota=f.get('nota', '')))
        if f['transito']:
            it['transito'] += f['qty']
            if f['eta']: it['etas'].append(f['eta'])
        else:
            it['bodega'] += f['qty']
    for it in items.values():
        it['bodega'] = max(it['bodega'], 0)
        e = sorted(x for x in it['etas'] if x != 'TBD')
        it['eta'] = e[0] if e else ('TBD' if it['etas'] else '')
    return list(items.values())

def imagenes():
    """Imagen por clave tomada de las tarjetas del catálogo (primero Stock Merx)."""
    out = {}
    pages = ['stockmerx.html'] + sorted(p for p in glob.glob(R + '*.html') if os.path.basename(p) not in ('stockmerx.html', 'acabados.html', 'listas.html', 'stock.html', 'index.html'))
    for p in pages:
        h = open(p if p.startswith('/') else R + p, encoding='utf-8').read()
        a = h.find('<script id="imgdata"')
        if a < 0: continue
        a = h.find('>', a) + 1; b = h.find('</script>', a)
        try: I = json.loads(h[a:b])
        except Exception: continue
        for m in re.finditer(r'<img data-i="(\d+)"[^>]*>.*?<div class="clave">([^<]+)', h, re.S):
            k = m.group(2).strip().upper()
            if k and k not in out: out[k] = (I[int(m.group(1))], p.endswith('stockmerx.html'))
    return out

# Modelos publicados (solo de Stock Sillería). Para agregar uno, añádelo aquí con el nombre de la columna Modelo.
KITS = {'Zody I Std (Kits)': 'Zody I Std · kit'}  # modelo → nombre de la tarjeta
VARIOS = {'EPURE': 'ePure', 'CAJONERAS TAIWAN': 'Cajoneras Taiwán', 'CAJONERAS M SERIES': 'Cajoneras M Series', 'RECEPTACULOS': 'Receptáculos',
          'PORTAMONITORES': 'Portamonitores', 'BASES ABATIBLES': 'Bases abatibles', 'BASES ALTURA AJUSTABLE': 'Bases de altura ajustable',
          'VERTEBRAS NEGRAS': 'Vértebras negras', 'CLIPS': 'Clips'}  # sección del Excel de Varios → nombre publicado
EPURE_PATA, PATAS_POR_ESTACION = 'SYEPAL', 4  # estaciones ePure armables = patas SYEPAL en bodega ÷ 4
MODELOS = ['Charles', 'James', 'Andy', 'Very', 'Zody Basic', 'Zody I Std (Kits)', 'Zody II', 'Bolton']

def main(p_sil, p_var):
    c1, f1 = leer(p_sil, 'Sillería')
    c2, f2 = leer(p_var, 'Varios')
    want = {m.lower() for m in MODELOS}
    items = [it for it in agrupar(f1) if re.sub(r'\s+', ' ', it['modelo']).strip().lower() in want]
    orden_m = {m.lower(): i for i, m in enumerate(MODELOS)}
    items.sort(key=lambda it: orden_m[re.sub(r'\s+', ' ', it['modelo']).strip().lower()])
    var = [it for it in agrupar(f2) if it['modelo'].strip().upper() in VARIOS]
    ov = {k: i for i, k in enumerate(VARIOS)}
    var.sort(key=lambda it: ov[it['modelo'].strip().upper()])
    for it in var: it['modelo'] = VARIOS[it['modelo'].strip().upper()]
    # Kits por componentes: una silla = un juego completo de componentes (sillas armables = el mínimo entre componentes)
    for kit in KITS:
        comps = [it for it in items if it['modelo'].strip().lower() == kit.lower()]
        if not comps: continue
        pos = sorted({c['po'] for c in comps if c['po']})
        uno = dict(grupo=comps[0]['grupo'], modelo=comps[0]['modelo'], clave=KITS[kit], desc='', acab='', po=' · '.join(pos),
                   bodega=min(c['bodega'] for c in comps), transito=min(c['transito'] for c in comps), eta='',
                   comps=[(c['clave'], c['acab'], c['bodega']) for c in comps])
        i0 = items.index(comps[0]); items = [it for it in items if it not in comps]; items.insert(i0, uno)
    items = items + var
    IMG = imagenes(); imgs = []; imap = {}
    # respaldo por modelo: foto whitesweep del catálogo Haworth | Seating
    hs = open(R + 'hwseating.html', encoding='utf-8').read(); a = hs.find('>', hs.find('<script id="imgdata"')) + 1
    HI = json.loads(hs[a:hs.find('</script>', a)])
    NOM = {}
    for m in re.finditer(r'<img data-i="(\d+)"[^>]*>.*?<div class="nombre">([^<]+)', hs, re.S): NOM.setdefault(m.group(2).strip(), HI[int(m.group(1))])
    MODELO = {'very': 'Very Task Chair', 'zody basic': 'Zody Task Chair'}
    # foto propia por modelo (brand/stock): whitesweep de la librería Haworth
    import base64
    ARCH = {'zody i std (kits)': 'brand/stock/zody-classic-negra.jpg'}  # Zody Classic Office Chair – Black Wellington Black Black
    for k, f in ARCH.items():
        if os.path.exists(R + f): NOM['__' + k] = 'data:image/jpeg;base64,' + base64.b64encode(open(R + f, 'rb').read()).decode(); MODELO[k] = '__' + k
    def img_for(clave, modelo=''):
        mm = MODELO.get(modelo.lower().strip())
        if mm and mm in NOM and not IMG.get(clave.upper()):
            cand = NOM[mm]
            if cand not in imap: imap[cand] = len(imgs); imgs.append(cand)
            return imap[cand]
        k = clave.upper()
        hit = IMG.get(k) or next((v for kk, v in IMG.items() if v[1] and len(kk) >= 6 and (k.startswith(kk) or kk.startswith(k))), None)
        if not hit: return None
        cand = hit[0]
        if cand not in imap: imap[cand] = len(imgs); imgs.append(cand)
        return imap[cand]
    return c1, c2, items, img_for, imgs

MES = ['Ene','Feb','Mar','Abr','May','Jun','Jul','Ago','Sep','Oct','Nov','Dic']
def fecha(iso):
    if not iso or iso == 'TBD': return 'fecha por confirmar'
    y, m, d = map(int, iso.split('-')); return f'{d} {MES[m-1]} {y}'

def estado(it):
    if it['bodega'] >= 10: return 'disp', 'Disponible'
    if it['bodega'] > 0: return 'poco', 'Pocas piezas'
    if it['transito'] > 0: return 'trans', 'En tránsito'
    return 'agot', 'Agotado'

def cap(t):
    t = t.strip()
    return t if re.search(r'[a-z]', t) else t.title()

def pagina(c1, c2, items, img_for, imgs):
    T = open(R + 'forma.html', encoding='utf-8').read()
    head = T[:T.find('<div class="layout">')]
    head = re.sub(r'<title>[^<]*</title>', '<title>Stock — Catálogos de Proveedores Papsa</title>', head)
    head = re.sub(r'<span class="prov-current"[^>]*>[^<]*</span>', '<span class="prov-current">Stock</span>', head)
    head = re.sub(r'<body[^>]*>', '<body>', head)
    orden = {'disp': 0, 'poco': 1, 'trans': 2, 'agot': 3}
    grupos, side, n = {}, '', {'disp': 0, 'poco': 0, 'trans': 0, 'agot': 0}
    EP_P = sum(x['bodega'] for x in items if x['clave'].upper() == EPURE_PATA); EP_N = EP_P // PATAS_POR_ESTACION
    for it in items: grupos.setdefault(it['grupo'], {}).setdefault(cap(it['modelo']), []).append(it)
    body = ''
    for g, mods in grupos.items():
        gid = 'g-' + re.sub(r'[^a-z]', '', g.lower().replace('í', 'i'))
        body += f'    <div class="st-group" id="{gid}"><div class="prov-group-head"><h2>{g}</h2></div>\n'
        side += f'    <div class="sidebar-label">{g}</div>\n'
        for mod, its in mods.items():
            import unicodedata
            mid = gid + '-' + re.sub(r'[^a-z0-9]+', '-', unicodedata.normalize('NFKD', mod.lower()).encode('ascii', 'ignore').decode()).strip('-')
            # se respeta el orden del Excel
            tot = sum(x['bodega'] for x in its)
            unidad = 'sillas en bodega' if any(x.get('comps') for x in its) else 'pzas en bodega'
            side += f'<a class="nav-pill" href="#{mid}" style="--accent:#001D34">{H.escape(mod)}</a>\n'
            nota = f'<div class="st-nota"><b>{EP_N}</b> estaciones disponibles para armar <span>· {EP_P:,} patas {EPURE_PATA} ÷ {PATAS_POR_ESTACION}</span></div>' if mod == 'ePure' else ''
            body += f'      <div class="st-mod" id="{mid}"><div class="st-mod-head"><h3>{H.escape(mod)}</h3><span>{tot:,} {unidad}</span></div>{nota}<div class="st-grid">\n'
            for it in its:
                e, lab = estado(it); n[e] += 1
                i = img_for(it['clave'], it['modelo'])
                pic = f'<img data-i="{i}" alt="{H.escape(it["clave"])}" loading="lazy">' if i is not None else '<span class="st-ph">Sin imagen</span>'
                tr = (f'<div class="st-tr">{"+" if it["transito"] > 0 else ""}{it["transito"]:,} en tránsito · llega {fecha(it["eta"])}</div>' if it['transito'] else '')
                body += (f'        <div class="st-card est-{e}" data-est="{e}"><div class="st-img">{pic}</div><div class="st-body">'
                         f'<span class="st-chip"><i></i>{lab}</span>'
                         + (f'<div class="st-clave">{H.escape(it["clave"])}</div>' if it.get('comps') else f'<div class="st-clave">{H.escape(it["clave"])}<button class="cp" data-clave="{H.escape(it["clave"])}" title="Copiar clave">⧉</button></div>')
                         + (f'<div class="st-desc">{H.escape(it["desc"])}</div>' if it['grupo'] == 'Varios' and it['desc'] else '')
                         + f'<div class="st-po">PO {H.escape(it["po"] or "—")}</div>'
                         + (f'<div class="st-aviso">{H.escape(it["nota"])}</div>' if it.get('nota') else '')
                         + (f'<div class="st-acab">{H.escape(it["acab"])}</div>' if it['acab'] else '')
                         + (('<ul class="st-comps">' + ''.join(f'<li><span>{H.escape(c)}</span>{H.escape(a.replace(chr(10), " "))} · {q}</li>' for c, a, q in it['comps']) + '</ul>') if it.get('comps') else '') +
                         f'<div class="st-qty"><b>{it["bodega"]:,}</b> {"sillas armables" if it.get("comps") else "pzas"} en bodega</div>{tr}</div></div>\n')
            body += '      </div></div>\n'
        body += '    </div>\n'
    tb = sum(x['bodega'] for x in items if x['grupo'] == 'Sillería'); tt = sum(x['transito'] for x in items if x['grupo'] == 'Sillería')
    vb = sum(x['bodega'] for x in items if x['grupo'] == 'Varios'); vt = sum(x['transito'] for x in items if x['grupo'] == 'Varios')
    corte = lambda c: f'<span class="st-corte" data-f="{c.isoformat()}"></span>{fecha(c.isoformat())}'
    main = (f'    <div class="hub-head"><h1>Stock</h1><p>Existencias de la bodega Toluca para entrega inmediata, calculadas con las entradas y salidas de cada PO en las pestañas de detalle de «Stock Sillería Toluca (En Vivo)» '
            f'y «Stock Varios Toluca (En Vivo)», separadas por PO original. Confirma disponibilidad con Compras antes de comprometer cantidades con el cliente.</p>'
            f'<p class="st-cortes">Sillería al {corte(c1)} · Varios al {corte(c2)}</p></div>\n'
            f'    <div class="lt-resumen st-kpis"><a class="lt-card est-verde" href="#g-silleria"><b>{tb:,}</b><span>sillas en bodega</span></a>'
            f'<a class="lt-card st-k-tr" href="#g-silleria"><b>{tt:,}</b><span>sillas en tránsito</span></a>'
            f'<a class="lt-card est-amarillo" href="#g-varios-epure"><b>{EP_N}</b><span>estaciones ePure para armar</span></a>'
            f'<a class="lt-card est-cot" href="#g-varios"><b>{vb:,}</b><span>piezas de Varios en bodega' + (f' · {vt:,} en tránsito' if vt else '') + '</span></a></div>\n'
            '    <div class="hub-filters"><div class="chips" id="f-est"><span class="chips-l">Mostrar</span>'
            '<button class="chip on" data-v="">Todo</button><button class="chip" data-v="exist">Con existencia o en tránsito</button>'
            '<button class="chip" data-v="disp">Disponible</button><button class="chip" data-v="poco">Pocas piezas</button>'
            '<button class="chip" data-v="trans">En tránsito</button><button class="chip" data-v="agot">Agotado</button></div></div>\n'
            '    <div class="search-wrap">\n      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">\n'
            '        <circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/>\n      </svg>\n'
            '      <input type="text" id="search" placeholder="Buscar en stock por modelo, clave, PO, acabado o descripción…">\n'
            '      <span id="result-count"></span>\n    </div>\n' + body +
            '    <p class="pie-vigencia">Stock de uso interno Haworth by Papsa. Existencias sujetas a confirmación; sin precios publicados. '
            'Para actualizar: tools/build_stock.py con los archivos en vivo más recientes.</p>\n')
    side += '    <div class="sidebar-label" id="cats-label">Catálogos</div>\n<a class="prov-item" href="stockmerx.html">Catálogo Stock Merx<span class="pi-n">→</span></a>\n'
    js = """<script>
(function(){
  const I = JSON.parse(document.getElementById('imgdata').textContent);
  document.querySelectorAll('img[data-i]').forEach(e => { e.src = I[+e.dataset.i]; });
  let f = '';
  function apply(){
    const q = document.getElementById('search').value.toLowerCase().trim(); let n = 0;
    document.querySelectorAll('.st-mod').forEach(m => {
      let v = 0;
      m.querySelectorAll('.st-card').forEach(c => {
        const e = c.dataset.est;
        const okf = f === '' || (f === 'exist' ? e !== 'agot' : e === f);
        const ok = okf && (!q || (c.textContent + ' ' + m.querySelector('h3').textContent).toLowerCase().includes(q));
        c.style.display = ok ? '' : 'none'; if (ok) v++;
      });
      m.style.display = v ? '' : 'none'; n += v;
    });
    document.querySelectorAll('.st-group').forEach(g => g.style.display = [...g.querySelectorAll('.st-mod')].some(m => m.style.display !== 'none') ? '' : 'none');
    document.getElementById('result-count').textContent = n + ' PO';
  }
  document.querySelectorAll('#f-est .chip').forEach(b => b.addEventListener('click', () => {
    f = b.dataset.v; document.querySelectorAll('#f-est .chip').forEach(x => x.classList.toggle('on', x === b)); apply();
  }));
  document.getElementById('search').addEventListener('input', apply);
  document.addEventListener('click', e => {
    const cp = e.target.closest('.cp'); if (!cp) return;
    try { navigator.clipboard.writeText(cp.dataset.clave); } catch (err) {}
    cp.textContent = '✓'; setTimeout(() => cp.textContent = '⧉', 1100);
  });
  const hoy = new Date();
  document.querySelectorAll('.st-corte').forEach(s => {
    const p = s.dataset.f.split('-').map(Number), d = Math.round((hoy - new Date(p[0], p[1]-1, p[2])) / 864e5);
    s.className = 'vig-chip st-corte est-' + (d <= 7 ? 'verde' : d <= 30 ? 'amarillo' : 'rojo'); s.innerHTML = '<i></i>';
    s.title = d <= 0 ? 'Actualizado hoy' : 'Hace ' + d + ' día' + (d !== 1 ? 's' : '');
  });
  apply();
})();
</script>"""
    out = (head + '<div class="layout">\n  <nav class="sidebar">\n' + side + '  </nav>\n  <main class="main">\n' + main +
           '  </main>\n</div>\n<script id="imgdata" type="application/json">' + json.dumps(imgs) + '</script>\n' + js + '\n</body>\n</html>\n')
    open(R + 'stock.html', 'w', encoding='utf-8').write(out)
    for a in AJUSTES: print('  ajuste:', ' | '.join(str(x) for x in a))
    print(f'stock.html: {len(items)} claves · {tb:,} pzas en bodega · {tt:,} en tránsito · {len(imgs)} imágenes')

if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == '--debug':
    a = sys.argv[2:] or sorted(glob.glob('/home/claude/stock/*Siller*En Vivo).xlsx'))[:1] + sorted(glob.glob('/home/claude/stock/*Varios*En Vivo).xlsx'))[:1]
    c1, c2, items, img_for, imgs = main(*a)
    print(c1, c2, len(items))
    for it in items: print(it['grupo'], '|', it['modelo'], '|', it['clave'], '|', it['acab'][:25].replace('\n', ' '), '| B', it['bodega'], '| T', it['transito'], it['eta'], '| img', img_for(it['clave']) is not None)

elif __name__ == '__main__':
    a = sys.argv[1:] or sorted(glob.glob('/home/claude/stock/*Siller*En Vivo).xlsx'))[:1] + sorted(glob.glob('/home/claude/stock/*Varios*En Vivo).xlsx'))[:1]
    pagina(*main(*a))
