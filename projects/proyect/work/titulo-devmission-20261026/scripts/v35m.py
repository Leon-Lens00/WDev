#!/usr/bin/env python3
"""v35m (09/12/2026), sobre v35l (y v35l-8, v35l-pistas). Leon: música de MMX Regenesis, un tema por mapa.
- Ronda_TemaIndice: el tema es el del escenario (Esc_Elegido + 1, OleadaTema1-14 de musica_v35m.py); ya no se sortea.
- Los temas de oleada suenan a su velocidad (tono 1,0; los anteriores iban a 1,07). El del diálogo (0) sigue a 1,07.
Uso: v35m.py ENTRADA.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v35l:' in src and 'v35m' not in src and len(sys.argv) == 3


def r(a, b, n=1):
    global src
    if src.count(a) == 0 and src.count(a.encode('utf-8').decode('latin-1')) == n:
        a = a.encode('utf-8').decode('latin-1')
    assert src.count(a) == n, (src.count(a), a[:120])
    src = src.replace(a, b.encode('utf-8').decode('latin-1'))


r('''function Ronda_TemaIndice takes nothing returns integer
    if Mus_Esc != Esc_Elegido then
        set Mus_Esc = Esc_Elegido
        call Mus_Elegir()
    endif
    return Mus_Tema
endfunction''', '''function Ronda_TemaIndice takes nothing returns integer
    // v35m: un tema fijo por escenario (MMX Regenesis): OleadaTema1-14 = escenarios 0-13.
    return Esc_Elegido + 1
endfunction''')
r('''    set Ronda_TemaNuevo = CreateSound(f, true, false, false, 12700, 12700, "")
    call SetSoundPitch(Ronda_TemaNuevo, 1.07)
''', '''    set Ronda_TemaNuevo = CreateSound(f, true, false, false, 12700, 12700, "")
    call SetSoundPitch(Ronda_TemaNuevo, 1.07)
    // v35m: los temas de MMX a su velocidad.
    if i > 0 then
        call SetSoundPitch(Ronda_TemaNuevo, 1.)
    endif
''')
a = ' v35l: votación y LISTO.'
r(a, a + ' v35m: música de MMX, un tema por mapa.')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v35m: cambio de bytes', len(src.encode('latin-1')) - len(Path(sys.argv[1]).read_bytes()))
