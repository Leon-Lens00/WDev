#!/usr/bin/env python3
"""v27o (29/11/2026), sobre v27n. Técnicas al 100 % contra jefes; portales y refuerzos con tope por equipo y a la mitad.

Leon: "las habilidad de los personajes haran un 100% de danio a los jefes, ya no se reducira como antes a 50%, y otro
los portales y enemigos de refuerzo deben respetar los limites de generacion por equipo enemigo o distribuir bien ahi
con los equipos enemigos, en caso ya supero el limite maximo por equipo de 40 por equipo ya no se generaran hasta que
hayan vancantes, luego refuerzos del portal como los generados del enemigo dividir entre 2, eso cuenta el numero que se
suma cuando hay numero adicionales por jugadores activos".
- Mvp_Golpe ya no devuelve al jefe la mitad del daño de habilidades (Jefe_Resiste 0,5).
- Por_Sacar: cada unidad para el equipo enemigo (8-13) con menos vivas bajo su tope de 40 (DevWave_Dueno); con todos
  llenos no sale y el portal lo intenta de nuevo a los 10 s. Cuántas: (5 + J) / 2 redondeado arriba (antes 5 + J).
- Llamadas de jefe (ya pasan por el reparto con tope de la wave): mitad, redondeado arriba, con la parte por jugador:
  jefe B (15 + J) / 2, élites del A en Rush (3 + J) / 2, fuera de Rush 15 × (1 + 0,25 (J − 1)).
Uso: v27o.py ENTRADA_V27N.j SALIDA.j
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


cambia_en('Mvp_Golpe', '''            if ( GetTriggerUnit() == DevJefe or ( DevJefeB != null and GetTriggerUnit() == DevJefeB ) ) and not Arm_DeArma then
                call Jefe_Resiste(GetTriggerUnit(), 0.5 * GetEventDamage())
            endif
''', '''            // v27o: las habilidades hacen el 100 % al jefe (antes se le devolvía la mitad con Jefe_Resiste).
''')

# Portales.
cambia_en('Por_Sacar', '    local integer n = 5 + IMaxBJ(1, DevWave_Jug)\n',
          '    // v27o: la mitad, redondeado arriba (antes 5 + J).\n    local integer n = ( 6 + IMaxBJ(1, DevWave_Jug) ) / 2\n    local integer o\n')
cambia_en('Por_Sacar', '''        set k = Por_Tipo[i * 5 + GetRandomInt(0, 4)]
        set u = CreateUnit(Player(WAVE_DEFAULT_OWNER_MIN), 'zc00' + Raza * 256 + k,''', '''        // v27o: al equipo enemigo con menos vivas bajo su tope (40); todos llenos, no sale hasta que haya hueco.
        set o = DevWave_Dueno(Ronda_Wave)
        exitwhen o < 0
        set k = Por_Tipo[i * 5 + GetRandomInt(0, 4)]
        set u = CreateUnit(Player(o), 'zc00' + Raza * 256 + k,''')

# Llamadas de jefe.
cambia_en('DevJefe_Aplicar', '        call Sorteo_Elites(3 + IMaxBJ(1, DevWave_Jug))\n',
          '        // v27o: la mitad, redondeado arriba.\n        call Sorteo_Elites(( 4 + IMaxBJ(1, DevWave_Jug) ) / 2)\n')
cambia_en('DevJefe_Aplicar', 'call DevWave_Sorteo(DevWave_NTipos , R2I(30. * ( 1. + 0.25 * ( DevWave_Jug - 1 ) ) + 0.5))',
          '// v27o: la mitad (15 por llamada).\n    call DevWave_Sorteo(DevWave_NTipos , R2I(15. * ( 1. + 0.25 * ( DevWave_Jug - 1 ) ) + 0.5))')
cambia_en('DevJefeB_Aplicar', '    call DevWave_Sorteo(DevWave_NTipos , 15 + IMaxBJ(1, DevWave_Jug))\n',
          '    // v27o: la mitad, redondeado arriba (antes 15 + J).\n    call DevWave_Sorteo(DevWave_NTipos , ( 16 + IMaxBJ(1, DevWave_Jug) ) / 2)\n')
assert src.index('function DevWave_Dueno takes') < src.index('function Por_Sacar takes')

var = ''
mm = re.search(r'call Reg\("inicio v27n-([a-z0-9-]+)"\)', src)
if mm:
    var = mm.group(1)
    cambia('call Reg("inicio v27n-%s")' % var, 'call Reg("inicio v27o-%s")' % var)
for x, y in (('call PreloadGenEnd("lat\\\\v27n-1.txt")', 'call PreloadGenEnd("lat\\\\v27o-1.txt")'),
             ('"lat\\\\v27n-lan-j"', '"lat\\\\v27o-lan-j"'),
             ('"lat\\\\v27n-registro-j"', '"lat\\\\v27o-registro-j"')):
    assert src.count(x) <= 1, x
    src = src.replace(x, y)
assert 'v27n-' not in re.sub(r'//[^\n]*', '', src), 'quedan nombres v27n'
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v27o: técnicas 100 % a jefes; portales con tope por equipo; refuerzos a la mitad', var and '(registro %s)' % var)
