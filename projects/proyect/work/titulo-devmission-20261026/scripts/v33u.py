#!/usr/bin/env python3
r"""v33u (07/12/2026), sobre v33t, tras la captura de Leon: el marco del retrato pasa a uno propio de doble borde fino
redondeado ('usM0', SelMarco.mdx de seleccion_v33u.py) a 60 delante del ojo, delante del retrato (CellFrame no
combinaba y el pelo lo atravesaba); el retrato baja a 238 px de alto para no asomar por las esquinas. Las cajas
SupCaja van en 9 piezas (en el modelo de la pantalla). Uso: v33u.py ENTRADA_V33T.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'Sel_Retrato' in src and 'usM0' not in src
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


cambia('    local real s = 248. * (0.302 / 387.73819261) * 140. / 21.4\n',
       '    // v33u: 238 px de alto (pared 310 × 238), dentro del marco doble de 318 × 246.\n'
       '    local real s = 238. * (0.302 / 387.73819261) * 140. / 21.4\n')
cambia('''    // v33t: marco del retrato (CellFrame) delante de él (130 contra 140), tapa el corte de la pared.
    set Sel_Marco = Title_Pic('uidb', 215., 320., 334., 258., 130., 'DT2P')
    call Sel_Mover(Sel_Marco, 215., 320., 130.)
''', '''    // v33u: marco doble propio ('usM0') a 60, delante del retrato (a 140); su banda opaca tapa el corte de la pared.
    set Sel_Marco = Sel_Modelo('usM0', 60.)
''')

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v33u: marco doble propio')
