#!/usr/bin/env python3
"""v30e (03/12/2026), sobre v30d: ajustes visuales que pidió Leon tras jugar v30d.
- "Ganaste 4 mejoras": la fila de 4 cuadros más al centro (cada 400 desde X 360; antes cada 436 desde 306).
- Charla: cuadro nuevo con el diseño del panel del diálogo de llegada (charla_v30e.py): bloque del retrato a la
  izquierda y panel de rejilla. Nombre dentro del panel, texto claro, retrato en el hueco nuevo (centro 75, 87 del
  cuadro de 540 × 170, 120 de lado) y algo más pequeño.
- Selección de héroe: el nombre del héroe baja dentro del marco (no pisa el borde) y "Modo de Juego" pasa al hueco
  entre "Tiempo de selección" y las celdas (Y 216; antes 128, encima del reloj).
Uso: v30e.py ENTRADA_V30D.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'function Chr_Hud' in src and 'charla v30e' not in src
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')


def cambia(viejo, nuevo):
    global src
    assert src.count(viejo) == 1, (src.count(viejo), viejo[:120])
    src = src.replace(viejo, nuevo)


# Fila de mejoras
cambia('''        // v30c: cuadros cada 436 desde X 306, a la altura 330; icono dentro del marco.
        set cx = 306. + 436. * k
''', '''        // v30e: cuadros cada 400 desde X 360 (más al centro), a la altura 330; icono dentro del marco.
        set cx = 360. + 400. * k
''')
# Selección de héroe
cambia("    set Hero_Bg[6] = Title_Pic('uidb', 967, 128, 420, 32, 404, 'DT2U')\n",
       "    // v30e: en el hueco entre \"Tiempo de selección\" y las celdas (antes Y 128, encima del reloj).\n"
       "    set Hero_Bg[6] = Title_Pic('uidb', 967, 216, 420, 32, 404, 'DT2U')\n")
cambia('        call Tx_At(Hab_NomTag, 1487, 222, 0.03, Hab_NomW[c])\n',
       '        // v30e: dentro del marco, bajo su borde superior (antes 222, encima del borde).\n'
       '        call Tx_At(Hab_NomTag, 1487, 258, 0.03, Hab_NomW[c])\n')
# Charla: colores claros sobre el panel azul
viejo = src[src.index('function Chr_Color takes'):]
viejo = viejo[:viejo.index('endfunction\n') + len('endfunction\n')]
COL = [(255, 170, 60), (120, 185, 255), (255, 95, 95), (255, 150, 40), (205, 140, 255), (160, 225, 110),
       (255, 90, 110), (130, 225, 255), (210, 210, 225)]
nuevo = '// charla v30e: colores claros, el panel es azul oscuro.\nfunction Chr_Color takes integer ui, texttag t, integer c returns nothing\n'
for c, (r, g, b) in enumerate(COL):
    nuevo += f'    {"if" if c == 0 else "elseif"} c == {c} then\n        call JefeTx_Color(ui, t, {r}, {g}, {b})\n'
nuevo += '    endif\nendfunction\n'
cambia(viejo, nuevo)
cambia('''    call HealthBars__Place(Chr_Caja[p], cam, 1650. + x, 745., 425.)
    if Chr_Ret[p] != null then
        call HealthBars__Place(Chr_Ret[p], cam, 1463. + x, 760. + bob, Chr_RetD)
    endif
''', '''    // v30e: hueco del retrato con centro (75, 87) desde la esquina (1380, 660) del cuadro.
    call HealthBars__Place(Chr_Caja[p], cam, 1650. + x, 745., 425.)
    if Chr_Ret[p] != null then
        call HealthBars__Place(Chr_Ret[p], cam, 1455. + x, 751. + bob, Chr_RetD)
    endif
''')
cambia('call JefeTx_Color(Chr_TT[p * 5 + 1 + k], s__UIText_text[Chr_TT[p * 5 + 1 + k]], 30, 30, 36)',
       'call JefeTx_Color(Chr_TT[p * 5 + 1 + k], s__UIText_text[Chr_TT[p * 5 + 1 + k]], 236, 240, 248)')
cambia('Chr_Corte(k, n), 0.018)', 'Chr_Corte(k, n), 0.0175)')
cambia('''    call Punt_Pos(Chr_TT[p * 5], 1398. + x, 677., 0.022)
''', '''    // v30e: nombre y texto dentro del panel de rejilla.
    call Punt_Pos(Chr_TT[p * 5], 1560. + x, 707., 0.022)
''')
cambia('call Punt_Pos(Chr_TT[p * 5 + 1 + k], 1544. + x, 712. + 26. * k, 0.018)',
       'call Punt_Pos(Chr_TT[p * 5 + 1 + k], 1560. + x, 734. + 22. * k, 0.0175)')
cambia('    set Chr_RetS = 118. * (0.302 / 387.73819261) * Chr_RetD / 21.4\n',
       '    // v30e: 108 px, para el hueco de 120.\n    set Chr_RetS = 108. * (0.302 / 387.73819261) * Chr_RetD / 21.4\n')
out = src.replace('\n', '\r\n') if crlf else src
Path(sys.argv[2]).write_bytes(out.encode('latin-1'))
print('v30e listo')
