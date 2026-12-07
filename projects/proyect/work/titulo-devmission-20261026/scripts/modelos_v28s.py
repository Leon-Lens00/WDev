#!/usr/bin/env python3
"""v28s (30/11/2026): modelos e icono del Invoker (celda 4).

DotA 6.83d hace al Invoker con el Kael de Ivan y la textura Textures\\Hero_BloodElf.blp cambiada por una de túnica
blanca (fuentes/v28s/InvokerKael.blp, sacada de dota-ref-20261130/n683/textures). Aquí no se toca el original del
juego: copias de los modelos de Ivan con la ruta de textura cambiada a war3mapImported\\InvokerKael.blp.
La ruta va en un campo fijo de 260 bytes del bloque TEXS del MDX: se cambia en su sitio, sin re-guardar el modelo.

- InvokerKael.mdx y InvokerKael_portrait.mdx: Kael.mdx y Kael_portrait.mdx (fuentes/v27g).
- RetratoInvoker.mdx (panel) y MvpFrenteInvoker.mdx: RetratoIvan.mdx y MvpFrenteIvan.mdx del mapa base.
- HealthIconInvoker.mdx: HealthIconIvan.mdx con el icono nuevo.
- BTNInvoker.blp: BTNHeroBloodElfPrince con lo rojo pasado a blanco plateado y un tono frío (BLP1 JPEG, blp_jpeg.py).
Uso: modelos_v28s.py FUENTES_V27G FUENTES_V28S BASE SALIDA   (BASE: RetratoIvan, MvpFrenteIvan y HealthIconIvan del
mapa anterior)
"""
from pathlib import Path
import colorsys
import io
import struct
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from PIL import Image
from blp_jpeg import blp_jpeg

v27g, v28s, base, out = map(Path, sys.argv[1:5])
VIEJA = b'Textures\\Hero_BloodElf.blp'
NUEVA = b'war3mapImported\\InvokerKael.blp'
ICONO = b'war3mapImported\\BTNInvoker.blp'


def campo(b, viejo, nuevo, veces):
    """Cambia la ruta de un campo de 260 bytes (terminado en ceros)."""
    pat = viejo.ljust(260, b'\0')
    assert b.count(pat) == veces, (viejo, b.count(pat))
    return b.replace(pat, nuevo.ljust(260, b'\0'))


for src, dst in [(v27g / 'Kael.mdx', 'InvokerKael.mdx'), (v27g / 'Kael_portrait.mdx', 'InvokerKael_portrait.mdx'),
                 (base / 'RetratoIvan.mdx', 'RetratoInvoker.mdx'), (base / 'MvpFrenteIvan.mdx', 'MvpFrenteInvoker.mdx')]:
    b = src.read_bytes()
    n = campo(b, VIEJA, NUEVA, 1)
    assert len(n) == len(b) and VIEJA not in n
    (out / dst).write_bytes(n)
    print(dst, len(n))

b = (base / 'HealthIconIvan.mdx').read_bytes()
n = campo(b, b'ReplaceableTextures\\CommandButtons\\BTNHeroBloodElfPrince.blp', ICONO, 1)
assert len(n) == len(b)
(out / 'HealthIconInvoker.mdx').write_bytes(n)


def blp_leer(b):
    """BLP1 JPEG (compresión 0) o paleta (1) a RGBA."""
    assert b[:4] == b'BLP1'
    comp, alfa, w, h = struct.unpack_from('<4I', b, 4)
    offs = struct.unpack_from('<16I', b, 28)
    tams = struct.unpack_from('<16I', b, 92)
    if comp == 0:
        hl, = struct.unpack_from('<I', b, 156)
        im = Image.open(io.BytesIO(b[160:160 + hl] + b[offs[0]:offs[0] + tams[0]]))
        px = im.convert('CMYK').tobytes()
        rgba = bytearray()
        for i in range(0, len(px), 4):
            rgba += bytes((255 - px[i + 2], 255 - px[i + 1], 255 - px[i], 255 - px[i + 3]))
        return Image.frombytes('RGBA', (w, h), bytes(rgba))
    pal, o, k = b[156:1180], offs[0], w * h
    rgba = bytearray()
    for i in range(k):
        c = b[o + i] * 4
        rgba += bytes((pal[c + 2], pal[c + 1], pal[c], b[o + k + i] if alfa else 255))
    return Image.frombytes('RGBA', (w, h), bytes(rgba))


im = blp_leer((v28s / 'BTNHeroBloodElfPrince.blp').read_bytes())
px = im.load()
for y in range(im.size[1]):
    for x in range(im.size[0]):
        r, g, bl, a = px[x, y]
        hh, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, bl / 255)
        if (hh < 0.03 or hh > 0.95) and s > 0.65 and v > 0.15 and g < 0.4 * r:
            # rojo de la túnica y la hombrera: blanco plateado con su luz.
            l = min(1., 0.35 + 0.75 * v)
            r, g, bl = l * 0.93, l * 0.96, l
        else:
            r, g, bl = r / 255, g / 255, bl / 255
        # tono frío leve para distinguirlo de Ivan a simple vista.
        r, g, bl = r * 0.85 + 0.15 * 0.80, g * 0.85 + 0.15 * 0.88, bl * 0.85 + 0.15 * 1.0
        px[x, y] = (round(r * 255), round(g * 255), round(bl * 255), a)
(out / 'BTNInvoker.blp').write_bytes(blp_jpeg(im, 90))
im.resize((256, 256), Image.NEAREST).save(out / 'BTNInvoker-vista.png')
print('BTNInvoker.blp', (out / 'BTNInvoker.blp').stat().st_size)
