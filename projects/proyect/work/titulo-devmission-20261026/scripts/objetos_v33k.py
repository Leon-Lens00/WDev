"""v33k (07/12/2026): comunes ('zb') y élites ('zx') con el modelo del jefe de su tipo, donde la raza no los tenía
(Leon: «en todos los mapas, basados en los jefes deben haber unidades comunes y simples [...] como en el mapa 1»).
Cada fila parte de la del jefe 'zj' r k (misma base que su común en las 48 que faltan): modelo, icono, sonidos, sombra,
misil y movimiento del jefe; vida, daño, armadura, velocidad, habilidades y colisión del común 'zc' (o la élite 'ze');
sin Rdjv ni vuelo forzado. Escala: la del jefe / 4,3 (mediana jefe/común de las razas que ya coincidían), al menos 0,85
(héroes como Illidan quedaban a menos de la mitad), y la élite × 1,6 (la proporción de casi todas las razas). Alcance: el del común/élite si el jefe ataca igual (cuerpo a cuerpo o a distancia); si no,
100/130 de cerca o 600/650 a distancia.
Uso: objetos_v33k.py W3U_ENTRADA W3U_SALIDA JSON_SALIDA UnitWeapons.slk"""
import json
import os
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import parse, encode

W_IN, W_OUT, J_OUT, SLK = sys.argv[1:5]
b = Path(W_IN).read_bytes()
ver, t = parse(b)
assert encode(ver, t) == b
U = {r[1]: r for r in t[1]}
assert not [i for i in U if i[:2] in (b'zb', b'zx')]

# weapTp1 de las bases (UnitWeapons.slk 1.27b).
tipo_base, fila, col = {}, None, {}
for l in Path(SLK).read_text(encoding='latin-1').splitlines():
    m = re.match(r'C;(?:X(\d+);)?(?:Y(\d+);)?K"?([^"]*)"?$', l)
    if not m:
        continue
    x, y, v = m.groups()
    if y:
        fila = int(y)
    if x:
        col[fila] = col.get(fila, {})
        col[fila][int(x)] = v
cab = col.pop(1)
xi = {v: k for k, v in cab.items()}
for f in col.values():
    if 1 in f:
        tipo_base[f[1]] = f.get(xi['weapTp1'], '')

COD = {5: '124689', 6: '153789', 0: '124789', 7: '134679', 1: '124689', 2: '124589', 8: '124589', 3: '124689',
       4: '215389', 9: '124689', 10: '123769', 11: '245689', 12: '274689', 13: '0123456789'}
off = lambda r: (r + 7) * 256 if r >= 10 else r * 256
cid = lambda p, r, k: struct.pack('>I', struct.unpack('>I', p)[0] + off(r) + k)


def campos(i):
    return {m[0]: m for m in U[i][2]}


def val(i, f):
    m = campos(i).get(f)
    if m is None:
        return None
    return struct.unpack('<f' if m[1] in (1, 2) else '<i', m[2])[0] if m[1] != 3 else m[2].decode('utf-8')


def modelo(i):
    return os.path.basename((val(i, b'umdl') or '').lower().replace('\\', '/')).rsplit('.', 1)[0]


def distancia(i):
    w = val(i, b'ua1w') or tipo_base.get(U[i][0].decode(), '')
    return w not in ('normal', '')


F = lambda x: struct.pack('<f', float(x))
I = lambda x: struct.pack('<i', int(x))
S = lambda x: x.encode('utf-8')
JUEGO = (b'uhpm', b'ua1b', b'ua1d', b'ua1s', b'uabi', b'udef', b'udty', b'umvs', b'ucol', b'uacq', b'ufle',
         b'uclr', b'uclg', b'uclb')
RAZON = 4.3

razas, unidades = {}, []
for r, s in COD.items():
    mc = me = md = mx = 0
    for ch in s:
        k = int(ch)
        j, c, e = cid(b'zj00', r, k), cid(b'zc00', r, k), cid(b'ze00', r, k)
        v, w = cid(b'zv00', r, k), cid(b'zw00', r, k)
        bm = modelo(j)
        hay_c = any(x in U and modelo(x) == bm for x in (c, v))
        hay_e = any(x in U and modelo(x) == bm for x in (e, w))
        for clase, hay, src, nid, mult_r in ((b'zb', hay_c, c, cid(b'zb00', r, k), 1.),
                                             (b'zx', hay_e, e, cid(b'zx00', r, k), 1.3)):
            if hay:
                continue
            assert U[j][0] == U[src][0], (j, src)
            fin = U[j][2][0][3]
            mods = {m[0]: m for m in U[j][2] if m[0] not in JUEGO + (b'upgr', b'unam', b'usca', b'ussc', b'ua1r')}
            for f in JUEGO:
                if f in campos(src):
                    mods[f] = campos(src)[f]
            # Tinte: el del jefe; la élite sin tinte propio de jefe toma el de su élite.
            for f in (b'uclr', b'uclg', b'uclb'):
                if f in campos(j):
                    mods[f] = campos(j)[f]
            esc = max(0.85, val(j, b'usca') / RAZON)
            if clase == b'zx':
                esc *= 1.6
            sel = val(j, b'ussc') * esc / val(j, b'usca')
            dj = distancia(j)
            if dj == distancia(src):
                alc = val(src, b'ua1r')
            else:
                alc = (600 if dj else 100) * (1.0 if clase == b'zb' else (650 / 600 if dj else 1.3))
            alc = int(round(alc))
            acq = val(src, b'uacq')
            if acq is not None and acq < alc + 100:
                mods[b'uacq'] = (b'uacq', 2, F(alc + 200), fin)
            elif acq is None and dj:
                mods[b'uacq'] = (b'uacq', 2, F(max(700, alc + 200)), fin)
            nom = val(j, b'unam')
            nom = nom[6:] if nom.startswith('Jefe: ') else nom
            if clase == b'zx':
                nom = 'Élite: ' + nom
            mods[b'unam'] = (b'unam', 3, S(nom), fin)
            mods[b'usca'] = (b'usca', 2, F(round(esc, 3)), fin)
            mods[b'ussc'] = (b'ussc', 2, F(round(sel, 3)), fin)
            mods[b'ua1r'] = (b'ua1r', 0, I(alc), fin)
            t[1].append((U[j][0], nid, list(mods.values())))
            unidades.append({'id': nid.decode(), 'fuente': src.decode(), 'jefe': j.decode(), 'escala': round(esc, 3),
                             'golpe': round(sel, 3), 'nombre': nom, 'alcance': alc, 'distancia': dj})
            if clase == b'zb':
                mc |= 1 << k
                md |= dj << k
            else:
                me |= 1 << k
                mx |= dj << k
    razas[r] = {'comun': mc, 'elite': me, 'distancia': md, 'distancia_elite': mx}
o = encode(ver, t)
assert encode(*parse(o)) == o
Path(W_OUT).write_bytes(o)
Path(J_OUT).write_text(json.dumps({'razas': razas, 'unidades': unidades}, ensure_ascii=False, indent=1), encoding='utf-8')
print('w3u: +%d filas (%d comunes, %d élites con el modelo del jefe)' % (
    len(unidades), sum(u['id'][:2] == 'zb' for u in unidades), sum(u['id'][:2] == 'zx' for u in unidades)))
