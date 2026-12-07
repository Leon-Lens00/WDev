#!/usr/bin/env python3
"""v31j-lan: cadena LAN hasta lan_v31i renombrada a v31j-lan. Uso: lan_v31j.py ENTRADA.j SALIDA.j"""
import sys
from pathlib import Path
src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v31j:' in src and 'v31j-lan' not in src and src.count('v31i-lan') >= 3
Path(sys.argv[2]).write_bytes(src.replace('v31i-lan', 'v31j-lan').encode('latin-1'))
print('v31j-lan listo')
