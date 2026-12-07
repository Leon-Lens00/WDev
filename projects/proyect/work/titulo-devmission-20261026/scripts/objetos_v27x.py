#!/usr/bin/env python3
"""v27x (30/11/2026): objetos del Fénix (celda 3, técnicas 89-92), sobre los de v27w. Todo copia filas de Ivan.

- hFnx (cuerpo y controlador): copia de hIvb con units\\human\\phoenix\\phoenix.mdl, BTNMarkOfFire, escala 0,75.
- hCpF (copia de las técnicas): copia de hCpI con el modelo del fénix, escala 0,75.
- hFe1 (huevo de la R): copia de hIv5 con PhoenixEgg.mdl, sin altura de vuelo, escala 1,3.
- hFn1 (explosión de la W): copia de hIv5 sin altura de vuelo y escala 0,3 (radio ~400).
- dpf3 retrato (RetratoFenix.mdx), hMfF frente del MVP (MvpFrenteFenix.mdx), hbiF barra (HealthIconFenix.mdx).
- DT4F icono de la celda; cartas DL0L-DL0O (Q W E R).
- Puentes AFq1-AFq4, copias de AIq1 (punto); la E apunta a unidad enemiga (Ncl2 1, atar).
Uso: objetos_v27x.py ENTRADA.w3u ENTRADA.w3a ENTRADA.w3b SALIDA.w3u SALIDA.w3a SALIDA.w3b
"""
from pathlib import Path
import struct, sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import encode, parse
from objetos_v12k import encode_w3a, parse_w3a

u_in, a_in, b_in, u_out, a_out, b_out = sys.argv[1:7]
Z = b'\0\0\0\0'
I = lambda v: struct.pack('<i', v)
R = lambda v: struct.pack('<f', v)
S = lambda v: v.encode('utf-8')
BTN = 'ReplaceableTextures\\CommandButtons\\'
ICONO = S(BTN + 'BTNMarkOfFire.blp')
FENIX = S('units\\human\\phoenix\\phoenix.mdl')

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


copia_u(b'hIvb', b'hFnx', {b'umdl': FENIX, b'uico': ICONO, b'unam': S('Fénix'), b'upro': S('Fénix'), b'usca': R(0.75)})
copia_u(b'hCpI', b'hCpF', {b'umdl': FENIX, b'unam': S('Copia (Fénix)'), b'usca': R(0.75)})
copia_u(b'hIv5', b'hFe1', {b'umdl': S('units\\human\\phoenix\\PhoenixEgg.mdl'), b'unam': S('Huevo (Fénix)'),
                          b'umvh': R(0.), b'usca': R(1.3)})
copia_u(b'hIv5', b'hFn1', {b'unam': S('Bola solar (Fénix)'), b'umvh': R(0.), b'usca': R(0.3)})
copia_u(b'dpi2', b'dpf3', {b'umdl': S('war3mapImported\\RetratoFenix.mdx'), b'unam': S('Retrato Fénix (v27x)')})
copia_u(b'hMfI', b'hMfF', {b'umdl': S('war3mapImported\\MvpFrenteFenix.mdl'), b'unam': S('Fénix MVP')})
copia_u(b'hbiI', b'hbiF', {b'umdl': S('UI\\HealthBarsHorizontal\\HealthIconFenix.mdx'), b'unam': S('Health icon Fénix')})

# --- puentes: nombre, tecla, icono, objetivo (1 unidad, 2 punto), recarga, botón (x), texto ---
PUENTE = {
    b'AFq1': ('Icarus Dive', 'Q', 'BTNWallOfFire.blp', 2, 20., 0,
              'Una copia del Fénix vuela en una elipse hacia el punto y vuelve: quema una vez a cada enemigo que '
              'toca y lo frena 4 s.'),
    b'AFq2': ('Bola solar', 'W', 'BTNFireBolt.blp', 2, 30., 1,
              'Lanza una bola de fuego al punto: estalla como una bomba y deja 3 s un rayo del cielo que sigue '
              'quemando alrededor.'),
    b'AFq3': ('Rayo solar', 'E', 'BTNOrbOfFire.blp', 1, 30., 2,
              'Elige un enemigo: dos copias, a cada lado del Fénix, le lanzan un rayo 5 s. Quema cerca del blanco y '
              'algo menos a lo largo del rayo. Si muere, salta al enemigo más cercano.'),
    b'AFq4': ('Supernova', 'R', 'BTNPhoenixEgg.blp', 2, 90., 3,
              'Dos copias hacen Icarus en espejo hacia el punto, giran juntas y nace un huevo de 10 s: 4 rayos a '
              'enemigos distintos, fénix que salen y vuelven y bolas solares. Al final estalla y aturde 1 s.'),
}
for bid, (nom, tecla, arte, obj, cd, bx, desc) in PUENTE.items():
    CAMBIO = {b'anam': S('Fénix: ' + nom), b'ahky': S(tecla), b'aart': S(BTN + arte),
              b'atp1': S(f'{nom} (|cffffcc00{tecla}|r)'),
              b'aub1': S(desc + f'|n|n|cff808080Recarga {cd:g} s, sin maná.|r'),
              b'acdn': R(cd), b'amcs': I(0), b'Ncl2': I(obj), b'abpx': I(bx)}
    assert bid not in A, bid
    base, _, mods = A[b'AIq1']
    assert {m[0] for m in mods} >= set(CAMBIO), (bid, set(CAMBIO) - {m[0] for m in mods})
    nuevos = [(mid, ty, lvl, dat, CAMBIO.get(mid, v), end) for mid, ty, lvl, dat, v, end in mods]
    if obj == 1:
        assert b'atar' not in {m[0] for m in mods}
        nuevos.append((b'atar', 3, 1, 0, S('air,ground,enemy,neutral'), Z))
    atab[1].append((base, bid, nuevos))
    A[bid] = atab[1][-1]

# --- icono de la celda y cartas (btxf) ---
for de, nid, tex, nom in [(b'DT4I', b'DT4F', ICONO, S('BTN Fénix')),
                          (b'DL0F', b'DL0L', S(BTN + 'BTNWallOfFire.blp'), S('Carta AFq1')),
                          (b'DL0F', b'DL0M', S(BTN + 'BTNFireBolt.blp'), S('Carta AFq2')),
                          (b'DL0F', b'DL0N', S(BTN + 'BTNOrbOfFire.blp'), S('Carta AFq3')),
                          (b'DL0F', b'DL0O', S(BTN + 'BTNPhoenixEgg.blp'), S('Carta AFq4'))]:
    base, _, mods = B[de]
    assert nid not in B and {m[0] for m in mods} >= {b'btxf', b'bnam'}, nid
    fila = (base, nid, [(mid, ty, tex if mid == b'btxf' else nom if mid == b'bnam' else v, end) for mid, ty, v, end in mods])
    btab[1].append(fila)
    B[nid] = fila

us, As, bs = encode(uver, utab), encode_w3a(aver, atab), encode(bver, btab)
assert encode(*parse(us)) == us and encode_w3a(*parse_w3a(As)) == As and encode(*parse(bs)) == bs
for p, b in [(u_out, us), (a_out, As), (b_out, bs)]:
    Path(p).write_bytes(b)
print('w3u +7, w3a +4, w3b +5')
