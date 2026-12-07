#!/usr/bin/env python3
"""v30j-lan: sobre la salida de lan_v30h.py + lan_v30i.py aplicada a v30j, el registro «-registro» añade el Evo de
los enemigos y el premio de la misión larga (estado común: tiene que coincidir entre los clientes) y lo que ve este
cliente de la baraja Evo. Archivo: CustomMapData/lat/v30j-lan-j<id>.txt.
Uso: lan_v30j.py V30J_CON_LAN_V30I.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'Lan_Reg' in src and 'Evo_Sortear' in src and 'v30i-lan' in src and 'v30j-lan' not in src
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')


def cambia(viejo, nuevo, veces=1):
    global src
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


cambia('call Preload("v30i-lan j" + I2S(me)', 'call Preload("v30j-lan j" + I2S(me)')
cambia('''    call PreloadGenEnd("lat\\\\v30i-lan-j" + I2S(me) + ".txt")''', '''    // v30j-lan: Evo de los enemigos y premio de la misión larga (común) y la baraja que ve este cliente (local).
    set s = "comun evo n " + I2S(Evo_N) + " on " + Lan_B2S(Evo_On) + " ver " + I2S(Evo_Ver) + " grupo " + I2S(CountUnitsInGroup(Evo_G)) + " cartas"
    set suma = 0
    loop
        exitwhen suma > 7
        set s = s + " " + I2S(Evo_Carta[suma])
        set suma = suma + 1
    endloop
    set suma = 0
    loop
        exitwhen suma > 2
        set s = s + " | " + R2SW(Evo_Dano[suma], 1, 3) + " " + I2S(Evo_Arm[suma]) + " " + I2S(Evo_AtS[suma]) + " " + I2S(Evo_Reg[suma]) + " " + R2SW(Evo_Vida[suma], 1, 3) + " " + R2SW(Evo_Vel[suma], 1, 3)
        set suma = suma + 1
    endloop
    call Preload(s)
    set i = 0
    loop
        exitwhen i > 7
        if Game_On[i] then
            set s = "comun j" + I2S(i) + " larga"
            set suma = 0
            loop
                exitwhen suma > 16
                set s = s + " " + I2S(Lar_Tiene[i * 17 + suma])
                set suma = suma + 1
            endloop
            call Preload(s + " n " + I2S(Lar_N[i]) + " robo " + R2SW(Lar_Robo[i], 1, 4) + " cura " + R2SW(Lar_Cura[i], 1, 2) + " afil " + R2SW(Lar_Afil[i], 1, 3) + " crit " + R2SW(Her_Crit[i], 1, 3) + " filo " + R2SW(Her_Filo[i], 1, 3) + " vidaC " + I2S(Her_CVida[i]) + " zancada " + I2S(Her_Zancada[i]) + " dash " + I2S(Dash_Extra[i]))
        endif
        set i = i + 1
    endloop
    call Preload("local evo fase " + I2S(Evo_Fase[me]) + " baraja " + Lan_B2S(Evo_DV[me]) + " izquierda " + Lan_B2S(Evo_PV[me]) + " cuadro " + Lan_B2S(Evo_BV[me]))
    call PreloadGenEnd("lat\\\\v30j-lan-j" + I2S(me) + ".txt")''')
out = src.replace('\n', '\r\n') if crlf else src
Path(sys.argv[2]).write_bytes(out.encode('latin-1'))
print('v30j-lan listo')
