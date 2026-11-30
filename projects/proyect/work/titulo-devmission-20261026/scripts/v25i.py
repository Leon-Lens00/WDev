#!/usr/bin/env python3
"""v25i (26/11/2026), sobre el j de v25h: sin oro en Rush Mode.

Leon (26/11): en Rush los pulls no se compran, así que el oro y la munición del golem se quitan. El Premio del jefe
sigue apagado (decisión confirmada).
- Oro_Dar no hace nada en Rush: ni los 300 por oleada, ni Codicia, Ahorro o reembolsos. El oro se queda en 0 (lo pone
  a 0 el inicio), así que la compra de balas, vida y "Abastecer todo" de la pantalla vieja del golem tampoco es
  posible. El golem sigue: es la entrada a la tienda de cartas.
Uso: v25i.py ENTRADA.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


cambia('''function Oro_Dar takes integer p, integer n returns nothing
''', '''function Oro_Dar takes integer p, integer n returns nothing
    // v25i Rush: sin oro (Leon).
    if Rush_Modo then
        return
    endif
''')

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v25i: sin oro en Rush')
