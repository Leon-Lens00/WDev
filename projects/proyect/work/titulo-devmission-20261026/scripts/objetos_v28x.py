#!/usr/bin/env python3
"""v28x (01/12/2026): objetos del Soldado de Toy Soldiers (celda 5, técnicas 40-45), sobre los de v28w.

- hSld (cuerpo y controlador): copia de hInv con Marine.mdx de Toys (escala 1,5: mide como Kael) y BTNSoldado.
- dps5 retrato fijo del panel (RetratoSoldado.mdx), hMfS frente del MVP, hbiS barra de vida (HealthIconSoldado.mdx).
- Piezas (copias de hIk6, Aloc y vuelo; sin inclinación ni pérdida de vida): hSk1 obús (Nade), hSk4 marca de suelo
  (aoe), hSk5 torreta (Turret, 1,15 como en Toys), hSk7-hSk9 explosiones (EXground, EXground2, EXair). Cohetes, bombas,
  balas, destellos y fogonazos van como efecto en una dumi (Fnx_Dumi/Fnx_Efe), sin unidad propia.
- Puentes ASq1-ASq4: copias de AVq1-AVq4 (recargas de los demás y una orden por botón), todos a punto.
- DT5S icono de la celda; cartas DS40-DS45.
Uso: objetos_v28x.py ENTRADA.w3u ENTRADA.w3a ENTRADA.w3b SALIDA.w3u SALIDA.w3a SALIDA.w3b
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
ICONO = S(IMP + 'BTNSoldado.blp')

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


copia_u(b'hInv', b'hSld', {b'umdl': S(IMP + 'SldMarine.mdl'), b'uico': ICONO, b'unam': S('Soldado'),
                           b'upro': S('Soldado'), b'usca': F(1.5)})
copia_u(b'dpv4', b'dps5', {b'umdl': S(IMP + 'RetratoSoldado.mdx'), b'unam': S('Retrato Soldado (v28x)')})
copia_u(b'hMfV', b'hMfS', {b'umdl': S(IMP + 'MvpFrenteSoldado.mdl'), b'unam': S('Soldado MVP')})
copia_u(b'hbiV', b'hbiS', {b'umdl': S('UI\\HealthBarsHorizontal\\HealthIconSoldado.mdx'), b'unam': S('Health icon Soldado')})
PIEZAS = [(b'hSk1', IMP + 'SldNade.mdl', 'Obús', 1.), (b'hSk4', IMP + 'SldMarca.mdl', 'Marca', 1.),
          (b'hSk5', IMP + 'SldTorreta.mdl', 'Torreta', 1.15), (b'hSk7', IMP + 'SldExpSuelo.mdl', 'Explosión', 1.),
          (b'hSk8', IMP + 'SldExpSuelo2.mdl', 'Explosión 2', 1.), (b'hSk9', IMP + 'SldExpAire.mdl', 'Explosión aire', 1.)]
for nid, mdl, nom, esc in PIEZAS:
    # uhpr 0: las piezas del Invoker pierden 1 de vida por segundo (6 s); la torreta y la marca duran más.
    copia_u(b'hIk6', nid, {b'umdl': S(mdl), b'unam': S(nom + ' (Soldado)'), b'umxp': F(0.), b'usca': F(esc), b'uhpr': F(0.)})

PUENTE = {
    b'ASq1': (b'AVq1', 'Mortero pegajoso', 'Q', IMP + 'BTNgrenadesticky.blp',
              'Lanza 6 obuses al punto: se pegan al enemigo que tocan o al suelo, estallan, frenan mucho y sueltan un '
              'racimo de explosiones pequeñas.'),
    b'ASq2': (b'AVq2', 'Torreta centinela', 'W', BTN + 'BTNCannonTower.blp',
              'Deja una torreta que dispara ráfagas a los enemigos cercanos durante 20 s.'),
    b'ASq3': (b'AVq3', 'Bombardeo de artillería', 'E', BTN + 'BTNScatterRockets.blp',
              'Durante 8 s caen cohetes del cielo al azar en un círculo alrededor del punto.'),
    b'ASq4': (b'AVq4', 'Ataque aéreo', 'R', BTN + 'BTNSelfDestruct.blp',
              'Un avión suelta una línea de 16 bombas que cruza el punto en la dirección del lanzamiento.'),
}
for bid, (de, nom, tecla, arte, desc) in PUENTE.items():
    assert bid not in A, bid
    base, _, mods = A[de]
    cd = [struct.unpack('<f', m[4])[0] for m in mods if m[0] == b'acdn']
    assert len(cd) == 1, bid
    CAMBIO = {b'anam': S('Soldado: ' + nom), b'ahky': S(tecla), b'aart': S(arte),
              b'atp1': S(f'{nom} (|cffffcc00{tecla}|r)'),
              b'aub1': S(desc + f'|n|n|cff808080Recarga {cd[0]:g} s, sin maná.|r'), b'Ncl2': I(2)}
    assert {m[0] for m in mods} >= set(CAMBIO), (bid, set(CAMBIO) - {m[0] for m in mods})
    atab[1].append((base, bid, [(mid, ty, lvl, dat, CAMBIO.get(mid, v), end) for mid, ty, lvl, dat, v, end in mods]))
    A[bid] = atab[1][-1]
    print(bid.decode(), nom, 'recarga', round(cd[0], 2))

for de, nid, tex, nom in [(b'DT4V', b'DT5S', ICONO, S('BTN Soldado')),
                          (b'DL0S', b'DS40', S(IMP + 'BTNgrenadesticky.blp'), S('Carta Mortero pegajoso')),
                          (b'DL0S', b'DS41', S(BTN + 'BTNCannonTower.blp'), S('Carta Torreta centinela')),
                          (b'DL0S', b'DS42', S(BTN + 'BTNScatterRockets.blp'), S('Carta Bombardeo de artillería')),
                          (b'DL0S', b'DS43', S(BTN + 'BTNSelfDestruct.blp'), S('Carta Ataque aéreo')),
                          (b'DL0S', b'DS44', S(BTN + 'BTNFlare.blp'), S('Carta Balas de fósforo')),
                          (b'DL0S', b'DS45', S(BTN + 'BTNSnazzyPotion.blp'), S('Carta Analgésico'))]:
    base, _, mods = B[de]
    assert nid not in B and {m[0] for m in mods} >= {b'btxf', b'bnam'}, nid
    fila = (base, nid, [(mid, ty, tex if mid == b'btxf' else nom if mid == b'bnam' else v, end) for mid, ty, v, end in mods])
    btab[1].append(fila)
    B[nid] = fila

us, As, bs = encode(uver, utab), encode_w3a(aver, atab), encode(bver, btab)
assert encode(*parse(us)) == us and encode_w3a(*parse_w3a(As)) == As and encode(*parse(bs)) == bs
for p, b in [(u_out, us), (a_out, As), (b_out, bs)]:
    Path(p).write_bytes(b)
print('w3u +%d, w3a +4, w3b +7' % (4 + len(PIEZAS)))
