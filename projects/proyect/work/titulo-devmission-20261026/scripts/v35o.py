#!/usr/bin/env python3
"""v35o (09/12/2026), sobre v35n (y v35n-8, v35n-pistas): vida de los jefes a 1,85 / 3 (objetos_v35o.py). El script
sólo cambia la marca de versión y el comentario de Jefe_NJ.
Uso: v35o.py ENTRADA.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v35n:' in src and 'v35o' not in src and len(sys.argv) == 3


def r(a, b, n=1):
    global src
    assert src.count(a) == n, (src.count(a), a[:120])
    src = src.replace(a, b)


r('// v33p: jefes por wave (3; la Torre sigue con 2).\n', '// v33p: jefes por wave (3; la Torre sigue con 2).\n'
  '// v35o: con 3 jefes, cada uno tiene 1,85 / 3 de la vida de antes en el w3u (los 3 suman 1,85 jefes); la Torre no.\n')
a = ' v35n: el tema suena desde la llegada.'
r(a, a + ' v35o: vida de los jefes a 1,85 / 3.')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v35o: cambio de bytes', len(src.encode('latin-1')) - len(Path(sys.argv[1]).read_bytes()))
