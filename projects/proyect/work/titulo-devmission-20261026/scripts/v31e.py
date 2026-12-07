#!/usr/bin/env python3
"""v31e (04/12/2026), sobre v31d.
- HealthBarsUpdate (cada 0,01 s) hacía en un solo hilo el HUD de los 12 jugadores. Con 6 jugadores, al empezar la wave
  (misión, armas MVP, Evo) pasa del límite de operaciones; las ramas locales cuestan distinto en cada cliente, así que el
  hilo se cortaba en puntos distintos y el estado se separaba (desync). Ahora cada jugador va en su propio hilo
  (TriggerEvaluate) y lo común (rachas, jefes, puntuación, mutaciones) en otro.
Uso: v31e.py ENTRADA_V31D.j SALIDA.j"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v31d:' in src and 'v31e:' not in src and 'Lan_Reg' not in src
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


def funcion(nombre):
    m = re.search(r'^ *function ' + nombre + r' takes.*?^ *endfunction\n', src, re.S | re.M)
    assert m, nombre
    return m.group(0)


def reemplaza(nombre, nuevo):
    global src
    f = funcion(nombre)
    src = src.replace(f, U(nuevo.lstrip('\n')))


def cambia_en(nombre, viejo, nuevo, veces=1):
    global src
    f = funcion(nombre)
    viejo, nuevo = U(viejo), U(nuevo)
    assert f.count(viejo) == veces, (nombre, f.count(viejo), viejo[:160])
    src = src.replace(f, f.replace(viejo, nuevo))


def antes_de(nombre, codigo):
    global src
    f = funcion(nombre)
    src = src.replace(f, U(codigo.lstrip('\n')) + '\n' + f)


cambia('string Ent_Log= ""\n', """string Ent_Log= ""
// v31e: HUD por jugador en hilos propios.
trigger HB_TrgJ= null
trigger HB_TrgC= null
integer HB_P= 0
boolean HB_Poll= false
integer array HB_Ini
integer array HB_Fin
""")

f = funcion('HealthBarsUpdate')
a = f.index('        if HealthBars__Bound[p] then\n')
b = f.index('        set p=p + 1\n')
cuerpo0 = f[a:b]
cuerpo = cuerpo0
assert cuerpo.rstrip().endswith('endif')
cuerpo = cuerpo.replace('if poll then', 'if HB_Poll then')
assert 'poll' not in cuerpo.replace('HB_Poll', '')
nuevo_j = """// v31e: HUD de un jugador (HB_P) en su propio hilo, con su propio límite de operaciones.
function HB_Jugador takes nothing returns boolean
    local integer p= HB_P
    local integer pct
    local integer cam
    local string label
    local boolean shown
    set HB_Ini[p] = HB_Ini[p] + 1
""" + cuerpo + """    set HB_Fin[p] = HB_Fin[p] + 1
    set label = null
    return false
endfunction

// v31e: la parte común del HUD en otro hilo.
function HB_Comun takes nothing returns boolean
    set HB_Ini[12] = HB_Ini[12] + 1
    call Racha_Mover()
    call JefePres_Tick()
    call JefeBarra_Tick()
    call Punt_Tick()
    call Mut_Tick()
    set HB_Fin[12] = HB_Fin[12] + 1
    return false
endfunction

"""
f2 = f.replace(cuerpo0, """        if HealthBars__Bound[p] then
            set HB_P = p
            call TriggerEvaluate(HB_TrgJ)
        endif
""")
f2 = f2.replace("""    call Racha_Mover()
    call JefePres_Tick()
    call JefeBarra_Tick()
    call Punt_Tick()
    call Mut_Tick()
""", """    set HB_Poll = poll
    if HB_TrgJ == null then
        set HB_TrgJ = CreateTrigger()
        call TriggerAddCondition(HB_TrgJ, Condition(function HB_Jugador))
        set HB_TrgC = CreateTrigger()
        call TriggerAddCondition(HB_TrgC, Condition(function HB_Comun))
    endif
    call TriggerEvaluate(HB_TrgC)
""")
f2 = f2.replace("""    local integer pct
    local integer cam
    local string label
    local boolean shown
""", "")
assert f2.count('TriggerEvaluate') == 2 and 'Racha_Hud' not in f2
src = src.replace(f, U(nuevo_j) + f2)

out = src.replace('\n', '\r\n') if crlf else src
Path(sys.argv[2]).write_bytes(out.encode('latin-1'))
print('v31e listo')
