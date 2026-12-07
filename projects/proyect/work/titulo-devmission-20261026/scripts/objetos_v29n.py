#!/usr/bin/env python3
"""v29n (01/12/2026): objetos del Shinigami, sobre los de v29m.

- La Q pasa a ser Cadena maldita (nombre en AKq1 y en la carta DK60); descripciones de AKq1-AKq4.
Uso: objetos_v29n.py ENTRADA.w3a ENTRADA.w3b SALIDA.w3a SALIDA.w3b
"""
from pathlib import Path
import struct, sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import encode, parse
from objetos_v12k import encode_w3a, parse_w3a

a_in, b_in, a_out, b_out = sys.argv[1:5]
S = lambda v: v.encode('utf-8')

aver, atab = parse_w3a(Path(a_in).read_bytes())
bver, btab = parse(Path(b_in).read_bytes())
assert encode_w3a(aver, atab) == Path(a_in).read_bytes()
assert encode(bver, btab) == Path(b_in).read_bytes()
A = {r[1]: r for r in atab[1]}
B = {r[1]: r for r in btab[1]}

PUENTE = {
    b'AKq1': ('Cadena maldita', 'Q', 'Cadenas empalan a todos los enemigos del área y los maldicen 10 s. Si mueren en el '
                                     'aire, una cadena tuya los trae: alma azul. Todo maldito que muera da también un '
                                     'alma azul.'),
    b'AKq2': ('Cadenas del inframundo', 'W', 'Abre una puerta de 750: durante 5 s cadenas desde arriba arrastran enemigos '
                                             'de 2 en 2 al centro con daño alto. Al cerrarse estalla y aturde.'),
    b'AKq3': ('Segador', 'E', 'Salen 2 Segadores que flotan 6 s y siegan a los enemigos cercanos; cada arma que tienes '
                              'acelera la siega. Al final, guadaña y mano demoníaca.'),
    b'AKq4': ('Infierno encadenado', 'R', 'Prisión de 1500 durante 10 s: cadenas desde arriba empalan enemigos de 2 en 2 y '
                                          'los arrastran por el aire; guadañas la cruzan al azar, una mano demoníaca '
                                          'gigante golpea 3 veces y al cerrarse hace el daño completo de la R.'),
}
for bid, (nom, tecla, desc) in PUENTE.items():
    base, _, mods = A[bid]
    cd = [struct.unpack('<f', m[4])[0] for m in mods if m[0] == b'acdn']
    assert len(cd) == 1, bid
    CAMBIO = {b'aub1': S(desc + f'|n|n|cff808080Recarga {cd[0]:g} s, sin maná.|r')}
    if bid == b'AKq1':
        CAMBIO.update({b'anam': S('Shinigami: ' + nom), b'atp1': S(f'{nom} (|cffffcc00{tecla}|r)')})
    assert {m[0] for m in mods} >= set(CAMBIO), bid
    fila = (base, bid, [(mid, ty, lvl, dat, CAMBIO.get(mid, v), end) for mid, ty, lvl, dat, v, end in mods])
    atab[1][atab[1].index(A[bid])] = fila
    A[bid] = fila
    print(bid.decode(), nom)

base, _, mods = B[b'DK60']
assert [m[2] for m in mods if m[0] == b'bnam'] == [S('Carta Guadaña errante')]
fila = (base, b'DK60', [(mid, ty, S('Carta Cadena maldita') if mid == b'bnam' else v, end) for mid, ty, v, end in mods])
btab[1][btab[1].index(B[b'DK60'])] = fila

As, bs = encode_w3a(aver, atab), encode(bver, btab)
assert encode_w3a(*parse_w3a(As)) == As and encode(*parse(bs)) == bs
Path(a_out).write_bytes(As)
Path(b_out).write_bytes(bs)
print('w3a 4 descripciones y nombre de la Q, w3b 1 nombre')
