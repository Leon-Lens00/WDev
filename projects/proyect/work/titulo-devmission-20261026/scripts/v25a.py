#!/usr/bin/env python3
"""v25a (26/11/2026), sobre el j de v24z: llamadas del jefe más seguidas.

Leon: con la llamada fija (v24z) puede ser más constante; reducir el intervalo. La primera sigue a los 15-20 s de
salir el jefe; las siguientes cada 20-25 s (1,5 s de carga + 18,5-23,5; antes 1,5 + 40-50).
Uso: v25a.py ENTRADA.j SALIDA.j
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


def tramo_cambia(ini, fin, nuevo):
    """Sustituye desde ini (incluido) hasta fin (excluido)."""
    global src
    ini, fin = U(ini), U(fin)
    assert src.count(ini) == 1, ini[:80]
    i = src.index(ini)
    j = src.index(fin, i)
    src = src[:i] + U(nuevo) + src[j:]


cambia('''    call TimerStart(DevJefe_Reloj, 1.5 + GetRandomReal(40., 50.), false, function DevJefe_Llamar)''',
'''    // v25a: cada 20-25 s (antes 41,5-51,5).
    call TimerStart(DevJefe_Reloj, 1.5 + GetRandomReal(18.5, 23.5), false, function DevJefe_Llamar)''')

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v25a: llamadas cada 20-25 s')
