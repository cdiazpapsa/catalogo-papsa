"""Genera las secciones generales del catálogo:
  acabados.html  — biblioteca única con los acabados de todos los proveedores (filtros por proveedor y material).
  listas.html    — tabla de listas de precios de los 23 proveedores con vigencia y semáforo.
Convierte X-acabados.html en redirección a acabados.html y X-lp.html (sin PDF cargado) en redirección a listas.html.
Después de correr este script, correr tools/brand_2026.py (encabezado, navegación y estilo).
Uso: python3 tools/build_hubs.py"""
import re, json, os, html as H
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
S = json.load(open(R + 'tools/split_summary.json', encoding='utf-8'))
V = {k: v for k, v in json.load(open(R + 'tools/vigencias.json', encoding='utf-8')).items() if not k.startswith('_')}

def read(p): return open(R + p, encoding='utf-8').read()
def write(p, s): open(R + p, 'w', encoding='utf-8').write(s)
def imgdata(h):
    a = h.find('<script id="imgdata"'); a = h.find('>', a) + 1; b = h.find('</script>', a)
    return json.loads(h[a:b])
def has_pdf(p):
    d = R + 'lp/' + p
    return os.path.isdir(d) and any(x.lower().endswith('.pdf') for x in os.listdir(d))
def mat(sec_id):
    u = sec_id.upper()
    if 'MADERA' in u: return 'madera'
    if 'TELA' in u or 'UPHOLSTERY' in u: return 'telas'
    if 'PINTURA' in u: return 'pintura'
    return 'varios'
MAT = {'madera': 'Madera y melamina', 'telas': 'Telas y tapices', 'pintura': 'Pintura', 'varios': 'Varios'}

# ── plantilla: cabeza, encabezado y scripts de una página de catálogo ──
T = read('forma.html')
HEAD = T[:T.find('<div class="layout">')]
MAIN_JS = re.findall(r'<script>const PROV_LABEL.*?</script>', T, re.S)[0]
MAIN_JS = MAIN_JS.replace('PROV_LABEL +\n    (sec ?', "(sec && sec.dataset.label ? sec.dataset.label : PROV_LABEL) +\n    (sec ?")
MAIN_JS = MAIN_JS.replace('const PROV_LABEL = "Forma";', 'const PROV_LABEL = "Acabados";')

def page(title, sidebar, main, imgs, extra_js='', body_attr=''):
    h = HEAD
    h = re.sub(r'<title>[^<]*</title>', f'<title>{title} — Catálogos de Proveedores Papsa</title>', h)
    h = re.sub(r'<span class="prov-current">[^<]*</span>', f'<span class="prov-current">{title}</span>', h)
    h = re.sub(r'<span class="badge-year">[^<]*</span>', '<span class="badge-year">Haworth by Papsa</span>', h)
    h = re.sub(r'<body[^>]*>', f'<body{body_attr}>', h)
    return (h + '<div class="layout">\n  <nav class="sidebar">\n' + sidebar + '  </nav>\n  <main class="main">\n' + main +
            '  </main>\n</div>\n<script id="imgdata" type="application/json">' + json.dumps(imgs) + '</script>\n' +
            MAIN_JS + extra_js + '\n</body>\n</html>\n')

# ── ACABADOS ──
provs = [(p, v) for p, v in S.items() if v[2] > 0]
imgs, groups, side, chips_p, mats = [], '', '    <div class="sidebar-label">Proveedores</div>\n', '', set()
for p, (label, n_prod, n_acab, sec_ids) in provs:
    src = p + '-acabados.html'
    if os.path.exists(R + src) and 'class="section"' in read(src):
        h = read(src)
    else:  # ya se generó antes: se toman de acabados.html
        h = read('acabados.html')
        h = re.sub(r'<div class="section" id="' + p + r'--([^"]+)" data-mat="[^"]*" data-label="[^"]*"', r'<div class="section" id="\1"', h)
        h = re.sub(r'<div id="' + p + r'--(p-[^"]+)" class="card', r'<div id="\1" class="card', h)
    I = imgdata(h); remap = {}
    secs = re.findall(r'(    <div class="section" id="([^"]+)".*?)(?=    <div class="section" id=|    </div>\n    <div class="prov-group"|    </div>\n    <p class="pie-vigencia">|    <p class="pie-vigencia">|  </main>)', h, re.S)
    body = ''
    for blk, sid in secs:
        if sid not in sec_ids: continue
        m = mat(sid); mats.add(m)
        def ri(mm):
            o = int(mm.group(1))
            if o not in remap: remap[o] = len(imgs); imgs.append(I[o])
            return f'data-i="{remap[o]}"'
        blk = re.sub(r'data-i="(\d+)"', ri, blk)
        blk = re.sub(r'<div id="(p-[^"]+)" class="card', lambda mm: f'<div id="{p}--{mm.group(1)}" class="card', blk)
        blk = blk.replace(f'<div class="section" id="{sid}"', f'<div class="section" id="{p}--{sid}" data-mat="{m}" data-label="{H.escape(label)}"', 1)
        body += blk
    groups += (f'    <div class="prov-group" id="g-{p}" data-prov="{p}">\n      <div class="prov-group-head"><h2>{H.escape(label)}</h2>'
               f'<span>{n_acab} acabados</span><a href="{p}.html">Ver catálogo de productos →</a></div>\n{body}    </div>\n')
    side += f'<a class="prov-item" href="#g-{p}">{H.escape(label)}<span class="pi-n">{n_acab}</span></a>\n'
    chips_p += f'<button class="chip" data-f="prov" data-v="{p}">{H.escape(label)}</button>'
side += '    <div class="sidebar-label" id="cats-label">Catálogos</div>\n<a class="prov-item" href="index.html">Todos los catálogos<span class="pi-n">→</span></a>\n'
chips_m = ''.join(f'<button class="chip" data-f="mat" data-v="{m}">{MAT[m]}</button>' for m in MAT if m in mats)
total = sum(v[2] for _, v in provs)
main = (f'    <div class="hub-head"><h1>Acabados</h1><p>Biblioteca de acabados de los proveedores Haworth by Papsa: {total} acabados de {len(provs)} proveedores. '
        'Filtra por proveedor o material, o busca por clave, color o línea. Da clic en un acabado para ver su ficha.</p></div>\n'
        f'    <div class="hub-filters"><div class="chips" id="f-prov"><span class="chips-l">Proveedor</span><button class="chip on" data-f="prov" data-v="">Todos</button>{chips_p}</div>'
        f'<div class="chips" id="f-mat"><span class="chips-l">Material</span><button class="chip on" data-f="mat" data-v="">Todos</button>{chips_m}</div></div>\n'
        '    <div class="search-wrap">\n      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">\n'
        '        <circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/>\n      </svg>\n'
        '      <input type="text" id="search" placeholder="Buscar acabados por clave, color o línea…" oninput="filterCards()">\n'
        '      <span id="result-count"></span>\n    </div>\n' + groups +
        '    <p class="pie-vigencia">Acabados de uso interno Haworth by Papsa. Confirmar disponibilidad y grado con el proveedor antes de especificar.</p>\n')
FILTER_JS = '''<script>
(function(){
  const st = {prov: '', mat: ''};
  window.filterCards = function(){
    const q = document.getElementById('search').value.toLowerCase().trim(); let n = 0;
    document.querySelectorAll('.prov-group').forEach(g => {
      const okp = !st.prov || g.dataset.prov === st.prov; let vg = 0;
      g.querySelectorAll('.section').forEach(sec => {
        const okm = !st.mat || sec.dataset.mat === st.mat; let vs = 0;
        sec.querySelectorAll('.card').forEach(c => {
          const ok = okp && okm && (!q || c.textContent.toLowerCase().includes(q));
          c.style.display = ok ? '' : 'none'; if (ok) vs++;
        });
        sec.style.display = vs ? '' : 'none'; vg += vs;
      });
      g.style.display = vg ? '' : 'none'; n += vg;
    });
    const filtrado = q || st.prov || st.mat;
    document.getElementById('result-count').textContent = filtrado ? n + ' acabado' + (n !== 1 ? 's' : '') : '';
  };
  document.querySelectorAll('.hub-filters .chip').forEach(b => b.addEventListener('click', () => {
    st[b.dataset.f] = b.dataset.v;
    document.querySelectorAll('.hub-filters .chip[data-f="' + b.dataset.f + '"]').forEach(x => x.classList.toggle('on', x === b));
    filterCards();
  }));
})();
</script>'''
write('acabados.html', page('Acabados', side, main, imgs, FILTER_JS))

# ── LISTAS DE PRECIOS ──
rows = ''
for p, (label, n_prod, n_acab, _) in sorted(S.items(), key=lambda kv: kv[1][0].lower()):
    v = V[p]
    if has_pdf(p):
        n = len([x for x in os.listdir(R + 'lp/' + p) if x.lower().endswith('.pdf')])
        doc = f'<a class="lt-btn" href="{p}-lp.html">Ver lista{"s" if n > 1 else ""} · {n} PDF</a>'
    elif v['tipo'] == 'cotizacion':
        doc = '<span class="lt-na">Precio por cotización</span>'
    else:
        doc = '<span class="lt-na">PDF pendiente de cargar</span>'
    acab = f'<a href="acabados.html#g-{p}">{n_acab}</a>' if n_acab else '<span class="lt-na">—</span>'
    rows += (f'<tr id="{p}" data-fecha="{v["fecha"]}" data-tipo="{v["tipo"]}"><td class="lt-prov"><a href="{p}.html">{H.escape(label)}</a></td>'
             f'<td>{H.escape(v["doc"])}</td><td class="lt-fecha"></td><td class="lt-edad"></td><td><span class="vig-chip"></span></td>'
             f'<td class="lt-num">{n_prod:,}</td><td class="lt-num">{acab}</td><td>{doc}</td></tr>\n')
side_l = ('    <div class="sidebar-label">Estado</div>\n'
          + ''.join(f'<a class="prov-item lt-f" href="#f-{k}" data-v="{k}">{t}<span class="pi-n" data-n="{k}"></span></a>\n'
                    for k, t in [('', 'Todas'), ('verde', 'Vigentes'), ('amarillo', 'Por revisar'), ('rojo', 'Vencidas'), ('cot', 'Por cotización')])
          + '    <div class="sidebar-label" id="cats-label">Catálogos</div>\n<a class="prov-item" href="index.html">Todos los catálogos<span class="pi-n">→</span></a>\n')
main_l = ('    <div class="hub-head"><h1>Listas de precios</h1><p>Vigencia de la lista de cada proveedor. El estado se calcula con la fecha de hoy: '
          '<b>vigente</b> hasta 9 meses, <b>por revisar</b> de 10 a 12 meses (o si solo se conoce el año) y <b>vencida</b> después de 12 meses. '
          'Antes de cotizar con una lista vencida, confirma precios con el proveedor.</p></div>\n'
          '    <div class="lt-resumen" id="lt-resumen"></div>\n'
          '    <div class="lt-wrap"><table class="lt"><thead><tr><th>Proveedor</th><th>Documento</th><th>Vigencia</th><th>Antigüedad</th><th>Estado</th>'
          '<th class="lt-num">Productos</th><th class="lt-num">Acabados</th><th>Lista</th></tr></thead><tbody>\n' + rows + '</tbody></table></div>\n'
          '    <p class="pie-vigencia">Para actualizar una vigencia, edita tools/vigencias.json y vuelve a generar el sitio (tools/build_hubs.py y tools/brand_2026.py).</p>\n')
LT_JS = '''<script>
document.addEventListener('DOMContentLoaded', function(){
  const cnt = {'': 0, verde: 0, amarillo: 0, rojo: 0, cot: 0};
  document.querySelectorAll('tr[data-fecha]').forEach(tr => {
    const v = window.hwVig(tr.dataset.fecha, tr.dataset.tipo);
    tr.dataset.est = v.est; cnt[v.est]++; cnt['']++;
    tr.querySelector('.lt-fecha').textContent = v.txt;
    tr.querySelector('.lt-edad').textContent = v.m === null ? '—' : (v.m < 1 ? 'Este mes' : v.m + (v.m === 1 ? ' mes' : ' meses'));
    window.hwChip(tr.querySelector('.vig-chip'), v, false);
  });
  document.querySelectorAll('[data-n]').forEach(e => e.textContent = cnt[e.dataset.n]);
  document.getElementById('lt-resumen').innerHTML =
    [['verde','Vigentes'],['amarillo','Por revisar'],['rojo','Vencidas'],['cot','Por cotización']]
      .map(([k,t]) => '<a class="lt-card est-' + k + '" href="#f-' + k + '"><b>' + cnt[k] + '</b><span>' + t + '</span></a>').join('');
  function apply(){
    const m = location.hash.match(/^#f-(\\w*)$/); const f = m ? m[1] : null;
    if (f === null) { const r = document.getElementById(location.hash.slice(1)); if (r) { r.classList.add('lt-hl'); r.scrollIntoView({block: 'center'}); } return; }
    document.querySelectorAll('tr[data-est]').forEach(tr => tr.style.display = !f || tr.dataset.est === f ? '' : 'none');
    document.querySelectorAll('.lt-f').forEach(a => a.classList.toggle('active', a.dataset.v === f));
  }
  window.addEventListener('hashchange', apply); apply();
});
</script>'''
lp_page = page('Listas de precios', side_l, main_l, [], LT_JS)
lp_page = lp_page.replace(MAIN_JS, '')  # sin tarjetas: no hace falta el script de catálogo
write('listas.html', lp_page)

# ── páginas anteriores → redirecciones ──
def redirect(fn, target, js_target, label):
    write(fn, f'<!DOCTYPE html>\n<html lang="es"><head><meta charset="utf-8"><title>{H.escape(label)}</title>'
              f'<meta name="robots" content="noindex"><script>location.replace({js_target});</script>'
              f'<meta http-equiv="refresh" content="0;url={target}"></head>'
              f'<body style="font-family:sans-serif;padding:40px"><a href="{target}">{H.escape(label)} →</a></body></html>\n')
for p, (label, n_prod, n_acab, _) in S.items():
    if n_acab:
        redirect(f'{p}-acabados.html', f'acabados.html#g-{p}',
                 f"'acabados.html#' + (location.hash.length > 1 ? '{p}--' + location.hash.slice(1) : 'g-{p}')", f'Acabados de {label}')
    else:
        redirect(f'{p}-acabados.html', 'acabados.html', "'acabados.html'", 'Acabados')
    if not has_pdf(p):
        redirect(f'{p}-lp.html', f'listas.html#{p}', f"'listas.html#{p}'", f'Lista de precios de {label}')
print(f'acabados.html: {total} acabados de {len(provs)} proveedores · listas.html: {len(S)} proveedores')
