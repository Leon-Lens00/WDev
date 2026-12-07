#!/usr/bin/env python3
"""v30l-lan: sobre la salida de lan_v30h + i + j + k aplicada a v30l, «-registro» añade cuántos fuegos de misión hay
(común) y si este cliente ve las armas MVP con el resumen (local). Archivo: CustomMapData/lat/v30l-lan-j<id>.txt.
Uso: lan_v30l.py V30L_CON_LAN_V30K.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'Lan_Reg' in src and 'Ico_Skin' in src and 'v30k-lan' in src and 'v30l-lan' not in src
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')


def cambia(viejo, nuevo, veces=1):
    global src
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


cambia('call Preload("v30k-lan j" + I2S(me)', 'call Preload("v30l-lan j" + I2S(me)')
cambia('''    call PreloadGenEnd("lat\\\\v30k-lan-j" + I2S(me) + ".txt")''', '''    // v30l-lan: fuegos de misión (común) y armas MVP con el resumen (local).
    set suma = 0
    set i = 0
    loop
        exitwhen i > 7
        if Obj_Fx[i] != null then
            set suma = suma + 1
        endif
        set i = i + 1
    endloop
    call Preload("comun fuegos obj " + I2S(suma) + " caza " + Lan_B2S(Caz_Fx2 != null) + " pro " + Lan_B2S(Pro_Fx != null) + " icono " + I2S(Obj_IcoTex[me]))
    call Preload("local mvp " + Lan_B2S(Mis_MvVis[me]) + " armas " + I2S(Mvp_ListaN[me]))
    call PreloadGenEnd("lat\\\\v30l-lan-j" + I2S(me) + ".txt")''')
out = src.replace('\n', '\r\n') if crlf else src
Path(sys.argv[2]).write_bytes(out.encode('latin-1'))
print('v30l-lan listo')
