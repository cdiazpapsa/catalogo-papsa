"""Reemplaza las imágenes de allermuir.html por fotos whitesweep de allermuir.com.

Uso: python3 tools/allermuir_whitesweep.py <carpeta_con_jpgs>
La carpeta contiene <grupo>.jpg (descargados del sitio):
  i<N>.jpg      -> reemplaza el índice N de imgdata (todas las tarjetas que lo comparten)
  cp-<CLAVE>.jpg -> agrega imagen a la tarjeta p-<CLAVE> que no tenía foto
Donde no hay foto nueva se conserva la imagen original.
"""
import base64, io, json, os, re, sys
from PIL import Image

SRC = sys.argv[1]
PAGE = os.path.join(os.path.dirname(__file__), '..', 'allermuir.html')
h = open(PAGE, encoding='utf-8').read()
m = re.search(r'(<script id="imgdata" type="application/json">)(.*?)(</script>)', h, re.S)
imgs = json.loads(m.group(2))

def enc(path):
    im = Image.open(path).convert('RGB')
    im.thumbnail((480, 480), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, 'JPEG', quality=82, optimize=True)
    return 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()

rep = add = 0
for f in sorted(os.listdir(SRC)):
    if not f.endswith('.jpg'):
        continue
    k = f[:-4]
    if re.fullmatch(r'i\d+', k):
        imgs[int(k[1:])] = enc(os.path.join(SRC, f)); rep += 1
    elif k.startswith('cp-'):
        clave = k[3:]
        pat = re.compile(r'(<div id="p-' + re.escape(clave) + r'" class="card"[^>]*>\s*<div class="card-img">)<div class="no-img">—</div>')
        if pat.search(h):
            imgs.append(enc(os.path.join(SRC, f)))
            h = pat.sub(lambda mm: mm.group(1) + '<img data-i="%d" alt="%s" loading="lazy">' % (len(imgs) - 1, clave), h, 1)
            add += 1

h = h[:m.start()] + m.group(1) + json.dumps(imgs) + m.group(3) + h[m.end():] if False else \
    re.sub(r'(<script id="imgdata" type="application/json">).*?(</script>)',
           lambda mm: mm.group(1) + json.dumps(imgs) + mm.group(2), h, count=1, flags=re.S)
open(PAGE, 'w', encoding='utf-8').write(h)
print(f'reemplazadas {rep} · agregadas {add} · total imágenes {len(imgs)}')
