#!/usr/bin/env python3
"""v30k (03/12/2026): unidades nuevas del Rush (w3u) e iconos de misiones y de la tabla de resultados (w3b).

w3u (copias de la bolsa 'nbg0', base hfoo; modelos del propio juego, sin imports):
- 'nDS0' Cristal de Evo (CrystalShard, azul) para la misión larga; 'nDS1' Muestra de Evo (Glyph, verde) para la
  misión Muestras. Siguen con Amrf/Aloc/Avul como las bolsas.
- 'nDB0' Barriles de natilla (BarrelsUnit0) y 'nDB1' Tambor de guerra (TaurenTotem): objetivos de Destruir, 1500 de
  vida, sin moverse ni atacar, seleccionables.
- 'nDP0' Fuente de vida (FountainOfHealth), 'nDP1' Cofre del capitán (TreasureChest), 'nDP2' Fuente del ritual
  (FountainOfMana): objetivo de Proteger, 4000 de vida.
w3b: iconos 'DMB4'-'DMBA' (copias de 'DC00') y 'DSP6' (copia de 'DSP4' con PuntTablaRush.blp).
Uso: objetos_v30k.py IN_W3U OUT_W3U IN_W3B OUT_W3B
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import parse, encode

w3u_in, w3u_out, w3b_in, w3b_out = sys.argv[1:5]
Z = b'\x00\x00\x00\x00'
TIPO = {'uabi': 3, 'uico': 3, 'umdl': 3, 'unam': 3, 'usca': 1, 'ussc': 1, 'ucol': 2, 'uhpm': 0, 'umvs': 0,
        'uclr': 0, 'uclg': 0, 'uclb': 0, 'udef': 2}


def valor(ty, v):
    if ty == 3:
        return v.encode('utf-8')
    if ty == 0:
        return struct.pack('<i', v)
    return struct.pack('<f', v)


BTN = 'ReplaceableTextures\\CommandButtons\\BTN{}.blp'
OBJ = 'ReplaceableTextures\\CommandButtons\\BTN{}.blp'
UNIDADES = {
    'nDS0': dict(umdl='Objects\\InventoryItems\\CrystalShard\\CrystalShard.mdl', unam='Cristal de Evo', usca=2.2,
                 uclr=140, uclg=200, uclb=255),
    'nDS1': dict(umdl='Objects\\InventoryItems\\Glyph\\Glyph.mdl', unam='Muestra de Evo', usca=2.0,
                 uclr=120, uclg=255, uclb=120),
    'nDB0': dict(umdl='Buildings\\Other\\BarrelsUnit0\\BarrelsUnit0.mdl', unam='Barriles de natilla', usca=1.3,
                 ussc=1.4, uabi='', uhpm=1500, umvs=0, ucol=40., uico=BTN.format('Barrel')),
    'nDB1': dict(umdl='buildings\\orc\\TaurenTotem\\TaurenTotem.mdl', unam='Tambor de guerra', usca=0.55,
                 ussc=1.8, uabi='', uhpm=1500, umvs=0, ucol=48., uico=BTN.format('TaurenTotem')),
    'nDP0': dict(umdl='buildings\\other\\FountainOfLife\\FountainOfHealth.mdl', unam='Pozo del Sol', usca=0.8,
                 ussc=3.0, uabi='', uhpm=4000, umvs=0, ucol=64., uico=BTN.format('Defend')),
    'nDP1': dict(umdl='Objects\\InventoryItems\\TreasureChest\\treasurechest.mdl', unam='Cofre del capitán',
                 usca=2.6, ussc=1.6, uabi='', uhpm=4000, umvs=0, ucol=40., uico=BTN.format('Defend')),
    'nDP2': dict(umdl='buildings\\other\\FountainOfMana\\FountainOfMana.mdl', unam='Fuente del ritual', usca=0.8,
                 ussc=3.0, uabi='', uhpm=4000, umvs=0, ucol=64., uico=BTN.format('Defend')),
}

src = Path(w3u_in).read_bytes()
ver, tab = parse(src)
assert encode(ver, tab) == src
usados = {r[1] for r in tab[1]} | {r[0] for r in tab[0]}
plantilla = next(r for r in tab[1] if r[1] == b'nbg0')
for rid, cambios in UNIDADES.items():
    nuevo = rid.encode()
    assert nuevo not in usados, rid
    pend = dict(cambios)
    mods = []
    for mid, ty, v, _ in plantilla[2]:
        k = mid.decode()
        if k in pend:
            assert TIPO[k] == ty, (k, ty)
            v = valor(ty, pend.pop(k))
        mods.append((mid, ty, v, Z))
    for k, v in pend.items():
        mods.append((k.encode(), TIPO[k], valor(TIPO[k], v), Z))
    tab[1].append((plantilla[0], nuevo, mods))
B = encode(ver, tab)
assert encode(*parse(B)) == B
Path(w3u_out).write_bytes(B)
print('w3u:', len(UNIDADES), 'unidades')

ICONOS = [('DMB4', 'Barrel'), ('DMB5', 'HumanCaptureFlag'), ('DMB6', 'Defend'), ('DMB7', 'Headhunter'),
          ('DMB8', 'ScrollOfHaste'), ('DMB9', 'EnchantedGemstone'), ('DMBA', 'ShimmerWeed')]
src = Path(w3b_in).read_bytes()
ver, tab = parse(src)
assert encode(ver, tab) == src
usados = {r[1] for r in tab[1]}
plantilla = next(r for r in tab[1] if r[1] == b'DC00')
for rid, btn in ICONOS:
    nuevo = rid.encode()
    assert nuevo not in usados, rid
    mods = []
    for mid, ty, v, _ in plantilla[2]:
        if mid == b'btxf':
            v = BTN.format(btn).encode()
        elif mid == b'bnam':
            v = f'Mision {btn}'.encode()
        mods.append((mid, ty, v, nuevo))
    tab[1].append((plantilla[0], nuevo, mods))
tabla = next(r for r in tab[1] if r[1] == b'DSP4')
assert b'DSP6' not in usados
mods = []
for mid, ty, v, _ in tabla[2]:
    if mid == b'btxf':
        v = b'war3mapImported\\PuntTablaRush.blp'
    elif mid == b'bnam':
        v = b'PuntTablaRush'
    mods.append((mid, ty, v, b'DSP6'))
assert any(m[0] == b'btxf' for m in mods)
tab[1].append((tabla[0], b'DSP6', mods))
B = encode(ver, tab)
assert encode(*parse(B)) == B
Path(w3b_out).write_bytes(B)
print('w3b:', len(ICONOS) + 1, 'iconos')
