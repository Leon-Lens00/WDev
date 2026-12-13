#!/usr/bin/env python3
"""v34o (08/12/2026): Firebolt Major de Vinz (Fire Missiles) en el color de cada jugador 0-7, para el buster cargado.
Leon: «la A cargada podría tomar el modelo de Vinz de Firebolt Major, pero con más escala y del color del jugador»;
«sólo harías 8 coloreados, ya que sólo estarían 8 jugadores».

- Texturas con color propio pasan a blancas: LavaLump -> GenericGlowX, sun -> GenericGlow64 (del juego) y Zap1_Red ->
  war3mapImported\\FireboltZapW.blp (Zap1_Red en gris, alfa intacto, BLP1 JPEG con blp_jpeg.py). RingOFire ya es gris.
- Colores de segmento de los 10 PRE2 (RGB en el MDX, comprobado con FrostNovaTarget y FireBallMissile): brillo
  max(c) × (color del jugador mezclado con blanco según min(c)/max(c) del original, para conservar los núcleos claros).
- Luz (LITE): el color del jugador.
Uso: firebolt_color_v34o.py FireboltMajor.mdx Zap1_Red.blp SALIDA_DIR
Escribe SALIDA_DIR/FireboltJ0.mdx..FireboltJ7.mdx y SALIDA_DIR/FireboltZapW.blp.
"""
import struct
import sys
from pathlib import Path
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent))
from blp_jpeg import blp_jpeg

src = Path(sys.argv[1]).read_bytes()
out = Path(sys.argv[3])
out.mkdir(parents=True, exist_ok=True)
assert src[:4] == b'MDLX'

# Colores de jugador de 1.27b (0-7); el morado se aclara para que el brillo aditivo se vea.
COL = [(255, 3, 3), (0, 66, 255), (28, 230, 185), (150, 40, 230), (255, 252, 0), (254, 138, 14), (32, 192, 0),
       (229, 91, 176)]
TEX = {4: 'Textures\\GenericGlowX.blp', 9: 'Textures\\GenericGlow64.blp', 8: 'war3mapImported\\FireboltZapW.blp'}


def trozos(b):
    i, r = 4, []
    while i < len(b):
        t, n = b[i:i + 4], struct.unpack_from('<I', b, i + 4)[0]
        r.append([t, bytearray(b[i + 8:i + 8 + n])])
        i += 8 + n
    assert i == len(b)
    return r


def armar(ch):
    return b'MDLX' + b''.join(t + struct.pack('<I', len(d)) + bytes(d) for t, d in ch)


def textura(d):
    assert len(d) % 268 == 0 and len(d) // 268 == 19
    for k, ruta in TEX.items():
        o = k * 268 + 4
        viejo = d[o:o + 260].split(b'\0')[0]
        assert viejo in (b'Textures\\LavaLump.blp', b'Textures\\sun.blp', b'Textures\\Zap1_Red.blp'), viejo
        d[o:o + 260] = ruta.encode().ljust(260, b'\0')


def colores(d, pc):
    o, n = 0, 0
    while o < len(d):
        tot, nsz = struct.unpack_from('<II', d, o)
        q = o + 4 + nsz + 32 + 16 + 8
        for s in range(3):
            c = struct.unpack_from('<3f', d, q + 12 * s)
            v = max(c)
            w = min(c) / v if v > 0 else 1.
            nc = [v * (x * (1. - w) + w) for x in pc]
            struct.pack_into('<3f', d, q + 12 * s, *nc)
        o += tot
        n += 1
    assert o == len(d) and n == 10, n


def luz(d, pc):
    tot, nsz = struct.unpack_from('<II', d, 0)
    q = 4 + nsz
    assert struct.unpack_from('<I', d, q)[0] == 0
    struct.pack_into('<3f', d, q + 12, *pc)


for j, rgb in enumerate(COL):
    m = max(rgb)
    pc = [x / m for x in rgb]
    ch = trozos(src)
    D = {t: d for t, d in ch}
    textura(D[b'TEXS'])
    colores(D[b'PRE2'], pc)
    luz(D[b'LITE'], pc)
    b = armar(ch)
    assert len(b) == len(src)
    (out / f'FireboltJ{j}.mdx').write_bytes(b)

im = Image.open(sys.argv[2]).convert('RGBA')
r, g, b_, a = im.split()
L = Image.merge('RGB', (r, g, b_)).convert('L')
# Más claro: el gris de un rojo queda oscuro (luminancia ~0,3); se lleva el máximo de cada píxel.
mx = Image.merge('RGB', (r, g, b_)).point(lambda x: x)
px = [max(t) for t in zip(r.getdata(), g.getdata(), b_.getdata())]
L.putdata(px)
(out / 'FireboltZapW.blp').write_bytes(blp_jpeg(Image.merge('RGBA', (L, L, L, a))))
print('8 Firebolt de color y FireboltZapW.blp')
