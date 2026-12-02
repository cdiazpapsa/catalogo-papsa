"""Reemplaza las imágenes de emeco.html por fotos whitesweep de emeco.net.

Uso: python3 tools/emeco_whitesweep.py <carpeta_con_jpgs>
La carpeta contiene c<N>.jpg, donde N es el orden de la tarjeta en emeco.html
(0 = primera tarjeta). Si la tarjeta ya tenía imagen se reemplaza su índice en
imgdata; si no tenía, se agrega una imagen nueva. Las demás se conservan.
"""
import base64, io, json, os, re, sys
from PIL import Image

SRC = sys.argv[1]
PAGE = os.path.join(os.path.dirname(__file__), '..', 'emeco.html')
h = open(PAGE, encoding='utf-8').read()
imgs = json.loads(re.search(r'<script id="imgdata" type="application/json">(.*?)</script>', h, re.S).group(1))
CARD = re.compile(r'(<div id="p-([^"]*)" class="card"[^>]*>\s*<div class="card-img">)(.*?)(</div>\s*<div class="card-body">)', re.S)
cards = list(CARD.finditer(h))

def enc(path):
    im = Image.open(path).convert('RGB')
    im.thumbnail((480, 480), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, 'JPEG', quality=82, optimize=True)
    return 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()

new_inner = {}
rep = add = 0
for f in os.listdir(SRC):
    m = re.fullmatch(r'c(\d+)\.jpg', f)
    if not m:
        continue
    c = cards[int(m.group(1))]
    di = re.search(r'data-i="(\d+)"', c.group(3))
    if di:
        imgs[int(di.group(1))] = enc(os.path.join(SRC, f)); rep += 1
    else:
        imgs.append(enc(os.path.join(SRC, f)))
        new_inner[c.start()] = '<img data-i="%d" alt="%s" loading="lazy">' % (len(imgs) - 1, c.group(2)); add += 1

out, pos = [], 0
for c in cards:
    if c.start() in new_inner:
        out += [h[pos:c.start(3)], new_inner[c.start()]]; pos = c.end(3)
out.append(h[pos:]); h = ''.join(out)
h = re.sub(r'(<script id="imgdata" type="application/json">).*?(</script>)',
           lambda mm: mm.group(1) + json.dumps(imgs) + mm.group(2), h, count=1, flags=re.S)
open(PAGE, 'w', encoding='utf-8').write(h)
print(f'reemplazadas {rep} · agregadas {add} · total imágenes {len(imgs)}')
