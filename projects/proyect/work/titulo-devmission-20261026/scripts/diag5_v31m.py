#!/usr/bin/env python3
"""diag5-v31m (05/12/2026), sobre v31m-diag3 (automático): sin misiones ni mejoras de enemigos, sin ciclo automático.
Leon: "dale 12000 de vida a la unidad jugador para que no muera, siguiente, desactiva misiones, mejoras de enemigos,
de este modo correra seguido como la version motor".
- Mis_Empezar, Evo_Sortear, Mut_Activar y Rush_Mutaciones vuelven al empezar (sin misión, sin Evo, sin mutaciones).
- El héroe sigue con la vida rellenada cada 0,25 s (no muere); el ciclo de diag2 queda sólo con -ciclo.
Uso: diag5_v31m.py ENTRADA_DIAG3.j SALIDA.j
"""
import re, sys
src = open(sys.argv[1], encoding='latin-1').read()
def cambia(v, n):
    global src
    assert src.count(v) == 1, (src.count(v), v[:100])
    src = src.replace(v, n)
for f in ('Mis_Empezar', 'Evo_Sortear', 'Mut_Activar', 'Rush_Mutaciones'):
    m = re.search(r'^function %s takes [^\n]* returns nothing\r?\n((?:\s*local [^\n]*\n)*)' % f, src, re.M)
    assert m, f
    src = src[:m.end()] + '    return\n' + src[m.end():]
cambia('        if Auto_W2 == 80 then\n', '        if Auto_W2 == -1 then\n')
open(sys.argv[2], 'w', encoding='latin-1', newline='').write(src)
print('diag5: sin misiones, Evo ni mutaciones')
