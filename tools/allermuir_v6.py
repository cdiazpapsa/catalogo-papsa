"""Actualiza allermuir.html a la Digital Price Guide 2026 v6 (11.16.26).
Agrega las claves de la guía que no estaban en el catálogo, quita las que ya no aparecen,
y actualiza el buscador de la portada. Uso: python3 tools/allermuir_v6.py <guia.pdf> <v6.json>"""
import re, json, sys, io, base64, html as H, subprocess, tempfile, os
import pymupdf
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
PDF, V6 = sys.argv[1], sys.argv[2]
d = pymupdf.open(PDF); o = json.load(open(V6))
def sec_of(p):
    for hi, s in ((46,'CHAIRS_STOOLS'),(111,'LOUNGE_SOFAS'),(114,'CUSHIONS'),(273,'TABLES_STORAGE'),(276,'ACOUSTICS'),(320,'SPACE_DIVISION')):
        if p <= hi: return 'ALLERMUIR_' + s
h = open(R + 'allermuir.html', encoding='utf-8').read()
m = re.search(r'(<script id="imgdata" type="application/json">)(.*?)(</script>)', h, re.S); imgs = json.loads(m.group(2))
cards = re.findall(r'(\s*<div id="p-([^"]+)" class="card"[^>]*>.*?\n        </div>)', h, re.S)
old = {c: blk for blk, c in cards}
oldclave = set(re.findall(r'class="clave">([^<]*)<', h))
fam_img = {}
for blk, c in cards:
    f = re.search(r'class="nombre">([^<]*)<', blk).group(1); i = re.search(r'data-i="(\d+)"', blk)
    if i and f not in fam_img: fam_img[f] = int(i.group(1))
alltxt = '\n'.join(p.get_text() for p in d)
removed = sorted(c for c in oldclave if c not in alltxt)
added = [c for c in o if c not in oldclave and c != 'ACCESSORIES']
def clean(f): return re.sub(r'\s+', ' ', f).strip()
def ocr_has_price(im):
    f = tempfile.NamedTemporaryFile(suffix='.png', delete=False); im.resize((im.width*2, im.height*2)).save(f.name)
    t = subprocess.run(['tesseract', f.name, '-', '--psm', '11'], capture_output=True, text=True).stdout; os.unlink(f.name)
    return bool(re.search(r'\$\s?\d|\d,\d{3}', t))
def crop_family(p):
    pg = d[p-1]; best = None
    for info in pg.get_image_info():
        r = pymupdf.Rect(info['bbox']) & pg.rect
        if r.width > 60 and r.height > 60 and (best is None or r.get_area() > best.get_area()): best = r
    if best is None: return None
    im = Image.open(io.BytesIO(pg.get_pixmap(dpi=150, clip=best).tobytes('png'))).convert('RGB')
    im.thumbnail((480, 480), Image.LANCZOS)
    if ocr_has_price(im): return None
    b = io.BytesIO(); im.save(b, 'JPEG', quality=82, optimize=True)
    return 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()
new_fam_img = {}
def img_for(fam, p):
    if fam in fam_img: return fam_img[fam]
    for k in sorted(fam_img, key=len, reverse=True):
        if fam.startswith(k + ' ') or fam.startswith(k + ' –') or fam.startswith(k + ' -'): return fam_img[k]
    if fam not in new_fam_img:
        u = crop_family(p)
        if u: imgs.append(u); new_fam_img[fam] = len(imgs) - 1
        else: new_fam_img[fam] = None
    return new_fam_img[fam]
# quitar tarjetas
for c in removed:
    for blk, cc in cards:
        if re.search(rf'class="clave">{re.escape(c)}<', blk): h = h.replace(blk, '', 1)
# agregar tarjetas
idx_new = []
for c in added:
    v = o[c]; fam = clean(v['fam']); p = v['pg']; sec = sec_of(p)
    desc = clean(v['desc'])
    if not re.search(r'\d+(\.\d+)?\s*[”"]', desc): desc += f' · Dimensiones en la lista de precios, pág. {p}'
    i = img_for(fam, p)
    cid = 'p-' + re.sub(r'[^A-Za-z0-9\-]', '-', c)
    imgh = f'<img data-i="{i}" alt="{H.escape(c)}" loading="lazy">' if i is not None else '<div class="no-img">—</div>'
    card = (f'\n        <div id="{cid}" class="card" data-pg="{p}">\n          <div class="card-img">{imgh}</div>\n          <div class="card-body">\n'
            f'            <span class="grupo-badge grupo-alm">ALL</span>\n            <div class="nombre">{H.escape(fam)}</div>\n'
            f'            <div class="clave">{H.escape(c)}<button class="cp" data-clave="{H.escape(c)}" title="Copiar clave">⧉</button></div>\n'
            f'            <div class="dims">{H.escape(desc)}</div>\n          </div>\n        </div>')
    s = h.find(f'<div class="section" id="{sec}"'); e = h.find('<div class="section"', s + 10); e = e if e > 0 else h.find('<p class="pie-vigencia">', s)
    seg = h[s:e]
    fams = [mm for mm in re.finditer(r'\n        <div id="[^"]+" class="card"[^>]*>.*?class="nombre">([^<]*)<.*?\n        </div>', seg, re.S)]
    same = [mm for mm in fams if mm.group(1) == H.escape(fam)]
    if same: pos = s + same[-1].end()
    else:
        g = seg.rfind('\n        </div>') if fams else -1
        pos = s + (fams[-1].end() if fams else seg.find('<div class="grid">') + len('<div class="grid">'))
    h = h[:pos] + card + h[pos:]
    idx_new.append({'p': 'ALLERMUIR', 'id': cid, 't': f'{fam} {desc}'.lower()[:90], 'n': fam[:60], 'c': c, 'd': desc[:40]})
# contadores de sección
def fixcount(mm):
    sid = mm.group(1); s = h.find(f'id="{sid}"'); e = h.find('<div class="section"', s + 10); e = e if e > 0 else len(h)
    n = len(re.findall(r'<div id="[^"]+" class="card"', h[s:e])); return mm.group(0).split('<span class="section-count">')[0] + f'<span class="section-count">{n} productos'
h = re.sub(r'<div class="section" id="(ALLERMUIR_[A-Z_]+)".*?<span class="section-count">\d+ productos', fixcount, h, flags=re.S)
m = re.search(r'(<script id="imgdata" type="application/json">)(.*?)(</script>)', h, re.S)
h = h[:m.start(2)] + json.dumps(imgs) + h[m.end(2):]
open(R + 'allermuir.html', 'w', encoding='utf-8').write(h)
total = len(re.findall(r'<div id="[^"]+" class="card"', h))
# buscador de portada
x = open(R + 'index.html', encoding='utf-8').read()
a = x.find('<script id="idx" type="application/json">') + len('<script id="idx" type="application/json">'); b = x.find('</script>', a)
ix = [r for r in json.loads(x[a:b]) if not (r['p'] == 'ALLERMUIR' and r['c'] in removed)] + idx_new
x = x[:a] + json.dumps(ix, ensure_ascii=False) + x[b:]
open(R + 'index.html', 'w', encoding='utf-8').write(x)
json.dump({'agregadas': added, 'quitadas': removed, 'familias_nuevas_con_imagen_pdf': [k for k, v in new_fam_img.items() if v is not None],
           'familias_sin_imagen': [k for k, v in new_fam_img.items() if v is None], 'total': total},
          open('/home/claude/work/alm/resultado.json', 'w'), ensure_ascii=False, indent=1)
print('agregadas', len(added), 'quitadas', len(removed), 'total', total, 'familias nuevas', len(new_fam_img))
