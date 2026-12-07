#!/usr/bin/env python3
"""v32j (05/12/2026): icono fijo en el cuadro de la wave (Leon: «en las misiones el icono que sea fijo, podria llevar
la textura del icono de mision del warcraft»). Sobre MisCuadro.mdl de v32g: la textura sustituible 31 (que el código
cambiaba según la misión) pasa a ReplaceableTextures\\CommandButtons\\BTNScroll.blp (pergamino sellado del juego).
Uso: cuadro_mision_v32j.py ENTRADA.mdl SALIDA.mdl"""
import sys
s = open(sys.argv[1], encoding='utf-8').read()
a = '\tBitmap {\n\t\tImage "",\n\t\tReplaceableId 31,\n\t}\n'
assert s.count(a) == 1, s.count(a)
s = s.replace(a, '\tBitmap {\n\t\tImage "ReplaceableTextures\\CommandButtons\\BTNScroll.blp",\n\t}\n')
s = s.replace('(scripts/cuadros_v32g.py)', '(scripts/cuadros_v32g.py + cuadro_mision_v32j.py)')
open(sys.argv[2], 'w', encoding='utf-8').write(s)
print('MisCuadro: icono fijo BTNScroll')
