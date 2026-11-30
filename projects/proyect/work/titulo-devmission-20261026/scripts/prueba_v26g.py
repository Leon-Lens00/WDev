#!/usr/bin/env python3
"""Sólo prueba, v26g-prueba (27/11/2026): el j de v26f-prueba con v26g.py aplicado; registro en lat/v26g-1.txt, entrada
directa a la Costa del Caribe (como v26f-prueba) y una línea por cada -calibrar.
Uso: prueba_v26g.py ENTRADA.j SALIDA.j   (ENTRADA = v26f-prueba con v26g.py)
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
for viejo, nuevo in (('call PreloadGenEnd("lat\\\\v26f-1.txt")', 'call PreloadGenEnd("lat\\\\v26g-1.txt")'),
                     ('call Reg("inicio v26f-prueba")', 'call Reg("inicio v26g-prueba")'),
                     ('                // v26g: registro de -calibrar (s\xc3\xb3lo en la -prueba).\r\n',
                      '                call Reg("calibrar j" + I2S(p) + " antes " + R2SW(Calib_Antes[p], 1, 1) + " ahora "'
                      ' + R2SW(Camera__ControllerHeight[p], 1, 1) + " zoff " + R2SW(GetCameraField(CAMERA_FIELD_ZOFFSET), 1, 1)'
                      ' + " tienda " + Reg_B(Shop_Open[p]))\r\n')):
    assert src.count(viejo) == 1, viejo
    src = src.replace(viejo, nuevo)
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v26g-prueba: registro lat\\v26g-1.txt, directo al escenario 6, -calibrar al registro')
