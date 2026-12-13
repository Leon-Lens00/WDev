#!/usr/bin/env python3
"""v35c (09/12/2026), sobre v35b (y v35b-8): el script sólo cambia la marca de versión; los cambios están en las placas
de clic de la tienda (tienda_v35c.py).
Uso: v35c.py ENTRADA_V35B.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v35b:' in src and 'v35c:' not in src and len(sys.argv) == 3
a = 'v35b: capas a distinta profundidad.'
assert src.count(a) == 1
src = src.replace(a, a + ' v35c: placas de la tienda con White.blp a alfa 0,02.')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v35c: cambio de bytes', len(src.encode('latin-1')) - len(Path(sys.argv[1]).read_bytes()))
