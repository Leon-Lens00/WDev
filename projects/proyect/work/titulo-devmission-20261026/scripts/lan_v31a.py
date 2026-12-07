#!/usr/bin/env python3
"""v31a-lan: la salida de lan_v30h…z con el registro renombrado (CustomMapData/lat/v31a-lan-j<id>.txt).
Uso: lan_v30x.py V30Z_CON_LAN_V30Z.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v31a:' in src and 'v31a-lan' not in src and src.count('v30z-lan') == 3
src = src.replace('v30z-lan', 'v31a-lan')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v31a-lan listo')
