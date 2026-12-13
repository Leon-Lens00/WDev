#!/usr/bin/env python3
"""v34m (08/12/2026), sobre v34l (y v34l-8). Leon: «al terminar un mapa y volver a la seleccion, ya debe estar el portal
en stand ya no de birth». En Men_Volver (vuelta al menú entre mapas) el portal sale ya abierto: sólo «stand».
La entrada de la partida (Sel_IntroTic) conserva la Birth con su sonido.
Uso: v34m.py ENTRADA_V34L.j SALIDA.j [--prueba8]
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v34l:' in src and 'v34m:' not in src
prueba8 = sys.argv[3:] == ['--prueba8']
assert sys.argv[3:] in ([], ['--prueba8'])
assert ('v34h-8 (prueba)' in src) == prueba8
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


cambia('''    call Esc_Pon(Sel_Portal, 1.7, 1.7, 1.7)
    call SetUnitAnimation(Sel_Portal, "birth")
    call QueueUnitAnimation(Sel_Portal, "stand")
    set Men_Primera = false''', '''    call Esc_Pon(Sel_Portal, 1.7, 1.7, 1.7)
    // v34m: al volver tras un mapa, el portal ya está abierto (sin Birth).
    call SetUnitAnimation(Sel_Portal, "stand")
    set Men_Primera = false''')
cambia('''// v34l: sin bonus entre waves, espera''', '''// v34m: portal ya abierto al volver al menú entre mapas.
// v34l: sin bonus entre waves, espera''')
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v34m: parche aplicado')
