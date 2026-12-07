#!/usr/bin/env python3
"""v27u (30/11/2026), sobre v27t: menos peso del mapa sin cambiar lo que se ve ni lo que suena.

Leon: "eliminemos duplicados y adaptemos bien, tambien las texturas optimizar, las 81 copias verifica que no tengan
animaciones inecesarias ya que para la presentacion solo usa sus stand y attack".

1. Duplicados (archivos con los mismos bytes): se queda uno por grupo y se cambian las rutas de los demás en los
   modelos (TEXS), war3map.w3u/w3b/w3d y el j (v27u.py lee duplicados.json). Fuera de esto quedan:
   - Doodads\\LordaeronSummer\\...\\RiverRushes0-2 y ToysHierba0-2: el juego pide el número de variación por su
     cuenta (y el primero sustituye al del juego).
   - UI\\Minimap\\Minimap-WaypointMarker.blp: lo pide el juego por su ruta.
   - Kael.mdx -> HeroBloodElf.mdx también quita Kael_Portrait.mdx (el retrato sale del nombre del modelo).
   - NebulaRadialV3\\ entera (7 texturas que nada pide; la nebulosa usa NebulaRadialV7).
2. Presentación de jefes (PresRaza*, PresJefe*): sólo Stand y Attack (mdx_secuencias.py).
3. Texturas JPEG guardadas a calidad 100 (cuantización 1): a calidad 90 con la misma resolución; se conservan los
   bits de alfa y el tipo de la cabecera. Las de calidad 90 o menos no se tocan.
4. A la mitad (512 -> 256) las de mundo y efectos de la lista MITAD: las de paleta quitando su primer mipmap (sin
   recomprimir); las JPEG desde su mipmap 1 (lo que el juego ya pinta a media distancia) a calidad 90.
   No se tocan: interfaz, HUD, menús con texto, retratos, personajes, North_Snow (es el tile del juego) ni las hojas
   de sprites finas (neon 7x7).
5. war3map.imp sin los archivos quitados.
Uso: recursos_v27u.py DIR_EXTRAIDO_V27T DIR_SALIDA   (DIR_SALIDA/manifiesto.json y duplicados.json)
"""
import hashlib
import json
import os
import re
import struct
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from blp_jpeg import blp_jpeg, quitar_mip0  # noqa: E402
import mdx_secuencias as ms  # noqa: E402
from PIL import Image  # noqa: E402

X, O = Path(sys.argv[1]), Path(sys.argv[2])
O.mkdir(parents=True, exist_ok=True)
RGBA = AQUI / 'blp_rgba.cjs'
COMPARAR = AQUI / 'blp_comparar.cjs'
tmp = O / '_tmp'
tmp.mkdir(exist_ok=True)

# Archivos del mapa: nombre MPQ (con \\) -> ruta en disco.
arch = {}
for r_, _, fs in os.walk(X):
    for f in fs:
        p = Path(r_) / f
        n = str(p.relative_to(X)).replace('/', '\\')
        if not n.startswith('('):
            arch[n] = p
lower = {k.lower(): k for k in arch}
nuevo = {}          # nombre -> bytes nuevos
quitar = set()
man = {'duplicados': {}, 'secuencias': {}, 'calidad': {}, 'mitad': {}, 'quitar': [], 'comprobado': {}}


def datos(n):
    return nuevo[n] if n in nuevo else arch[n].read_bytes()


# ---------------------------------------------------------------- 1. duplicados
FUERA = {'doodads\\lordaeronsummer\\plants\\riverrushes\\riverrushes0.mdx',
         'doodads\\lordaeronsummer\\plants\\riverrushes\\riverrushes1.mdx',
         'doodads\\lordaeronsummer\\plants\\riverrushes\\riverrushes2.mdx',
         'war3mapimported\\toyshierba0.mdx', 'war3mapimported\\toyshierba1.mdx', 'war3mapimported\\toyshierba2.mdx',
         'ui\\clear.blp', 'ui\\minimap\\minimap-waypointmarker.blp',
         'war3mapimported\\herobloodelf_portrait.mdx', 'war3mapimported\\kael_portrait.mdx'}
QUEDA = ['AzureGlow4.blp', 'AzureGlow5.blp', 'NebulaV8\\Solid.blp', 'NebulaRadialV7\\', 'ShotsAjustados\\Blue_Glow2 Cyan.blp',
         'TeNanKeSi_shenti.blp', 'war3mapImported\\HeroBloodElf.mdx', 'war3mapImported\\PresJefe', 'war3mapImported\\LtBluelight.mdx',
         'war3mapImported\\PortraitDark.blp', 'UI\\HealthBarsHorizontal\\HealthJefe', 'UI\\HealthBarsHorizontal\\JefeIcono']
J = (X / 'war3map.j').read_bytes().lower().replace(b'\\\\', b'\\')
grupos = {}
for n, p in arch.items():
    if n.lower().endswith(('.mdx', '.blp')) and n.lower() not in FUERA and not n.lower().endswith('_portrait.mdx'):
        grupos.setdefault(hashlib.sha256(p.read_bytes()).hexdigest(), []).append(n)
ruta = {}           # quitado (minúsculas) -> queda
for h, ns in grupos.items():
    if len(ns) < 2:
        continue
    def orden(n):
        pref = min((i for i, q in enumerate(QUEDA) if n.startswith(q)), default=99)
        return (pref, 0 if n.lower().encode('latin-1') in J else 1, len(n), n.lower())
    ns = sorted(ns, key=orden)
    for n in ns[1:]:
        ruta[n.lower()] = ns[0]
        quitar.add(n)
    man['duplicados'][ns[0]] = ns[1:]
# Kael: su retrato sobra con el modelo.
assert ruta.get('war3mapimported\\kael.mdx') == 'war3mapImported\\HeroBloodElf.mdx', ruta.get('war3mapimported\\kael.mdx')
assert arch['war3mapImported\\Kael_Portrait.mdx'].read_bytes() == arch['war3mapImported\\HeroBloodElf_Portrait.mdx'].read_bytes()
quitar.add('war3mapImported\\Kael_Portrait.mdx')
for n in arch:
    if n.startswith('NebulaRadialV3\\'):
        quitar.add(n)
assert not any(q.lower() in {v.lower() for v in ruta.values()} for q in quitar)


def var(n):
    """Las formas de una ruta en los datos: .mdx y .mdl."""
    b = n.lower()
    return [b, b[:-4] + '.mdl'] if b.endswith('.mdx') else [b]


reemplazos = []     # (viejo en minúsculas, nuevo con su forma original)
for v, q in sorted(ruta.items()):
    reemplazos.append((v, q))
    if v.endswith('.mdx'):
        reemplazos.append((v[:-4] + '.mdl', q[:-4] + '.mdl'))

# 1a. Modelos: TEXS (y rutas de emisores/adjuntos) en campos fijos rellenos de ceros.
cambios_mdx = {}
for n in sorted(arch):
    if not n.lower().endswith('.mdx') or n in quitar:
        continue
    b = bytearray(datos(n))
    k = 0
    for a, z in reemplazos:
        for m in re.finditer(re.escape(a.encode('latin-1')), bytes(b), re.I):
            i, f = m.start(), m.end()
            if b[i - 1] != 0 or b[f] != 0:
                continue
            nz = z.encode('latin-1')
            assert all(c == 0 for c in b[f:i + len(nz) + 1]), (n, a)
            b[i:f] = b'\0' * (f - i)
            b[i:i + len(nz)] = nz
            k += 1
    if k:
        nuevo[n] = bytes(b)
        cambios_mdx[n] = k
man['comprobado']['modelos_con_rutas'] = cambios_mdx

# 1b. Objetos: cadenas terminadas en cero (el largo puede cambiar).
for obj in ('war3map.w3u', 'war3map.w3b', 'war3map.w3d', 'war3map.w3a', 'war3map.w3h', 'war3map.w3t', 'war3map.w3q'):
    if obj not in arch:
        continue
    b = datos(obj)
    k = 0
    for a, z in reemplazos:
        pat = re.compile(rb'(?<=[\x00-\x1f])' + re.escape(a.encode('latin-1')) + rb'(?=[\x00,])', re.I)
        nz = z.encode('latin-1')
        b, c = pat.subn(lambda m: nz, b)
        k += c
    if k:
        nuevo[obj] = b
        man['comprobado'][obj] = k

# Ninguna ruta quitada puede quedar nombrada en los datos (war3map.imp y el j los cambian luego).
RUTA_C = set(b'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-. \\/')
for n in arch:
    if n in quitar or n.lower().endswith(('.mp3', '.wav', '.blp', '.tga')) or n in ('war3map.imp', 'war3map.j'):
        continue
    b = datos(n).lower()
    for q in quitar:
        for a in var(q):
            for m in re.finditer(re.escape(a.encode('latin-1')), b):
                assert m.start() == 0 or b[m.start() - 1] not in RUTA_C, ('sigue nombrado', n, a)

# ---------------------------------------------------------------- 2. presentación
for n in sorted(arch):
    if re.fullmatch(r'war3mapImported\\Pres(Raza|Jefe)\d+\.mdx', n) and n not in quitar:
        src = datos(n)
        nb, q, todas, fu = ms.recortar(src)
        nuevo[n] = nb
        man['secuencias'][n] = {'quedan': q, 'antes': len(todas), 'bytes': [len(src), len(nb)], 'llaves_fuera': fu}
        # Las que quedan, iguales byte a byte en SEQS.
        assert len(q) >= 1 and any(s.lower().startswith('stand') for s in q), (n, q)

# ---------------------------------------------------------------- 3 y 4. texturas
MITAD = '''UI\\Glues\\SinglePlayer\\NightElf_Exp\\groundL.blp NebulaV8\\Clouds.blp NebulaV8\\Flow0.blp
NebulaRadialV7\\Gas.blp NebulaRadialV7\\PolarFlow.blp NebulaRadialV7\\Light.blp NebulaRadialV7\\PolarDust.blp
NebulaRadialV7\\Dust.blp NebulaRadialV7\\PolarVein.blp war3mapImported\\TOLVIR_STATUES_MALE_BODY.blp
war3mapImported\\TOLVIR_STATUES_HEADS.blp TOLVIR_STATUES_FEMALE_BODY.blp war3mapImported\\elecsparks_bw_2x2.blp
war3mapImported\\Zap2x4.blp BY_Wood_Effect_Texture_Sequence_Fog_2_4x2.blp BY_Wood_Effect_Texture_Frame_Ring_6_2.blp
BY_Wood_Effect_Texture_Frame_Ring_12.blp BY_Wood_Effect_Texture_Frame_Ring_3.blp BlackExp.blp BYDG.blp AZ_Smoke1E.blp
AZ_Ribbon1B.blp az_firering1a.blp TeNanKeSi_lan.blp'''.split()
assert len(MITAD) == 24


def calidad(b):
    hs = struct.unpack_from('<I', b, 156)[0]
    o, s = struct.unpack_from('<I', b, 28)[0], struct.unpack_from('<I', b, 92)[0]
    j = b[160:160 + hs] + b[o:o + s]
    i = 2
    while i + 4 < len(j) and j[i] == 0xFF:
        m, n = j[i + 1], struct.unpack_from('>H', j, i + 2)[0]
        if m == 0xDB:
            return j[i + 5]
        if m == 0xDA:
            return None
        i += 2 + n
    return None


def rgba(blp_path, mip):
    r = subprocess.run(['node', str(RGBA), str(blp_path), str(mip), str(tmp / 'o.rgba')], capture_output=True,
                       text=True)
    assert r.returncode == 0, r.stderr
    d = json.loads(r.stdout)
    return Image.frombytes('RGBA', (d['w'], d['h']), (tmp / 'o.rgba').read_bytes())


def jpeg_igual_cabecera(im, viejo):
    nb = bytearray(blp_jpeg(im, 90))
    nb[8:12] = viejo[8:12]       # bits de alfa
    nb[20:24] = viejo[20:24]     # tipo
    return bytes(nb)


def comprueba(nb, im):
    (tmp / 'n.blp').write_bytes(nb)
    (tmp / 'ref.rgba').write_bytes(im.tobytes())
    r = subprocess.run(['node', str(COMPARAR), str(tmp / 'n.blp'), str(tmp / 'ref.rgba'), '0'], capture_output=True,
                       text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    return json.loads(r.stdout)


mitad = {m.lower() for m in MITAD}
for n in sorted(arch):
    if not n.lower().endswith('.blp') or n in quitar:
        continue
    b = datos(n)
    if b[:4] != b'BLP1':
        continue
    comp, ab, w, h = struct.unpack_from('<4I', b, 4)
    if n.lower() in mitad:
        assert max(w, h) >= 512, n
        if comp == 1:
            nb = quitar_mip0(b)
        else:
            im = rgba(arch[n], 1)
            nb = jpeg_igual_cabecera(im, b)
            c = comprueba(nb, im)
            assert max(c['difMedia']) < 4, (n, c)
            man['comprobado'][n] = c
        nuevo[n] = nb
        man['mitad'][n] = [len(b), len(nb)]
        mitad.discard(n.lower())
    elif comp == 0 and calidad(b) == 1 and max(w, h) >= 128:
        im = rgba(arch[n], 0)
        nb = jpeg_igual_cabecera(im, b)
        c = comprueba(nb, im)
        assert max(c['difMedia']) < 4, (n, c)
        man['comprobado'][n] = c
        nuevo[n] = nb
        man['calidad'][n] = [len(b), len(nb)]
assert not mitad, mitad

# ---------------------------------------------------------------- 5. war3map.imp
b = arch['war3map.imp'].read_bytes()
v, cnt = struct.unpack_from('<II', b, 0)
ent, i = [], 8
while i < len(b):
    j = b.index(b'\0', i + 1)
    ent.append((b[i], b[i + 1:j].decode('latin-1')))
    i = j + 1
assert len(ent) == cnt
fuera = {q.lower() for q in quitar}
ent2 = [e for e in ent if e[1].lower() not in fuera]
sin_imp = sorted(q for q in quitar if q.lower() not in {e[1].lower() for e in ent})
assert len(ent2) == cnt - len(quitar) + len(sin_imp), (cnt, len(ent2), len(quitar), sin_imp)
man['quitados_sin_imp'] = sin_imp
nuevo['war3map.imp'] = struct.pack('<II', v, len(ent2)) + b''.join(bytes([f]) + s.encode('latin-1') + b'\0'
                                                                   for f, s in ent2)

# ---------------------------------------------------------------- salida
for n, d in nuevo.items():
    p = O / 'archivos' / n.replace('\\', '/')
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(d)
man['quitar'] = sorted(quitar)
man['reemplazar'] = sorted(nuevo)
(O / 'duplicados.json').write_text(json.dumps(reemplazos, indent=0, ensure_ascii=False))
(O / 'manifiesto.json').write_text(json.dumps(man, indent=1, ensure_ascii=False))
for x in tmp.iterdir():
    x.unlink()
tmp.rmdir()
ant = sum(arch[n].stat().st_size for n in nuevo) + sum(arch[n].stat().st_size for n in quitar)
des = sum(len(d) for d in nuevo.values())
print('recursos v27u: %d reemplazados, %d quitados (%d duplicados), %d presentación, %d calidad, %d mitad; '
      '%.1f MB -> %.1f MB sin comprimir' % (len(nuevo), len(quitar), len(ruta), len(man['secuencias']),
                                            len(man['calidad']), len(man['mitad']), ant / 2**20, des / 2**20))
