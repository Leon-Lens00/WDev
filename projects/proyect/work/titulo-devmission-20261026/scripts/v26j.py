#!/usr/bin/env python3
"""v26j (27/11/2026), sobre v26i: la marca del golem (Fountain of Souls) se queda mientras el golem está abajo.

Leon: "el efecto que esta junto al golem no desaparece cuando el golem baja, cuando cambio de sitio y sube ahi si, para
poder ubicarlo mejor". La marca ya no se quita al aterrizar: se quita cuando el golem empieza a subir
(DevTienda_Subir) y DevTienda_Mudar la vuelve a poner en el punto siguiente.
Sirve para la normal y la -prueba (en ésta las líneas de registro: "golem abajo, marca sigue" y "golem sube, marca
fuera"; registro en lat/v26j-1.txt).
Uso: v26j.py ENTRADA_V26I.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')
prueba = 'call Reg("golem abajo, marca fuera "' in src

pat = re.compile(U(r'''            // v26i: el golem ya está abajo: fuera la marca\.
(            call Reg\("golem abajo, marca fuera " \+ Reg_B\(DevTienda_Marca != null\)\)
)?            if DevTienda_Marca != null then
                call DestroyEffect\(DevTienda_Marca\)
                set DevTienda_Marca=null
            endif
'''))
assert len(pat.findall(src)) == 1
nuevo = U('            // v26j: la marca sigue con el golem abajo; se quita al subir (DevTienda_Subir).\n')
if prueba:
    nuevo += '            call Reg("golem abajo, marca sigue " + Reg_B(DevTienda_Marca != null))\n'
src = pat.sub(lambda m: nuevo, src)

viejo = '''    if DevTienda_Estado == 0 or DevTienda_Estado == 3 then
        return
    endif
    set DevTienda_H0=GetUnitFlyHeight(Shop_Golem)
'''
assert src.count(viejo) == 1
reg = '        call Reg("golem sube, marca fuera")\n' if prueba else ''
src = src.replace(viejo, U('''    if DevTienda_Estado == 0 or DevTienda_Estado == 3 then
        return
    endif
    // v26j: la marca del golem se va cuando sube para cambiar de sitio.
    if DevTienda_Marca != null then
''') + reg + '''        call DestroyEffect(DevTienda_Marca)
        set DevTienda_Marca=null
    endif
    set DevTienda_H0=GetUnitFlyHeight(Shop_Golem)
''')
if prueba:
    for v, n in (('call PreloadGenEnd("lat\\\\v26i-1.txt")', 'call PreloadGenEnd("lat\\\\v26j-1.txt")'),
                 ('call Reg("inicio v26i-prueba")', 'call Reg("inicio v26j-prueba")')):
        assert src.count(v) == 1, v
        src = src.replace(v, n)
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v26j: marca del golem hasta que sube', '(prueba)' if prueba else '')
