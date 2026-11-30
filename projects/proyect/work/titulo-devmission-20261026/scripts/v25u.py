#!/usr/bin/env python3
"""v25u (26/11/2026), sobre v25t: columna de mejoras del Refuerzo/premio menos apretada.

Leon, con captura de v25t-prueba: "necesitan un ajuste y tienen mas espacio arriba para acomodarlos bien y no esten
muy estrechos". En v25t: título en Y 200, filas cada 150 con cuadros de 140 (casi pegados) y el icono asomando por el
borde izquierdo del marco. Ahora: título en Y 128, filas a Y 228/396/564/732 (cada 168) con cuadros 400 x 148 y centro
X 1680; icono dentro del marco (cx - 112) y textos tras él (cx - 62).
Uso: v25u.py ENTRADA.j SALIDA.j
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


cambia("Punt_Pieza(p, 380. * 412. / 400., 140. * 412. / 400., 'DS1V')", "Punt_Pieza(p, 400. * 412. / 400., 148. * 412. / 400., 'DS1V')")
cambia('''        set cx = 1690. + dy
        call HealthBars__Place(Premio_Bg[s], cam, cx, 290. + 150. * k, 412.)
        if Premio_Ico[s] != null then
            call HealthBars__Place(Premio_Ico[s], cam, cx - 138., 290. + 150. * k, 398.)
        endif
        if txt then
            // v25t: nombre y descripción a la derecha del icono, alineados a la izquierda.
            call Punt_Pos(Premio_TT[p * 9 + 1 + k], cx - 88., 290. + 150. * k - 30., 0.021)
            call Punt_Pos(Premio_TT[p * 9 + 5 + k], cx - 88., 290. + 150. * k + 6. + 17. * (Premio_Ln[s] - 1), 0.016)
        endif
''', '''        // v25u: filas cada 168 desde Y 228, icono dentro del marco.
        set cx = 1680. + dy
        call HealthBars__Place(Premio_Bg[s], cam, cx, 228. + 168. * k, 412.)
        if Premio_Ico[s] != null then
            call HealthBars__Place(Premio_Ico[s], cam, cx - 112., 228. + 168. * k, 398.)
        endif
        if txt then
            // v25t: nombre y descripción a la derecha del icono, alineados a la izquierda.
            call Punt_Pos(Premio_TT[p * 9 + 1 + k], cx - 62., 228. + 168. * k - 30., 0.021)
            call Punt_Pos(Premio_TT[p * 9 + 5 + k], cx - 62., 228. + 168. * k + 8. + 17. * (Premio_Ln[s] - 1), 0.016)
        endif
''')
cambia('call Punt_Pos(Premio_TT[p * 9], 1690. + dy - 28. * 0.028 * 235., 200., 0.028)',
       'call Punt_Pos(Premio_TT[p * 9], 1680. + dy - 28. * 0.028 * 235., 128., 0.028)')
# Leon: "y agrega su icono a la habilidad que esta aplicando como al arma para tener mejor vista". Segundo icono en la
# esquina de arriba a la derecha del cuadro: el de la categoría del arma (Cat_Tex, el del HUD del arma, 84 x 42) en
# las mejoras de Armas, y el de la técnica (Pan_Tex de la carta) en las de técnica 153/154. Las cartas que ya son la
# técnica no llevan segundo icono.
cambia('unit array Premio_Ico\n', 'unit array Premio_Ico\nunit array Premio_Ico2\n')
cambia('''    set Premio_Ico[s] = Punt_Pieza(p, 72. * 398. / 400., 72. * 398. / 400., Pan_Tex(x))
''', '''    set Premio_Ico[s] = Punt_Pieza(p, 72. * 398. / 400., 72. * 398. / 400., Pan_Tex(x))
    // v25u: icono del arma o de la técnica a la que se aplica.
    if Premio_Ico2[s] != null then
        call RemoveUnit(Premio_Ico2[s])
        set Premio_Ico2[s] = null
    endif
    if i < 2 and e >= 0 and e <= 6 then
        set Premio_Ico2[s] = Punt_Pieza(p, 84. * 398. / 400., 42. * 398. / 400., Cat_Tex[e])
    elseif i >= 2 and (x == 153 or x == 154) and e > 0 then
        set Premio_Ico2[s] = Punt_Pieza(p, 52. * 398. / 400., 52. * 398. / 400., Pan_Tex(e))
    endif
''')
cambia('''        call Hud_Ver(Premio_Ico[p * 4 + k], shown)
''', '''        call Hud_Ver(Premio_Ico[p * 4 + k], shown)
        call Hud_Ver(Premio_Ico2[p * 4 + k], shown)
''')
cambia('''            call HealthBars__Place(Premio_Ico[s], cam, cx - 112., 228. + 168. * k, 398.)
        endif
''', '''            call HealthBars__Place(Premio_Ico[s], cam, cx - 112., 228. + 168. * k, 398.)
        endif
        if Premio_Ico2[s] != null then
            call HealthBars__Place(Premio_Ico2[s], cam, cx + 120., 228. + 168. * k - 34., 398.)
        endif
''')
if 'lat\\\\v25t-1.txt' in src:
    cambia('call PreloadGenEnd("lat\\\\v25t-1.txt")', 'call PreloadGenEnd("lat\\\\v25u-1.txt")')
    cambia('call Reg("inicio v25t-prueba")', 'call Reg("inicio v25u-prueba")')
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v25u: columna de mejoras más holgada')
