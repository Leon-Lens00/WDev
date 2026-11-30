#!/usr/bin/env python3
"""v26a (27/11/2026): raza 8, pingüinos infectados de Yetix (plan devmission-zona-militar.md).

Leon: "pinguinos kcheros la invadieron, comandados por alguien llamado Yetix, los pinguinos fueron infectados y estan
asi". Como objetos_v25r.py (demonios): cada fila copia la ranura de pattack de su tipo (balance de siempre) con el
aspecto y el ataque de un nativo parecido y el modelo del PenguinPack de Epsilon (modelos/pinguinos-v26a, sin luces).
- Siete modelos para 29 unidades: se reparten con escala ('esc', los pingüinos del paquete son del tamaño de la
  crítica) y tinte (uclr/uclg/uclb). Común y élite parten de 'esc'; la élite crece ×1,6 hasta ELITE_TAM; el jefe, a
  JEFE_TAM como siempre.
- RockMage y FlyingPenguin sólo atacan con "Spell Attack": 'uani' = spell.
- El jefe de la tanda 10 es Yetix (HeroPandarenRider), con escala de jefe fija ('escj').
- Presentación, barra, icono y nombre de los 10 jefes ('yp'/'yk'/'yi'/'YN' 8 k) con jefe_pres_v25r.py.
Uso: objetos_v26a.py DIR_SLK DIR_MODELOS IN_W3U OUT_W3U IN_W3B OUT_W3B IN_IMP OUT_IMP DIR_RECURSOS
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
R = 8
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
# Importados del paquete: nombre -> ruta en el mapa (archivo <nombre>.mdx en DIR_MODELOS).
IMP = {n: f'war3mapImported\\Ping{n}' for n in ('PenguinWorker', 'AxePenguin', 'PenguinMarine', 'SpiderPenguin',
                                                'PenguinRockMage', 'FlyingPenguin', 'BigPenguin', 'HeroPandarenRider')}
MISILES = {n: f'war3mapImported\\Ping{n}' for n in ('PenguinRockMageMissile', 'FlyingPenguinMissile')}
TEXTURAS = []
ROCA = MISILES['PenguinRockMageMissile'] + '.mdl'
PEZ = MISILES['FlyingPenguinMissile'] + '.mdl'
BALA = 'Abilities\\Weapons\\GyroCopter\\GyroCopterMissile.mdl'
ICO = 'ReplaceableTextures\\CommandButtons\\BTNPenguin.blp'
P = {'usnd': 'Penguin', 'uico': ICO}
OBRERO = dict(P, mdl='PenguinWorker', esc=2.2)
HACHA = dict(P, mdl='AxePenguin', esc=2.0)
TIRADOR = dict(P, mdl='PenguinMarine', esc=1.8, ua1w='missile', ua1m=BALA, ua1r=450, ua1z=1100)
ARANA = dict(P, mdl='SpiderPenguin', esc=0.85, uico='ReplaceableTextures\\CommandButtons\\BTNSpider.blp')
ROCAS = dict(P, mdl='PenguinRockMage', esc=1.5, ua1w='missile', ua1m=ROCA, ua1r=500, ua1z=900, uma1=0.25,
             uani='spell')
VOLADOR = dict(P, mdl='FlyingPenguin', esc=1.3, ua1w='missile', ua1m=PEZ, ua1r=450, ua1z=1000, uma1=0.2,
               uani='spell')
GRANDOTE = dict(P, mdl='BigPenguin', esc=1.3, usnd='Magnataur')


def tinte(d, r, g, b, **mas):
    return dict(d, uclr=r, uclg=g, uclb=b, **mas)


# (nativo de sus datos, nombre, aspecto). 'mdl': nombre de IMP; 'esc': escala del común (base de la élite).
COMUN = [
    ('hpea', 'Pingüino infectado', OBRERO),
    ('hfoo', 'Pingüino del hacha', HACHA),
    ('hrif', 'Pingüino tirador', TIRADOR),
    ('nsgt', 'Pingüino araña', ARANA),
    ('hrif', 'Pingüino de las rocas', ROCAS),
    ('hgyr', 'Pingüino volador', VOLADOR),
    ('hpea', 'Pingüino podrido', tinte(OBRERO, 140, 210, 120, esc=2.4)),
    ('hfoo', 'Pingüino berserker', tinte(HACHA, 255, 140, 140, esc=2.2)),
    ('hrif', 'Pingüino francotirador', tinte(TIRADOR, 150, 170, 255, ua1r=600)),
    ('nmgw', 'Pingüino grandote', GRANDOTE),
]
ELITES = [
    ('nmgw', 'Gran pingüino', GRANDOTE),
    ('hfoo', 'Pingüino del hacha', tinte(HACHA, 255, 215, 110)),
    ('hrif', 'Pingüino tirador', tinte(TIRADOR, 255, 215, 110)),
    ('nsgt', 'Pingüino araña', tinte(ARANA, 200, 130, 255)),
    ('hrif', 'Pingüino de las rocas', tinte(ROCAS, 150, 200, 255)),
    ('hgyr', 'Pingüino volador', tinte(VOLADOR, 255, 200, 120)),
    ('hpea', 'Capataz de la base', tinte(OBRERO, 255, 200, 120)),
    ('nmgw', 'Pingüino blindado', tinte(GRANDOTE, 160, 160, 210)),
    ('hrif', 'Pingüino de las rocas', tinte(ROCAS, 255, 150, 150)),
    ('hfoo', 'Pingüino verdugo', tinte(HACHA, 130, 130, 130)),
]
JEFES = [None,
    ('hfoo', 'Comandante Aleta', HACHA),
    ('hrif', 'Sargento Pico', TIRADOR),
    ('nsgt', 'Madre Araña', ARANA),
    ('hrif', 'Chamán de la Roca', ROCAS),
    ('hgyr', 'As del Hielo', VOLADOR),
    ('nmgw', 'Gordo Bigotes', GRANDOTE),
    ('hpea', 'Capataz Mayor', tinte(OBRERO, 255, 190, 90)),
    ('nmgw', 'Pingüino Emperador', tinte(GRANDOTE, 200, 210, 255)),
    # Yetix: la extensión guardada del Stand (427 de ancho) no es la pose (162 × 170): escala de jefe fija.
    ('Npbm', 'Yetix', dict(mdl='HeroPandarenRider', usnd='PandarenBrewmaster', ucs1='WoodHeavyBash', escj=5.0,
                           uico='ReplaceableTextures\\CommandButtons\\BTNPandarenBrewmaster.blp')),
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
    for mid in ('uclr', 'uclg', 'uclb', 'uani'):
        if mid in over:
            c[mid] = over[mid]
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
        esc0 = over.get('esc', esc_nat)
        if clase == 'c':
            e, n, minimo = esc0, nom, 0
        elif clase == 'e':
            e, n, minimo = round(min(esc0 * ELITE, ELITE_TAM / tam), 3), f'Élite: {nom}', 80
        else:
            e, n, minimo = round(over.get('escj', JEFE_TAM / tam), 2), f'Jefe: {nom}', 170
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
datos['razas'][str(R)] = {'nombre': 'Pingüinos', 'plural4': 'Los pingüinos de las rocas', 'mascara': mascaras['c'],
                          'mascaraE': mascaras['e'], 'mascaraJ': mascaras['j']}
imports = [(IMP[m] + '.mdx', f'modelos/{m}.mdx') for m in IMP] + [(MISILES[m] + '.mdx', f'modelos/{m}.mdx') for m in MISILES]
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
print(json.dumps({'pingüinos': len(datos['barras']) + 30, 'imports': len(imports), 'mascaras': mascaras},
                 ensure_ascii=False))
