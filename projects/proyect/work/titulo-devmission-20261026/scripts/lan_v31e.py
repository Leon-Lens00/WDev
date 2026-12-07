#!/usr/bin/env python3
"""v31e-lan: la salida de lan_v30h…v31d con el registro renombrado (v31e-lan-j<id>.txt) y una línea «hilos» con los
hilos del HUD empezados y acabados por jugador (y el común, 12). Si empezados > acabados, ese hilo se cortó.
Uso: lan_v31e.py V31E_CON_LAN_V31D.j SALIDA.j"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
assert 'v31e:' in src and 'v31e-lan' not in src and src.count('v31d-lan') >= 3, src.count('v31d-lan')
src = src.replace('v31d-lan', 'v31e-lan')
viejo = '    call Preload("entrada" + Ent_Log)\n'
assert src.count(viejo) == 1
src = src.replace(viejo, viejo + '''    set s = "hilos"
    set i = 0
    loop
        exitwhen i > 12
        if HB_Ini[i] > 0 then
            set s = s + " j" + I2S(i) + " " + I2S(HB_Ini[i]) + "/" + I2S(HB_Fin[i])
        endif
        set i = i + 1
    endloop
    call Preload(s)
''')
out = src.replace('\n', '\r\n') if crlf else src
Path(sys.argv[2]).write_bytes(out.encode('latin-1'))
print('v31e-lan listo')
