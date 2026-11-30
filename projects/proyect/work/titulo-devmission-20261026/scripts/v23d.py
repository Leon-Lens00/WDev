#!/usr/bin/env python3
"""v23d (23/11/2026): medidas de la presentación del jefe para los modelos de pattack (v23c).

JefePres_Medidas pasa a los valores de medidas.json (jefe_pres_v23d.py, fórmula de v17i). En la prueba, los
registros pasan de lat\\v23c- a lat\\v23d-.
Uso: v23d.py ENTRADA.j SALIDA.j MEDIDAS.json [prueba]
"""
import json
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
med = json.loads(Path(sys.argv[3]).read_text())
prueba = len(sys.argv) > 4 and sys.argv[4] == 'prueba'
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')

i = src.index('function JefePres_Medidas takes nothing returns nothing\n')
fin = src.index('\nendfunction\n', i) + len('\nendfunction\n')
assert src[i:fin].count('    set JefePres_') == 27
cuerpo = 'function JefePres_Medidas takes nothing returns nothing\n'
cuerpo += '    // v23d: modelos de pattack (scripts/jefe_pres_v23d.py).\n'
for r in range(2, 11):
    d = med[str(r)]
    cuerpo += (f"    set JefePres_Escala[{r}] = {d['escala']:.4f}\n"
               f"    set JefePres_OX[{r}] = {d['ox']:.1f}\n"
               f"    set JefePres_OY[{r}] = {d['oy']:.1f}\n")
cuerpo += 'endfunction\n'
src = src[:i] + cuerpo + src[fin:]

if prueba:
    for a, b in (('lat\\\\v23c-', 'lat\\\\v23d-'), ('v23c-don.txt', 'v23d-don.txt')):
        src = src.replace(a, b)
    assert 'v23c-' not in src.replace('v23c-prueba', '')
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v23d', 'prueba' if prueba else 'normal')
