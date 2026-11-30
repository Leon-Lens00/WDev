#!/usr/bin/env python3
"""v25t (26/11/2026), sobre v25s: el HUD se descolocaba al cambiar de tramo en Village Protectors.

Captura de Leon en la tanda 8 (tramo centro): barras, iconos y presentación del jefe en una franja en medio de la
pantalla. La altura del controlador de cámara (`Camera__ControllerHeight`, suelo bajo `Camera_DummyUnit`) sólo se
calibra al abrir la conversación de cada escenario (`ConversationUI___CalibrateCamera`). `Tramo_Mover` lleva esa unidad
al centro del tramo nuevo, con otro suelo, y el ZOFFSET de la cámara deja de cuadrar con el plano del HUD.
Arreglo: recalibrar en negro, a 0,12 s y 0,24 s del cambio (al menos un cuadro después de mover la unidad), antes del
fundido de entrada (0,3 s). En la de prueba, `lat\\v25t-1.txt`.
Uso: v25t.py ENTRADA.j SALIDA.j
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


cambia('''    call TimerStart(CreateTimer(), 0.3, false, function Tramo_Entrar)
''', '''    // v25t: la unidad de la cámara cambió de suelo; recalibrar la altura del HUD antes del fundido.
    call TimerStart(CreateTimer(), 0.12, false, function ConversationUI___CalibrateCamera)
    call TimerStart(CreateTimer(), 0.24, false, function ConversationUI___CalibrateCamera)
    call TimerStart(CreateTimer(), 0.3, false, function Tramo_Entrar)
''')
# Leon (26/11): "las mejoras tomadas del golem ahora saldran en fila a la derecha, en vertical, en lugar de horizontal
# en la parte baja". Panel del premio (Refuerzo y premio del jefe): 4 filas en una columna a la derecha (centro X 1690,
# filas a Y 290/440/590/740, cuadro 380 x 140), icono a la izquierda y nombre y descripción a su derecha; entra y sale
# por la derecha.
cambia('''            set Premio_Bg[p * 4 + k] = Punt_Pieza(p, 250. * 412. / 400., 260. * 412. / 400., 'DS1V')''',
       '''            set Premio_Bg[p * 4 + k] = Punt_Pieza(p, 380. * 412. / 400., 140. * 412. / 400., 'DS1V')''')
cambia('''    if Premio_T[p] < 0.5 then
        set a = RMaxBJ(0., 1. - Premio_T[p] / 0.5)
        set dy = 700. * a * a * a
    elseif Premio_T[p] > 9.5 then
        set a = RMinBJ(1., (Premio_T[p] - 9.5) / 0.5)
        set dy = 700. * a * a
    endif
    set txt = dy < 220.
''', '''    // v25t: columna a la derecha; dy es el desplazamiento hacia la derecha.
    if Premio_T[p] < 0.5 then
        set a = RMaxBJ(0., 1. - Premio_T[p] / 0.5)
        set dy = 520. * a * a * a
    elseif Premio_T[p] > 9.5 then
        set a = RMinBJ(1., (Premio_T[p] - 9.5) / 0.5)
        set dy = 520. * a * a
    endif
    set txt = dy < 120.
''')
cambia('''        set cx = 960. + 260. * k - 390.
        call HealthBars__Place(Premio_Bg[s], cam, cx, 690. + dy, 412.)
        if Premio_Ico[s] != null then
            call HealthBars__Place(Premio_Ico[s], cam, cx, 625. + dy, 398.)
        endif
        if txt then
            // v25o: nombre 0,021 y descripción 0,016, centrados en el cuadro (renglón de 17 px).
            call Punt_Pos(Premio_TT[p * 9 + 1 + k], cx - StringLength(Premio_Nom[s]) * 0.021 * 235., 702. + dy, 0.021)
            call Punt_Pos(Premio_TT[p * 9 + 5 + k], cx - Premio_W[s] * 0.016 * 235., 742. + 17. * (Premio_Ln[s] - 1) + dy, 0.016)
        endif
''', '''        set cx = 1690. + dy
        call HealthBars__Place(Premio_Bg[s], cam, cx, 290. + 150. * k, 412.)
        if Premio_Ico[s] != null then
            call HealthBars__Place(Premio_Ico[s], cam, cx - 138., 290. + 150. * k, 398.)
        endif
        if txt then
            // v25t: nombre y descripción a la derecha del icono, alineados a la izquierda.
            call Punt_Pos(Premio_TT[p * 9 + 1 + k], cx - 88., 290. + 150. * k - 30., 0.021)
            call Punt_Pos(Premio_TT[p * 9 + 5 + k], cx - 88., 290. + 150. * k + 6. + 17. * (Premio_Ln[s] - 1), 0.016)
        endif
''')
cambia('''        call Punt_Pos(Premio_TT[p * 9], 960. - 28. * 0.028 * 235., 528. + dy, 0.028)''',
       '''        call Punt_Pos(Premio_TT[p * 9], 1690. + dy - 28. * 0.028 * 235., 200., 0.028)''')
if 'lat\\\\v25s-1.txt' in src:
    cambia('call PreloadGenEnd("lat\\\\v25s-1.txt")', 'call PreloadGenEnd("lat\\\\v25t-1.txt")')
    cambia('call Reg("inicio v25s-prueba")', 'call Reg("inicio v25t-prueba")')
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v25t: recalibración de cámara al cambiar de tramo')
