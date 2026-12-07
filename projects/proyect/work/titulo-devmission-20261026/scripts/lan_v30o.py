#!/usr/bin/env python3
"""v30o-lan: sobre la salida de lan_v30h…n aplicada a v30o, «-registro» añade cristales (sueltos, base, recogidos),
estrellas, premio por estrellas, MVP premiado y las maldiciones que ve este cliente en tarjetas.
Archivo: CustomMapData/lat/v30o-lan-j<id>.txt.
Uso: lan_v30o.py V30O_CON_LAN_V30N.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'Lan_Reg' in src and 'PuntX_Hud' in src and 'v30n-lan' in src and 'v30o-lan' not in src
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')


def cambia(viejo, nuevo, veces=1):
    global src
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


cambia('call Preload("v30n-lan j" + I2S(me)', 'call Preload("v30o-lan j" + I2S(me)')
cambia('''    call PreloadGenEnd("lat\\\\v30n-lan-j" + I2S(me) + ".txt")''', '''    // v30o-lan: cristales, estrellas, premios y tarjetas de maldición (local).
    call Preload("cristales sol " + I2S(Cri_Sol) + " base " + I2S(Cri_Base) + " prog " + I2S(Mis_LargaProg) + " estrellas " + I2S(Punt_Estrellas) + " premio " + I2S(PuntG_N) + " mvp " + I2S(PuntG_MvpP) + " malC " + I2S(MalC_M[me * 6]) + "/" + I2S(MalC_M[me * 6 + 1]))
    call PreloadGenEnd("lat\\\\v30o-lan-j" + I2S(me) + ".txt")''')
out = src.replace('\n', '\r\n') if crlf else src
Path(sys.argv[2]).write_bytes(out.encode('latin-1'))
print('v30o-lan listo')
