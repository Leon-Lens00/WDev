#!/usr/bin/env python3
"""v30v-lan: la salida de lan_v30h…u con el registro renombrado (CustomMapData/lat/v30v-lan-j<id>.txt).
Uso: lan_v30v.py V30V_CON_LAN_V30U.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'Guia_Vis' in src and src.count('v30u-lan') == 3 and 'v30v-lan' not in src
src = src.replace('v30u-lan', 'v30v-lan')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v30v-lan listo')
