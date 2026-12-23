"""Prepara en /home/claude/mirror las páginas para el espejo en artifact (ver tools/artifact.json).
Copia todos los .html y aplica las variantes del espejo: andreuworld-lp.html sin iframe y con PDF en GitHub Pages;
allermuir-lp.html, hwseating-lp.html, buzzispace-lp.html, wemeet-lp.html, epure-lp.html y cappellini-lp.html sin botones Descargar. Uso: python3 tools/mirror_build.py [archivo.html ...]"""
import re, os, sys, glob, shutil
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
G = 'https://cdiazpapsa.github.io/catalogo-papsa/'
OUT = '/home/claude/mirror/'
os.makedirs(OUT, exist_ok=True)
fs = sys.argv[1:] or [os.path.basename(f) for f in glob.glob(R + '*.html')]
for f in fs:
    s = open(R + f, encoding='utf-8').read()
    if f == 'andreuworld-lp.html':
        s = re.sub(r'\s*<iframe class="lp-view"[^>]*></iframe>', '\n    <p class="pie-vigencia">Las listas de Andreu World se consultan en el sitio del catálogo (GitHub Pages): da clic en Abrir.</p>', s)
        s = re.sub(r'onclick="document.querySelector\(\'\.lp-view\'\)\.src=[^"]*"', '', s)
        s = re.sub(r'<a class="lp-btn lp-dl"[^>]*>Descargar</a>', '', s)
        s = s.replace('href="lp/andreuworld/', f'target="_blank" rel="noopener" href="{G}lp/andreuworld/')
    if f in ('allermuir-lp.html', 'hwseating-lp.html', 'buzzispace-lp.html', 'wemeet-lp.html', 'epure-lp.html', 'cappellini-lp.html'):
        s = re.sub(r'<a class="lp-btn lp-dl"[^>]*>Descargar</a>', '', s)
    open(OUT + f, 'w', encoding='utf-8').write(s)
print(len(fs), 'páginas en', OUT)
