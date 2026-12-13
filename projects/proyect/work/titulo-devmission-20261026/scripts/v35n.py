#!/usr/bin/env python3
"""v35n (09/12/2026), sobre v35m (y v35m-8, v35m-pistas). Leon: «la canción ya suena en el mapa, así se la oye junto a
los diálogos». Al abrir el diálogo de llegada ya no suena Heat Capacity (DialogoTema): empieza el tema del escenario
(Ronda_TemaEmpezar), que sigue sonando en READY y las waves (Ready_Empezar no lo reinicia). El epílogo no cambia.
Uso: v35n.py ENTRADA.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v35m:' in src and 'v35n' not in src and len(sys.argv) == 3


def r(a, b, n=1):
    global src
    if src.count(a) == 0 and src.count(a.encode('utf-8').decode('latin-1')) == n:
        a = a.encode('utf-8').decode('latin-1')
    assert src.count(a) == n, (src.count(a), a[:120])
    src = src.replace(a, b.encode('utf-8').decode('latin-1'))


r('''    if not Dlg_Epi then
        call Ronda_TemaParar()
        call Ronda_TemaPrecargar()
        if Dlg_Tema != null then
            call StopSound(Dlg_Tema, true, false)
        endif
        set Dlg_Tema = Ronda_TemaCrear(0)
        call StartSound(Dlg_Tema)
    endif''', '''    // v35n: el tema del escenario desde la llegada, también durante el diálogo (antes Heat Capacity).
    if not Dlg_Epi then
        call Ronda_TemaPrecargar()
        if Dlg_Tema != null then
            call StopSound(Dlg_Tema, true, false)
            set Dlg_Tema = null
        endif
        call Ronda_TemaEmpezar()
    endif''')
a = ' v35m: música de MMX, un tema por mapa.'
r(a, a + ' v35n: el tema suena desde la llegada.')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v35n: cambio de bytes', len(src.encode('latin-1')) - len(Path(sys.argv[1]).read_bytes()))
