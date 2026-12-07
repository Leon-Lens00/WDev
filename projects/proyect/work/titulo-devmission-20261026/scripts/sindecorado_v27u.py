#!/usr/bin/env python3
"""v27u-sindecorado (30/11/2026): prueba de memoria. Leon: "genera una version sin arboles ni complementos colocados,
para medir a cuanto va". Deja war3map.doo sin doodads ni destructibles (0 piezas) y conserva la sección final de
piezas especiales del terreno (cuevas/rampas), que dependen de la malla. Sólo para medir; no es una entrega jugable.
Uso: sindecorado_v27u.py ENTRADA.doo SALIDA.doo
"""
import struct
import sys

b = open(sys.argv[1], 'rb').read()
assert b[:4] == b'W3do'
ver, sub, n = struct.unpack_from('<III', b, 4)
assert ver == 8, ver
i = 16
for _ in range(n):
    i += 38
    i += 4                                      # tabla de objetos al morir
    ns = struct.unpack_from('<i', b, i)[0]
    i += 4
    for _ in range(ns):
        m = struct.unpack_from('<i', b, i)[0]
        i += 4 + 8 * m
    i += 4                                      # número de creación
cola = b[i:]
sv, sn = struct.unpack_from('<ii', cola)
assert len(cola) == 8 + 16 * sn, (len(cola), sn)
open(sys.argv[2], 'wb').write(b[:4] + struct.pack('<III', ver, sub, 0) + cola)
print('quitadas %d piezas; quedan %d especiales' % (n, sn))
