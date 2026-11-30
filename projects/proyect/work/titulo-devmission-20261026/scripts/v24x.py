#!/usr/bin/env python3
"""v24x (26/11/2026), sobre el j de v24w: noche más oscura.

Leon, tras jugar v24v: "hazlo más oscuro el escenario... más noche la hora del juego". El modelo de día y noche
(noche_v24x.cjs) trae una meseta a las 23,0 h con la luz directa y la ambiental a 0,02 (a las 0 h eran 0,05); la
partida de noche (Variante 2) pasa a esa hora (Noche_Hora). El tutorial sigue a las 0 h; día y tarde igual.
Uso: v24x.py ENTRADA.j SALIDA.j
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


def tramo_cambia(ini, fin, nuevo):
    """Sustituye desde ini (incluido) hasta fin (excluido)."""
    global src
    ini, fin = U(ini), U(fin)
    assert src.count(ini) == 1, ini[:80]
    i = src.index(ini)
    j = src.index(fin, i)
    src = src[:i] + U(nuevo) + src[j:]



cambia('real Dia_Hora= 3.0\n', '''real Dia_Hora= 3.0
// v24x: noche de la partida, en la meseta oscura del modelo de día y noche (noche_v24x.cjs).
real Noche_Hora= 23.0
''')
cambia('''        call SetFloatGameState(GAME_STATE_TIME_OF_DAY, 0.)
        set Storm_TF_zstart = 1500.''', '''        call SetFloatGameState(GAME_STATE_TIME_OF_DAY, Noche_Hora)
        set Storm_TF_zstart = 1500.''')

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v24x: noche a las 23 h, más oscura')
