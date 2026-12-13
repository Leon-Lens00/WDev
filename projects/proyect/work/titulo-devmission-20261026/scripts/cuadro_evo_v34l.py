#!/usr/bin/env python3
"""v34l (08/12/2026): EvoCuadro.mdl, las 4 tarjetas de la Evo enemiga como las de armas (ArmCuadro de cuadros_v32k.py).

Leon: «esas mejoras a los enemigos iran a la izquierda para verlas como con las armas, ahora saldra a un inicio tambien».
Mismo método y mismo espacio que ArmCuadro (reutiliza modelo() de cuadros_v32k.py sin tocarlo): 4 cuadros SupCaja
rojizos en fila grande en Y 480 que se apilan en columna a la izquierda (X 150) donde iban las de armas
(Y 64...; desde v33o no salen: sólo hay rifle): título en Y 70 y cartas en Y 104 + 44 k, a 0,7.
Secuencias: 0 fila, 1 fila -> columna, 2 columna -> fila, 3 columna (0,6 s, curva 3e²-2e³ como EvoK_F en el j).
Uso: cuadro_evo_v34l.py DIR_SALIDA
"""
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent / 'cuadros_v32k.py'
src = BASE.read_text(encoding='utf-8')
corte = src.index("CAJA = '")
g = {'__name__': 'cuadros_v32k_base', '__file__': str(BASE)}
exec(compile(src[:corte], str(BASE), 'exec'), g)
OUT = g['OUT']
sy, sz, suave, bgr, modelo, MUEVE = g['sy'], g['sz'], g['suave'], g['bgr'], g['modelo'], g['MUEVE']

CAJA = 'war3mapImported\\SupCaja.blp'
FILA_Y, COL_X, COL_Y, PASO_Y = 480., 150., 104., 44.
SECS = [('fila', False), ('apila', True), ('desapila', True), ('columna', False)]


def fila_x(k):
    return 960. + (k - 1.5) * 380.


def pose_e(k):
    px0 = fila_x(k)

    def pose(i, t):
        e = [0., suave(t / MUEVE), 1. - suave(t / MUEVE), 1.][i]
        cx, cy = px0 + (COL_X - px0) * e, FILA_Y + (COL_Y + PASO_Y * k - FILA_Y) * e
        return sy(cx) - sy(px0), sz(cy) - sz(FILA_Y), 1. - 0.3 * e
    return sy(px0), sz(FILA_Y), pose


siempre = lambda i: 1.
GE = [(0, 1 + k, 360., 60., sy(fila_x(k)), sz(FILA_Y), bgr(255, 120, 100), siempre) for k in range(4)]
OUT.mkdir(parents=True, exist_ok=True)
modelo('EvoCuadro', [CAJA], [(0, 0)], GE, [pose_e(k) for k in range(4)], SECS)
p = OUT / 'EvoCuadro.mdl'
t = p.read_bytes().replace(b'// Dev Mission v32k: EvoCuadro (scripts/cuadros_v32k.py).',
                           b'// Dev Mission v34l: EvoCuadro (scripts/cuadro_evo_v34l.py).', 1)
assert b'v34l: EvoCuadro' in t
p.write_bytes(t)
