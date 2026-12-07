#!/usr/bin/env python3
"""v30q-lan: sobre la salida de lan_v30h…p aplicada a v30q, «-registro» añade el resultado de la misión y el
borrado del chat. Archivo: CustomMapData/lat/v30q-lan-j<id>.txt.
Uso: lan_v30q.py V30Q_CON_LAN_V30P.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'Lan_Reg' in src and 'Mis_FinT' in src and 'v30p-lan' in src and 'v30q-lan' not in src
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')


def cambia(viejo, nuevo, veces=1):
    global src
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


cambia('call Preload("v30p-lan j" + I2S(me)', 'call Preload("v30q-lan j" + I2S(me)')
cambia('''    call PreloadGenEnd("lat\\\\v30p-lan-j" + I2S(me) + ".txt")''', '''    // v30q-lan: resultado de la misión y borrado del chat (local).
    call Preload("mision estado " + I2S(Mis_Estado) + " fin " + R2S(Mis_FinT) + " chat " + I2S(Chat_LimpN))
    call PreloadGenEnd("lat\\\\v30q-lan-j" + I2S(me) + ".txt")''')
out = src.replace('\n', '\r\n') if crlf else src
Path(sys.argv[2]).write_bytes(out.encode('latin-1'))
print('v30q-lan listo')
