#!/usr/bin/env python3
"""v28s (30/11/2026): objetos del Invoker (celda 4, técnicas 95-100), sobre los de v28r. Copias de filas de Ivan/Fénix.

- hInv (cuerpo y controlador): copia de hIvb con InvokerKael (Kael con la textura blanca de DotA) y BTNInvoker.
- hCpV (copia de la R): copia de hCpI con InvokerKael.
- dpv4 retrato del panel (RetratoInvoker.mdx), hMfV frente del MVP, hbiV barra de vida (HealthIconInvoker.mdx).
- DT4V icono de la celda; cartas DL0S-DL0X (Q W E R y las dos pasivas).
- Puentes AVq1-AVq4: copias de AFq1-AFq4 (las mismas recargas y una orden por botón); todos a punto (la E del Fénix
  era a unidad). Las pasivas no tienen puente real (AVqH, AVqS sólo identifican el factor en el j).
Uso: objetos_v28s.py ENTRADA.w3u ENTRADA.w3a ENTRADA.w3b SALIDA.w3u SALIDA.w3a SALIDA.w3b
"""
from pathlib import Path
import struct, sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import encode, parse
from objetos_v12k import encode_w3a, parse_w3a

u_in, a_in, b_in, u_out, a_out, b_out = sys.argv[1:7]
I = lambda v: struct.pack('<i', v)
S = lambda v: v.encode('utf-8')
BTN = 'ReplaceableTextures\\CommandButtons\\'
ICONO = S('war3mapImported\\BTNInvoker.blp')
MODELO = S('war3mapImported\\InvokerKael.mdl')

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


copia_u(b'hIvb', b'hInv', {b'umdl': MODELO, b'uico': ICONO, b'unam': S('Invoker'), b'upro': S('Invoker')})
copia_u(b'hCpI', b'hCpV', {b'umdl': MODELO, b'unam': S('Copia (Invoker)')})
copia_u(b'dpi2', b'dpv4', {b'umdl': S('war3mapImported\\RetratoInvoker.mdx'), b'unam': S('Retrato Invoker (v28s)')})
copia_u(b'hMfI', b'hMfV', {b'umdl': S('war3mapImported\\MvpFrenteInvoker.mdl'), b'unam': S('Invoker MVP')})
copia_u(b'hbiI', b'hbiV', {b'umdl': S('UI\\HealthBarsHorizontal\\HealthIconInvoker.mdx'), b'unam': S('Health icon Invoker')})

# --- puentes: copia de, nombre, tecla, icono, texto ---
PUENTE = {
    b'AVq1': (b'AFq1', 'Chaos Meteor', 'Q', 'BTNInfernal.blp',
              'Un meteorito cae en el punto y rueda 1550 hacia delante quemando todo a 300 a su paso.'),
    b'AVq2': (b'AFq2', 'EMP', 'W', 'BTNManaBurn.blp',
              'Una carga eléctrica crece 2,9 s en el suelo del punto y estalla: daño fuerte a 700.'),
    b'AVq3': (b'AFq3', 'Tornado', 'E', 'BTNTornado.blp',
              'Un tornado recorre 3200 hacia el punto y levanta 2,9 s a los enemigos que toca: en el aire se les '
              'sigue pudiendo dañar y al caer reciben daño.'),
    b'AVq4': (b'AFq4', 'Cataclismo', 'R', 'BTNStarfall.blp',
              'Una copia del Invoker sube al cielo sobre el punto entre rayos, lanza Deafening Blast en círculo '
              '(empuja y quita el ataque) y hace llover meteoritos y EMP 2,5 veces mayores, tornados y Sun Strike.'),
}
for bid, (de, nom, tecla, arte, desc) in PUENTE.items():
    assert bid not in A, bid
    base, _, mods = A[de]
    cd = [struct.unpack('<f', m[4])[0] for m in mods if m[0] == b'acdn']
    assert len(cd) == 1, bid
    CAMBIO = {b'anam': S('Invoker: ' + nom), b'ahky': S(tecla), b'aart': S(BTN + arte),
              b'atp1': S(f'{nom} (|cffffcc00{tecla}|r)'),
              b'aub1': S(desc + f'|n|n|cff808080Recarga {cd[0]:g} s, sin maná.|r'), b'Ncl2': I(2)}
    assert {m[0] for m in mods} >= set(CAMBIO), (bid, set(CAMBIO) - {m[0] for m in mods})
    atab[1].append((base, bid, [(mid, ty, lvl, dat, CAMBIO.get(mid, v), end) for mid, ty, lvl, dat, v, end in mods]))
    A[bid] = atab[1][-1]
    print(bid.decode(), nom, 'recarga', round(cd[0], 2))

# --- icono de la celda y cartas (btxf) ---
for de, nid, tex, nom in [(b'DT4I', b'DT4V', ICONO, S('BTN Invoker')),
                          (b'DL0L', b'DL0S', S(BTN + 'BTNInfernal.blp'), S('Carta Chaos Meteor')),
                          (b'DL0L', b'DL0T', S(BTN + 'BTNManaBurn.blp'), S('Carta EMP')),
                          (b'DL0L', b'DL0U', S(BTN + 'BTNTornado.blp'), S('Carta Tornado')),
                          (b'DL0L', b'DL0V', S(BTN + 'BTNStarfall.blp'), S('Carta Cataclismo')),
                          (b'DL0L', b'DL0W', S(BTN + 'BTNGlacier.blp'), S('Carta Muro de hielo')),
                          (b'DL0L', b'DL0X', S(BTN + 'BTNFlare.blp'), S('Carta Sun Strike'))]:
    base, _, mods = B[de]
    assert nid not in B and {m[0] for m in mods} >= {b'btxf', b'bnam'}, nid
    fila = (base, nid, [(mid, ty, tex if mid == b'btxf' else nom if mid == b'bnam' else v, end) for mid, ty, v, end in mods])
    btab[1].append(fila)
    B[nid] = fila

us, As, bs = encode(uver, utab), encode_w3a(aver, atab), encode(bver, btab)
assert encode(*parse(us)) == us and encode_w3a(*parse_w3a(As)) == As and encode(*parse(bs)) == bs
for p, b in [(u_out, us), (a_out, As), (b_out, bs)]:
    Path(p).write_bytes(b)
print('w3u +5, w3a +4, w3b +7')
