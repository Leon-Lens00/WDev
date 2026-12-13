#!/usr/bin/env python3
"""v36a (11/12/2026), sobre v35z (y v35z-torre). Leon: una wave por mapa, salvo Village Protectors (3, sus 3 tramos) y
el Santuario Pandaren (2, sus 2 tramos; antes 3). La Torre sigue con 10.
- Ola_Max: Torre 10, VP 3, Santuario 2, resto 1.
- Santuario: sus jefes de antes en las waves 1 y 2 (Panda Wars 2 4 1, Sanctuary 4 6 3); fuera los de la wave 3.
- La wave única trae 5 tipos, como la primera de las de 2 (Fase_Siguiente igual).
- Oro de la wave: 450 / waves del mapa en los mapas de 1 o 2 waves (el mismo oro por mapa que con 2 waves); VP y Torre
  225 por wave como antes.
Uso: v36a.py IN.j OUT.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v35z:' in src and 'v36a' not in src and len(sys.argv) == 3


def r(a, b, n=1):
    global src
    a = a.encode('utf-8').decode('latin-1')
    b = b.encode('utf-8').decode('latin-1')
    assert src.count(a) == n, (src.count(a), a[:120])
    src = src.replace(a, b)


r('''    if Esc_Elegido == 13 then
        return 10
    elseif Esc_Elegido == 3 or Esc_Elegido == 10 then
        return 3
    endif
    return 2
endfunction''', '''    // v36a: 1 wave; VP 3 (sus 3 tramos) y el Santuario 2 (sus 2 tramos).
    if Esc_Elegido == 13 then
        return 10
    elseif Esc_Elegido == 3 then
        return 3
    elseif Esc_Elegido == 10 then
        return 2
    endif
    return 1
endfunction''')
r('''    if r == 5 then
        return 124689
    elseif r == 6 then
        return 153789''', '''    // v36a: el Santuario con 2 waves conserva sus jefes de antes (las cifras 1-3 de Panda Wars y 4-6 de Sanctuary).
    if Esc_Elegido == 10 then
        if r == 11 then
            return 241563
        endif
        return 271463
    endif
    if r == 5 then
        return 124689
    elseif r == 6 then
        return 153789''')
r('''            if Ola_Max() == 2 then
                set DevWave_NTipos=IMinBJ(n, k0 + 5)''', '''            // v36a: también con 1 wave.
            if Ola_Max() <= 2 then
                set DevWave_NTipos=IMinBJ(n, k0 + 5)''')
r('''        if Ola_Max() == 2 then
            set m = IMinBJ(Ronda_Numero, 5 * Ola_W())''', '''        if Ola_Max() <= 2 then
            set m = IMinBJ(Ronda_Numero, 5 * Ola_W())''')
r('''            set v = Tnd_OroB(p, 225)
            set Tnd_GW[p] = Tnd_GW[p] + v''', '''            // v36a: 450 por mapa en los de 1 y 2 waves.
            if Ola_Max() <= 2 then
                set v = Tnd_OroB(p, 450 / Ola_Max())
            else
                set v = Tnd_OroB(p, 225)
            endif
            set Tnd_GW[p] = Tnd_GW[p] + v''')
a = ' v35z: presentación de los jefes de la Torre y de las razas 9-12.'
r(a, a + ' v36a: 1 wave por mapa (VP 3, Santuario 2).')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v36a: cambio de bytes', len(src.encode('latin-1')) - len(Path(sys.argv[1]).read_bytes()))
