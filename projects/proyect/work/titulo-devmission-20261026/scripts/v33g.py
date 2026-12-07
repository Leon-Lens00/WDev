"""v33g (07/12/2026), sobre v33f. Petición de Leon: cuando una pieza de la interfaz tenga que limitarse al borde del
mapa (v33e/v33f), no se ve descuadrada: se oculta y vuelve a verse cuando ya cabe en su sitio.

Cómo, sin chocar con el resto de ocultados: las piezas se ocultan con escala 0 (Hud_Ver), ShowUnit, alfa o
SetTextTagVisibility en otras funciones (fin de mapa, habilidad de ocultar, tienda, diálogo...). Aquí no se toca nada de
eso: la pieza limitada sólo se sube a 5000 de altura (el mismo método que UI_Off) en esa colocación. En la siguiente
colocación dentro del mapa vuelve a su altura. Así el estado visible/oculto de cada sistema sigue igual.

- UI_PonerYa y UI_Tick (cuadros, barras, iconos): altura 5000 si se limitó.
- s__UIText_update (textos): el texttag sube 5000 sobre su unidad soporte.
- s__Camera_win2World (imágenes, botones, diálogo y retratos): el punto devuelto sube 5000.
Los cuatro bordes del mundo (sur, norte, este y oeste) se tratan igual (margen 64).

Uso: v33g.py J_ENTRADA J_SALIDA
"""
import re
import sys
from pathlib import Path

J_IN, J_OUT = sys.argv[1:3]
src = Path(J_IN).read_text(encoding='latin-1')


def cambia(viejo, nuevo, n=1):
    global src
    viejo, nuevo = viejo.encode('utf-8').decode('latin-1'), nuevo.encode('utf-8').decode('latin-1')
    assert src.count(viejo) == n, (src.count(viejo), viejo[:80])
    src = src.replace(viejo, nuevo)


cambia('\nreal UI_MinX = 0.\n', '\nreal UI_MinX = 0.\n// v33g: la última colocación tuvo que limitarse al borde del mapa.\nboolean UI_Fuera = false\n')

# Cada bloque de límite de v33e/v33f marca UI_Fuera al recortar.
patron = re.compile(r'(?P<s>[ \t]*)if (?P<x>\S+) < UI_MinX then\n(?P=s)    set (?P=x) = UI_MinX\n'
                    r'(?P=s)elseif (?P=x) > UI_MaxX then\n(?P=s)    set (?P=x) = UI_MaxX\n(?P=s)endif\n'
                    r'(?P=s)if (?P<y>\S+) < UI_MinY then\n(?P=s)    set (?P=y) = UI_MinY\n'
                    r'(?P=s)elseif (?P=y) > UI_MaxY then\n(?P=s)    set (?P=y) = UI_MaxY\n(?P=s)endif\n')


def marca(m):
    s, x, y = m['s'], m['x'], m['y']
    return (f'{s}if {x} < UI_MinX then\n{s}    set {x} = UI_MinX\n{s}    set UI_Fuera = true\n'
            f'{s}elseif {x} > UI_MaxX then\n{s}    set {x} = UI_MaxX\n{s}    set UI_Fuera = true\n{s}endif\n'
            f'{s}if {y} < UI_MinY then\n{s}    set {y} = UI_MinY\n{s}    set UI_Fuera = true\n'
            f'{s}elseif {y} > UI_MaxY then\n{s}    set {y} = UI_MaxY\n{s}    set UI_Fuera = true\n{s}endif\n')


src, n = patron.subn(marca, src)
assert n == 5, n  # UI_PonerYa, UI_Tick, win2World, UIText_update, GetTerrainZ
src, k = re.subn(r'(?m)^([ \t]*)(// v33[ef]: nunca fuera del mapa)', r'\1set UI_Fuera = false\n\1\2', src)
assert k == 5, k
# GetTerrainZ no oculta nada: no debe dejar UI_Fuera cambiado para la pieza siguiente.
cambia('''    function UserInterface_GetTerrainZ takes real x,real y returns real
        set UI_Fuera = false
''', '''    function UserInterface_GetTerrainZ takes real x,real y returns real
''')
i = src.index('function UserInterface_GetTerrainZ takes')
j = src.index('endfunction', i)
src = src[:i] + src[i:j].replace('                set UI_Fuera = true\n', '') + src[j:]

# Ocultar lo limitado.
cambia('''    call SetUnitX(u, x)
    call SetUnitY(u, y)
    call SetUnitFlyHeight(u, z - GetLocationZ(UserInterface___DummyLoc), 0)''', '''    call SetUnitX(u, x)
    call SetUnitY(u, y)
    if UI_Fuera then
        // v33g: limitada al borde: fuera de la vista hasta que quepa.
        call SetUnitFlyHeight(u, 5000., 0)
    else
        call SetUnitFlyHeight(u, z - GetLocationZ(UserInterface___DummyLoc), 0)
    endif''')
cambia('''            call SetUnitFlyHeight(u, s__VECTOR3_z[e] + UIP_Z0[k] + (UIP_Z1[k] - UIP_Z0[k]) * a - GetLocationZ(UserInterface___DummyLoc), 0)''',
       '''            if UI_Fuera then
                // v33g: limitada al borde: fuera de la vista hasta que quepa.
                call SetUnitFlyHeight(u, 5000., 0)
            else
                call SetUnitFlyHeight(u, s__VECTOR3_z[e] + UIP_Z0[k] + (UIP_Z1[k] - UIP_Z0[k]) * a - GetLocationZ(UserInterface___DummyLoc), 0)
            endif''')
cambia('''    call SetTextTagPosUnit(s__UIText_text[this], s__UIText_dummy[this], ( s__VECTOR3_z[e] + UTX_Z0[this] + (UTX_Z1[this] - UTX_Z0[this]) * a - GetLocationZ(UserInterface___DummyLoc) ) - 14.8)''',
       '''    if UI_Fuera then
        // v33g: limitado al borde: fuera de la vista hasta que quepa.
        call SetTextTagPosUnit(s__UIText_text[this], s__UIText_dummy[this], 5000.)
    else
        call SetTextTagPosUnit(s__UIText_text[this], s__UIText_dummy[this], ( s__VECTOR3_z[e] + UTX_Z0[this] + (UTX_Z1[this] - UTX_Z0[this]) * a - GetLocationZ(UserInterface___DummyLoc) ) - 14.8)
    endif''')
cambia('''            endif
            return Output''', '''            endif
            if UI_Fuera then
                // v33g: limitado al borde: el punto sube fuera de la vista (imágenes, botones, diálogo).
                set s__VECTOR3_z[Output] = s__VECTOR3_z[Output] + 5000.
            endif
            return Output''')
Path(J_OUT).write_text(src, encoding='latin-1')
print('v33g ok: piezas limitadas al borde se ocultan hasta que caben')
