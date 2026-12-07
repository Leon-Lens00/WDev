#!/usr/bin/env python3
"""v29z (02/12/2026): texturas de la interfaz, sobre v29y.

Leon: "apliquemos las fases para ver como quedan y su beneficio al peso". Análisis en
`Proyect/docs/planes/devmission-pesos-v29y.md`.

- Fase 1, fuera sin uso. Cada textura de QUITAR cumple esto, comprobado aquí otra vez:
  - su nombre no aparece en ningún archivo del mapa: ni en el j, los objetos, los modelos ni el skin;
  - o sólo la usa un destructible que el j no crea, que no está en el .doo y cuya familia de id no se usa en sumas.
- Fase 2, resolución según el tamaño en pantalla: las piezas que el j dibuja siempre con medidas fijas menores que la
  textura (Shop_Pic/Title_Pic con píxeles literales) pasan a la potencia de dos que cubre esa medida. Se escriben en BLP
  JPEG con alfa (blp_jpeg.py, como el decorado de v26v).
- El war3map.imp pierde los quitados.

Uso: interfaz_v29z.py DIR_EXTRAIDO SALIDA_DIR
Salida: SALIDA_DIR/manifiesto.json ({quitar, reemplazar}) y SALIDA_DIR/archivos/<ruta> de cada reemplazado.
"""
import json
import re
import struct
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from blp_jpeg import blp_jpeg      # noqa: E402
from w3b_titulo import parse       # noqa: E402

QUITAR = [
    'UI\\Dialogue\\FrameRed.blp', 'UI\\Dialogue\\FrameBlue.blp',
    'UI\\Dialogue\\PortraitX.blp', 'UI\\Dialogue\\PortraitAlia.blp',
    'by_wood_effect_texture_sequence_fog_2_4x2.blp', 'by_wood_effect_texture_frame_ring_6_2.blp',
    'by_wood_effect_texture_frame_ring_12.blp', 'by_wood_effect_texture_frame_ring_3.blp',
    'tenankesi_shenti.blp', 'tenankesi_toufa.blp', 'tenankesi_yan.blp', 'tenankesi_jian.blp', 'tenankesi_yan2.blp',
    'tenankesi_lan.blp', 'blackexp.blp', 'az_smoke1e.blp', 'az_ribbon1b.blp',
    'war3mapImported\\ConsoleMinimap2.blp', 'war3mapImported\\BTNArma0.blp',
    # sólo en destructibles que no se crean
    'war3mapImported\\PuntPanel.blp', 'war3mapImported\\CuaMarco.blp', 'war3mapImported\\CuaCabecera.blp',
    'war3mapImported\\arma-pistola.blp', 'war3mapImported\\CuaBanda.blp',
]
# textura: (ancho, alto) nuevos; medida máxima en pantalla en el comentario.
REDUCIR = {
    'war3mapImported\\ShopBtnOff.blp': (512, 64),   # 366 x 62
    'war3mapImported\\ShopBtnOn.blp': (512, 64),    # 366 x 62
    'war3mapImported\\ShopCatOff.blp': (512, 64),   # 340 x 62
    'war3mapImported\\ShopCatOn.blp': (512, 64),    # 340 x 62
    'war3mapImported\\ShopGem.blp': (16, 32),       # 15 x 26
}

x, out = Path(sys.argv[1]), Path(sys.argv[2])
arch = {str(p.relative_to(x)).replace('/', '\\'): p for p in x.rglob('*') if p.is_file()}
low = {n.lower(): n for n in arch}
NO_REF = {'(attributes)', '(listfile)', 'war3map.imp', 'war3map.w3b'}
texto = b'\n'.join(p.read_bytes().lower() for n, p in arch.items()
                   if n not in NO_REF and not n.lower().endswith(('.blp', '.tga', '.mp3', '.wav')))
j = arch['war3map.j'].read_text('latin-1')
doo = arch['war3map.doo'].read_bytes()
lits = set(re.findall(r"'(\w{4})'", j))
arit = {m.group(1) for m in re.finditer(r"'(\w{4})'\s*[-+]", j)} | {m.group(1) for m in re.finditer(r"[-+]\s*'(\w{4})'", j)}
fam = {a[:2] for a in arit}
_, tabs = parse(arch['war3map.w3b'].read_bytes())
ids_de = {}
for t in tabs:
    for _, new, ms in t:
        d = {m[0]: m[2] for m in ms}
        if b'btxf' in d:
            ids_de.setdefault(d[b'btxf'].split(b'\0')[0].decode('latin-1').lower(), set()).add(new.decode('latin-1'))

quitar = []
for q in QUITAR:
    n = low[q.lower()]
    base = n.lower().rsplit('\\', 1)[-1].rsplit('.', 1)[0].encode('latin-1')
    assert base not in texto, ('nombrado', n)
    for i in ids_de.get(n.lower(), ()):
        assert i not in lits and i[:2] not in fam and i.encode() not in doo, ('destructible en uso', n, i)
    quitar.append(n)


def leer_paleta(b):
    comp, ab, w, h = struct.unpack_from('<4I', b, 4)
    assert b[:4] == b'BLP1' and comp == 1 and ab == 8, 'sólo BLP1 con paleta y alfa 8'
    off = struct.unpack_from('<I', b, 28)[0]
    pal = b[156:156 + 1024]
    idx, al = b[off:off + w * h], b[off + w * h:off + 2 * w * h]
    px = bytearray(w * h * 4)
    for i, c in enumerate(idx):
        px[4 * i:4 * i + 4] = bytes((pal[4 * c + 2], pal[4 * c + 1], pal[4 * c], al[i]))
    return Image.frombytes('RGBA', (w, h), bytes(px))


reemplazar = []
for r, (w, h) in REDUCIR.items():
    n = low[r.lower()]
    im = leer_paleta(arch[n].read_bytes())
    assert w <= im.width and h <= im.height and (w, h) != im.size, n
    nuevo = blp_jpeg(im.resize((w, h), Image.LANCZOS), 90)
    dst = out / 'archivos' / n.replace('\\', '/')
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(nuevo)
    reemplazar.append(n)
    print(f'{n}: {im.width}x{im.height} -> {w}x{h}, {arch[n].stat().st_size} -> {len(nuevo)} bytes')

# war3map.imp sin los quitados.
imp = arch['war3map.imp'].read_bytes()
iv, cnt = struct.unpack_from('<II', imp, 0)
assert iv == 1
i, ent = 8, []
for _ in range(cnt):
    k = imp.index(b'\0', i + 1)
    ent.append((imp[i], imp[i + 1:k]))
    i = k + 1
assert i == len(imp)
fuera = {q.lower() for q in quitar}
quedan = [e for e in ent if e[1].decode('utf-8').lower() not in fuera]
nimp = struct.pack('<II', 1, len(quedan)) + b''.join(bytes([f]) + p + b'\0' for f, p in quedan)
(out / 'archivos').mkdir(parents=True, exist_ok=True)
(out / 'archivos' / 'war3map.imp').write_bytes(nimp)
reemplazar.append('war3map.imp')
print(f'imp: {cnt} -> {len(quedan)} entradas')

peso = sum(arch[q].stat().st_size for q in quitar)
print(f'quitar {len(quitar)} ({peso} bytes), reemplazar {len(reemplazar)}')
(out / 'manifiesto.json').write_text(json.dumps({'quitar': quitar, 'reemplazar': reemplazar}, indent=1))
