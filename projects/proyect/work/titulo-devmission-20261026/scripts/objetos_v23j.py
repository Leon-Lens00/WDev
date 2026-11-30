#!/usr/bin/env python3
"""v23j (24/11/2026): enemigos por raza. Una raza para toda la partida; por ronda un tipo de esa raza con común, élite y
jefe gigante (rondas 2-10), como los de pattack.

Leon: "Prepara grupos wave de unidades ... nuestro grupo de wave será nivel de razas, así que crearemos wave humanos,
elfos de la noche, muertos, orcos, elfos sanguinarios" y "Es una ronda completa por raza, 10 waves con las unidades de
los humanos por ejemplo"; jefe "Del juego, jefe = unidad grande"; las listas "se ven bien"; tras v23i: "sale bien,
continua con las razas". Elfos sanguinarios: 1.27b sólo trae seis unidades con su aspecto; se completan con la alta elfa
y los modelos de héroe (Mago de sangre, Guardabosques, Kael) sin brillo de héroe, como Matias.

Cada objeto nuevo es una copia del de pattack de su ronda (misma unidad base y mismos campos: vida, daño, armadura,
velocidad, colisión, mejora de vida del jefe, color de élite), así el balance no cambia. Del tipo de la raza se toman:
modelo, escala natural, selección en la misma proporción, nombre, icono, sonidos, sombra, puntos de disparo e impacto,
golpe (cuerpo a cuerpo o distancia, alcance, proyectil, momento del golpe). Las unidades voladoras van por tierra como
el resto (misma IA y mismos impactos de las balas del héroe). Alcance: + lo que crece la selección al escalar
(objetos_v23g). Élites × 1,6 de la común; jefes del mismo tamaño (858, enemigos_v23e).

Ids (contiguos por raza r = 0..4 y tipo k = 0..9): comunes 'zc' r k, élites 'ze' r k, jefes 'zj' r k (k 1..9);
presentación del jefe 'yp' r k, barra 'yk' r k, icono 'yi' r k (copias de upj2, hbk2, hbj2); nombre 'YN' r k (w3b,
copia de DPN2).

Uso: objetos_v23j.py DIR_SLK DIR_MODELOS IN_W3U OUT_W3U IN_W3B OUT_W3B IN_IMP OUT_IMP DIR_RECURSOS
  DIR_MODELOS: modelos/razas-v23j (del juego, SHA256SUMS). DIR_RECURSOS: modelos sin brillo y razas.json para
  jefe_pres_v23j.py y v23j.py.
"""
from pathlib import Path
import json
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import parse, encode
from slk_v23c import leer_slk, leer_func
from medir_mdx_v23c import stand
import mdx_v23e as mx

SLK, MOD, W_IN, W_OUT, B_IN, B_OUT, I_IN, I_OUT, REC = (Path(a) for a in sys.argv[1:10])
REC.mkdir(parents=True, exist_ok=True)

# Por raza: (nombre de la raza, plural del tipo 4 para la mutación 15, [(unidad del juego, nombre)] por ronda).
RAZAS = [
    ('Humanos', 'Las Hechiceras', [
        ('hpea', 'Campesino'), ('hfoo', 'Soldado raso'), ('hrif', 'Fusilero'), ('hmpr', 'Sacerdote'),
        ('hsor', 'Hechicera'), ('hmtm', 'Equipo de mortero'), ('hspt', 'Deshacedor de hechizos'),
        ('hkni', 'Caballero'), ('hgry', 'Jinete de grifo'), ('hmtt', 'Motor de asedio')]),
    ('Elfos de la noche', 'Los Druidas', [
        ('earc', 'Arquera'), ('esen', 'Cazadora'), ('edry', 'Dríade'), ('edoc', 'Druida de la Zarpa'),
        ('edot', 'Druida de la Garra'), ('efdr', 'Dragón feérico'), ('ehpr', 'Jinete de hipogrifo'),
        ('ebal', 'Arrojador de gujas'), ('echm', 'Quimera'), ('emtg', 'Gigante de la montaña')]),
    ('No-muertos', 'Las Banshees', [
        ('uaco', 'Acólito'), ('ugho', 'Necrófago'), ('ucry', 'Demonio de la cripta'), ('unec', 'Nigromante'),
        ('uban', 'Banshee'), ('ugar', 'Gárgola'), ('umtw', 'Carro de despojos'), ('uobs', 'Estatua de obsidiana'),
        ('uabo', 'Abominación'), ('ufro', 'Wyrm de escarcha')]),
    ('Orcos', 'Los Curanderos', [
        ('opeo', 'Peón'), ('ogru', 'Grunt'), ('ohun', 'Arrancacabezas'), ('oshm', 'Chamán'), ('odoc', 'Curandero'),
        ('orai', 'Incursor'), ('ospw', 'Espíritu caminante'), ('owyv', 'Jinete de viento'), ('okod', 'Kodo'),
        ('otau', 'Tauren')]),
    ('Elfos sanguinarios', 'Los Deshacedores', [
        ('nhef', 'Alta elfa'), ('nbee', 'Ingeniero'), ('nhea', 'Arquera alta elfa'), ('nbel', 'Teniente'),
        ('hspt', 'Deshacedor de hechizos'), ('Hblm', 'Mago de sangre'), ('Hvwd', 'Guardabosques'),
        ('hdhw', 'Jinete de dragonhawk'), ('Hkal', "Kael'thas"), ('hphx', 'Fénix')]),
]
# Modelos de héroe: copia sin el brillo (mdx_v23e.sin_brillo) en war3mapImported, con su retrato junto al modelo.
SIN_BRILLO = {'HeroBloodElf', 'Kael', 'SylvanusWindrunner'}
COMUNES = ['nmcf', 'nlpr', 'ntrh', 'nmtw', 'nmsn', 'nlds', 'nmmu', 'nnsw', 'ntrg', 'ntrd']
ELITE = 1.6
JEFE_TAM = 858.
PERFIL_DISTANCIA = 300      # alcance desde el que la IA los trata como de distancia
Z = b'\0\0\0\0'


def jefe_de(k):
    return 'nj0A' if k == 9 else f'nj0{k + 1}'


def barra(alto, esc, minimo):
    """Altura extra de la barra (Barras_HT, sobre 150), por encima del modelo; como enemigos_v23e."""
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


def sin_brillo(b):
    """Los geosets del brillo de héroe (textura reemplazable 2) con todos sus vértices en el origen: triángulos
    degenerados, invisibles con cualquier material. mdx_v23e.sin_brillo pone su alfa a 0, pero los retratos y uno de
    los geosets de Sylvanus no tienen animación de geoset (GEOA)."""
    b = bytearray(b)
    br = mx.brillos(b)
    assert br
    o, n = mx.chunk(b, b'GEOS')
    q, g = o, 0
    while q < o + n:
        tam = struct.unpack_from('<I', b, q)[0]
        assert b[q + 4:q + 8] == b'VRTX'
        if g in br:
            k = struct.unpack_from('<I', b, q + 8)[0]
            b[q + 12:q + 12 + 12 * k] = bytes(12 * k)
        q += tam
        g += 1
    assert mx.brillos(b) == br and all(all(v == (0., 0., 0.) for v in mx.geosets(b)[g][1]) for g in br)
    return bytes(b)


# --- modelos sin brillo y sus retratos ---
imports = []
for nom in sorted(SIN_BRILLO):
    for suf in ('', '_Portrait'):
        b = sin_brillo((MOD / f'{nom}{suf}.mdx').read_bytes())
        (REC / f'{nom}{suf}.mdx').write_bytes(b)
        imports.append((f'war3mapImported\\{nom}{suf}.mdx', f'{nom}{suf}.mdx'))

# --- unidades ---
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


datos = {'razas': [], 'objetos': {}, 'jefes': []}
for r, (raza, plural4, tipos) in enumerate(RAZAS):
    assert len(tipos) == 10
    mascara = 0
    for k, (nat, nom) in enumerate(tipos):
        a, w, f = ui[nat], wp[nat], fu.get(nat, {})
        modelo = a['file'].split('\\')[-1]
        mdl = f'war3mapImported\\{modelo}.mdl' if modelo in SIN_BRILLO else a['file'] + '.mdl'
        alto, ancho, largo = stand((REC if modelo in SIN_BRILLO else MOD) / f'{modelo}.mdx')
        tam = max(alto, ancho, largo)
        esc_nat = float(a['modelScale'])
        por_esc = float(a['scale']) / esc_nat
        tipo = w.get('weapTp1')
        rango = int(w['rangeN1']) if not vacio(w.get('rangeN1')) else 90
        distancia = not vacio(tipo) and tipo != 'normal'
        comun = {'umdl': mdl, 'uico': f['Art'], 'usnd': a['unitSound']}
        for mid, col, d in (('ushu', a, 'unitShadow'), ('ushw', a, 'shadowW'), ('ushh', a, 'shadowH'),
                            ('ushx', a, 'shadowX'), ('ushy', a, 'shadowY'), ('ulpx', w, 'launchX'),
                            ('ulpy', w, 'launchY'), ('ulpz', w, 'launchZ'), ('uimz', w, 'impactZ'),
                            ('udp1', w, 'dmgpt1'), ('ubs1', w, 'backSw1'), ('ucs1', w, 'weapType1')):
            if not vacio(col.get(d)):
                comun[mid] = col[d]
        # Por tierra: los puntos de disparo e impacto de los voladores (pensados a 240 de altura) no bajan de 30.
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
            datos['objetos'][rid] = {'slot': slot, 'clase': clase, 'raza': r, 'k': k, 'nombre': n,
                                     'usca': e, 'ussc': sel, 'barra': barra(alto, e, minimo),
                                     'alcance': rango + extra, 'distancia': distancia}
        if k >= 1:
            datos['jefes'].append({'raza': r, 'k': k, 'modelo': modelo, 'nombre': nom,
                                   'icono': f['Art']})
    datos['razas'].append({'nombre': raza, 'plural4': plural4, 'mascara': mascara})

# Presentación, barra e icono del jefe: copias de upj2, hbk2 y hbj2 con su recurso.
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
W_OUT.write_bytes(out)

# --- nombres del jefe (w3b): copias de DPN2 ---
bsrc = B_IN.read_bytes()
bver, btab = parse(bsrc)
assert encode(bver, btab) == bsrc
bfilas = {(r[1] if r[1].strip(b'\0') else r[0]).decode(): r for t in btab for r in t}
base, _, dmods = bfilas['DPN2']
for j in datos['jefes']:
    rid = f'YN{j["raza"]}{j["k"]}'
    assert rid not in bfilas
    m = []
    for c, ty, v, _ in dmods:
        if c == b'btxf':
            v = f'war3mapImported\\JefeNombreRaza{j["raza"]}{j["k"]}.blp'.encode()
        elif c == b'bnam':
            v = f'JefeNombreRaza{j["raza"]}{j["k"]}'.encode()
        m.append((c, ty, v, rid.encode()))
    btab[1].append((base, rid.encode(), m))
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
(REC / 'razas.json').write_text(json.dumps(datos, indent=1, ensure_ascii=False))
print(json.dumps({'unidades': len(datos['objetos']) + 3 * len(datos['jefes']), 'nombres': len(datos['jefes']),
                  'imports': len(imports), 'mascaras': [x['mascara'] for x in datos['razas']]}))
