#!/usr/bin/env python3
"""v23e (23/11/2026): enemigos_v23c con tres cambios de Leon tras jugar v23d. Se aplica, como v23c, sobre los objetos de
v23b, así el resultado no arrastra campos de v23c.
- "el canival que sea wave 1, y el campesino va a su tier del otro, intercambiaran": El Caníbal pasa a la ronda 1
  (nmcf, ne00, sin jefe) y el Peruano Obrero a la 2 (nlpr, ne01, nj02).
- "la portrait del peruano obrero sale negro, tambien salia asi de demas personajes que tienen textura personalizada":
  los modelos copiados no traen cámara de retrato; el juego busca <modelo>_Portrait.mdx junto al modelo. Se importan
  los retratos del juego (modelos/retratos-v23e) con la misma textura: Peasant, OgreOneHeaded, NagaSummoner y, para
  Matias (malla de VillagerKid1), VillagerKid1. Maxmaso trae su propia cámara.
- "al matias y maxmasho hay que remover el glow de heroe de su modelo": mdx_v23e.sin_brillo en las copias.

v23c:

Leon: "ahora si vamos con la siguiente de crear las unidades propias del mapa" (enemigos de pattack, uno por ronda,
también como élite y jefe de esa ronda, "practicamente como la nuestra ya hecha"); y para la ronda 1: "un modelo de
campesino o trabajador humano que lleva textura, esa podria ir en la 1ra oleadas pero con mas escala y sin olvidar
subir su area de seleccion tambien".

Los ids no cambian (comunes nmcf..ntrd, élites ne00..ne09, jefes nj02..nj0A), así el código de oleadas, élites, jefes y
cartas sigue igual. Vida, daño, armadura, velocidad y colisión siguen siendo los nuestros (balance sin cambios). De
cada tipo cambian: modelo, escala, área de selección (misma proporción que la escala), nombre, icono, sonidos, sombra
y, en los de distancia, el proyectil y sus puntos de salida e impacto.
- Élites: escala y selección × 1,6 de la común. Jefes: todos del mismo tamaño (JEFE_TAM).
- Selección = la de la unidad del juego con ese modelo, en la misma proporción que la escala.
- Tres modelos llevan la textura de pattack: copias del modelo del juego con la ruta de textura cambiada a
  war3mapImported (Peasant, OgreOneHeaded, NagaSummoner); así los modelos normales del juego no cambian.
- Iconos: BTNperuca (y su DIS) de pattack, con su misma ruta.
- Rondas 8 y 9: Matias y Maxmaso, modelos de Leon (modelos/leon-v23c).
Queda para después: modelos de la presentación del jefe (PresJefe), su icono de barra (JefeIcono) y la imagen del
nombre (JefeNombre); siguen mostrando las criaturas anteriores.

Uso: enemigos_v23e.py DIR_BASE_MDX DIR_BLOQUES_PATTACK DIR_SLK IN_W3U OUT_W3U IN_IMP OUT_IMP DIR_SALIDA_RECURSOS
"""
from pathlib import Path
import json
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import parse, encode

BASE, BLQ, SLK, W_IN, W_OUT, I_IN, I_OUT, REC = (Path(a) for a in sys.argv[1:9])
from slk_v23c import leer_slk, leer_func
from medir_mdx_v23c import stand
import mdx_v23e as mx

BTN = 'ReplaceableTextures\\CommandButtons\\'
# k, id común, nombre, modelo, escala, unidad del juego con ese modelo (selección, sonido, sombra, proyectil),
# icono, sonido, proyectil (None = cuerpo a cuerpo).
TIPOS = [
    (0, 'nmcf', 'El Caníbal', 'units\\undead\\Ghoul\\Ghoul.mdl', 1.0, 'ugho', BTN + 'BTNGhoul.blp', 'Ghoul', None),
    (1, 'nlpr', 'Peruano Obrero', 'war3mapImported\\PeruanoObrero.mdl', 1.6, 'hpea', BTN + 'BTNperuca.blp', 'Ghost', None),
    (2, 'ntrh', 'Warlock', 'units\\demon\\ChaosWarlock\\ChaosWarlock.mdl', 1.5, 'nchw', BTN + 'BTNChaosWarlock.blp',
     'Shaman', 'Abilities\\Weapons\\FireBallMissile\\FireBallMissile.mdl'),
    (3, 'nmtw', 'Peruano Tanque', 'war3mapImported\\PeruanoTanque.mdl', 1.2, 'nogo', BTN + 'BTNOneHeadedOgre.blp',
     'OgreOneHead', None),
    (4, 'nmsn', 'Negromancer', 'units\\undead\\Necromancer\\Necromancer.mdl', 1.0, 'unec', BTN + 'BTNNecromancer.blp',
     'Necromancer', 'Abilities\\Weapons\\NecromancerMissile\\NecromancerMissile.mdl'),
    (5, 'nlds', 'Peruana Sidosa', 'war3mapImported\\PeruanaSidosa.mdl', 1.0, 'nnsu', BTN + 'BTNNagaSummoner.blp',
     'NagaSiren', 'Abilities\\Weapons\\snapMissile\\snapMissile.mdl'),
    (6, 'nmmu', 'Black Spider', 'units\\creeps\\SpiderBlack\\SpiderBlack.mdl', 0.7, 'nspb', BTN + 'BTNSpiderBlack.blp',
     'Spider', None),
    # Rondas 8 y 9 (sin nombre en pattack): modelos de Leon, con su nombre ("en las que estan sin nombre pongamos
    # estos modelos con su nombre", modelos/leon-v23c). Matias es el niño VillagerKid1 y Maxmaso un ogro.
    (7, 'nnsw', 'Matias', 'war3mapImported\\Matias.mdl', 1.8, 'nvk2', BTN + 'BTNVillagerKid2.blp',
     'VillagerKid', 'Abilities\\Weapons\\SentinelMissile\\SentinelMissile.mdl'),
    (8, 'ntrg', 'Maxmaso', 'war3mapImported\\Maxmaso.mdl', 1.8, 'nogo', BTN + 'BTNOneHeadedOgre.blp',
     'OgreOneHead', None),
    (9, 'ntrd', 'Peruano de la Montaña', 'units\\nightelf\\MountainGiant\\MountainGiant.mdl', 1.0, 'emtg',
     BTN + 'BTNMountainGiant.blp', 'MountainGiant', None),
]
ELITE = 1.6
# Jefes del mismo tamaño (Leon, 23/11: "vamos a ajustar sus escalas para que esten todos del mismo tamanio ya que hay
# modelos peques como otros altos"), como en v18c: tamaño = mayor de alto, ancho y largo de la secuencia Stand del
# modelo (medir_mdx_v23c.py) × escala; todos los jefes a 858, el tamaño de los jefes 2-9 de v18c.
JEFE_TAM = 858.
MEDIDA = ['Ghoul', 'Peasant', 'ChaosWarlock', 'OgreOneHeaded', 'Necromancer', 'NagaSummoner', 'SpiderBlack',
          'leon:Matias', 'leon:Maxmaso', 'MountainGiant']


def barra(alto, esc, minimo):
    """Altura extra de la barra (Barras_HT, sobre 150), por encima del modelo; como tamanos_v18c.barra."""
    return max(minimo, round(alto * esc + 30 - 150))
# Copias retexturadas: modelo del juego, textura vieja, nombre nuevo, bloque de pattack con la textura.
RETEX = [('Peasant.mdx', b'Textures\\Peasant.blp', 'PeruanoObrero', 40),
         ('OgreOneHeaded.mdx', b'units\\Creeps\\OgreOneHeaded\\OgreOneHeaded.blp', 'PeruanoTanque', 107),
         ('NagaSummoner.mdx', b'units\\Naga\\NagaSummoner\\NagaSummoner.blp', 'PeruanaSidosa', 92)]
ICONOS = [(68, BTN + 'BTNperuca.blp'), (69, 'ReplaceableTextures\\CommandButtonsDisabled\\DISBTNperuca.blp')]

# --- recursos ---
REC.mkdir(parents=True, exist_ok=True)
imports = []
for mdx, viejo, nuevo, blq in RETEX:
    b = bytearray((BASE / mdx).read_bytes())
    o, hechos = 4, 0
    while o < len(b):
        t, n = bytes(b[o:o + 4]), struct.unpack_from('<I', b, o + 4)[0]
        if t == b'TEXS':
            assert n % 268 == 0
            for i in range(n // 268):
                q = o + 8 + i * 268 + 4
                if bytes(b[q:q + 260]).split(b'\0')[0] == viejo:
                    ruta = f'war3mapImported\\{nuevo}.blp'.encode()
                    b[q:q + 260] = ruta + b'\0' * (260 - len(ruta))
                    hechos += 1
        o += 8 + n
    assert o == len(b) and hechos == 1, (mdx, hechos)
    (REC / f'{nuevo}.mdx').write_bytes(bytes(b))
    blp = next(BLQ.glob(f'block_{blq}.blp')).read_bytes()
    assert blp[:4] == b'BLP1'
    w, h = struct.unpack_from('<II', blp, 12)
    assert w <= 512 and h <= 512 and w & (w - 1) == 0 and h & (h - 1) == 0, (nuevo, w, h)
    (REC / f'{nuevo}.blp').write_bytes(blp)
    imports += [(f'war3mapImported\\{nuevo}.mdx', f'{nuevo}.mdx'), (f'war3mapImported\\{nuevo}.blp', f'{nuevo}.blp')]
# Modelos de Leon tal cual: el MDX en war3mapImported y su textura en la raíz, como la pide el modelo.
LEON = Path(__file__).resolve().parent.parent / 'modelos' / 'leon-v23c'
for nom in ('Matias', 'Maxmaso'):
    b = (LEON / f'{nom}.mdx').read_bytes()
    assert b[:4] == b'MDLX' and f'{nom}.blp\0'.encode() in b, nom
    b, _ = mx.sin_brillo(b)
    (REC / f'{nom}.mdx').write_bytes(b)
    blp = (LEON / f'{nom}.blp').read_bytes()
    w, h = struct.unpack_from('<II', blp, 12)
    assert blp[:4] == b'BLP1' and w <= 512 and h <= 512, nom
    (REC / f'{nom}.blp').write_bytes(blp)
    imports += [(f'war3mapImported\\{nom}.mdx', f'{nom}.mdx'), (f'{nom}.blp', f'{nom}.blp')]
# Retratos: el del juego con la misma textura que la copia, junto al modelo (war3mapImported\\X_Portrait.mdx).
RETRATOS = Path(__file__).resolve().parent.parent / 'modelos' / 'retratos-v23e'
for por, vieja, nueva, nom in [('Peasant_Portrait', b'Textures\\Peasant.blp', 'war3mapImported\\PeruanoObrero.blp', 'PeruanoObrero'),
                               ('OgreOneHeaded_Portrait', b'units\\Creeps\\OgreOneHeaded\\OgreOneHeaded.blp',
                                'war3mapImported\\PeruanoTanque.blp', 'PeruanoTanque'),
                               ('NagaSummoner_Portrait', b'units\\Naga\\NagaSummoner\\NagaSummoner.blp',
                                'war3mapImported\\PeruanaSidosa.blp', 'PeruanaSidosa'),
                               ('VillagerKid1_Portrait', b'units\\Critters\\VillagerKid1\\VillagerKid1.blp', 'Matias.blp', 'Matias')]:
    b = mx.retexturar((RETRATOS / f'{por}.mdx').read_bytes(), vieja, nueva.encode())
    assert mx.chunk(b, b'CAMS')[0] is not None, por
    (REC / f'{nom}_Portrait.mdx').write_bytes(b)
    imports.append((f'war3mapImported\\{nom}_Portrait.mdx', f'{nom}_Portrait.mdx'))
for blq, ruta in ICONOS:
    blp = next(BLQ.glob(f'block_{blq}.blp')).read_bytes()
    assert blp[:4] == b'BLP1' and struct.unpack_from('<II', blp, 12) == (64, 64)
    nom = ruta.split('\\')[-1]
    (REC / nom).write_bytes(blp)
    imports.append((ruta, nom))

# --- objetos ---
ui = leer_slk(SLK / 'unitUI.slk')
wp = leer_slk(SLK / 'UnitWeapons.slk')
fu = leer_func(SLK)
md = leer_slk(SLK / 'UnitMetaData.slk')
KIND = {'real': 1, 'unreal': 2, 'int': 0}


def kind(mid):
    t = md[mid]['type']
    return KIND.get(t, 3)


def valor(mid, v):
    k = kind(mid)
    if k == 0:
        return k, struct.pack('<i', int(v))
    if k in (1, 2):
        return k, struct.pack('<f', float(v))
    return k, str(v).encode('utf-8')


src = W_IN.read_bytes()
version, tables = parse(src)
assert encode(version, tables) == src, 'round trip differs'
filas = {r[1]: (t, i) for t, tab in enumerate(tables) for i, r in enumerate(tab)}
filas.update({r[0]: (0, i) for i, r in enumerate(tables[0])})


def poner(rid, cambios):
    t, i = filas[rid.encode()]
    base, new, mods = tables[t][i]
    fin = mods[0][3]
    assert all(m[3] == fin for m in mods)
    resto = [m for m in mods if m[0].decode() not in cambios]
    for mid, v in cambios.items():
        k, b = valor(mid, v)
        resto.append((mid.encode(), k, b, fin))
    tables[t][i] = (base, new, resto)


def nombre(rid):
    t, i = filas[rid.encode()]
    return next((m[2].decode('utf-8') for m in tables[t][i][2] if m[0] == b'unam'), None)


resumen, tam_json = [], {}
RAIZ = Path(__file__).resolve().parent.parent / 'modelos'
for k, cid, nom, mdl, esc, nat, ico, snd, mis in TIPOS:
    a, w = ui[nat], wp[nat]
    med = MEDIDA[k]
    alto, ancho, largo = stand(RAIZ / 'leon-v23c' / f'{med[5:]}.mdx' if med.startswith('leon:')
                               else RAIZ / 'enemigos-base-v23c' / f'{med}.mdx')
    tam = max(alto, ancho, largo)
    por_esc = float(a['scale']) / float(a['modelScale'])   # selección por unidad de escala (regla de Leon)
    comun = {'umdl': mdl, 'unam': nom, 'uico': ico, 'usnd': snd}
    for mid, col, d in (('ushu', a, 'unitShadow'), ('ushw', a, 'shadowW'), ('ushh', a, 'shadowH'),
                        ('ushx', a, 'shadowX'), ('ushy', a, 'shadowY'), ('ulpx', w, 'launchX'),
                        ('ulpy', w, 'launchY'), ('ulpz', w, 'launchZ'), ('uimz', w, 'impactZ')):
        if col.get(d) not in (None, '', '-', '_'):
            comun[mid] = col[d]
    if mis:
        f = fu[nat]
        comun.update({'ua1m': mis, 'uma1': f.get('Missilearc', '0') or '0', 'ua1z': f.get('Missilespeed', '900') or 900})
    ids = [(cid, esc, nom, 0), (f'ne0{k}', round(esc * ELITE, 3), f'Élite: {nom}', 80)]
    if k >= 1:
        ids.append(('nj0A' if k == 9 else f'nj0{k + 1}', round(JEFE_TAM / tam, 2), f'Jefe: {nom}', 170))
    for rid, e, n, minimo in ids:
        if rid != cid:
            viejo = nombre(rid)
            assert viejo and viejo.startswith(('Élite: ', 'Jefe: ')), (rid, viejo)
        sel = round(por_esc * e, 3)
        poner(rid, dict(comun, unam=n, usca=e, ussc=sel))
        tam_json[rid] = {'usca': e, 'ussc': sel, 'barra': barra(alto, e, minimo), 'tam': round(tam * e)}
        resumen.append((rid, n, e, sel, round(tam * e), barra(alto, e, minimo)))
out = encode(version, tables)
assert encode(*parse(out)) == out
W_OUT.write_bytes(out)

# --- imports ---
imp = I_IN.read_bytes()
iv, n = struct.unpack_from('<II', imp, 0)
assert iv == 1
i, nombres = 8, []
for _ in range(n):
    j = imp.index(b'\0', i + 1)
    nombres.append(imp[i + 1:j].decode('utf-8'))
    i = j + 1
assert i == len(imp)
for p, _ in imports:
    assert p not in nombres, p
extra = b''.join(bytes([13]) + p.encode() + b'\0' for p, _ in imports)
I_OUT.write_bytes(struct.pack('<II', 1, n + len(imports)) + imp[8:] + extra)
(REC / 'tamanos.json').write_text(json.dumps(tam_json, indent=1))
(REC / 'imports.tsv').write_text(''.join(f'{p}\t{f}\n' for p, f in imports))
print(json.dumps({'objetos': len(resumen), 'imports': len(imports)}))
for r in resumen:
    print(*r)
