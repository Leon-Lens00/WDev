#!/usr/bin/env python3
"""v26n (27/11/2026): dinosaurios en las razas 3 (orcos, Selva Zandalari) y 4 (elfos de sangre, Templo Zandalari).

Leon: "en la zona jungla del mapa saldran los orcos, y en el templo los elfos sanguinarios, en la jungla tambien saldran
dino [...] asi que sera orcos con dinos y sanguinarios con dino, dupla [...] te dejo a recomendacion que unidades y dino
seran comunes elite o boss".
Cinco tipos de cada raza pasan a dinosaurio; los otros cinco siguen siendo orcos / elfos de sangre:
- Selva (3): 0 Velociraptor (élite y jefe de la tanda 1: Raptor negro), 3 Edafosaurio (antes Chamán), 5 Tricerátops
  (antes Incursor), 7 Suchomimus (antes Jinete de viento), 9 Tiranosaurio (antes Tauren; jefe final de la selva).
  Quedan Grunt (1), Arrancacabezas (2), Curandero (4), Espíritu caminante (6) y Kodo (8).
- Templo (4): 0 Raptor del templo (antes Alta elfa), 1 Paquicefalosaurio (antes Ingeniero), 3 Ceratosaurio (antes
  Teniente), 7 Alosaurio (antes Dragonhawk), 9 Espinosaurio (antes Fénix; jefe final del juego). Quedan Arquera (2),
  Deshacedor (4), Mago de sangre (5), Guardabosques (6) y Kael (8).
Las filas zc/ze/zj existentes se cambian en su sitio: vida, daño, armadura, velocidad, colisión, color de élite y mejora
del jefe siguen iguales (balance de siempre). Cambian aspecto y golpe: todos cuerpo a cuerpo (sin proyectil ni campos de
artillería), alcance 90 + lo que crece la selección (como objetos_v23g), sonido del lagarto del trueno.
Tamaños por los vértices del modelo en reposo (varias extensiones guardadas son de relleno): común con su escala,
élite ×1,6 hasta ELITE_TAM, jefe a JEFE_TAM, como siempre.
Modelos y texturas (modelos/dinos-v26n, SHA256SUMS): mapas classic Jurassic Park Digitaldragon, Dinosaur Survival y
Jurassic Park Survival Final (selva) y Carnivores 2 (templo); sin luces. Texturas que no trae el juego, con su ruta.
Uso: objetos_v26n.py DIR_SLK DIR_MODELOS IN_W3U OUT_W3U IN_IMP OUT_IMP DIR_RECURSOS
"""
from pathlib import Path
import json
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import parse, encode
from slk_v23c import leer_slk
import mdx_v23e as mx

SLK, MOD, W_IN, W_OUT, I_IN, I_OUT, REC = (Path(a) for a in sys.argv[1:8])
REC.mkdir(parents=True, exist_ok=True)
ELITE = 1.6
ELITE_TAM = 520.
JEFE_TAM = 858.
ALCANCE = 90
Z = b'\0\0\0\0'
QUITAR = ('ua1m', 'uma1', 'ua1z', 'umh1', 'ua1f', 'ua1h', 'ua1q', 'uhd1', 'uqd1', 'ua1p')
CHICO = 'ReplaceableTextures\\CommandButtons\\BTNThunderLizardSalamander.blp'
GRANDE = 'ReplaceableTextures\\CommandButtons\\BTNThunderLizard.blp'
# (raza, k): (modelo, nombre, escala del común, grande, nombre del jefe, élite distinta (modelo, nombre, escala) o None)
DINO = {
    (3, 0): ('Velociraptor', 'Velociraptor', 1.1, False, 'Raptor negro', ('RaptorBlack', 'Raptor negro', 0.8)),
    (3, 3): ('Edaphosaurus', 'Edafosaurio', 0.8, True, 'Lomo de Vela', None),
    (3, 5): ('Triceratops', 'Tricerátops', 0.8, True, 'Cuerno Roto', None),
    (3, 7): ('Suchomimus', 'Suchomimus', 1.6, True, 'Suchomimus del Río', None),
    (3, 9): ('Trex', 'Tiranosaurio', 2.0, True, 'Rey Tirano', None),
    (4, 0): ('CarnivoresVELO3', 'Raptor del templo', 0.8, False, 'Raptor del templo', None),
    (4, 1): ('CarnivoresPACHI1', 'Paquicefalosaurio', 0.9, False, 'Cabeza de Piedra', None),
    (4, 3): ('CarnivoresCERATO', 'Ceratosaurio', 0.75, True, 'Cuerno Sangriento', None),
    (4, 7): ('CarnivoresALLO3', 'Alosaurio', 1.2, True, 'Alosaurio Devorador', None),
    (4, 9): ('CarnivoresSPINO2', 'Espinosaurio', 1.1, True, 'Gran Espinosaurio', None),
}
# Texturas que no están en las MPQ del juego (comprobado con wc3ctl extract en war3/War3x/War3Patch): ruta del modelo.
TEXTURAS = ['units\\Velociraptor.blp', 'grad3.blp', 'gutz.blp', 'Textures\\Edaphosaurus.blp',
            'units\\Creeps\\Triceratops\\Triceratops.blp', 'Textures\\Suchomimus.blp', 'Textures\\Trex.blp',
            'CarnivoresVELO.blp', 'CarnivoresPachi.blp', 'CarnivoresCERATO.blp', 'CarnivoresALLO.blp',
            'CarnivoresSpino.blp']
RETRATOS = {'RaptorBlack'}
MASCARA = {3: 476, 4: 996}


def ruta(m):
    return f'war3mapImported\\Dino{m}'


def medida(m):
    """Alto, ancho, largo de los vértices en reposo de los geosets visibles."""
    b = (MOD / f'{m}.mdx').read_bytes()
    gs = mx.geosets(b)
    v = [p for g in mx.geosets_medibles(b) for p in gs[g][1]]
    assert v, m
    d = [max(p[i] for p in v) - min(p[i] for p in v) for i in range(3)]
    return d[2], d[1], d[0]


def barra(alto, esc, minimo):
    return max(minimo, round(alto * esc + 30 - 150))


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


def cambiar(rid, cambios):
    t, i = filas[rid]
    base, nid, mods = tables[t][i]
    d = {m[0].decode(): m for m in mods}
    viejo = {c: d[c] for c in d}
    for c in QUITAR:
        d.pop(c, None)
    for mid, v in cambios.items():
        k, b = valor(mid, v)
        if mid in viejo:
            assert viejo[mid][1] == k, (rid, mid, viejo[mid][1], k)
        d[mid] = (mid.encode(), k, b, Z)
    tables[t][i] = (base, nid, list(d.values()))
    return viejo


def leer(viejo, c):
    k, b = viejo[c][1], viejo[c][2]
    return struct.unpack('<i', b)[0] if k == 0 else struct.unpack('<f', b)[0]


datos = {'barras': {}, 'golpe': {}, 'jefes': [], 'mascaras': {}, 'filas': {}}
usados = set()
for (r, k), (m, nom, esc0, grande, jefe, elite) in DINO.items():
    grupo = [('c', f'zc{r}{k}', m, nom, esc0)]
    em, en, ee = elite or (m, nom, esc0)
    grupo.append(('e', f'ze{r}{k}', em, en, ee))
    if k >= 1:
        grupo.append(('j', f'zj{r}{k}', m, jefe, esc0))
    for clase, rid, mod, n, e0 in grupo:
        usados.add(mod)
        alto, ancho, largo = medida(mod)
        tam = max(alto, ancho, largo)
        if clase == 'c':
            e, nombre, minimo = e0, n, 0
        elif clase == 'e':
            e, nombre, minimo = round(min(e0 * ELITE, ELITE_TAM / tam), 3), f'Élite: {n}', 80
        else:
            e, nombre, minimo = round(JEFE_TAM / tam, 2), f'Jefe: {n}', 170
        sel = round(max(ancho, 0.6 * largo) * e / 72., 3)
        rel = e / e0
        extra = round(36 * sel * (1 - 1 / rel)) if rel > 1 else 0
        sombra = round(0.7 * max(ancho, largo) * e)
        cambios = {'umdl': ruta(mod) + '.mdl', 'uico': GRANDE if grande else CHICO, 'usnd': 'KotoBeastNoRider',
                   'ushu': 'Shadow', 'ushw': sombra, 'ushh': sombra, 'ushx': round(sombra * 0.42),
                   'ushy': round(sombra * 0.42), 'ulpx': 0., 'ulpy': 0., 'ulpz': max(30., round(alto * e * 0.6)),
                   'uimz': max(30., round(alto * e * 0.5)), 'udp1': 0.4, 'ubs1': 0.5,
                   'ucs1': 'WoodHeavyBash' if grande else 'WoodMediumBash', 'ua1w': 'normal', 'unam': nombre,
                   'usca': e, 'ussc': sel, 'ua1r': ALCANCE + extra}
        t, i = filas[rid]
        viejo = {mm[0].decode(): mm for mm in tables[t][i][2]}
        acq = leer(viejo, 'uacq') if 'uacq' in viejo else 0.
        if acq < ALCANCE + extra + 200:
            cambios['uacq'] = float(ALCANCE + extra + 200)
        cambiar(rid, cambios)
        datos['barras'][rid] = barra(alto, e, minimo)
        datos['golpe'][rid] = sel
        datos['filas'][rid] = {'modelo': mod, 'escala': e, 'seleccion': sel, 'alcance': ALCANCE + extra,
                               'medida': [round(alto), round(ancho), round(largo)]}
        if clase == 'j' or (clase == 'e' and k == 0):
            datos['jefes'].append({'raza': r, 'k': k, 'modelo': mod, 'icono': cambios['uico'], 'nombre': n})
# Runa de vida de la élite (v26n.py, Cur_Coger tipo 1): 'nbm0' (antes munición, cristal ámbar) pasa a runa roja,
# el mismo modelo que el pote de vida 'nbv0' (verde).
viejo = cambiar('nbm0', {'umdl': 'Objects\\InventoryItems\\runicobject\\runicobject.mdl', 'unam': 'Runa de vida',
                         'usca': 1.3, 'uclr': 255, 'uclg': 60, 'uclb': 90})
assert viejo['unam'][2] == b'Municion', viejo['unam']
for r, m0 in MASCARA.items():
    m = m0
    for (rr, k) in DINO:
        if rr == r:
            m &= ~(1 << k)
    datos['mascaras'][str(r)] = m
assert len(datos['jefes']) == 10, len(datos['jefes'])
assert len(datos['barras']) == 28, len(datos['barras'])
out = encode(version, tables)
assert encode(*parse(out)) == out
W_OUT.write_bytes(out)

# --- imports: modelos y texturas nuevos (al .imp); presentación de los jefes reemplazada (ya está en el .imp) ---
nuevos = [(ruta(m) + '.mdx', f'{m}.mdx') for m in sorted(usados)]
nuevos += [(ruta(m) + '_Portrait.mdx', f'{m}_Portrait.mdx') for m in sorted(RETRATOS & usados)]
nuevos += [(t, 'tex/' + t.replace('\\', '/')) for t in TEXTURAS]
for _, f in nuevos:
    assert (MOD / f).is_file(), f
imp = I_IN.read_bytes()
iv, n = struct.unpack_from('<II', imp, 0)
assert iv == 1
i, nombres = 8, []
for _ in range(n):
    j = imp.index(b'\0', i + 1)
    nombres.append(imp[i + 1:j].decode('utf-8'))
    i = j + 1
assert i == len(imp)
bajos = {x.casefold() for x in nombres}
for p, _ in nuevos:
    assert p.casefold() not in bajos, p
pres = []
for j in datos['jefes']:
    r, k = j['raza'], j['k']
    for p, f in ((f'war3mapImported\\PresRaza{r}{k}.mdx', f'PresRaza{r}{k}.mdx'),
                 (f'UI\\HealthBarsHorizontal\\HealthJefeRaza{r}{k}.mdx', f'HealthJefeRaza{r}{k}.mdx'),
                 (f'UI\\HealthBarsHorizontal\\JefeIconoRaza{r}{k}.mdx', f'JefeIconoRaza{r}{k}.mdx'),
                 (f'war3mapImported\\JefeNombreRaza{r}{k}.blp', f'JefeNombreRaza{r}{k}.blp')):
        assert p in nombres, p
        pres.append((p, f))
extra = b''.join(bytes([13]) + p.encode() + b'\0' for p, _ in nuevos)
I_OUT.write_bytes(struct.pack('<II', 1, n + len(nuevos)) + imp[8:] + extra)
(REC / 'nuevos.tsv').write_text(''.join(f'{p}\t{f}\n' for p, f in nuevos))
(REC / 'pres.tsv').write_text(''.join(f'{p}\t{f}\n' for p, f in pres))
(REC / 'jefes.json').write_text(json.dumps({'jefes': datos['jefes']}, indent=1, ensure_ascii=False))
(REC / 'razas.json').write_text(json.dumps(datos, indent=1, ensure_ascii=False))
print(json.dumps({'filas': len(datos['barras']), 'nuevos': len(nuevos), 'pres': len(pres),
                  'mascaras': datos['mascaras']}, ensure_ascii=False))
for rid, f in datos['filas'].items():
    print(rid, f)
