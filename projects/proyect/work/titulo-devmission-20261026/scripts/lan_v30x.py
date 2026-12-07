#!/usr/bin/env python3
"""v30x-lan: la salida de lan_v30h…v con el registro renombrado (CustomMapData/lat/v30x-lan-j<id>.txt).
Uso: lan_v30x.py V30W_CON_LAN_V30V.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v30x:' in src and 'v30x-lan' not in src and src.count('v30w-lan') == 3
src = src.replace('v30w-lan', 'v30x-lan')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v30x-lan listo')
