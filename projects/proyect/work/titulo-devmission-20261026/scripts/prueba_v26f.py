#!/usr/bin/env python3
"""Sólo prueba, v26f-prueba (27/11/2026): el j de v26e-prueba con v26f.py aplicado, registro en lat/v26f-1.txt y
entrada directa (Esc_Saltar, tras elegir héroe) a la Costa del Caribe, escenario 6, como último (Esc_Final).
Uso: prueba_v26f.py ENTRADA.j SALIDA.j   (ENTRADA = v26e-prueba con v26f.py)
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
for viejo, nuevo in (('call PreloadGenEnd("lat\\\\v26e-1.txt")', 'call PreloadGenEnd("lat\\\\v26f-1.txt")'),
                     ('call Reg("inicio v26e-prueba")', 'call Reg("inicio v26f-prueba")'),
                     ('    set Esc_Elegido = 4\r\n    set Esc_Final = false\r\n    call Reg("sin votacion de escenario")',
                      '    // v26f-prueba: directo a la Costa del Caribe.\r\n'
                      '    set Esc_Elegido = 6\r\n    set Esc_Final = true\r\n    call Reg("sin votacion de escenario")')):
    assert src.count(viejo) == 1, viejo
    src = src.replace(viejo, nuevo)
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v26f-prueba: registro lat\\v26f-1.txt, directo al escenario 6')
