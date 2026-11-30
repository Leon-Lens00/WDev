#!/usr/bin/env python3
"""v24l: piezas del localizador de bolsas de oro (Leon: "como el de la tienda y el jefe, con la esfera dorada").

- BolsaIcono.mdx: el icono de la tienda del mapa (UI\\HealthBarsHorizontal\\TiendaIcono.mdx) con la textura del cofre
  de oro del juego (ReplaceableTextures\\CommandButtons\\BTNChestOfGold.blp, de War3x.mpq; no se importa).
- OroEsfera.mdx: la esfera de la tienda del mapa (war3mapImported\\TiendaEsfera.mdx, ya plana y delante del icono) con
  los colores de geoset (GEOA) en matiz dorado 45° conservando saturación y brillo, y el brillo propio
  war3mapImported\\OroEsferaBrillo.blp.
- OroEsferaBrillo.blp: Blue_Glow2 (texturas/jefe-esfera/Blue_Glow2.ppm) en matiz 45°, BLP1 con paleta (esfera_v14g).

Uso: efectos_v24l.py TIENDA_ICONO_MDX TIENDA_ESFERA_MDX BLUE_GLOW2_PPM DIR_SALIDA
"""
from pathlib import Path
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import esfera_v14g

esfera_v14g.MATIZ = 45. / 360.
ICONO_VIEJO = b'ReplaceableTextures\\CommandButtons\\BTNRockGolem.blp'
ICONO_NUEVO = b'ReplaceableTextures\\CommandButtons\\BTNChestOfGold.blp'
BRILLO_VIEJO = b'Textures\\Blue_Glow2.blp'
BRILLO_NUEVO = b'war3mapImported\\OroEsferaBrillo.blp'

ico, esf, glow, out = (Path(a) for a in sys.argv[1:5])
out.mkdir(parents=True, exist_ok=True)


def textura(b, viejo, nuevo):
    texs = [(o, n) for tag, o, n in esfera_v14g.chunks(b) if tag == b'TEXS']
    assert len(texs) == 1
    o, n = texs[0]
    assert b.count(viejo) == 1
    i = b.index(viejo)
    assert o <= i < o + n
    b[i:i + 260] = nuevo.ljust(260, b'\0')


b = bytearray(ico.read_bytes())
textura(b, ICONO_VIEJO, ICONO_NUEVO)
(out / 'BolsaIcono.mdx').write_bytes(bytes(b))

b = bytearray(esf.read_bytes())
textura(b, BRILLO_VIEJO, BRILLO_NUEVO)
n_geoa = 0
for tag, o, n in esfera_v14g.chunks(b):
    if tag == b'GEOA':
        q = o
        while q < o + n:
            sz = struct.unpack_from('<I', b, q)[0]
            struct.pack_into('<3f', b, q + 12, *esfera_v14g.rubi(*struct.unpack_from('<3f', b, q + 12)))
            q += sz
            n_geoa += 1
assert n_geoa > 0
(out / 'OroEsfera.mdx').write_bytes(bytes(b))

w, h, px = esfera_v14g.ppm(glow)
(out / 'OroEsferaBrillo.blp').write_bytes(esfera_v14g.blp(w, h, px))
print(f'v24l: BolsaIcono.mdx, OroEsfera.mdx ({n_geoa} GEOA), OroEsferaBrillo.blp {w}x{h}')
