#!/usr/bin/env python3
"""Sólo prueba, v26a-prueba (27/11/2026): sobre el j de v26a.py aplicado a v25z-prueba.

Entra directamente en la zona militar (escenario 4, el campo con no-muertos) y sigue a la base de Yetix (5, el
último, pingüinos) y al epílogo. Registro en CustomMapData/lat/v26a-1.txt (antes v25z-1.txt): escenario montado,
raza, puntos, golem, juego de diálogo cargado y páginas abiertas.
Uso: prueba_v26a.py ENTRADA.j SALIDA.j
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


cambia('call PreloadGenEnd("lat\\\\v25z-1.txt")', 'call PreloadGenEnd("lat\\\\v26a-1.txt")')
cambia('call Reg("inicio v25z-prueba")', 'call Reg("inicio v26a-prueba")')
cambia('integer Esc_Elegido = 3\n', 'integer Esc_Elegido = 4\n')
cambia('''    set Esc_Elegido = 3
    set Esc_Final = true
''', '''    // v26a-prueba: directo a la zona militar (campo), luego la base de Yetix.
    set Esc_Elegido = 4
    set Esc_Final = false
''')
cambia('''    set Dlg_Datos2 = dos
''', '''    set Dlg_Datos2 = dos
    call Reg("dialogo juego2=" + Reg_B(dos))
''')
cambia('''    set Dlg_Hasta = Dlg_Desde + 14
    call ConversationOpen()
''', '''    set Dlg_Hasta = Dlg_Desde + 14
    call Reg("dialogo abre esc=" + I2S(Esc_Elegido) + " epi=" + Reg_B(Dlg_Epi) + " juego2=" + Reg_B(Dlg_Datos2) + " paginas=" + I2S(Dlg_Desde) + "-" + I2S(Dlg_Hasta - 1) + " voz0=" + Dlg_VozArchivo(0))
    call ConversationOpen()
''')
cambia('''    call SetCameraPosition(Esc_SX[e * 8 + s], Esc_SY[e * 8 + s])
    call TimerStart(CreateTimer(), 1.0, false, function Etapa_Ver)
''', '''    call SetCameraPosition(Esc_SX[e * 8 + s], Esc_SY[e * 8 + s])
    call Reg("etapa esc=" + I2S(e) + " final=" + Reg_B(Esc_Final) + " raza=" + I2S(Raza) + " " + Raza_Nombre() + " marcas=" + I2S(DevWave_Marcas) + " tienda=" + I2S(Esc_TiendaN[e]) + " municion=" + I2S(Esc_RecN[e]) + " golem=" + I2S(R2I(GetUnitX(Shop_Golem))) + "," + I2S(R2I(GetUnitY(Shop_Golem))) + " heroe0=" + I2S(R2I(GetUnitX(Game_Hero[0]))) + "," + I2S(R2I(GetUnitY(Game_Hero[0]))))
    call TimerStart(CreateTimer(), 1.0, false, function Etapa_Ver)
''')
cambia('''    call DevWave_Marcadores()
    call ExecuteFunc("Shop_Construir")
''', '''    call DevWave_Marcadores()
    call Reg("partida esc=" + I2S(e) + " raza=" + I2S(Raza) + " " + Raza_Nombre() + " marcas=" + I2S(DevWave_Marcas) + " final=" + Reg_B(Esc_Final))
    call ExecuteFunc("Shop_Construir")
''')
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v26a-prueba: registro lat\\v26a-1.txt; directo a la zona militar')
