#!/usr/bin/env python3
"""v28f (30/11/2026), sobre v28e. Leon: "Ponle el tiempo de generación o acumulacion de proyectiles a 5 segundos".
- W activa 5 s (167 pasos; antes 15 s, 500).
Uso: v28f.py ENTRADA_V28E.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
viejo = ('    // v28e: 15 s en los que cada enemigo que mate suelta un espíritu que viene a orbitar (máx. 10).\r\n'
         '    set Fnx_WT[p] = 500\r\n').encode('utf-8').decode('latin-1')
nuevo = ('    // v28e: tiempo en el que cada enemigo que mate suelta un espíritu que viene a orbitar (máx. 10).\r\n'
         '    // v28f: 5 s (antes 15 s).\r\n'
         '    set Fnx_WT[p] = 167\r\n').encode('utf-8').decode('latin-1')
assert src.count(viejo) == 1
Path(sys.argv[2]).write_bytes(src.replace(viejo, nuevo).encode('latin-1'))
print('v28f: j listo')
