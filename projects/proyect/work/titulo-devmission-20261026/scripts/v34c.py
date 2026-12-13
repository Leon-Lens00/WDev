#!/usr/bin/env python3
r"""v34c (07/12/2026), sobre v34b (capturas de Leon): el amarillo era la niebla del terreno del mapa (main:
SetTerrainFogEx(0, 1700, 8000, 0.15, 1, 1, 0), amarilla desde 1700 de la cámara). Tiñe la nebulosa (a ~2900-3550)
y el borde lejano del suelo. Mientras se ven la selección y el menú, niebla negra desde 6000 (más allá de FARZ 5000),
como Ivan_Planeta. Al salir: la del mapa la primera vez (Sel_Fin); entre mapas, la vigente de Storm. El suelo pasa a
5600 × 4000, centrado 1000 detrás del ancla, más allá del telón (a 3500): antes acababa a 3100 y entre medias se veía
el terreno (seleccion_v34c.py).
Uso: v34c.py ENTRADA_V34B.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v34b:' in src and 'v34c:' not in src
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


SIN = '''    // v34c: sin la niebla amarilla del mapa (desde 1700) mientras se ve: negra desde 6000, más allá de FARZ.
    call SetTerrainFogEx(0, 6000., 12000., 0., 0., 0., 0.)
'''
# Abrir: selección y menú entre mapas.
cambia('''    call SetFloatGameState(GAME_STATE_TIME_OF_DAY, 19.)
''', '''    call SetFloatGameState(GAME_STATE_TIME_OF_DAY, 19.)
''' + SIN, 2)
# Sel_Fin: la del mapa (main).
cambia('''    call SetFloatGameState(GAME_STATE_TIME_OF_DAY, Sel_Hora)
''', '''    call SetFloatGameState(GAME_STATE_TIME_OF_DAY, Sel_Hora)
    // v34c: la niebla del mapa (main), hasta que Storm ponga la suya.
    call SetTerrainFogEx(0, 1700., 8000., 0.15, 1., 1., 0.)
''')
# Men_Fin entre mapas: la vigente de Storm.
cambia('''    call SetFloatGameState(GAME_STATE_TIME_OF_DAY, Men_HoraV)
''', '''    call SetFloatGameState(GAME_STATE_TIME_OF_DAY, Men_HoraV)
    // v34c: la niebla vigente de Storm (como Ivan_Planeta).
    if s__Storm__TStorm_TempTF then
        call SetTerrainFogEx(s__Storm__TStorm_TempTF_style, s__Storm__TStorm_TempTF_zstart, s__Storm__TStorm_TempTF_zend, s__Storm__TStorm_TempTF_density, s__Storm__TStorm_TempTF_red, s__Storm__TStorm_TempTF_green, s__Storm__TStorm_TempTF_blue)
    else
        call SetTerrainFogEx(0, 1700., 8000., 0.15, 1., 1., 0.)
    endif
''')
cambia('''    set Sel_Suelo = AddSpecialEffect("war3mapImported\\\\SelSuelo.mdx", Sel_CX, Sel_HY + 800.)''',
       '''    // v34c: suelo de 5600 × 4000 centrado 1000 detrás del ancla (pasa del telón).
    set Sel_Suelo = AddSpecialEffect("war3mapImported\\\\SelSuelo.mdx", Sel_CX, Sel_HY + 1000.)''')

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v34c: sin niebla amarilla en selección y menú; suelo más grande')
