#!/usr/bin/env python3
"""v30w-lan: la salida de lan_v30h…v con el registro renombrado (CustomMapData/lat/v30w-lan-j<id>.txt).
Uso: lan_v30w.py V30W_CON_LAN_V30V.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert ('v30w:' in src or 'v30x:' in src) and 'v30w-lan' not in src and src.count('v30v-lan') == 3
src = src.replace('v30v-lan', 'v30w-lan')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v30w-lan listo')
