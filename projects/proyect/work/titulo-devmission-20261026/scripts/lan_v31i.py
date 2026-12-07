#!/usr/bin/env python3
"""v31i-lan: cadena LAN hasta lan_v31h renombrada a v31i-lan. Uso: lan_v31i.py ENTRADA.j SALIDA.j"""
import sys
from pathlib import Path
src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v31i:' in src and 'v31i-lan' not in src and src.count('v31h-lan') >= 3
Path(sys.argv[2]).write_bytes(src.replace('v31h-lan', 'v31i-lan').encode('latin-1'))
print('v31i-lan listo')
