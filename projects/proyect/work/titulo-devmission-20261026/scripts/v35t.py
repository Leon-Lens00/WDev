#!/usr/bin/env python3
"""v35t (11/12/2026), sobre v35s. Leon («dale revisión a todas»): el modo ligero de v35s (2 o más R en curso,
Pod_RVivas) también en las R de Tauren (espíritus cada 1,08 s en vez de 0,54), Cairne (kodos igual), Invoker (lluvia de
meteoros cada 1,2 s en vez de 0,6) y Yetix (escarcha cada 0,42 s en vez de 0,21; pingüinos que se deslizan la mitad).
Soldado sin cambio (3 aviones). Sólo el mapa normal.
Uso: v35t.py IN.j OUT.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v35s:' in src and 'v35t' not in src and len(sys.argv) == 3
L = '(1 + IMinBJ(1, Pod_RVivas / 2))'


def r(a, b, n=1):
    global src
    a = a.encode('utf-8').decode('latin-1')
    b = b.encode('utf-8').decode('latin-1')
    assert src.count(a) == n, (src.count(a), a[:120])
    src = src.replace(a, b)


r('if Cop_K[i] >= 20 and Cop_K[i] <= 250 and ModuloInteger(Cop_K[i], 18) == 0 and Cop_N < 185 then',
  f'if Cop_K[i] >= 20 and Cop_K[i] <= 250 and ModuloInteger(Cop_K[i], 18 * {L}) == 0 and Cop_N < 185 then')
r('if Cop_K[i] >= 10 and Cop_K[i] <= Cop_NT[i] - 10 and ModuloInteger(Cop_K[i], 18) == 0 then',
  f'if Cop_K[i] >= 10 and Cop_K[i] <= Cop_NT[i] - 10 and ModuloInteger(Cop_K[i], 18 * {L}) == 0 then')
r('''        if ModuloInteger(k - 80, 20) == 0 then
            call Ink_Lluvia(i)''', f'''        if ModuloInteger(k - 80, 20 * {L}) == 0 then
            call Ink_Lluvia(i)''')
r('''    if ModuloInteger(k, 17) == 3 and k >= 20 and k < 240 then
        call Ytx_Deslizar(i)''', f'''    if ModuloInteger(k, 17 * {L}) == 3 and k >= 20 and k < 240 then
        call Ytx_Deslizar(i)''')
r('''    if ModuloInteger(k, 7) != 1 then
        return false''', f'''    if ModuloInteger(k, 7 * {L}) != 1 then
        return false''')
a = ' v35s: efectos de Fénix, Shinigami, Lob e Ivan aligerados; R simultáneas en modo ligero.'
r(a, a + ' v35t: modo ligero también en Tauren, Cairne, Invoker y Yetix.')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v35t: cambio de bytes', len(src.encode('latin-1')) - len(Path(sys.argv[1]).read_bytes()))
