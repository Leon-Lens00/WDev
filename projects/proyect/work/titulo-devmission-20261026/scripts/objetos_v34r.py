#!/usr/bin/env python3
"""v34r (09/12/2026): descripciones de 'PoT0' Cargar y 'Arpc' Disparo cargado (sin F; Q W E R cargadas; ×10).
Uso: objetos_v34r.py IN_W3A OUT_W3A
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from objetos_v12k import encode_w3a, parse_w3a

a_in, a_out = sys.argv[1:3]
datos = Path(a_in).read_bytes()
aver, atab = parse_w3a(datos)
assert encode_w3a(aver, atab) == datos
A = {r[1]: i for i, r in enumerate(atab[1])}
K = lambda t: f'|cffffcc00{t}|r'
DES = {
    b'PoT0': 'Empieza a cargar (2,5 s); el disparo rápido sigue. Llena, A dispara el ' + K('disparo cargado') + ' junto al '
             'disparo normal, y Q W E R salen ' + K('cargadas') + ': con todas sus mejoras y +50 % de daño (la R trae '
             'clones que lanzan tu Q, W y E). Lanzar cualquiera gasta la carga; morir la pierde.|n|n|cff808080Sin maná.|r',
    b'Arpc': 'Un disparo de fuego del color de tu jugador, grande, rápido y que atraviesa: ×10 el daño del disparo '
             '(×15 y más grande con la mejora de carga). Sale junto al disparo normal. Gasta la carga.|n|n'
             '|cff808080Sin maná.|r',
}
for nid, d in DES.items():
    base, rid, mods = atab[1][A[nid]]
    n = 0
    nuevos = []
    for mid, ty, lv, dp, v, end in mods:
        if mid == b'aub1':
            v = d.encode('utf-8')
            n += 1
        nuevos.append((mid, ty, lv, dp, v, end))
    assert n == 1, (nid, n)
    atab[1][A[nid]] = (base, rid, nuevos)
Path(a_out).write_bytes(encode_w3a(aver, atab))
print('descripciones', len(DES))
