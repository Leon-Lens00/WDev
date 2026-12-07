#!/usr/bin/env python3
"""v31h-lan: cadena LAN hasta lan_v31g renombrada a v31h-lan. Uso: lan_v31h.py ENTRADA.j SALIDA.j"""
import sys
from pathlib import Path
src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v31h:' in src and 'v31h-lan' not in src and src.count('v31g-lan') >= 3
Path(sys.argv[2]).write_bytes(src.replace('v31g-lan', 'v31h-lan').encode('latin-1'))
print('v31h-lan listo')
