#!/usr/bin/env python3
"""v26x (28/11/2026), sobre v26w. Leon: "la llamada de jefe que se conserve, y que suba a 30 con un poco de tiempo
adicional a su intervalo".
- Llamadas del jefe: no se quedan a la mitad de v26w; 30 por llamada con 1 jugador (antes 20,25 en v26v y 10,125 en
  v26w), +25 % por jugador más, tipos sorteados como antes. El multiplicador 2, 3, 5, 6, 8 de los refuerzos no cambia.
- Intervalo entre llamadas: 25-30 s (antes 20-25). La primera sigue a los 15-20 s de salir el jefe.
- Las tandas siguen a la mitad y los jefes a +260 por tanda (v26w).
- Título de la oleada en Rush: "Mapa N - Wave T" (Leon: "en este modo sera Mapa 1 - Wave 1-2-3 etc ... para entender
  mejor las oleadas"); N = mapa en curso (Etapa_Hechas + 1) y T = tanda en curso, como Rush_Tanda (1..10). Fuera de
  Rush sigue "Wave N".
Uso: v26x.py ENTRADA_V26W.j SALIDA.j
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


cambia('''    // v26w: la mitad (antes 20,25; Leon).
    call DevWave_Sorteo(DevWave_NTipos , R2I(10.125 * ( 1. + 0.25 * ( DevWave_Jug - 1 ) ) + 0.5))''',
       '''    // v26x: 30 por llamada (v26w la mitad, 10,125; Leon).
    call DevWave_Sorteo(DevWave_NTipos , R2I(30. * ( 1. + 0.25 * ( DevWave_Jug - 1 ) ) + 0.5))''')
cambia('''    // v25a: cada 20-25 s (antes 41,5-51,5).
    call TimerStart(DevJefe_Reloj, 1.5 + GetRandomReal(18.5, 23.5), false, function DevJefe_Llamar)''',
       '''    // v25a: cada 20-25 s (antes 41,5-51,5). v26x: cada 25-30 s (Leon).
    call TimerStart(DevJefe_Reloj, 1.5 + GetRandomReal(23.5, 28.5), false, function DevJefe_Llamar)''')
cambia('''            set t="Wave " + I2S(Ola_N)
            set c=I2S(s__Wave_toKillRemaining[Ronda_Wave])''', '''            set t="Wave " + I2S(Ola_N)
            // v26x Rush: mapa y tanda (Leon).
            if Rush_Modo then
                set t="Mapa " + I2S(Etapa_Hechas + 1) + " - Wave " + I2S(IMaxBJ(1, IMinBJ(Ronda_Numero, DevWave_NTipos)))
            endif
            set c=I2S(s__Wave_toKillRemaining[Ronda_Wave])''')
for a, b in (('call Reg("inicio v26w-prueba")', 'call Reg("inicio v26x-prueba")'),
             ('call PreloadGenEnd("lat\\\\v26w-1.txt")', 'call PreloadGenEnd("lat\\\\v26x-1.txt")'),
             ('call Reg("inicio v26w-lan")', 'call Reg("inicio v26x-lan")'),
             ('"lat\\\\v26w-lan-j"', '"lat\\\\v26x-lan-j"'),
             ('call Reg("inicio v26w-jugadores-registro")', 'call Reg("inicio v26x-jugadores-registro")'),
             ('"lat\\\\v26w-registro-j"', '"lat\\\\v26x-registro-j"')):
    assert src.count(a) <= 1, a
    src = src.replace(a, b)
assert 'v26w' not in re.sub(r'//[^\n]*', '', src), 'quedan nombres v26w'
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v26x: llamadas del jefe a 30 cada 25-30 s; título Mapa N - Wave T en Rush')
