#!/usr/bin/env python3
"""v29s (01/12/2026): piezas de sangre de Lob y textos de E (Nubes de sangre) y R (Luna de sangre), sobre v29r.

- Piezas (copias de hLk1: voladoras, Aloc, sin pérdida de vida): hLk3 orbe del Frenesí (LobOrbe), hLk4 gota de la Q
  (LobGota), hLk5 misil de sangre de la R (LobMisil), hLk6 nube de sangre (LobNube), hLk7 explosión de sangre
  (LobExplosion), hLk8 estallido grande de la R (LobUDeath).
- ALq1, ALq3, ALq4 y la carta DW50 con los textos nuevos.
Uso: objetos_v29s.py ENTRADA.w3u ENTRADA.w3a ENTRADA.w3b SALIDA.w3u SALIDA.w3a SALIDA.w3b
"""
from pathlib import Path
import struct, sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import encode, parse
from objetos_v12k import encode_w3a, parse_w3a

u_in, a_in, b_in, u_out, a_out, b_out = sys.argv[1:7]
S = lambda v: v.encode('utf-8')
uver, utab = parse(Path(u_in).read_bytes())
aver, atab = parse_w3a(Path(a_in).read_bytes())
bver, btab = parse(Path(b_in).read_bytes())
assert encode(uver, utab) == Path(u_in).read_bytes()
assert encode_w3a(aver, atab) == Path(a_in).read_bytes() and encode(bver, btab) == Path(b_in).read_bytes()
U = {r[1]: r for r in utab[1]}
A = {r[1]: r for r in atab[1]}
B = {r[1]: r for r in btab[1]}

IMP = 'war3mapImported\\'
for nid, mdl, nom in [(b'hLk3', 'LobOrbe.mdx', 'Orbe del Frenesí (Lob)'), (b'hLk4', 'LobGota.mdx', 'Gota de sangre (Lob)'),
                      (b'hLk5', 'LobMisil.mdx', 'Misil de sangre (Lob)'), (b'hLk6', 'LobNube.mdx', 'Nube de sangre (Lob)'),
                      (b'hLk7', 'LobExplosion.mdx', 'Explosión de sangre (Lob)'),
                      (b'hLk8', 'LobUDeath.mdx', 'Estallido de sangre (Lob)')]:
    base, _, mods = U[b'hLk1']
    assert nid not in U
    fila = (base, nid, [(mid, ty, {b'umdl': S(IMP + mdl), b'unam': S(nom)}.get(mid, v), end) for mid, ty, v, end in mods])
    utab[1].append(fila)
    U[nid] = fila

PUENTE = {
    b'ALq1': ('Embestida en cadena', 'Q', None, 'Lob embiste hasta 750 con zarpazos que hacen sangrar; cada enemigo que '
              'toca recibe una gota de sangre que cae del cielo y estalla. Al llegar salta a otro que sangre a 600 (hasta 3 '
              'saltos). Desatada: 5 saltos y X carmesí.'),
    b'ALq3': ('Nubes de sangre', 'E', 'DW50', '5 nubes de sangre 5 s alrededor de Lob: cada 0,5 s lanzan un rayo de sangre '
              'que estalla en su blanco y lo hace sangrar; al matarlo buscan otro. Desatada: 7 nubes 7 s.'),
    b'ALq4': ('Luna de sangre', 'R', None, 'Luna de sangre 10 s en 1750: estampidas de lobos rojos desde el centro, lluvia '
              'de misiles de sangre, 3 nubes gigantes, copia que caza 12 presas y 4 lobos fantasma; al final, zarpazo enorme. '
              'Desatada: 14 s, 16 presas y 4 nubes.'),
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
    if carta:
        cb = carta.encode()
        base, _, mods = B[cb]
        assert sum(m[0] == b'bnam' for m in mods) == 1
        fila = (base, cb, [(mid, ty, S('Carta ' + nom) if mid == b'bnam' else v, end) for mid, ty, v, end in mods])
        btab[1][btab[1].index(B[cb])] = fila
    print(bid.decode(), nom)

Us, As, Bs = encode(uver, utab), encode_w3a(aver, atab), encode(bver, btab)
assert encode(*parse(Us)) == Us and encode_w3a(*parse_w3a(As)) == As and encode(*parse(Bs)) == Bs
Path(u_out).write_bytes(Us)
Path(a_out).write_bytes(As)
Path(b_out).write_bytes(Bs)
print('w3u +6 piezas, w3a 3 puentes, w3b 1 carta')
