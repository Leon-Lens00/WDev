#!/usr/bin/env python3
"""v29w (01/12/2026): textos de los puentes de Tauren (ATb1-ATb4) y Cairne (ACb4-ACb6), sobre v29v.
Uso: objetos_v29w.py ENTRADA.w3a SALIDA.w3a
"""
from pathlib import Path
import struct, sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from objetos_v12k import encode_w3a, parse_w3a

a_in, a_out = sys.argv[1:3]
S = lambda v: v.encode('utf-8')
aver, atab = parse_w3a(Path(a_in).read_bytes())
assert encode_w3a(aver, atab) == Path(a_in).read_bytes()
A = {r[1]: r for r in atab[1]}
FIS = ' Las fisuras duran 6 s, dañan cada segundo, frenan y estallan con la R.'
# id: (nombre nuevo o None, tecla, descripción)
DESC = {
    b'ATb1': (None, 'Q', 'Una copia espiritual del Tauren carga hasta el punto (350 a 1500): golpea y lanza por el aire a '
              'cada enemigo que toca, deja una fisura y al final golpea el suelo alrededor.' + FIS),
    b'ATb2': (None, 'W', 'Lanza un tótem al punto (hasta 900): daña, aturde 1 s y abre 3 fisuras. Se queda 4 s ralentizando '
              'y dando pisotones que aturden; luego vuelve al Tauren dañando a su paso.' + FIS),
    b'ATb3': ('Salto sísmico', 'E', 'Una copia salta al punto (hasta 1000) y bota 3 veces hacia delante: cada bote pisa, '
              'aturde y deja una fisura; el último abre 4 ondas en cruz que dejan fisuras.' + FIS),
    b'ATb4': ('Terremoto ancestral', 'R', 'Definitiva. Terremoto de 10 s en 1500: estallan tus fisuras, caen rocas y 4 '
              'espíritus golpean el centro, suben muy alto y caen juntos con más daño. Al final un Tauren gigante pisa '
              'toda el área (3500), lanza por el aire y abre 8 fisuras.'),
    b'ACb4': (None, 'R', 'Definitiva. 10 s en 1500: círculo ancestral, 4 tótems del trueno que giran, 3 estampidas de kodos '
              'fantasma desde el centro y una tormenta de rayos. Al final, un trueno enorme en toda el área que aturde '
              '1,5 s.'),
    b'ACb5': (None, 'W', 'Lanza un tótem al punto (hasta 900) que daña al caer. Dura 6 s: atrae a los enemigos a 600 y cada '
              '0,5 s lanza rayos a 3 de ellos (hasta 6 con el tier) que saltan a 2 enemigos más.'),
    b'ACb6': (None, 'S', 'Marca al enemigo con más vida a 400 del punto; a los 3 s explota (500 en 300) y marca a 3 cercanos. '
              'Carga ancestral: cada golpe de técnica de Cairne carga al enemigo (2 si está marcado); con 4 cargas le cae '
              'un rayo (300).'),
}
for bid, (nom, tecla, desc) in DESC.items():
    base, _, mods = A[bid]
    cd = [struct.unpack('<f', m[4])[0] for m in mods if m[0] == b'acdn']
    assert len(cd) == 1 and sum(m[0] == b'aub1' for m in mods) == 1, bid
    cambio = {b'aub1': S(desc + f'|n|n|cff808080Recarga {cd[0]:g} s, sin maná.|r')}
    if nom:
        assert sum(m[0] in (b'anam', b'atp1') for m in mods) == 2, bid
        cambio[b'anam'] = S('Tauren: ' + nom)
        cambio[b'atp1'] = S(f'{nom} (|cffffcc00{tecla}|r)')
    fila = (base, bid, [(mid, ty, lvl, dat, cambio.get(mid, v), end) for mid, ty, lvl, dat, v, end in mods])
    atab[1][atab[1].index(A[bid])] = fila
    print(bid.decode(), nom or '')
As = encode_w3a(aver, atab)
assert encode_w3a(*parse_w3a(As)) == As
Path(a_out).write_bytes(As)
print('w3a', len(DESC), 'puentes')
