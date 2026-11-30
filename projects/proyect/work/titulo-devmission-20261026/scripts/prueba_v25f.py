#!/usr/bin/env python3
"""Sólo prueba, v25f-prueba (26/11/2026): sobre el j de v25f.py aplicado a v25e-prueba.

Nuevos: "rush mut" (niveles al cerrar el mapa), "rush tec" (técnicas tras subir) y "jefe vida" (vida máxima tras -30 %).

Registro en CustomMapData/lat/v25f-1.txt (antes v25e-1.txt); conserva todos los de v25e ("premio", "panel",
"lanza", "tope" con cupos de los jugadores 0 y 1, etc.).
Uso: prueba_v25f.py ENTRADA.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')


def cambia(viejo, nuevo, veces=1):
    global src
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


cambia('call PreloadGenEnd("lat\\\\v25e-1.txt")', 'call PreloadGenEnd("lat\\\\v25f-1.txt")')
cambia('call Reg("inicio v25e-prueba")', 'call Reg("inicio v25f-prueba")')

cambia("""        call Rush_Mutaciones()
        return""", """        call Rush_Mutaciones()
        call Reg("rush mut etapa " + I2S(Etapa_Hechas) + " coloso " + I2S(Mut_Nivel[0]) + "/" + I2S(Cua_Activa[0]) + " piel " + I2S(Mut_Nivel[8]) + "/" + I2S(Cua_Activa[8]) + " robusta " + I2S(Mut_Nivel[133]) + "/" + I2S(Cua_Activa[133]))
        return""")
cambia("""        set x = x + 1
    endloop
    call Tec_Aplicar(p)
endfunction

// v24q: al cerrar""", """        call Reg("rush tec p" + I2S(p) + " x" + I2S(x) + " niv " + I2S(Tec_Niv[p * 200 + x]) + " max " + I2S(Tec_Max[x]) + " t6 " + R2S(Tec_T6[x]))
        set x = x + 1
    endloop
    call Tec_Aplicar(p)
endfunction

// v24q: al cerrar""")
cambia("""        call BM_VidaMax(u, - R2I(GetUnitState(u, UNIT_STATE_MAX_LIFE) * 0.3 + 0.5))
        call SetWidgetLife(u, GetUnitState(u, UNIT_STATE_MAX_LIFE))""", """        call Reg("jefe vida antes " + I2S(R2I(GetUnitState(u, UNIT_STATE_MAX_LIFE))) + " id " + I2S(id))
        call BM_VidaMax(u, - R2I(GetUnitState(u, UNIT_STATE_MAX_LIFE) * 0.3 + 0.5))
        call SetWidgetLife(u, GetUnitState(u, UNIT_STATE_MAX_LIFE))
        call Reg("jefe vida despues " + I2S(R2I(GetUnitState(u, UNIT_STATE_MAX_LIFE))) + " tanda " + I2S(Rush_Tanda()))""")
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v25f-prueba: registro lat\\v25f-1.txt')
