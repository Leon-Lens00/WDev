#!/usr/bin/env python3
"""v30y-lan: la salida de lan_v30h…x con el registro renombrado (CustomMapData/lat/v30y-lan-j<id>.txt).
Uso: lan_v30x.py V30X_CON_LAN_V30X.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v30y:' in src and 'v30y-lan' not in src and src.count('v30x-lan') == 3
src = src.replace('v30x-lan', 'v30y-lan')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v30y-lan listo')
