#!/usr/bin/env python3
"""v26p (27/11/2026): borde este de la selva Zandalari abierto de X 25120 a 25536.

Leon: el pasillo del borde este (bajo el arco de roca, al norte del puente colgante) no dejaba pasar. zandalari_v26m.py
copió el paso de la plantilla sólo dentro de su área jugable (hasta X 25120) y cerró el resto del recorte (v | 14). La
plantilla sigue siendo caminable hasta su propia línea de bloqueadores (LOSBlocker, X ~25410-25540), así que ese
pasillo quedaba cortado donde sus bloqueadores tocan el borde (Y -17100..-17350). Aquí las subcasillas de X 25120..25536
dentro del Y jugable toman el valor de la plantilla; de 25536 al final del recorte (25600) siguen cerradas.
El editor no lo mostraba porque recalcula el paso desde los doodads; el juego usa el war3map.wpm.
Uso: selva_borde_v26p.py WPM_MAPA WPM_PLANTILLA ZANDALARI_JSON SALIDA
"""
import json
import sys
from pathlib import Path
from struct import unpack_from

wpm = bytearray(Path(sys.argv[1]).read_bytes())
tpl = Path(sys.argv[2]).read_bytes()
z = json.loads(Path(sys.argv[3]).read_text())['selva']
W, H = unpack_from('<II', wpm, 8)
TW, TH = unpack_from('<II', tpl, 8)
assert (W, H) == (352 * 4, 448 * 4) and (TW, TH) == (512, 768)
OX, OY, SX, SY = -15360, -31744, -8192, -12288          # origen del mapa y de la plantilla (w3e)
DX, DY = int(z['DX']), int(z['DY'])
X0, X1 = 25120, 25536
Y0, Y1 = z['jugable'][1], z['jugable'][3]
assert z['jugable'][2] == X0 and X1 < z['zona'][2]
cambiadas = abiertas = 0
for y in range(int(Y0), int(Y1), 32):
    for x in range(X0, X1, 32):
        k = 16 + ((y - OY) // 32) * W + (x - OX) // 32
        t = tpl[16 + ((y - DY - SY) // 32) * TW + (x - DX - SX) // 32]
        assert wpm[k] == t | 14, (x, y)                    # lo que dejó zandalari_v26m.py
        if wpm[k] != t:
            wpm[k] = t
            cambiadas += 1
            abiertas += not t & 2
Path(sys.argv[4]).write_bytes(bytes(wpm))
print(json.dumps({'franja': [X0, Y0, X1, Y1], 'cambiadas': cambiadas, 'caminables': abiertas}))
