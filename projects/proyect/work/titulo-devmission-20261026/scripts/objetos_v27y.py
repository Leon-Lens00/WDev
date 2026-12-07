#!/usr/bin/env python3
"""v27y (30/11/2026): objetos del Fénix sobre los de v27x.

- Recargas como los demás personajes (mismos bytes que Tauren/Cairne/Ivan): AFq1 = ATb1, AFq2 = ATb2, AFq3 = ATb3,
  AFq4 = ATb4 (9,75 / 14,62 / 14,62 / 27 s).
- AFq2 (W) pasa a sin blanco: invoca 4 espíritus de fuego. AFq5 nuevo (copia de la AFq2 de v27x, al punto, 0,3 s,
  mismo hueco y tecla W): lanza un espíritu.
- hFn1 (bomba de cada espíritu) a escala 0,22 (radio ~300).
Uso: objetos_v27y.py ENTRADA.w3u ENTRADA.w3a SALIDA.w3u SALIDA.w3a
"""
from pathlib import Path
import struct, sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import encode, parse
from objetos_v12k import encode_w3a, parse_w3a

u_in, a_in, u_out, a_out = sys.argv[1:5]
I = lambda v: struct.pack('<i', v)
R = lambda v: struct.pack('<f', v)
S = lambda v: v.encode('utf-8')
uver, utab = parse(Path(u_in).read_bytes())
aver, atab = parse_w3a(Path(a_in).read_bytes())
assert encode(uver, utab) == Path(u_in).read_bytes() and encode_w3a(aver, atab) == Path(a_in).read_bytes()
A = {r[1]: r for r in atab[1]}
assert b'AFq5' not in A


def campo(fila, mid):
    v = [m[4] for m in fila[2] if m[0] == mid]
    assert len(v) == 1, (fila[1], mid)
    return v[0]


def cambia_a(bid, cambios):
    base, nid, mods = A[bid]
    assert {m[0] for m in mods} >= set(cambios), (bid, set(cambios) - {m[0] for m in mods})
    fila = (base, nid, [(mid, ty, lvl, dat, cambios.get(mid, v), end) for mid, ty, lvl, dat, v, end in mods])
    atab[1][atab[1].index(A[bid])] = fila
    A[bid] = fila


cd = {b: campo(A[t], b'acdn') for b, t in [(b'AFq1', b'ATb1'), (b'AFq2', b'ATb2'), (b'AFq3', b'ATb3'), (b'AFq4', b'ATb4')]}
txt = {b: struct.unpack('<f', v)[0] for b, v in cd.items()}
rec = lambda b: ('%.2f' % txt[b]).rstrip('0').rstrip('.').replace('.', ',')
# AFq5: la W de v27x tal cual (al punto) con otro nombre, texto y recarga.
base, _, mods = A[b'AFq2']
CAMBIO = {b'anam': S('Fénix: Lanzar espíritu'), b'atp1': S('Lanzar espíritu (|cffffcc00W|r)'),
          b'aub1': S('Lanza al punto uno de los espíritus de fuego: estalla como una bomba, frena 3 s y deja 3 s un '
                     'rayo del cielo que sigue quemando alrededor.'), b'acdn': R(0.3)}
atab[1].append((base, b'AFq5', [(mid, ty, lvl, dat, CAMBIO.get(mid, v), end) for mid, ty, lvl, dat, v, end in mods]))
A[b'AFq5'] = atab[1][-1]
DESC = {
    b'AFq1': 'Una copia del Fénix vuela en una elipse hacia el punto y vuelve: quema una vez a cada enemigo que toca y '
             'lo frena 4 s.',
    b'AFq2': 'Cuatro espíritus de fuego giran 20 s alrededor del Fénix. Mientras queden, W lanza uno al punto.',
    b'AFq3': 'Elige un enemigo: dos copias, a cada lado del Fénix, le lanzan un rayo 5 s. Quema cerca del blanco y algo '
             'menos a lo largo del rayo. Si muere, salta al enemigo más cercano.',
    b'AFq4': 'Dos copias hacen Icarus en espejo hacia el punto, giran juntas y nace un huevo de 10 s: 4 rayos a '
             'enemigos distintos, fénix que salen y vuelven y bolas solares. Al final estalla y aturde 1 s.',
}
for b in DESC:
    c = {b'acdn': cd[b], b'aub1': S(DESC[b] + f'|n|n|cff808080Recarga {rec(b)} s, sin maná.|r')}
    if b == b'AFq2':
        c.update({b'Ncl2': I(0), b'anam': S('Fénix: Espíritus de fuego'), b'atp1': S('Espíritus de fuego (|cffffcc00W|r)')})
    cambia_a(b, c)

U = {r[1]: r for r in utab[1]}
base, nid, mods = U[b'hFn1']
fila = (base, nid, [(mid, ty, R(0.22) if mid == b'usca' else v, end) for mid, ty, v, end in mods])
utab[1][utab[1].index(U[b'hFn1'])] = fila

us, As = encode(uver, utab), encode_w3a(aver, atab)
assert encode(*parse(us)) == us and encode_w3a(*parse_w3a(As)) == As
Path(u_out).write_bytes(us)
Path(a_out).write_bytes(As)
print('w3a +1 (AFq5), recargas', ', '.join(rec(b) for b in DESC), '; hFn1 0,22')
