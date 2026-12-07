#!/usr/bin/env python3
"""v30p-lan: sobre la salida de lan_v30h…o aplicada a v30p, «-registro» añade tramo, margen de fin de wave,
cristales sueltos y la racha que suena. Archivo: CustomMapData/lat/v30p-lan-j<id>.txt.
Uso: lan_v30p.py V30P_CON_LAN_V30O.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'Lan_Reg' in src and 'Obj_TxTodo' in src and 'v30o-lan' in src and 'v30p-lan' not in src
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')


def cambia(viejo, nuevo, veces=1):
    global src
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


cambia('call Preload("v30o-lan j" + I2S(me)', 'call Preload("v30p-lan j" + I2S(me)')
cambia('''    call PreloadGenEnd("lat\\\\v30o-lan-j" + I2S(me) + ".txt")''', '''    // v30p-lan: tramo, margen de fin de wave, cristales sueltos y racha que suena (local).
    call Preload("tramo " + I2S(Tramo) + " antes " + Lan_B2S(Tramo_Antes) + " gracia " + Lan_B2S(Ola_Gracia) + " cristales " + I2S(Cri_Sol) + "/" + I2S(Mis_LargaProg) + " racha " + I2S(Racha_ActPid) + " cola " + I2S(Racha_ColaN))
    call PreloadGenEnd("lat\\\\v30p-lan-j" + I2S(me) + ".txt")''')
out = src.replace('\n', '\r\n') if crlf else src
Path(sys.argv[2]).write_bytes(out.encode('latin-1'))
print('v30p-lan listo')
