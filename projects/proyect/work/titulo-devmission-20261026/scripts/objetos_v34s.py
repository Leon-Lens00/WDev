#!/usr/bin/env python3
"""v34s (09/12/2026): técnicas normales a 8 s y 5 de maná; 36 versiones cargadas aparte ('TC' + personaje a-i +
tecla 0-3; mismo hueco, tecla e icono, 45 s y 50 de maná, órdenes rainoffire/earthquake/volcano/starfall); textos
del Tauren por nivel y de Cargar (T).
Uso: objetos_v34s.py IN_W3A OUT_W3A
"""
from pathlib import Path
import re
import struct
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from objetos_v12k import encode_w3a, parse_w3a

a_in, a_out = sys.argv[1:3]
datos = Path(a_in).read_bytes()
aver, atab = parse_w3a(datos)
assert encode_w3a(aver, atab) == datos
NORM = ['ATb1', 'ATb2', 'ATb3', 'ATb4', 'ACb1', 'ACb5', 'ACb3', 'ACb4', 'AIq1', 'AIq2', 'AIq5', 'AIq4',
        'AFq1', 'AFq2', 'AFq3', 'AFq4', 'AVq1', 'AVq2', 'AVq3', 'AVq4', 'ASq1', 'ASq2', 'ASq3', 'ASq4',
        'ALq1', 'ALq2', 'ALq3', 'ALq4', 'AYq1', 'AYq2', 'AYq3', 'AYq4', 'AKq1', 'AKq2', 'AKq3', 'AKq4']
CARG = ['TC' + 'abcdefghi'[i // 4] + str(i % 4) for i in range(36)]
ORDEN = ['rainoffire', 'earthquake', 'volcano', 'starfall']
TECLA = 'QWER'
ids = {r[1] for tab in atab for r in tab}
assert not any(c.encode() in ids for c in CARG)
A = {r[1]: i for i, r in enumerate(atab[1])}
K = lambda t: f'|cffffcc00{t}|r'
SUF = re.compile(r'(\|n)*\|cff808080Recarga [\d.,]+ s, [^|]*\|r$')
FIS = ' Las fisuras duran 6 s, dañan cada segundo, frenan y estallan con la R.'
TAU = {
    'ATb1': 'Una copia espiritual del Tauren carga hasta el punto (350 a 1500) golpeando a quien toca y al final golpea '
            'el suelo alrededor (aturde 1 s). Con ella aprendida, tus disparos a veces sueltan el ' + K('Disparo encantado')
            + '.|n' + K('Nivel 2:') + ' arrastra y lanza por el aire.|n' + K('Nivel 3:') + ' deja una fisura y el '
            'Disparo encantado suma un espíritu.|n' + K('Nivel 4:') + ' dos cargas más a los lados.' + FIS,
    'ATb2': 'Arroja un tótem que cae aturdiendo 1 s y pisa durante 4 s.|n' + K('Nivel 2:') + ' abre 3 fisuras.|n'
            + K('Nivel 3:') + ' ralentiza alrededor y pisa más rápido.|n' + K('Nivel 4:') + ' al terminar vuelve a ti '
            'golpeando.' + FIS,
    'ATb3': 'Una copia del Tauren salta al punto y pisa al caer.|n' + K('Nivel 2:') + ' bota 3 veces.|n'
            + K('Nivel 3:') + ' cada bote deja una fisura.|n' + K('Nivel 4:') + ' el último bote abre 4 ondas en cruz.'
            + FIS,
    'ATb4': 'Estallan tus fisuras y un golpe en el punto aturde 1 s.|n' + K('Nivel 2:') + ' llegan 2 espíritus que '
            'golpean el centro.|n' + K('Nivel 3:') + ' llegan 4.|n' + K('Nivel 4:') + ' suben y vuelven a caer juntos.|n'
            'Cargada, el Terremoto ancestral entero.',
}
TAUC = {
    'ATb1': ('Estampida de espíritus', 'Un Tauren espiritual gigante carga hasta el punto: golpea fuerte a todo lo que '
             'toca, lo arrastra y lo lanza por el aire; al final golpea el suelo (aturde 2 s) y abre una cruz de 4 '
             'fisuras. Con las cargas laterales.'),
    'ATb2': ('Tótem ancestral', 'Un tótem enorme cae y abre 3 fisuras; durante 6 s ralentiza, atrae a los enemigos y '
             'pisa cada segundo. Al final estalla, lanza por el aire y hace estallar todas tus fisuras.'),
    'ATb3': ('Salto del cielo', 'Salta altísimo y cae como un meteoro (aturde 1,5 s) con un anillo de rocas; luego bota '
             '4 veces hacia el enemigo más cercano, con rocas y fisura en cada bote y 4 ondas al final.'),
    'ATb4': ('Terremoto ancestral', 'La definitiva clásica: terremoto de 10 s en 1500; estallan tus fisuras, caen rocas '
             'y 4 espíritus golpean el centro, suben muy alto y caen juntos. Al final un Tauren gigante pisa toda el '
             'área, lanza por el aire y abre 8 fisuras.'),
}


def campo(mods, mid):
    i = [k for k, m in enumerate(mods) if m[0] == mid]
    assert len(i) == 1, (mid, i)
    return i[0]


def pon(mods, mid, v):
    i = campo(mods, mid)
    m = mods[i]
    if m[1] == 3:
        v = v.encode('utf-8')
    elif m[1] == 0:
        v = struct.pack('<i', v)
    else:
        v = struct.pack('<f', v)
    mods[i] = (m[0], m[1], m[2], m[3], v, m[5])


def texto(mods, mid):
    return mods[campo(mods, mid)][4].decode('utf-8')


nuevas = []
for n, (a, c) in enumerate(zip(NORM, CARG)):
    base, rid, mods = atab[1][A[a.encode()]]
    mods = list(mods)
    nom = texto(mods, b'anam')
    pj, tnom = nom.split(': ', 1)
    ub = texto(mods, b'aub1')
    assert SUF.search(ub), a
    cuerpo = SUF.sub('', ub)
    k = n % 4
    # Copia cargada (antes de tocar la normal).
    cm = list(mods)
    if a in TAUC:
        cnom, cdes = TAUC[a]
    elif k == 3:
        cnom, cdes = tnom, ('La definitiva clásica con todas sus mejoras y clones que lanzan tu Q, W y E. '
                            'Sin cargar hace el 40 % del daño.|n|n' + cuerpo)
    else:
        cnom, cdes = tnom, 'Sale con todas sus mejoras y ×2,5 de daño.|n|n' + cuerpo
    pon(cm, b'anam', f'{pj}: {cnom} (cargada)')
    pon(cm, b'atp1', f'|cffff8000Cargada:|r {cnom} ({K(TECLA[k])})')
    pon(cm, b'aub1', cdes + '|n|n|cff808080Con la carga llena (T). Recarga 45 s, 50 de maná. Gasta la carga.|r')
    pon(cm, b'acdn', 45.)
    pon(cm, b'amcs', 50)
    pon(cm, b'Ncl6', ORDEN[k])
    nuevas.append((base, c.encode(), cm))
    # Normal: 8 s y 5 de maná.
    if a in TAU:
        cuerpo = TAU[a]
    elif k == 3:
        cuerpo = cuerpo + ' Sin cargar hace el 40 % del daño.'
    pon(mods, b'aub1', cuerpo + '|n|n|cff808080Recarga 8 s, 5 de maná. Con la carga llena (T), pasa a su versión '
                                'cargada.|r')
    pon(mods, b'acdn', 8.)
    pon(mods, b'amcs', 5)
    atab[1][A[a.encode()]] = (base, rid, mods)

i = A[b'PoT0']
base, rid, mods = atab[1][i]
mods = list(mods)
pon(mods, b'aub1', 'Empieza a cargar (2,5 s); el disparo rápido sigue. Llena, A dispara el ' + K('disparo cargado')
    + ' junto al disparo normal, y Q W E R cambian a su ' + K('versión cargada') + ' (50 de maná y su propia recarga '
    'de 45 s). Lanzar cualquiera gasta la carga; morir la pierde.|n|n|cff808080Sin maná.|r')
atab[1][i] = (base, rid, mods)
atab[1].extend(nuevas)
Path(a_out).write_bytes(encode_w3a(aver, atab))
print('normales', len(NORM), 'cargadas', len(nuevas))
