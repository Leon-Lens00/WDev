#!/usr/bin/env python3
"""v35b (09/12/2026), sobre v35a (y v35a-8). El script sólo cambia en la variante «pistas» (v35b-pistas): cada clic en
una placa de la tienda o de un hexágono escribe en pantalla qué placa recibió el clic (para ver cuál gana donde se
solapan). Los cambios de v35b están en los modelos (tienda_v35b.py).
Uso: v35b.py ENTRADA_V35A.j SALIDA.j [pistas]
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v35a:' in src and 'v35b:' not in src and len(sys.argv) in (3, 4)
pistas = len(sys.argv) == 4 and sys.argv[3] == 'pistas'
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')


def cambia(viejo, nuevo, veces=1):
    global src
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


cambia('v35a: clics, centrado.', 'v35a: clics, centrado. v35b: capas a distinta profundidad.')
if pistas:
    cambia('''    local integer p = LoadInteger(Tnd_HT, h, 1)
    if not Men_On then
        return
    endif
''', '''    local integer p = LoadInteger(Tnd_HT, h, 1)
    // v35b-pistas: qué placa recibe el clic.
    call DisplayTimedTextToPlayer(Player(p), 0., 0., 6., "|cffff6060placa tienda|r " + I2S(k))
    if not Men_On then
        return
    endif
''')
    cambia('''function Men_Clic takes nothing returns nothing
    call Men_ClicK(LoadInteger(Men_HT, GetHandleId(GetTriggeringTrackable()), 0))
''', '''function Men_Clic takes nothing returns nothing
    // v35b-pistas: qué placa recibe el clic.
    call DisplayTimedTextToPlayer(Player(Men_Host), 0., 0., 6., "|cff60ff60placa hexágono|r " + I2S(LoadInteger(Men_HT, GetHandleId(GetTriggeringTrackable()), 0)))
    call Men_ClicK(LoadInteger(Men_HT, GetHandleId(GetTriggeringTrackable()), 0))
''')
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v35b%s: cambio de bytes' % ('-pistas' if pistas else ''), len(src) - len(Path(sys.argv[1]).read_bytes()))
