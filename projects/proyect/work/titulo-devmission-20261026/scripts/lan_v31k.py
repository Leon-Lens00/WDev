#!/usr/bin/env python3
"""v31k-lan: cadena LAN hasta lan_v31j renombrada a v31k-lan. Uso: lan_v31k.py ENTRADA.j SALIDA.j"""
import sys
from pathlib import Path
src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v31k:' in src and 'v31k-lan' not in src and src.count('v31j-lan') >= 3
Path(sys.argv[2]).write_bytes(src.replace('v31j-lan', 'v31k-lan').encode('latin-1'))
print('v31k-lan listo')
