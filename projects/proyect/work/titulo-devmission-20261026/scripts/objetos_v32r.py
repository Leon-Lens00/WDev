#!/usr/bin/env python3
"""v32r (06/12/2026): élites y jefes propios por tipo, como Village Protectors (cada tipo con su común, su élite y su
jefe distintos), con modelos de los mapas Altar's Rush v4 y Overcraft 2.1 y criaturas del juego de cada terreno.

Leon: "Con ellos se pueden agregar más tipos de unidades comunes, algo como VP que lleva varias unidades, importaremos
estos ahora" y "con encajar me referia al terreno pero en unidades u oleadas, aplicale las que vendria mejor a cada
terreno". Los comunes no cambian. Cada fila élite o jefe toma el aspecto y el ataque de su unidad (como v32q); conserva
el balance, las habilidades, el movimiento y, en la élite, su tinte de élite. Mismo tipo de ataque que el común (la
máscara de distancia de la raza no cambia). Jefe con el tinte de su unidad del juego o ninguno.
- Arena de Grom (raza 3): trols y orcos importados, ogros Stonemaul, harpías, Jefe Razormane, salamandra y wyrm.
- Arena marina (raza 1): limo verde y murciélago importados, makruras, mur'guls, hidra, elemental del mar, gigantes
  marinos, naga y espectro de las profundidades.
- Village Protectors (raza 7): élite del tipo 0 = diablillo (repetía el Flesh Golem del jefe).
- Gold Port (raza 0): jefe del Caballero = Caballero dragón (Davion de Overcraft).
Iconos de barra JefeIconoRaza{r}{k}.mdx de los jefes cambiados, con el icono del jefe (antes el del común).
Uso: objetos_v32r.py DIR_SLK DIR_MODELOS IN_W3U OUT_W3U DIR_ICONO(JefeIcono2.mdx) IN_IMP OUT_IMP SALIDA_DIR
"""
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import parse, encode
from slk_v23c import leer_slk, leer_func
from medir_mdx_v23c import stand

SLK, MOD, W_IN, W_OUT, ICO, I_IN, I_OUT, OUT = (Path(a) for a in sys.argv[1:9])
OUT.mkdir(parents=True, exist_ok=True)
IMP = 'war3mapImported\\'
BTN = 'ReplaceableTextures\\CommandButtons\\'
ALT = {'uani': 'alternate', 'ualp': 'alternate', 'ubpr': 'alternate'}


def imp(nat, archivo, nombre, **c):
    """Modelo importado con el aspecto/ataque de la unidad nat; c: campos que lo cambian."""
    return (nat, nombre, dict(umdl=IMP + archivo + '.mdl', **c), archivo)


def nat(n, nombre):
    return (n, nombre, {}, None)


TROLL_G = imp('ogru', 'TrollWarriorV2', 'Guerrero trol', uico=BTN + 'BTNHeadHunterBerserker.blp', usnd='HeadHunter')
TROLL_M = imp('odoc', 'TrollMageMask', 'Gran médico brujo')
LANZA = imp('ohun', 'OrcSpearthrowerV2', 'Lanzador orco', ua1m=IMP + 'OrcSpearthrowerMissileV2.mdl', usnd='Grunt', **ALT)
RABIOSO = imp('ohun', 'BerserkerArmoredBV2', 'Rabioso acorazado', uico=BTN + 'BTNHeadHunterBerserker.blp', **ALT)
LIMO = imp('nmpg', 'GreenSlime', 'Limo verde')
MURCI = imp('ehip', 'GiantBat_NoBlood', 'Murciélago gigante')
DIABLILLO = imp('ugho', 'Imp', 'Diablillo')
DAVION = imp('hkni', 'Davion', 'Caballero dragón', uico=BTN + 'BTNRedDragon.blp', usnd='HeroPaladin')
# (raza, k): (élite, jefe); None = no cambia esa fila.
CAMBIOS = {
    # Arena de Grom (raza 3). Jefes de las waves: 1 2 / 4 6 / 8 9.
    (3, 0): (nat('nqb4', 'Bestia plumífera berserk'), nat('nqb4', 'Bestia plumífera berserk')),
    (3, 1): (TROLL_G, nat('nogo', 'Ogro Stonemaul')),
    (3, 2): (LANZA, nat('nhrq', 'Reina harpía')),
    (3, 3): (nat('nrzg', 'Jefe Razormane'), nat('nrzg', 'Jefe Razormane')),
    (3, 4): (nat('nogm', 'Ogro vapuleador'), nat('nogn', 'Mago Stonemaul')),
    (3, 5): (nat('nhrh', 'Hechicera de tormenta'), nat('nhrh', 'Hechicera de tormenta')),
    (3, 6): (RABIOSO, TROLL_M),
    (3, 7): (nat('nhrw', 'Bruja harpía de viento'), nat('nhrw', 'Bruja harpía de viento')),
    (3, 8): (nat('ndsa', 'Salamandra'), nat('nstw', 'Wyrm de tormenta')),
    (3, 9): (nat('nogl', 'Señor ogro'), nat('noga', 'Jefe Stonemaul')),
    # Arena marina (raza 1). Jefes: 1 2 / 4 6 / 8 9.
    (1, 0): (LIMO, LIMO),
    (1, 1): (nat('nlkl', 'Señor de las mareas makrura'), nat('nsgh', 'Gigante marino cazador')),
    (1, 2): (nat('nmbg', "Mur'gul branquias sangrientas"), nat('nehy', 'Hidra anciana')),
    (1, 3): (nat('nmrv', "Merodeador mur'gul"), nat('nmrv', "Merodeador mur'gul")),
    (1, 4): (nat('nsel', 'Elemental del mar'), nat('Hvsh', 'Bruja del mar')),
    (1, 5): (nat('nsnp', 'Boca de dragón'), nat('nsnp', 'Boca de dragón')),
    (1, 6): (MURCI, nat('ndrv', 'Espectro de las profundidades')),
    (1, 7): (nat('nnsu', 'Invocadora naga'), nat('nnsu', 'Invocadora naga')),
    (1, 8): (nat('njga', 'Acechador de la jungla anciano'), nat('nsgb', 'Gigante marino behemoth')),
    (1, 9): (nat('nmyr', 'Mirmidón naga'), nat('nnrg', 'Guardia real naga')),
    # Village Protectors (raza 7) y Gold Port (raza 0).
    (7, 0): (DIABLILLO, None),
    (0, 7): (None, DAVION),
}
# Distancia por fila según la raza: Raza_Distancia (común/élite) y, en VP, Raza_DistanciaE/J.
MASCARA = {0: 316, 1: 180, 3: 485}
MASCARA_E7 = 74
EXTRA_IMP = ['Imp_GhoulVersion.blp']     # textura del diablillo, en la raíz como la pide Imp.mdx
ELITE = 1.6
ELITE_TAM = 520.
JEFE_TAM = 858.
PERFIL_DISTANCIA = 300
VEL_MAX = 1100.
ARCO_MIN = 0.15
SIN_PROYECTIL = 'Abilities\\Weapons\\Mortar\\MortarMissile.mdl'
AREA = {'ua1f': (0, 60), 'ua1h': (0, 100), 'ua1q': (0, 140), 'uhd1': (2, 0.5), 'uqd1': (2, 0.25),
        'ua1p': (3, 'ground,enemy')}
QUITA_CUERPO = ('ua1m', 'uma1', 'ua1z', 'umh1') + tuple(AREA)
Z = b'\0\0\0\0'

ui = leer_slk(SLK / 'unitUI.slk')
wp = leer_slk(SLK / 'UnitWeapons.slk')
fu = leer_func(SLK)
md = leer_slk(SLK / 'UnitMetaData.slk')
KIND = {'real': 1, 'unreal': 2, 'int': 0}


def vacio(v):
    return v in (None, '', '-', '_')


def kind(mid):
    return KIND.get(md[mid]['type'], 3)


def lee(d, c):
    k, b = d[c][1], d[c][2]
    if k == 0:
        return struct.unpack('<i', b)[0]
    if k in (1, 2):
        return struct.unpack('<f', b)[0]
    return b.rstrip(b'\0').decode('utf-8')


def pon(d, c, v):
    k = d[c][1] if c in d else kind(c)
    if k == 0:
        b = struct.pack('<i', int(v))
    elif k in (1, 2):
        b = struct.pack('<f', float(v))
    else:
        b = str(v).encode('utf-8')
    d[c] = (c.encode(), k, b, Z)


def aspecto(nat):
    a, w, f = ui[nat], wp[nat], fu.get(nat, {})
    ruta = a['file']
    modelo = ruta.split('\\')[-1]
    c = {'umdl': ruta + '.mdl', 'uico': f['Art'], 'usnd': a['unitSound']}
    tinte = tuple(int(a[x]) for x in ('red', 'green', 'blue'))
    if tinte != (255, 255, 255):
        c['_tinte'] = tinte
    for mid, col, dd in (('ushu', a, 'unitShadow'), ('ushw', a, 'shadowW'), ('ushh', a, 'shadowH'),
                         ('ushx', a, 'shadowX'), ('ushy', a, 'shadowY'), ('ulpx', w, 'launchX'),
                         ('ulpy', w, 'launchY'), ('ulpz', w, 'launchZ'), ('uimz', w, 'impactZ'),
                         ('udp1', w, 'dmgpt1'), ('ubs1', w, 'backSw1'), ('ucs1', w, 'weapType1')):
        if not vacio(col.get(dd)):
            c[mid] = col[dd]
    for mid in ('ulpz', 'uimz'):
        if mid in c and float(c[mid]) < 30:
            c[mid] = 30.
    tipo = w.get('weapTp1')
    rango = int(w['rangeN1']) if not vacio(w.get('rangeN1')) else 90
    dist = not vacio(tipo) and tipo != 'normal'
    if dist:
        c['ua1w'] = tipo
        c['ua1m'] = (f.get('Missileart') or SIN_PROYECTIL).split(',')[0]
        c['uma1'] = (f.get('Missilearc') or '0').split(',')[0]
        c['ua1z'] = (f.get('Missilespeed') or '900').split(',')[0]
    else:
        c['ua1w'] = 'normal'
        rango = min(rango, 150)
    return c, modelo, rango, dist and rango >= PERFIL_DISTANCIA, float(a['modelScale']), float(a['scale'])


src = W_IN.read_bytes()
version, tables = parse(src)
assert encode(version, tables) == src, 'round trip differs'
filas = {}
for t, tab in enumerate(tables):
    for i, r in enumerate(tab):
        filas[(r[1] if r[1].strip(b'\0') else r[0]).decode()] = (t, i)

ud = leer_slk(SLK / 'UnitData.slk')
datos = {'barras': {}, 'golpe': {}, 'escalas': {}, 'vuelo': {}, 'sin_vuelo': [], 'jefes': []}
modelos_imp = set()
for (r, k), filas_rk in sorted(CAMBIOS.items()):
    for clase, sp in zip('ej', filas_rk):
        if sp is None:
            continue
        unat, nom, extra, archivo = sp
        comun, modelo, rango, dist, esc_nat, sel_nat = aspecto(unat)
        if archivo:
            comun.update(extra)
            comun.pop('_tinte', None)
            esc_nat, sel_nat, modelo = 1., 1., archivo
            modelos_imp.add(archivo)
            if 'ua1m' in extra:
                modelos_imp.add(extra['ua1m'][len(IMP):-4])
            mdx = MOD / 'importados' / f'{archivo}.mdx'
        else:
            mdx = MOD / f'{modelo}.mdx'
        mask = MASCARA_E7 if (r == 7 and clase == 'e') else MASCARA[r]
        assert dist == bool(mask >> k & 1), (r, k, clase, unat, dist)
        alto, ancho, largo = stand(mdx)
        tam = max(alto, ancho, largo)
        rid = f'z{clase}{r}{k}'
        t, i = filas[rid]
        base, _, mods = tables[t][i]
        d = {m[0].decode(): m for m in mods}
        if clase == 'e':
            e, n, minimo = round(min(esc_nat * ELITE, ELITE_TAM / tam), 3), f'Élite: {nom}', 80
        else:
            e, n, minimo = round(JEFE_TAM / tam, 2), f'Jefe: {nom}', 170
        sel = round(sel_nat / esc_nat * e, 3)
        rel = e / esc_nat
        extra_r = round(36 * sel * (1 - 1 / rel)) if rel > 1 else 0
        if clase == 'j':
            for mid in ('uclr', 'uclg', 'uclb'):
                d.pop(mid, None)
        for mid in ALT:
            d.pop(mid, None)
        for c, v in comun.items():
            if c == '_tinte':
                if clase == 'j':
                    for mid, x in zip(('uclr', 'uclg', 'uclb'), v):
                        pon(d, mid, x)
                continue
            pon(d, c, v)
        if not dist:
            for c in QUITA_CUERPO:
                d.pop(c, None)
        pon(d, 'unam', n)
        pon(d, 'usca', e)
        pon(d, 'ussc', sel)
        pon(d, 'ua1r', rango + extra_r)
        acq = lee(d, 'uacq') if 'uacq' in d else float(wp[base.decode()]['acquire'])
        if acq < rango + extra_r + 200:
            pon(d, 'uacq', float(rango + extra_r + 200))
        if dist:
            vel = lee(d, 'ua1z')
            arco = lee(d, 'uma1')
            pon(d, 'ua1w', 'artillery')
            pon(d, 'ua1z', min(vel, VEL_MAX))
            pon(d, 'uma1', max(arco, ARCO_MIN))
            pon(d, 'umh1', 0)
            for c, (_, v) in AREA.items():
                if c not in d:
                    pon(d, c, v)
        tables[t][i] = (base, rid.encode(), list(d.values()))
        datos['barras'][rid] = max(minimo, round(alto * e + 30 - 150))
        datos['golpe'][rid] = sel
        datos['escalas'][rid] = e
        if ud[unat].get('movetp') == 'fly':
            datos['vuelo'][rid] = min(450, round(float(ud[unat]['moveHeight']) * min(1.5, e / esc_nat)))
        else:
            datos['sin_vuelo'].append(rid)
        if clase == 'j':
            datos['jefes'].append({'raza': r, 'k': k, 'modelo': modelo, 'icono': comun['uico'], 'nombre': nom})

# Icono de la barra del jefe: yi r k con su JefeIconoRaza r k.mdx (icono del jefe nuevo).
plantilla = (ICO / 'JefeIcono2.mdx').read_bytes()
viejos = re.findall(rb'ReplaceableTextures\\CommandButtons\\BTN[^\0]*\.blp', plantilla)
assert len(viejos) == 1, viejos
p0 = plantilla.index(viejos[0])
assert plantilla[p0 + len(viejos[0]):p0 + 260] == bytes(260 - len(viejos[0]))
nuevos_imp = [IMP + f'{a}.mdx' for a in sorted(modelos_imp)] + EXTRA_IMP
iconos = []
for j in datos['jefes']:
    r, k = j['raza'], j['k']
    nombre = f'UI\\HealthBarsHorizontal\\JefeIconoRaza{r}{k}.mdx'
    ico = j['icono'].encode()
    assert ico.lower().startswith(b'replaceabletextures\\commandbuttons\\btn') and len(ico) < 260, ico
    (OUT / f'JefeIconoRaza{r}{k}.mdx').write_bytes(plantilla[:p0] + ico.ljust(260, b'\0') + plantilla[p0 + 260:])
    t, i = filas[f'yi{r}{k}']
    base, rid, mods = tables[t][i]
    d = {m[0].decode(): m for m in mods}
    assert lee(d, 'umdl') == nombre, (r, k, lee(d, 'umdl'))
    iconos.append(nombre)
datos['iconos'] = iconos

out = encode(version, tables)
assert encode(*parse(out)) == out
for tab in parse(out)[1]:
    for _b, _r, mods in tab:
        for m in mods:
            assert m[1] != 3 or b'\0' not in m[2], (_r, m[0])
W_OUT.write_bytes(out)

bi = I_IN.read_bytes()
iv, n = struct.unpack_from('<II', bi, 0)
assert iv == 1
i, nombres = 8, []
for _ in range(n):
    j = bi.index(b'\0', i + 1)
    nombres.append(bi[i + 1:j].decode('utf-8'))
    i = j + 1
assert i == len(bi)
nuevos_imp = [p for p in nuevos_imp if p not in nombres]
extra = b''.join(bytes([13]) + p.encode() + b'\0' for p in nuevos_imp)
I_OUT.write_bytes(struct.pack('<II', 1, n + len(nuevos_imp)) + bi[8:] + extra)
datos['imports_nuevos'] = nuevos_imp
(OUT / 'razas.json').write_text(json.dumps(datos, indent=1, ensure_ascii=False))
print(json.dumps({'filas': len(datos['escalas']), 'vuelo': datos['vuelo'], 'iconos': len(iconos),
                  'imports': nuevos_imp}, ensure_ascii=False))
