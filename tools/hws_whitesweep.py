"""Reemplaza las imágenes de hwseating.html por fotos whitesweep de la librería Haworth.
Uso: python3 tools/hws_whitesweep.py <carpeta_con_fotos>
La carpeta contiene las fotos descargadas de haworth.com/na/en/design-resources/images (filtro Whitesweep),
con su nombre original (cualquier extensión: .jpg, .jpeg, .tif, .png). El mapeo producto→foto está en
tools/hws_whitesweep_map.py. Productos sin whitesweep (valor None) conservan su imagen actual."""
import sys, os, re, json, io, base64
from PIL import Image, ImageChops
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hws_whitesweep_map import M
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
W = 337  # ancho de las imágenes del catálogo

def stem(p): return os.path.splitext(os.path.basename(p))[0].lower()

def prep(path):
    im = Image.open(path); im.load()
    if im.mode in ('RGBA', 'LA', 'P'):
        im = im.convert('RGBA'); bg = Image.new('RGB', im.size, (255, 255, 255)); bg.paste(im, mask=im.split()[-1]); im = bg
    im = im.convert('RGB')
    # recorte al contenido (fondo blanco) con margen de 4 %
    diff = ImageChops.difference(im, Image.new('RGB', im.size, (255, 255, 255))).convert('L').point(lambda v: 255 if v > 12 else 0)
    bb = diff.getbbox()
    if bb:
        m = int(0.04 * max(bb[2] - bb[0], bb[3] - bb[1]))
        im = im.crop((max(bb[0] - m, 0), max(bb[1] - m, 0), min(bb[2] + m, im.width), min(bb[3] + m, im.height)))
    h = round(im.height * W / im.width)
    if h > 2 * W: h = 2 * W
    im = im.resize((W, h) if h < 2 * W else (round(im.width * h / im.height), h), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, 'JPEG', quality=84, optimize=True, progressive=True)
    return 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()

def main(src):
    files = {stem(f): os.path.join(src, f) for f in os.listdir(src)}
    need = {v for v in M.values() if v}
    falt = sorted(stem(v) for v in need if stem(v) not in files)
    if falt:
        print('Faltan', len(falt), 'fotos:'); [print('  ', x) for x in falt]; sys.exit(1)
    fn = R + 'hwseating.html'; s = open(fn, encoding='utf-8').read()
    mm = re.search(r'(<script id="imgdata" type="application/json">)(.*?)(</script>)', s, re.S)
    old = json.loads(mm.group(2)); new = []; idx_old = {}; idx_new = {}
    def card(m):
        blk = m.group(0); nombre = re.search(r'<div class="nombre">(.*?)</div>', blk).group(1)
        dam = M.get(nombre); im = re.search(r'data-i="(\d+)"', blk)
        if dam:
            k = stem(dam)
            if k not in idx_new: idx_new[k] = len(new); new.append(prep(files[k]))
            i = idx_new[k]
            if im: return blk.replace(im.group(0), f'data-i="{i}"', 1)
            return blk.replace('<div class="no-img">—</div>', f'<img data-i="{i}" alt="{nombre}" loading="lazy">', 1)
        if not im: return blk
        o = int(im.group(1))
        if o not in idx_old: idx_old[o] = len(new); new.append(old[o])
        return blk.replace(im.group(0), f'data-i="{idx_old[o]}"', 1)
    s2 = re.sub(r'<div id="p-[^"]+" class="card".*?<div class="dims">.*?</div>', card, s, flags=re.S)
    mm2 = re.search(r'(<script id="imgdata" type="application/json">)(.*?)(</script>)', s2, re.S)
    s2 = s2[:mm2.start(2)] + json.dumps(new) + s2[mm2.end(2):]
    open(fn, 'w', encoding='utf-8').write(s2)
    print(f'ok: {len(idx_new)} fotos whitesweep nuevas, {len(idx_old)} imágenes anteriores conservadas, {len(old)} → {len(new)} en total')

if __name__ == '__main__': main(sys.argv[1])
