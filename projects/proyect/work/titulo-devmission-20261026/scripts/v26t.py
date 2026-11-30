#!/usr/bin/env python3
"""v26t (27/11/2026), sobre v26s: presentación del jefe con 3 unidades por jugador.

Leon: "ese numero de unidades en la presentacion de jefe esta mal, las rafagas y fondo y otros detalles debe ser un solo
modelo unidad en lugar de estar compuesto de varias, unidades en las letras y modelo de boss que eso si diferentes
unidades ya que cambia en cada presentacion".
- Fondo, 28 ráfagas, franja, WARNING y 5 rayos pasan a ser un solo modelo ('upjF', JefePresFondo.mdx de
  jefe_fondo_v26t.py) con la animación que antes hacía JefePres_Poner grabada en su secuencia. El código sólo lo crea,
  lo coloca delante de la cámara (961, 432 a 380, como el fondo) y lo muestra a su jugador.
- Por jugador quedan 3 unidades en la presentación (fondo, nombre y jefe) más las 2 de la barra: 20 con 4 jugadores
  (antes 160; en v26s, 8 nuevas más 144 reutilizadas).
- Se quita lo de v26s para reutilizar las 36 piezas (JefePres_Crear, JefePres_Preparar, JefePres_Mostrar y la
  llamada en Dlg_Abrir); JefePres_Fin vuelve a borrar todo.
- Las ráfagas ya no se sortean en cada presentación (van en el modelo); el jefe pasa por delante de la franja y los
  rayos donde se tocan (antes iba detrás), porque el modelo entero está a la profundidad del fondo.
Uso: v26t.py ENTRADA_V26S.j SALIDA.j   (normal, intro-original, prueba, lan, jugadores, jugadores-registro)
"""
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


def funcion(nombre, nueva):
    """Sustituye la función entera (de 'function nombre takes' a su endfunction)."""
    global src
    cab = 'function %s takes' % nombre
    assert src.count(cab) == 1, nombre
    i = src.index(cab)
    f = src.index('\nendfunction\n', i) + len('\nendfunction\n')
    src = src[:i] + U(nueva) + src[f:]


# Lo de v26s para reutilizar piezas: fuera.
i = src.index(U('// v26s: piezas fijas de la presentación de un jugador'))
f = src.index('function JefePres_Frena takes real u returns real\n')
assert src[i:f].count('function ') == 3
src = src[:i] + src[f:]
cambia('''    // v26s: piezas de la presentación del jefe, mientras se habla (no en el primer jefe).
    call ExecuteFunc("JefePres_Preparar")
''', '')

funcion('JefePres_Iniciar', '''function JefePres_Iniciar takes nothing returns nothing
    local integer p = 0
    local integer b
    // v23j: modelo y nombre del jefe de la raza ('yp' r k, 'YN' r k).
    local integer id = 'yp00' + JefePres_Raza * 256 + JefePres_N - 1
    local integer nombre = 'YN00' + JefePres_Raza * 256 + JefePres_N - 1
    if JefePres_Reloj == null then
        set JefePres_Reloj = CreateTimer()
    endif
    call JefePres_Medidas()
    set JefePres_Activa = true
    set JefePres_Anim = false
    set JefePres_Trueno = false
    loop
        exitwhen p > 11
        if HealthBars__Bound[p] then
            set b = p * 48
            // v26t: fondo, ráfagas, franja, WARNING y rayos en un solo modelo con su animación (JefePresFondo.mdx,
            // 1 unidad = 1 px a la profundidad 380); empieza al crearlo, a la vez que JefePres_Reloj.
            set JefePres_Pieza[b] = JefePres_Dummy('upjF', 0, 0., 0., 0., 270.)
            call SetUnitScale(JefePres_Pieza[b], 0.544 / 718.18930543 * 380., 0.544 / 718.18930543 * 380., 0.544 / 718.18930543 * 380.)
            call SetUnitAnimationByIndex(JefePres_Pieza[b], 0)
            set JefePres_Pieza[b + 3] = JefePres_Dummy('uidb', nombre, 960., 120., 200., 270.)
            set JefePres_Pieza[b + 4] = JefePres_Dummy(id, 0, 0., 0., 0., 0.)
            call SetUnitScale(JefePres_Pieza[b + 4], JefePres_Escala[JefePres_N], JefePres_Escala[JefePres_N], JefePres_Escala[JefePres_N])
        endif
        set p = p + 1
    endloop
    call TimerStart(JefePres_Reloj, 3.35, false, function JefePres_Fin)
endfunction
''')

cambia('''        if JefePres_Pieza[i] != null then
            // v26s: el nombre (3) y el jefe (4) se borran; las fijas se ocultan para la siguiente.
            if ModuloInteger(i, 48) == 3 or ModuloInteger(i, 48) == 4 then
                call RemoveUnit(JefePres_Pieza[i])
                set JefePres_Pieza[i] = null
            else
                call SetUnitVertexColor(JefePres_Pieza[i], 0, 0, 0, 0)
                call ShowUnit(JefePres_Pieza[i], false)
            endif
        endif
''', '''        if JefePres_Pieza[i] != null then
            call RemoveUnit(JefePres_Pieza[i])
            set JefePres_Pieza[i] = null
        endif
''')

funcion('JefePres_Poner', '''function JefePres_Poner takes integer p, integer cam returns nothing
    local integer b = p * 48
    local integer a
    local real t
    local real x
    if not JefePres_Activa or JefePres_Pieza[b] == null then
        return
    endif
    set t = TimerGetElapsed(JefePres_Reloj)
    // v26t: el fondo (fondo, ráfagas, franja, WARNING y rayos) se anima solo; aquí sólo sigue a la cámara.
    call HealthBars__Place(JefePres_Pieza[b], cam, 961., 432.323669, 380.)
    call JefePres_Alfa(p, JefePres_Pieza[b], 255, true)
    // Nombre: entra desde la izquierda, deriva a la derecha y sale por la izquierda (la franja del modelo va con él).
    if t < 2.98 then
        set x = -560. + 1074. * JefePres_Frena((t - 0.50) / 0.15) + 25. * RMaxBJ(0., t - 0.65)
    else
        set x = 572.25 - 1132.25 * JefePres_Acelera((t - 2.98) / 0.30)
    endif
    call HealthBars__Place(JefePres_Pieza[b + 3], cam, x, 418., 200.)
    set a = 0
    if t >= 0.50 and t < 3.28 then
        set a = 255
    endif
    call JefePres_Alfa(p, JefePres_Pieza[b + 3], a, false)
    // Jefe: entra desde la derecha, deriva a la izquierda y sale por la derecha.
    if t < 2.98 then
        set x = 2260. - 780. * JefePres_Frena((t - 0.50) / 0.15) - 48. * RMaxBJ(0., t - 0.65)
    else
        set x = 1368.16 + 891.84 * JefePres_Acelera((t - 2.98) / 0.30)
    endif
    call HealthBars__Place(JefePres_Pieza[b + 4], cam, x + JefePres_OX[JefePres_N], JefePres_OY[JefePres_N], 260.)
    call JefePres_Alfa(p, JefePres_Pieza[b + 4], a, false)
endfunction
''')

# Precarga: el modelo nuevo (como las piezas de antes).
cambia('''            call RemoveUnit(JefePres_Dummy('uidg', 'DP00' + i, 100., 100., 300., 270.))
        endif
        set i = i + 1
    endloop
''', '''            call RemoveUnit(JefePres_Dummy('uidg', 'DP00' + i, 100., 100., 300., 270.))
        endif
        set i = i + 1
    endloop
    // v26t: fondo de la presentación en un modelo.
    call RemoveUnit(JefePres_Dummy('upjF', 0, 0., 0., 0., 270.))
''')
assert 'JefePres_Crear' not in src and 'JefePres_Preparar' not in src and 'JefePres_Mostrar' not in src
assert 'JefePres_RL[' not in src.split('function JefePres_Iniciar')[1].split('endfunction')[0]

var = ''
if 'call Reg("inicio v26s-prueba")' in src:
    cambia('call PreloadGenEnd("lat\\\\v26s-1.txt")', 'call PreloadGenEnd("lat\\\\v26t-1.txt")')
    cambia('call Reg("inicio v26s-prueba")', 'call Reg("inicio v26t-prueba")')
    var = '(prueba)'
elif 'call Reg("inicio v26s-lan")' in src:
    cambia('"lat\\\\v26s-lan-j"', '"lat\\\\v26t-lan-j"')
    cambia('call Reg("inicio v26s-lan")', 'call Reg("inicio v26t-lan")')
    var = '(lan)'
elif 'call Reg("inicio v26s-jugadores-registro")' in src:
    cambia('"lat\\\\v26s-registro-j"', '"lat\\\\v26t-registro-j"')
    cambia('call Reg("inicio v26s-jugadores-registro")', 'call Reg("inicio v26t-jugadores-registro")')
    var = '(jugadores-registro)'
else:
    assert 'function Reg takes string s returns nothing' not in src
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v26t: presentación del jefe con un modelo de fondo', var)
