#!/usr/bin/env python3
"""v29m (01/12/2026): objetos del Shinigami rehecho, sobre los de v29l.

- Piezas nuevas (copias de hKk4, sin pérdida de vida): hKk5 mano demoníaca (ShiManoDemonio, Demon Hand de Judash137) y
  hKk6 empalamiento de cadena (ShiImpale, Chain Impale de Judash137).
- Descripciones de los puentes AKq1-AKq4 (Q en abanico, W de 1500, E con 2 Segadores, R de 10 s).
Uso: objetos_v29m.py ENTRADA.w3u ENTRADA.w3a SALIDA.w3u SALIDA.w3a
"""
from pathlib import Path
import struct, sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import encode, parse
from objetos_v12k import encode_w3a, parse_w3a

u_in, a_in, u_out, a_out = sys.argv[1:5]
S = lambda v: v.encode('utf-8')
F = lambda v: struct.pack('<f', v)
IMP = 'war3mapImported\\'

uver, utab = parse(Path(u_in).read_bytes())
aver, atab = parse_w3a(Path(a_in).read_bytes())
assert encode(uver, utab) == Path(u_in).read_bytes()
assert encode_w3a(aver, atab) == Path(a_in).read_bytes()
U = {r[1]: r for r in utab[1]}
A = {r[1]: r for r in atab[1]}

for nid, mdl, nom in [(b'hKk5', IMP + 'ShiManoDemonio.mdl', 'Mano demoníaca (Shinigami)'),
                      (b'hKk6', IMP + 'ShiImpale.mdl', 'Empalamiento de cadena (Shinigami)')]:
    assert nid not in U and b'hKk4' in U
    base, _, mods = U[b'hKk4']
    CU = {b'umdl': S(mdl), b'unam': S(nom)}
    assert {m[0] for m in mods} >= set(CU)
    utab[1].append((base, nid, [(mid, ty, CU.get(mid, v), end) for mid, ty, v, end in mods]))

PUENTE = {
    b'AKq1': ('Guadaña errante', 'Q', '3 copias del Segador salen en abanico hasta 900 dejando garras azules y vuelven. '
                                      'Cada alma que recogen las agranda y va contigo al volver. Con 3 o más almas, la '
                                      'técnica siguiente las gasta: más daño, escala y ritmo.'),
    b'AKq2': ('Cadenas del inframundo', 'W', 'Abre una puerta de 1500: durante 5 s salen cadenas de 2 en 2 que '
                                             'arrastran enemigos al centro con daño alto. Al cerrarse estalla y aturde.'),
    b'AKq3': ('Segador', 'E', 'Salen 2 Segadores que flotan 6 s y siegan a los enemigos cercanos; cada arma que tienes '
                              'acelera la siega. Al final, guadaña y mano demoníaca.'),
    b'AKq4': ('Infierno encadenado', 'R', 'Prisión de 1500 durante 10 s: cadenas del centro empalan enemigos de 2 en 2 '
                                          'muy alto y los arrastran por el aire; una mano demoníaca gigante golpea 3 '
                                          'veces y 2 Segadores vigilan el borde.'),
}
for bid, (nom, tecla, desc) in PUENTE.items():
    base, _, mods = A[bid]
    cd = [struct.unpack('<f', m[4])[0] for m in mods if m[0] == b'acdn']
    assert len(cd) == 1, bid
    CAMBIO = {b'aub1': S(desc + f'|n|n|cff808080Recarga {cd[0]:g} s, sin maná.|r')}
    assert {m[0] for m in mods} >= set(CAMBIO), bid
    fila = (base, bid, [(mid, ty, lvl, dat, CAMBIO.get(mid, v), end) for mid, ty, lvl, dat, v, end in mods])
    atab[1][atab[1].index(A[bid])] = fila
    A[bid] = fila
    print(bid.decode(), nom)

us, As = encode(uver, utab), encode_w3a(aver, atab)
assert encode(*parse(us)) == us and encode_w3a(*parse_w3a(As)) == As
Path(u_out).write_bytes(us)
Path(a_out).write_bytes(As)
print('w3u +2 (hKk5, hKk6), w3a 4 descripciones')
