#!/usr/bin/env python3
"""v30z-lan: la salida de lan_v30h…y con el registro renombrado (CustomMapData/lat/v30z-lan-j<id>.txt).
Uso: lan_v30x.py V30Y_CON_LAN_V30Y.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v30z:' in src and 'v30z-lan' not in src and src.count('v30y-lan') == 3
src = src.replace('v30y-lan', 'v30z-lan')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v30z-lan listo')
