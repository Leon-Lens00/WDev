#!/usr/bin/env python3
"""v29g (01/12/2026): descripciones de los puentes de Yetix AYq1 (Escarcha), AYq3 (Yetix volador) y AYq4 (Era de hielo).
Uso: objetos_v29g.py ENTRADA.w3a SALIDA.w3a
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
PUENTE = {
    b'AYq1': '3 bolas de escarcha en cono: cada una levanta un cubo de hielo que crece, sube alto tomando impulso y cae '
             'con fuerza (350 a 250, aturde 1,2 s).',
    b'AYq3': 'Una copia de Yetix vuela al punto y gira 5 s con un cubo de hielo; en cada vuelta lanza una bola de la '
             'Escarcha y cada baja tuya le suma 50 de área. Luego cae sobre el enemigo más cercano (900, congela 2,5 s).',
    b'AYq4': 'Pingüino gigante girando: 8 s de ventisca en 900 que te cura, pingüinos que se deslizan y 3 Yetix voladores; '
             '3 anillos de picos (1000, congela 3 s) y el pingüino, forrado de hielo, se lanza (1500 a 600, congela 3 s).',
}
for bid, desc in PUENTE.items():
    base, _, mods = A[bid]
    cd = [struct.unpack('<f', m[4])[0] for m in mods if m[0] == b'acdn']
    assert len(cd) == 1 and sum(m[0] == b'aub1' for m in mods) == 1, bid
    v = S(desc + f'|n|n|cff808080Recarga {cd[0]:g} s, sin maná.|r')
    fila = (base, bid, [(mid, ty, lvl, dat, v if mid == b'aub1' else w, end) for mid, ty, lvl, dat, w, end in mods])
    atab[1][atab[1].index(A[bid])] = fila
    print(bid.decode())
b = encode_w3a(aver, atab)
assert encode_w3a(*parse_w3a(b)) == b
Path(a_out).write_bytes(b)
print('w3a 3 descripciones')
