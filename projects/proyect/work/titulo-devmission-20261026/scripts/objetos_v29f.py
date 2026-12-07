#!/usr/bin/env python3
"""v29f (01/12/2026): objetos de Yetix rehecho, sobre los de v29e.

- hYk4 cubo de hielo: copia de hYk3 (pieza sin pérdida de vida) con el bloque del aliento de escarcha del juego.
- Descripciones de los puentes AYq1-AYq4 (Escarcha, Rayo glacial, Yetix volador, Era de hielo) y nombre de DY57.
Uso: objetos_v29f.py ENTRADA.w3u ENTRADA.w3a ENTRADA.w3b SALIDA.w3u SALIDA.w3a SALIDA.w3b
"""
from pathlib import Path
import struct, sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import encode, parse
from objetos_v12k import encode_w3a, parse_w3a

u_in, a_in, b_in, u_out, a_out, b_out = sys.argv[1:7]
S = lambda v: v.encode('utf-8')
F = lambda v: struct.pack('<f', v)

uver, utab = parse(Path(u_in).read_bytes())
aver, atab = parse_w3a(Path(a_in).read_bytes())
bver, btab = parse(Path(b_in).read_bytes())
assert encode(uver, utab) == Path(u_in).read_bytes()
assert encode_w3a(aver, atab) == Path(a_in).read_bytes()
assert encode(bver, btab) == Path(b_in).read_bytes()
U = {r[1]: r for r in utab[1]}
A = {r[1]: r for r in atab[1]}
B = {r[1]: r for r in btab[1]}

assert b'hYk4' not in U and b'hYk3' in U
base, _, mods = U[b'hYk3']
CU = {b'umdl': S('Abilities\\Spells\\Undead\\FreezingBreath\\FreezingBreathTargetArt.mdl'), b'unam': S('Cubo de hielo (Yetix)'),
      b'usca': F(1.)}
assert {m[0] for m in mods} >= set(CU)
utab[1].append((base, b'hYk4', [(mid, ty, CU.get(mid, v), end) for mid, ty, v, end in mods]))

PUENTE = {
    b'AYq1': ('Escarcha', 'Q', '3 bolas de escarcha en cono: cada una levanta un cubo de hielo que crece, toma impulso y cae '
                               'con fuerza (350 a 250, aturde 1,2 s).'),
    b'AYq2': ('Rayo glacial', 'W', 'Rayo de 1000 que congela 2 s a lo que cruza; detrás crece un muro de picos sobre un camino '
                                   'de hielo y al final estalla en 5 fragmentos.'),
    b'AYq3': ('Yetix volador', 'E', 'Una copia de Yetix vuela al punto y gira 5 s con un cubo de hielo dentro; cada baja tuya '
                                    'le suma 50 de área. Luego cae sobre el enemigo más cercano (900, congela 2,5 s).'),
    b'AYq4': ('Era de hielo', 'R', 'Pingüino girando en el centro: 8 s de ventisca en 900, pingüinos que se deslizan y 3 '
                                   'Yetix voladores; al final 3 anillos de picos (1000, congela 3 s).'),
}
for bid, (nom, tecla, desc) in PUENTE.items():
    base, _, mods = A[bid]
    cd = [struct.unpack('<f', m[4])[0] for m in mods if m[0] == b'acdn']
    assert len(cd) == 1, bid
    CAMBIO = {b'anam': S('Yetix: ' + nom), b'atp1': S(f'{nom} (|cffffcc00{tecla}|r)'),
              b'aub1': S(desc + f'|n|n|cff808080Recarga {cd[0]:g} s, sin maná.|r')}
    assert {m[0] for m in mods} >= set(CAMBIO), bid
    fila = (base, bid, [(mid, ty, lvl, dat, CAMBIO.get(mid, v), end) for mid, ty, lvl, dat, v, end in mods])
    atab[1][atab[1].index(A[bid])] = fila
    A[bid] = fila
    print(bid.decode(), nom)

base, _, mods = B[b'DY57']
fila = (base, b'DY57', [(mid, ty, S('Carta Yetix volador') if mid == b'bnam' else v, end) for mid, ty, v, end in mods])
btab[1][btab[1].index(B[b'DY57'])] = fila

us, As, bs = encode(uver, utab), encode_w3a(aver, atab), encode(bver, btab)
assert encode(*parse(us)) == us and encode_w3a(*parse_w3a(As)) == As and encode(*parse(bs)) == bs
for p, b in [(u_out, us), (a_out, As), (b_out, bs)]:
    Path(p).write_bytes(b)
print('w3u +1 (hYk4), w3a 4 descripciones, w3b 1 nombre')
