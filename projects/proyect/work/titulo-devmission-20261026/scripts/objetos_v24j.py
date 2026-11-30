#!/usr/bin/env python3
"""v24j (25/11/2026): dos razas más para las oleadas, una por escenario (plan devmission-rework-v24f.md, punto 4).

Leon: "el mapa de gold sera de humanos exclusivo, el de ciudadela es de los peruanos y el primero es de los nagas".

- Raza 5, nagas (Swamped Temple): diez tipos del juego, del más débil al más fuerte, hechos como objetos_v23j.py (copia
  de la ranura de pattack de su tipo con modelo, escala, selección, nombre, icono, sonidos, golpe y proyectil del tipo
  naga) y con lo que v23l puso a las razas (artillería en los de distancia, daño de élite × 0,20 / 0,35). Jefe del
  tipo 0: su élite (v24i). Presentación, barra, icono y nombre de los 10 jefes ('yp'/'yk'/'yi'/'YN' 5 k).
- Raza 6, peruanos (la ciudadela): las unidades de la oleada peruana de pattack tal cual ('zc' 6 k = común de la
  ranura, 'ze' 6 k = 'ne0k', 'zj' 6 k = su 'nj'), con el daño de élite de v23l. Presentación, barra, icono y nombre de
  los jefes 1-9: copias de las de pattack (upj, hbk, hbj, DPN); la del tipo 0 (El Caníbal de élite) se hace nueva.
- Gold Port sigue con los humanos (raza 0).
Uso: objetos_v24j.py DIR_SLK DIR_MODELOS IN_W3U OUT_W3U IN_W3B OUT_W3B IN_IMP OUT_IMP DIR_RECURSOS
  DIR_MODELOS: modelos/razas-v24j (del juego, SHA256SUMS). DIR_RECURSOS: jefes.json (jefe_pres_v24j.py), razas.json
  (v24j.py) e imports.tsv.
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

NAGAS = ('Nagas', 'Los Mirmidones', [
    ('nmpe', "Esclavo mur'gul"), ('nnmg', "Atracador mur'gul"), ('nmsn', "Lanzasombras mur'gul"),
    ('nnsw', 'Bruja del mar'), ('nmyr', 'Mirmidón naga'), ('nsnp', 'Dragón mordedor'), ('nwgs', 'Serpiente alada'),
    ('nnsu', 'Invocadora naga'), ('nhyc', 'Tortuga dragón'), ('nnrg', 'Guardia real naga')])
R_NAGA, R_PERU = 5, 6
COMUNES = ['nmcf', 'nlpr', 'ntrh', 'nmtw', 'nmsn', 'nlds', 'nmmu', 'nnsw', 'ntrg', 'ntrd']
ELITE = 1.6
JEFE_TAM = 858.
PERFIL_DISTANCIA = 300
Z = b'\0\0\0\0'
# objetos_v23l.py
VEL_MAX = 1100.
ARCO_MIN = 0.15
F_ELITE = 0.20 / 0.35
SIN_PROYECTIL = 'Abilities\\Weapons\\Mortar\\MortarMissile.mdl'
AREA = {'ua1f': (0, 60), 'ua1h': (0, 100), 'ua1q': (0, 140), 'uhd1': (2, 0.5), 'uqd1': (2, 0.25),
        'ua1p': (3, 'ground,enemy')}


def jefe_de(k):
    return 'nj0A' if k == 9 else f'nj0{k + 1}'


def sufijo(k):
    return 'A' if k == 9 else str(k + 1)


def barra(alto, esc, minimo):
    return max(minimo, round(alto * esc + 30 - 150))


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


def vacio(v):
    return v in (None, '', '-', '_')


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


def v23l(rid, alc_comun):
    """Artillería para los de distancia y daño de élite de objetos_v23l.py, sobre la fila rid."""
    t, i = filas[rid]
    base, _, mods = tables[t][i]
    d = {m[0].decode(): m for m in mods}
    arma = lee(d, 'ua1w') if 'ua1w' in d else 'normal'
    if arma in ('missile', 'instant') and alc_comun >= PERFIL_DISTANCIA:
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


# golpe: tamaño de selección y ranura de cada tipo naga (círculo de impacto con la colisión de su ranura, v23j).
datos = {'razas': {}, 'barras': {}, 'jefes': [], 'copias': [], 'golpe': {}}
imports = []

# --- raza 5: nagas (objetos_v23j.py) ---
raza, plural4, tipos = NAGAS
mascara = 0
r = R_NAGA
for k, (nat, nom) in enumerate(tipos):
    a, w, f = ui[nat], wp[nat], fu.get(nat, {})
    modelo = a['file'].split('\\')[-1]
    mdl = a['file'] + '.mdl'
    alto, ancho, largo = stand(MOD / f'{modelo}.mdx')
    tam = max(alto, ancho, largo)
    esc_nat = float(a['modelScale'])
    por_esc = float(a['scale']) / esc_nat
    tipo = w.get('weapTp1')
    rango = int(w['rangeN1']) if not vacio(w.get('rangeN1')) else 90
    distancia = not vacio(tipo) and tipo != 'normal'
    comun = {'umdl': mdl, 'uico': f['Art'], 'usnd': a['unitSound']}
    for mid, col, dd in (('ushu', a, 'unitShadow'), ('ushw', a, 'shadowW'), ('ushh', a, 'shadowH'),
                         ('ushx', a, 'shadowX'), ('ushy', a, 'shadowY'), ('ulpx', w, 'launchX'),
                         ('ulpy', w, 'launchY'), ('ulpz', w, 'launchZ'), ('uimz', w, 'impactZ'),
                         ('udp1', w, 'dmgpt1'), ('ubs1', w, 'backSw1'), ('ucs1', w, 'weapType1')):
        if not vacio(col.get(dd)):
            comun[mid] = col[dd]
    for mid in ('ulpz', 'uimz'):
        if mid in comun and float(comun[mid]) < 30:
            comun[mid] = 30.
    quitar = ()
    if distancia:
        comun['ua1w'] = 'instant' if tipo == 'instant' else 'missile'
        comun['ua1m'] = f['Missileart'].split(',')[0]
        comun['uma1'] = (f.get('Missilearc') or '0').split(',')[0]
        comun['ua1z'] = (f.get('Missilespeed') or '900').split(',')[0]
        if rango >= PERFIL_DISTANCIA:
            mascara |= 1 << k
    else:
        comun['ua1w'] = 'normal'
        quitar = ('ua1m', 'uma1', 'ua1z')
    grupo = [('c', COMUNES[k], f'zc{r}{k}', esc_nat, nom, 0),
             ('e', f'ne0{k}', f'ze{r}{k}', round(esc_nat * ELITE, 3), f'Élite: {nom}', 80)]
    if k >= 1:
        grupo.append(('j', jefe_de(k), f'zj{r}{k}', round(JEFE_TAM / tam, 2), f'Jefe: {nom}', 170))
    for clase, slot, rid, e, n, minimo in grupo:
        base, mods = mods_de(slot)
        sel = round(por_esc * e, 3)
        rel = e / esc_nat
        extra = round(36 * sel * (1 - 1 / rel)) if rel > 1 else 0
        cambios = dict(comun, unam=n, usca=e, ussc=sel, ua1r=rango + extra)
        acq = leer(mods, 'uacq', 'f', float(wp[base.decode()]['acquire']))
        if acq < rango + extra + 200:
            cambios['uacq'] = float(rango + extra + 200)
        nuevo(rid, base, mods, cambios, quitar)
        datos['barras'][rid] = barra(alto, e, minimo)
        datos['golpe'][rid] = [sel, slot]
    for rid in [g[2] for g in grupo]:
        v23l(rid, rango)
    datos['jefes'].append({'raza': r, 'k': k, 'modelo': modelo, 'nombre': f'{nom} de élite' if k == 0 else nom,
                           'icono': f['Art']})
datos['razas'][str(r)] = {'nombre': raza, 'plural4': plural4, 'mascara': mascara}

# --- raza 6: peruanos (las unidades de pattack) ---
r = R_PERU
# Perfil de distancia de la oleada peruana (DevWave_PerfilN de v23i: tipos 2, 4, 5 y 7).
mascara = (1 << 2) | (1 << 4) | (1 << 5) | (1 << 7)
for k in range(10):
    grupo = [(COMUNES[k], f'zc{r}{k}'), (f'ne0{k}', f'ze{r}{k}')] + ([(jefe_de(k), f'zj{r}{k}')] if k >= 1 else [])
    for slot, rid in grupo:
        base, mods = mods_de(slot)
        nuevo(rid, base, mods, {})
        datos['copias'].append([rid, slot])
        if rid[:2] == 'ze':
            v23l(rid, 0)
    if k >= 1:
        s = sufijo(k)
        for slot, rid in ((f'upj{s}', f'yp{r}{k}'), (f'hbk{s}', f'yk{r}{k}'), (f'hbj{s}', f'yi{r}{k}')):
            base, mods = mods_de(slot)
            nuevo(rid, base, mods, {})
nom0 = lee(mods_de('nmcf')[1], 'unam')
ico0 = lee(mods_de('nmcf')[1], 'uico')
datos['jefes'].append({'raza': r, 'k': 0, 'modelo': 'Ghoul', 'nombre': f'{nom0} de élite', 'icono': ico0})
datos['razas'][str(r)] = {'nombre': 'Peruanos', 'plural4': 'Los Negromancers', 'mascara': mascara}

# Presentación, barra e icono de los jefes hechos de nuevo: copias de upj2, hbk2 y hbj2 con su recurso.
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


def copia_b(slot, rid, cambios):
    assert rid not in bfilas, rid
    base, _, dmods = bfilas[slot]
    m = [(c, ty, cambios.get(c, v), rid.encode()) for c, ty, v, _ in dmods]
    btab[1].append((base, rid.encode(), m))
    bfilas[rid] = btab[1][-1]


for j in datos['jefes']:
    r, k = j['raza'], j['k']
    copia_b('DPN2', f'YN{r}{k}', {b'btxf': f'war3mapImported\\JefeNombreRaza{r}{k}.blp'.encode(),
                                   b'bnam': f'JefeNombreRaza{r}{k}'.encode()})
for k in range(1, 10):
    copia_b(f'DPN{sufijo(k)}', f'YN{R_PERU}{k}', {})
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
print(json.dumps({'nagas': 29 + 30, 'peruanos': 29 + 27 + 3, 'nombres': len(datos['jefes']) + 9,
                  'imports': len(imports), 'mascaras': {x: y['mascara'] for x, y in datos['razas'].items()}}))
