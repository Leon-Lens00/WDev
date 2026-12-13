#!/usr/bin/env python3
"""v36d (11/12/2026), sobre v36c (y v36c-torre). Leon: «una diferente por cada torre y en la 8 actuales otras, como son
musica de megaman X deberia ir en orden correcto, usando las de sigma en la torre».
- Los 8 mapas del menú sólo con temas de escenario de MMX Regenesis: la Ciudad Train (antes IntroLevelSong), el
  Santuario Swamp (antes SigmaFortress3), el Altar GBD (antes SigmaWolf); los otros 5 siguen (Fire, Air, Water,
  Desert, Space).
- Torre, un tema por nivel en orden: SigmaFortress1, 2, 3, 4 y en el nivel 5 la música de
  jefe (BossBattle, Leon); cambia al subir de nivel.
Uso: v36d.py IN.j OUT.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v36c:' in src and 'v36d' not in src and len(sys.argv) == 3


def r(a, b, n=1):
    global src
    a = a.encode('utf-8').decode('latin-1')
    b = b.encode('utf-8').decode('latin-1')
    assert src.count(a) == n, (src.count(a), a[:120])
    src = src.replace(a, b)


r('''    // v35m: un tema fijo por escenario (MMX Regenesis): OleadaTema1-14 = escenarios 0-13.
    return Esc_Elegido + 1''', '''    // v35m: un tema fijo por escenario (MMX Regenesis): OleadaTema1-14 = escenarios 0-13.
    // v36d: Torre por nivel, en orden: SigmaFortress1 (14), 2 (5), 3 (11), 4 (15) y la de jefe BossBattle (16).
    if Esc_Elegido == 13 then
        if Tramo == 1 then
            return 5
        elseif Tramo == 2 then
            return 11
        elseif Tramo == 3 then
            return 15
        elseif Tramo >= 4 then
            return 16
        endif
        return 14
    // v36d: los 8 mapas sólo con temas de escenario: Ciudad Train (3), Santuario Swamp (1), Altar GBD (9).
    elseif Esc_Elegido == 1 then
        return 3
    elseif Esc_Elegido == 10 then
        return 1
    elseif Esc_Elegido == 12 then
        return 9
    endif
    return Esc_Elegido + 1''')
r('''    if Esc_Elegido == 13 then
        call Tor_Entrar()
    endif
''', '''    if Esc_Elegido == 13 then
        call Tor_Entrar()
        // v36d: el tema del nivel nuevo (Ronda_TemaIndice por Tramo).
        call Ronda_TemaPrecargar()
        call Ronda_TemaEmpezar()
    endif
''')
a = ' v36c: memes de Dark Citadel como variantes en la Torre.'
r(a, a + ' v36d: música de MMX en orden, Sigma en la Torre.')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v36d: cambio de bytes', len(src.encode('latin-1')) - len(Path(sys.argv[1]).read_bytes()))
