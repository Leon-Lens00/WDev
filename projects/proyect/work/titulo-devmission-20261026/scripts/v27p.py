#!/usr/bin/env python3
"""v27p (29/11/2026), sobre v27p. Llamadas y portales más espaciados; primeros 1 s después de salir el jefe.

Leon: "hay que aumentar los intervalos de cast de refuerzos y portales como tambien la generacion de los mismos portales
un 50% adicional, pero ahora los portales y refuerzos ya se castean cuando el jefe apenas sale, pongamosle un segundo
luego de salir para que ejecute ambos".
- Llamadas de jefe: Rush 45-52,5 s (antes 30-35), fuera de Rush 37,5-45 s (antes 25-30), carga de 1,5 s incluida.
- Portales: uno cada 30-37,5 s por jefe (antes 20-25); cada portal saca su tanda cada 15 s (antes 10).
- Primera llamada y primer portal: 1 s después de salir el jefe (antes 10-20 s).
Uso: v27p.py ENTRADA_V27O.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def funcion(nombre):
    m = re.search(r'^( *)function ' + re.escape(nombre) + r' takes[^\n]*\n', src, re.M)
    assert m, nombre
    fin = src.index('\n' + m.group(1) + 'endfunction\n', m.end()) + len(m.group(1)) + len('endfunction\n') + 1
    return src[m.start():fin]


def cambia_en(nombre, viejo, nuevo):
    global src
    f = funcion(nombre)
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(f) == 1 and f.count(viejo) == 1, (nombre, f.count(viejo), viejo[:120])
    src = src.replace(f, f.replace(viejo, nuevo))


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:200])
    src = src.replace(viejo, nuevo)


# Intervalos ×1,5.
cambia_en('DevJefe_Llamar', 'call TimerStart(DevJefe_Reloj, 1.5 + GetRandomReal(28.5, 33.5), false, function DevJefe_Llamar)',
          '// v27p: ×1,5 (antes 30-35 s).\n        call TimerStart(DevJefe_Reloj, 1.5 + GetRandomReal(43.5, 51.), false, function DevJefe_Llamar)')
cambia_en('DevJefe_Llamar', 'call TimerStart(DevJefe_Reloj, 1.5 + GetRandomReal(23.5, 28.5), false, function DevJefe_Llamar)',
          '// v27p: ×1,5 (antes 25-30 s).\n        call TimerStart(DevJefe_Reloj, 1.5 + GetRandomReal(36., 43.5), false, function DevJefe_Llamar)')
cambia_en('DevJefeB_Llamar', 'call TimerStart(DevJefeB_Reloj, 1.5 + GetRandomReal(28.5, 33.5), false, function DevJefeB_Llamar)',
          '// v27p: ×1,5 (antes 30-35 s).\n    call TimerStart(DevJefeB_Reloj, 1.5 + GetRandomReal(43.5, 51.), false, function DevJefeB_Llamar)')
cambia_en('Por_LanzarA', 'GetRandomReal(20., 25.)', 'GetRandomReal(30., 37.5)')
cambia_en('Por_LanzarB', 'GetRandomReal(20., 25.)', 'GetRandomReal(30., 37.5)')
cambia_en('Por_Tic', '                set Por_Sig[i] = t + 10.\n',
          '                // v27p: cada 15 s (antes 10).\n                set Por_Sig[i] = t + 15.\n')
# Primera llamada y primer portal 1 s después de salir el jefe.
cambia_en('DevJefe_Aparece', '''    // v27e Rush: primera llamada y primer portal a la mitad de su intervalo (30-35 s y 20-25 s).
    if b then
        call TimerStart(DevJefeB_Reloj, GetRandomReal(15., 17.5), false, function DevJefeB_Llamar)
        call TimerStart(DevJefeB_Portal, GetRandomReal(10., 12.5), false, function Por_LanzarB)
    elseif Rush_Modo then
        call TimerStart(DevJefe_Reloj, GetRandomReal(15., 17.5), false, function DevJefe_Llamar)
        call TimerStart(DevJefe_Portal, GetRandomReal(10., 12.5), false, function Por_LanzarA)
    else
        call TimerStart(DevJefe_Reloj, GetRandomReal(15., 20.), false, function DevJefe_Llamar)
    endif
''', '''    // v27p: primera llamada y primer portal 1 s después de salir el jefe (Leon; antes 10-20 s).
    if b then
        call TimerStart(DevJefeB_Reloj, 1., false, function DevJefeB_Llamar)
        call TimerStart(DevJefeB_Portal, 1., false, function Por_LanzarB)
    elseif Rush_Modo then
        call TimerStart(DevJefe_Reloj, 1., false, function DevJefe_Llamar)
        call TimerStart(DevJefe_Portal, 1., false, function Por_LanzarA)
    else
        call TimerStart(DevJefe_Reloj, 1., false, function DevJefe_Llamar)
    endif
''')

var = ''
mm = re.search(r'call Reg\("inicio v27o-([a-z0-9-]+)"\)', src)
if mm:
    var = mm.group(1)
    cambia('call Reg("inicio v27o-%s")' % var, 'call Reg("inicio v27p-%s")' % var)
for x, y in (('call PreloadGenEnd("lat\\\\v27o-1.txt")', 'call PreloadGenEnd("lat\\\\v27p-1.txt")'),
             ('"lat\\\\v27o-lan-j"', '"lat\\\\v27p-lan-j"'),
             ('"lat\\\\v27o-registro-j"', '"lat\\\\v27p-registro-j"')):
    assert src.count(x) <= 1, x
    src = src.replace(x, y)
assert 'v27o-' not in re.sub(r'//[^\n]*', '', src), 'quedan nombres v27o'
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v27p: llamadas y portales ×1,5, primeros a 1 s', var and '(registro %s)' % var)
