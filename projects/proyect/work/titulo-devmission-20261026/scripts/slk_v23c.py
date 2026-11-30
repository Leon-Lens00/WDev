"""Lectores mínimos de SLK y *UnitFunc.txt de Classic 1.27b (v23c, 23/11/2026)."""
from pathlib import Path


def leer_slk(p):
    """{id de la primera columna: {cabecera: valor}}; las comillas se quitan."""
    filas, cur = {}, None
    for l in Path(p).read_text(encoding='latin-1').splitlines():
        if not l.startswith('C;'):
            continue
        x = k = None
        for part in l.split(';')[1:]:
            if part.startswith('X'):
                x = int(part[1:])
            elif part.startswith('Y'):
                cur = int(part[1:])
            elif part.startswith('K'):
                k = part[1:]
        if k is not None and k.startswith('"'):
            k = k[1:-1]
        filas.setdefault(cur, {})[x] = k
    hdr = filas.pop(1)
    out = {}
    for r in filas.values():
        d = {hdr[x]: v for x, v in r.items() if x in hdr}
        out[d.get(hdr[1])] = d
    return out


def leer_func(d):
    """{id: {clave: valor}} de todos los *UnitFunc.txt; la primera aparición de cada clave."""
    out, cur = {}, None
    for p in sorted(Path(d).glob('*UnitFunc.txt')):
        for l in p.read_text(encoding='latin-1').splitlines():
            l = l.strip()
            if l.startswith('[') and l.endswith(']'):
                cur = out.setdefault(l[1:-1], {})
            elif '=' in l and cur is not None and not l.startswith('//'):
                a, b = l.split('=', 1)
                cur.setdefault(a, b)
    return out
