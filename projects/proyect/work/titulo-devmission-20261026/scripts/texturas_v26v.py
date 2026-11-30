#!/usr/bin/env python3
"""v26v (28/11/2026), sobre v26u: texturas de decorado a la mitad y TGA a BLP (memoria).

Leon: "apliquemos la optimizacion de texturas y Tga a blp como ibas diciendo" (propuestas 3 y 4 del inventario del
28/11; la precarga se queda como está, también por Leon).
- 26 BLP JPEG de decorado de 512 o 1024 (selva Zerus, Zandalari, Uldum/tol'vir, rocas y hierba) se quedan a la mitad
  quitando su primer mipmap, sin recomprimir: la imagen nueva es exactamente la que el juego ya pintaba a media
  distancia.
- 25 TGA sin comprimir de Uldum y tol'vir pasan a BLP JPEG con alfa (blp_jpeg.py), a la mitad los de 512 o más. Los
  modelos que los piden cambian sólo la ruta en su bloque TEXS (.tga -> .blp, misma carpeta). Los 3 TGA de la estatua
  tol'vir que ya tenían un BLP igual en war3mapImported\\ usan ese BLP y no se duplican.
- No se tocan HUD, menús, presentaciones, personajes, efectos, intro, tiles de terreno, ni los 3 TGA pequeños de
  pathing e iconos (Pathing\\16x16Unbuildable.tga, UI\\BTNPage*.tga).
- war3map.imp: fuera los TGA quitados, dentro los BLP nuevos.
Uso: texturas_v26v.py DIR_EXTRAIDO_V26U DIR_SALIDA   (escribe los archivos y DIR_SALIDA/manifiesto.json)
"""
import json
import os
import struct
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from blp_jpeg import blp_jpeg, quitar_mip0, tga_rgba  # noqa: E402

X, O = Path(sys.argv[1]), Path(sys.argv[2])
COMPARAR = Path(__file__).resolve().parent / 'blp_comparar.cjs'

DECOR = '''belshirtreea_diffuse.blp dynamicgrass_diffuse_aiur.blp GreenGrass.blp redstone_rock.blp ULDUM_OBELISK_01.blp
ZANDALARI_TABLE_2.BLP zandalaritrollgreen_1X.blp zerusbrambles_diffuse.blp zeruscurtain_diffuse.blp
zerusgenericvines_diffuse.blp zeruslargetree_diffuse.blp zerusplantlife_diffuse.blp zerusplants_diffuse.blp
zerusplants_emissive.blp zerusrockcliffmedium_01_diffuse.blp zerusrockcliffmedium_02_diffuse.blp zerusrocks_diffuse.blp
zerustreea_diffuse.blp zerustreea_emissive.blp zerustreec_diffuse.blp zerustreee_diffuse.blp zerustreestump_diffuse.blp
zerusvines_diffuse.blp war3mapImported/TOLVIR_STAFF_EMBLEMS.blp war3mapImported/TOLVIR_STATUES_HEADS.blp
war3mapImported/TOLVIR_STATUES_MALE_BODY.blp'''.split()
TGA = '''EB_ULDUM_ARCH_INSET EB_ULDUM_COLUMNLOW01 EB_ULDUM_GRATE EB_ULDUM_LOW_WALL_01 EB_ULDUM_STAIRS_01 EB_ULDUM_WALL01
EB_ULDUM_WALL05 EB_ULDUM_WALL07 EB_ULDUM__TRIM2 EB_ULDUM__TRIM5 TOLVIR_STAFF_EMBLEMS TOLVIR_STATUES_FEMALE_BODY
TOLVIR_STATUES_HEADS TOLVIR_STATUES_MALE_BODY T_VFX_FIRE_ANIM02_128_FULL_DESAT ULDUM_ARCH_STONE_01 ULDUM_DOOR_KNOCKER
ULDUM_SANDSTONE ULDUM_TORCH2 ULDUM_TRIM_STONE_03 ULDUM_WALL03 ULDUM_WALL_STONE_02 ULDUM_WALL_STONE_05
ULDUM_WATCHERHEAD_02_WD_STONE ULDUM_WATCHER_02_WD_STONE'''.split()
GEMELOS = {'TOLVIR_STAFF_EMBLEMS', 'TOLVIR_STATUES_HEADS', 'TOLVIR_STATUES_MALE_BODY'}
assert len(DECOR) == 26 and len(TGA) == 25

man = {'reemplazar': [], 'anadir': [], 'quitar': [], 'comprobado': {}}


def escribe(nombre, datos, lista):
    # En el MPQ la carpeta va con \\ (con / sería otra entrada); en disco, con /.
    nombre = nombre.replace('/', '\\')
    p = O / nombre.replace('\\', '/')
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(datos)
    man[lista].append(nombre)


def compara(blp, rgba, mip=0):
    r = subprocess.run(['node', str(COMPARAR), str(blp), str(rgba), str(mip)], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    return json.loads(r.stdout)


tmp = O / '_cmp'
tmp.mkdir(parents=True, exist_ok=True)

# 1. Decorado: quitar el primer mipmap (la imagen de 256 que el juego ya tenía dentro).
for f in DECOR:
    b = (X / f).read_bytes()
    w, h = struct.unpack_from('<II', b, 12)
    assert b[:4] == b'BLP1' and struct.unpack_from('<I', b, 4)[0] == 0 and max(w, h) >= 512, f
    escribe(f, quitar_mip0(b), 'reemplazar')

# 2. TGA -> BLP.
ruta = {}        # ruta pedida por los modelos (minúsculas) -> ruta nueva
for t in TGA:
    b = (X / (t + '.tga')).read_bytes()
    im = tga_rgba(b)
    if t in GEMELOS:
        # El gemelo de war3mapImported debe ser la misma imagen (a su tamaño original).
        g = X / 'war3mapImported' / (t + '.blp')
        (tmp / 'ref.rgba').write_bytes(im.tobytes())
        c = compara(g, tmp / 'ref.rgba')
        man['comprobado'][t + '.tga = gemelo'] = c
        assert max(c['difMedia']) < 6, (t, c)
        ruta[(t + '.tga').lower()] = 'war3mapImported\\' + t + '.blp'
    else:
        if max(im.size) >= 512:
            im = im.resize((im.size[0] // 2, im.size[1] // 2), resample=3)   # BICUBIC
        nb = blp_jpeg(im)
        escribe(t + '.blp', nb, 'anadir')
        (tmp / 'ref.rgba').write_bytes(im.tobytes())
        c = compara(O / (t + '.blp'), tmp / 'ref.rgba')
        man['comprobado'][t + '.blp'] = c
        assert max(c['difMedia'][:3]) < 3 and c['difMedia'][3] < 3, (t, c)
        ruta[(t + '.tga').lower()] = t + '.blp'
    man['quitar'].append(t + '.tga')

# 3. Modelos: cambiar la ruta en TEXS (campo fijo de 260 bytes).
cambiados = {}
for r_, _, fs in os.walk(X):
    for fn in fs:
        if not fn.lower().endswith('.mdx'):
            continue
        p = Path(r_) / fn
        b = bytearray(p.read_bytes())
        assert b[:4] == b'MDLX'
        i, n = 4, 0
        while i < len(b):
            tag, sz = b[i:i + 4], struct.unpack_from('<I', b, i + 4)[0]
            if tag == b'TEXS':
                assert sz % 268 == 0
                for k in range(sz // 268):
                    q = i + 8 + k * 268 + 4
                    nom = bytes(b[q:q + 260]).split(b'\0')[0].decode('latin-1')
                    nv = ruta.get(nom.lower().replace('/', '\\'))
                    if nv:
                        b[q:q + 260] = nv.encode('latin-1').ljust(260, b'\0')
                        n += 1
            i += 8 + sz
        if n:
            nombre = str(p.relative_to(X))
            escribe(nombre, bytes(b), 'reemplazar')
            cambiados[nombre] = n
man['comprobado']['modelos'] = cambiados
assert sum(cambiados.values()) >= len(TGA)

# 4. war3map.imp.
b = (X / 'war3map.imp').read_bytes()
v, n = struct.unpack_from('<II', b, 0)
ent, i = [], 8
while i < len(b):
    j = b.index(b'\0', i + 1)
    ent.append((b[i], b[i + 1:j].decode('latin-1')))
    i = j + 1
assert len(ent) == n
fuera = {x.lower() for x in man['quitar']}
ent = [e for e in ent if e[1].lower() not in fuera]
ent += [(13, x) for x in man['anadir']]
assert len(ent) == n - len(man['quitar']) + len(man['anadir'])
escribe('war3map.imp', struct.pack('<II', v, len(ent)) + b''.join(bytes([f]) + s.encode('latin-1') + b'\0'
                                                                   for f, s in ent), 'reemplazar')

for x in tmp.iterdir():
    x.unlink()
tmp.rmdir()
(O / 'manifiesto.json').write_text(json.dumps(man, indent=1, ensure_ascii=False))
print('texturas v26v: %d reemplazados, %d añadidos, %d quitados; modelos %s' % (
    len(man['reemplazar']), len(man['anadir']), len(man['quitar']), cambiados))
