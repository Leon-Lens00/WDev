#!/usr/bin/env python3
"""v30k-lan: sobre la salida de lan_v30h + lan_v30i + lan_v30j aplicada a v30k, «-registro» añade la misión de la
wave (tipo del plan, estado, progreso, objetivos, caza, contrarreloj, cristales y muestras en el suelo; común) y lo
que ve este cliente (cuadros de misión y tirada de la baraja Evo; local). Archivo: CustomMapData/lat/v30k-lan-j<id>.txt.
Uso: lan_v30k.py V30K_CON_LAN_V30J.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'Lan_Reg' in src and 'Mis_Plan' in src and 'v30j-lan' in src and 'v30k-lan' not in src
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')


def cambia(viejo, nuevo, veces=1):
    global src
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


cambia('call Preload("v30j-lan j" + I2S(me)', 'call Preload("v30k-lan j" + I2S(me)')
cambia('''    call PreloadGenEnd("lat\\\\v30j-lan-j" + I2S(me) + ".txt")''', '''    // v30k-lan: misión de la wave y objetivos (común) y lo que ve este cliente (local).
    set suma = 0
    set i = 0
    loop
        exitwhen i >= Bolsa_N
        if Bolsa_K[i] == 1 then
            set suma = suma + 1
        endif
        set i = i + 1
    endloop
    set s = "comun mision esc " + I2S(Esc_Elegido) + " ola " + I2S(Mis_Ola) + " tipo " + I2S(Mis_Tipo) + " estado " + I2S(Mis_Estado) + " prog " + I2S(Mis_Prog) + "/" + I2S(Mis_Meta)
    set s = s + " obj " + I2S(Obj_N) + " caza " + I2S(Caz_Fase) + " resta " + I2S(Mis_Resta) + " ct0 " + R2SW(Mis_CT0, 1, 1) + " pro " + I2S(Mis_ProPct) + " zona " + I2S(Mis_ZonaS)
    call Preload(s + " suelo " + I2S(Bolsa_N) + " muestras " + I2S(suma) + " larga " + I2S(Mis_LargaProg) + "/" + I2S(Mis_LargaMeta) + " res " + I2S(Mis_LargaRes) + " soltadas " + I2S(Punt_Soltadas) + " perdidas " + I2S(Punt_Perdidas))
    call Preload("local mision cuadro " + Lan_B2S(Mis_Vis[me]) + " resumen " + Lan_B2S(Mis_TrVis[me]) + " evo tiro " + I2S(Evo_Tiro[me]) + " fase " + I2S(Evo_Fase[me]))
    call PreloadGenEnd("lat\\\\v30k-lan-j" + I2S(me) + ".txt")''')
out = src.replace('\n', '\r\n') if crlf else src
Path(sys.argv[2]).write_bytes(out.encode('latin-1'))
print('v30k-lan listo')
