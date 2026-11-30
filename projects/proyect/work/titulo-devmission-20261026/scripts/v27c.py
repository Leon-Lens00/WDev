#!/usr/bin/env python3
"""v27c (28/11/2026), sobre v27b. Leon: "rifle y franco hay que aumentar mas junto a un poco a la escopeta ya que son
armas que llevan poco rpm y en caso del rifle es una que tien pocas balas de recarga".
Daño por bala subido para que el daño por segundo sostenido (con recarga) de cada tier sea, sobre el de la escopeta de
v27b (igual que v27a): escopeta 110 %, rifles 120 %, francotiradores 120 %. Cadencia, cargador y recarga sin cambios.
Leon: "y subes la vida de los jugadores a 500 ... para que reviva y no de salud": 500 vidas (Vidas_INICIO) en
v27c-jugadores y v27c-jugadores-registro (antes 35); las demás variantes siguen con 5.
Uso: v27c.py ENTRADA_V27B.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


# Vidas para revivir: 500 en las variantes de prueba de jugadores (las de 35); la normal, prueba y lan siguen con 5.
if src.count('constant integer Vidas_INICIO = 35\n') == 1:
    cambia('constant integer Vidas_INICIO = 35\n', 'constant integer Vidas_INICIO = 500\n')
else:
    assert src.count('constant integer Vidas_INICIO = 5\n') == 1

# 3. Armas: valores finales de Arm_Datos.
a = src.index('function Arm_Datos takes nothing returns nothing\n')
b = src.index('\nendfunction\n', a)
cuerpo = [l.strip() for l in src[a:b].split('\n')]
A = {}


def ev(ex, env):
    ex = re.sub(r'(Arm_\w+)\[([^\]]+)\]', lambda m: repr(A.get(m.group(1), {}).get(int(eval(m.group(2), {}, env)), 0.)), ex)
    ex = re.sub(r'(\d)\.(?!\d)', r'\1.0', ex)
    return float(eval(ex, {}, env))


def corre(lineas, env):
    for l in lineas:
        m = re.match(r'set (Arm_(?:Dano|Perd|Int|Mag|Rec))\[([^\]]+)\] = (.+)$', l)
        if m:
            A.setdefault(m.group(1), {})[int(eval(m.group(2), {}, env))] = ev(m.group(3), env)


j = 0
while j < len(cuerpo):
    if cuerpo[j] == 'loop':
        k = j + 1
        while cuerpo[k] != 'endloop':
            k += 1
        cuerpo_loop = cuerpo[j + 1:k]
        assert cuerpo_loop[0] == 'exitwhen i > 6' and cuerpo_loop[-1] == 'set i = i + 1', cuerpo_loop
        for i in range(7):
            corre(cuerpo_loop, {'i': i})
        j = k
    else:
        corre([cuerpo[j]], {})
    j += 1


def dps(w):
    d, p = A['Arm_Dano'][w], max(1., A['Arm_Perd'].get(w, 1.))
    it, mg, rc = A['Arm_Int'][w], A['Arm_Mag'][w], A['Arm_Rec'][w]
    return p * d * mg / (mg * it + rc)


assert abs(dps(34) - 7480) < 5 and abs(dps(13) - 0.9 * 7480) < 10, (dps(34), dps(13))   # v27b: escopeta sin tocar, subfusil al 90 %
PARTE = {2: 1.20, 3: 1.20, 4: 1.10}
BASE = [dps(28 + t) for t in range(7)]
nuevas = []
for c, f in PARTE.items():
    for t in range(7):
        w = c * 7 + t
        obj = f * BASE[t]
        if obj > dps(w):
            nd = round(A['Arm_Dano'][w] * obj / dps(w))
            nuevas.append('    set Arm_Dano[%d] = %d.\n' % (w, nd))
src = src[:b] + '\n' + U('    // v27c: rifles y francotiradores al 120 % y escopeta al 110 % del daño por segundo de la escopeta de v27b (Leon).\n') + \
    ''.join(nuevas).rstrip('\n') + src[b:]
print('v27c: %d daños de arma subidos' % len(nuevas), file=sys.stderr)

var = ''
mm = re.search(r'call Reg\("inicio v27b-([a-z-]+)"\)', src)
if mm:
    var = mm.group(1)
    cambia('call Reg("inicio v27b-%s")' % var, 'call Reg("inicio v27c-%s")' % var)
for x, y in (('call PreloadGenEnd("lat\\\\v27b-1.txt")', 'call PreloadGenEnd("lat\\\\v27c-1.txt")'),
             ('"lat\\\\v27b-lan-j"', '"lat\\\\v27c-lan-j"'),
             ('"lat\\\\v27b-registro-j"', '"lat\\\\v27c-registro-j"')):
    assert src.count(x) <= 1, x
    src = src.replace(x, y)
assert 'v27b' not in re.sub(r'//[^\n]*', '', src), 'quedan nombres v27b'
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v27c: rifles, francotiradores y escopeta, vidas', var and '(registro %s)' % var)
