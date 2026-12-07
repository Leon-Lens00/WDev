#!/usr/bin/env python3
"""v30u-lan: sobre la salida de lan_v30h…r aplicada a v30u, «-registro» añade la salida de cada jugador de la guía
(jugador, página, segundos que quedaban). Archivo: CustomMapData/lat/v30u-lan-j<id>.txt.
Uso: lan_v30u.py V30U_CON_LAN_V30R.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'Lan_Reg' in src and 'Guia_Log' in src and 'v30r-lan' in src and 'v30u-lan' not in src
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')


def cambia(viejo, nuevo, veces=1):
    global src
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


cambia('call Preload("v30r-lan j" + I2S(me)', 'call Preload("v30u-lan j" + I2S(me)')
cambia('''    call PreloadGenEnd("lat\\\\v30r-lan-j" + I2S(me) + ".txt")''', '''    // v30u-lan: salidas de la guía (jugador, página, segundos que quedaban).
    call Preload("guia" + Guia_Log)
    call PreloadGenEnd("lat\\\\v30u-lan-j" + I2S(me) + ".txt")''')
out = src.replace('\n', '\r\n') if crlf else src
Path(sys.argv[2]).write_bytes(out.encode('latin-1'))
print('v30u-lan listo')
