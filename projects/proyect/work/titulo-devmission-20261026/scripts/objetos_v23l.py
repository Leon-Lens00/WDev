#!/usr/bin/env python3
"""v23l (24/11/2026): ataques de las oleadas de raza sobre el w3u de v23k.

Leon: "los de rango deben atacar en area tipo el ataque del equipo mortero de los humanos, asi el jugador puede
esquivar, eso debe estar en nuestras oleadas de raza como en la wave peruana"; "la vida de los elites baja a 20% de
boss"; "los ataques tambien reducir" (élegido: daño de las élites en la misma proporción que su vida, 0,20 / 0,35).

- Comunes, élites y jefes de raza ('zc', 'ze', 'zj') con ataque a distancia (missile o instant) y alcance del común >= 300 (los
  que la IA trata como de distancia, Raza_Distancia): ataque de artillería como los de la oleada peruana (ntrh, nmsn,
  nlds, nnsw): el proyectil va al punto donde estaba el blanco al disparar, sin seguirlo, y hace daño en área
  60/100/140 (100 %, 50 %, 25 %) a enemigos de tierra. Velocidad del proyectil hasta 1100 (la más rápida de la peruana)
  y arco al menos 0,15 para que se vea caer. El Fusilero (instant, sin proyectil) dispara la bala de mortero.
- Élites de raza: daño (base + dados) × 0,20 / 0,35, redondeando la media.
Uso: objetos_v23l.py IN_W3U OUT_W3U RESUMEN_JSON
"""
from pathlib import Path
import json
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import parse, encode

W_IN, W_OUT, RES = (Path(a) for a in sys.argv[1:4])
Z = b'\0\0\0\0'
ALCANCE_DISTANCIA = 300
VEL_MAX = 1100.
ARCO_MIN = 0.15
F_ELITE = 0.20 / 0.35
SIN_PROYECTIL = 'Abilities\\Weapons\\Mortar\\MortarMissile.mdl'
AREA = {'ua1f': (0, 60), 'ua1h': (0, 100), 'ua1q': (0, 140), 'uhd1': (2, 0.5), 'uqd1': (2, 0.25),
        'ua1p': (3, 'ground,enemy')}

src = W_IN.read_bytes()
version, tables = parse(src)
assert encode(version, tables) == src, 'round trip differs'


def lee(mods, c):
    m = mods[c]
    k, b = m[1], m[2]
    if k == 0:
        return struct.unpack('<i', b)[0]
    if k in (1, 2):
        return struct.unpack('<f', b)[0]
    return b.rstrip(b'\0').decode('utf-8')


def pon(mods, c, k, v):
    if k == 0:
        b = struct.pack('<i', int(v))
    elif k in (1, 2):
        b = struct.pack('<f', float(v))
    else:
        b = str(v).encode('utf-8')  # encode() añade el cero final
    if c in mods:
        assert mods[c][1] == k, (c, mods[c][1], k)
    mods[c] = (c.encode(), k, b, Z)


# Por tipo (raza y ronda), el alcance del común decide: el jefe tiene más alcance por su tamaño y no cambia de perfil.
alc_comun = {}
for tab in tables:
    for base, rid, mods in tab:
        r = rid.decode()
        if r[:2] == 'zc':
            d = {m[0].decode(): m for m in mods}
            alc_comun[r[2:]] = lee(d, 'ua1r') if 'ua1r' in d else 0
assert len(alc_comun) == 50

resumen = {'artilleria': [], 'elites': []}
for t, tab in enumerate(tables):
    for i, (base, rid, mods) in enumerate(tab):
        r = rid.decode()
        if r[:2] not in ('zc', 'ze', 'zj'):
            continue
        d = {m[0].decode(): m for m in mods}
        cambio = False
        arma = lee(d, 'ua1w') if 'ua1w' in d else 'normal'
        alcance = lee(d, 'ua1r') if 'ua1r' in d else 0
        if arma in ('missile', 'instant') and alc_comun[r[2:]] >= ALCANCE_DISTANCIA:
            ua1w_k = d['ua1w'][1]
            pon(d, 'ua1w', ua1w_k, 'artillery')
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
            resumen['artilleria'].append({'id': r, 'antes': arma, 'alcance': alcance, 'vel': [vel, min(vel, VEL_MAX)],
                                          'arco': [round(arco, 2), round(max(arco, ARCO_MIN), 2)]})
            cambio = True
        if r[:2] == 'ze':
            b, n, s = (lee(d, c) for c in ('ua1b', 'ua1d', 'ua1s'))
            media = b + n * (s + 1) / 2.
            s2 = max(1, round(s * F_ELITE))
            b2 = max(0, round(media * F_ELITE - n * (s2 + 1) / 2.))
            pon(d, 'ua1b', d['ua1b'][1], b2)
            pon(d, 'ua1s', d['ua1s'][1], s2)
            resumen['elites'].append({'id': r, 'antes': [b, n, s, media], 'ahora': [b2, n, s2, b2 + n * (s2 + 1) / 2.]})
            cambio = True
        if cambio:
            tab[i] = (base, rid, list(d.values()))

assert len(resumen['artilleria']) > 0 and len(resumen['elites']) == 50, (len(resumen['artilleria']), len(resumen['elites']))
salida = encode(version, tables)
# Comprobación: relee la salida y cada campo de texto queda sin ceros dentro (un cero de más desalinea el w3u: v23l
# primera construcción, 'Memoria insuficiente' en CustomObjectField al cargar).
_, t2 = parse(salida)
for tab in t2:
    for _b, _r, mods in tab:
        for m in mods:
            assert m[1] != 3 or b'\0' not in m[2], (_r, m[0])
assert encode(*parse(salida)) == salida
W_OUT.write_bytes(salida)
RES.write_text(json.dumps(resumen, indent=1, ensure_ascii=False))
print('artillería', len(resumen['artilleria']), '; élites', len(resumen['elites']))
