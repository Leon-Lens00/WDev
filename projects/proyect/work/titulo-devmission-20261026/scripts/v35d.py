#!/usr/bin/env python3
"""v35d (09/12/2026), sobre v35c (y v35c-8): el script sólo cambia la marca de versión; los cambios están en las placas
de clic y TitleHit.blp (tienda_v35d.py).
Uso: v35d.py ENTRADA_V35B.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v35c:' in src and 'v35d:' not in src and len(sys.argv) == 3
a = 'v35c: placas de la tienda con White.blp a alfa 0,02.'
assert src.count(a) == 1
src = src.replace(a, a + ' v35d: placas con TitleHit.blp blanco a alfa 3/255 y GeosetAnim a 1.')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v35d: cambio de bytes', len(src.encode('latin-1')) - len(Path(sys.argv[1]).read_bytes()))
