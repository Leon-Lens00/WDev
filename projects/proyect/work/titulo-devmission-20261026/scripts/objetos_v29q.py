#!/usr/bin/env python3
"""v29q (01/12/2026): textos de los puentes de Lob (ALq1-ALq4) y nombres de sus cartas (DW48-DW51), sobre v29p.
Uso: objetos_v29q.py ENTRADA.w3a ENTRADA.w3b SALIDA.w3a SALIDA.w3b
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
assert encode_w3a(aver, atab) == Path(a_in).read_bytes() and encode(bver, btab) == Path(b_in).read_bytes()
A = {r[1]: r for r in atab[1]}
B = {r[1]: r for r in btab[1]}

PUENTE = {
    b'ALq1': ('Embestida en cadena', 'Q', 'DW48', 'Lob embiste hasta 750 con zarpazos que hacen sangrar; al llegar salta a otro '
              'enemigo que sangre a 600 (hasta 3 saltos) y cierra con zarpazo doble. Desatada: 5 saltos y X carmesí.'),
    b'ALq2': ('Aullido de la manada', 'W', 'DW49', 'Aullido que frena 3 s y hace sangrar a 700; 2 lobos fantasma cazan 8 s a '
              'los que sangran. Desatada: 4 lobos que estallan al final.'),
    b'ALq3': ('Estallido de sangre', 'E', 'DW50', 'Anillo de zarpazos que estalla el sangrado a 600 (350 por marca) y te cura '
              'por cada marca. Desatada: el estallido salta a los que sangran cerca.'),
    b'ALq4': ('Luna de sangre', 'R', 'DW51', 'Luna de sangre 10 s en 900: copia gigante que caza 12 presas, 4 lobos fantasma '
              'y disparos con doble sangrado; al final, zarpazo enorme. Desatada: 14 s y 16 presas.'),
}
for bid, (nom, tecla, carta, desc) in PUENTE.items():
    base, _, mods = A[bid]
    cd = [struct.unpack('<f', m[4])[0] for m in mods if m[0] == b'acdn']
    assert len(cd) == 1, bid
    CAMBIO = {b'anam': S('Lob: ' + nom), b'atp1': S(f'{nom} (|cffffcc00{tecla}|r)'),
              b'aub1': S(desc + f'|n|n|cff808080Recarga {cd[0]:g} s, sin maná.|r')}
    assert {m[0] for m in mods} >= set(CAMBIO), bid
    fila = (base, bid, [(mid, ty, lvl, dat, CAMBIO.get(mid, v), end) for mid, ty, lvl, dat, v, end in mods])
    atab[1][atab[1].index(A[bid])] = fila
    cb = carta.encode()
    base, _, mods = B[cb]
    assert sum(m[0] == b'bnam' for m in mods) == 1
    fila = (base, cb, [(mid, ty, S('Carta ' + nom) if mid == b'bnam' else v, end) for mid, ty, v, end in mods])
    btab[1][btab[1].index(B[cb])] = fila
    print(bid.decode(), carta, nom)

As, bs = encode_w3a(aver, atab), encode(bver, btab)
assert encode_w3a(*parse_w3a(As)) == As and encode(*parse(bs)) == bs
Path(a_out).write_bytes(As)
Path(b_out).write_bytes(bs)
print('w3a 4 puentes, w3b 4 cartas')
