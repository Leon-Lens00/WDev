#!/usr/bin/env python3
"""v31o (05/12/2026), sobre v31n: interfaz más ligera para el intérprete (diag13: ~87.000 entradas a funciones/s).
- HealthBars__Place y s__UIText_update proyectan en línea con la base de la cámara: sin s__Camera_win2World,
  sin VECTOR3 allocate/deallocate y sin UserInterface_GetTerrainZ (6 funciones -> 1 por pieza).
- s__UIText_setPosition sólo guarda la posición: s__UIText_updateAll la aplica en la misma pasada de 0,01 s
  (antes cada texto se colocaba dos veces por pasada).
- EvoH_Esc sin RMinBJ.
- La guía detiene su reloj cuando no hay fundidos y lo reanuda al salir alguien.
Uso: v31o.py ENTRADA.j SALIDA.j
"""
import sys
src = open(sys.argv[1], encoding='latin-1').read()
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
def cambia(v, n):
    global src
    assert src.count(v) == 1, (src.count(v), v[:120])
    src = src.replace(v, n)
P = '''    local integer v= s__Camera_win2World(cam,( px - 961. ) / 718.18930543 , ( 432.323669 - py ) / 387.73819261 , range)
    call SetUnitX(u, s__VECTOR3_x[v])
    call SetUnitY(u, s__VECTOR3_y[v])
    call SetUnitFlyHeight(u, s__VECTOR3_z[v] - UserInterface_GetTerrainZ(s__VECTOR3_x[v] , s__VECTOR3_y[v]), 0)
    call s__VECTOR3_deallocate(v)
endfunction'''
def proy(cam, X, Y, R, fin):
    e = 's__Camera_eye[%s]' % cam
    a = 's__Camera_axisZ[%s]' % cam
    b = 's__Camera_axisX[%s]' % cam
    c = 's__Camera_axisY[%s]' % cam
    out = '    local real wx= %s * SCREEN_WIDTH * %s\n    local real wy= %s * SCREEN_HEIGHT * %s\n' % (X, R, Y, R)
    out += '    local real x= s__VECTOR3_x[%s] + s__VECTOR3_x[%s] * %s + wx * s__VECTOR3_x[%s] + wy * s__VECTOR3_x[%s]\n' % (e, a, R, b, c)
    out += '    local real y= s__VECTOR3_y[%s] + s__VECTOR3_y[%s] * %s + wx * s__VECTOR3_y[%s] + wy * s__VECTOR3_y[%s]\n' % (e, a, R, b, c)
    out += '    local real z= s__VECTOR3_z[%s] + s__VECTOR3_z[%s] * %s + wx * s__VECTOR3_z[%s] + wy * s__VECTOR3_z[%s]\n' % (e, a, R, b, c)
    out += '    call MoveLocation(UserInterface___DummyLoc, x, y)\n' + fin
    return out
cambia(P, proy('cam', '(( px - 961. ) / 718.18930543)', '(( 432.323669 - py ) / 387.73819261)', 'range',
    '    call SetUnitX(u, x)\n    call SetUnitY(u, y)\n    call SetUnitFlyHeight(u, z - GetLocationZ(UserInterface___DummyLoc), 0)\nendfunction'))
U = '''        function s__UIText_update takes integer this returns nothing
            local integer Pos= s__Camera_win2World(s__UIText_camera[this],s__UIText_minx[this] , s__UIText_maxy[this] , s__UIText_z[this])
            call SetUnitX(s__UIText_dummy[this], s__VECTOR3_x[Pos])
            call SetUnitY(s__UIText_dummy[this], s__VECTOR3_y[Pos])
            call SetTextTagPosUnit(s__UIText_text[this], s__UIText_dummy[this], ( s__VECTOR3_z[Pos] - UserInterface_GetTerrainZ(s__VECTOR3_x[Pos] , s__VECTOR3_y[Pos]) ) - 14.8)
            call s__VECTOR3_deallocate(Pos)
        endfunction'''
cambia(U, '        function s__UIText_update takes integer this returns nothing\n    local integer cam= s__UIText_camera[this]\n    local real r= s__UIText_z[this]\n'
    + proy('cam', 's__UIText_minx[this]', 's__UIText_maxy[this]', 'r',
    '    call SetUnitX(s__UIText_dummy[this], x)\n    call SetUnitY(s__UIText_dummy[this], y)\n    call SetTextTagPosUnit(s__UIText_text[this], s__UIText_dummy[this], ( z - GetLocationZ(UserInterface___DummyLoc) ) - 14.8)\n        endfunction'))
# Las locales deben ir antes de cualquier sentencia: en update las dos primeras locales usan sólo this (válido).
cambia('''            set s__UIText_minx[this]=minx
            set s__UIText_maxy[this]=maxy
            
            if s__UIText_displayed[this] then
                call s__UIText_update(this)
            endif''', '''            set s__UIText_minx[this]=minx
            set s__UIText_maxy[this]=maxy
            if s__UIText_displayed[this] and not UIT_EnReloj then
                call s__UIText_update(this)
            endif''')
# Con el reloj de la interfaz en marcha, s__UIText_updateAll coloca los textos visibles en cada pasada.
cambia('\n    call TimerStart(ConversationUI___Clock, 0.01, true, function ConversationUI___Tick)\n', '\n    call TimerStart(ConversationUI___Clock, 0.01, true, function ConversationUI___Tick)\n    set UIT_EnReloj = true\n')
src = src.replace('globals\n', 'globals\n    boolean UIT_EnReloj = false\n', 1)
cambia('    local real s = 0.5 * RMinBJ(w, h) * f\n    call Esc_Si(u, s, s, s)',
       '    local real s = h\n    if w < h then\n        set s = w\n    endif\n    set s = 0.5 * s * f\n    call Esc_Si(u, s, s, s)')
cambia('''function Guia_Tic takes nothing returns nothing
    local integer p = 0
    loop
        exitwhen p > 7
        if Guia_On[p] and Guia_F[p] < 1. then
            set Guia_F[p] = RMinBJ(1., Guia_F[p] + 0.02 / 0.3)
            call Guia_Ver(p)
        elseif not Guia_On[p] and Guia_F[p] > 0. then
            set Guia_F[p] = RMaxBJ(0., Guia_F[p] - 0.02 / 0.3)
            call Guia_Ver(p)
        endif
        set p = p + 1
    endloop
endfunction''', '''function Guia_Tic takes nothing returns nothing
    local integer p = 0
    local boolean mueve = false
    loop
        exitwhen p > 7
        if Guia_On[p] and Guia_F[p] < 1. then
            set Guia_F[p] = RMinBJ(1., Guia_F[p] + 0.02 / 0.3)
            call Guia_Ver(p)
            set mueve = true
        elseif not Guia_On[p] and Guia_F[p] > 0. then
            set Guia_F[p] = RMaxBJ(0., Guia_F[p] - 0.02 / 0.3)
            call Guia_Ver(p)
            set mueve = true
        endif
        set p = p + 1
    endloop
    // v31o: sin fundidos pendientes el reloj se detiene; Guia_Despierta lo reanuda.
    if not mueve then
        call PauseTimer(GetExpiredTimer())
    endif
endfunction
function Guia_Despierta takes nothing returns nothing
    if Guia_Reloj != null then
        call TimerStart(Guia_Reloj, 0.02, true, function Guia_Tic)
    endif
endfunction''')
cambia('    set Guia_On[p] = false\n    call Guia_Ver(p)\n    set Guia_Log', '    set Guia_On[p] = false\n    call Guia_Ver(p)\n    call ExecuteFunc("Guia_Despierta")\n    set Guia_Log')
cambia('''        if Guia_On[p] then
            set Guia_On[p] = false
            call Guia_Ver(p)
        endif
        set p = p + 1
    endloop
endfunction''', '''        if Guia_On[p] then
            set Guia_On[p] = false
            call Guia_Ver(p)
        endif
        set p = p + 1
    endloop
    call ExecuteFunc("Guia_Despierta")
endfunction''')
if crlf:
    src = src.replace('\n', '\r\n')
open(sys.argv[2], 'w', encoding='latin-1', newline='').write(src)
print('v31o ok')
