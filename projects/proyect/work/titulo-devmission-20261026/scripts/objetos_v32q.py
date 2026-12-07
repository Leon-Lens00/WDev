#!/usr/bin/env python3
"""v32q (06/12/2026): la raza 3 (antes orcos y dinosaurios de la Selva Zandalari, escenario 7) pasa a criaturas de los
Baldíos para la Arena de Grom (grom_pegar.py). Mismo método que objetos_v32o.py (raza 1 marina).

Leon: "Que recomiendas y dónde iría, talvez podrían salir centauros o algo similares por su zona original"; lista
propuesta y aceptada ("Agregalas"): 0 Bestia plumífera, 1 Centauro corredor, 2 Centauro arquera, 3 Bestia Razormane,
4 Curandero Razormane, 5 Pícara harpía (vuela), 6 Centauro empalador, 7 Centauro hechicero, 8 Lagarto de trueno,
9 Centauro khan. Jefes 1 2 / 4 6 / 8 9 (Jefe_Cod de la raza 3 pasa a 124689 en v32q.py).

Las 30 filas zc3k/ze3k/zj3k se cambian en su sitio conservando el balance (vida, daño, armadura, velocidad,
habilidades, tinte de élite, mejora del jefe); aspecto y ataque del nativo como en v32o. Diferencias con v32o:
- Movimiento a pie ('foot'): las bases de estas filas (nlpr, nlds...) son anfibias y la arena no tiene agua.
- Tinte del nativo en las filas común y jefe (élite conserva el suyo): arquera, empalador, hechicero, curandero y
  harpía comparten modelo con otro tipo o lo llevan teñido en el juego.
- La harpía (5) vuela por altura (Vol_Altura) con la altura nativa (240) por el aumento de escala, tope 450.
- Distancia según el nativo: tipos 0, 2, 5, 6, 7 y 8 (máscara 485).
- Iconos de barra JefeIconoRaza3k.mdx: se escriben los 10 (los que ya existían se reemplazan) y yi3k apunta a cada uno.
Uso: objetos_v32q.py DIR_SLK DIR_MODELOS IN_W3U OUT_W3U DIR_ICONO(JefeIcono2.mdx) IN_IMP OUT_IMP SALIDA_DIR
"""
from pathlib import Path
import json
import re
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import parse, encode
from slk_v23c import leer_slk, leer_func
from medir_mdx_v23c import stand

SLK, MOD, W_IN, W_OUT, ICO, I_IN, I_OUT, OUT = (Path(a) for a in sys.argv[1:9])
OUT.mkdir(parents=True, exist_ok=True)
R = 3
LISTA = [
    ('nqb1', 'Bestia plumífera'),
    ('ncen', 'Centauro corredor'),
    ('ncea', 'Centauro arquera'),
    ('nrzb', 'Bestia Razormane'),
    ('nrzm', 'Curandero Razormane'),
    ('nhrr', 'Pícara harpía'),
    ('ncim', 'Centauro empalador'),
    ('ncks', 'Centauro hechicero'),
    ('nthl', 'Lagarto de trueno'),
    ('ncnk', 'Centauro khan'),
]
MASCARA = 485
VUELA = {5: 240}          # altura nativa de la harpía (UnitData moveHeight)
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

datos = {'barras': {}, 'golpe': {}, 'escalas': {}, 'vuelo': {}, 'jefes': [], 'mascara': 0}
for k, (nat, nom) in enumerate(LISTA):
    comun, modelo, rango, dist, esc_nat, sel_nat = aspecto(nat)
    assert dist == bool(MASCARA >> k & 1), (k, nat, dist)
    if dist:
        datos['mascara'] |= 1 << k
    alto, ancho, largo = stand(MOD / f'{modelo}.mdx')
    tam = max(alto, ancho, largo)
    for clase in 'cej':
        rid = f'z{clase}{R}{k}'
        t, i = filas[rid]
        base, _, mods = tables[t][i]
        d = {m[0].decode(): m for m in mods}
        if clase == 'c':
            e, n, minimo = esc_nat, nom, 0
        elif clase == 'e':
            e, n, minimo = round(min(esc_nat * ELITE, ELITE_TAM / tam), 3), f'Élite: {nom}', 80
        else:
            e, n, minimo = round(JEFE_TAM / tam, 2), f'Jefe: {nom}', 170
        sel = round(sel_nat / esc_nat * e, 3)
        rel = e / esc_nat
        extra = round(36 * sel * (1 - 1 / rel)) if rel > 1 else 0
        for c, v in comun.items():
            if c == '_tinte':
                if clase != 'e':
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
        pon(d, 'ua1r', rango + extra)
        pon(d, 'umvt', 'foot')
        acq = lee(d, 'uacq') if 'uacq' in d else float(wp[base.decode()]['acquire'])
        if acq < rango + extra + 200:
            pon(d, 'uacq', float(rango + extra + 200))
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
        if k in VUELA:
            datos['vuelo'][rid] = min(450, round(VUELA[k] * min(1.5, e / esc_nat)))
    datos['jefes'].append({'raza': R, 'k': k, 'modelo': modelo, 'icono': comun['uico'],
                           'nombre': f'{nom} de élite' if k == 0 else nom})

# Icono de la barra del jefe: yi1k con su propio JefeIconoRaza1k.mdx.
plantilla = (ICO / 'JefeIcono2.mdx').read_bytes()
viejos = re.findall(rb'ReplaceableTextures\\CommandButtons\\BTN[^\0]*\.blp', plantilla)
assert len(viejos) == 1, viejos
p0 = plantilla.index(viejos[0])
assert plantilla[p0 + len(viejos[0]):p0 + 260] == bytes(260 - len(viejos[0]))
nuevos_imp = []
for j in datos['jefes']:
    k = j['k']
    nombre = f'UI\\HealthBarsHorizontal\\JefeIconoRaza{R}{k}.mdx'
    ico = j['icono'].encode()
    assert ico.lower().startswith(b'replaceabletextures\\commandbuttons\\btn') and len(ico) < 260, ico
    (OUT / f'JefeIconoRaza{R}{k}.mdx').write_bytes(plantilla[:p0] + ico.ljust(260, b'\0') + plantilla[p0 + 260:])
    t, i = filas[f'yi{R}{k}']
    base, rid, mods = tables[t][i]
    d = {m[0].decode(): m for m in mods}
    viejo = lee(d, 'umdl')
    assert viejo.startswith('UI\\HealthBarsHorizontal\\JefeIcono'), (k, viejo)
    if viejo != nombre:
        pon(d, 'umdl', nombre)
    nuevos_imp.append(nombre)
    tables[t][i] = (base, rid, list(d.values()))

out = encode(version, tables)
assert encode(*parse(out)) == out
for tab in parse(out)[1]:
    for _b, _r, mods in tab:
        for m in mods:
            assert m[1] != 3 or b'\0' not in m[2], (_r, m[0])
W_OUT.write_bytes(out)

imp = I_IN.read_bytes()
iv, n = struct.unpack_from('<II', imp, 0)
assert iv == 1
i, nombres = 8, []
for _ in range(n):
    j = imp.index(b'\0', i + 1)
    nombres.append(imp[i + 1:j].decode('utf-8'))
    i = j + 1
assert i == len(imp)
nuevos_imp = [p for p in nuevos_imp if p not in nombres]
extra = b''.join(bytes([13]) + p.encode() + b'\0' for p in nuevos_imp)
I_OUT.write_bytes(struct.pack('<II', 1, n + len(nuevos_imp)) + imp[8:] + extra)
datos['imports_nuevos'] = nuevos_imp
(OUT / 'razas.json').write_text(json.dumps(datos, indent=1, ensure_ascii=False))
print(json.dumps({'filas': 30, 'mascara': datos['mascara'], 'vuelo': datos['vuelo'], 'imports': nuevos_imp},
                 ensure_ascii=False))
