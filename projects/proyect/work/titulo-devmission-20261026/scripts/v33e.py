"""v33e (07/12/2026), sobre v33d. Causa del cierre en el mapa 2 (Ciudadela): las piezas de la interfaz (cuadros de
misión, tarjetas de armas, etc.) se colocan desde el ojo de la cámara, 1597 más al sur que el objetivo. La cámara de la
Ciudadela baja hasta Y -31488 y el mapa acaba en -31744: al acercarse al sur, el ojo y las piezas salían del mapa
(primero desaparecían los cuadros, Leon) y SetUnitX/SetUnitY fuera de los límites cierra el juego. Igual en VP (3),
Arena de Grom (7) y la Torre (13).

Arreglo: UI_PonerYa y UI_Tick no sacan ninguna pieza de GetWorldBounds (margen 64). Cerca del borde sur la interfaz
queda pegada al borde (fuera de sitio), pero el juego no se cierra.

Uso: v33e.py J_ENTRADA J_SALIDA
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


cambia('\nendglobals\n', '\n// v33e: límites del mundo para las piezas de la interfaz.\nreal UI_MinX = 0.\nreal UI_MaxX = 0.\nreal UI_MinY = 0.\nreal UI_MaxY = 0.\nendglobals\n')
cambia('''			set s__WorldBounds_centerX=R2I(( s__WorldBounds_maxX + s__WorldBounds_minX ) / 2)''', '''			set UI_MinX = s__WorldBounds_minX + 64.
			set UI_MaxX = s__WorldBounds_maxX - 64.
			set UI_MinY = s__WorldBounds_minY + 64.
			set UI_MaxY = s__WorldBounds_maxY - 64.
			set s__WorldBounds_centerX=R2I(( s__WorldBounds_maxX + s__WorldBounds_minX ) / 2)''')
FIJA = '''    // v33e: nunca fuera del mapa (SetUnitX/SetUnitY fuera de los límites cierra el juego; ojo al sur en la Ciudadela).
    if x < UI_MinX then
        set x = UI_MinX
    elseif x > UI_MaxX then
        set x = UI_MaxX
    endif
    if y < UI_MinY then
        set y = UI_MinY
    elseif y > UI_MaxY then
        set y = UI_MaxY
    endif
'''
cambia('''        return
    endif
    call MoveLocation(UserInterface___DummyLoc, x, y)
    call SetUnitX(u, x)
    call SetUnitY(u, y)
    call SetUnitFlyHeight(u, z - GetLocationZ(UserInterface___DummyLoc), 0)''', '''        return
    endif
''' + FIJA + '''    call MoveLocation(UserInterface___DummyLoc, x, y)
    call SetUnitX(u, x)
    call SetUnitY(u, y)
    call SetUnitFlyHeight(u, z - GetLocationZ(UserInterface___DummyLoc), 0)''')
cambia('''            set y = s__VECTOR3_y[e] + UIP_Y0[k] + (UIP_Y1[k] - UIP_Y0[k]) * a
            call MoveLocation(UserInterface___DummyLoc, x, y)''', '''            set y = s__VECTOR3_y[e] + UIP_Y0[k] + (UIP_Y1[k] - UIP_Y0[k]) * a
''' + FIJA.replace('\n    ', '\n            ').replace('    // v33e', '            // v33e', 1) + '''            call MoveLocation(UserInterface___DummyLoc, x, y)''')
Path(J_OUT).write_text(src, encoding='latin-1')
print('v33e ok: piezas de la interfaz dentro del mapa')
