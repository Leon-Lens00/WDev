#!/usr/bin/env python3
"""v30r-lan: sobre la salida de lan_v30h…q aplicada a v30r, «-registro» añade qué textos de aviso, Refuerzo, súper
élite y Mutación Evo tienen texttag en este cliente y cuántas barras de enemigos hay en uso.
Archivo: CustomMapData/lat/v30r-lan-j<id>.txt.
Uso: lan_v30r.py V30R_CON_LAN_V30Q.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'Lan_Reg' in src and 'TT_Vivo' in src and 'v30q-lan' in src and 'v30r-lan' not in src
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')


def cambia(viejo, nuevo, veces=1):
    global src
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


cambia('call Preload("v30q-lan j" + I2S(me)', 'call Preload("v30r-lan j" + I2S(me)')
cambia('''    call PreloadGenEnd("lat\\\\v30q-lan-j" + I2S(me) + ".txt")''', '''    // v30r-lan: texttags bajo demanda de este cliente (1 = existe) y barras de enemigos en uso.
    call Preload("tt aviso " + Lan_B2S(Aviso_UI[me] != 0 and s__UIText_text[Aviso_UI[me]] != null) + " ref " + Lan_B2S(Ref_UI[me] != 0 and s__UIText_text[Ref_UI[me]] != null) + " sup " + Lan_B2S(s__UIText_text[Sup_TT[me * 5]] != null) + " mut " + Lan_B2S(s__UIText_text[Mut_TT[me * 4]] != null))
    call Preload("tt hab " + Lan_B2S(Hab_NomTag != null) + " libre " + I2S(Lan_TTLibre()))
    call PreloadGenEnd("lat\\\\v30r-lan-j" + I2S(me) + ".txt")''')
# Primer id libre de texttag (crear y borrar uno): si pasa de ~90 el cliente va justo.
cambia('function Lan_Reg takes nothing returns nothing\n', '''// v30r-lan: id del primer texttag libre en este cliente (crea uno y lo borra al momento).
function Lan_TTLibre takes nothing returns integer
    local texttag t = CreateTextTag()
    local integer n = GetHandleId(t)
    call DestroyTextTag(t)
    set t = null
    return n
endfunction

function Lan_Reg takes nothing returns nothing
''')
out = src.replace('\n', '\r\n') if crlf else src
Path(sys.argv[2]).write_bytes(out.encode('latin-1'))
print('v30r-lan listo')
