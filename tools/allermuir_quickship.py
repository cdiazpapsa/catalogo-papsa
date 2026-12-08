"""Marca Quickship en allermuir.html (idempotente).

Lee tools/allermuir_quickship.json (claves de la guía Allermuir NA Quickship) y a cada tarjeta con esa clave:
  · le pone la etiqueta «Quickship» junto a la familia y data-qs="1";
  · agrega al inicio de su ficha el aviso con check «✓ Quickship · envío en 15 días hábiles…»;
  · agrega el botón «Solo Quickship» junto al buscador para filtrar;
  · suma «quickship» al texto de búsqueda de la portada para esas claves.
No crea otra lista de precios: son los mismos modelos y claves (cambian solo los acabados disponibles).
Correr después de cualquier regeneración de allermuir.html. Uso: python3 tools/allermuir_quickship.py
"""
import json, os, re

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
Q = json.load(open(R + 'tools/allermuir_quickship.json', encoding='utf-8'))
QS = set(Q['claves'])
CHECK = (f'<div class="qs-check"><span class="qs-ic">✓</span><span><span class="qs-t">Quickship</span> · envío en {Q["envio"]} con los acabados del programa '
         '(otros acabados en tiempo estándar; cantidad máxima por pedido según la guía Quickship).</span></div>')
CSS = ('<style id="qs-css">.card .qs-badge,.qs-badge{display:inline-block!important;width:auto!important;align-self:flex-start;justify-self:start;margin:3px 0 2px;padding:1px 6px;font-size:.62rem;font-weight:700;letter-spacing:.04em;'
       'text-transform:uppercase;color:#fff;background:#006B66;vertical-align:middle}'
       '.qs-check{display:flex;gap:8px;align-items:flex-start;margin:0 0 10px;padding:8px 10px;background:#E6F0EF;color:#006B66;font-size:.8rem}'
       '.qs-t{font-weight:700}.qs-ic{display:inline-flex;align-items:center;justify-content:center;flex:0 0 18px;height:18px;border-radius:50%;background:#006B66;color:#fff;font-size:.7rem}'
       '#qs-toggle{margin-left:8px;padding:6px 10px;border:1px solid #006B66;background:#fff;color:#006B66;font:inherit;font-size:.78rem;font-weight:600;cursor:pointer;white-space:nowrap}'
       '#qs-toggle.on{background:#006B66;color:#fff}</style>')
JS = ('<script id="qs-js">(function(){var base=window.filterCards;window._qs=false;'
      'var RX=/quick[\\s\\-_]*ship/gi;'
      'window.filterCards=function(){var inp=document.getElementById("search"),orig=inp?inp.value:"",hit=!!orig.match(RX);'
      'if(hit)inp.value=orig.replace(RX," ").replace(/\\s+/g," ").trim();base();if(hit)inp.value=orig;'
      'if(!window._qs&&!hit)return;var v=0;'
      'document.querySelectorAll(".card").forEach(function(c){if(c.style.display!=="none"&&!c.dataset.qs)c.style.display="none";if(c.style.display!=="none")v++;});'
      'document.getElementById("result-count").textContent=v+" Quickship";'
      'document.querySelectorAll(".section").forEach(function(s){s.style.display=s.querySelector(\'.card:not([style*="none"])\')?"":"none";});};'
      'var b=document.getElementById("qs-toggle");if(b)b.addEventListener("click",function(){window._qs=!window._qs;b.classList.toggle("on",window._qs);window.filterCards();});'
      'if(location.hash==="#quickship"&&b)b.click();else{var si=document.getElementById("search");if(si&&si.value)window.filterCards();}})();</script>')

# portada: «quick ship», «Quick-Ship», etc. se buscan como «quickship»
IDXJS = ('<script id="qs-idx">(function(){var g=window.buscarGlobal;if(!g)return;window.buscarGlobal=function(){'
         'var i=document.getElementById("search");if(i){var n=i.value.replace(/quick[\\s\\-_]+ship/gi,"quickship");if(n!==i.value)i.value=n;}g();};})();</script>')


def main():
    p = R + 'allermuir.html'
    h = open(p, encoding='utf-8').read()
    # limpiar una corrida anterior
    h = re.sub(r'<span class="qs-badge">Quickship</span>', '', h)
    h = re.sub(r'<div class="qs-check">.*?Quickship\)\.</span></div>', '', h)
    h = h.replace(' data-qs="1"', '')
    h = re.sub(r'<style id="qs-css">.*?</style>', '', h, flags=re.S)
    h = re.sub(r'<script id="qs-js">.*?</script>', '', h, flags=re.S)
    h = re.sub(r'<button id="qs-toggle"[^>]*>.*?</button>', '', h, flags=re.S)
    n = 0
    def fix(m):
        nonlocal n
        blk = m.group(0)
        clave = re.search(r'class="clave">([^<]*)<', blk).group(1)
        if clave not in QS: return blk
        n += 1
        blk = blk.replace('class="card"', 'class="card" data-qs="1"', 1)
        blk = re.sub(r'(<span class="grupo-badge[^"]*">[^<]*</span>)', r'\1<span class="qs-badge">Quickship</span>', blk, count=1)
        if '<div class="feats">' in blk:
            blk = blk.replace('<div class="feats">', '<div class="feats">' + CHECK, 1)
        else:
            blk = blk.replace('<div class="dims">', '<div class="feats">' + CHECK + '</div><div class="dims">', 1)
        return blk
    h = re.sub(r'<div id="p-[^"]*" class="card"[^>]*>.*?\n        </div>', fix, h, flags=re.S)
    h = h.replace('<span id="result-count"></span>', '<button id="qs-toggle" title="Mostrar solo modelos Quickship">✓ Solo Quickship</button><span id="result-count"></span>', 1)
    h = h.replace('</head>', CSS + '</head>', 1)
    h = h.replace('</body>', JS + '</body>', 1)
    open(p, 'w', encoding='utf-8').write(h)
    # portada: «quickship» en el texto de búsqueda de esas claves
    ip = R + 'index.html'; s = open(ip, encoding='utf-8').read()
    s = s.replace(' quickship"', '"')
    k = 0
    def fx(m):
        nonlocal k
        if m.group(2) in QS_IDS: k += 1; return m.group(1) + m.group(3)[:-1] + ' quickship"'
        return m.group(0)
    QS_IDS = set(re.findall(r'<div id="(p-[^"]*)" class="card" data-qs="1"', h))
    s = re.sub(r'(\{"p": "ALLERMUIR", "id": "(p-[^"]*)", "t": )("(?:[^"\\]|\\.)*")', fx, s)
    s = re.sub(r'<script id="qs-idx">.*?</script>', '', s, flags=re.S)
    s = s.replace('</body>', IDXJS + '</body>', 1)
    open(ip, 'w', encoding='utf-8').write(s)
    print(f'allermuir.html: {n} tarjetas Quickship de {len(QS)} claves · portada: {k} entradas')


if __name__ == '__main__':
    main()
