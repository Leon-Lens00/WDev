#!/usr/bin/env python3
"""v31l (05/12/2026), sobre v31k: sólo marca de versión; el cambio está en el modelo (barras_v31l.py: barras encima de
todo y cifras juntas). Uso: v31l.py ENTRADA_V31K.j SALIDA.j"""
import sys
from pathlib import Path
src = Path(sys.argv[1]).read_bytes()
assert b'v31k:' in src and b'v31l:' not in src and b'Lan_Reg' not in src
nl = b'\r\n' if b'\r\n' in src else b'\n'
src = src.replace(b'globals' + nl, b'globals' + nl + b'// v31l: barras BarraC encima de todo y cifras juntas (modelo).' + nl, 1)
Path(sys.argv[2]).write_bytes(src)
print('v31l listo')
