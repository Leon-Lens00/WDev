#!/usr/bin/env python3
"""v22z (23/11/2026): la cámara de la partida dentro de la ciudad.

Leon con v22y: "mejoro pero la camara se fue a otro lado" (minimapa ya bien; recuadro blanco debajo del minimapa, vista
negra). La cámara del héroe es SetCameraTargetController(Camera_DummyUnit, x, y): la unidad auxiliar está en (0, 0),
en Swamped, y el desplazamiento es la posición del héroe. Con v22x los límites de cámara incluían (0, 0); con
Arena_Camara (v22y, sólo la ciudad) la unidad queda fuera de los límites y la cámara se queda fuera.
- Title_Partida lleva las unidades auxiliares de cámara al centro de la ciudad (-128, 17728) antes de poner
  Arena_Camara (posición sincronizada; la tormenta también las sigue, ahora en la ciudad y no en Swamped).
- applyCameraForPlayer resta la posición de la unidad al desplazamiento (en (0, 0), como antes, no cambia nada).
  La calibración de altura de la partida (ConversationUI___CalibrateCamera, 0,3 s después) ya la mide en la ciudad.
Uso: v22z.py ENTRADA.j SALIDA.j [prueba]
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


cambia('call SetCameraTargetController(Camera_DummyUnit[GetPlayerId(p)], s__VECTOR3_x[s__Camera_at[this]], '
       's__VECTOR3_y[s__Camera_at[this]], false)',
       'call SetCameraTargetController(Camera_DummyUnit[GetPlayerId(p)], s__VECTOR3_x[s__Camera_at[this]] - '
       'GetUnitX(Camera_DummyUnit[GetPlayerId(p)]), s__VECTOR3_y[s__Camera_at[this]] - '
       'GetUnitY(Camera_DummyUnit[GetPlayerId(p)]), false)')
cambia('''function Title_Partida takes nothing returns nothing
    local integer s
    call ExecuteFunc("Shop_Construir")
    call SetCameraBoundsToRect(Arena_Camara)
''', '''function Title_Partida takes nothing returns nothing
    local integer s
    local integer k = 0
    call ExecuteFunc("Shop_Construir")
    // v22z: la unidad de la cámara del héroe dentro de los límites de la ciudad.
    loop
        exitwhen k > 11
        if Camera_DummyUnit[k] != null then
            call SetUnitX(Camera_DummyUnit[k], -128.)
            call SetUnitY(Camera_DummyUnit[k], 17728.)
        endif
        set k = k + 1
    endloop
    call SetCameraBoundsToRect(Arena_Camara)
''')
if prueba:
    n = src.count('lat\\\\v22y-')
    assert n > 0
    cambia('lat\\\\v22y-', 'lat\\\\v22z-', n)
    cambia('v22y-don.txt', 'v22z-don.txt', src.count('v22y-don.txt'))
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v22z', 'prueba' if prueba else 'normal', len(src.splitlines()), 'líneas')
