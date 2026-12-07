#!/usr/bin/env python3
"""v30h-lan: v30h con registro por jugador del chat propio y de la cola de sonidos, para la LAN de 2 clientes.

«-registro» (comando, no se dibuja) escribe en CustomMapData/lat/v30h-lan-j<id>.txt, en cada cliente, el estado común
(anillo del chat, versión, colas, rachas) y las filas que ve ese jugador. Las sumas tienen que coincidir entre los dos
registros; las filas son las de cada uno. Cada mensaje y aviso también queda en un historial común de 60 líneas.
Uso: lan_v30h.py V30H.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'Chat_Agregar' in src and 'Lan_Reg' not in src
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


cambia('timer Chat_Reloj = null\n', '''timer Chat_Reloj = null
// v30h-lan: historial común de mensajes y avisos.
string array Lan_Hist
integer Lan_HistN = 0
''')
cambia('''    set Chat_Sig = ModuloInteger(i + 1, 16)
    set Chat_Ver = Chat_Ver + 1
endfunction''', '''    set Chat_Sig = ModuloInteger(i + 1, 16)
    set Chat_Ver = Chat_Ver + 1
    // v30h-lan: historial.
    set Lan_Hist[ModuloInteger(Lan_HistN, 60)] = "t " + R2SW(TimerGetElapsed(s__RapidPair_clock), 1, 2) + " ranura " + I2S(i) + " para " + I2S(para) + " renglones " + I2S(Chat_NLin) + " dur " + R2SW(dur, 1, 1) + " | " + Chat_Tx[i]
    set Lan_HistN = Lan_HistN + 1
endfunction

// v30h-lan: registro de este cliente (la ruta lleva el id local; el estado escrito es común salvo las filas).
function Lan_Reg takes nothing returns nothing
    local integer me = GetPlayerId(GetLocalPlayer())
    local integer i = 0
    local integer suma = 0
    local string s
    call PreloadGenClear()
    call PreloadGenStart()
    loop
        exitwhen i > 15
        set suma = suma + (i + 1) * (Chat_Para[i] + 2) * 7 + (i + 1) * Chat_Lin[i] * 13 + (i + 1) * R2I(Chat_Fin[i] * 20.)
        set i = i + 1
    endloop
    call Preload("v30h-lan j" + I2S(me) + " t " + R2SW(TimerGetElapsed(s__RapidPair_clock), 1, 2))
    call Preload("comun chat sig " + I2S(Chat_Sig) + " ver " + I2S(Chat_Ver) + " suma " + I2S(suma) + " hist " + I2S(Lan_HistN))
    call Preload("comun colas racha " + I2S(Racha_ColaN) + " muerte " + I2S(Mue_N) + " ola " + I2S(Racha_OlaId) + " fresca " + I2S(Racha_FrescaOla))
    set i = 0
    set s = "comun rachas"
    loop
        exitwhen i > 7
        set s = s + " " + I2S(Racha_N[i]) + "/" + I2S(Racha_Multi[i])
        set i = i + 1
    endloop
    call Preload(s)
    set i = 0
    set s = "local filas"
    loop
        exitwhen i > 4
        set s = s + " " + I2S(Chat_Fila[me * 5 + i])
        set i = i + 1
    endloop
    call Preload(s)
    set i = IMaxBJ(0, Lan_HistN - 60)
    loop
        exitwhen i >= Lan_HistN
        call Preload("hist " + I2S(i) + " " + Lan_Hist[ModuloInteger(i, 60)])
        set i = i + 1
    endloop
    call PreloadGenEnd("lat\\\\v30h-lan-j" + I2S(me) + ".txt")
endfunction''')
cambia('''    if StringLength(s) == 0 or SubString(s, 0, 1) == "-" then
        return
    endif''', '''    if s == "-registro" then
        call Lan_Reg()
    endif
    if StringLength(s) == 0 or SubString(s, 0, 1) == "-" then
        return
    endif''')
# Fuera de HUD el comando también vale (Chat_Evento vuelve antes).
cambia('''    if not HealthBars__Visible then
        return
    endif
    call ClearTextMessages()''', '''    if not HealthBars__Visible then
        if s == "-registro" then
            call Lan_Reg()
        endif
        return
    endif
    call ClearTextMessages()''')
out = src.replace('\n', '\r\n') if crlf else src
Path(sys.argv[2]).write_bytes(out.encode('latin-1'))
print('v30h-lan listo')
