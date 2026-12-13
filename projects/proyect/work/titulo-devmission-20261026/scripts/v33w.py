#!/usr/bin/env python3
r"""v33w (07/12/2026), sobre v33v: marco más doble (seleccion_v33w.py) y retrato a 209 px de alto (antes 238), para que
lo que algunos retratos sacan fuera de su pared (Lob, Shinigami, ~8 %) quede bajo la banda del marco. Chat
«-selret N»: el retrato a N px de alto (lo vuelve a crear para quien ya eligió).
Uso: v33w.py ENTRADA_V33V.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'Sel_MarcoD' in src and 'Sel_RetH' not in src
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


cambia('    real Sel_MarcoD = 110.\n', '    real Sel_MarcoD = 110.\n    real Sel_RetH = 209.\n')
cambia('''    // v33u: 238 px de alto (pared 310 × 238), dentro del marco doble de 318 × 246.
    local real s = 238. * (0.302 / 387.73819261) * 140. / 21.4
''', '''    // v33w: Sel_RetH px de alto (209: pared 272 × 209), dentro del hueco de 274 × 202 del marco doble.
    local real s = Sel_RetH * (0.302 / 387.73819261) * 140. / 21.4
''')
cambia('''    if Sel_On and SubString(s, 0, 10) == "-selmarco " then''', '''    local integer p = 0
    // v33w: «-selret N»: el retrato a N px de alto.
    if Sel_On and SubString(s, 0, 8) == "-selret " then
        set Sel_RetH = RMaxBJ(10., S2R(SubString(s, 8, StringLength(s))))
        loop
            exitwhen p > 7
            if Sel_RetU[p] != null then
                call Sel_Retrato(p, Sel_Pick[p])
            endif
            set p = p + 1
        endloop
        call DisplayTimedTextToPlayer(GetTriggerPlayer(), 0., 0., 5., "Retrato a " + R2S(Sel_RetH))
        return
    endif
    if Sel_On and SubString(s, 0, 10) == "-selmarco " then''')
cambia('            call TriggerRegisterPlayerChatEvent(t, Player(p), "-selmarco ", false)\n',
       '            call TriggerRegisterPlayerChatEvent(t, Player(p), "-selmarco ", false)\n'
       '            call TriggerRegisterPlayerChatEvent(t, Player(p), "-selret ", false)\n')

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v33w: marco más doble y retrato a 209')
