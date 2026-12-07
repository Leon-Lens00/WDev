#!/usr/bin/env python3
"""v32v (06/12/2026): razas de los escenarios nuevos del viaje y variantes por tipo (Leon: «completa todo ello»; listas
aceptadas en el plan v30h, «Variantes de comunes y élites por raza», y en devmission-viaje-v32u.md).

Razas (id del tercer carácter del rawcode: 0-9 y, desde la 10, A B C, porque ':' ';' '<' no son seguros):
- 9 Overcraft (neutrales del bosque), 10 'A' Bosque del Anciano (elfos de la noche), 11 'B' Santuario Pandaren tramo 1
  (Panda Wars), 12 'C' Santuario Pandaren tramos 2-3 (Sanctuary: no-muertos, demonios y draeneis).
- 4 Altar de Terrallende: fuera los dinosaurios (tipos 0 1 3 7 9 pasan a demonios fel, naga e infernal; los tipos 2 4 5
  6 8 se quedan como están) y Illidan como jefe del tipo 9.
Filas nuevas: copia de las de la raza 3 (balance por tipo k: vida, daño, armadura, velocidad, habilidades, tinte de
élite, mejora del jefe) con aspecto y ataque del nativo, como objetos_v32q.py. Raza 4: en su sitio.
Variantes: 'zv' r k (común) y 'zw' r k (élite), copia de la fila base con el aspecto de otro nativo del mismo papel. Si
el nativo de una variante, élite o jefe no tiene el papel del tipo (cuerpo a cuerpo o distancia), conserva el ataque de
la fila base y sólo cambia el aspecto: la máscara de distancia de la raza vale para todas sus filas.
Iconos de barra JefeIconoRaza<r><k>.mdx (plantilla JefeIcono2.mdx) para las razas nuevas y la 4.
Uso: objetos_v32v.py DIR_SLK DIR_MODELOS IN_W3U OUT_W3U DIR_ICONO IN_IMP OUT_IMP SALIDA_DIR
     objetos_v32v.py DIR_SLK modelos     (lista de modelos nativos que hacen falta)
"""
from pathlib import Path
import json
import re
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from slk_v23c import leer_slk, leer_func

NOMBRES = {
    'nspg': 'Araña del bosque', 'nspb': 'Araña negra', 'nsty': 'Sátiro', 'nwld': 'Lobo monstruoso',
    'nsth': 'Sátiro pregonero del infierno', 'nfrs': 'Chamán furbolg', 'nfre': 'Chamán anciano furbolg',
    'nfrl': 'Furbolg', 'nfrb': 'Furbolg rastreador', 'nfrg': 'Paladín furbolg', 'nsat': 'Sátiro embaucador',
    'nsts': 'Sátiro bailasombras', 'nenp': 'Treant venenoso', 'nenc': 'Treant putrefacto', 'nepl': 'Treant plagado',
    'nowe': 'Salvaje enfurecido', 'nowb': 'Salvaje', 'nowk': 'Salvaje berserk', 'nstl': 'Sátiro ladrón de almas',
    'nsgt': 'Araña gigante', 'ngdk': 'Draco verde', 'ngrw': 'Cría de dragón verde', 'ngrd': 'Dragón verde',
    'nfra': 'Guerrero furbolg Ursa', 'nsqt': 'Sasquatch', 'nsqa': 'Sasquatch anciano',
    'efon': 'Treant', 'edoc': 'Druida de la Zarpa', 'earc': 'Arquera', 'nssn': 'Asesina', 'eshd': 'Shandris',
    'edry': 'Dríade', 'even': 'Espíritu de venganza', 'edot': 'Druida de la Garra', 'ehip': 'Hipogrifo',
    'ehpr': 'Jinete de hipogrifo', 'efdr': 'Dragón faérico', 'emtg': 'Gigante de la montaña', 'ebal': 'Balista',
    'echm': 'Quimera', 'nthr': 'Dragón de Tharifas',
    'nwlt': 'Lobo maderero', 'njg1': 'Acechador de la jungla', 'nssp': 'Araña escupidora', 'nahy': 'Hidra antigua',
    'ntrs': 'Tortuga marina', 'nltl': 'Lagarto de trueno', 'npn3': 'Pandaren de tierra',
    'npn2': 'Pandaren de tormenta', 'nhyd': 'Hidra', 'npn1': 'Pandaren de fuego', 'nlds': 'Vidente makrura',
    'Npbm': 'Maestro cervecero', 'njga': 'Acechador anciano', 'njgb': 'Acechador enfurecido',
    'nbzw': 'Cría de dragón de bronce', 'nbzk': 'Draco de bronce', 'nbzd': 'Dragón de bronce',
    'ntrt': 'Tortuga marina gigante', 'ntrd': 'Tortuga dragón',
    'uske': 'Guerrero esquelético', 'nsko': 'Orco esqueleto', 'nzom': 'Zombi', 'nska': 'Esqueleto arquero',
    'uskm': 'Mago esquelético', 'Ulic': 'Lich', 'ndrw': 'Vigilante draeniano', 'ndrp': 'Protector draeniano',
    'Naka': 'Akama', 'ndrm': 'Discípulo draeniano', 'ners': 'Hechicero eredar', 'Usyl': 'Sylvanas oscura',
    'ugar': 'Gárgola', 'uban': 'Banshee', 'uktg': "Espectro de Kel'Thuzad", 'nfgu': 'Guardia vil',
    'uabo': 'Abominación', 'Udea': 'Caballero de la Muerte', 'ucry': 'Demonio de la cripta',
    'umtw': 'Carro de despojos', 'ninf': 'Infernal', 'nina': 'Infernal gigante', 'Npld': 'Señor del foso',
    'npfl': 'Bestia vil', 'ncpn': 'Peón orco vil', 'nfel': 'Acechador vil', 'nchg': 'Grunt orco vil',
    'nchw': 'Brujo orco vil', 'nmyr': 'Mirmidón naga', 'nfgb': 'Demonio sanguinario', 'ndqt': 'Tentadora maléfica',
    'nbel': 'Teniente elfo de sangre', 'nvdg': 'Gran viajero del vacío', 'nnsw': 'Sirena naga',
    'nchr': 'Incursor orco vil', 'npfm': 'Devastador vil', 'nerw': 'Brujo eredar', 'nnrg': 'Guardia real naga',
    'Eevi': 'Illidan',
}
# Modelos importados (unidades-v32v): ruta en el mapa, nativo de referencia (icono, sonido, ataque) y nombre.
IMPORTADOS = {
    'ShodoPan': ('war3mapImported\\ShodoPan.mdx', 'npn1', 'Shodo Pan'),
    'Hydra Silver': ('war3mapImported\\Hydra Silver.mdx', 'nhyd', 'Hidra de plata'),
    'Furbolg Bone Elder': ('war3mapImported\\Furbolg Bone Elder.mdx', 'nfra', 'Anciano furbolg de hueso'),
}
# Brasileños de la Ciudad (brasil_v32v.py): versiones del mismo modelo Fetish, como en «Attack of the Brazilians»
# (escala y ataque del original). ataque: None = cuerpo a cuerpo; (misil, alcance) = distancia.
FETISH = dict(umdl='war3mapImported\\Fetish.mdx', modelo='Fetish', uico='ReplaceableTextures\\CommandButtons\\BTNFetish.blp',
              usnd='ClockwerkGoblin')
WD = 'Abilities\\Weapons\\WitchDoctorMissile\\WitchDoctorMissile.mdl'
BRASIL = {
    'bra0': dict(FETISH, esc=0.75, nom='Brasileño chico', ataque=None),
    'bra1': dict(FETISH, esc=1.0, nom='Brasileño', ataque=None),
    'bra2': dict(FETISH, esc=0.9, nom='Brasileño tirador',
                 ataque=('Abilities\\Weapons\\BloodElfSpellThiefMISSILE\\BloodElfSpellThiefMISSILE.mdl', 450)),
    'bra3': dict(FETISH, esc=2.0, nom='Brasileño grande', ataque=None),
    'bra4': dict(FETISH, esc=0.9, nom='Brujo brasileño', ataque=(WD, 450)),
    'bra5': dict(FETISH, esc=3.0, nom='Francotirador brasileño', ataque=(WD, 1000)),
    'bra6': dict(FETISH, esc=1.0, nom='Brasileño zombi', ataque=None),
    'bra7': dict(umdl='war3mapImported\\TrollShaman.mdx', modelo='TrollShaman',
                 uico='ReplaceableTextures\\CommandButtons\\BTNTrollPredator.blp', usnd='IceTrollShadowPriest',
                 esc=1.0, nom='Renegado brasileño', ataque=(WD, 500)),
    'bra8': dict(FETISH, esc=3.0, nom='Brasileño gigante', ataque=None),
    'bra9': dict(FETISH, esc=5.0, nom='Brasileño colosal', ataque=None),
    'negro': dict(FETISH, umdl='war3mapImported\\FetishNegro.mdx', modelo='FetishNegro', esc=1.0, nom='Negro Cabeza',
                  ataque=None),
    'brazil': dict(FETISH, esc=1.0, nom='Brazilian', ataque=None),
}
# Por raza: fuente de las filas (3 = copia de la raza 3; None = en su sitio), Jefe_Cod, plural del tipo 4 y, por
# tipo k: (común, variante, élite, jefe). None: el común (o ninguna variante). '=': la fila actual sin tocar.
RAZAS = {
    9: dict(nombre='Overcraft', fuente=3, jefes=124689, plural='Los sátiros embaucadores', tipos=[
        ('nspg', 'nspb', None, None), ('nsty', 'nwld', 'nsth', None), ('nfrs', 'nfre', None, None),
        ('nfrl', 'nfrb', 'nfrg', None), ('nsat', 'nsts', None, None), ('nenp', 'nenc', 'nepl', None),
        ('nowe', 'nowb', 'nowk', None), ('nstl', 'nsgt', None, None), ('ngdk', 'ngrw', None, 'ngrd'),
        ('nfra', 'nsqt', 'nsqa', None)]),
    10: dict(nombre='Bosque del Anciano', fuente=3, jefes=123769, plural='Los druidas de la Garra', tipos=[
        ('efon', None, None, None), ('edoc', None, None, None), ('earc', 'nssn', None, 'eshd'),
        ('edry', 'even', None, None), ('edot', None, None, None), ('ehip', None, None, None),
        ('ehpr', 'efdr', None, None), ('emtg', None, None, None), ('ebal', None, None, None),
        ('echm', 'nthr', None, None)]),
    11: dict(nombre='Panda Wars', fuente=3, jefes=245689, plural='Los pandaren de tierra', tipos=[
        ('nfrl', 'nwlt', 'nfrg', None), ('nfrb', 'njg1', 'Furbolg Bone Elder', None), ('nfrs', 'nssp', None, 'nahy'),
        ('ntrs', 'nltl', None, None), ('npn3', 'nowb', 'nowk', None), ('npn2', 'nhyd', 'Hydra Silver', None),
        ('npn1', 'nlds', 'ShodoPan', 'Npbm'), ('njga', 'nowe', 'njgb', None), ('nbzw', 'nbzk', None, 'nbzd'),
        ('ntrt', 'nwld', None, 'ntrd')]),
    12: dict(nombre='Sanctuary', fuente=3, jefes=274689, plural='Los discípulos draenianos', tipos=[
        ('uske', 'nsko', None, None), ('nzom', None, None, None), ('nska', 'uskm', None, 'Ulic'),
        ('ndrw', 'ndrp', 'Naka', None), ('ndrm', 'ners', None, 'Usyl'), ('ugar', None, None, None),
        ('uban', None, None, 'uktg'), ('nfgu', 'uabo', None, 'Udea'), ('ucry', 'umtw', None, None),
        ('ninf', 'nina', None, 'Npld')]),
    4: dict(nombre='Altar de Terrallende', fuente=None, jefes=215389, plural=None, tipos=[
        ('npfl', 'ncpn', 'nfel', None), ('nchg', 'nfgu', None, None), ('=', 'nchw', None, None),
        ('nmyr', 'nfgb', 'ndqt', None), ('=', 'nbel', None, None), ('=', 'ners', 'nvdg', None),
        ('=', 'nnsw', None, None), ('nchr', 'npfm', None, None), ('=', 'nerw', None, None),
        ('ninf', 'nnrg', None, 'Eevi')]),
    6: dict(nombre='Ciudad', fuente=None, jefes=153789, plural=None, tipos=[
        ('=', f'bra{k}', None, {8: 'negro', 9: 'brazil'}.get(k)) for k in range(10)]),
}
MASCARAS = {9: 276, 10: 860, 11: 804, 12: 340, 4: 356, 6: 180}
ELITE = 1.6
ELITE_TAM = 520.
JEFE_TAM = 858.
PERFIL_DISTANCIA = 300
VEL_MAX = 1100.
ARCO_MIN = 0.15
SIN_PROYECTIL = 'Abilities\\Weapons\\Mortar\\MortarMissile.mdl'
AREA = {'ua1f': (0, 60), 'ua1h': (0, 100), 'ua1q': (0, 140), 'uhd1': (2, 0.5), 'uqd1': (2, 0.25),
        'ua1p': (3, 'ground,enemy')}
ATAQUE = ('ua1w', 'ua1m', 'uma1', 'ua1z', 'umh1', 'ua1r', 'uacq', 'ulpx', 'ulpy', 'ulpz', 'uimz', 'udp1', 'ubs1',
          'ucs1') + tuple(AREA)
QUITA_CUERPO = ('ua1m', 'uma1', 'ua1z', 'umh1') + tuple(AREA)
TINTE = ('uclr', 'uclg', 'uclb')
Z = b'\0\0\0\0'


def letra(r):
    return str(r) if r < 10 else chr(ord('A') + r - 10)


SLK = Path(sys.argv[1])
ui = leer_slk(SLK / 'unitUI.slk')
wp = leer_slk(SLK / 'UnitWeapons.slk')
ud = leer_slk(SLK / 'UnitData.slk')
fu = leer_func(SLK)


def nativos():
    s = set()
    for R, rz in RAZAS.items():
        for t in rz['tipos']:
            for n in t:
                if n and n != '=' and n not in IMPORTADOS and n not in BRASIL:
                    s.add(n)
    return s


if sys.argv[2] == 'modelos':
    for n in sorted({ui[n]['file'] + '.mdx' for n in nativos()} | {ui[IMPORTADOS[k][1]]['file'] + '.mdx'
                                                                   for k in IMPORTADOS}):
        print(n)
    sys.exit(0)

from w3b_titulo import parse, encode
from medir_mdx_v23c import stand

MOD, W_IN, W_OUT, ICO, I_IN, I_OUT, OUT = (Path(a) for a in sys.argv[2:9])
OUT.mkdir(parents=True, exist_ok=True)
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


def aspecto(clave):
    """Aspecto y ataque de un nativo o de un importado (con el ataque de su nativo de referencia)."""
    if clave in BRASIL:
        b = BRASIL[clave]
        c = {'umdl': b['umdl'], 'uico': b['uico'], 'usnd': b['usnd']}
        if b['ataque']:
            c.update(ua1w='missile', ua1m=b['ataque'][0], uma1='0.15', ua1z='900')
            rango, dist = b['ataque'][1], True
        else:
            c['ua1w'] = 'normal'
            rango, dist = 100, False
        return dict(c=c, modelo=b['modelo'], rango=rango, dist=dist, esc=b['esc'], sel=b['esc'], vuela=False,
                    altura=0., nom=b['nom'])
    imp = IMPORTADOS.get(clave)
    nat = imp[1] if imp else clave
    a, w, f = ui[nat], wp[nat], fu.get(nat, {})
    ruta = imp[0] if imp else a['file'] + '.mdl'
    modelo = clave if imp else a['file'].split('\\')[-1]
    c = {'umdl': ruta, 'uico': f['Art'], 'usnd': a['unitSound']}
    tinte = tuple(int(a[x]) for x in ('red', 'green', 'blue'))
    if tinte != (255, 255, 255) and not imp:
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
    dist = not vacio(tipo) and tipo != 'normal' and rango >= PERFIL_DISTANCIA
    if dist:
        c['ua1w'] = tipo
        c['ua1m'] = (f.get('Missileart') or SIN_PROYECTIL).split(',')[0]
        c['uma1'] = (f.get('Missilearc') or '0').split(',')[0]
        c['ua1z'] = (f.get('Missilespeed') or '900').split(',')[0]
    else:
        c['ua1w'] = 'normal'
        rango = min(rango, 150)
    vuela = ud[nat].get('movetp') == 'fly'
    altura = float(ud[nat]['moveHeight']) if vuela else 0.
    esc = 1.0 if imp else float(a['modelScale'])
    sel = 1.0 if imp else float(a['scale'])
    nom = imp[2] if imp else NOMBRES[clave]
    return dict(c=c, modelo=modelo, rango=rango, dist=dist, esc=esc, sel=sel, vuela=vuela, altura=altura, nom=nom)


src = W_IN.read_bytes()
version, tables = parse(src)
assert encode(version, tables) == src, 'round trip differs'
filas = {}
for t, tab in enumerate(tables):
    for i, r in enumerate(tab):
        filas[(r[1] if r[1].strip(b'\0') else r[0]).decode()] = (t, i)
nuevas = []          # filas añadidas (a la tabla de personalizadas)
T_CUSTOM = filas['zc30'][0]


def fila(rid):
    t, i = filas[rid]
    base, _r, mods = tables[t][i]
    return base, {m[0].decode(): m for m in mods}


def guarda(rid, base, d, nueva):
    if nueva:
        assert rid not in filas, rid
        tables[T_CUSTOM].append((base, rid.encode(), list(d.values())))
        filas[rid] = (T_CUSTOM, len(tables[T_CUSTOM]) - 1)
        nuevas.append(rid)
    else:
        t, i = filas[rid]
        tables[t][i] = (base, rid.encode(), list(d.values()))


def viste(d, base, asp, clase, k, dist_tipo, nombre, quita_tinte):
    """Pone el aspecto asp en la fila d (clase c/e/j); el papel (distancia) es el del tipo."""
    alto, ancho, largo = stand(MOD / f'{asp["modelo"]}.mdx')
    tam = max(alto, ancho, largo)
    if clase == 'c':
        e, minimo = asp['esc'], 0
    elif clase == 'e':
        e, minimo = round(min(asp['esc'] * ELITE, ELITE_TAM / tam), 3), 80
    else:
        e, minimo = round(JEFE_TAM / tam, 2), 170
    sel = round(asp['sel'] / asp['esc'] * e, 3)
    rel = e / asp['esc']
    extra = round(36 * sel * (1 - 1 / rel)) if rel > 1 else 0
    propio = asp['dist'] == dist_tipo
    if quita_tinte:
        for mid in TINTE:
            d.pop(mid, None)
    for c, v in asp['c'].items():
        if c == '_tinte':
            if clase != 'e':
                for mid, x in zip(TINTE, v):
                    pon(d, mid, x)
            continue
        if c in ATAQUE and not propio:
            continue
        pon(d, c, v)
    if propio:
        rango = asp['rango']
        if not dist_tipo:
            for c in QUITA_CUERPO:
                d.pop(c, None)
        pon(d, 'ua1r', rango + extra)
        acq = lee(d, 'uacq') if 'uacq' in d else float(wp[base.decode()]['acquire'])
        if acq < rango + extra + 200:
            pon(d, 'uacq', float(rango + extra + 200))
        if dist_tipo:
            vel = lee(d, 'ua1z')
            arco = lee(d, 'uma1')
            pon(d, 'ua1w', 'artillery')
            pon(d, 'ua1z', min(vel, VEL_MAX))
            pon(d, 'uma1', max(arco, ARCO_MIN))
            pon(d, 'umh1', 0)
            for c, (_, v) in AREA.items():
                if c not in d:
                    pon(d, c, v)
    pon(d, 'unam', nombre)
    pon(d, 'usca', e)
    pon(d, 'ussc', sel)
    pon(d, 'umvt', 'foot')
    return dict(barra=max(minimo, round(alto * e + 30 - 150)), golpe=sel, escala=e)


plantilla = (ICO / 'JefeIcono2.mdx').read_bytes()
viejos = re.findall(rb'ReplaceableTextures\\CommandButtons\\BTN[^\0]*\.blp', plantilla)
assert len(viejos) == 1, viejos
p0 = plantilla.index(viejos[0])
assert plantilla[p0 + len(viejos[0]):p0 + 260] == bytes(260 - len(viejos[0]))
nuevos_imp = []
datos = {}
for R, rz in RAZAS.items():
    L = letra(R)
    dr = dict(nombre=rz['nombre'], jefes=rz['jefes'], plural=rz['plural'], mascara=MASCARAS[R], variantes=0,
              barras={}, golpe={}, escalas={}, vuelo={}, cambiadas=[], copia={}, jefe_nombres={})
    for k, (cn, vn, en, jn) in enumerate(rz['tipos']):
        dist_tipo = bool(MASCARAS[R] >> k & 1)
        vuela_tipo = None
        if cn != '=':
            ac = aspecto(cn)
            assert ac['dist'] == dist_tipo, (R, k, cn)
            vuela_tipo = ac['altura'] if ac['vuela'] else 0.
        else:
            assert R in (4, 6)
        for clase in 'cej':
            rid = f'z{clase}{L}{k}'
            nat = {'c': cn, 'e': en or cn, 'j': jn or cn}[clase]
            if nat == '=':
                continue
            asp = aspecto(nat)
            if rz['fuente'] is not None:
                base, d = fila(f'z{clase}{rz["fuente"]}{k}')
                d = dict(d)
                dr['copia'][rid] = f'z{clase}{rz["fuente"]}{k}'
            else:
                base, d = fila(rid)
                d = dict(d)
            nom = asp['nom']
            nombre = {'c': nom, 'e': f'Élite: {nom}', 'j': f'Jefe: {nom}'}[clase]
            m = viste(d, base, asp, clase, k, dist_tipo, nombre, clase != 'e')
            guarda(rid, base, d, rz['fuente'] is not None)
            dr['cambiadas'].append(rid)
            dr['barras'][rid], dr['golpe'][rid], dr['escalas'][rid] = m['barra'], m['golpe'], m['escala']
            if vuela_tipo:
                h = asp['altura'] if asp['vuela'] else vuela_tipo
                dr['vuelo'][rid] = min(450, round(h * min(1.5, m['escala'] / asp['esc'])))
            if clase == 'j':
                dr['jefe_nombres'][k] = f'{nom} de élite' if k == 0 else nom
                ico = asp['c']['uico'].encode()
                assert ico.lower().startswith(b'replaceabletextures\\commandbuttons\\btn') and len(ico) < 260, ico
                nombre_ico = f'UI\\HealthBarsHorizontal\\JefeIconoRaza{L}{k}.mdx'
                (OUT / f'JefeIconoRaza{L}{k}.mdx').write_bytes(plantilla[:p0] + ico.ljust(260, b'\0')
                                                              + plantilla[p0 + 260:])
                nuevos_imp.append(nombre_ico)
                for pre in ('yi', 'yp', 'yk'):
                    yid = f'{pre}{L}{k}'
                    if rz['fuente'] is not None:
                        b2, d2 = fila(f'{pre}{rz["fuente"]}{k}')
                        d2 = dict(d2)
                    else:
                        b2, d2 = fila(yid)
                        d2 = dict(d2)
                    if pre == 'yi':
                        pon(d2, 'umdl', nombre_ico)
                        pon(d2, 'unam', f'Boss icon raza {L} {k}')
                    guarda(yid, b2, d2, rz['fuente'] is not None)
        # Variantes del común y de la élite.
        if vn:
            dr['variantes'] |= 1 << k
            for clase, pre in (('c', 'zv'), ('e', 'zw')):
                rid = f'{pre}{L}{k}'
                origen = f'z{clase}{L}{k}'
                base, d = fila(origen)
                d = dict(d)
                asp = aspecto(vn)
                nom = asp['nom']
                m = viste(d, base, asp, clase, k, dist_tipo, nom if clase == 'c' else f'Élite: {nom}',
                          clase == 'c')
                guarda(rid, base, d, True)
                dr['copia'][rid] = origen
                dr['barras'][rid], dr['golpe'][rid], dr['escalas'][rid] = m['barra'], m['golpe'], m['escala']
                if vuela_tipo is None:
                    vuela_tipo = 0.   # razas 4 y 6 «=»: ninguna de esas filas vuela
                if vuela_tipo:
                    h = asp['altura'] if asp['vuela'] else vuela_tipo
                    dr['vuelo'][rid] = min(450, round(h * min(1.5, m['escala'] / asp['esc'])))
    datos[R] = dr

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
# Modelos importados y sus texturas (las que piden en la raíz).
nuevos_imp += [IMPORTADOS[k][0] for k in sorted(IMPORTADOS)] + ['ShodoPan.BLP', 'Hydra Silver.blp']
nuevos_imp += ['war3mapImported\\Fetish.mdx', 'Fetish.blp', 'war3mapImported\\FetishNegro.mdx', 'FetishNegro.blp',
               'war3mapImported\\TrollShaman.mdx', 'Textures\\TrollShaman.blp',
               'ReplaceableTextures\\CommandButtons\\BTNFetish.blp',
               'ReplaceableTextures\\CommandButtonsDisabled\\DISBTNFetish.blp'] + [
    f'war3mapImported\\BraVoz{k}.mp3' for k in range(1, 5)]
nuevos_imp = [p for p in dict.fromkeys(nuevos_imp) if p not in nombres]
extra = b''.join(bytes([13]) + p.encode() + b'\0' for p in nuevos_imp)
I_OUT.write_bytes(struct.pack('<II', 1, n + len(nuevos_imp)) + imp[8:] + extra)
(OUT / 'razas.json').write_text(json.dumps({'razas': datos, 'imports_nuevos': nuevos_imp, 'filas_nuevas': nuevas},
                                           indent=1, ensure_ascii=False))
print(json.dumps({'filas_nuevas': len(nuevas), 'imports': len(nuevos_imp),
                  'razas': {R: dict(mascara=d['mascara'], variantes=d['variantes'], vuelo=len(d['vuelo']),
                                    cambiadas=len(d['cambiadas'])) for R, d in datos.items()}}, ensure_ascii=False))
