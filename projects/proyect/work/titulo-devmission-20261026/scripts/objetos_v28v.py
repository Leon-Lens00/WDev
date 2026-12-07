#!/usr/bin/env python3
"""v28v (01/12/2026): botones del Invoker reordenados. AVq2 (W) pasa a Tornado, AVq3 (E) a Deafening Blast; texto de la
R (varios Deafening Blast). Cartas DL0Y (Deafening Blast) y DL0Z (pasiva: blast en círculo). Recargas sin cambiar.
Uso: objetos_v28v.py ENTRADA.w3a ENTRADA.w3b SALIDA.w3a SALIDA.w3b
"""
from pathlib import Path
import struct, sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import encode, parse
from objetos_v12k import encode_w3a, parse_w3a

a_in, b_in, a_out, b_out = sys.argv[1:5]
S = lambda v: v.encode('utf-8')
BTN = 'ReplaceableTextures\\CommandButtons\\'
aver, atab = parse_w3a(Path(a_in).read_bytes())
bver, btab = parse(Path(b_in).read_bytes())
assert encode_w3a(aver, atab) == Path(a_in).read_bytes() and encode(bver, btab) == Path(b_in).read_bytes()
A = {r[1]: k for k, r in enumerate(atab[1])}
B = {r[1]: r for r in btab[1]}
PUENTE = {
    b'AVq2': ('Tornado', 'W', 'BTNTornado.blp',
              'Un tornado recorre 3200 hacia el punto y levanta 2,9 s a los enemigos que toca: en el aire se les '
              'sigue pudiendo dañar y al caer reciben daño.'),
    b'AVq3': ('Deafening Blast', 'E', 'BTNWandOfNeutralization.blp',
              'Una onda sónica avanza 1000 hacia el punto: daña, empuja y quita el ataque 4 s a lo que toca.'),
    b'AVq4': ('Cataclismo', 'R', 'BTNStarfall.blp',
              'Una copia del Invoker sube al cielo sobre el punto entre rayos y lanza Deafening Blast en círculo '
              '5 veces (empuja y quita el ataque) mientras llueven meteoritos y EMP 2,5 veces mayores, tornados y '
              'Sun Strike.'),
}
for bid, (nom, tecla, arte, desc) in PUENTE.items():
    base, _, mods = atab[1][A[bid]]
    cd = [struct.unpack('<f', m[4])[0] for m in mods if m[0] == b'acdn']
    hk = [m[4] for m in mods if m[0] == b'ahky']
    assert len(cd) == 1 and hk == [S(tecla)], bid
    c = {b'anam': S('Invoker: ' + nom), b'aart': S(BTN + arte), b'atp1': S(f'{nom} (|cffffcc00{tecla}|r)'),
         b'aub1': S(desc + f'|n|n|cff808080Recarga {cd[0]:g} s, sin maná.|r')}
    assert {m[0] for m in mods} >= set(c), bid
    atab[1][A[bid]] = (base, bid, [(mid, ty, lvl, dat, c.get(mid, v), end) for mid, ty, lvl, dat, v, end in mods])
    print(bid.decode(), nom, 'recarga', round(cd[0], 2))
for nid, arte, nom in [(b'DL0Y', 'BTNWandOfNeutralization.blp', 'Carta Deafening Blast'),
                       (b'DL0Z', 'BTNHowlOfTerror.blp', 'Carta Blast en círculo')]:
    base, _, mods = B[b'DL0L']
    assert nid not in B, nid
    fila = (base, nid, [(mid, ty, S(BTN + arte) if mid == b'btxf' else S(nom) if mid == b'bnam' else v, end)
                        for mid, ty, v, end in mods])
    btab[1].append(fila)
    B[nid] = fila
As, bs = encode_w3a(aver, atab), encode(bver, btab)
assert encode_w3a(*parse_w3a(As)) == As and encode(*parse(bs)) == bs
Path(a_out).write_bytes(As)
Path(b_out).write_bytes(bs)
print('w3a 3 cambiados, w3b +2')
