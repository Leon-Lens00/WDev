#!/usr/bin/env python3
"""v34p (08/12/2026): botones de los poderes de Cairne (copias de Canal 'Arp1'), sobre los de v34o.

- 'PHNa'..'PHNl' F normal del poder 0-11 (punto, (2,0), 6 de maná, 0,6 s) y 'PHCa'..'PHCl' F cargada (25, 1 s).
- 'Pta0'..'Ptl3' elegir el poder k en la posición q (Q W E R, fila de abajo).
Mismas órdenes que los del Tauren (nunca están a la vez en el mismo controlador). Falla si algún id ya existe.
Uso: objetos_v34p.py IN_W3A OUT_W3A
"""
from pathlib import Path
import struct, sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from objetos_v12k import encode_w3a, parse_w3a

a_in, a_out = sys.argv[1:3]
I = lambda v: struct.pack('<i', v)
S = lambda v: v.encode('utf-8')
F = lambda v: struct.pack('<f', v)
BTN = 'ReplaceableTextures\\CommandButtons\\'

aver, atab = parse_w3a(Path(a_in).read_bytes())
assert encode_w3a(aver, atab) == Path(a_in).read_bytes()
A = {r[1]: r for r in atab[1]}
assert b'PFNa' in A and b'Psa0' in A
assert not any(r[1][:2] in (b'Pt', b'PH') for r in atab[1])


def boton(nid, nombre, tecla, icono, tip, desc, x, y, orden, punto, mana=0, cd=0.):
    base, _, mods = A[b'Arp1']
    assert nid not in A, nid
    c = {b'anam': S(nombre), b'ahky': S(tecla), b'aart': S(BTN + icono), b'atp1': S(tip), b'aub1': S(desc),
         b'abpx': I(x), b'abpy': I(y), b'Ncl6': S(orden), b'Ncl2': I(2 if punto else 0),
         b'aran': F(90000. if punto else 0.), b'amcs': I(mana), b'acdn': F(cd)}
    assert {m[0] for m in mods} >= set(c), set(c) - {m[0] for m in mods}
    fila = (base, nid, [(mid, ty, lv, dp, c.get(mid, v), end) for mid, ty, lv, dp, v, end in mods])
    atab[1].append(fila)
    A[nid] = fila


K = lambda t: f'|cffffcc00{t}|r'
# Poder k de Cairne: (nombre, icono, descripción) normal y cargado. Daño en «disparos» (el del Disparo básico actual).
POD = [
    ('Pisotón de barro', 'BTNSlow.blp', 'Un pisotón: una onda de barro crece hasta 420 a tu alrededor; 3 disparos y frena 2 s.',
     'Polvareda', 'BTNCloudOfFog.blp', 'Una nube de polvo 6 s a 400 del punto: daña, frena y aparta a los enemigos de dentro.'),
    ('Golpe de trueno', 'BTNThunderclap.blp', 'Un trueno a tu alrededor (340): 3 disparos y frena 2 s.',
     'Muros de trueno', 'BTNSpiritLink.blp', 'Dos muros de rayos paralelos crecen 900 desde ti: 8 disparos y aturden 1 s a quien tocan.'),
    ('Piedra de guerra', 'BTNCatapult.blp', 'Lanzas una piedra en arco al punto: 4 disparos a 200 y aturde 0,5 s.',
     'Tótem gigante', 'BTNStasisTrap.blp', 'Un tótem gigante se desliza 1000 arrastrando a los enemigos; al pararse, pisotón de 5 disparos a 300.'),
    ('Escudo lanzado', 'BTNDefend.blp', 'Un escudo que rebota hasta en 5 enemigos: 3 disparos y aturde 0,6 s a cada uno.',
     'Guardia del jefe', 'BTNCommand.blp', '8 s con +15 de armadura; quien se acerca a 230 sale despedido y aturdido (1,5 disparos).'),
    ('Jabalinas', 'BTNHeadHunter.blp', 'Tres jabalinas en abanico que atraviesan: 2,5 disparos cada una.',
     'Lancero espíritu', 'BTNSpiritWalker.blp', 'Un caminante espiritual te sigue 10 s y lanza una jabalina guiada cada 0,5 s (2,5 disparos).'),
    ('Pisotón helado', 'BTNGolemThunderclap.blp', 'Un pisotón de hielo a tu alrededor (300): 3 disparos y congela 1,2 s.',
     'Kodo de hielo', 'BTNFreezingBreath.blp', 'Un kodo de hielo embiste 1000: 7 disparos, aparta y congela 1,5 s; deja hielo que frena y acaba en nova.'),
    ('Nube de estampida', 'BTNStampede.blp', 'Cinco bestias en carriles cruzan 780 atravesando y empujando: 1,2 disparos cada una.',
     'Remolino de kodos', 'BTNWhirlwind.blp', 'Seis kodos giran 5 s alrededor del punto (260), atraen a los enemigos al anillo y los golpean.'),
    ('Carga ancestral', 'BTNHeroTaurenChieftain.blp', 'Cargas hasta 450: 3 disparos, apartas y aturdes 0,8 s a los del camino.',
     'Salto con pisotón', 'BTNWarStomp.blp', 'Tu espíritu salta al punto: 10 disparos a 400, aturde 1,5 s, levanta y hace temblar la tierra.'),
    ('Hacha arrojadiza', 'BTNOrcMeleeUpTwo.blp', 'Tres hachas en abanico; cada una golpea al primero: 2,5 disparos.',
     'Redes', 'BTNWeb.blp', 'Una red en arco: atrapa 3 s a 300 (2 disparos) y la zona sigue atrapando 4 s.'),
    ('Kodo de guerra', 'BTNKotoBeast.blp', 'Un kodo de guerra 6 s va al enemigo más cercano y pisotea a 200: 2 disparos y aturde.',
     'Tambores que curan', 'BTNDrum.blp', '8 s de tambores: cada 0,9 s curan un 4 % a los héroes a 500 y frenan a los enemigos a 350.'),
    ('Grito que atrae', 'BTNBattleRoar.blp', 'Un grito a 500: 2 disparos, frena y arrastra a los enemigos hacia ti.',
     'Desafío lento', 'BTNTaunt.blp', '7 s: los enemigos a 450 vienen hacia ti a la mitad de velocidad y reciben daño.'),
    ('Onda de choque', 'BTNShockWave.blp', 'Una onda en línea de 880 que atraviesa: 3,5 disparos y aturde 0,6 s.',
     'Tormenta de rayos', 'BTNMonsoon.blp', 'Una tormenta 5 s a 450 del punto: cada 0,18 s un rayo sobre un enemigo (2 disparos).'),
]
assert len(POD) == 12
for k, (n, ic, d, nc, icc, dc) in enumerate(POD):
    ch = bytes([97 + k])
    boton(b'PHN' + ch, f'Cairne: {n}', 'F', ic, f'{n} ({K("F")})', d + '|n|n|cff808080Maná 6, recarga 0,6 s. Con la '
          'carga llena y la mejora de carga, F lanza la versión cargada.|r', 2, 0, 'bloodlust', True, 6, 0.6)
    boton(b'PHC' + ch, f'Cairne: {nc}', 'F', icc, f'{nc} — cargado ({K("F")})', dc + '|n|n|cff808080Maná 25. Gasta '
          'la carga.|r', 2, 0, 'frostnova', True, 25, 1.)
    for q, (t, o) in enumerate(zip('QWER', ('rainoffire', 'earthquake', 'volcano', 'starfall'))):
        boton(b'Pt' + ch + bytes([48 + q]), f'Elegir: {n}', t, ic, f'Elegir {n} ({K(t)})',
              f'F lanzará |cffffcc00{n}|r (cargado: {nc}).|n|n{d}', q, 2, o, False)
Path(a_out).write_bytes(encode_w3a(aver, atab))
print('v34p objetos:', len(atab[1]), 'habilidades propias')
