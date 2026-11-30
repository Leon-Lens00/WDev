#!/usr/bin/env python3
"""v22y (23/11/2026): minimapa de la ciudad.

Leon con v22x: "la camara del minimapa esta como apuntando arriba, y el minimapa sobresale, verifica como esta hecho en
la arena anterior". El minimapa encaja el área de SetCameraBounds conservando su proporción (memoria
minimapa-limites-mascara): en Swamped (v14j) era apaisada, 25472 x 17024 (1,5:1), y el cuadro negro quedaba dentro de
la consola. v22x amplió los límites a todo el mapa (25472 x 31360, más alto que ancho) y el cuadro sobresalía por arriba,
con la ciudad en lo alto.
- bj_mapInitialCameraBounds y los límites iniciales vuelven a los de Swamped (arriba 9728): título, intro, tutorial y
  tienda, que están en la franja norte de Swamped.
- Nuevo rect Arena_Camara, sólo la ciudad y apaisado como el de Swamped: X -8192..7936, Y 12288..23040 (16128 x 10752,
  1,5:1, centrado en X -128), menos los márgenes de cámara. Lo usan los tres regresos a la partida: Title_Partida,
  Shop_Cerrar y Cua_MuestraFin.
Uso: v22y.py ENTRADA.j SALIDA.j [prueba]
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
prueba = len(sys.argv) > 3 and sys.argv[3] == 'prueba'
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:90])
    src = src.replace(viejo, nuevo)


cambia('24064.0 - GetCameraMargin(CAMERA_MARGIN_TOP)', '9728.0 - GetCameraMargin(CAMERA_MARGIN_TOP)', 3)
assert src.startswith('globals\n')
src = 'globals\n' + U('    // v22y: límites de cámara de la partida (la ciudad, apaisados como los de Swamped).\n') + '    rect Arena_Camara = null\n' + src[len('globals\n'):]
ini = ('    set bj_mapInitialCameraBounds = Rect(-13440.0 + GetCameraMargin(CAMERA_MARGIN_LEFT), -7296.0 + '
       'GetCameraMargin(CAMERA_MARGIN_BOTTOM), 12032.0 - GetCameraMargin(CAMERA_MARGIN_RIGHT), 9728.0 - '
       'GetCameraMargin(CAMERA_MARGIN_TOP))\n')
cambia(ini, ini + '    set Arena_Camara = Rect(-8192.0 + GetCameraMargin(CAMERA_MARGIN_LEFT), 12288.0 + '
       'GetCameraMargin(CAMERA_MARGIN_BOTTOM), 7936.0 - GetCameraMargin(CAMERA_MARGIN_RIGHT), 23040.0 - '
       'GetCameraMargin(CAMERA_MARGIN_TOP))\n')
for f in ('function Title_Partida ', 'function Shop_Cerrar ', 'function Cua_MuestraFin '):
    i = src.index(f)
    fin = src.index('\nendfunction', i)
    assert src[i:fin].count('call SetCameraBoundsToRect(bj_mapInitialCameraBounds)') == 1, f
    src = src[:i] + src[i:fin].replace('SetCameraBoundsToRect(bj_mapInitialCameraBounds)',
                                       'SetCameraBoundsToRect(Arena_Camara)') + src[fin:]
assert src.count('SetCameraBoundsToRect(Arena_Camara)') == 3
if prueba:
    n = src.count('lat\\\\v22x-')
    assert n > 0
    cambia('lat\\\\v22x-', 'lat\\\\v22y-', n)
    cambia('v22x-don.txt', 'v22y-don.txt', src.count('v22x-don.txt'))
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v22y', 'prueba' if prueba else 'normal', len(src.splitlines()), 'líneas')
