"""v33f (07/12/2026), sobre v33e. v33e sólo limitaba UI_PonerYa y UI_Tick y siguió cerrando al llegar al borde sur de la
Ciudadela (Leon). Quedaban fuera del mundo otras piezas colocadas desde la cámara: las unidades soporte de los textos
(s__UIText_update, cuadros de misión), las imágenes y botones (s__Camera_win2World) y el diálogo (también por
win2World). Aquí se limitan a GetWorldBounds − 64 en s__Camera_win2World, s__UIText_update y UserInterface_GetTerrainZ.

Uso: v33f.py J_ENTRADA J_SALIDA
"""
import sys
from pathlib import Path

J_IN, J_OUT = sys.argv[1:3]
src = Path(J_IN).read_text(encoding='latin-1')


def cambia(viejo, nuevo, n=1):
    global src
    viejo, nuevo = viejo.encode('utf-8').decode('latin-1'), nuevo.encode('utf-8').decode('latin-1')
    assert src.count(viejo) == n, (src.count(viejo), viejo[:80])
    src = src.replace(viejo, nuevo)


def fija(vx, vy, sangria):
    s = sangria
    return (f'{s}// v33f: nunca fuera del mapa.\n'
            f'{s}if UI_MaxX > UI_MinX then\n'
            f'{s}    if {vx} < UI_MinX then\n{s}        set {vx} = UI_MinX\n{s}    elseif {vx} > UI_MaxX then\n{s}        set {vx} = UI_MaxX\n{s}    endif\n'
            f'{s}    if {vy} < UI_MinY then\n{s}        set {vy} = UI_MinY\n{s}    elseif {vy} > UI_MaxY then\n{s}        set {vy} = UI_MaxY\n{s}    endif\n'
            f'{s}endif\n')


# Imágenes, botones y diálogo: el punto que devuelve win2World ya queda dentro.
cambia('''            set s__VECTOR3_z[Output]=s__VECTOR3_z[s__Camera_eye[this]] + s__VECTOR3_z[s__Camera_axisZ[this]] * Range + X * s__VECTOR3_z[s__Camera_axisX[this]] * SCREEN_WIDTH * Range + Y * s__VECTOR3_z[s__Camera_axisY[this]] * SCREEN_HEIGHT * Range
            return Output''', '''            set s__VECTOR3_z[Output]=s__VECTOR3_z[s__Camera_eye[this]] + s__VECTOR3_z[s__Camera_axisZ[this]] * Range + X * s__VECTOR3_z[s__Camera_axisX[this]] * SCREEN_WIDTH * Range + Y * s__VECTOR3_z[s__Camera_axisY[this]] * SCREEN_HEIGHT * Range
''' + fija('s__VECTOR3_x[Output]', 's__VECTOR3_y[Output]', '            ') + '''            return Output''')
# Textos (unidad soporte de cada texttag).
cambia('''    set y = s__VECTOR3_y[e] + UTX_Y0[this] + (UTX_Y1[this] - UTX_Y0[this]) * a
    call MoveLocation(UserInterface___DummyLoc, x, y)
    call SetUnitX(s__UIText_dummy[this], x)''', '''    set y = s__VECTOR3_y[e] + UTX_Y0[this] + (UTX_Y1[this] - UTX_Y0[this]) * a
''' + fija('x', 'y', '    ') + '''    call MoveLocation(UserInterface___DummyLoc, x, y)
    call SetUnitX(s__UIText_dummy[this], x)''')
# Altura del terreno: nunca consultar fuera del mapa.
cambia('''    function UserInterface_GetTerrainZ takes real x,real y returns real
        call MoveLocation(UserInterface___DummyLoc, x, y)''', '''    function UserInterface_GetTerrainZ takes real x,real y returns real
''' + fija('x', 'y', '        ') + '''        call MoveLocation(UserInterface___DummyLoc, x, y)''')
Path(J_OUT).write_text(src, encoding='latin-1')
print('v33f ok: textos, imágenes, botones y diálogo dentro del mapa')
