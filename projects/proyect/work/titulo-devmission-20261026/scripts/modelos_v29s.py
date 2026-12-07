#!/usr/bin/env python3
"""v29s (01/12/2026): modelos de sangre de Lob, de fuentes/v29s (copias sólo leídas; créditos en el plan).

- Copiados tal cual: Hemorrhage (Vinz) -> LobHemorragia, Blood Explosion (DeadEnd123) -> LobExplosion,
  UDeathRetextureBlood (Vadik29) -> LobUDeath, BloodCloud (Tirlititi) -> LobNube, BloodySplat Missile (NewbieMapper)
  -> LobGota, Blood Missile (NewbieMapper) -> LobMisil.
- Teñidos de rojo sangre (colores de partículas y cintas; en MDX van en orden RGB, comprobado con el fuego naranja de
  Phoenix_Missile y RedDragonMissile): Warmth (base del huevo del Fénix) -> LobSuelo y Phoenix_Missile (juego) ->
  LobOrbe.
Uso: modelos_v29s.py FUENTES SALIDA
"""
from pathlib import Path
import struct, sys

fu, out = Path(sys.argv[1]), Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)

COPIA = {'Hemorrhage.mdx': 'LobHemorragia.mdx', 'BloodExplosion.mdx': 'LobExplosion.mdx',
         'UDeathBlood.mdx': 'LobUDeath.mdx', 'BloodCloud.mdx': 'LobNube.mdx',
         'BloodySplatMissile.mdx': 'LobGota.mdx', 'BloodMissile.mdx': 'LobMisil.mdx'}
for a, b in COPIA.items():
    d = (fu / a).read_bytes()
    assert d[:8] == b'MDLXVERS' and struct.unpack_from('<I', d, 12)[0] == 800, a
    (out / b).write_bytes(d)


def chunks(b):
    o = 4
    while o < len(b):
        tag = b[o:o + 4]
        sz = struct.unpack_from('<I', b, o + 4)[0]
        yield tag, o + 8, sz
        o += 8 + sz
    assert o == len(b)


def rojo(b, ribb):
    """Colores de PRE2 (3 segmentos) y RIBB a rojo sangre; devuelve el modelo y cuántos cambió."""
    b = bytearray(b)
    n = 0
    for tag, s, sz in chunks(bytes(b)):
        p = s
        if tag == b'PRE2':
            while p < s + sz:
                inc, nodo = struct.unpack_from('<II', b, p)
                q = p + 4 + nodo + 32 + 16 + 8
                for k in range(3):
                    struct.pack_into('<3f', b, q + 12 * k, 1., 0.08, 0.06)
                n += 1
                p += inc
            assert p == s + sz
        elif tag == b'RIBB':
            while p < s + sz:
                inc, nodo = struct.unpack_from('<II', b, p)
                q = p + 4 + nodo + 12
                struct.pack_into('<3f', b, q, *ribb)
                n += 1
                p += inc
            assert p == s + sz
    return bytes(b), n


for a, b, nn in [('Warmth.mdx', 'LobSuelo.mdx', 7), ('Phoenix_Missile.mdx', 'LobOrbe.mdx', 7)]:
    d, n = rojo((fu / a).read_bytes(), (0.85, 0.02, 0.02))
    assert n == nn, (a, n)
    (out / b).write_bytes(d)
    print(b, n, 'emisores en rojo')
print('modelos v29s:', len(COPIA) + 2)
