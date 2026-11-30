#!/usr/bin/env python3
"""v25r (26/11/2026): raza 7, demonios de Village Protectors 1.54 (plan devmission-village-protectors.md, fase 2).

Leon aprobó el reparto de las 10 tandas: un común nuevo por tanda, élites con los "extra" de VP y los jefes de VP en su
orden. Como objetos_v24j.py (nagas): cada fila es copia de la ranura de pattack de su tipo (balance de siempre) con
modelo, escala, selección, nombre, icono, sonidos, golpe y proyectil de su aspecto; artillería en los de distancia y
daño de élite de v23l. A diferencia de las nagas, común, élite y jefe tienen cada uno su aspecto y su ataque (cuerpo a
cuerpo o distancia), con su máscara de distancia (común, élite y jefe).
- El jefe de la tanda 1 es la élite del tipo 0 (DevJefe_Id): Flesh Golem va de élite 0 (Faceless no entra).
- Modelos importados de VP en war3mapImported\\VP*.mdx; sus dos texturas propias en la raíz, como las pide el modelo.
- Presentación, barra, icono y nombre de los 10 jefes ('yp'/'yk'/'yi'/'YN' 7 k), con jefe_pres_v25r.py.
Uso: objetos_v25r.py DIR_SLK DIR_MODELOS IN_W3U OUT_W3U IN_W3B OUT_W3B IN_IMP OUT_IMP DIR_RECURSOS
"""
from pathlib import Path
import json
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import parse, encode
from slk_v23c import leer_slk, leer_func
from medir_mdx_v23c import stand

SLK, MOD, W_IN, W_OUT, B_IN, B_OUT, I_IN, I_OUT, REC = (Path(a) for a in sys.argv[1:10])
REC.mkdir(parents=True, exist_ok=True)
R = 7
COMUNES = ['nmcf', 'nlpr', 'ntrh', 'nmtw', 'nmsn', 'nlds', 'nmmu', 'nnsw', 'ntrg', 'ntrd']
ELITE = 1.6
ELITE_TAM = 520.
JEFE_TAM = 858.
PERFIL_DISTANCIA = 300
Z = b'\0\0\0\0'
VEL_MAX = 1100.
ARCO_MIN = 0.15
F_ELITE = 0.20 / 0.35
SIN_PROYECTIL = 'Abilities\\Weapons\\Mortar\\MortarMissile.mdl'
AREA = {'ua1f': (0, 60), 'ua1h': (0, 100), 'ua1q': (0, 140), 'uhd1': (2, 0.5), 'uqd1': (2, 0.25),
        'ua1p': (3, 'ground,enemy')}
# Importados de VP: nombre -> archivo en DIR_MODELOS.
IMP = {'Lurker': 'war3mapImported\\VPLurker', 'Troll_SnowTroll': 'war3mapImported\\VPSnowTroll',
       'SkeletonBerserker': 'war3mapImported\\VPSkeletonBerserker', 'The Decay': 'war3mapImported\\VPDecay',
       'HellstoneGolem': 'war3mapImported\\VPHellstoneGolem'}
TEXTURAS = ['Lurker.blp', 'TrollSnow_Lite.blp']
MISIL_VP = 'war3mapImported\\VPMastermindMissile.mdl'
BANSHEE = 'Abilities\\Weapons\\BansheeMissile\\BansheeMissile.mdl'

# (nativo de sus datos, nombre, cambios de VP). 'mdl': ruta del juego sin extensión o nombre de IMP.
COMUN = [
    ('nzom', 'Zombi', {}),
    ('uaco', 'Acólito', {'ua1w': 'missile', 'ua1m': BANSHEE, 'ua1r': 500, 'ua1z': 1000}),
    ('zzrg', 'Zergling', {}),
    ('zhyd', 'Hidralisco', {'ua1r': 425}),
    ('uban', 'Banshee', {'mdl': 'units\\creeps\\BansheeGhost\\BansheeGhost'}),
    ('ugho', 'Necrófago', {}),
    ('uskm', 'Esqueleto mago', {}),
    ('ucry', 'Demonio nerubiano', {}),
    ('ugar', 'Gárgola', {'ua1w': 'missile', 'ua1m': 'Abilities\\Weapons\\GargoyleMissile\\GargoyleMissile.mdl',
                         'ua1r': 400}),
    ('nlv3', 'Demonio de lava', {'ua1r': 500}),
]
ELITES = [
    ('nfgl', 'Flesh Golem', {}),
    ('ucry', 'Lurker', {'mdl': 'Lurker', 'ua1m': 'Abilities\\Spells\\Items\\OrbCorruption\\OrbCorruptionMissile.mdl'}),
    ('nogm', 'Trol de nieve', {'mdl': 'Troll_SnowTroll', 'uico': 'ReplaceableTextures\\CommandButtons\\BTNOgreMagi.blp',
                               'usnd': 'MountainGiant', 'ucs1': 'WoodHeavyBash'}),
    ('umtw', 'Carro de carne', {'ua1w': 'msplash', 'ua1r': 650}),
    ('uske', 'Esqueleto berserker', {'mdl': 'SkeletonBerserker', 'ucs1': 'MetalMediumChop',
                                     'uico': 'ReplaceableTextures\\CommandButtons\\BTNSkeletonArcher.blp'}),
    ('nanw', 'Escorpión', {}),
    ('ubsp', 'Destructor', {'ua1w': 'missile'}),
    ('uabo', 'Abominación', {}),
    ('ndmu', 'Mutante', {}),
    ('nbal', 'Demonio guardián', {'ua1w': 'normal', 'ua1r': 100, 'ucs1': 'MetalHeavySlice'}),
]
JEFES = [None,
    ('npfl', 'Fel Stalker', {}),
    ('nrvi', 'Ice Spectrum', {'ua1w': 'missile', 'ua1r': 650, 'ua1z': 1200,
                              'ua1m': 'Abilities\\Weapons\\ZigguratFrostMissile\\ZigguratFrostMissile.mdl'}),
    ('nfov', 'Felguard', {}),
    ('nfsh', 'Fallen Witch', {'mdl': 'The Decay', 'ua1w': 'msplash', 'uma1': 0.2, 'ua1z': 750,
                              'ua1m': 'Abilities\\Weapons\\DemonHunterMissile\\DemonHunterMissile.mdl',
                              'uico': 'ReplaceableTextures\\CommandButtons\\BTNSacrificialSkull.blp',
                              'usnd': 'Skeleton'}),
    ('nnwr', 'Reina nerubiana', {'uico': 'ReplaceableTextures\\CommandButtons\\BTNNerubianQueen.blp'}),
    ('ndqs', 'Queen of Suffering', {'mdl': 'units\\demon\\Demoness\\Demoness', 'ua1w': 'missile', 'ua1r': 625,
                                    'ua1z': 1200, 'ua1m': MISIL_VP,
                                    'uico': 'ReplaceableTextures\\CommandButtons\\BTNDemoness.blp'}),
    ('nbal', 'Demonio guardián', {'ua1w': 'normal', 'ua1r': 100, 'ucs1': 'MetalHeavySlice'}),
    ('nfel', 'Infernal Stalker', {}),
    ('nbal', 'Vulcanus', {'mdl': 'HellstoneGolem', 'ua1w': 'normal', 'ua1r': 125, 'ucs1': 'MetalHeavyBash',
                          'uico': 'ReplaceableTextures\\CommandButtons\\BTNIncinerate.blp'}),
]


def jefe_de(k):
    return 'nj0A' if k == 9 else f'nj0{k + 1}'


def barra(alto, esc, minimo):
    return max(minimo, round(alto * esc + 30 - 150))


def vacio(v):
    return v in (None, '', '-', '_')


ui = leer_slk(SLK / 'unitUI.slk')
wp = leer_slk(SLK / 'UnitWeapons.slk')
fu = leer_func(SLK)
md = leer_slk(SLK / 'UnitMetaData.slk')
KIND = {'real': 1, 'unreal': 2, 'int': 0}


def valor(mid, v):
    k = KIND.get(md[mid]['type'], 3)
    if k == 0:
        return k, struct.pack('<i', int(v))
    if k in (1, 2):
        return k, struct.pack('<f', float(v))
    return k, str(v).encode('utf-8')


src = W_IN.read_bytes()
version, tables = parse(src)
assert encode(version, tables) == src, 'round trip differs'
filas = {}
for t, tab in enumerate(tables):
    for i, r in enumerate(tab):
        filas[(r[1] if r[1].strip(b'\0') else r[0]).decode()] = (t, i)


def mods_de(rid):
    t, i = filas[rid]
    base, _, mods = tables[t][i]
    return base, {m[0].decode(): m for m in mods}


def nuevo(rid, base, mods, cambios, quitar=()):
    assert rid not in filas, rid
    m = {c: (c.encode(), x[1], x[2], Z) for c, x in mods.items() if c not in quitar and c not in cambios}
    for mid, v in cambios.items():
        k, b = valor(mid, v)
        m[mid] = (mid.encode(), k, b, Z)
    tables[1].append((base, rid.encode(), list(m.values())))
    filas[rid] = (1, len(tables[1]) - 1)


def leer(mods, c, fmt, defecto):
    return struct.unpack('<' + fmt, mods[c][2])[0] if c in mods else defecto


def lee(d, c):
    k, b = d[c][1], d[c][2]
    if k == 0:
        return struct.unpack('<i', b)[0]
    if k in (1, 2):
        return struct.unpack('<f', b)[0]
    return b.rstrip(b'\0').decode('utf-8')


def pon(d, c, k, v):
    if k == 0:
        b = struct.pack('<i', int(v))
    elif k in (1, 2):
        b = struct.pack('<f', float(v))
    else:
        b = str(v).encode('utf-8')
    if c in d:
        assert d[c][1] == k, (c, d[c][1], k)
    d[c] = (c.encode(), k, b, Z)


def v23l(rid, alcance):
    """Artillería para los de distancia y daño de élite de objetos_v23l.py, sobre la fila rid."""
    t, i = filas[rid]
    base, _, mods = tables[t][i]
    d = {m[0].decode(): m for m in mods}
    arma = lee(d, 'ua1w') if 'ua1w' in d else 'normal'
    if arma in ('missile', 'instant', 'msplash') and alcance >= PERFIL_DISTANCIA:
        pon(d, 'ua1w', d['ua1w'][1], 'artillery')
        if arma == 'instant':
            pon(d, 'ua1m', d['ua1m'][1] if 'ua1m' in d else 3, SIN_PROYECTIL)
        vel = lee(d, 'ua1z') if 'ua1z' in d else 900.
        arco = lee(d, 'uma1') if 'uma1' in d else 0.
        pon(d, 'ua1z', d['ua1z'][1] if 'ua1z' in d else 2, min(vel, VEL_MAX))
        pon(d, 'uma1', d['uma1'][1] if 'uma1' in d else 2, max(arco, ARCO_MIN))
        pon(d, 'umh1', d['umh1'][1] if 'umh1' in d else 0, 0)
        for c, (k, v) in AREA.items():
            if c not in d:
                pon(d, c, k, v)
    if rid[:2] == 'ze':
        b, n, s = (lee(d, c) for c in ('ua1b', 'ua1d', 'ua1s'))
        media = b + n * (s + 1) / 2.
        s2 = max(1, round(s * F_ELITE))
        b2 = max(0, round(media * F_ELITE - n * (s2 + 1) / 2.))
        pon(d, 'ua1b', d['ua1b'][1], b2)
        pon(d, 'ua1s', d['ua1s'][1], s2)
    tables[t][i] = (base, rid.encode(), list(d.values()))


def aspecto(nat, over):
    """Campos de aspecto y ataque de un nativo con los cambios de VP; devuelve (cambios, quitar, modelo, rango, dist)."""
    a, w, f = ui[nat], wp[nat], fu.get(nat, {})
    ruta = over.get('mdl', a['file'])
    if ruta in IMP:
        modelo, mdl = ruta, IMP[ruta] + '.mdl'
    else:
        modelo, mdl = ruta.split('\\')[-1], ruta + '.mdl'
    c = {'umdl': mdl, 'uico': over.get('uico', f['Art']), 'usnd': over.get('usnd', a['unitSound'])}
    for mid, col, dd in (('ushu', a, 'unitShadow'), ('ushw', a, 'shadowW'), ('ushh', a, 'shadowH'),
                         ('ushx', a, 'shadowX'), ('ushy', a, 'shadowY'), ('ulpx', w, 'launchX'),
                         ('ulpy', w, 'launchY'), ('ulpz', w, 'launchZ'), ('uimz', w, 'impactZ'),
                         ('udp1', w, 'dmgpt1'), ('ubs1', w, 'backSw1'), ('ucs1', w, 'weapType1')):
        if not vacio(col.get(dd)):
            c[mid] = col[dd]
    if 'ucs1' in over:
        c['ucs1'] = over['ucs1']
    for mid in ('ulpz', 'uimz'):
        if mid in c and float(c[mid]) < 30:
            c[mid] = 30.
    tipo = over.get('ua1w', w.get('weapTp1'))
    rango = int(over.get('ua1r', w['rangeN1'] if not vacio(w.get('rangeN1')) else 90))
    dist = not vacio(tipo) and tipo != 'normal'
    quitar = ()
    if dist:
        c['ua1w'] = tipo
        c['ua1m'] = over.get('ua1m', (f.get('Missileart') or SIN_PROYECTIL).split(',')[0])
        c['uma1'] = over.get('uma1', (f.get('Missilearc') or '0').split(',')[0])
        c['ua1z'] = over.get('ua1z', (f.get('Missilespeed') or '900').split(',')[0])
    else:
        c['ua1w'] = 'normal'
        rango = min(rango, 150)
        quitar = ('ua1m', 'uma1', 'ua1z')
    return c, quitar, modelo, rango, dist and rango >= PERFIL_DISTANCIA, float(a['modelScale']), float(a['scale'])


datos = {'razas': {}, 'barras': {}, 'jefes': [], 'golpe': {}}
mascaras = {'c': 0, 'e': 0, 'j': 0}
for k in range(10):
    grupo = [('c', COMUNES[k], f'zc{R}{k}', COMUN[k]), ('e', f'ne0{k}', f'ze{R}{k}', ELITES[k])]
    if k >= 1:
        grupo.append(('j', jefe_de(k), f'zj{R}{k}', JEFES[k]))
    for clase, slot, rid, (nat, nom, over) in grupo:
        comun, quitar, modelo, rango, dist, esc_nat, sel_nat = aspecto(nat, over)
        alto, ancho, largo = stand(MOD / f'{modelo}.mdx')
        tam = max(alto, ancho, largo)
        por_esc = sel_nat / esc_nat
        if clase == 'c':
            e, n, minimo = esc_nat, nom, 0
        elif clase == 'e':
            e, n, minimo = round(min(esc_nat * ELITE, ELITE_TAM / tam), 3), f'Élite: {nom}', 80
        else:
            e, n, minimo = round(JEFE_TAM / tam, 2), f'Jefe: {nom}', 170
        if dist:
            mascaras[clase] |= 1 << k
        base, mods = mods_de(slot)
        sel = round(por_esc * e, 3)
        rel = e / esc_nat
        extra = round(36 * sel * (1 - 1 / rel)) if rel > 1 else 0
        cambios = dict(comun, unam=n, usca=e, ussc=sel, ua1r=rango + extra)
        acq = leer(mods, 'uacq', 'f', float(wp[base.decode()]['acquire']))
        if acq < rango + extra + 200:
            cambios['uacq'] = float(rango + extra + 200)
        nuevo(rid, base, mods, cambios, quitar)
        v23l(rid, rango)
        datos['barras'][rid] = barra(alto, e, minimo)
        datos['golpe'][rid] = [sel, slot]
        if clase == 'j' or (clase == 'e' and k == 0):
            icono = comun['uico']
            datos['jefes'].append({'raza': R, 'k': k, 'modelo': modelo, 'icono': icono,
                                   'nombre': f'{nom} de élite' if k == 0 else nom})
datos['razas'][str(R)] = {'nombre': 'Demonios', 'plural4': 'Las Banshees', 'mascara': mascaras['c'],
                          'mascaraE': mascaras['e'], 'mascaraJ': mascaras['j']}
imports = [(IMP[m] + '.mdx', f'modelos/{m}.mdx') for m in IMP] + [(MISIL_VP[:-4] + '.mdx', 'modelos/MastermindMissile.mdx')]
imports += [(t, f'modelos/{t}') for t in TEXTURAS]

# Presentación, barra e icono de los jefes: copias de upj2, hbk2 y hbj2 con su recurso.
for j in datos['jefes']:
    r, k = j['raza'], j['k']
    for slot, rid, mdl, n in (('upj2', f'yp{r}{k}', f'war3mapImported\\PresRaza{r}{k}.mdx', ' '),
                              ('hbk2', f'yk{r}{k}', f'UI\\HealthBarsHorizontal\\HealthJefeRaza{r}{k}.mdx',
                               f'Boss health bar raza {r} {k}'),
                              ('hbj2', f'yi{r}{k}', f'UI\\HealthBarsHorizontal\\JefeIconoRaza{r}{k}.mdx',
                               f'Boss icon raza {r} {k}')):
        base, mods = mods_de(slot)
        nuevo(rid, base, mods, {'umdl': mdl, 'unam': n})
    imports += [(f'war3mapImported\\PresRaza{r}{k}.mdx', f'pres/PresRaza{r}{k}.mdx'),
                (f'UI\\HealthBarsHorizontal\\HealthJefeRaza{r}{k}.mdx', f'pres/HealthJefeRaza{r}{k}.mdx'),
                (f'UI\\HealthBarsHorizontal\\JefeIconoRaza{r}{k}.mdx', f'pres/JefeIconoRaza{r}{k}.mdx'),
                (f'war3mapImported\\JefeNombreRaza{r}{k}.blp', f'pres/JefeNombreRaza{r}{k}.blp')]
assert len(datos['jefes']) == 10
out = encode(version, tables)
assert encode(*parse(out)) == out
for tab in parse(out)[1]:
    for _b, _r, mods in tab:
        for m in mods:
            assert m[1] != 3 or b'\0' not in m[2], (_r, m[0])
W_OUT.write_bytes(out)

# --- nombres del jefe (w3b) ---
bsrc = B_IN.read_bytes()
bver, btab = parse(bsrc)
assert encode(bver, btab) == bsrc
bfilas = {(r[1] if r[1].strip(b'\0') else r[0]).decode(): r for t in btab for r in t}
for j in datos['jefes']:
    r, k = j['raza'], j['k']
    rid = f'YN{r}{k}'
    assert rid not in bfilas, rid
    base, _, dmods = bfilas['DPN2']
    cambios = {b'btxf': f'war3mapImported\\JefeNombreRaza{r}{k}.blp'.encode(), b'bnam': f'JefeNombreRaza{r}{k}'.encode()}
    btab[1].append((base, rid.encode(), [(c, ty, cambios.get(c, v), rid.encode()) for c, ty, v, _ in dmods]))
    bfilas[rid] = btab[1][-1]
bout = encode(bver, btab)
assert encode(*parse(bout)) == bout
B_OUT.write_bytes(bout)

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
(REC / 'imports.tsv').write_text(''.join(f'{p}\t{f}\n' for p, f in imports))
(REC / 'jefes.json').write_text(json.dumps({'jefes': datos['jefes']}, indent=1, ensure_ascii=False))
(REC / 'razas.json').write_text(json.dumps(datos, indent=1, ensure_ascii=False))
print(json.dumps({'demonios': len(datos['barras']) + 30, 'imports': len(imports), 'mascaras': mascaras},
                 ensure_ascii=False))
