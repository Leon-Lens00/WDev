#!/usr/bin/env python3
"""v29x (01/12/2026): temblor por script (cámara e interfaz juntas) en la R del Tauren y la de Ivan, sobre v29w.

Uso: v29x.py ENTRADA.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')
assert 'v29w' in src and 'v29x' not in src and 'Cop_Erupcion' in src
PRUEBA = 'function Reg takes string s returns nothing' in src


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:200])
    src = src.replace(viejo, nuevo)


def funcion(nombre):
    m = re.search(r'^( *)function ' + re.escape(nombre) + r' takes[^\n]*\n', src, re.M)
    assert m, nombre
    fin = src.index('\n' + m.group(1) + 'endfunction\n', m.end() - 1) + len(m.group(1)) + len('endfunction\n') + 1
    return src[m.start():fin]


def cambia_en(nombre, viejo, nuevo, veces=1):
    global src
    f = funcion(nombre)
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(f) == 1 and f.count(viejo) == veces, (nombre, f.count(viejo), viejo[:120])
    src = src.replace(f, f.replace(viejo, nuevo))


def antes_funcion(nombre, texto):
    global src
    f = funcion(nombre)
    assert src.count(f) == 1
    src = src.replace(f, U(texto) + '\n' + f)


def pon(nombre, nuevo):
    global src
    f = funcion(nombre)
    assert src.count(f) == 1 and nuevo.startswith('function ' + nombre + ' takes') and nuevo.endswith('endfunction\n')
    src = src.replace(f, U(nuevo))


def quita(nombre, comentario):
    """Quita la función y su comentario de cabecera (texto exacto)."""
    global src
    f = funcion(nombre)
    bloque = U(comentario) + f + '\n'
    assert src.count(bloque) == 1, nombre
    src = src.replace(bloque, '')



REG = (lambda s: '    call Reg(' + s + ')\n') if PRUEBA else (lambda s: '')

# Temblor por script (cámara lógica e interfaz juntas, como Ytx_Temblor) en lugar del ruido nativo de cámara, que
# mueve la cámara real y deja la interfaz proyectada descuadrada.
cambia('integer Eq_N = 0\n', '')
antes_funcion('Cop_EstadosTick', r'''// v29x: temblor por script para las copias (como Ytx_Temblor, que va más abajo): los jugadores con el héroe a menos de
// r tiemblan m durante t s; FollowCamera lo aplica y lo quita al acabar (Ytx_SacFin).
function Cop_Temblor takes real x, real y, real r, real m, real t returns nothing
    local integer j = 0
    loop
        exitwhen j > 7
        if Game_Hero[j] != null and IsUnitInRangeXY(Game_Hero[j], x, y, r) then
            set Sacude_Mag[j] = RMaxBJ(Sacude_Mag[j], m)
            set Ytx_SacFin[j] = RMaxBJ(Ytx_SacFin[j], TimerGetElapsed(s__RapidPair_clock) + t)
        endif
        set j = j + 1
    endloop
endfunction
''')
cambia_en('Cop_T24', '''        set Eq_N = Eq_N - 1
        if Eq_N <= 0 then
            set Eq_N = 0
            set j = 0
            loop
                exitwhen j >= 12
                call CameraClearNoiseForPlayer(Player(j))
                set j = j + 1
            endloop
        endif
''', '')
# Temblor fuerte cuando caen los espíritus (paso ~265) y el Tauren gigante (282).
cambia_en('Cop_T24', '''    if Cop_K[i] == 282 then
''', '''    if Cop_K[i] == 262 then
        call Cop_Temblor(cx, cy, r + 1000., 7., 0.6)
    endif
    if Cop_K[i] == 282 then
        call Cop_Temblor(cx, cy, r + 1500., 12., 0.8)
''')
cambia('// 8 fisuras radiales. Ruido de cámara para los jugadores cerca (Eq_N terremotos activos).\n',
       '// 8 fisuras radiales. v29x: temblor por script (Cop_Temblor) suave todo el rato y fuerte en las caídas.\n')
cambia_en('Cop_Bombardeo', '''        set Eq_N = Eq_N + 1
        set k = 0
        loop
            exitwhen k >= 12
            if Game_Hero[k] != null then
                if ( GetUnitX(Game_Hero[k]) - Cop_PX ) * ( GetUnitX(Game_Hero[k]) - Cop_PX ) + ( GetUnitY(Game_Hero[k]) - Cop_PY ) * ( GetUnitY(Game_Hero[k]) - Cop_PY ) < 6250000. then
                    call CameraSetEQNoiseForPlayer(Player(k), 3.)
                endif
            endif
            set k = k + 1
        endloop
''', '''        // v29x: temblor suave por script los 10 s (antes ruido nativo de cámara, que descuadraba la interfaz).
        call Cop_Temblor(Cop_PX, Cop_PY, 2500., 3., 9.)
''')
cambia_en('Cop_Bombardeo', '    // v29w: el terremoto (10 s en 1500): sello de tierra, rocas, Tauren gigante y ruido de cámara.\n',
          '    // v29w: el terremoto (10 s en 1500): sello de tierra, rocas, Tauren gigante y temblor.\n')

# R de Ivan (Twilight's Eve): mismo cambio.
pon('Ivan_Ruido', '''function Ivan_Ruido takes force f, boolean on returns nothing
    local integer p = 0
    loop
        exitwhen p > 7
        if IsPlayerInForce(Player(p), f) then
            // v29x: temblor por script (cámara e interfaz juntas) en lugar del ruido nativo de cámara.
            if on then
                set Sacude_Mag[p] = RMaxBJ(Sacude_Mag[p], 8.)
                set Ytx_SacFin[p] = TimerGetElapsed(s__RapidPair_clock) + 30.
            else
                set Sacude_Mag[p] = 0.
                set Ytx_SacFin[p] = 0.
            endif
        endif
        set p = p + 1
    endloop
endfunction
''')
assert 'CameraSetEQNoise' not in src and 'CameraClearNoise' not in src and 'CameraSetSourceNoise' not in src
if PRUEBA:
    cambia('call PreloadGenEnd("lat\\\\v29w-1.txt")', 'call PreloadGenEnd("lat\\\\v29x-1.txt")')
    cambia('call Reg("inicio v29w-prueba")', 'call Reg("inicio v29x-prueba")')

src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v29x listo', 'prueba' if PRUEBA else 'normal')
