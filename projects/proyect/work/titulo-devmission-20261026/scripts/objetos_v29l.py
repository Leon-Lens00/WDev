#!/usr/bin/env python3
"""v29l (01/12/2026): objetos del Shinigami (celda 8, técnicas 160-166), sobre los de v29k.

- hShi: copia de hSld con ShiShinigami.mdx (Hero_Shinigami de DevMission v0.96), escala 1, BTNBanshee.
- dpk8 retrato de la selección (RetratoShinigami.mdx), hMfK frente del MVP, hbiK barra de vida.
- Piezas (copias de hIk6 sin pérdida de vida): hKk1 Grim Reaper (copias de la Q, la E y la R), hKk2 garra azul
  (Reaper's Claws Blue), hKk3 prisión de cadenas (ShiPrision, R), hKk4 mano de la Gema de almas (AIsoTarget del juego).
- Puentes AKq1-AKq4: copias de ASq1-ASq4 (recargas del Soldado, una orden por botón).
- DT8K icono de la celda; cartas DK60-DK66.
Uso: objetos_v29l.py ENTRADA.w3u ENTRADA.w3a ENTRADA.w3b SALIDA.w3u SALIDA.w3a SALIDA.w3b
"""
from pathlib import Path
import struct, sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import encode, parse
from objetos_v12k import encode_w3a, parse_w3a

u_in, a_in, b_in, u_out, a_out, b_out = sys.argv[1:7]
I = lambda v: struct.pack('<i', v)
S = lambda v: v.encode('utf-8')
F = lambda v: struct.pack('<f', v)
BTN = 'ReplaceableTextures\\CommandButtons\\'
IMP = 'war3mapImported\\'

uver, utab = parse(Path(u_in).read_bytes())
aver, atab = parse_w3a(Path(a_in).read_bytes())
bver, btab = parse(Path(b_in).read_bytes())
assert encode(uver, utab) == Path(u_in).read_bytes()
assert encode_w3a(aver, atab) == Path(a_in).read_bytes()
assert encode(bver, btab) == Path(b_in).read_bytes()
U = {r[1]: r for r in utab[1]}
A = {r[1]: r for r in atab[1]}
B = {r[1]: r for r in btab[1]}


def copia_u(i, nid, cambios):
    base, _, mods = U[i]
    assert nid not in U, nid
    assert {m[0] for m in mods} >= set(cambios), (i, set(cambios) - {m[0] for m in mods})
    fila = (base, nid, [(mid, ty, cambios.get(mid, v), end) for mid, ty, v, end in mods])
    utab[1].append(fila)
    U[nid] = fila


copia_u(b'hSld', b'hShi', {b'umdl': S(IMP + 'ShiShinigami.mdl'), b'uico': S(BTN + 'BTNBanshee.blp'),
                           b'unam': S('Shinigami'), b'upro': S('Shinigami'), b'usca': F(1.)})
copia_u(b'dps5', b'dpk8', {b'umdl': S(IMP + 'RetratoShinigami.mdx'), b'unam': S('Retrato Shinigami (v29l)')})
copia_u(b'hMfS', b'hMfK', {b'umdl': S(IMP + 'MvpFrenteShinigami.mdl'), b'unam': S('Shinigami MVP')})
copia_u(b'hbiS', b'hbiK', {b'umdl': S('UI\\HealthBarsHorizontal\\HealthIconShinigami.mdx'),
                           b'unam': S('Health icon Shinigami')})
PIEZAS = [(b'hKk1', IMP + 'ShiSegador.mdl', 'Segador (Shinigami)'), (b'hKk2', IMP + 'ShiGarra.mdl', 'Garra azul (Shinigami)'),
          (b'hKk3', IMP + 'ShiPrision.mdl', 'Prisión de cadenas (Shinigami)'),
          (b'hKk4', 'Abilities\\Spells\\Items\\AIso\\AIsoTarget.mdl', 'Mano del alma (Shinigami)')]
for nid, mdl, nom in PIEZAS:
    copia_u(b'hIk6', nid, {b'umdl': S(mdl), b'unam': S(nom), b'umxp': F(0.), b'usca': F(1.), b'uhpr': F(0.)})

PUENTE = {
    b'AKq1': (b'ASq1', 'Guadaña errante', 'Q', 'BTNUnholyFrenzy.blp',
              'Una copia del Segador gira en línea hasta 900 dejando garras azules, vuelve y vuelve a golpear. Marca a '
              'quien toca y crece con cada alma que recoge.'),
    b'AKq2': (b'ASq2', 'Cadenas del inframundo', 'W', 'BTNSpiritLink.blp',
              'Se abre una puerta en el punto y 5 cadenas atrapan a un enemigo cada una y los arrastran a ella; si uno '
              'muere, su cadena salta al más cercano. Al cerrarse, golpe y aturdimiento.'),
    b'AKq3': (b'ASq3', 'Segador', 'E', 'BTNRevenant.blp',
              'Un Segador flota 6 s en el punto y siega a los enemigos cercanos; cada alma que absorbe lo agranda y sube '
              'su daño. Al final, golpe de guadaña y una mano de almas.'),
    b'AKq4': (b'ASq4', 'Infierno encadenado', 'R', 'BTNDoom.blp',
              'Caen cadenas y se abre una prisión de 1500: arrastra al centro y ata a los enemigos con daño continuo; '
              'una mano gigante golpea 3 veces y 2 Segadores vigilan el borde.'),
}
for bid, (de, nom, tecla, arte, desc) in PUENTE.items():
    assert bid not in A, bid
    base, _, mods = A[de]
    cd = [struct.unpack('<f', m[4])[0] for m in mods if m[0] == b'acdn']
    assert len(cd) == 1, bid
    CAMBIO = {b'anam': S('Shinigami: ' + nom), b'ahky': S(tecla), b'aart': S(BTN + arte),
              b'atp1': S(f'{nom} (|cffffcc00{tecla}|r)'),
              b'aub1': S(desc + f'|n|n|cff808080Recarga {cd[0]:g} s, sin maná.|r'), b'Ncl2': I(2)}
    assert {m[0] for m in mods} >= set(CAMBIO), (bid, set(CAMBIO) - {m[0] for m in mods})
    atab[1].append((base, bid, [(mid, ty, lvl, dat, CAMBIO.get(mid, v), end) for mid, ty, lvl, dat, v, end in mods]))
    A[bid] = atab[1][-1]
    print(bid.decode(), nom, 'recarga', round(cd[0], 2))

CARTAS = [(b'DT5S', b'DT8K', 'BTNBanshee.blp', 'BTN Shinigami'),
          (b'DS40', b'DK60', 'BTNUnholyFrenzy.blp', 'Carta Guadaña errante'),
          (b'DS40', b'DK61', 'BTNSpiritLink.blp', 'Carta Cadenas del inframundo'),
          (b'DS40', b'DK62', 'BTNRevenant.blp', 'Carta Segador'),
          (b'DS40', b'DK63', 'BTNDoom.blp', 'Carta Infierno encadenado'),
          (b'DS40', b'DK64', 'BTNDeathCoil.blp', 'Carta Marca de la muerte'),
          (b'DS40', b'DK65', 'BTNAnimateDead.blp', 'Carta Cosecha'),
          (b'DS40', b'DK66', 'BTNSoulGem.blp', 'Carta Mano del alma')]
for de, nid, tex, nom in CARTAS:
    base, _, mods = B[de]
    assert nid not in B and {m[0] for m in mods} >= {b'btxf', b'bnam'}, nid
    fila = (base, nid, [(mid, ty, S(BTN + tex) if mid == b'btxf' else S(nom) if mid == b'bnam' else v, end)
                        for mid, ty, v, end in mods])
    btab[1].append(fila)
    B[nid] = fila

us, As, bs = encode(uver, utab), encode_w3a(aver, atab), encode(bver, btab)
assert encode(*parse(us)) == us and encode_w3a(*parse_w3a(As)) == As and encode(*parse(bs)) == bs
for p, b in [(u_out, us), (a_out, As), (b_out, bs)]:
    Path(p).write_bytes(b)
print('w3u +%d, w3a +%d, w3b +%d' % (4 + len(PIEZAS), len(PUENTE), len(CARTAS)))
