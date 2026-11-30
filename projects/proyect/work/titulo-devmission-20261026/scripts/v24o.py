#!/usr/bin/env python3
"""v24o (25/11/2026), sobre v24n: lo que vio Leon en v24n (docs/planes/devmission-v24n.md, sección v24o).

- Indicador de la bolsa: el centinela 1000000000000. desborda en 1.27b (la parte entera se lee como entero de 32 bits:
  -727379968), así que nunca había bolsa "más cercana". Pasa a 2000000000. (cabe en 32 bits y supera cualquier
  distancia² del mapa). Registro v24n-prueba e informe 2026-11-25-164357-devmission-indicador-bolsa-literal.md.
- READY: se coloca en el tick del HUD (0,01 s), junto a las demás piezas, para que no se descuadre al mover la cámara;
  su reloj también cuenta a 0,01.
- Resultado de Mutación Evo (Mut_Hud): todo el cuadro 120 px más arriba.
Uso: v24o.py ENTRADA.j SALIDA.j (también sobre el j de prueba_v24n.py)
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


# ---------------------------------------------------------------- bolsa
cambia('''    local real m = 1000000000000.
''', '''    // v24o: 1e12 desbordaba (entero de 32 bits en el literal) y el indicador no salía nunca.
    local real m = 2000000000.
''')
cambia('''    if m >= 1000000000000. then
''', '''    if m >= 2000000000. then
''')
assert '000000000000.' not in src

# ---------------------------------------------------------------- READY en el tick del HUD
cambia('''    set Ready_T = Ready_T + 0.02
    if Ready_T < 2.8 then
        loop
            exitwhen p > 11
            if Ready_U[p] != null then
                call HealthBars__Place(Ready_U[p], Game_Cam[p], 961., 432.323669, 395.)
            endif
            set p = p + 1
        endloop
    else
        call Ready_Quitar()
    endif''', '''    // v24o: a 0,01 s; la pieza la coloca el tick del HUD.
    set Ready_T = Ready_T + 0.01
    if Ready_T >= 2.8 then
        call Ready_Quitar()
    endif''')
cambia('''    call TimerStart(Ready_Reloj, 0.02, true, function Ready_Tick)''',
       '''    call TimerStart(Ready_Reloj, 0.01, true, function Ready_Tick)''')
cambia('''            call DevTienda_Hud(p , cam)
''', '''            call DevTienda_Hud(p , cam)
            // v24o: READY con las demás piezas del HUD, en el mismo tick que la cámara.
            if Ready_U[p] != null then
                call HealthBars__Place(Ready_U[p], cam, 961., 432.323669, 395.)
            endif
''')

# ---------------------------------------------------------------- Mutación Evo más arriba
cambia('''    if not shown then
        return
    endif
    set k = 0
    loop
        exitwhen k > 2
        // v19v: ventana de la tienda con icono y nombre, y debajo el cuadro de la descripción.''', '''    if not shown then
        return
    endif
    // v24o: todo el cuadro 120 px más arriba (Leon: quedaba muy abajo).
    set dy = dy - 120.
    set k = 0
    loop
        exitwhen k > 2
        // v19v: ventana de la tienda con icono y nombre, y debajo el cuadro de la descripción.''')

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v24o: indicador de bolsa, READY en el tick del HUD, Mutación Evo 120 px arriba')
