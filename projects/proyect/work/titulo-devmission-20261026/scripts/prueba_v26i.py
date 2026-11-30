#!/usr/bin/env python3
"""Sólo prueba, v26i-prueba (27/11/2026): el j de v26h-prueba con v26i.py aplicado; registro en lat/v26i-1.txt, entrada
directa a la Costa del Caribe (como v26f-prueba) y líneas de la caja de élite, las 15 primeras voladoras y la marca del
golem (creada y quitada al aterrizar).
Uso: prueba_v26i.py ENTRADA.j SALIDA.j   (ENTRADA = v26h-prueba con v26i.py)
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
U = lambda s: s.encode('utf-8').decode('latin-1')
for viejo, nuevo in (
        ('call PreloadGenEnd("lat\\\\v26h-1.txt")', 'call PreloadGenEnd("lat\\\\v26i-1.txt")'),
        ('call Reg("inicio v26h-prueba")', 'call Reg("inicio v26i-prueba")'),
        ('                // v26i: registro de la caja (sólo en la -prueba).\r\n',
         '                call Reg("caja elite j" + I2S(p) + " cat " + I2S(k) + " balas " + I2S(Arm_Clip[a]) + "/"'
         ' + I2S(Arm_MagJ(p, w)) + " reserva " + I2S(Arm_Rva[a]))\r\n'),
        ('        // v26i: registro de voladoras (sólo en la -prueba).\r\n',
         '        if Vol_N <= 15 then\r\n            call Reg("vuela " + GetUnitName(u) + " alto " + R2SW(GetUnitFlyHeight(u), 1, 0)'
         ' + " pedido " + R2SW(h, 1, 0))\r\n        endif\r\n'),
        ('    // v26i: registro de la marca (sólo en la -prueba).\r\n',
         '    call Reg("marca golem punto " + I2S(k) + " de " + I2S(Esc_TiendaN[Esc_Elegido]) + " x " + R2SW(DevTienda_X[k], 1, 0)'
         ' + " y " + R2SW(DevTienda_Y[k], 1, 0))\r\n'),
        ('            // v26i: el golem ya está abajo: fuera la marca.\r\n',
         '            // v26i: el golem ya está abajo: fuera la marca.\r\n            call Reg("golem abajo, marca fuera "'
         ' + Reg_B(DevTienda_Marca != null))\r\n')):
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == 1, viejo
    src = src.replace(viejo, nuevo)
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v26i-prueba: registro lat\\v26i-1.txt, caja, voladoras y marca del golem')
