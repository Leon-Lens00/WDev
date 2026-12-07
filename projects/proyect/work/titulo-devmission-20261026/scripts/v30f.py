#!/usr/bin/env python3
"""v30f (03/12/2026), sobre v30e. Leon tras jugar v30e:
- "cuando se muestre esto [Ganaste 4 mejoras] apaga la barra de vida de los jugadores para que no choque, y las
  activas al empezar la wave": Barras_Heroes oculta las barras de los héroes mientras Ola_PremioOn.
- "en modelos que no tienen talk no lo sacudas de arriba a abajo, déjalos quietos": fuera el meneo de la charla.
- "agrega un poco de tiempo más para que se pueda leer": espera tras escribir 3 s + 1 s cada 60 letras (antes 2,2 s).
Uso: v30f.py ENTRADA_V30E.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'charla v30e' in src and 'v30f:' not in src
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')


def cambia(viejo, nuevo):
    global src
    assert src.count(viejo) == 1, (src.count(viejo), viejo[:120])
    src = src.replace(viejo, nuevo)


cambia('''            call SetTextTagPos(Barras_Heroe[p], GetUnitX(u) - 42., GetUnitY(u), 230. + GetUnitFlyHeight(u))
            call SetTextTagVisibility(Barras_Heroe[p], Barras_Visible(u))
''', '''            call SetTextTagPos(Barras_Heroe[p], GetUnitX(u) - 42., GetUnitY(u), 230. + GetUnitFlyHeight(u))
            // v30f: ocultas mientras se ven las 4 mejoras de la wave.
            call SetTextTagVisibility(Barras_Heroe[p], Barras_Visible(u) and not Ola_PremioOn)
''')
cambia('''    // Los que no tienen secuencia de habla se mecen mientras se escribe.
    if Chr_Fase == 2 and Chr_Cel >= 5 then
        set bob = 3. * Sin(Chr_T * 14.)
    endif
''', '''    // v30f: los que no tienen secuencia de habla quedan quietos (bob 0).
''')
cambia('        if Chr_T >= 2.2 then\n',
       '        // v30f: más tiempo para leer: 3 s y 1 s más cada 60 letras.\n        if Chr_T >= 3. + Chr_Len / 60. then\n')
out = src.replace('\n', '\r\n') if crlf else src
Path(sys.argv[2]).write_bytes(out.encode('latin-1'))
print('v30f listo')
