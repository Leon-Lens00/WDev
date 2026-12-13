#!/usr/bin/env python3
"""v34o (08/12/2026): botones de los poderes estilo Mega Man X (copias de Canal 'Arp1'), sobre los de v34n.

- 'PoT0' Cargar (T, sin blanco, (0,0)), 'PoG0' Sección (G, sin blanco, (1,0)), 'Arpc' Disparo cargado (A, punto, (3,0)).
- 'PFNa'..'PFNl' F normal del poder 0-11 (punto, (2,0), 6 de maná, 0,6 s) y 'PFCa'..'PFCl' F cargada (25 de maná, 1 s).
- 'Psa0'..'Psl3' elegir el poder k en la posición q (Q W E R, fila de abajo): un botón por poder y posición, porque cada
  poder ocupa el siguiente hueco libre. Órdenes: una por posición (sólo hay 4 a la vez), una para F normal, otra para F
  cargada; el script quita y pone los botones (nunca dos con la misma orden en el controlador).
- war3map.imp: FireboltJ0..7.mdx y FireboltZapW.blp (firebolt_color_v34o.py).
Falla si algún id o ruta ya existe.
Uso: objetos_v34o.py IN_W3A OUT_W3A IN_IMP OUT_IMP
"""
from pathlib import Path
import struct, sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from objetos_v12k import encode_w3a, parse_w3a

a_in, a_out, i_in, i_out = sys.argv[1:5]
I = lambda v: struct.pack('<i', v)
S = lambda v: v.encode('utf-8')
F = lambda v: struct.pack('<f', v)
BTN = 'ReplaceableTextures\\CommandButtons\\'

aver, atab = parse_w3a(Path(a_in).read_bytes())
assert encode_w3a(aver, atab) == Path(a_in).read_bytes()
A = {r[1]: r for r in atab[1]}
usadas = {m[4].rstrip(b'\0') for r in atab[1] for m in r[2] if m[0] == b'Ncl6'}
for o in (b'rainoffire', b'earthquake', b'volcano', b'starfall', b'purge', b'lightningshield', b'bloodlust',
          b'frostnova', b'deathcoil'):
    assert o not in usadas, o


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


assert all(len(m) == 6 for m in A[b'Arp1'][2])
K = lambda t: f'|cffffcc00{t}|r'
boton(b'PoT0', 'Cargar', 'T', 'BTNManaFlare.blp', f'Cargar ({K("T")})',
      'Empieza a cargar (2,5 s). Llena, el disparo rápido se corta y A dispara el |cffffcc00disparo cargado|r; con la '
      'mejora de carga, F lanza la versión cargada del poder. Lanzar cualquiera de los dos gasta la carga; morir la '
      'pierde.|n|n|cff808080Sin maná.|r', 0, 0, 'purge', False)
boton(b'PoG0', 'Sección de poderes', 'G', 'BTNSpellBookBLS.blp', f'Sección de poderes ({K("G")})',
      'Pasa a la siguiente sección de poderes (huecos 1-4, 5-8 y 9-12) para elegir otro con Q W E R.', 1, 0,
      'lightningshield', False)
boton(b'Arpc', 'Disparo cargado', 'A', 'BTNOrbOfFire.blp', f'Disparo cargado ({K("A")})',
      'Un disparo de fuego del color de tu jugador, grande y que atraviesa: ×20 el daño del disparo (×30 con la mejora '
      'de carga). Gasta la carga.|n|n|cff808080Sin maná.|r', 3, 0, 'deathcoil', True)

# Poder k: (nombre, icono, descripción) normal y cargado. Daño en «disparos» (el del Disparo básico actual).
POD = [
    ('Bola de lodo', 'BTNCorrosiveBreath.blp', 'Una bola de lodo que revienta (3 disparos a 170) y deja un barrizal 3 s que frena y daña.',
     'Velo de espíritus', 'BTNAncestralSpirit.blp', 'Tres espíritus te ocultan y giran a tu alrededor 6 s: queman lo que tocan y frenan a los enemigos a 400.'),
    ('Chispa de tótem', 'BTNChainLightning.blp', 'Una chispa que al tocar salta a 4 enemigos más (cadena).',
     'Cerca de tótems', 'BTNLightningShield.blp', 'Dos tótems con un rayo entre ellos avanzan 840: 10 disparos y aturden 1,2 s a cada enemigo que cruzan.'),
    ('Roca saltarina', 'BTNGolemStormBolt.blp', 'Una roca que bota 4 veces hacia delante: 3 disparos a 140 en cada bote.',
     'Peñasco rodante', 'BTNSmash.blp', 'Un peñasco enorme rueda 1000 apartando y aturdiendo (9 disparos); al pararse se parte en 5 rocas que botan.'),
    ('Disco de piedra', 'BTNUpgradeMoonGlaive.blp', 'Un disco que atraviesa a todos en línea: 3 disparos.',
     'Armadura de piedra', 'BTNResistantSkin.blp', '8 s con +20 de armadura y 4 rocas en órbita que golpean y apartan.'),
    ('Halcones espirituales', 'BTNSpiritOfVengeance.blp', 'Dos halcones que buscan al enemigo más cercano al punto: 3 disparos cada uno.',
     'Halcón guardián', 'BTNWarEagle.blp', 'Un halcón te acompaña 10 s y lanza un espíritu guiado al enemigo más cercano cada 0,6 s.'),
    ('Lanza de hielo', 'BTNFrostBolt.blp', 'Una lanza de hielo: 3 disparos a 90 y congela 1,2 s.',
     'Embestida helada', 'BTNBreathOfFrost.blp', 'Una copia espiritual sobre hielo embiste 900: 9 disparos, aparta y congela 2 s; al final, nova helada.'),
    ('Torbellino de la estepa', 'BTNCyclone.blp', 'Un torbellino que atraviesa y empuja hacia delante: 2,5 disparos.',
     'Tornado ancestral', 'BTNTornado.blp', 'Un tornado fijo 6 s en el punto: atrae a los enemigos a 500, los levanta y los daña.'),
    ('Paso de fisura', 'BTNShockWave.blp', 'Un dash de hasta 450 que deja una fisura: 3 disparos en el camino y frena.',
     'Salto del terremoto', 'BTNEarthquake.blp', 'Una copia gigante salta al punto: 12 disparos a 380, lanza por el aire, tiembla la tierra y abre 3 fisuras.'),
    ('Hacha espiritual', 'BTNThoriumMelee.blp', 'Un hacha que va 660 y vuelve a ti, golpeando a la ida y a la vuelta: 3 disparos.',
     'Raíces enredadoras', 'BTNEntanglingRoots.blp', 'Raíces a 320 del punto durante 4 s: 4 disparos y atrapan 2,5 s; siguen atrapando y dañando.'),
    ('Lobo espiritual', 'BTNSpiritWolf.blp', 'Un lobo espiritual te acompaña 6 s y muerde al enemigo más cercano: 2,5 disparos por mordisco.',
     'Tótem sanador', 'BTNHealingWard.blp', 'Un tótem 8 s: cura a los héroes a 450 (3 % de la vida cada 0,5 s) y frena a los enemigos.'),
    ('Raíces que arrastran', 'BTNEnsnare.blp', 'Unas raíces atrapan al primer enemigo y lo traen hasta ti (no a los muy grandes): 3 disparos y aturde.',
     'Calma ancestral', 'BTNTranquility.blp', 'Un campo de calma 7 s a 500: los enemigos van a la mitad de velocidad y reciben daño.'),
    ('Grieta', 'BTNImpale.blp', 'Una grieta en línea de 800 que atraviesa y levanta: 3,5 disparos.',
     'Lluvia de magma', 'BTNFireRocks.blp', 'Rocas de magma caen 4 s a 380 del punto: 3 disparos por roca a 130 y frenan.'),
]
assert len(POD) == 12
for k, (n, ic, d, nc, icc, dc) in enumerate(POD):
    ch = bytes([97 + k])
    boton(b'PFN' + ch, f'Tauren: {n}', 'F', ic, f'{n} ({K("F")})', d + '|n|n|cff808080Maná 6, recarga 0,6 s. Con la '
          'carga llena y la mejora de carga, F lanza la versión cargada.|r', 2, 0, 'bloodlust', True, 6, 0.6)
    boton(b'PFC' + ch, f'Tauren: {nc}', 'F', icc, f'{nc} — cargado ({K("F")})', dc + '|n|n|cff808080Maná 25. Gasta '
          'la carga.|r', 2, 0, 'frostnova', True, 25, 1.)
    for q, (t, o) in enumerate(zip('QWER', ('rainoffire', 'earthquake', 'volcano', 'starfall'))):
        boton(b'Ps' + ch + bytes([48 + q]), f'Elegir: {n}', t, ic, f'Elegir {n} ({K(t)})',
              f'F lanzará |cffffcc00{n}|r (cargado: {nc}).|n|n{d}', q, 2, o, False)
Path(a_out).write_bytes(encode_w3a(aver, atab))

imp = Path(i_in).read_bytes()
iv, n = struct.unpack_from('<II', imp, 0)
i, names = 8, []
for _ in range(n):
    j = imp.index(b'\0', i + 1)
    names.append(imp[i + 1:j].decode('utf-8'))
    i = j + 1
assert i == len(imp)
NUEVOS = [f'war3mapImported\\FireboltJ{j}.mdx' for j in range(8)] + ['war3mapImported\\FireboltZapW.blp']
extra = b''
for r in NUEVOS:
    assert r.lower() not in [x.lower() for x in names], r
    extra += bytes([13]) + r.encode() + b'\0'
Path(i_out).write_bytes(struct.pack('<II', iv, n + len(NUEVOS)) + imp[8:] + extra)
print('v34o objetos:', len(atab[1]), 'habilidades propias, imports', n + len(NUEVOS))
