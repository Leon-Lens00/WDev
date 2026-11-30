#!/usr/bin/env python3
"""v26e (27/11/2026): los tiles de Toys (Ashenvale) en el w3e, liberando tres huecos.

Leon: "intentemos" (liberar huecos para los tiles de Toys; v26d mostró que SetTerrainType no pasa de 16 tipos).
- Huecos: Ydrt (tierra de ciudad) y Ydtr (tierra áspera, caminos de la ciudad y Gold Port) pasan a Zdrt (tierra de
  Swamped); Yblm (mármol negro, 253 vértices) pasa a Ysqd (baldosas cuadradas).
- En sus posiciones (10, 11, 12) entran Adrt, Agrs y Adrg, en el orden relativo de Toys (Adrt < Agrs < Adrg).
- Recorte de Toys (vértices x 218..335, y 186..282; original x 41..158, y 0..96): Agrs, Adrg y Adrt vuelven a su tile;
  Adrd (que salía como Ydrt) va a Adrt. Agrd/Vgrs siguen en Vgrt, Alvd en Zvin y Arck en Vdrr. Sólo se cambia el
  vértice que sigue con el sustituto del pegado.
Cliffs, alturas, capas, pathing y el resto quedan igual.
Uso: tiles_v26e.py MAPA.w3e TOYS.w3e SALIDA.w3e
"""
import struct
import sys
from collections import Counter
from pathlib import Path


def cab(b):
    o = 13
    n = struct.unpack_from('<i', b, o)[0]
    t = [b[o + 4 + 4 * i:o + 8 + 4 * i].decode() for i in range(n)]
    to = o + 4
    o += 4 + 4 * n
    n = struct.unpack_from('<i', b, o)[0]
    o += 4 + 4 * n
    w, h = struct.unpack_from('<ii', b, o)
    return t, to, w, h, o + 16


b = bytearray(Path(sys.argv[1]).read_bytes())
g = Path(sys.argv[2]).read_bytes()
t, to, w, h, o = cab(b)
tg, _, wg, hg, og = cab(g)
assert t == ['Zdrt', 'Dlav', 'Zbks', 'Yrtl', 'Zsan', 'Vdrr', 'Yhdg', 'Zgrs', 'Zvin', 'Vgrt', 'Ydrt', 'Ydtr', 'Yblm',
             'Ybtl', 'Ysqd', 'Ygsb'] and (w, h) == (353, 449), t
I = {x: i for i, x in enumerate(t)}
antes = [b[o + 7 * i + 4] & 15 for i in range(w * h)]
SUST = {'Agrs': 'Zgrs', 'Adrg': 'Zgrs', 'Adrt': 'Zdrt', 'Adrd': 'Ydrt'}
NUEVO = {'Agrs': 'Agrs', 'Adrg': 'Adrg', 'Adrt': 'Adrt', 'Adrd': 'Adrt'}
fusion = {I['Ydrt']: I['Zdrt'], I['Ydtr']: I['Zdrt'], I['Yblm']: I['Ysqd']}
t2 = list(t)
t2[10:13] = ['Adrt', 'Agrs', 'Adrg']
J = {x: i for i, x in enumerate(t2)}
cuenta = Counter()
for i in range(w * h):
    k = antes[i]
    if k in fusion:
        b[o + 7 * i + 4] = (b[o + 7 * i + 4] & 0xF0) | fusion[k]
        cuenta['fusion ' + t[k]] += 1
respetados = 0
for y in range(97):
    for x in range(118):
        og_t = tg[g[og + 7 * (y * wg + 41 + x) + 4] & 15]
        if og_t not in SUST:
            continue
        i = (186 + y) * w + 218 + x
        if antes[i] != I[SUST[og_t]]:
            respetados += 1
            continue
        b[o + 7 * i + 4] = (b[o + 7 * i + 4] & 0xF0) | J[NUEVO[og_t]]
        cuenta['toys ' + og_t] += 1
for k, x in enumerate(t2):
    b[to + 4 * k:to + 4 * k + 4] = x.encode()
nuevo = Counter(t2[b[o + 7 * i + 4] & 15] for i in range(w * h))
assert all(nuevo[x] for x in t2), nuevo
Path(sys.argv[3]).write_bytes(bytes(b))
print('tiles', t2)
print(dict(cuenta), 'respetados', respetados)
print('uso', dict(nuevo))
