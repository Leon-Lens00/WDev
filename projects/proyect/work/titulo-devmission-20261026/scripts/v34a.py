#!/usr/bin/env python3
r"""v34a (07/12/2026), sobre v33z (captura de Leon): la nebulosa ('usN0', girada 90° sobre X) se crea mirando a 0°;
con 270° como las demás piezas quedaba de canto (franjas que se alejaban a la derecha). Portal medido en su modelo:
aro de radio ~209 con el centro a ~210 sobre el origen (antes se suponía 270), así que en el menú quedaba 47 px bajo el
centro y tapado por la esfera. Ahora: portal 1,45 en la selección (arco a ~45 px del borde), crece a 1,70 al alejarse
y su aro queda centrado en el ojo del menú (altura 1117 − 210·1,70 = 760), ~220 px de radio; esfera a 300 px.
Uso: v34a.py ENTRADA_V33Z.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v33z:' in src and 'v34a:' not in src
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


cambia('''    boolean Sel_Saliendo = false
''', '''    boolean Sel_Saliendo = false
    // v34a: orientación con la que Sel_Modelo crea la pieza (la nebulosa girada va a 0).
    real Sel_ModF = 270.
''')
cambia('''    local unit u = CreateUnit(CAMERA_DUMMY_PLAYER, id, Sel_EX, Sel_EY + r, 270.)''',
       '''    local unit u = CreateUnit(CAMERA_DUMMY_PLAYER, id, Sel_EX, Sel_EY + r, Sel_ModF)''')
cambia('''    set Sel_Nebula = Sel_Modelo('usN0', 2430.)
''', '''    // v34a: la nebulosa mira a 0 (con 270 quedaba de canto).
    set Sel_ModF = 0.
    set Sel_Nebula = Sel_Modelo('usN0', 2430.)
    set Sel_ModF = 270.
''')
cambia('''    set Sel_Nebula = Sel_Modelo('usN0', 2910.)
''', '''    set Sel_ModF = 0.
    set Sel_Nebula = Sel_Modelo('usN0', 2910.)
    set Sel_ModF = 270.
''')
cambia('''    call SetUnitFlyHeight(Sel_Portal, 0., 0.)
    call Esc_Pon(Sel_Portal, 1.3, 1.3, 1.3)''', '''    call SetUnitFlyHeight(Sel_Portal, 0., 0.)
    // v34a: 1,45 (arco a ~45 px del borde de arriba).
    call Esc_Pon(Sel_Portal, 1.45, 1.45, 1.45)''')
cambia('''    call SetUnitFlyHeight(Sel_Portal, 766., 0.)
    call Esc_Pon(Sel_Portal, 1.3, 1.3, 1.3)''', '''    // v34a: aro centrado en el ojo del menú (centro a 210·s sobre el origen), ~220 px de radio.
    call SetUnitFlyHeight(Sel_Portal, 760., 0.)
    call Esc_Pon(Sel_Portal, 1.7, 1.7, 1.7)''')
cambia('''        set Sel_CamD = Men_D0 + (1280. - Men_D0) * g
        set z = 883. + 234. * g
''', '''        set Sel_CamD = Men_D0 + (1280. - Men_D0) * g
        set z = 883. + 234. * g
        // v34a: el portal crece de 1,45 a 1,70 y baja a 760 para quedar centrado en el menú.
        call Esc_Pon(Sel_Portal, 1.45 + 0.25 * g, 1.45 + 0.25 * g, 1.45 + 0.25 * g)
        call SetUnitFlyHeight(Sel_Portal, 766. - 6. * g, 0.)
''')
cambia('''    set s = 380. * (0.544 / 718.18930543) * 2000. / (2. * 78.54)''',
       '''    // v34a: 300 px (antes 380), dentro del aro del portal.
    set s = 300. * (0.544 / 718.18930543) * 2000. / (2. * 78.54)''')

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v34a: nebulosa a 0° y portal centrado en el menú')
