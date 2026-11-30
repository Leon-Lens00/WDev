#!/usr/bin/env python3
"""v26w (28/11/2026), sobre v26v. Leon: "verifica las habilidades de cairne, que no tenga fugas ... las unidades base
a un jugador ... bajala a un 50%, hay que reducir el escalado de vida que se da entre los boss de las tandas, un 35%".

1. Unidades: la tanda m con 1 jugador pasa de 3,375 x (4 + 2 m) a la mitad, 1,6875 x (4 + 2 m); los jugadores de más
   siguen sumando +25 % cada uno sobre esa base. El tope por fase se calcula con la base nueva. Las llamadas del jefe
   (20,25 por llamada con 1 jugador) también a la mitad, 10,125, para que no pesen el doble que la tanda.
2. Jefes: lo que sube su vida de una tanda a la siguiente, de 400 a 260 (-35 %): 2000 + 260 (t - 2). El +65 % por mapa,
   el -30 % de Rush y el x jugadores siguen igual.
3. Cairne (revisión de fugas): sus piezas (Cop_*) liberan unidad, efecto y grupo en Cop_Quitar, los aturdimientos y
   rayos en Cop_EstadosTick, y usa grupos/location globales; sin fugas de handles. Lo único que crecía era el texto de
   registro: Cop_Quitar armaba una cadena nueva por pieza ("hab ... golpes N dano M") para Cop_Anotar, que está vacía
   en todas las variantes; cada cadena distinta queda para siempre en la tabla de cadenas. Se quitan las 22 parejas
   set Cop_Log / ExecuteFunc("Cop_Anotar") (también las de copias D.O.N y áreas, por golpe o lanzamiento); en prueba
   y lan quedan las 6 que además escriben Reg(Cop_Log).
Uso: v26w.py ENTRADA_V26V.j SALIDA.j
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


# 1. Unidades por tanda y por llamada a la mitad.
cambia('set t=IMaxBJ(1, R2I(3.375 * ( 4 + 2 * m ) * ( 1. + 0.25 * ( DevWave_Jug - 1 ) )',
       'set t=IMaxBJ(1, R2I(1.6875 * ( 4 + 2 * m ) * ( 1. + 0.25 * ( DevWave_Jug - 1 ) )')
cambia('set DevWave_Limite=IMinBJ(R2I(( 8. + 0.5 * R2I(3.375 * ( 4 + 2 * m ) + 0.5) )',
       'set DevWave_Limite=IMinBJ(R2I(( 8. + 0.5 * R2I(1.6875 * ( 4 + 2 * m ) + 0.5) )')
cambia('call DevWave_Sorteo(DevWave_NTipos , R2I(20.25 * ( 1. + 0.25 * ( DevWave_Jug - 1 ) ) + 0.5))',
       '// v26w: la mitad (antes 20,25; Leon).\n'
       '    call DevWave_Sorteo(DevWave_NTipos , R2I(10.125 * ( 1. + 0.25 * ( DevWave_Jug - 1 ) ) + 0.5))')
cambia('    function DevWave_Entrada takes integer w,integer m returns integer\n',
       '    // v26w: base de 1 jugador a la mitad, 1,6875 x (4 + 2 m) (Leon).\n'
       '    function DevWave_Entrada takes integer w,integer m returns integer\n')

# 2. Vida de los jefes entre tandas: +260 por tanda (antes +400).
cambia('((2000. + 400. * (Rush_Tanda() - 2)) / (400. + 1200. * Rush_Tanda()) - 1.)',
       '((2000. + 260. * (Rush_Tanda() - 2)) / (400. + 1200. * Rush_Tanda()) - 1.)')
cambia('    // v25l: comunes con su base nueva y jefes (tanda 2+) a 2000 + 400 (t - 2), en proporción a lo ya ajustado.\n',
       '    // v25l: comunes con su base nueva y jefes (tanda 2+) a 2000 + 400 (t - 2), en proporción a lo ya ajustado.\n'
       '    // v26w: jefes 2000 + 260 (t - 2), un 35 % menos de subida por tanda (Leon).\n')

# 3. Registros muertos: Cop_Anotar vacía en todas las variantes.
cambia('function Cop_Anotar takes nothing returns nothing\nendfunction\n',
       'function Cop_Anotar takes nothing returns nothing\nendfunction\n')
par = re.compile(r'^[ \t]*set Cop_Log = [^\n]*\n[ \t]*call ExecuteFunc\("Cop_Anotar"\)\n(?![ \t]*[^\n]*Cop_Log)', re.M)
n = len(par.findall(src))
src = par.sub('', src)
# En prueba y lan, 6 de ellas van seguidas de Reg(Cop_Log) y se quedan (su registro sí se escribe).
quedan = re.findall(r'call ExecuteFunc\("Cop_Anotar"\)\n([^\n]*)', src)
assert all('call Reg(Cop_Log)' in x for x in quedan) and n + len(quedan) == 22, (n, quedan)

# Nombres de los registros.
for a, b in (('call Reg("inicio v26v-prueba")', 'call Reg("inicio v26w-prueba")'),
             ('call PreloadGenEnd("lat\\\\v26v-1.txt")', 'call PreloadGenEnd("lat\\\\v26w-1.txt")'),
             ('call Reg("inicio v26v-lan")', 'call Reg("inicio v26w-lan")'),
             ('"lat\\\\v26v-lan-j"', '"lat\\\\v26w-lan-j"'),
             ('call Reg("inicio v26v-jugadores-registro")', 'call Reg("inicio v26w-jugadores-registro")'),
             ('"lat\\\\v26v-registro-j"', '"lat\\\\v26w-registro-j"')):
    assert src.count(a) <= 1, a
    src = src.replace(a, b)
assert 'v26v' not in re.sub(r'//[^\n]*', '', src), 'quedan nombres v26v'
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v26w: tandas y llamadas a la mitad, jefes +260 por tanda, %d registros muertos fuera' % n)
