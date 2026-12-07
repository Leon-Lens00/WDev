#!/usr/bin/env python3
"""v30m-lan: sobre la salida de lan_v30h + i + j + k + l aplicada a v30m, «-registro» añade las cartas Evo de la
wave (común) y lo que ve este cliente: tarjetas de armas, cuadros de misión y columna Evo (local).
Archivo: CustomMapData/lat/v30m-lan-j<id>.txt.
Uso: lan_v30m.py V30M_CON_LAN_V30L.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'Lan_Reg' in src and 'Evo_ElegirC' in src and 'v30l-lan' in src and 'v30m-lan' not in src
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')


def cambia(viejo, nuevo, veces=1):
    global src
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


cambia('call Preload("v30l-lan j" + I2S(me)', 'call Preload("v30m-lan j" + I2S(me)')
cambia('''    call Preload("local mvp " + Lan_B2S(Mis_MvVis[me]) + " armas " + I2S(Mvp_ListaN[me]))
    call PreloadGenEnd("lat\\\\v30l-lan-j" + I2S(me) + ".txt")''', '''    call Preload("local mvp " + Lan_B2S(ArmK_TV[me * 3]) + " armas " + I2S(Mvp_ListaN[me]))
    // v30m-lan: cartas Evo (común) y lo que ve este cliente (local).
    set i = 0
    set s = ""
    loop
        exitwhen i >= Evo_N
        set s = s + " " + I2S(Evo_Carta[i])
        set i = i + 1
    endloop
    call Preload("comun evo n " + I2S(Evo_N) + " on " + Lan_B2S(Evo_On) + " cartas" + s + " asalto " + Lan_B2S(Evo_Asalto) + " presa " + I2S(Evo_Presa))
    call Preload("local evo fase " + I2S(Evo_Fase[me]) + " oculta " + R2S(EvoH_F[me]) + " textos " + Lan_B2S(Evo_TV[me]) + " misiones " + Lan_B2S(MisC_TV[me * 3]) + Lan_B2S(MisC_TV[me * 3 + 1]) + Lan_B2S(MisC_TV[me * 3 + 2]) + " f " + R2S(MisC_F[me]) + " armasf " + R2S(ArmK_F[me]))
    call PreloadGenEnd("lat\\\\v30m-lan-j" + I2S(me) + ".txt")''')
out = src.replace('\n', '\r\n') if crlf else src
Path(sys.argv[2]).write_bytes(out.encode('latin-1'))
print('v30m-lan listo')
