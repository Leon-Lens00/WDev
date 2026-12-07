#!/usr/bin/env python3
"""v29e (01/12/2026): objetos de Lob (celda 6, técnicas 48-54) y Yetix (celda 7, técnicas 55-62), sobre los de v29d.

- hLob: copia de hSld con LobLobo.mdx (Lobo.mdx de Dev Us Dimensional), escala 1 como en el original, BTNDireWolf.
- hYtx: copia de hSld con YtxPinguino.mdx (pingüino nativo con la escala ×2,25 horneada en el modelo) y usca 1: los
  efectos pegados a Yetix salen a su tamaño normal (Leon). Icono BTNPenguin.
- dpl6 / dpy7 retratos de la selección (RetratoLob.mdx / RetratoYetix.mdx), hMfL / hMfY frentes del MVP, hbiL / hbiY
  barras de vida (HealthIconLob.mdx / HealthIconYetix.mdx).
- Piezas (copias de hIk6 sin pérdida de vida): hLk1 zarpazo rojo (LobGarra, Reaper's Claws Red), hLk2 copia de Lob,
  hYk1 muñeco Yetix (×4/3 del cuerpo: pingüino ×3 como el h012 original), hYk2 lluvia de escarcha (FrostBoltRainV, sólo
  Birth: como pieza, no como efecto), hYk3 fragmento de hielo (Ice Shard, su Birth de 1 s).
- Puentes ALq1-ALq4 (Lob) y AYq1-AYq4 (Yetix): copias de ASq1-ASq4 (recargas del Soldado, una orden por botón).
- DT6L / DT7Y iconos de las celdas; cartas DW48-DW54 (Lob) y DY55-DY62 (Yetix).
Uso: objetos_v29e.py ENTRADA.w3u ENTRADA.w3a ENTRADA.w3b SALIDA.w3u SALIDA.w3a SALIDA.w3b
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


for nid, mdl, ico, nom in [(b'hLob', 'LobLobo.mdl', 'BTNDireWolf.blp', 'Lob'),
                           (b'hYtx', 'YtxPinguino.mdl', 'BTNPenguin.blp', 'Yetix')]:
    copia_u(b'hSld', nid, {b'umdl': S(IMP + mdl), b'uico': S(BTN + ico), b'unam': S(nom), b'upro': S(nom),
                           b'usca': F(1.)})
copia_u(b'dps5', b'dpl6', {b'umdl': S(IMP + 'RetratoLob.mdx'), b'unam': S('Retrato Lob (v29e)')})
copia_u(b'dps5', b'dpy7', {b'umdl': S(IMP + 'RetratoYetix.mdx'), b'unam': S('Retrato Yetix (v29e)')})
copia_u(b'hMfS', b'hMfL', {b'umdl': S(IMP + 'MvpFrenteLob.mdl'), b'unam': S('Lob MVP')})
copia_u(b'hMfS', b'hMfY', {b'umdl': S(IMP + 'MvpFrenteYetix.mdl'), b'unam': S('Yetix MVP')})
copia_u(b'hbiS', b'hbiL', {b'umdl': S('UI\\HealthBarsHorizontal\\HealthIconLob.mdx'), b'unam': S('Health icon Lob')})
copia_u(b'hbiS', b'hbiY', {b'umdl': S('UI\\HealthBarsHorizontal\\HealthIconYetix.mdx'), b'unam': S('Health icon Yetix')})
PIEZAS = [(b'hLk1', IMP + 'LobGarra.mdl', 'Zarpazo (Lob)', 1.), (b'hLk2', IMP + 'LobLobo.mdl', 'Copia de Lob', 1.),
          (b'hYk1', IMP + 'YtxPinguino.mdl', 'Muñeco Yetix', 4. / 3.), (b'hYk2', IMP + 'YtxLluvia.mdl', 'Lluvia de escarcha', 1.),
          (b'hYk3', IMP + 'YtxHielo.mdl', 'Fragmento de hielo', 1.)]
for nid, mdl, nom, esc in PIEZAS:
    copia_u(b'hIk6', nid, {b'umdl': S(mdl), b'unam': S(nom), b'umxp': F(0.), b'usca': F(esc), b'uhpr': F(0.)})

PUENTE = {
    b'ALq1': (b'ASq1', 'Lob', 'Embestida', 'Q', 'BTNSpiritWolf.blp',
              'Una copia de Lob salta hasta 750 hacia el punto dejando zarpazos rojos; al llegar, zarpazo doble en 250.'),
    b'ALq2': (b'ASq2', 'Lob', 'Abanico de garras', 'W', 'BTNClawsOfAttack.blp',
              '8 zarpazos en abanico de 100° avanzan 600 y frenan a quien tocan.'),
    b'ALq3': (b'ASq3', 'Lob', 'Garras a la espalda', 'E', 'BTNCriticalStrike.blp',
              '6 zarpazos a la espalda y los lados de Lob; si la repites en 6 s suma otra capa (hasta 3).'),
    b'ALq4': (b'ASq4', 'Lob', 'Cacería', 'R', 'BTNTimberWolf.blp',
              'Una copia de Lob salta de enemigo en enemigo (hasta 8) dejando una cruz de zarpazos en cada uno; a los '
              'jefes, el doble.'),
    b'AYq1': (b'ASq1', 'Yetix', 'Escarcha', 'Q', 'BTNBreathOfFrost.blp',
              'Bola de escarcha en arco: al caer estalla y congela 1,5 s en 400.'),
    b'AYq2': (b'ASq2', 'Yetix', 'Rayo glacial', 'W', 'BTNColdArrows.blp',
              'Rayo recto de 1000 que atraviesa y congela 2 s a todos los que cruza.'),
    b'AYq3': (b'ASq3', 'Yetix', 'Muñeco Yetix', 'E', 'BTNPenguin.blp',
              'Un pingüino gigante provoca a los enemigos a 750 durante 5,5 s; al acabar estalla y congela 2,5 s en '
              '1000.'),
    b'AYq4': (b'ASq4', 'Yetix', 'Era de hielo', 'R', 'BTNBlizzard.blp',
              '8 s de lluvia de escarcha en 900 (cada impacto aturde 0,5 s); al final un anillo de hielo congela 3 s '
              'todo el círculo.'),
}
for bid, (de, quien, nom, tecla, arte, desc) in PUENTE.items():
    assert bid not in A, bid
    base, _, mods = A[de]
    cd = [struct.unpack('<f', m[4])[0] for m in mods if m[0] == b'acdn']
    assert len(cd) == 1, bid
    CAMBIO = {b'anam': S(quien + ': ' + nom), b'ahky': S(tecla), b'aart': S(BTN + arte),
              b'atp1': S(f'{nom} (|cffffcc00{tecla}|r)'),
              b'aub1': S(desc + f'|n|n|cff808080Recarga {cd[0]:g} s, sin maná.|r'), b'Ncl2': I(2)}
    assert {m[0] for m in mods} >= set(CAMBIO), (bid, set(CAMBIO) - {m[0] for m in mods})
    atab[1].append((base, bid, [(mid, ty, lvl, dat, CAMBIO.get(mid, v), end) for mid, ty, lvl, dat, v, end in mods]))
    A[bid] = atab[1][-1]
    print(bid.decode(), nom, 'recarga', round(cd[0], 2))

CARTAS = [(b'DT5S', b'DT6L', 'BTNDireWolf.blp', 'BTN Lob'), (b'DT5S', b'DT7Y', 'BTNPenguin.blp', 'BTN Yetix'),
          (b'DS40', b'DW48', 'BTNSpiritWolf.blp', 'Carta Embestida'),
          (b'DS40', b'DW49', 'BTNClawsOfAttack.blp', 'Carta Abanico de garras'),
          (b'DS40', b'DW50', 'BTNCriticalStrike.blp', 'Carta Garras a la espalda'),
          (b'DS40', b'DW51', 'BTNTimberWolf.blp', 'Carta Cacería'),
          (b'DS40', b'DW52', 'BTNVampiricAura.blp', 'Carta Desgarro'),
          (b'DS40', b'DW53', 'BTNCleavingAttack.blp', 'Carta Eco de garras'),
          (b'DS40', b'DW54', 'BTNWolf.blp', 'Carta Manada'),
          (b'DS40', b'DY55', 'BTNBreathOfFrost.blp', 'Carta Escarcha'),
          (b'DS40', b'DY56', 'BTNColdArrows.blp', 'Carta Rayo glacial'),
          (b'DS40', b'DY57', 'BTNPenguin.blp', 'Carta Muñeco Yetix'),
          (b'DS40', b'DY58', 'BTNBlizzard.blp', 'Carta Era de hielo'),
          (b'DS40', b'DY59', 'BTNFreezingBreath.blp', 'Carta Congelación'),
          (b'DS40', b'DY60', 'BTNGlacier.blp', 'Carta Fragmentos'),
          (b'DS40', b'DY61', 'BTNFrostArmor.blp', 'Carta Ventisca'),
          (b'DS40', b'DY62', 'BTNMirrorImage.blp', 'Carta Señuelo')]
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
print('w3u +%d, w3a +%d, w3b +%d' % (8 + len(PIEZAS), len(PUENTE), len(CARTAS)))
