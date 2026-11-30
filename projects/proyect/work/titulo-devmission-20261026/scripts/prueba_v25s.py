#!/usr/bin/env python3
"""Sólo prueba, v25s-prueba (26/11/2026): sobre el j de v25s.py aplicado a v25r-prueba.

Entra directamente en Village Protectors (escenario 3, el último) para probar sus tres tramos y el Pozo del Sol.
Registro en CustomMapData/lat/v25s-1.txt (antes v25r-1.txt) con la espera y el cambio de tramo y el pozo.
Uso: prueba_v25s.py ENTRADA.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


cambia('call PreloadGenEnd("lat\\\\v25r-1.txt")', 'call PreloadGenEnd("lat\\\\v25s-1.txt")')
cambia('call Reg("inicio v25r-prueba")', 'call Reg("inicio v25s-prueba")')
cambia('integer Esc_Elegido = 0\n', 'integer Esc_Elegido = 3\n')
cambia('''    set Esc_Elegido = 0
    set Esc_Final = false
''', '''    // v25s-prueba: directo a Village Protectors.
    set Esc_Elegido = 3
    set Esc_Final = true
''')
cambia('''    call TimerStart(Tramo_Reloj, 0.5, true, function Tramo_Tic)
''', '''    call TimerStart(Tramo_Reloj, 0.5, true, function Tramo_Tic)
    call Reg("tramo espera t=" + I2S(Tramo) + " jefeRonda=" + I2S(JefePres_Ronda) + " pend=" + I2S(Jefe_Pend) + " cogida=" + Reg_B(Tramo_Cogida) + " mapa=" + I2S(s__Wave_activeOnMap[Ronda_Wave]) + " porSalir=" + I2S(s__Wave_remainingUnits[Ronda_Wave]))
''')
cambia('''        call PauseTimer(Tramo_Reloj)
        call Pres_Black(0, 255, 0.35)
''', '''        call PauseTimer(Tramo_Reloj)
        call Reg("tramo limpio t=" + I2S(Tramo) + " quietos=" + I2S(Tramo_Quietos) + " porSalir=" + I2S(s__Wave_remainingUnits[w]))
        call Pres_Black(0, 255, 0.35)
''')
cambia('''    call Recarga_Ronda()
    call TimerStart(CreateTimer(), 0.3, false, function Tramo_Entrar)
''', '''    call Recarga_Ronda()
    call Reg("tramo nuevo t=" + I2S(t) + " puntos=" + I2S(s__Wave_pointCount[Ronda_Wave]) + " marcas=" + I2S(DevWave_Marcas) + " tienda=" + I2S(Esc_TiendaN[3]) + " municion=" + I2S(Esc_RecN[3]) + " golem=" + I2S(R2I(GetUnitX(Shop_Golem))) + "," + I2S(R2I(GetUnitY(Shop_Golem))) + " heroe0=" + I2S(R2I(GetUnitX(Game_Hero[0]))) + "," + I2S(R2I(GetUnitY(Game_Hero[0]))))
    call TimerStart(CreateTimer(), 0.3, false, function Tramo_Entrar)
''')
cambia('''    call SetUnitInvulnerable(Pozo_U, true)
    call Pozo_Morado()
''', '''    call SetUnitInvulnerable(Pozo_U, true)
    call Pozo_Morado()
    call Reg("pozo creado id=" + I2S(GetUnitTypeId(Pozo_U)) + " en=" + I2S(R2I(GetUnitX(Pozo_U))) + "," + I2S(R2I(GetUnitY(Pozo_U))))
''')
cambia('''    call PauseTimer(Pozo_Reloj)
    call SetUnitAnimationByIndex(Pozo_U, 0)
''', '''    call PauseTimer(Pozo_Reloj)
    call SetUnitAnimationByIndex(Pozo_U, 0)
    call Reg("pozo dorado")
''')
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v25s-prueba: registro lat\\v25s-1.txt; directo a Village Protectors')
