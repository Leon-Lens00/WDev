#!/usr/bin/env python3
"""v32u (06/12/2026): archivos de terreno del mapa a partir del guardado de Leon (Viaje-Puntos-v32u-b) y de v32t.

- war3map.w3e: el del guardado sin el 17.º tile (Zbkl) ni el 3.er cliff (CAdi), que no usa ningún vértice (el motor
  sólo admite 16 tiles y 2 cliffs; el índice de tile ocupa 4 bits).
- war3map.w3i: el de v32t con los límites de cámara, márgenes y tamaño jugable del guardado.
- war3map.imp: el de v32t sin los 45 BG_*.mdx (Battlegrounds ya no está) y con los importados nuevos del guardado.
- war3map.wpm y war3map.doo: los del guardado, copiados.
Escribe también nuevos.txt (archivos nuevos, ruta del MPQ) y quitados.txt.
Uso: terreno_v32u.py DIR_V32T DIR_B SALIDA
"""
import shutil
import struct
import sys
from pathlib import Path

T, B, S = (Path(a) for a in sys.argv[1:4])
S.mkdir(parents=True, exist_ok=True)

# ---- w3e ----
b = (B / 'war3map.w3e').read_bytes()
n = struct.unpack_from('<I', b, 13)[0]
tiles = [b[17 + 4 * i:21 + 4 * i] for i in range(n)]
p = 17 + 4 * n
c = struct.unpack_from('<I', b, p)[0]
cliffs = [b[p + 4 + 4 * i:p + 8 + 4 * i] for i in range(c)]
q = p + 4 + 4 * c
W, H = struct.unpack_from('<II', b, q)
v0 = q + 16
assert len(b) == v0 + 7 * W * H
assert tiles[16:] == [b'Zbkl'] and cliffs[2:] == [b'CAdi'], (tiles, cliffs)
usados_c = {b[v0 + 7 * i + 6] >> 4 for i in range(W * H)}
assert usados_c <= {0, 1, 15}, usados_c
w3e = (b[:13] + struct.pack('<I', 16) + b''.join(tiles[:16]) + struct.pack('<I', 2) + b''.join(cliffs[:2]) + b[q:])
(S / 'war3map.w3e').write_bytes(w3e)

# ---- w3i ----
def campos(x):
    i = 12
    for _ in range(4):
        i = x.index(b'\0', i) + 1
    return i


wt, wb = (T / 'war3map.w3i').read_bytes(), (B / 'war3map.w3i').read_bytes()
assert struct.unpack_from('<I', wt, 0)[0] == struct.unpack_from('<I', wb, 0)[0] == 25
it, ib = campos(wt), campos(wb)
# 8 reales de cámara, 4 márgenes, ancho y alto jugables
w3i = wt[:it] + wb[ib:ib + 56] + wt[it + 56:]
assert len(w3i) == len(wt)
(S / 'war3map.w3i').write_bytes(w3i)

# ---- imp ----
def imp(x):
    v, k = struct.unpack_from('<II', x, 0)
    assert v == 1
    i, out = 8, []
    for _ in range(k):
        j = x.index(b'\0', i + 1)
        out.append((x[i], x[i + 1:j]))
        i = j + 1
    assert i == len(x)
    return out


lt, lb = imp((T / 'war3map.imp').read_bytes()), imp((B / 'war3map.imp').read_bytes())
quitados = [nm for fl, nm in lt if nm.startswith(b'war3mapImported\\BG_')]
assert len(quitados) == 45
nt = {nm.lower() for fl, nm in lt}
nuevos = [(fl, nm) for fl, nm in lb if nm.lower() not in nt]
for fl, nm in nuevos:
    assert (B / nm.decode().replace('\\', '/')).is_file(), nm
fin = [(fl, nm) for fl, nm in lt if nm not in quitados] + nuevos
(S / 'war3map.imp').write_bytes(struct.pack('<II', 1, len(fin)) + b''.join(bytes([fl]) + nm + b'\0' for fl, nm in fin))
(S / 'nuevos.txt').write_text(''.join(nm.decode() + '\n' for fl, nm in nuevos))
(S / 'quitados.txt').write_text(''.join(nm.decode() + '\n' for nm in quitados))

for f in ('war3map.wpm', 'war3map.doo'):
    shutil.copyfile(B / f, S / f)
print('w3e', len(tiles), '->16 tiles,', len(cliffs), '->2 cliffs; w3i', struct.unpack_from('<8f', w3i, it)[:4],
      '; imp', len(lt), '->', len(fin), '(fuera', len(quitados), ', nuevos', len(nuevos), ')')
