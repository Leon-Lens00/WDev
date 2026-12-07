#!/usr/bin/env python3
"""diag14-v31o (05/12/2026): prueba automática (diag3 + v31n + v31o) con la interfaz apagada desde la wave 2.
Al empezar la wave 2: no corre la interfaz por jugador (HB_TrgJ), ni la colocación de textos, ni el seguimiento de
cámara del sistema, ni las barras modelo; se ocultan los textos y la cámara nativa queda arriba siguiendo al héroe.
Lo común (HB_TrgC: rachas, jefes, puntuación, mutaciones) sigue, por si lleva lógica de juego.
Uso: diag14_v31o.py ENTRADA.j SALIDA.j
"""
import sys
src = open(sys.argv[1], encoding='latin-1').read()
def cambia(v, n):
    global src
    assert src.count(v) == 1, (src.count(v), v[:100])
    src = src.replace(v, n)
src = src.replace('globals\n', 'globals\n    boolean SinUI = false\n    group SinUI_G = CreateGroup()\n', 1)
cambia('        set Auto_W2 = Auto_W2 + 1\n', '        set Auto_W2 = Auto_W2 + 1\n        if Auto_W2 == 1 then\n            call ExecuteFunc("SinUI_On")\n        endif\n')
cambia('            call TriggerEvaluate(HB_TrgJ)\n', '            if not SinUI then\n                call TriggerEvaluate(HB_TrgJ)\n            endif\n')
cambia('    call HealthBarsUpdate()\n    call s__Interface_updateAll(false , false , true)\n',
       '    call HealthBarsUpdate()\n    if not SinUI then\n        call s__Interface_updateAll(false , false , true)\n    endif\n')
cambia('    local real z\n    loop\n        exitwhen p > 11\n        if Game_On[p] then\n            set cam=Game_Cam[p]',
       '    local real z\n    if SinUI then\n        return\n    endif\n    loop\n        exitwhen p > 11\n        if Game_On[p] then\n            set cam=Game_Cam[p]')
# Barras_Heroes y Barras_Enemigos empiezan igual en la base de pruebas.
assert src.count('    local unit u\n    if Diag_Off == 5 then\n') == 2
src = src.replace('    local unit u\n    if Diag_Off == 5 then\n', '    local unit u\n    if SinUI then\n        return\n    endif\n    if Diag_Off == 5 then\n')
fun = '''function SinUI_Ocultar takes nothing returns nothing
    local integer i = 0
    local unit u
    // Todas las piezas de interfaz (paneles, textos, barras, retratos) son del jugador CAMERA_DUMMY_PLAYER.
    call GroupEnumUnitsOfPlayer(SinUI_G, CAMERA_DUMMY_PLAYER, null)
    loop
        set u = FirstOfGroup(SinUI_G)
        exitwhen u == null
        call GroupRemoveUnit(SinUI_G, u)
        call ShowUnit(u, false)
    endloop
    loop
        exitwhen i >= s__UIText_CountShow
        call SetTextTagVisibility(s__UIText_text[s__UIText_AllShow[i]], false)
        set i = i + 1
    endloop
endfunction
function SinUI_On takes nothing returns nothing
    set SinUI = true
    call SinUI_Ocultar()
    // Lo común (rachas, jefes) puede volver a mostrar alguna pieza: se repite cada 0,5 s.
    call TimerStart(CreateTimer(), 0.5, true, function SinUI_Ocultar)
    if GetLocalPlayer() == Player(0) then
        call ResetToGameCamera(0)
        call SetCameraTargetController(Game_Hero[0], 0, 0, false)
        call SetCameraField(CAMERA_FIELD_ANGLE_OF_ATTACK, 290., 0)
        call SetCameraField(CAMERA_FIELD_TARGET_DISTANCE, 2600., 0)
        call SetCameraField(CAMERA_FIELD_ROTATION, 90., 0)
        call SetCameraField(CAMERA_FIELD_FARZ, 6000., 0)
    endif
    call Preload("sinui activo t " + R2S(TimerGetElapsed(Diag_T)))
endfunction
'''
cambia('function main takes nothing returns nothing\n', fun + 'function main takes nothing returns nothing\n')
open(sys.argv[2], 'w', encoding='latin-1', newline='').write(src)
print('diag14 ok')
