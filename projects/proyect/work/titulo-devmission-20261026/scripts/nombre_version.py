#!/usr/bin/env python3
"""Desde v29l (01/12/2026), a pedido de Leon: "colocaras el nombre de version dentro de mapa del juego, que se pueda
ver en sus ambos apartado". Pone la versión en los dos textos que muestra el juego al elegir el mapa: el nombre
(STRING 1 del war3map.wts, el TRIGSTR_001 del w3i) y la descripción (STRING 3, TRIGSTR_003). Parte siempre del
texto original sin versión ("Proyect Dev Us"); si ya la lleva, la sustituye.
Uso: nombre_version.py ENTRADA.wts SALIDA.wts VERSION   (p. ej. v29l o v29l-prueba)
"""
import re
import sys
from pathlib import Path

ent, sal, ver = sys.argv[1:4]
assert re.fullmatch(r'v\d+[a-z]+(-[a-z0-9-]+)?', ver), ver
b = Path(ent).read_bytes()
bom = b.startswith(b'\xef\xbb\xbf')
t = b[3 if bom else 0:].decode('utf-8')
nl = '\r\n' if '\r\n' in t else '\n'


def campo(t, n, f):
    pat = re.compile(r'(STRING %d' % n + re.escape(nl) + r'\{' + re.escape(nl) + r')(.*?)(' + re.escape(nl) + r'\})', re.S)
    m = pat.search(t)
    assert m and len(pat.findall(t)) == 1, n
    return t[:m.start(2)] + f(m.group(2)) + t[m.end(2):]


t = campo(t, 1, lambda s: re.sub(r' v\d+[a-z]+(-[a-z0-9-]+)?$', '', s) + ' ' + ver)
t = campo(t, 3, lambda s: 'Versión ' + ver + '.' + nl + re.sub(r'^Versión v\S+\.\r?\n', '', s))
Path(sal).write_bytes((b'\xef\xbb\xbf' if bom else b'') + t.encode('utf-8'))
print('wts:', ver)
