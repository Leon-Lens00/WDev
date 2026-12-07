#!/usr/bin/env python3
"""v32a (05/12/2026): núcleo nuevo de la interfaz (rework v32, paso 1). Sobre v31p.
Leon: "lo que vamos a conseguir sera ... optimizar lo mas posible este sistema"; modelo InventorySys (un reloj que
sólo coloca, lógica aparte).
- Registro de piezas por tabla propia (handle -> casilla, libre al salir de la lista): HealthBars__Place ya no coloca; guarda el destino como
  desfase respecto al ojo de la cámara (la orientación es fija, sólo cambia al llamar a updateAxisMatrix: UIC_Ver).
- UI_Tick, al final del reloj de 0,01 s: coloca cada pieza viva con ojo + desfase (sumas), interpolando entre el
  destino anterior y el nuevo. Una pieza que deja de recibir destino 8 pasadas sale de la lista (queda donde estaba,
  como antes).
- Textos (UIText): el mismo desfase e interpolación en setPosition / update.
- La interfaz por jugador (HB_Jugador) pasa de 100 a 20 veces por segundo, escalonada por jugador (p, p+5…); la
  interpolación la mantiene suave. Los contadores de tiempo de Evo, Misiones, Premio y Sup usan HB_Dt (0,05).
- Fuera del reloj (título, menús) o sin índice, colocación inmediata como en v31o. UI_Off (v31p) se respeta.
Uso: v32a.py ENTRADA.j SALIDA.j
"""
import re, sys
src = open(sys.argv[1], encoding='latin-1').read()
def cambia(v, n, veces=1):
    global src
    assert src.count(v) == veces, (src.count(v), v[:120])
    src = src.replace(v, n)
def funcion(cab):
    i = src.index(cab)
    j = src.index('endfunction\n', i) + len('endfunction\n')
    return i, j

G = ['hashtable UI_HT = InitHashtable()', 'integer UI_Libre = 0', 'integer UI_Max = 0', 'integer array UIP_Sig', 'integer UI_Pico = 0',
     'integer UI_T = 0', 'integer UI_N = 0', 'integer array UI_L', 'integer array UIP_Pos', 'unit array UIP_U',
     'integer array UIP_Cam', 'integer array UIP_Ver', 'integer array UIP_T0', 'integer array UIP_Per',
     'integer array UIP_St', 'real array UIP_Px', 'real array UIP_Py', 'real array UIP_R',
     'real array UIP_X0', 'real array UIP_Y0', 'real array UIP_Z0', 'real array UIP_X1', 'real array UIP_Y1',
     'real array UIP_Z1', 'integer array UIC_Ver', 'real UI_OX = 0.', 'real UI_OY = 0.', 'real UI_OZ = 0.',
     'real HB_Dt = 0.01', 'boolean array UTX_Ok', 'integer array UTX_Cam', 'integer array UTX_Ver',
     'integer array UTX_T0', 'integer array UTX_Per', 'integer array UTX_St', 'real array UTX_X0',
     'real array UTX_Y0', 'real array UTX_Z0', 'real array UTX_X1', 'real array UTX_Y1', 'real array UTX_Z1']
src = src.replace('globals\n', 'globals\n    // v32a: núcleo de interfaz (registro de piezas y textos).\n' + ''.join('    %s\n' % g for g in G), 1)

# Versión de orientación de cada cámara.
i, j = funcion('        function s__Camera_updateAxisMatrix takes integer this returns nothing\n')
f = src[i:j]
f = f.replace('            call s__MATRIX3_deallocate(mat)\n', '            call s__MATRIX3_deallocate(mat)\n            set UIC_Ver[this] = UIC_Ver[this] + 1\n')
assert 'UIC_Ver' in f
src = src[:i] + f + src[j:]

# Colocación.
i, j = funcion('function HealthBars__Place takes unit u,integer cam,real px,real py,real range returns nothing\n')
viejo = src[i:j]
assert 'UI_Off[UI_CamP[cam]]' in viejo
ya = viejo.replace('function HealthBars__Place takes', 'function UI_PonerYa takes')
nuevo = ya + r'''
function HealthBars__Place takes unit u,integer cam,real px,real py,real range returns nothing
    local integer h
    local integer k
    local real a
    local integer per
    if UI_Off[UI_CamP[cam]] then
        call SetUnitFlyHeight(u, 5000., 0)
        return
    endif
    if not UIT_EnReloj or u == null then
        call UI_PonerYa(u, cam, px, py, range)
        return
    endif
    set h = GetHandleId(u)
    set k = LoadInteger(UI_HT, 0, h)
    if k == 0 then
        if UI_Libre != 0 then
            set k = UI_Libre
            set UI_Libre = UIP_Sig[k]
        elseif UI_Max < 8000 then
            set UI_Max = UI_Max + 1
            set k = UI_Max
        else
            call UI_PonerYa(u, cam, px, py, range)
            return
        endif
        call SaveInteger(UI_HT, 0, h, k)
        set UIP_U[k] = u
        set UIP_Pos[k] = 0
    endif
    call UI_Desfase(cam, px, py, range)
    if UIP_Pos[k] == 0 or UI_T - UIP_St[k] > 8 or UIP_Cam[k] != cam or UIP_Ver[k] != UIC_Ver[cam] or RAbsBJ(px - UIP_Px[k]) > 300. or RAbsBJ(py - UIP_Py[k]) > 300. then
        set UIP_X0[k] = UI_OX
        set UIP_Y0[k] = UI_OY
        set UIP_Z0[k] = UI_OZ
        set UIP_T0[k] = UI_T - 10
        set UIP_Per[k] = 1
        if UIP_Pos[k] == 0 then
            set UI_L[UI_N] = k
            set UI_N = UI_N + 1
            set UIP_Pos[k] = UI_N
            if UI_N > UI_Pico then
                set UI_Pico = UI_N
            endif
        endif
    else
        // Desde lo que se ve ahora hasta el nuevo destino, en el tiempo que pasó desde el destino anterior.
        set a = I2R(UI_T - UIP_T0[k]) / I2R(UIP_Per[k])
        if a > 1. then
            set a = 1.
        endif
        set UIP_X0[k] = UIP_X0[k] + (UIP_X1[k] - UIP_X0[k]) * a
        set UIP_Y0[k] = UIP_Y0[k] + (UIP_Y1[k] - UIP_Y0[k]) * a
        set UIP_Z0[k] = UIP_Z0[k] + (UIP_Z1[k] - UIP_Z0[k]) * a
        set per = UI_T - UIP_St[k]
        if per < 1 then
            set per = 1
        elseif per > 6 then
            set per = 6
        endif
        set UIP_Per[k] = per
        set UIP_T0[k] = UI_T
    endif
    set UIP_X1[k] = UI_OX
    set UIP_Y1[k] = UI_OY
    set UIP_Z1[k] = UI_OZ
    set UIP_Cam[k] = cam
    set UIP_Ver[k] = UIC_Ver[cam]
    set UIP_Px[k] = px
    set UIP_Py[k] = py
    set UIP_R[k] = range
    set UIP_St[k] = UI_T
endfunction

// Al final de cada pasada de 0,01 s: sólo coloca (ojo + desfase interpolado).
function UI_Tick takes nothing returns nothing
    local integer i = UI_N - 1
    local integer k
    local integer cam
    local integer e
    local unit u
    local real a
    local real x
    local real y
    loop
        exitwhen i < 0
        set k = UI_L[i]
        set cam = UIP_Cam[k]
        set u = UIP_U[k]
        if UI_T - UIP_St[k] > 8 or UI_Off[UI_CamP[cam]] or GetUnitTypeId(u) == 0 then
            // Sale de la lista y libera su casilla (se vuelve a pedir al colocarla otra vez).
            set UI_N = UI_N - 1
            set UI_L[i] = UI_L[UI_N]
            set UIP_Pos[UI_L[i]] = i + 1
            set UIP_Pos[k] = 0
            if UI_Off[UI_CamP[cam]] then
                // v32a: con la interfaz apagada se aparta cualquier pieza (también nombres de jefes).
                call SetUnitFlyHeight(u, 5000., 0)
            endif
            call RemoveSavedInteger(UI_HT, 0, GetHandleId(u))
            set UIP_U[k] = null
            set UIP_Sig[k] = UI_Libre
            set UI_Libre = k
        else
            if UIP_Ver[k] != UIC_Ver[cam] then
                call UI_Desfase(cam, UIP_Px[k], UIP_Py[k], UIP_R[k])
                set UIP_X0[k] = UI_OX
                set UIP_Y0[k] = UI_OY
                set UIP_Z0[k] = UI_OZ
                set UIP_X1[k] = UI_OX
                set UIP_Y1[k] = UI_OY
                set UIP_Z1[k] = UI_OZ
                set UIP_Ver[k] = UIC_Ver[cam]
            endif
            set a = I2R(UI_T - UIP_T0[k] + 1) / I2R(UIP_Per[k])
            if a > 1. then
                set a = 1.
            endif
            set e = s__Camera_eye[cam]
            set x = s__VECTOR3_x[e] + UIP_X0[k] + (UIP_X1[k] - UIP_X0[k]) * a
            set y = s__VECTOR3_y[e] + UIP_Y0[k] + (UIP_Y1[k] - UIP_Y0[k]) * a
            call MoveLocation(UserInterface___DummyLoc, x, y)
            call SetUnitX(u, x)
            call SetUnitY(u, y)
            call SetUnitFlyHeight(u, s__VECTOR3_z[e] + UIP_Z0[k] + (UIP_Z1[k] - UIP_Z0[k]) * a - GetLocationZ(UserInterface___DummyLoc), 0)
        endif
        set i = i - 1
    endloop
    set u = null
endfunction
'''
src = src[:i] + nuevo + src[j:]

# Textos.
i, j = funcion('        function s__UIText_update takes integer this returns nothing\n')
assert 'UI_Off[UI_CamP[cam]]' in src[i:j]
src = src[:i] + r'''// Desfase de una posición de pantalla respecto al ojo de la cámara (en UI_OX, UI_OY, UI_OZ).
function UI_Desfase takes integer cam, real px, real py, real range returns nothing
    local real wx = ((px - 961.) / 718.18930543) * SCREEN_WIDTH * range
    local real wy = ((432.323669 - py) / 387.73819261) * SCREEN_HEIGHT * range
    local integer ax = s__Camera_axisX[cam]
    local integer ay = s__Camera_axisY[cam]
    local integer az = s__Camera_axisZ[cam]
    set UI_OX = s__VECTOR3_x[az] * range + wx * s__VECTOR3_x[ax] + wy * s__VECTOR3_x[ay]
    set UI_OY = s__VECTOR3_y[az] * range + wx * s__VECTOR3_y[ax] + wy * s__VECTOR3_y[ay]
    set UI_OZ = s__VECTOR3_z[az] * range + wx * s__VECTOR3_z[ax] + wy * s__VECTOR3_z[ay]
endfunction

        function s__UIText_update takes integer this returns nothing
    local integer cam= s__UIText_camera[this]
    local integer e
    local real a
    local real x
    local real y
    local real r
    if UI_Off[UI_CamP[cam]] then
        call SetTextTagVisibility(s__UIText_text[this], false)
        return
    endif
    if not UTX_Ok[this] or UTX_Cam[this] != cam or UTX_Ver[this] != UIC_Ver[cam] then
        set r = s__UIText_z[this]
        call UI_Desfase(cam, s__UIText_minx[this] * 718.18930543 + 961., 432.323669 - s__UIText_maxy[this] * 387.73819261, r)
        set UTX_X0[this] = UI_OX
        set UTX_Y0[this] = UI_OY
        set UTX_Z0[this] = UI_OZ
        set UTX_X1[this] = UI_OX
        set UTX_Y1[this] = UI_OY
        set UTX_Z1[this] = UI_OZ
        set UTX_T0[this] = UI_T - 10
        set UTX_Per[this] = 1
        set UTX_St[this] = UI_T
        set UTX_Cam[this] = cam
        set UTX_Ver[this] = UIC_Ver[cam]
        set UTX_Ok[this] = true
    endif
    set a = I2R(UI_T - UTX_T0[this] + 1) / I2R(UTX_Per[this])
    if a > 1. then
        set a = 1.
    endif
    set e = s__Camera_eye[cam]
    set x = s__VECTOR3_x[e] + UTX_X0[this] + (UTX_X1[this] - UTX_X0[this]) * a
    set y = s__VECTOR3_y[e] + UTX_Y0[this] + (UTX_Y1[this] - UTX_Y0[this]) * a
    call MoveLocation(UserInterface___DummyLoc, x, y)
    call SetUnitX(s__UIText_dummy[this], x)
    call SetUnitY(s__UIText_dummy[this], y)
    call SetTextTagPosUnit(s__UIText_text[this], s__UIText_dummy[this], ( s__VECTOR3_z[e] + UTX_Z0[this] + (UTX_Z1[this] - UTX_Z0[this]) * a - GetLocationZ(UserInterface___DummyLoc) ) - 14.8)
        endfunction
''' + src[j:]
# minx/maxy de UIText están en las unidades de UIText (SCREEN_* ya multiplican en UI_Desfase): comprobado abajo.
i, j = funcion('        function s__UIText_setPosition takes integer this,real minx,real maxy returns nothing\n')
src = src[:i] + r'''        function s__UIText_setPosition takes integer this,real minx,real maxy returns nothing
            local integer cam = s__UIText_camera[this]
            local real a
            local integer per
            local boolean salto = RAbsBJ(minx - s__UIText_minx[this]) > 0.4 or RAbsBJ(maxy - s__UIText_maxy[this]) > 0.7
            set s__UIText_minx[this]=minx
            set s__UIText_maxy[this]=maxy
            if not s__UIText_displayed[this] then
                set UTX_Ok[this] = false
                return
            endif
            if not UIT_EnReloj then
                set UTX_Ok[this] = false
                call s__UIText_update(this)
                return
            endif
            if salto or not UTX_Ok[this] or UTX_Cam[this] != cam or UTX_Ver[this] != UIC_Ver[cam] or UI_T - UTX_St[this] > 8 then
                set UTX_Ok[this] = false
                return
            endif
            call UI_Desfase(cam, minx * 718.18930543 + 961., 432.323669 - maxy * 387.73819261, s__UIText_z[this])
            set a = I2R(UI_T - UTX_T0[this]) / I2R(UTX_Per[this])
            if a > 1. then
                set a = 1.
            endif
            set UTX_X0[this] = UTX_X0[this] + (UTX_X1[this] - UTX_X0[this]) * a
            set UTX_Y0[this] = UTX_Y0[this] + (UTX_Y1[this] - UTX_Y0[this]) * a
            set UTX_Z0[this] = UTX_Z0[this] + (UTX_Z1[this] - UTX_Z0[this]) * a
            set per = UI_T - UTX_St[this]
            if per < 1 then
                set per = 1
            elseif per > 6 then
                set per = 6
            endif
            set UTX_Per[this] = per
            set UTX_T0[this] = UI_T
            set UTX_St[this] = UI_T
            set UTX_X1[this] = UI_OX
            set UTX_Y1[this] = UI_OY
            set UTX_Z1[this] = UI_OZ
        endfunction
''' + src[j:]
# Al mostrarse, posición recalculada.
cambia('''                    set s__UIText_CountShow=s__UIText_CountShow + 1
                    call s__UIText_update(this)''', '''                    set s__UIText_CountShow=s__UIText_CountShow + 1
                    set UTX_Ok[this] = false
                    call s__UIText_update(this)''', 2)

# Reloj: UI_T al empezar, UI_Tick al terminar.
cambia('function ConversationUI___Tick takes nothing returns nothing\n', 'function ConversationUI___Tick0 takes nothing returns nothing\n')
i, j = funcion('function ConversationUI___Tick0 takes nothing returns nothing\n')
src = src[:j] + '''
function ConversationUI___Tick takes nothing returns nothing
    set UI_T = UI_T + 1
    call ConversationUI___Tick0()
    call UI_Tick()
endfunction
''' + src[j:]

# Interfaz por jugador a 20 Hz, escalonada.
cambia('''        if HealthBars__Bound[p] and not UI_Off[p + 1] then
            set HB_P = p
            call TriggerEvaluate(HB_TrgJ)''', '''        if HealthBars__Bound[p] and not UI_Off[p + 1] and ModuloInteger(UI_T + p, 5) == 0 then
            set HB_P = p
            set HealthBars__Lento = true
            set HB_Poll = true
            set HB_Dt = 0.05
            call TriggerEvaluate(HB_TrgJ)
            set HB_Dt = 0.01
            set HealthBars__Lento = poll
            set HB_Poll = poll''')
for v in ['set Evo_T[p] = Evo_T[p] + 0.01', 'set EvoH_F[p] = RMinBJ(1., EvoH_F[p] + 0.01 / 0.35)',
          'set EvoH_F[p] = RMaxBJ(0., EvoH_F[p] - 0.01 / 0.35)', 'set Evo_Rt[p] = Evo_Rt[p] + 0.01',
          'set MisC_F[p] = RMaxBJ(0., MisC_F[p] - 0.01 / 0.6)', 'set MisC_F[p] = RMinBJ(1., MisC_F[p] + 0.01 / 0.6)',
          'set ArmK_F[p] = RMaxBJ(0., ArmK_F[p] - 0.01 / 0.6)', 'set ArmK_F[p] = RMinBJ(1., ArmK_F[p] + 0.01 / 0.6)',
          'set Premio_T[p] = Premio_T[p] + 0.01', 'set Sup_Tm[p] = Sup_Tm[p] + 0.01', 'set Sup_Rt[p] = Sup_Rt[p] + 0.01']:
    cambia(v, v.replace('0.01', 'HB_Dt'))
open(sys.argv[2], 'w', encoding='latin-1', newline='').write(src)
print('v32a ok')
