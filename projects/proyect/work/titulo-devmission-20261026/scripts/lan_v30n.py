#!/usr/bin/env python3
"""v30n-lan: sobre la salida de lan_v30h…m aplicada a v30n, «-registro» añade si este cliente está en la misión
previa (17 s) y el arma que ve en su HUD. Archivo: CustomMapData/lat/v30n-lan-j<id>.txt.
Uso: lan_v30n.py V30N_CON_LAN_V30M.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'Lan_Reg' in src and 'Mis_Previa' in src and 'v30m-lan' in src and 'v30n-lan' not in src
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')


def cambia(viejo, nuevo, veces=1):
    global src
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


cambia('call Preload("v30m-lan j" + I2S(me)', 'call Preload("v30n-lan j" + I2S(me)')
cambia('''    call PreloadGenEnd("lat\\\\v30m-lan-j" + I2S(me) + ".txt")''', '''    // v30n-lan: misión previa y arma del HUD (local).
    call Preload("local previa " + Lan_B2S(TimerGetElapsed(s__RapidPair_clock) - Mis_PreT < 17.) + " arma " + Cat_Uno[Arm_Cat[me]] + " mvp " + R2S(Arm_MvpD[me * 7 + Arm_Cat[me]]))
    call PreloadGenEnd("lat\\\\v30n-lan-j" + I2S(me) + ".txt")''')
out = src.replace('\n', '\r\n') if crlf else src
Path(sys.argv[2]).write_bytes(out.encode('latin-1'))
print('v30n-lan listo')
