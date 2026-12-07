#!/usr/bin/env python3
"""v32w (06/12/2026): raza 13 'D' de la Torre AAA, memes de Dark Citadel y unidades de la Torre AAA (memes_v32w.py).

Leon: «completa todo ello»; plan devmission-viaje-v32u.md «v32w» (comunes y élites de memes y de AAA; los minijefes de
Dark Citadel y el Cuy Mágico, Sideral y el Cuy en los dos últimos). Mismo método que objetos_v32v.py (filas nuevas
copiadas de la raza 3 con el aspecto y el ataque propios; variantes 'zv'/'zw'; iconos de barra JefeIconoRazaDk.mdx).
Fuera por texturas que la 1.27b no trae (HeroTinker, TinkerBuilding, Orccar): gnoll pirómano y los 3 robots de AAA; la
araña «waifu» pide una ruta que no existe (Textures\\UndeadAirBarge.blp).
Uso: objetos_v32w.py DIR_SLK DIR_MODELOS IN_W3U OUT_W3U DIR_ICONO IN_IMP OUT_IMP SALIDA_DIR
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
# Memes de la Torre (memes_v32w.py): modelo en war3mapImported, escala del común, icono, nativo del sonido y ataque
# (None = cuerpo a cuerpo; (misil, alcance) = distancia). Escalas para unos 130-150 de alto, como el Fetish a 1.
B = 'ReplaceableTextures\\CommandButtons\\'
MEMES = {
    'man': ('Manifestante', 1.3, 'Manifestante', 'BTNVillagerMan', 'nban', None),
    'pai': ('Paillan', 2.5, 'Virus Paillán', 'BTNSheep', 'nshe', None),
    'pnp': ('PoliciaPNP', 1.35, 'Policía antidisturbios', 'BTNFootman', 'hfoo', None),
    'anibal': ('AnibalTorres', 1.2, 'Aníbal Torres', 'BTNGhoul', 'ugho', None),
    'pie': ('Manifestante', 1.25, 'Manifestante lanzapiedras', 'BTNVillagerMan1', 'nbrg',
            ('Abilities\\Weapons\\RockBoltMissile\\RockBoltMissile.mdl', 600)),
    'quispe': ('TioQuispe', 0.9, 'Tío Quispe', 'BTNPeasant', 'nvil', None),
    'troll': ('Trollface', 0.7, 'Trollface', 'BTNOgre', 'nogr', None),
    'tir': ('PoliciaPNP', 1.3, 'Policía tirador', 'BTNRifleman', 'hrif',
            ('Abilities\\Weapons\\GyroCopter\\GyroCopterMissile.mdl', 600)),
    'inc': ('GoblinIncinerator', 0.85, 'Robot incinerador', 'BTNGoblinSapper', 'ngsp',
            ('Abilities\\Weapons\\RedDragonBreath\\RedDragonMissile.mdl', 600)),
    'sic': ('Sicario', 1.6, 'Sicario', 'BTNBandit', 'nass',
            ('Abilities\\Weapons\\BloodElfSpellThiefMISSILE\\BloodElfSpellThiefMISSILE.mdl', 600)),
    'macaco': ('Macaco', 0.65, 'Macaco', 'BTNJungleBeast', 'njgb', None),
    'leo': ('FootBallLeopardX_opt', 1.15, 'Leopardo', 'BTNJungleBeast', 'njga', None),
    'coco': ('Cocodrilo', 1.0, 'Maestro cocodrilo', 'BTNThunderLizard', 'nltl', None),
    'ogro': ('FrikiOgre', 1.1, 'Ogro friki', 'BTNOgre', 'nogr', None),
    'moneda': ('Moneda', 0.7, 'Moneda andante', 'BTNChestOfGold', 'ncg1', None),
    'castillo': ('PedroCastillo', 1.0, 'Pedro Castillo', 'BTNPeasant', 'nenf', None),
    'gahela': ('Gahela', 1.0, 'Gahela', 'BTNSorceress', 'hsor', None),
    'chupetin': ('Chupetin', 1.0, 'Chupetín Trujillo', 'BTNBandit', 'nrog', None),
    'faraon': ('Faraon', 1.0, 'Faraón Love Shady', 'BTNHeroDreadLord', 'Udre', None),
    'turry': ('ElTurry', 1.0, 'El Turry', 'BTNHellScream', 'Ogrh', None),
    'pio': ('PioChicken', 1.0, 'Pio Chicken', 'BTNOwlBear', 'nowb', None),
    'susana': ('Susana', 1.0, 'Susana Elektra', 'BTNBanshee', 'uban', None),
    'sideralh': ('SideralH', 1.0, 'Sideral', 'BTNPriest', 'hmpr', None),
    'sideralb': ('SideralX2', 1.0, 'Sideral bebasaurio', 'BTNGreenDragonSpawn', 'ngdk', None),
    'cuy': ('CuyMagico', 1.0, 'Cuy Mágico', 'BTNCuyBCPIcon', 'Hpal', None),
}
# Por raza: fuente de las filas (3 = copia de la raza 3; None = en su sitio), Jefe_Cod, plural del tipo 4 y, por
# tipo k: (común, variante, élite, jefe). None: el común (o ninguna variante). '=': la fila actual sin tocar.
RAZAS = {
    13: dict(nombre='Torre AAA', fuente=3, jefes=None, plural='Los antidisturbios', tipos=[
        ('man', 'pai', None, 'castillo'), ('pnp', None, 'anibal', 'gahela'), ('pie', None, None, 'chupetin'),
        ('quispe', 'troll', None, 'faraon'), ('tir', 'inc', None, 'turry'), ('sic', None, None, 'pio'),
        ('macaco', None, None, 'susana'), ('leo', 'coco', None, 'sideralh'), ('ogro', None, None, 'sideralb'),
        ('moneda', None, None, 'cuy')]),
}
MASCARAS = {13: 52}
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
TEXTURAS_RAIZ = ('ManifestanteTexture.blp', 'InfPNPTexture.blp', 'MamaniQuispe.blp', 'Chorro.blp', 'MemePaillan.blp',
                 'AvatarOfTrollface.blp', 'NeoGorilla.blp', 'FaraonLST.blp', 'ElTurryTexture.blp', 'Elektra.blp',
                 'SideralHTexture.blp', 'PioChikenTexture.blp', 'Gaelatron.blp', 'ChupetinTexture.blp', 'PCTF.blp',
                 'CanibalTorresTexture.blp', 'SideralTexture.blp', 'FootBallLeopard.blp', 'CuyMagico.blp')
VOCES = ('E0', 'M0', 'E1', 'M1', 'E2', 'M2', 'E3', 'M3', 'E4', 'M4', 'E5', 'M5', 'E6', 'M6', 'E7', 'M7', 'E9', 'MA')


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
                if n and n != '=' and n not in IMPORTADOS and n not in MEMES:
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
    if clave in MEMES:
        modelo, esc, nom, ico, ref, ataque = MEMES[clave]
        c = {'umdl': f'war3mapImported\\{modelo}.mdx', 'uico': B + ico + '.blp', 'usnd': ui[ref]['unitSound']}
        if ataque:
            c.update(ua1w='missile', ua1m=ataque[0], uma1='0.15', ua1z='900')
            rango, dist = ataque[1], True
        else:
            c['ua1w'] = 'normal'
            rango, dist = 100, False
        return dict(c=c, modelo=modelo, rango=rango, dist=dist, esc=esc, sel=esc, vuela=False, altura=0., nom=nom)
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
            assert False, R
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
                dr['jefe_nombres'][k] = nom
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
# Modelos de los memes y sus texturas (las que piden en la raíz), icono del cuy y voces de los minijefes.
nuevos_imp += sorted({f'war3mapImported\\{v[0]}.mdx' for v in MEMES.values()})
nuevos_imp += [t for t in TEXTURAS_RAIZ] + [B + 'BTNCuyBCPIcon.blp']
nuevos_imp += [f'war3mapImported\\TorreVoz{v}.mp3' for v in VOCES]
nuevos_imp = [p for p in dict.fromkeys(nuevos_imp) if p not in nombres]
extra = b''.join(bytes([13]) + p.encode() + b'\0' for p in nuevos_imp)
I_OUT.write_bytes(struct.pack('<II', 1, n + len(nuevos_imp)) + imp[8:] + extra)
(OUT / 'razas.json').write_text(json.dumps({'razas': datos, 'imports_nuevos': nuevos_imp, 'filas_nuevas': nuevas},
                                           indent=1, ensure_ascii=False))
print(json.dumps({'filas_nuevas': len(nuevas), 'imports': len(nuevos_imp),
                  'razas': {R: dict(mascara=d['mascara'], variantes=d['variantes'], vuelo=len(d['vuelo']),
                                    cambiadas=len(d['cambiadas'])) for R, d in datos.items()}}, ensure_ascii=False))
