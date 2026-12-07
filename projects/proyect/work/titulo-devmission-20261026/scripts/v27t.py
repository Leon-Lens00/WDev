#!/usr/bin/env python3
"""v27t (30/11/2026), sobre v27s. Sobrecarga: 10 s de fuego continuo hasta el tope (antes 7) y, al llegar al tope, el
arma se enfría del todo en 5 s (antes 12; sin tope sigue en 12 s). Vida de élites y jefes en objetos_v27t.py.

Leon: "restauracion de sobrecarga al llegar a tope sera de 5 segundos, y la sobrecarga a fuego continuo subir a 10".
Uso: v27t.py ENTRADA_V27S.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:200])
    src = src.replace(viejo, nuevo)


assert 'v27t' not in src
cambia('''Arm_IntJ(p, w) * ( 1. / ( 7. * ( 1. + Sob_Mej[p * 7 + c] ) ) + 1. / 12. )''',
       '''Arm_IntJ(p, w) * ( 1. / ( 10. * ( 1. + Sob_Mej[p * 7 + c] ) ) + 1. / 12. )''')
cambia('''                    if Sob_Calor[i] > 0. then
                        set Sob_Calor[i]=Sob_Calor[i] - 0.05 / 12.
''', '''                    // v27t: bloqueada (llegó al tope), del máximo a 0 en 5 s (Leon); si no, en 12 s.
                    if Sob_Calor[i] > 0. and Sob_Bloq[i] then
                        set Sob_Calor[i]=Sob_Calor[i] - 0.05 / 5.
                        if Sob_Calor[i] <= 0. then
                            set Sob_Calor[i]=0.
                            set Sob_Bloq[i]=false
                        endif
                    elseif Sob_Calor[i] > 0. then
                        set Sob_Calor[i]=Sob_Calor[i] - 0.05 / 12.
''')
var = ''
mm = re.search(r'call Reg\("inicio v27s-([a-z0-9-]+)"\)', src)
if mm:
    var = mm.group(1)
    cambia('call Reg("inicio v27s-%s")' % var, 'call Reg("inicio v27t-%s")' % var)
for x, y in (('call PreloadGenEnd("lat\\\\v27s-1.txt")', 'call PreloadGenEnd("lat\\\\v27t-1.txt")'),
             ('"lat\\\\v27s-lan-j"', '"lat\\\\v27t-lan-j"'),
             ('"lat\\\\v27s-registro-j"', '"lat\\\\v27t-registro-j"')):
    assert src.count(x) <= 1, x
    src = src.replace(x, y)
assert 'v27s-' not in re.sub(r'//[^\n]*', '', src), 'quedan nombres v27s'
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v27t: sobrecarga 10 s y enfriado 5 s', var and '(registro %s)' % var)
