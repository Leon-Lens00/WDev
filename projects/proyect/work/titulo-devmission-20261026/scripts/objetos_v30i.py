#!/usr/bin/env python3
"""v30i (03/12/2026): objetos e imports nuevos de Dev Mission v30i.

- CharlaMarco.blp ('DCH1'): la caja de charla de v30e (charla-v30e/CharlaCaja.png) sólo con el bloque del retrato y su
  hueco transparente; va delante del retrato para taparle los bordes, como el marco del diálogo inicial (Leon: "el
  portrait esta al aire y no esta cubierto sus borde como en el panel de la intro").
- Iconos con texturas del propio juego (sin imports): misiones 'DMB0'-'DMB3' y maldiciones 'DMA0'-'DMAF'.
- w3q 'Rdjv': +75 % de vida de los jefes por jugador de más (antes +35 %; Leon: "subiran ahora 75% por jugador activo").
Uso (Pillow de plot-env): objetos_v30i.py CharlaCaja.png IN_W3B OUT_W3B IN_IMP OUT_IMP IN_W3Q OUT_W3Q DIR_TEXTURA
"""
from collections import deque
from pathlib import Path
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from PIL import Image
from w3b_modos import add
from objetos_v12k import encode_w3a, parse_w3a
from w3b_titulo import parse, encode

png, w3b_in, w3b_out, imp_in, imp_out, q_in, q_out, tex = sys.argv[1:9]
tex = Path(tex)
tex.mkdir(exist_ok=True)

# Marco del retrato: hueco negro (centro 70, 68 en 512 × 128) a transparente; fuera el panel de texto (x >= 150).
im = Image.open(png).convert('RGBA')
px = im.load()
w, h = im.size
assert (w, h) == (512, 128)
assert px[70, 68][3] > 200 and sum(px[70, 68][:3]) < 40, px[70, 68]
vis = set()
q = deque([(70, 68)])
n = 0
while q:
    x, y = q.popleft()
    if not (0 <= x < w and 0 <= y < h) or (x, y) in vis:
        continue
    vis.add((x, y))
    r, g, b, a = px[x, y]
    if a < 200 or r + g + b >= 40:
        continue
    px[x, y] = (0, 0, 0, 0)
    n += 1
    q.extend(((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))
assert 6000 < n < 9000, n
for y in range(h):
    for x in range(150, w):
        px[x, y] = (0, 0, 0, 0)
im.save(tex / 'CharlaMarco.png')
sys.argv = [sys.argv[0], 'texturas']
sys.path.insert(0, '/home/snz/Documentos/ChatGPT/Proyect/work/hud-calibracion-20261025/scripts')
from grid import blp
blp(Image.open(tex / 'CharlaMarco.png'), tex / 'CharlaMarco.blp')
print('CharlaMarco: hueco', n, 'px transparentes')

# w3b: el marco (import) y los iconos (texturas del juego, como 'DC00').
add([('DCH1', 'CharlaMarco')], ['war3mapImported\\CharlaMarco.blp'], ['', w3b_in, w3b_out + '.1', imp_in, imp_out])
ICONOS = [('DMB0', 'VillagerMan'), ('DMB1', 'PotionGreen'), ('DMB2', 'Ankh'), ('DMB3', 'OrbOfCorruption'),
          ('DMA0', 'Doom'), ('DMA1', 'Hex'), ('DMA2', 'Hex'), ('DMA3', 'Hex'), ('DMA4', 'Silence'),
          ('DMA5', 'Cripple'), ('DMA6', 'SoulBurn'), ('DMA7', 'Incinerate'), ('DMA8', 'Slow'), ('DMA9', 'Ensnare'),
          ('DMAA', 'UnholyFrenzy'), ('DMAB', 'ManaBurn'), ('DMAC', 'Resurrection'), ('DMAD', 'CloudOfFog'),
          ('DMAE', 'Purge'), ('DMAF', 'ChestOfGold')]
src = Path(w3b_out + '.1').read_bytes()
ver, tab = parse(src)
usados = {r[1] for r in tab[1]}
plantilla = next(r for r in tab[1] if r[1] == b'DC00')
for rid, btn in ICONOS:
    nuevo = rid.encode()
    assert nuevo not in usados, rid
    mods = []
    for mid, ty, v, _ in plantilla[2]:
        if mid == b'btxf':
            v = f'ReplaceableTextures\\CommandButtons\\BTN{btn}.blp'.encode()
        elif mid == b'bnam':
            v = f'Mision {btn}'.encode()
        mods.append((mid, ty, v, nuevo))
    tab[1].append((b'ATtc', nuevo, mods))
B = encode(ver, tab)
assert encode(*parse(B)) == B
Path(w3b_out).write_bytes(B)
Path(w3b_out + '.1').unlink()

# w3q 'Rdjv' +75 % por nivel.
f32 = lambda v: struct.pack('<f', v)
qv, qt = parse_w3a(Path(q_in).read_bytes())
assert encode_w3a(qv, qt) == Path(q_in).read_bytes()
fila = next(f for f in qt[1] if f[1] == b'Rdjv')
cam = {b'gba1': f32(0.75), b'gmo1': f32(0.75), b'gnam': 'Vida de jefe por jugador (+75 %)'.encode()}
hechos = 0
for k, (mid, ty, lvl, dat, v, end) in enumerate(fila[2]):
    if mid in cam:
        assert v in (f32(0.35), 'Vida de jefe por jugador (+35 %)'.encode()), (mid, v)
        fila[2][k] = (mid, ty, lvl, dat, cam[mid], end)
        hechos += 1
assert hechos == len(cam), hechos
Q = encode_w3a(qv, qt)
assert encode_w3a(*parse_w3a(Q)) == Q
Path(q_out).write_bytes(Q)
print('w3b: DCH1 y', len(ICONOS), 'iconos | w3q: Rdjv +75 % por nivel')
