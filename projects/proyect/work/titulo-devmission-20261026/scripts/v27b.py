#!/usr/bin/env python3
"""v27b (28/11/2026), sobre v27a. Leon: "la difrencia de vida del jefe que crece en cada tanda hay de disminuir un 35%,
a las unidades normales hay que reducir su vida base a la mitad ... dale mas danio a nuestras armas como a sus tier ya
que el top de danio por segundo es la escopeta".

1. Jefes: lo que sube su vida por tanda, de 260 a 169 (-35 %): 2000 + 169 (t - 2). Lo demás igual.
2. Comunes: su vida base (Vida_Comun) a la mitad al aplicarla; todo lo que crece sobre ella (+65 % por mapa) baja
   igual. Las élites (6 x el común más duro, Vida_Elite) no cambian.
3. Armas: daño por bala subido para que su daño por segundo sostenido (con recarga) sea una parte fija del de la
   escopeta del mismo tier: misiles 80 %, subfusil 90 %, rifle 95 %, francotirador 90 %, granadas 60 % (dañan en
   área). Nunca baja. La escopeta (3 perdigones) no cambia; el cuchillo tampoco.
Uso: v27b.py ENTRADA_V27A.j SALIDA.j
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


# 1. Jefes.
cambia('((2000. + 260. * (Rush_Tanda() - 2)) / (400. + 1200. * Rush_Tanda()) - 1.)',
       '((2000. + 169. * (Rush_Tanda() - 2)) / (400. + 1200. * Rush_Tanda()) - 1.)')
cambia('    // v26w: jefes 2000 + 260 (t - 2), un 35 % menos de subida por tanda (Leon).\n',
       '    // v26w: jefes 2000 + 260 (t - 2), un 35 % menos de subida por tanda (Leon).\n'
       '    // v27b: jefes 2000 + 169 (t - 2), otro 35 % menos; comunes con la mitad de su vida base (Leon).\n')
# 2. Comunes.
cambia('(Vida_Comun(k) / Bono_Base(u) - 1.)', '(0.5 * Vida_Comun(k) / Bono_Base(u) - 1.)')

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


assert abs(dps(34) - 7480) < 5 and abs(dps(13) - 1674) < 5, (dps(34), dps(13))   # comprobación con la tabla del 28/11
PARTE = {0: 0.80, 1: 0.90, 2: 0.95, 3: 0.90, 6: 0.60}
nuevas = []
for c, f in PARTE.items():
    for t in range(7):
        w = c * 7 + t
        obj = f * dps(28 + t)
        if obj > dps(w):
            nd = round(A['Arm_Dano'][w] * obj / dps(w))
            nuevas.append('    set Arm_Dano[%d] = %d.\n' % (w, nd))
src = src[:b] + '\n' + U('    // v27b: daño por segundo sostenido de cada arma como parte del de la escopeta del mismo tier (Leon).\n') + \
    ''.join(nuevas).rstrip('\n') + src[b:]
print('v27b: %d daños de arma subidos' % len(nuevas), file=sys.stderr)

var = ''
mm = re.search(r'call Reg\("inicio v27a-([a-z-]+)"\)', src)
if mm:
    var = mm.group(1)
    cambia('call Reg("inicio v27a-%s")' % var, 'call Reg("inicio v27b-%s")' % var)
for x, y in (('call PreloadGenEnd("lat\\\\v27a-1.txt")', 'call PreloadGenEnd("lat\\\\v27b-1.txt")'),
             ('"lat\\\\v27a-lan-j"', '"lat\\\\v27b-lan-j"'),
             ('"lat\\\\v27a-registro-j"', '"lat\\\\v27b-registro-j"')):
    assert src.count(x) <= 1, x
    src = src.replace(x, y)
assert 'v27a' not in re.sub(r'//[^\n]*', '', src), 'quedan nombres v27a'
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v27b: jefes +169 por tanda, comunes a media vida, armas', var and '(registro %s)' % var)
