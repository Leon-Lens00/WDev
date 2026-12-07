#!/usr/bin/env python3
"""v30i-lan: sobre la salida de lan_v30h.py aplicada a v30i, el registro «-registro» añade misiones, maldiciones y
armas MVP de cada jugador (estado común: tiene que coincidir entre los dos clientes) y lo que ve este cliente (cuadro,
resumen, cajas rojas). Archivo: CustomMapData/lat/v30i-lan-j<id>.txt.
Uso: lan_v30i.py V30I_CON_LAN_V30H.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'Lan_Reg' in src and 'Mis_Empezar' in src and 'v30i-lan' not in src
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')


def cambia(viejo, nuevo, veces=1):
    global src
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


cambia('call Preload("v30h-lan j" + I2S(me)', 'call Preload("v30i-lan j" + I2S(me)')
cambia('''    call PreloadGenEnd("lat\\\\v30h-lan-j" + I2S(me) + ".txt")''', '''    // v30i-lan: misiones, maldiciones y armas MVP (común) y lo que ve este cliente (local).
    call Preload("comun mision ola " + I2S(Mis_Ola) + " tipo " + I2S(Mis_Tipo) + " estado " + I2S(Mis_Estado) + " prog " + I2S(Mis_Prog) + "/" + I2S(Mis_Meta) + " larga " + I2S(Mis_LargaProg) + "/" + I2S(Mis_LargaMeta) + " res " + I2S(Mis_Res[1]) + I2S(Mis_Res[2]) + I2S(Mis_Res[3]) + "/" + I2S(Mis_LargaRes) + " fallos " + I2S(Mis_Fallos) + " rescate " + I2S(Res_N) + " rojo " + B2S(Mal_PremioRojo))
    set i = 0
    loop
        exitwhen i > 7
        if Game_On[i] then
            set s = "comun j" + I2S(i) + " mal"
            set suma = 0
            loop
                exitwhen suma > 15
                set s = s + " " + I2S(Mal_Q[i * 20 + suma]) + ":" + I2S(Mal_Pend[i * 20 + suma])
                set suma = suma + 1
            endloop
            set s = s + " sello " + I2S(Mal_Sello[i]) + " vel " + R2SW(Mal_VelD[i], 1, 2) + " dash " + R2SW(Mal_DashD[i], 1, 2) + " sob " + R2SW(Mal_SobD[i], 1, 2) + " codi " + B2S(Mal_Codi[i])
            call Preload(s)
            set s = "comun j" + I2S(i) + " armas"
            set suma = 0
            loop
                exitwhen suma > 6
                set s = s + " " + I2S(Arm_Tier[i * 7 + suma]) + ":" + R2SW(Arm_MvpD[i * 7 + suma], 1, 2) + ":" + R2SW(Mal_ArmD[i * 7 + suma], 1, 2)
                set suma = suma + 1
            endloop
            call Preload(s + " mvp " + I2S(Mvp_Lista[i * 6]) + " n " + I2S(Mvp_ListaN[i]) + " cartas " + I2S(Mal_Carta[i * 4]) + "," + I2S(Mal_Carta[i * 4 + 1]) + "," + I2S(Mal_Carta[i * 4 + 2]) + "," + I2S(Mal_Carta[i * 4 + 3]))
        endif
        set i = i + 1
    endloop
    call Preload("local cuadro " + B2S(Mis_Vis[me]) + " resumen " + B2S(Mis_TrVis[me]) + " resultados " + B2S(Mis_RVis[me]) + " t " + R2SW(TimerGetElapsed(s__RapidPair_clock) - Mis_T0, 1, 2) + " cajas_rojas " + B2S(Mal_Q[me * 20 + 10] > 0) + " municion_roja " + B2S(Mal_Q[me * 20 + 14] > 0))
    call PreloadGenEnd("lat\\\\v30i-lan-j" + I2S(me) + ".txt")''')
cambia('''function Lan_Reg takes nothing returns nothing''', '''function Lan_B2S takes boolean b returns string
    if b then
        return "1"
    endif
    return "0"
endfunction

function Lan_Reg takes nothing returns nothing''')
src = src.replace('B2S(', 'Lan_B2S(').replace('Lan_Lan_B2S(', 'Lan_B2S(')
out = src.replace('\n', '\r\n') if crlf else src
Path(sys.argv[2]).write_bytes(out.encode('latin-1'))
print('v30i-lan listo')
