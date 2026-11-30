#!/usr/bin/env python3
"""BLP1 JPEG con alfa y mipmaps, como los BLP del juego (v26v, 28/11/2026).

Formato copiado de los BLP JPEG que ya cargan en el mapa (zerustreea_diffuse.blp, TOLVIR_STATUES_HEADS.blp): JPEG de 4
componentes que guardan B, G, R y A sin transformar, muestreo 1×1 en todos, sin marca Adobe; cabecera compartida corta
y un JPEG por mipmap hasta 1×1.
- tga_rgba(bytes): imagen RGBA de un TGA sin comprimir de 32 bits (tipo 2).
- blp_jpeg(im, calidad): bytes del BLP1.
- quitar_mip0(bytes): el mismo BLP a la mitad, sin recomprimir (su primer mipmap pasa a ser la imagen).
"""
import io
import struct
from PIL import Image


def tga_rgba(b):
    assert b[2] == 2 and b[16] == 32, 'TGA no soportado'
    w, h = struct.unpack_from('<HH', b, 12)
    off = 18 + b[0]
    im = Image.frombytes('RGBA', (w, h), bytes(b[off:off + w * h * 4]), 'raw', 'BGRA')
    if not b[17] & 0x20:          # origen abajo
        im = im.transpose(Image.FLIP_TOP_BOTTOM)
    return im


def _sin_adobe(j):
    """Quita el segmento APP14 'Adobe' que Pillow pone en los JPEG CMYK."""
    out, i = bytearray(j[:2]), 2
    while i < len(j):
        assert j[i] == 0xFF
        m = j[i + 1]
        if m == 0xDA:
            out += j[i:]
            break
        n = struct.unpack_from('>H', j, i + 2)[0]
        if not (m == 0xEE and j[i + 4:i + 9] == b'Adobe'):
            out += j[i:i + 2 + n]
        i += 2 + n
    return bytes(out)


def _jpeg(im, calidad):
    r, g, b, a = im.split()
    inv = [c.point(lambda x: 255 - x) for c in (b, g, r, a)]   # Pillow invierte al guardar CMYK
    buf = io.BytesIO()
    Image.merge('CMYK', inv).save(buf, 'JPEG', quality=calidad, subsampling=0, optimize=False)
    return _sin_adobe(buf.getvalue())


def blp_jpeg(im, calidad=90):
    im = im.convert('RGBA')
    w, h = im.size
    mips = []
    while True:
        mips.append(_jpeg(im, calidad))
        if len(mips) == 16 or (im.size[0] == 1 and im.size[1] == 1):
            break
        im = im.resize((max(1, im.size[0] // 2), max(1, im.size[1] // 2)), Image.BOX)
    # Cabecera compartida: el principio común de todos (hasta 624 bytes).
    cab = mips[0]
    for m in mips[1:]:
        k = 0
        while k < len(cab) and k < len(m) and cab[k] == m[k]:
            k += 1
        cab = cab[:k]
    cab = cab[:624]
    datos = [m[len(cab):] for m in mips]
    p, offs = 160 + len(cab), []
    for d in datos:
        offs.append(p)
        p += len(d)
    head = b'BLP1' + struct.pack('<6I', 0, 8, w, h, 4, 1)
    head += struct.pack('<16I', *(offs + [0] * (16 - len(offs))))
    head += struct.pack('<16I', *([len(d) for d in datos] + [0] * (16 - len(datos))))
    return head + struct.pack('<I', len(cab)) + cab + b''.join(datos)


def quitar_mip0(b):
    assert b[:4] == b'BLP1'
    comp, ab, w, h, pt, hm = struct.unpack_from('<6I', b, 4)
    offs = list(struct.unpack_from('<16I', b, 28))
    sz = list(struct.unpack_from('<16I', b, 92))
    n = sum(1 for s in sz if s)
    assert hm == 1 and n >= 2 and w >= 2 and h >= 2
    if comp == 0:
        hs = struct.unpack_from('<I', b, 156)[0]
        pre = b[156:160 + hs]
    else:
        pre = b[156:156 + 1024]       # paleta
    datos = [b[offs[k]:offs[k] + sz[k]] for k in range(1, n)]
    p, no = 156 + len(pre), []
    for d in datos:
        no.append(p)
        p += len(d)
    head = b'BLP1' + struct.pack('<6I', comp, ab, w // 2, h // 2, pt, hm)
    head += struct.pack('<16I', *(no + [0] * (16 - len(no))))
    head += struct.pack('<16I', *([len(d) for d in datos] + [0] * (16 - len(datos))))
    return head + pre + b''.join(datos)
