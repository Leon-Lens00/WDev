#!/usr/bin/env python3
"""v23h (23/11/2026): la mitad de enemigos comunes, el doble de vida (Leon: "el número de enemigos reducirá un 50% pero
con la diferencia de ser más tankes para compensar ello y así ya no se lagea con muchas unidades ... los elites y boss
se conservan, vida igual").
- DevWave_Slots: cada tipo trae la mitad (redondeo arriba) antes de Horda / Pocos pero fuertes, que siguen igual;
  límite en el mapa a la mitad (máx. 120); refuerzos de las llamadas del jefe a la mitad.
- Mut_Aparece: los comunes salen con el doble de vida; sus mutaciones de vida se suman sobre esa vida doble
  (f' = 2 f + 1). Élites y jefe sin cambio.
- Rachas: umbrales de bajas a la mitad (racha 20 ... 300, luego cada 50; multikill 8/14/23/35, luego cada 8), para que
  la mitad de enemigos dé los mismos pulls de racha.
Uso: v23h.py ENTRADA.j SALIDA.j [prueba]
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
prueba = len(sys.argv) > 3 and sys.argv[3] == 'prueba'
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


cambia('''            set a=Mut_Cantidad(6 * DevWave_Jug + cuota[k])
''', '''            // v23h: la mitad de comunes (con el doble de vida en Mut_Aparece).
            set a=Mut_Cantidad(( 6 * DevWave_Jug + cuota[k] + 1 ) / 2)
''')
cambia('''        set DevWave_Limite=IMinBJ(5 * n * DevWave_Jug, 240)
''', '''        // v23h: a la mitad (antes 5 × n × J, máx. 240).
        set DevWave_Limite=IMinBJ(( 5 * n * DevWave_Jug + 1 ) / 2, 120)
''')
cambia('''        set DevWave_Refuerzo=R2I(2. * f + 0.5)
''', '''        // v23h: refuerzos del jefe a la mitad (antes 2 f).
        set DevWave_Refuerzo=IMaxBJ(1, R2I(f + 0.5))
''')
cambia('''    // Todo junto: vida primero (la regeneración va con la vida ya ajustada).
''', '''    // v23h: los comunes, el doble de vida; sus mutaciones de vida sobre esa vida doble.
    if g == 2 then
        set f = 2. * f + 1.
    endif
    // Todo junto: vida primero (la regeneración va con la vida ya ajustada).
''')
for a, b in [(15, 8), (28, 14), (45, 23), (70, 35)]:
    cambia(f'set Racha_MultiUmbral[{[15, 28, 45, 70].index(a) + 1}] = {a}\n',
           f'set Racha_MultiUmbral[{[15, 28, 45, 70].index(a) + 1}] = {b}\n')
for i, (a, b) in enumerate([(40, 20), (90, 45), (150, 75), (220, 110), (300, 150), (390, 195), (490, 245), (600, 300)]):
    cambia(f'set Racha_TierUmbral[{i + 1}] = {a}\n', f'set Racha_TierUmbral[{i + 1}] = {b}\n')
cambia('Racha_N[p] >= Racha_TierN[p] + 100 )', 'Racha_N[p] >= Racha_TierN[p] + 50 )')
cambia('Racha_Multi[p] >= Racha_MultiN[p] + 15 )', 'Racha_Multi[p] >= Racha_MultiN[p] + 8 )')
cambia('''    // v19y: umbrales de Racha_TierUmbral (40 ... 600); tras el último, cada 100.
''', '''    // v19y: umbrales de Racha_TierUmbral (40 ... 600); tras el último, cada 100. v23h: a la mitad (20 ... 300, 50).
''')
cambia('''    if Racha_N[p] >= 40 then
        call Racha_Poner("|cffff6666perdió''', '''    if Racha_N[p] >= 20 then
        call Racha_Poner("|cffff6666perdió''')

if prueba:
    n = src.count('lat\\\\v23g-')
    assert n > 0
    cambia('lat\\\\v23g-', 'lat\\\\v23h-', n)
    if 'v23g-don.txt' in src:
        cambia('v23g-don.txt', 'v23h-don.txt', src.count('v23g-don.txt'))
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v23h', 'prueba' if prueba else 'normal')
