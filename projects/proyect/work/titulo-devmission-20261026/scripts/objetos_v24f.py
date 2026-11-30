#!/usr/bin/env python3
"""v24f (25/11/2026): objetos.
- w3b: 'DX03'..'DX05', muestras circulares de los escenarios (ATtc copiado de D000, btxf war3mapImported\\EscCirculoN.blp,
  texturas_v24f.py).
- w3u: botín de la élite como unidades con Langosta (copias de 'dumi', como las bolsas de oro 'nbg0' de v18h), con
  modelos del juego (ItemData.slk de 1.27b) teñidos: 'nbv0' pote de vida (runicobject, verde) y 'nbm0' munición
  (CrystalShard, ámbar).
Uso: objetos_v24f.py DIR_ENTRADA DIR_SALIDA (war3map.w3b y war3map.w3u)
"""
from pathlib import Path
import struct, sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import parse, encode

src, dst = Path(sys.argv[1]), Path(sys.argv[2])
dst.mkdir(exist_ok=True)
Z = b'\0\0\0\0'

b = (src / 'war3map.w3b').read_bytes()
version, tablas = parse(b)
assert encode(version, tablas) == b
usados = {new for _, new, _ in tablas[0] + tablas[1]}
plantilla = next(r for r in tablas[1] if r[1] == b'D000')
for i in range(3):
    new = b'DX0%d' % (3 + i)
    assert new not in usados, new
    mods = []
    for mid, ty, v, _ in plantilla[2]:
        if mid == b'btxf':
            v = b'war3mapImported\\EscCirculo%d.blp' % i
        elif mid == b'bnam':
            v = b'EscCirculo%d' % i
        mods.append((mid, ty, v, new))
    tablas[1].append((b'ATtc', new, mods))
(dst / 'war3map.w3b').write_bytes(encode(version, tablas))

BOTIN = [('nbv0', 'Pote de vida', 'Objects\\InventoryItems\\runicobject\\runicobject.mdl', 1.3, (70, 255, 90)),
         ('nbm0', 'Municion', 'Objects\\InventoryItems\\CrystalShard\\CrystalShard.mdl', 1.4, (255, 190, 50))]
b = (src / 'war3map.w3u').read_bytes()
version, tablas = parse(b)
assert encode(version, tablas) == b
usados = {new.decode() for _, new, _ in tablas[0] + tablas[1]}
base, _, mods = next(r for r in tablas[1] if r[1] == b'dumi')
assert any(m[0] == b'uabi' and b'Aloc' in m[2] for m in mods), 'dumi sin Langosta'
for rid, nombre, modelo, esc, (r, g, bb) in BOTIN:
    assert rid not in usados, rid
    m = [x for x in mods if x[0] not in (b'umdl', b'unam', b'usca', b'uclr', b'uclg', b'uclb')]
    m += [(b'umdl', 3, modelo.encode(), Z), (b'unam', 3, nombre.encode(), Z), (b'usca', 1, struct.pack('<f', esc), Z),
          (b'uclr', 0, struct.pack('<i', r), Z), (b'uclg', 0, struct.pack('<i', g), Z), (b'uclb', 0, struct.pack('<i', bb), Z)]
    tablas[1].append((base, rid.encode(), m))
(dst / 'war3map.w3u').write_bytes(encode(version, tablas))
print('w3b: DX03-DX05; w3u: nbv0, nbm0')
