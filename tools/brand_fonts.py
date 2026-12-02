"""Aplica la tipografía Haworth (Dealer Co-Branding Playbook 2026) a todas las páginas del catálogo:
Founders Grotesk (texto), Founders Grotesk X-Condensed Bold (titular de portada) y Plantin (texto de apoyo).
Las fuentes viven en fonts/*.woff2 (subconjunto latino de los archivos del proyecto). Idempotente."""
import glob, os, re
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
LINKS = re.compile(r'<link rel="preconnect" href="https://fonts.googleapis.com">\s*<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\s*<link href="https://fonts.googleapis.com/css2\?[^"]*" rel="stylesheet">')
FACES = ('<style id="hw-fonts">'
 "@font-face{font-family:'Founders Grotesk';src:url('fonts/fg-reg.woff2') format('woff2');font-weight:100 450;font-display:swap}"
 "@font-face{font-family:'Founders Grotesk';src:url('fonts/fg-med.woff2') format('woff2');font-weight:451 900;font-display:swap}"
 "@font-face{font-family:'Founders Grotesk XCond';src:url('fonts/fg-xcb.woff2') format('woff2');font-weight:100 900;font-display:swap}"
 "@font-face{font-family:'Plantin MT Pro';src:url('fonts/plantin.woff2') format('woff2');font-weight:100 900;font-display:swap}"
 '</style>')
EXTRA = ('<style id="hw-type">'
 ".home-hero h1{font-family:'Founders Grotesk XCond','Founders Grotesk',sans-serif;font-weight:700;font-size:3rem;line-height:.95;text-transform:uppercase;letter-spacing:.01em}"
 ".home-hero p{font-family:'Plantin MT Pro',Century,Georgia,serif;font-size:1rem}"
 ".clave,.ficha-clave,.tier-sign,.card-tier{font-variant-numeric:tabular-nums}"
 '</style>')
n = 0
for f in sorted(glob.glob(R + '*.html')):
    s = open(f, encoding='utf-8').read(); o = s
    s = LINKS.sub(FACES, s) if 'id="hw-fonts"' not in s else s
    s = s.replace("--font: 'Libre Franklin', 'Franklin Gothic Medium', 'Segoe UI', sans-serif;", "--font: 'Founders Grotesk', 'Franklin Gothic Book', Arial, sans-serif;")
    s = s.replace("--font-mono: 'IBM Plex Mono', 'Consolas', monospace;", "--font-mono: 'Founders Grotesk', 'Franklin Gothic Book', Arial, sans-serif;")
    if 'id="hw-type"' not in s: s = s.replace('</head>', EXTRA + '\n</head>', 1)
    if s != o: open(f, 'w', encoding='utf-8').write(s); n += 1
print('páginas actualizadas:', n)
