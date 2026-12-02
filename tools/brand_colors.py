"""Alinea todos los colores del sitio a la paleta oficial Haworth (Color Codes 2026).
Cualquier hex fuera de la paleta se reemplaza por el color oficial más cercano dentro de su rol
(fondos claros → tints; textos/acentos oscuros → deep/dark). Uso: python3 tools/brand_colors.py"""
import re, glob, os, json
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
PAL = {'Deep Red':'601E2B','Deep Blue':'003054','Deep Green':'0E4840','Deep Terracotta':'963928','Petrol Black':'001D34',
 'Gray Black':'2D2A2B','Dark Petrol':'4D6171','Dark Grey':'4E4E4E','Medium Petrol':'BFC6CC','Medium Grey':'B3B3B3',
 'Medium Cream':'E7DFB7','Petrol Tint':'DFE2E5','Grey Tint':'E6E7E8','Cream Tint':'F2EFDE','Light Cream Tint':'F9F7EE',
 'Light Grey Tint':'F1F2F2','Bright Red':'E51938','Dark Red':'A12A3F','Dark Blue':'004A78','Dark Green':'006B66',
 'Dark Terracotta':'DA5B2B','Medium Red':'CF939E','Medium Blue':'7DA4BB','Medium Green':'80B5B2','Bright Blue':'00A2E1',
 'Bright Orange':'F58233','Bright Green':'65C296','Bright Yellow':'F9CE64','Bright Blue Tint':'C0E7F6',
 'Bright Orange Tint':'FCE0CC','Bright Green Tint':'D8EEE3','Bright Yellow Tint':'FEF0D3','Medium Bright Blue':'80D0EE',
 'Medium Bright Orange':'FAC098','Medium Bright Green':'B2E0CA','Medium Bright Yellow':'FCE4AE','Medium Terracotta':'ECAD95',
 'Red Tint':'F3E4E7','Blue Tint':'DFE8EE','Green Tint':'DFECEB','Terracotta Tint':'FAEAE4','White':'FFFFFF'}
OFF = set(PAL.values())
LIGHT = {k:v for k,v in PAL.items() if 'Tint' in k or k in ('White',)}
DARK = {k:v for k,v in PAL.items() if k.split()[0] in ('Deep','Dark','Petrol','Gray')}
FIXED = {  # decisiones por rol (variables base del sitio)
 'F5F5F3':'F1F2F2',  # --bg → Light Grey Tint
 'DDDBD4':'DFE2E5',  # --border → Petrol Tint
 '3A4A58':'4D6171',  # --text-mid → Dark Petrol
 '7A8896':'4D6171',  # --text-lo → Dark Petrol
 'C4122D':'A12A3F',  # hover de botón rojo → Dark Red
 'CFE3F0':'C0E7F6',  # texto claro sobre petrol → Bright Blue Tint
 '4A5560':'4D6171',  # notas → Dark Petrol
 'A4501E':'963928',  # signo de Especiales → Deep Terracotta
}
def rgb(h): return tuple(int(h[i:i+2],16) for i in (0,2,4))
def lum(h): r,g,b = rgb(h); return .2126*r+.7152*g+.0722*b
def near(h, pool):
    r = rgb(h); return min(pool.values(), key=lambda v: sum((a-b)**2 for a,b in zip(r, rgb(v))))
def target(h):
    if h in OFF: return h
    if h in FIXED: return FIXED[h]
    return near(h, LIGHT if lum(h) > 150 else DARK)
changes = {}
for f in sorted(glob.glob(R + '*.html')):
    t = open(f).read()
    parts = re.split(r'(<script id="(?:imgdata|idx)"[^>]*>.*?</script>)', t, flags=re.S)
    def fix(m):
        h = m.group(1).upper()
        if len(h) == 3: h = ''.join(c*2 for c in h)
        n = target(h)
        if n != h: changes[h] = n
        return '#' + n if n != h else m.group(0)
    for i in range(0, len(parts), 2):
        parts[i] = re.sub(r'#([0-9A-Fa-f]{6}|[0-9A-Fa-f]{3})\b(?![0-9A-Za-z_-])', fix, parts[i])
    nt = ''.join(parts)
    if nt != t: open(f, 'w').write(nt)
inv = {v:k for k,v in PAL.items()}
for k, v in sorted(changes.items()): print(f'#{k} → #{v} {inv[v]}')
