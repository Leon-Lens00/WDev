#!/usr/bin/env python3
"""v31f-lan: la salida de lan_v30h…v31e con el registro renombrado (v31f-lan-j<id>.txt) y una línea «hilos2» con los
hilos por función de v31f (empezados/acabados). Si empezados > acabados, esa función se cortó.
Uso: lan_v31f.py V31F_CON_LAN_V31E.j SALIDA.j"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
assert 'v31f:' in src and 'v31f-lan' not in src and src.count('v31e-lan') >= 3
src = src.replace('v31e-lan', 'v31f-lan')
viejo = '    set s = "hilos"\n'
assert src.count(viejo) == 1
src = src.replace(viejo, '''    set s = "hilos2"
    set i = 0
    loop
        exitwhen i >= HT_N
        set s = s + " " + HT_Nom[i] + " " + I2S(HT_Ini[i]) + "/" + I2S(HT_Fin[i])
        set i = i + 1
    endloop
    call Preload(s)
''' + viejo)
out = src.replace('\n', '\r\n') if crlf else src
Path(sys.argv[2]).write_bytes(out.encode('latin-1'))
print('v31f-lan listo')
