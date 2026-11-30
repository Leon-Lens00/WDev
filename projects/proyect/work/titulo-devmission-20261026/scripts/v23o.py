#!/usr/bin/env python3
"""v23o (25/11/2026): voces de los peruchos al 65 % por muerte (Leon: "pongamosle 65%"; v23n 20 %).
La voz de la última muerte de la oleada sigue siendo siempre. Prueba: registros lat\\v23o-.
Uso: v23o.py ENTRADA_v23n.j SALIDA.j [prueba]
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
prueba = len(sys.argv) > 3 and sys.argv[3] == 'prueba'


def cambia(viejo, nuevo, veces=1):
    global src
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:120])
    src = src.replace(viejo, nuevo)


cambia('integer Peru_PROB= 20', 'integer Peru_PROB= 65')
if prueba:
    n = src.count('lat\\\\v23n-')
    assert n > 0
    cambia('lat\\\\v23n-', 'lat\\\\v23o-', n)
    cambia('v23n-don.txt', 'v23o-don.txt', src.count('v23n-don.txt'))
else:
    assert 'lat\\\\v23n-' not in src
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v23o', 'prueba' if prueba else 'normal')
