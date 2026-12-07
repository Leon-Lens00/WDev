#!/usr/bin/env python3
"""v31l-lan: cadena LAN hasta lan_v31k renombrada a v31l-lan. Uso: lan_v31l.py ENTRADA.j SALIDA.j"""
import sys
from pathlib import Path
src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v31l:' in src and 'v31l-lan' not in src and src.count('v31k-lan') >= 3
Path(sys.argv[2]).write_bytes(src.replace('v31k-lan', 'v31l-lan').encode('latin-1'))
print('v31l-lan listo')
