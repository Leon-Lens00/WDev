#!/usr/bin/env python3
"""v25y (27/11/2026), sobre v25x.

1. Leon, con captura de v25x-prueba (Village Protectors, tramo izquierdo): "en esta zona puedes mover un poco mas el
   punto de spawn? creo esta algo cerca al agua y el enemigo se genera atrapado dentro de ahi, como ves ahi quedo su
   cofre del boss al estar encerrado". Registro: bolsa del 2.º jefe en (-384, -21312) y golem del Refuerzo en
   (-384, -21120): el punto de oleada 9 y el de tienda 2 del tramo 0 están sobre roca sin paso (war3map.wpm).
   Revisados con el pathing todos los puntos de los cuatro escenarios (holgura 32 para la zona, 96 en el punto): se
   mueven a la casilla más cercana de la zona principal con 128 de holgura los que caen fuera de ella (Swamped 54 y
   61; VP tramo 0 oleada 9 y tienda 2) o en un hueco estrecho (Swamped 14 y 98; VP tramo 1 oleada 8).
   Los demás sólo rozan una pared (23-138) y siguen como los puso Leon.
2. Leon: "derrotar al jefe ya no renovara las armas, el jugador tendra que usar las cajas ahora". DevJefe_Muere ya no
   llama a ArmC_Municion; las cajas verdes (Recarga_Ronda) siguen saliendo.
En la de prueba, `lat\\v25y-1.txt`.
Uso: v25y.py ENTRADA.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


def zona(funcion, tramo):
    a = src.index('function %s takes' % funcion)
    b = src.index('endfunction', a)
    if tramo is not None:
        a = src.index('if Tramo == %d then' % tramo, a, b)
        m = re.compile(r'elseif Tramo == |\n\s*endif\n').search(src, a + 10, b)
        b = m.start()
    return a, b


def mueve(funcion, tramo, var, i, x0, y0, x1, y1):
    global src
    a, b = zona(funcion, tramo)
    t = src[a:b]
    for eje, v0, v1 in (('X', x0, x1), ('Y', y0, y1)):
        pat = re.compile(r'(set %s%s\[%d\] ?= ?)%s\n' % (var, eje, i, re.escape('%.1f' % v0)))
        assert len(pat.findall(t)) == 1, (funcion, tramo, var, eje, i, v0)
        t = pat.sub(lambda m: m.group(1) + '%.1f\n' % v1, t)
    src = src[:a] + t + src[b:]


# (función, tramo, variable, índice, antes, después)
MOVER = [
    ('DevWave_Marcadores0', None, 'DevWave_Marca', 54, 2048, 2240, 2160, 2320),
    ('DevWave_Marcadores0', None, 'DevWave_Marca', 61, 4416, 1664, 4336, 1552),
    ('DevWave_Marcadores0', None, 'DevWave_Marca', 14, -1600, 4160, -1360, 4272),
    ('DevWave_Marcadores0', None, 'DevWave_Marca', 98, 1984, -2240, 1840, -2096),
    ('DevWave_Marcadores3', 0, 'DevWave_Marca', 9, -384, -21312, -144, -21104),
    ('DevTienda_Datos3', 0, 'DevTienda_', 2, -384, -21120, -240, -21008),
    ('DevWave_Marcadores3', 1, 'DevWave_Marca', 8, 5632, -22848, 5680, -23120),
]
for f, t, v, i, x0, y0, x1, y1 in MOVER:
    mueve(f, t, v, i, x0, y0, x1, y1)

cambia('''        // v25k: munición llena en todas las armas al derrotar al jefe.
        call ExecuteFunc("ArmC_Municion")
''', '''        // v25k: munición llena en todas las armas al derrotar al jefe. v25y: ya no; sólo las cajas.
''')
if 'function Reg takes string s returns nothing' in src:
    cambia('call Reg("jefe muere: municion llena y cajas verdes zonas="', 'call Reg("jefe muere: cajas verdes (sin municion) zonas="')
if 'lat\\\\v25x-1.txt' in src:
    cambia('call PreloadGenEnd("lat\\\\v25x-1.txt")', 'call PreloadGenEnd("lat\\\\v25y-1.txt")')
    cambia('call Reg("inicio v25x-prueba")', 'call Reg("inicio v25y-prueba")')
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v25y: puntos encerrados fuera y sin munición al matar al jefe')
