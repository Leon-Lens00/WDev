#!/usr/bin/env python3
"""v32d (05/12/2026): rework de interfaz, paso 4 (informe GPT sobre v32c). Sobre v32c.
- UI_Tick y textos: una pieza que ya llegó a su destino y cuya cámara no se movió no se vuelve a escribir
  (antes: 4-5 llamadas del motor por pieza en cada paso aunque todo estuviera quieto).
- U: los textos del diálogo compartido (nombre, cuerpo, pista) ya no se ocultan a todos cuando el primer jugador
  apaga su interfaz.
- HB_Comun: no lanza los hilos de presentación de jefe ni de resultados si están inactivos.
- Registro LAN: piezas en movimiento, pico, casillas y textos visibles.
Uso: v32d.py ENTRADA.j SALIDA.j
"""
import sys
src = open(sys.argv[1], encoding='latin-1').read()
def cambia(v, n, veces=1):
    global src
    assert src.count(v) == veces, (src.count(v), v[:120])
    src = src.replace(v, n)
src = src.replace('globals\n', '''globals
    // v32d
    boolean array UIP_Fin
    real array UIP_EX
    real array UIP_EY
    real array UIP_EZ
    boolean array UTX_Fin
    real array UTX_EX
    real array UTX_EY
    real array UTX_EZ
    boolean array UTX_Comp
''', 1)

# Place: destino nuevo -> hay que volver a escribir.
cambia('''    set UIP_X1[k] = UI_OX
    set UIP_Y1[k] = UI_OY
    set UIP_Z1[k] = UI_OZ
    set UIP_Cam[k] = cam''', '''    set UIP_X1[k] = UI_OX
    set UIP_Y1[k] = UI_OY
    set UIP_Z1[k] = UI_OZ
    set UIP_Fin[k] = false
    set UIP_Cam[k] = cam''')
# UI_Tick: saltar piezas quietas.
cambia('''            set a = I2R(UI_T - UIP_T0[k] + 1) / I2R(UIP_Per[k])
            if a > 1. then
                set a = 1.
            endif
            set e = s__Camera_eye[cam]
            set x = s__VECTOR3_x[e] + UIP_X0[k] + (UIP_X1[k] - UIP_X0[k]) * a''', '''            set e = s__Camera_eye[cam]
            if UIP_Fin[k] and UIP_EX[k] == s__VECTOR3_x[e] and UIP_EY[k] == s__VECTOR3_y[e] and UIP_EZ[k] == s__VECTOR3_z[e] then
                // v32d: en su destino y con la cámara quieta; nada que escribir.
                set a = -1.
            else
                set a = I2R(UI_T - UIP_T0[k] + 1) / I2R(UIP_Per[k])
                if a >= 1. then
                    set a = 1.
                    set UIP_Fin[k] = true
                    set UIP_EX[k] = s__VECTOR3_x[e]
                    set UIP_EY[k] = s__VECTOR3_y[e]
                    set UIP_EZ[k] = s__VECTOR3_z[e]
                endif
            endif
            if a >= 0. then
            set x = s__VECTOR3_x[e] + UIP_X0[k] + (UIP_X1[k] - UIP_X0[k]) * a''')
cambia('''            call SetUnitFlyHeight(u, s__VECTOR3_z[e] + UIP_Z0[k] + (UIP_Z1[k] - UIP_Z0[k]) * a - GetLocationZ(UserInterface___DummyLoc), 0)
        endif''', '''            call SetUnitFlyHeight(u, s__VECTOR3_z[e] + UIP_Z0[k] + (UIP_Z1[k] - UIP_Z0[k]) * a - GetLocationZ(UserInterface___DummyLoc), 0)
            endif
        endif''')
# Al cambiar la orientación, también hay que escribir.
cambia('''                set UIP_Ver[k] = UIC_Ver[cam]
            endif''', '''                set UIP_Ver[k] = UIC_Ver[cam]
                set UIP_Fin[k] = false
            endif''')
# Al entrar en la lista (alta), escribir.
cambia('''        set UIP_T0[k] = UI_T - 10
        set UIP_Per[k] = 1
        if UIP_Pos[k] == 0 then''', '''        set UIP_T0[k] = UI_T - 10
        set UIP_Per[k] = 1
        set UIP_Fin[k] = false
        if UIP_Pos[k] == 0 then''')

# Textos.
cambia('''    if UI_Off[UI_CamP[cam]] then
        call SetTextTagVisibility(s__UIText_text[this], false)
        return
    endif
    if not UTX_Ok[this]''', '''    if UI_Off[UI_CamP[cam]] and not UTX_Comp[this] then
        call SetTextTagVisibility(s__UIText_text[this], false)
        return
    endif
    if not UTX_Ok[this]''')
cambia('''        set UTX_Ok[this] = true
    endif
    set a = I2R(UI_T - UTX_T0[this] + 1) / I2R(UTX_Per[this])
    if a > 1. then
        set a = 1.
    endif
    set e = s__Camera_eye[cam]''', '''        set UTX_Ok[this] = true
        set UTX_Fin[this] = false
    endif
    set e = s__Camera_eye[cam]
    if UTX_Fin[this] and UTX_EX[this] == s__VECTOR3_x[e] and UTX_EY[this] == s__VECTOR3_y[e] and UTX_EZ[this] == s__VECTOR3_z[e] then
        // v32d: quieto y en su sitio.
        return
    endif
    set a = I2R(UI_T - UTX_T0[this] + 1) / I2R(UTX_Per[this])
    if a >= 1. then
        set a = 1.
        set UTX_Fin[this] = true
        set UTX_EX[this] = s__VECTOR3_x[e]
        set UTX_EY[this] = s__VECTOR3_y[e]
        set UTX_EZ[this] = s__VECTOR3_z[e]
    endif''')
cambia('''            set UTX_X1[this] = UI_OX
            set UTX_Y1[this] = UI_OY
            set UTX_Z1[this] = UI_OZ
        endfunction''', '''            set UTX_X1[this] = UI_OX
            set UTX_Y1[this] = UI_OY
            set UTX_Z1[this] = UI_OZ
            set UTX_Fin[this] = false
        endfunction''')
# Diálogo compartido.
cambia('''    set ConversationUI___Name=s__UIText_create(- 0.60 , - 0.33 , 1)
''', '''    set ConversationUI___Name=s__UIText_create(- 0.60 , - 0.33 , 1)
    set UTX_Comp[ConversationUI___Name] = true
''')
cambia('''        set ConversationUI___Body[i]=s__UIText_create(0 , 0 , 1)
''', '''        set ConversationUI___Body[i]=s__UIText_create(0 , 0 , 1)
        set UTX_Comp[ConversationUI___Body[i]] = true
''')
cambia('''    set ConversationUI___Hint=s__UIText_create(0.86 , - 0.87 , 1)
''', '''    set ConversationUI___Hint=s__UIText_create(0.86 , - 0.87 , 1)
    set UTX_Comp[ConversationUI___Hint] = true
''')
# HB_Comun.
cambia('    call ExecuteFunc("JefePres_Tick")\n', '    if JefePres_Activa then\n        call ExecuteFunc("JefePres_Tick")\n    endif\n')
cambia('    call ExecuteFunc("Punt_Tick")\n', '    if Punt_T >= 0. then\n        call ExecuteFunc("Punt_Tick")\n    endif\n')
# Registro (sólo en -lan).
v = '    call Preload("comun colas racha "'
if src.count(v) == 1:
    src = src.replace(v, '    call Preload("comun ui piezas " + I2S(UI_N) + " pico " + I2S(UI_Pico) + " casillas " + I2S(UI_Max) + " textos " + I2S(s__UIText_CountShow))\n' + v)
open(sys.argv[2], 'w', encoding='latin-1', newline='').write(src)
print('v32d ok')
