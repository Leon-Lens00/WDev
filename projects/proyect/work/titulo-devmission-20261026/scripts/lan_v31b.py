#!/usr/bin/env python3
"""v31b-lan: la salida de lan_v30h…v31a con el registro renombrado (CustomMapData/lat/v31b-lan-j<id>.txt) y una línea
«entrada» con Ent_Log: jugadores preparados al entrar al mapa (j<id>, + si quedó dentro) y montaje del diálogo.
Uso: lan_v31b.py V31B_CON_LAN_V31A.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v31b:' in src and 'v31b-lan' not in src and src.count('v31a-lan') == 3
src = src.replace('v31a-lan', 'v31b-lan')
viejo = '    call Preload("guia" + Guia_Log)'
assert src.count(viejo) == 1
src = src.replace(viejo, '    call Preload("entrada" + Ent_Log)\r\n' + viejo if '\r\n' in src else '    call Preload("entrada" + Ent_Log)\n' + viejo)
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v31b-lan listo')
