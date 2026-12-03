"""Existencia real por (clave, PO) calculada desde las pestañas de detalle de los archivos de stock.

La hoja Stock Actual solo jala una celda de cada pestaña; si una salida quedó fuera del rango de la
fórmula, si el PO no está en Stock Actual o si la referencia apunta a otro bloque, la cifra publicada
no es la real. Aquí se suman TODAS las entradas y salidas de cada PO, sin depender de los rangos.

Formatos que reconoce:
  · Columnas por PO (Charles, James, ePure 2…): fila 1 = PO, fila 3 = clave (o PO), fila 4 = E/S.
  · Bloques por PO (Cajoneras, Portamonitores, Receptáculos…): fila con ENTRADAS = inicio de bloque,
    las filas siguientes con SALIDAS hasta el siguiente bloque. Un bloque cuya fórmula suma el stock de
    otro bloque (=(J6+H47)-…) se acumula al PO de ese bloque.
"""
import re
import openpyxl

PO_RE = re.compile(r'^[A-Z]{2,6}\d{4,6}-\d{1,3}$')


def _n(x):
    return x if isinstance(x, (int, float)) else 0


def _norm(v):
    return re.sub(r'\s+', ' ', str(v)).strip() if v is not None else ''


def real_por_po(path):
    wf = openpyxl.load_workbook(path)
    wv = openpyxl.load_workbook(path, data_only=True)
    out = {}       # (hoja, CLAVE, PO) -> cantidad real
    for ws in wf.worksheets:
        if 'stock actual' in ws.title.lower():
            continue
        v = wv[ws.title]
        maxc = min(ws.max_column, 160)
        # --- columnas por PO
        pares = [c for c in range(1, maxc + 1)
                 if re.match(r'=SUM\(\$?[A-Z]+\$?\d+:\$?[A-Z]+\$?\d+\)-SUM', str(ws.cell(2, c).value or ''))]
        if pares:
            for c in pares:
                a, b = _norm(v.cell(1, c).value), _norm(v.cell(3, c).value)
                po = a if PO_RE.match(a) else (b if PO_RE.match(b) else '')
                clave = b if b and not PO_RE.match(b) else ''
                if not clave:  # clave en la primera fila con entrada de esa columna
                    for r in range(5, ws.max_row + 1):
                        if _n(v.cell(r, c).value):
                            clave = _norm(v.cell(r, 6).value); break
                tot = sum(_n(v.cell(r, c).value) - _n(v.cell(r, c + 1).value) for r in range(5, ws.max_row + 1))
                if clave and po:
                    k = (ws.title.strip(), clave.upper(), po)
                    out[k] = out.get(k, 0) + tot
            continue
        # --- bloques por PO
        hdr = None
        for r in range(1, 15):
            vals = [_norm(ws.cell(r, c).value).upper() for c in range(1, maxc + 1)]
            if any(x.startswith('ENTRADA') for x in vals) and any(x.startswith('SALIDA') for x in vals):
                hdr = r
                E = [i + 1 for i, x in enumerate(vals) if x.startswith('ENTRADA')][0]
                S = [i + 1 for i, x in enumerate(vals) if x.startswith('SALIDA')][0]
                ST = ([i + 1 for i, x in enumerate(vals) if x.startswith('STOCK')] or [S + 1])[0]
                break
        if not hdr:
            continue
        starts = [r for r in range(hdr + 1, ws.max_row + 1) if ws.cell(r, E).value not in (None, '')]
        if not starts:
            continue
        clave_de, key_de = {}, {}
        for i, r in enumerate(starts):
            end = (starts[i + 1] - 1) if i + 1 < len(starts) else ws.max_row
            tot = _n(v.cell(r, E).value) - sum(_n(v.cell(x, S).value) for x in range(r, end + 1))
            f = str(ws.cell(r, ST).value or '')
            m = re.search(r'\b[A-Z]+(\d+)\s*\+', f)          # =(J6+H47)-… : continúa el bloque de la fila 6
            if m and int(m.group(1)) in key_de:
                k = key_de[int(m.group(1))]
            else:
                clave = _norm(v.cell(r, 3).value).upper() or clave_de.get('ult', '')
                po = _norm(v.cell(r, 2).value)
                k = (ws.title.strip(), clave, po)
                clave_de['ult'] = clave
            key_de[r] = k
            out[k] = out.get(k, 0) + tot
    return out


if __name__ == '__main__':
    import sys
    for k, q in sorted(real_por_po(sys.argv[1]).items()):
        if q:
            print(k, q)
