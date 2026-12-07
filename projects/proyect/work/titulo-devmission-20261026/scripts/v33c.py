"""v33c (06/12/2026), sobre v33b. Leon: «durante la presentación colocar la hora de mediodía, al terminar lo regresas a
su hora de antes». JefePres_Iniciar guarda la hora (la del día está parada desde Storm_Oscuro) y pone las 12:00;
JefePres_Fin la devuelve.

Uso: v33c.py J_ENTRADA J_SALIDA
"""
import sys
from pathlib import Path

J_IN, J_OUT = sys.argv[1:3]
src = Path(J_IN).read_text(encoding='latin-1')


def cambia(viejo, nuevo, n=1):
    global src
    viejo, nuevo = viejo.encode('utf-8').decode('latin-1'), nuevo.encode('utf-8').decode('latin-1')
    assert src.count(viejo) == n, (src.count(viejo), viejo[:80])
    src = src.replace(viejo, nuevo)


cambia('\nendglobals\n', '\n// v33c\nreal JefePres_Hora = 12.\nendglobals\n')
cambia('''    set JefePres_Activa = true
    set JefePres_Anim = false''', '''    // v33c: mediodía durante la presentación; JefePres_Fin devuelve la hora de antes.
    if not JefePres_Activa then
        set JefePres_Hora = GetFloatGameState(GAME_STATE_TIME_OF_DAY)
    endif
    call SetFloatGameState(GAME_STATE_TIME_OF_DAY, 12.)
    set JefePres_Activa = true
    set JefePres_Anim = false''')
cambia('''    set JefePres_Activa = false
    call JefeTx_Aplicar(0)''', '''    // v33c: la hora de antes de la presentación.
    if JefePres_Activa then
        call SetFloatGameState(GAME_STATE_TIME_OF_DAY, JefePres_Hora)
    endif
    set JefePres_Activa = false
    call JefeTx_Aplicar(0)''')
Path(J_OUT).write_text(src, encoding='latin-1')
print('v33c ok: mediodía en la presentación de jefes')
