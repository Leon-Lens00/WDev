#!/usr/bin/env python3
"""v35k (09/12/2026), sobre v35j (y v35j-8, v35j-pistas). Leon: al pulsar COMPRAR (con o sin oro) se elige solo
Impulso extra. Causa: en Tnd_Hit la rama de COMPRAR (k 20) no terminaba con return y el final de la función tomaba
k = 20 como índice de mejora: la 20 es Impulso extra. Arreglo: return tras la compra.
Uso: v35k.py ENTRADA.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v35j:' in src and 'v35k' not in src and len(sys.argv) == 3


def r(a, b, n=1):
    global src
    assert src.count(a) == n, (src.count(a), a[:120])
    src = src.replace(a, b)


r('''        set Tnd_Calla = false
        call Tnd_Pintar(p)
    elseif k >= 30 and k <= 32 then''', '''        set Tnd_Calla = false
        call Tnd_Pintar(p)
        // v35k: sin este return, k 20 seguía abajo como índice de mejora (20 = Impulso extra).
        return
    elseif k >= 30 and k <= 32 then''')
a = ' v35j: 2000 a la derecha, cámara animada, iconos opacos.'
r(a, a + ' v35k: COMPRAR ya no elige Impulso extra.')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v35k: cambio de bytes', len(src.encode('latin-1')) - len(Path(sys.argv[1]).read_bytes()))
