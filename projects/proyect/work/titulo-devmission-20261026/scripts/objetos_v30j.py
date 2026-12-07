#!/usr/bin/env python3
"""v30j (03/12/2026): iconos de las cartas Evo de los enemigos ('DME0'-'DMEH'), con texturas del propio juego (sin
imports), como los de misiones y maldiciones de v30i (copia de 'DC00' con otra textura).
Uso: objetos_v30j.py IN_W3B OUT_W3B
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import parse, encode

w3b_in, w3b_out = sys.argv[1:3]
# Orden de Evo_Init (v30j.py): 6 de daño, 5 de parámetros y 7 habilidades (las de Sup_PaId).
ICONOS = [('DME0', 'ClawsOfAttack'), ('DME1', 'BloodLust'), ('DME2', 'Berserk'), ('DME3', 'HowlOfTerror'),
          ('DME4', 'Devour'), ('DME5', 'RingSkull'),
          ('DME6', 'HumanArmorUpOne'), ('DME7', 'Periapt'), ('DME8', 'Glove'), ('DME9', 'BootsOfSpeed'),
          ('DMEA', 'Regenerate'),
          ('DMEB', 'Bash'), ('DMEC', 'CriticalStrike'), ('DMED', 'HardenedSkin'), ('DMEE', 'ThornShield'),
          ('DMEF', 'CleavingAttack'), ('DMEG', 'OrbOfFrost'), ('DMEH', 'SlowPoison')]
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
            v = f'ReplaceableTextures\\CommandButtons\\BTN{btn}.blp'.encode()
        elif mid == b'bnam':
            v = f'Evo {btn}'.encode()
        mods.append((mid, ty, v, nuevo))
    tab[1].append((b'ATtc', nuevo, mods))
B = encode(ver, tab)
assert encode(*parse(B)) == B
Path(w3b_out).write_bytes(B)
print('w3b:', len(ICONOS), 'iconos Evo')
