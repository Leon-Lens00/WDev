#!/usr/bin/env python3
"""v31g-lan: salida de la cadena LAN hasta lan_v31f, renombrada a v31g-lan; los hilos por función salen en una línea
por función usada («hilo Nombre ini/fin», sólo las que empezaron alguna vez) para no pasar del largo de Preload.
Uso: lan_v31g.py V31G_CON_LAN_V31F.j SALIDA.j"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
assert 'v31g:' in src and 'v31g-lan' not in src and src.count('v31f-lan') >= 3
src = src.replace('v31f-lan', 'v31g-lan')
viejo = '''    set s = "hilos2"
    set i = 0
    loop
        exitwhen i >= HT_N
        set s = s + " " + HT_Nom[i] + " " + I2S(HT_Ini[i]) + "/" + I2S(HT_Fin[i])
        set i = i + 1
    endloop
    call Preload(s)
'''
assert src.count(viejo) == 1
src = src.replace(viejo, '''    set i = 0
    loop
        exitwhen i >= HT_N
        if HT_Ini[i] > 0 then
            call Preload("hilo " + HT_Nom[i] + " " + I2S(HT_Ini[i]) + "/" + I2S(HT_Fin[i]))
        endif
        set i = i + 1
    endloop
''')
out = src.replace('\n', '\r\n') if crlf else src
Path(sys.argv[2]).write_bytes(out.encode('latin-1'))
print('v31g-lan listo')
