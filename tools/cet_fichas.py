"""Ficha "Ajustes a elegir" de las tarjetas agrupadas de Haworth Seating, generada de tools/cet_haworth.json
(los mismos ajustes que la Entrada de Proyecto). Marca con * cada opción que incrementa el precio.
Uso: python3 -I tools/cet_fichas.py"""
import re, json, html, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAM = {f['id']: f for f in json.load(open(f'{R}/tools/cet_haworth.json'))['cet']}
# tarjeta -> (familia, tipos que cubre)
MAP = {'S2TC': ('zody-ii', ['chair']), 'S2TD': ('zody-ii', ['dp']), 'S2TS': ('zody-ii', ['stool']),
       'S2UC': ('zody-lx', ['chair']), 'S2UD': ('zody-lx', ['dp']), 'S2US': ('zody-lx', ['stool']),
       'SZT': ('zody', ['chair']), 'SZTC': ('zody', ['stool']), 'SZG-22-1': ('zody-side', ['sled']), 'SZG-22-1-2': ('zody-side', ['4legs']),
       'SFT': ('fern', ['task', 'exec']), 'SFS': ('fern', ['stool']), 'SCT': ('very-task', ['chair']), 'SCTC': ('very-task', ['stool']),
       'SCC': ('very-conf', ['chair']), 'SCF': ('very-conf', ['stool']),
       'SCH': ('very-side', ['wire']), 'SCS': ('very-side', ['side']), 'SCM': ('very-side', ['seminar']),
       'SJT': ('soji', ['chair']), 'SJTX': ('soji', ['xl']), 'SJTC': ('soji', ['stool'])}
GN = {'zody-ii': 'Grado a cotizar según el material de Seat y Back.', 'zody-lx': 'Grado a cotizar según el material de Seat y Back.',
      'zody': 'Grado a cotizar según el material de Surface y del respaldo (malla o knit).', 'zody-side': 'Grado a cotizar según el material de asiento y respaldo.',
      'fern': 'Grado a cotizar según el material del asiento (tela o piel).', 'very-task': 'Grado a cotizar según el material del asiento y del back jacket.',
      'very-conf': 'Grado a cotizar según el material de los pads.', 'very-side': 'Grado a cotizar según el material de los pads.',
      'soji': 'Grado a cotizar según el material de Seat y Back (Knit no lleva grado).'}
S = ' *'
def up(r, v): return (r.get('add') is True and v is True) or (isinstance(r.get('add'), list) and v in r['add'])
def ops(f, r, t):
    if r['k'] == 'base':
        tp = next(x for x in f['tipos'] if x['id'] == t); lab = r.get('labels', {})
        codes = [c for c, _ in tp.get('base', [])]; add = {c: a for c, a in tp.get('base', [])}
        if r.get('libre'):
            ordt = (r.get('orderT') or {}).get(t) or r.get('order') or list(lab)
            codes = ordt
        elif r.get('order'): codes = sorted(codes, key=lambda c: r['order'].index(c) if c in r['order'] else 99)
        return [lab.get(c, c) + (S if add.get(c) else '') for c in codes]
    o = (r.get('opsT') or {}).get(t) or r.get('ops') or []
    return [v + (S if up(r, v) else '') for v in o]
def feats(fid, tipos):
    f = FAM[fid]; lines = []; opc = []
    if len(tipos) > 1: lines.append(('Modelo', ' · '.join(x['l'] for x in f['tipos'] if x['id'] in tipos)))
    for r in f['rows']:
        if r.get('tipos') and not any(t in r['tipos'] for t in tipos): continue
        t = next(t for t in tipos if not r.get('tipos') or t in r['tipos'])
        if r['k'] == 'chk': opc.append(r['l'] + (S if r.get('add') is True else '')); continue
        if r['k'] == 'gonly': lines.append((r['l'], (r.get('vl') or '') + ' (grado)')); continue
        lines.append((r['l'], ' · '.join(ops(f, r, t))))
    if opc: lines.append(('Opcionales', ' · '.join(opc)))
    if f.get('apilable'): lines.append(('Apilable', 'Sí'))
    li = ''.join(f'<li><span>{html.escape(k)}</span>{html.escape(v)}</li>' for k, v in lines)
    return f'<div class="feats"><b>Ajustes a elegir</b><ul>{li}</ul><div class="gn">{GN[fid]} * La opción incrementa el precio.</div></div>'
fn = f'{R}/hwseating.html'; s = open(fn).read(); n = 0
for cid, (fid, tipos) in MAP.items():
    m = re.search(r'(<div id="p-' + re.escape(cid) + r'" class="card cetcard".*?)<div class="feats">.*?</div></div>', s, re.S)
    if not m: print('sin tarjeta', cid); continue
    s = s[:m.start()] + m.group(1) + feats(fid, tipos) + s[m.end():]; n += 1
open(fn, 'w').write(s); print('fichas', n)
