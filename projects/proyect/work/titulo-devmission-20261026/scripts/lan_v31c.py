#!/usr/bin/env python3
"""v31c-lan: la salida de lan_v30h…v31b con el registro renombrado (CustomMapData/lat/v31c-lan-j<id>.txt).
Uso: lan_v31c.py V31C_CON_LAN_V31B.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v31c:' in src and 'v31c-lan' not in src and src.count('v31b-lan') == 3
src = src.replace('v31b-lan', 'v31c-lan')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v31c-lan listo')
