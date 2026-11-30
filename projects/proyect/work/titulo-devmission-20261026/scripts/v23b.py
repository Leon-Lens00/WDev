#!/usr/bin/env python3
"""v23b (23/11/2026): Refrescar ya no cuesta suerte.

Leon con v23a: "va bien, solo que ya no quitara la suerte". Her_Refrescar y ArmC_Refrescar sólo gastan un refresco.
Uso: v23b.py ENTRADA.j SALIDA.j [prueba]
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
prueba = len(sys.argv) > 3 and sys.argv[3] == 'prueba'
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:120])
    src = src.replace(viejo, nuevo)


cambia('    set Her_Suerte[p] = IMaxBJ(0, Her_Suerte[p] - 1)\n',
       '    // v23b: sin coste de suerte.\n', 2)
cambia('// v18y: quinta carta del paso del héroe: cambia las 4 cartas (cuesta 1 de suerte).\n',
       '// v18y: quinta carta del paso del héroe: cambia las 4 cartas. v23a: botón, 5 cartas. v23b: sin coste de suerte.\n')
if prueba:
    n = src.count('lat\\\\v23a-')
    assert n > 0
    cambia('lat\\\\v23a-', 'lat\\\\v23b-', n)
    cambia('v23a-don.txt', 'v23b-don.txt', src.count('v23a-don.txt'))
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v23b', 'prueba' if prueba else 'normal')
