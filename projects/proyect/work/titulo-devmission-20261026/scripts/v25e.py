#!/usr/bin/env python3
"""v25e (26/11/2026), sobre el j de v25d: el premio del jefe sigue la regla de niveles de las cartas.

Leon (26/11): las cartas de nivel 2 sólo entran cuando ya no hay de nivel 1 para completar la mano. Las manos ya lo
hacían; el premio de v25d no:
- Armas: elegía 2 al azar de la mano de 5, que puede mezclar niveles. Ahora cada una sale de las de nivel más bajo
  de la mano (Car_Nivel), recalculado tras aplicar la primera.
- Reserva (sin carta de Armas o sin técnica que subir): era Filo sin mirar su nivel; ahora Car_Heroe, la carta del
  héroe del nivel más bajo, como en las manos (Afilado si no queda ninguna).
Uso: v25e.py ENTRADA.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


def tramo_cambia(ini, fin, nuevo):
    """Sustituye desde ini (incluido) hasta fin (excluido)."""
    global src
    ini, fin = U(ini), U(fin)
    assert src.count(ini) == 1, ini[:80]
    i = src.index(ini)
    j = src.index(fin, i)
    src = src[:i] + U(nuevo) + src[j:]




cambia('''    local integer modo
        if Game_On[p] and Game_Hero[p] != null and HealthBars__Bound[p] then
''', '''    local integer modo
    local integer m
    local integer nb
    local integer array b
        if Game_On[p] and Game_Hero[p] != null and HealthBars__Bound[p] then
''')
cambia('''            loop
                exitwhen i > 1 or n <= 0
                set j = GetRandomInt(0, n - 1)
                set c = l[j]
                set n = n - 1
                set l[j] = l[n]
                call Premio_Uno(p, i, c)
                set i = i + 1
            endloop
            loop
                exitwhen i > 1
                set Cua_HCand[k0] = Car_Filo(p)
                set Her_Tipo[k0] = -1
                set Her_Cal[k0] = Her_TiraCal(p)
                call Premio_Uno(p, i, 0)
                set i = i + 1
            endloop
''', '''            // v25e: cada una de las de nivel más bajo de la mano (la primera ya aplicada cuenta para la segunda).
            loop
                exitwhen i > 1 or n <= 0
                set m = 99
                set j = 0
                loop
                    exitwhen j >= n
                    set m = IMinBJ(m, Car_Nivel(p, Cua_HCand[k0 + l[j]], Her_Tipo[k0 + l[j]]))
                    set j = j + 1
                endloop
                set nb = 0
                set j = 0
                loop
                    exitwhen j >= n
                    if Car_Nivel(p, Cua_HCand[k0 + l[j]], Her_Tipo[k0 + l[j]]) <= m then
                        set b[nb] = j
                        set nb = nb + 1
                    endif
                    set j = j + 1
                endloop
                set j = b[GetRandomInt(0, nb - 1)]
                set c = l[j]
                set n = n - 1
                set l[j] = l[n]
                call Premio_Uno(p, i, c)
                set i = i + 1
            endloop
            // v25e: sin cartas de Armas, la del héroe de nivel más bajo (como las manos).
            loop
                exitwhen i > 1
                set x = Car_Heroe(p, k0, 0)
                set Cua_HCand[k0] = x
                set Her_Tipo[k0] = Arm_TipoAzar(p, x)
                set Her_Cal[k0] = Her_TiraCal(p)
                call Premio_Uno(p, i, 0)
                set i = i + 1
            endloop
''')
cambia('''                else
                    set Cua_HCand[k0] = Car_Filo(p)
                    set Her_Tipo[k0] = -1
                    set Her_Cal[k0] = Her_TiraCal(p)
                endif
                call Premio_Uno(p, i, 0)
''', '''                else
                    // v25e: sin técnicas que subir, la carta del héroe de nivel más bajo.
                    set x = Car_Heroe(p, k0, 0)
                    set Cua_HCand[k0] = x
                    set Her_Tipo[k0] = Arm_TipoAzar(p, x)
                    set Her_Cal[k0] = Her_TiraCal(p)
                endif
                call Premio_Uno(p, i, 0)
''')

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v25e: premio del jefe por nivel de carta')
