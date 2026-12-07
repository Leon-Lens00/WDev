#!/usr/bin/env python3
"""v31m-lan: cadena LAN hasta lan_v31l renombrada a v31m-lan. Uso: lan_v31m.py ENTRADA.j SALIDA.j"""
import sys
from pathlib import Path
src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v31m:' in src and 'v31m-lan' not in src and src.count('v31l-lan') >= 3
Path(sys.argv[2]).write_bytes(src.replace('v31l-lan', 'v31m-lan').encode('latin-1'))
print('v31m-lan listo')
