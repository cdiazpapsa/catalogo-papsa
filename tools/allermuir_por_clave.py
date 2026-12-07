"""Miniatura por CLAVE en allermuir.html (fotos de allermuir.com, fondo blanco).

Las tarjetas compartían una imagen por familia y no coincidían con la clave. Aquí cada tarjeta toma la foto de
SU clave (tools/allermuir_fotos/<CLAVE normalizada>.jpg, mapa en tools/allermuir_fotos.json; en allermuir.com los
códigos llevan guiones: MTE-OT02 = MTEOT02).
Si la clave no tiene foto propia se usa la de la clave hermana más parecida (mismo prefijo de familia; para Axis
Tables se prefiere el mismo remate SR/RC/BT y las alturas Counter/Bar toman la versión Meeting). Si tampoco hay,
se deja la imagen que ya tenía. Idempotente: se puede correr después de cualquier regeneración de allermuir.html.
Uso: python3 tools/allermuir_por_clave.py
"""
import base64, json, os, re, collections

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
FOT = R + 'tools/allermuir_fotos/'
KEYS = sorted(f[:-4] for f in os.listdir(FOT) if f.endswith('.jpg'))
KS = set(KEYS)
N = lambda s: re.sub(r'[^A-Z0-9]', '', s.upper())


def foto_para(clave):
    n = N(clave)
    if n in KS: return n, 'exacta'
    alt = [n]
    for a, b in (('ATCH', 'ATD'), ('ATP', 'ATD'), ('ATC', 'ATD'), ('ATB', 'ATD')):
        if n.startswith(a) and not n.startswith('ATPA'): alt.append(b + n[len(a):])
    for cand in alt:
        if cand in KS: return cand, 'hermana'
    lead = re.match(r'[A-Z]*', n).group(0)
    minl = max(3, len(lead) + (1 if len(lead) <= 2 else 0))
    suf = (re.search(r'[A-Z]+$', n) or [''])[0]
    for cand in alt:
        lead_c = re.match(r'[A-Z]*', cand).group(0)
        for L in range(len(cand) - 1, minl - 1, -1):
            pool = [k for k in KEYS if k.startswith(cand[:L]) and re.match(r'[A-Z]*', k).group(0) == lead_c]
            if pool:
                same = [k for k in pool if suf and k.endswith(suf)]
                return (same or pool)[0], 'hermana'
    return None, None


def main():
    p = R + 'allermuir.html'
    h = open(p, encoding='utf-8').read()
    m = re.search(r'(<script id="imgdata" type="application/json">)(.*?)(</script>)', h, re.S)
    old = json.loads(m.group(2))
    new, idx_old, idx_key = [], {}, {}
    stats = collections.Counter()

    def img_old(i):
        if i not in idx_old: new.append(old[i]); idx_old[i] = len(new) - 1
        return idx_old[i]

    def img_key(k):
        if k not in idx_key:
            new.append('data:image/jpeg;base64,' + base64.b64encode(open(FOT + k + '.jpg', 'rb').read()).decode())
            idx_key[k] = len(new) - 1
        return idx_key[k]

    def fix(mm):
        blk = mm.group(0)
        clave = re.search(r'class="clave">([^<]*)<', blk).group(1)
        k, tipo = foto_para(clave)
        cur = re.search(r'<img data-i="(\d+)"', blk)
        if k:
            i = img_key(k); stats[tipo] += 1
        elif cur:
            i = img_old(int(cur.group(1))); stats['sin foto (se conserva)'] += 1
        else:
            stats['sin imagen'] += 1; return blk
        tag = f'<img data-i="{i}" alt="{clave}" loading="lazy">'
        if cur: return re.sub(r'<img data-i="\d+"[^>]*>', tag, blk, count=1)
        return blk.replace('<div class="no-img">—</div>', tag, 1)

    h = re.sub(r'<div id="p-[^"]*" class="card[^"]*"[^>]*>\s*<div class="card-img">.*?</div>\s*<div class="card-body">.*?class="clave">[^<]*<',
               fix, h, flags=re.S)
    h = re.sub(r'(<script id="imgdata" type="application/json">).*?(</script>)', lambda x: x.group(1) + json.dumps(new) + x.group(2), h, count=1, flags=re.S)
    open(p, 'w', encoding='utf-8').write(h)
    print('allermuir.html:', dict(stats), '· imágenes', len(old), '→', len(new))


if __name__ == '__main__':
    main()
