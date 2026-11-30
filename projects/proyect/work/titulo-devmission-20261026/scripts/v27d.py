#!/usr/bin/env python3
"""v27d (28/11/2026), sobre v27c. Leon: "aplica el fix a eso de la vida tambien" y subir el tope del registro.

1. Fuga de la curación fuera de combate de los enemigos (Reg_Poner, v24k): cada enemigo con curación registraba en
   Reg_Tr un evento de daño que no se borraba nunca (los eventos de unidades muertas no se borran solos); medido en
   v27c-auto4b con 4 jugadores: 'uevt' +238/min y handles de ~18 000 a ~49 000 en 3 h. Ahora Reg_Tick cuenta los
   que salen muertos del grupo y, con 200 o tras 2 min con alguno, rehace Reg_Tr con los vivos (como Espinas).
2. Registro (prueba, lan, registro): tope de 1500 a 3000 líneas.
Uso: v27d.py ENTRADA_V27C.j SALIDA.j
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
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


cambia('trigger Reg_Tr= null\n', 'trigger Reg_Tr= null\n// v27d: enemigos con curación que salieron muertos y vueltas desde que se rehízo Reg_Tr.\n'
       'integer Reg_Muertos = 0\ninteger Reg_Vueltas = 0\n')
cambia('''    if not UnitAlive(u) then
        call GroupRemoveUnit(Reg_G, u)
        call FlushChildHashtable(Reg_HT, h)
''', '''    if not UnitAlive(u) then
        call GroupRemoveUnit(Reg_G, u)
        call FlushChildHashtable(Reg_HT, h)
        set Reg_Muertos = Reg_Muertos + 1
''')
cambia('''function Reg_Tick takes nothing returns nothing
    call ForGroup(Reg_G, function Reg_Uno)
endfunction
''', '''// v27d: vuelve a registrar en el Reg_Tr nuevo el daño de un enemigo vivo del grupo.
function Reg_Volver takes nothing returns nothing
    if UnitAlive(GetEnumUnit()) then
        call TriggerRegisterUnitEvent(Reg_Tr, GetEnumUnit(), EVENT_UNIT_DAMAGED)
    endif
endfunction

function Reg_Tick takes nothing returns nothing
    call ForGroup(Reg_G, function Reg_Uno)
    // v27d: los eventos de los muertos no se borran solos; con 200 muertos (o 2 min con alguno), Reg_Tr nuevo.
    set Reg_Vueltas = Reg_Vueltas + 1
    if Reg_Muertos >= 200 or (Reg_Muertos > 0 and Reg_Vueltas >= 240) then
        set Reg_Muertos = 0
        set Reg_Vueltas = 0
        call DestroyTrigger(Reg_Tr)
        set Reg_Tr = CreateTrigger()
        call TriggerAddAction(Reg_Tr, function Reg_Golpe)
        call ForGroup(Reg_G, function Reg_Volver)
    endif
endfunction
''')
assert src.index('function Reg_Golpe takes') < src.index('function Reg_Volver takes') < src.index('function Reg_Tick takes')
assert src.index('function Reg_Tick takes') < src.index('function Reg_Poner takes')

var = ''
mm = re.search(r'call Reg\("inicio v27c-([a-z0-9-]+)"\)', src)
if mm:
    var = mm.group(1)
    cambia('    if Reg_N < 1500 and Reg_Reloj != null then\n', '    // v27d: tope 3000 (antes 1500).\n    if Reg_N < 3000 and Reg_Reloj != null then\n')
    cambia('call Reg("inicio v27c-%s")' % var, 'call Reg("inicio v27d-%s")' % var)
for x, y in (('call PreloadGenEnd("lat\\\\v27c-1.txt")', 'call PreloadGenEnd("lat\\\\v27d-1.txt")'),
             ('"lat\\\\v27c-lan-j"', '"lat\\\\v27d-lan-j"'),
             ('"lat\\\\v27c-registro-j"', '"lat\\\\v27d-registro-j"')):
    assert src.count(x) <= 1, x
    src = src.replace(x, y)
assert 'v27c' not in re.sub(r'//[^\n]*', '', src), 'quedan nombres v27c'
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v27d: curación sin fuga de eventos', var and '(registro %s, tope 3000)' % var)
