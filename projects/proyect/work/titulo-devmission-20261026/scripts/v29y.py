#!/usr/bin/env python3
"""v29y (02/12/2026): maná de la R sobre v29x.

Sólo la R cuesta maná (100, la barra entera; recarga 20 s en el w3a). 30 al empezar cada mapa, 0,5/s (w3u), bajas:
común +1 y élite +5 a los héroes a menos de 1200 del muerto, jefe +40 a todos y +30 a todos al salir cada jefe. Las bajas
de las técnicas durante la R y 15 s más no dan maná. El descanso ya no llena el maná. En prueba, registro de cada R con
el maná tras pagarla, los segundos desde la anterior y lo ganado por fuente.
Uso: v29y.py ENTRADA.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')
assert 'v29x' in src and 'v29y' not in src and 'Cop_Temblor' in src
PRUEBA = 'function Reg takes string s returns nothing' in src


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:200])
    src = src.replace(viejo, nuevo)


def funcion(nombre):
    m = re.search(r'^( *)function ' + re.escape(nombre) + r' takes[^\n]*\n', src, re.M)
    assert m, nombre
    fin = src.index('\n' + m.group(1) + 'endfunction\n', m.end() - 1) + len(m.group(1)) + len('endfunction\n') + 1
    return src[m.start():fin]


def cambia_en(nombre, viejo, nuevo, veces=1):
    global src
    f = funcion(nombre)
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(f) == 1 and f.count(viejo) == veces, (nombre, f.count(viejo), viejo[:120])
    src = src.replace(f, f.replace(viejo, nuevo))


def antes_funcion(nombre, texto):
    global src
    f = funcion(nombre)
    assert src.count(f) == 1
    src = src.replace(f, U(texto) + '\n' + f)


def pon(nombre, nuevo):
    global src
    f = funcion(nombre)
    assert src.count(f) == 1 and nuevo.startswith('function ' + nombre + ' takes') and nuevo.endswith('endfunction\n')
    src = src.replace(f, U(nuevo))


def quita(nombre, comentario):
    """Quita la función y su comentario de cabecera (texto exacto)."""
    global src
    f = funcion(nombre)
    bloque = U(comentario) + f + '\n'
    assert src.count(bloque) == 1, nombre
    src = src.replace(bloque, '')



REG = (lambda s: '    call Reg(' + s + ')\n') if PRUEBA else (lambda s: '')
RS = ['ATb4', 'ACb4', 'AIq4', 'AFq4', 'AVq4', 'ASq4', 'ALq4', 'AYq4', 'AKq4']

# 1) Globales.
cambia('real array Cop_AMul\n', '''real array Cop_AMul
// v29y: maná de la R: fin de la ventana de la R (Man_RFin, sus bajas no dan maná), última R, maná guardado del
// controlador que se borra (Man_Val/Man_Hay) y, en prueba, lo ganado por fuente (p * 4: común, élite, jefe, aparece).
real array Man_RFin
real array Man_RUlt
real array Man_Val
boolean array Man_Hay
real array Man_Gan
''')

# 2) Funciones, antes de DevJefe_Aparece (las llaman DevJefe_Aparece, DevJefe_Muere, Game_Cuerpo, Etapa_Montar y
#    Oro_Muerte, que van después).
GAN = '    set Man_Gan[p * 4 + f] = Man_Gan[p * 4 + f] + v\n' if PRUEBA else ''
antes_funcion('DevJefe_Aparece', r'''// v29y: maná de la R (Leon: "el maná al inicio de cada mapa ... así la R no sería tan spameable"). Sólo la R cuesta
// maná (100, la barra entera) y recarga 20 s (w3a); 30 al empezar cada mapa y 0,5/s (w3u: máximo 100). Bajas: común
// +1 y élite +5 a los héroes a menos de 1200 del muerto (el que mata siempre); jefe +40 a todos; +30 a todos al salir
// cada jefe. Las bajas de las técnicas (Cop_FU) durante la R y 15 s más (Man_RFin) no dan maná.
function Man_Dar takes integer p, real v, integer f returns nothing
    if p < 0 or p > 7 or not Game_On[p] or GetUnitTypeId(Game_Ctrl[p]) == 0 then
        return
    endif
    call SetUnitState(Game_Ctrl[p], UNIT_STATE_MANA, GetUnitState(Game_Ctrl[p], UNIT_STATE_MANA) + v)
''' + GAN + r'''endfunction

function Man_Todos takes real v, integer f returns nothing
    local integer p = 0
    loop
        exitwhen p > 7
        call Man_Dar(p, v, f)
        set p = p + 1
    endloop
endfunction

// Al empezar cada mapa (Etapa_Montar): v de maná, también para el que espera revivir.
function Man_Fijar takes integer p, real v returns nothing
    set Man_Val[p] = v
    if GetUnitTypeId(Game_Ctrl[p]) != 0 then
        call SetUnitState(Game_Ctrl[p], UNIT_STATE_MANA, v)
    endif
endfunction

// Oro_Muerte: k mató a u (ya comprobado que es de las oleadas y k < 8). Clasifica como Mvp_Muerte.
function Man_Baja takes integer k, unit u returns nothing
    local integer id = GetUnitTypeId(u)
    local real v = 1.
    local integer f = 0
    local integer j = 0
    local real x = GetUnitX(u)
    local real y = GetUnitY(u)
    if RazaE_K(id) >= 0 and u != Jefe_Elite then
        set v = 5.
        set f = 1
    elseif (DevJefe != null and u == DevJefe) or (DevJefeB != null and u == DevJefeB) or RazaJ_K(id) >= 0 or u == Jefe_Elite then
        call Man_Todos(40., 2)
        return
    endif
    if Cop_FU[k] != null and GetKillingUnit() == Cop_FU[k] and TimerGetElapsed(s__RapidPair_clock) < Man_RFin[k] then
        return
    endif
    call Man_Dar(k, v, f)
    loop
        exitwhen j > 7
        if j != k and UnitAlive(Game_Hero[j]) and IsUnitInRangeXY(Game_Hero[j], x, y, 1200.) then
            call Man_Dar(j, v, f)
        endif
        set j = j + 1
    endloop
endfunction

// Al lanzar la R (efecto: el coste ya está pagado): abre la ventana sin maná de sus bajas.
function Man_Hechizo takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local integer p = GetPlayerId(GetOwningPlayer(c))
    local integer a = GetSpellAbilityId()
    local real t = TimerGetElapsed(s__RapidPair_clock)
    if p >= 0 and p < 8 and (c == Game_Ctrl[p] or c == Game_Hero[p]) and (''' +
    ' or '.join(f"a == '{r}'" for r in RS) + r''') then
        set Man_RFin[p] = t + 15.
''' + REG('"mana r p=" + I2S(p) + " tras=" + I2S(R2I(GetUnitState(Game_Ctrl[p], UNIT_STATE_MANA))) + " desde=" + I2S(R2I(t - Man_RUlt[p])) + " comun=" + I2S(R2I(Man_Gan[p * 4])) + " elite=" + I2S(R2I(Man_Gan[p * 4 + 1])) + " jefe=" + I2S(R2I(Man_Gan[p * 4 + 2])) + " aparece=" + I2S(R2I(Man_Gan[p * 4 + 3]))') +
    ('''        set Man_Gan[p * 4] = 0.
        set Man_Gan[p * 4 + 1] = 0.
        set Man_Gan[p * 4 + 2] = 0.
        set Man_Gan[p * 4 + 3] = 0.
''' if PRUEBA else '') + r'''        set Man_RUlt[p] = t
    endif
    set c = null
endfunction
''')

# 3) Enganches.
cambia_en('DevJefe_Aparece', '''    // v24v: sin refuerzo de entrada (la fase entra con la bolsa); empieza a gastarse la batería; munición llena.
''', '''    // v29y: +30 de maná a todos al salir cada jefe.
    call Man_Todos(30., 3)
''' + REG('"mana jefe aparece +30"') + '''    // v24v: sin refuerzo de entrada (la fase entra con la bolsa); empieza a gastarse la batería; munición llena.
''')
cambia_en('Oro_Muerte', '''            call Mvp_Muerte(k, GetTriggerUnit())
''', '''            call Mvp_Muerte(k, GetTriggerUnit())
            // v29y: maná de la R por bajas.
            call Man_Baja(k, GetTriggerUnit())
''')
cambia_en('Shop_Construir', '''    call RegisterPlayerUnitEvent(EVENT_PLAYER_UNIT_DEATH, function Oro_Muerte)
''', '''    call RegisterPlayerUnitEvent(EVENT_PLAYER_UNIT_DEATH, function Oro_Muerte)
    // v29y: ventana de la R para el maná.
    call RegisterPlayerUnitEvent(EVENT_PLAYER_UNIT_SPELL_EFFECT, function Man_Hechizo)
''')
cambia_en('Ronda_Reponer', '''                call SetUnitState(Game_Ctrl[p], UNIT_STATE_MANA, GetUnitState(Game_Ctrl[p], UNIT_STATE_MAX_MANA))
''', '''                // v29y: el descanso ya no llena el maná (sólo bajas, jefes y 0,5/s).
''')
cambia_en('Etapa_Montar', '''            call FogModifierStart(CreateFogModifierRect(Player(p), FOG_OF_WAR_VISIBLE, Rect(Esc_Vis[e * 4], Esc_Vis[e * 4 + 1], Esc_Vis[e * 4 + 2], Esc_Vis[e * 4 + 3]), true, true))
''', '''            call FogModifierStart(CreateFogModifierRect(Player(p), FOG_OF_WAR_VISIBLE, Rect(Esc_Vis[e * 4], Esc_Vis[e * 4 + 1], Esc_Vis[e * 4 + 2], Esc_Vis[e * 4 + 3]), true, true))
            // v29y: cada mapa empieza con 30 de maná.
            call Man_Fijar(p, 30.)
''')
if PRUEBA:
    cambia_en('Etapa_Montar', '            call Man_Fijar(p, 30.)\n', '            call Man_Fijar(p, 30.)\n'
              + '            call Reg("mana mapa p=" + I2S(p) + " e=" + I2S(e))\n')
# El controlador que borra RapidPair (sin vidas o cambio de personaje) guarda su maná para el nuevo.
cambia_en('Vidas_Retirar', '''    if Vidas_EnPartida[p] then
        set Vidas_EnPartida[p] = false
''', '''    if Vidas_EnPartida[p] then
        // v29y: el maná pasa al controlador nuevo al revivir.
        if GetUnitTypeId(Game_Ctrl[p]) != 0 then
            set Man_Val[p] = GetUnitState(Game_Ctrl[p], UNIT_STATE_MANA)
            set Man_Hay[p] = true
        endif
        set Vidas_EnPartida[p] = false
''')
cambia_en('Pj_Cambiar', '''    call s__RapidPair_destroy(Game_Pair[p])
''', '''    // v29y: el maná pasa al cuerpo nuevo.
    if GetUnitTypeId(Game_Ctrl[p]) != 0 then
        set Man_Val[p] = GetUnitState(Game_Ctrl[p], UNIT_STATE_MANA)
        set Man_Hay[p] = true
    endif
    call s__RapidPair_destroy(Game_Pair[p])
''')
cambia_en('Game_Cuerpo', '''    local integer id= 'h005'
''', '''    local integer id= 'h005'
    local real man = 30.
''')
cambia_en('Game_Cuerpo', '''    call UnitRemoveAbility(Game_Ctrl[p], 'AInv')
''', '''    call UnitRemoveAbility(Game_Ctrl[p], 'AInv')
    // v29y: el primero empieza con 30 de maná; al revivir o cambiar de personaje, el que tenía.
    if Man_Hay[p] then
        set man = Man_Val[p]
        set Man_Hay[p] = false
    endif
    call SetUnitState(Game_Ctrl[p], UNIT_STATE_MANA, man)
''')

# 4) Textos del libro: última línea de cada R.
for x in (63, 70, 105, 92, 98, 43, 51, 58, 163):
    n = x * 8 + 7
    m = re.findall(r'^    set Hab_L\[' + str(n) + r'\] = "[^"\n]*Recarga[^"\n]*"\n', src, re.M)
    assert len(m) >= 1, n
    for linea in set(m):
        src = src.replace(linea, f'    set Hab_L[{n}] = "|cff808080Recarga 20 s, 100 de maná.|r"\n'.encode('utf-8').decode('latin-1'))

if PRUEBA:
    cambia('call PreloadGenEnd("lat\\\\v29x-1.txt")', 'call PreloadGenEnd("lat\\\\v29y-1.txt")')
    cambia('call Reg("inicio v29x-prueba")', 'call Reg("inicio v29y-prueba")')

src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v29y listo', 'prueba' if PRUEBA else 'normal')
