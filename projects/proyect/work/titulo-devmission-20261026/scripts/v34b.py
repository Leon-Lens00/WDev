#!/usr/bin/env python3
r"""v34b (07/12/2026), sobre v34a (capturas de Leon): la nebulosa ya no está en la selección de personaje (fondo negro);
aparece al mostrarse el menú de escenarios (Men_Mostrar), a 2910 del ojo del menú, escala 2,8: su capa de fondo
(230·s detrás del origen) ahora cubre la pantalla (con 2,14 quedaba un rectángulo con margen). Telón más atrás
(3500 desde el ojo de la selección, 3980 desde el del menú, escala KX·4400) para no tapar esa capa; visión hasta 3700.
Esfera de 300 a 390 px.
Uso: v34b.py ENTRADA_V34A.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v34a:' in src and 'v34b:' not in src
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


KX4400 = '(0.544 / 718.18930543) * 4400.'
cambia('''    set Sel_Fondo = Sel_Modelo('usF0', 3000.)
    call Esc_Pon(Sel_Fondo, (0.544 / 718.18930543) * 3800., (0.544 / 718.18930543) * 3800., (0.544 / 718.18930543) * 3800.)
    // v34a: la nebulosa mira a 0 (con 270 quedaba de canto).
    set Sel_ModF = 0.
    set Sel_Nebula = Sel_Modelo('usN0', 2430.)
    set Sel_ModF = 270.
    call SetUnitFlyHeight(Sel_Nebula, 0., 0.)
    call Esc_Pon(Sel_Nebula, 2.14, 2.14, 2.14)
''', '''    // v34b: telón a 3500; la nebulosa sale en el menú de escenarios (Men_Mostrar), no aquí.
    set Sel_Fondo = Sel_Modelo('usF0', 3500.)
    call Esc_Pon(Sel_Fondo, %s, %s, %s)
''' % (KX4400, KX4400, KX4400))
cambia('''    local real s = (0.544 / 718.18930543) * 3800.
''', '''    local real s = (0.544 / 718.18930543) * 4400.
''')
cambia('''    set Sel_Fondo = Sel_Modelo('usF0', 3480.)
    call Esc_Pon(Sel_Fondo, s, s, s)
    set Sel_ModF = 0.
    set Sel_Nebula = Sel_Modelo('usN0', 2910.)
    set Sel_ModF = 270.
    call Sel_Mover(Sel_Nebula, 961., 540., 2910.)
    call Esc_Pon(Sel_Nebula, 2.14, 2.14, 2.14)
''', '''    // v34b: telón a 3980 del ojo del menú; la nebulosa la pone Men_Mostrar.
    set Sel_Fondo = Sel_Modelo('usF0', 3980.)
    call Esc_Pon(Sel_Fondo, s, s, s)
''')
cambia('''    set rc = Rect(Sel_CX - 2600., Sel_EY - 800., Sel_CX + 2600., Sel_EY + 3600.)''',
       '''    set rc = Rect(Sel_CX - 2600., Sel_EY - 800., Sel_CX + 2600., Sel_EY + 3700.)''')
cambia('''    set rc = Rect(Sel_CX - 2600., Sel_HY - 1600., Sel_CX + 2600., Sel_HY + 2800.)''',
       '''    set rc = Rect(Sel_CX - 2600., Sel_HY - 1600., Sel_CX + 2600., Sel_HY + 2900.)''')
cambia('''    call SetUnitFlyHeight(Sel_Nebula, 0.872 * (z - 117.), 0.872 * RAbsBJ(z - Sel_CamZ) / 0.03)
''', '')
cambia('''    set Men_Esfera = Sel_Modelo('ubs0', 2000.)
    // v34a: 300 px (antes 380), dentro del aro del portal.
    set s = 300. * (0.544 / 718.18930543) * 2000. / (2. * 78.54)''', '''    // v34b: la nebulosa aparece con el menú (mira a 0; escala 2,8 para que su capa de fondo cubra la pantalla).
    if Sel_Nebula == null then
        set Sel_ModF = 0.
        set Sel_Nebula = Sel_Modelo('usN0', 2910.)
        set Sel_ModF = 270.
        call Sel_Mover(Sel_Nebula, 961., 540., 2910.)
        call Esc_Pon(Sel_Nebula, 2.8, 2.8, 2.8)
    endif
    set Men_Esfera = Sel_Modelo('ubs0', 2000.)
    // v34b: 390 px (v34a 300).
    set s = 390. * (0.544 / 718.18930543) * 2000. / (2. * 78.54)''')

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v34b: nebulosa sólo en el menú y esfera mayor')
