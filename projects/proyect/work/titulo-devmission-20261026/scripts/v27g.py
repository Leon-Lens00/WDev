#!/usr/bin/env python3
"""v27g (28/11/2026), sobre v27f. Ivan vuelve como personaje elegible (celda 2 de la selección, también en Rush).

Kit propuesto en el chat y aceptado por Leon con la R rápida (sin planeta ni cinemática). Técnicas 105-109, con tiers
como Cairne (daño = T6 × curva del tier), sin maná:
- 105 R Twilight's Eve (AIq4, 90 s): láser y explosión al instante en el punto; 3000 de base (5800 en T6) a 650,
  más el 4 % de la vida máxima (hasta +1500), frena 3 s.
- 106 Pasiva Chispa arcana (AIqP): al acertar con las armas (como mucho cada 2 s), rayo sobre el enemigo con más vida a
  600 del golpeado: 500 (1500 en T6) a 250; salta a 2 enemigos más y uno más cada 2 tiers (mitad de daño, a 150).
- 107 Q Lightning Avenger (AIq1, 20 s): rayo al enemigo más cercano dentro de un cono de 1500 hacia el punto y saltos
  de 500; 4 enemigos en T1 y uno más por tier (10 en T7); 250 (1400 en T6) a 150 de cada uno.
- 108 W Boreas (AIq2, 30 s): nova alrededor de Ivan, radio 450 + 50 por tier; 600 (2000 en T6) y frena 3 s; congela
  (aturde) 1 s en el 40 % central.
- 109 E Energy Shield (AIq3, 30 s): absorbe 600 × factor (2000 en T6) durante 6 s; al romperse o acabar, onda de 450
  con 600 (2000 en T6) que empuja 350 y aturde 1 s.
Warmth fuera. Objetos en objetos_v27g.py; retrato en retrato_ivan_v27g.cjs.
Uso: v27g.py ENTRADA_V27F.j SALIDA.j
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
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:200])
    src = src.replace(viejo, nuevo)


def funcion(nombre):
    m = re.search(r'^( *)function ' + re.escape(nombre) + r' takes[^\n]*\n', src, re.M)
    assert m, nombre
    fin = src.index('\n' + m.group(1) + 'endfunction\n', m.end()) + len(m.group(1)) + len('endfunction\n') + 1
    return src[m.start():fin]


def cambia_en(nombre, viejo, nuevo):
    """Como cambia, sólo dentro de la función nombre."""
    global src
    f = funcion(nombre)
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(f) == 1 and f.count(viejo) == 1, (f.count(viejo), viejo[:120])
    src = src.replace(f, f.replace(viejo, nuevo))


def antes_funcion(nombre, texto):
    global src
    f = funcion(nombre)
    assert src.count(f) == 1
    src = src.replace(f, U(texto) + '\n' + f)


assert 'Ivn_' not in src and 'Ive_' not in src

# --- variables ---
cambia('\nendglobals\n', '''
// v27g: Ivan. Piezas de efecto con tiempo, rayos encadenados y Energy Shield.
unit array Ivn_U
integer array Ivn_K
integer Ivn_N = 0
timer Ivn_Reloj = null
group Ivn_G = null
real array Ive_Pool
real array Ive_Resto
real array Ive_Fac
real array Ive_AFac
boolean array Ive_On
effect array Ive_Fx
timer array Ive_T
timer array Ive_RT
trigger Ive_Tr = null
endglobals
''')

# --- personaje y técnicas ---
cambia('''    call Pj_Fijar('hVto', 8, 'hCpW', 'hMf9', 175. / 164., 'DT4W', 'hbi9', "Vegito", 99, 6)
''', '''    call Pj_Fijar('hVto', 8, 'hCpW', 'hMf9', 175. / 164., 'DT4W', 'hbi9', "Vegito", 99, 6)
    // v27g: Ivan, celda 2 (la de Goku, oculto desde v25q); técnicas 105-109.
    call Pj_Fijar('hIvb', 2, 0, 'hMfI', 1., 'DT4I', 'hbiI', "Ivan", 105, 5)
''')
TEC = [  # x, puente, T6, base, tecla, ini, nombre, descripción, carta
    (105, 'AIq4', 5800., 3000., 'R', 0, "Twilight's Eve", 'Técnica.', 'DL0F'),
    (106, 'AIqP', 1500., 500., '', 1, 'Chispa arcana', 'Pasiva: al acertar, un rayo cae|nsobre el enemigo con más vida.', 'DL0G'),
    (107, 'AIq1', 1400., 250., 'Q', 1, 'Lightning Avenger', 'Técnica.', 'DL0H'),
    (108, 'AIq2', 2000., 600., 'W', 0, 'Boreas', 'Técnica.', 'DL0I'),
    (109, 'AIq3', 2000., 600., 'E', 0, 'Energy Shield', 'Técnica.', 'DL0J'),
]
t = '    // v27g: técnicas de Ivan (tiers como Cairne).\n'
for x, pu, t6, ba, te, ini, nom, des, ca in TEC:
    t += f'''    set Tec_Puente[{x}] = '{pu}'
    set Tec_Real[{x}] = 0
    set Tec_Max[{x}] = 6
    set Tec_T6[{x}] = {t6:.1f}
    set Tec_Base[{x}] = {ba:.1f}
    set Tec_Tecla[{x}] = "{te}"
    set Tec_Ini[{x}] = {ini}
    set Cua_Nom[{x}] = "{nom}"
    set Cua_Des[{x}] = "{des}"
    set Cua_Tex[{x}] = '{ca}'
'''
cambia("    set Cua_Tex[77] = 'DL0E'\n", "    set Cua_Tex[77] = 'DL0E'\n" + t)
cambia_en('Tec_FacAb', '''    loop
        exitwhen x > 77
''', '''    loop
        // v27g: también Ivan (105-109).
        if x == 78 then
            set x = 105
        endif
        exitwhen x > 109
''')
cambia_en('Tec_Aplicar', '''            set v = false
        endif
''', '''            set v = false
        elseif x == 106 then
            // v27g: Chispa arcana (pasiva de Ivan), sin botón.
            set v = false
        endif
''')

# --- cuerpo, botones, colisión y pasiva ---
cambia_en('Gk_Toca', '''    local integer i = 0
''', '''    local integer i = 0
    // v27g: la celda 2 es Ivan; Goku no sale.
    if Hero_Choice[p] == 2 then
        return false
    endif
''')
cambia('''    set id=Don_Id(p, id)
''', '''    set id=Don_Id(p, id)
    // v27g: celda 2, Ivan.
    if Hero_Choice[p] == 2 then
        set id='hIvb'
    endif
''')
cambia('''    call TriggerRegisterUnitEvent(Pacto_Tr, Game_Hero[p], EVENT_UNIT_DAMAGED)
''', '''    call TriggerRegisterUnitEvent(Pacto_Tr, Game_Hero[p], EVENT_UNIT_DAMAGED)
    // v27g: Energy Shield de Ivan.
    if id == 'hIvb' then
        if Ive_Tr == null then
            set Ive_Tr = CreateTrigger()
            call TriggerAddAction(Ive_Tr, function Ivn_EscudoDano)
        endif
        call TriggerRegisterUnitEvent(Ive_Tr, Game_Hero[p], EVENT_UNIT_DAMAGED)
        set Ive_Pool[p] = 0.
    endif
''')
cambia_en('Don_Botones', '''    elseif id != 'hGok' and id != 'hFrz' ''', '''    elseif id == 'hIvb' then
        // v27g: Ivan (Q Lightning Avenger, W Boreas, E Energy Shield, R Twilight's Eve).
        call UnitAddAbility(Game_Ctrl[p], 'AIq1')
        call UnitAddAbility(Game_Ctrl[p], 'AIq2')
        call UnitAddAbility(Game_Ctrl[p], 'AIq3')
        call UnitAddAbility(Game_Ctrl[p], 'AIq4')
    elseif id != 'hGok' and id != 'hFrz' ''')
cambia("        call s__UnitHitShape_register('h006' , 2. , 48.)\n",
       "        call s__UnitHitShape_register('h006' , 2. , 48.)\n"
       "        call s__UnitHitShape_register('hIvb' , 1.6 , 48.) // v27g: Ivan, como h005\n")
cambia("GetUnitTypeId(Game_Hero[Prc_P]) == 'h006' ) then",
       "GetUnitTypeId(Game_Hero[Prc_P]) == 'h006' or GetUnitTypeId(Game_Hero[Prc_P]) == 'hIvb' ) then")
cambia_en('Prc_Golpe', '''    elseif t == 'h006' and Cop_N < 190 then
''', '''    elseif t == 'hIvb' and Cop_N < 190 then
        // v27g: Chispa arcana de Ivan, como mucho cada 2 s.
        set Prc_Listo[p] = ahora + 2.
        set Cop_Fac = Tec_FacAb(p, 'AIqP')
        call Ivn_Chispa(p, Prc_T)
        set Cop_Fac = 1.
        set Cop_AFac = 1.
    elseif t == 'h006' and Cop_N < 190 then
''')
cambia("    call RegisterSpellEffectEvent('ACb1', function Cop_Grieta)\n",
       "    call RegisterSpellEffectEvent('ACb1', function Cop_Grieta)\n"
       "    // v27g: Ivan.\n"
       "    call RegisterSpellEffectEvent('AIq1', function Ivn_Vengador)\n"
       "    call RegisterSpellEffectEvent('AIq2', function Ivn_Boreas)\n"
       "    call RegisterSpellEffectEvent('AIq3', function Ivn_Escudo)\n"
       "    call RegisterSpellEffectEvent('AIq4', function Ivn_Ocaso)\n")

# --- técnicas de Ivan (antes de Prc_Golpe: usan Cop_* y Tec_FacAb) ---
antes_funcion('Prc_Golpe', r'''// v27g: Ivan. Tier de la técnica x (el mayor del libro y de Rush), de 1 a 7.
function Ivn_Tier takes integer p, integer x returns integer
    return IMinBJ(7, IMaxBJ(1, IMaxBJ(Tec_Niv[p * 200 + x], Rush_TNiv[p * 200 + x])))
endfunction

// Piezas de efecto (unidades con modelo, hIv*): se quitan a los k décimos de segundo.
function Ivn_Paso takes nothing returns nothing
    local integer i = Ivn_N - 1
    loop
        exitwhen i < 0
        set Ivn_K[i] = Ivn_K[i] - 1
        if Ivn_K[i] <= 0 then
            call RemoveUnit(Ivn_U[i])
            set Ivn_N = Ivn_N - 1
            set Ivn_U[i] = Ivn_U[Ivn_N]
            set Ivn_K[i] = Ivn_K[Ivn_N]
            set Ivn_U[Ivn_N] = null
        endif
        set i = i - 1
    endloop
    if Ivn_N == 0 then
        call PauseTimer(Ivn_Reloj)
    endif
endfunction

function Ivn_Pieza takes integer id, real x, real y, real ts, integer k returns nothing
    local unit u
    if Ivn_N >= 32 then
        return
    endif
    set u = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), id, x, y, 270.)
    call SetUnitTimeScale(u, ts)
    set Ivn_U[Ivn_N] = u
    set Ivn_K[Ivn_N] = k
    set Ivn_N = Ivn_N + 1
    if Ivn_Reloj == null then
        set Ivn_Reloj = CreateTimer()
    endif
    if Ivn_N == 1 then
        call TimerStart(Ivn_Reloj, 0.1, true, function Ivn_Paso)
    endif
    set u = null
endfunction

// Rayo que salta n veces desde (x, y) al enemigo más cercano a alcance que no esté en Ivn_G; daño a r de cada uno.
function Ivn_Saltos takes integer p, real x, real y, integer n, real alcance, real dano, real r returns nothing
    local unit src = Cop_Fuente(p)
    local player o = Player(p)
    local unit u
    local unit mejor
    local real bd
    local real d
    if Cop_Enum == null then
        set Cop_Enum = CreateGroup()
    endif
    loop
        exitwhen n <= 0
        set mejor = null
        set bd = alcance * alcance
        call GroupEnumUnitsInRange(Cop_Enum, x, y, alcance, null)
        loop
            set u = FirstOfGroup(Cop_Enum)
            exitwhen u == null
            call GroupRemoveUnit(Cop_Enum, u)
            if s__GroundCollision_isTarget(u, src, o) and not IsUnitInGroup(u, Ivn_G) then
                set d = (GetUnitX(u) - x) * (GetUnitX(u) - x) + (GetUnitY(u) - y) * (GetUnitY(u) - y)
                if d <= bd then
                    set bd = d
                    set mejor = u
                endif
            endif
        endloop
        exitwhen mejor == null
        call Cop_Rayo(x, y, mejor)
        set x = GetUnitX(mejor)
        set y = GetUnitY(mejor)
        call GroupAddUnit(Ivn_G, mejor)
        call DestroyEffect(AddSpecialEffect("Abilities\\Weapons\\Bolt\\BoltImpact.mdl", x, y))
        call Cop_Opc()
        call Cop_Area(p, null, 0., x, y, r, dano)
        set n = n - 1
    endloop
    set src = null
    set o = null
    set mejor = null
endfunction

// Pasiva Chispa arcana: rayo sobre el enemigo con más vida máxima a 600 del golpeado, área 250, y saltos.
function Ivn_Chispa takes integer p, unit blanco returns nothing
    local unit src = Cop_Fuente(p)
    local player o = Player(p)
    local unit u
    local unit mejor = null
    local real x
    local real y
    if Cop_Enum == null then
        set Cop_Enum = CreateGroup()
    endif
    if Ivn_G == null then
        set Ivn_G = CreateGroup()
    endif
    call GroupEnumUnitsInRange(Cop_Enum, GetUnitX(blanco), GetUnitY(blanco), 600., null)
    loop
        set u = FirstOfGroup(Cop_Enum)
        exitwhen u == null
        call GroupRemoveUnit(Cop_Enum, u)
        if s__GroundCollision_isTarget(u, src, o) then
            if mejor == null or GetUnitState(u, UNIT_STATE_MAX_LIFE) > GetUnitState(mejor, UNIT_STATE_MAX_LIFE) then
                set mejor = u
            endif
        endif
    endloop
    if mejor != null then
        set x = GetUnitX(mejor)
        set y = GetUnitY(mejor)
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Other\\Monsoon\\MonsoonBoltTarget.mdl", x, y))
        call Cop_Opc()
        call Cop_Area(p, null, 0., x, y, 250., 500.)
        call GroupAddUnit(Ivn_G, mejor)
        call Ivn_Saltos(p, x, y, 2 + (Ivn_Tier(p, 106) - 1) / 2, 500., 250., 150.)
        call GroupClear(Ivn_G)
    endif
    set src = null
    set o = null
    set mejor = null
endfunction

// Q Lightning Avenger: el enemigo más cercano dentro de un cono (unos 35°) de 1500 hacia el punto, y saltos de 500.
function Ivn_Vengador takes nothing returns nothing
    local integer p = Cop_Inicio()
    local unit src
    local player o
    local unit u
    local unit mejor = null
    local real bd = 100000000.
    local real dx
    local real dy
    local real d
    local real c
    local real s
    if p < 0 then
        return
    endif
    set src = Cop_Fuente(p)
    set o = Player(p)
    set c = Cos(Cop_LA)
    set s = Sin(Cop_LA)
    if Cop_Enum == null then
        set Cop_Enum = CreateGroup()
    endif
    if Ivn_G == null then
        set Ivn_G = CreateGroup()
    endif
    call GroupEnumUnitsInRange(Cop_Enum, Cop_HX, Cop_HY, 1500. * Cop_AFac, null)
    loop
        set u = FirstOfGroup(Cop_Enum)
        exitwhen u == null
        call GroupRemoveUnit(Cop_Enum, u)
        if s__GroundCollision_isTarget(u, src, o) then
            set dx = GetUnitX(u) - Cop_HX
            set dy = GetUnitY(u) - Cop_HY
            set d = SquareRoot(dx * dx + dy * dy)
            if d < bd and (d < 150. or dx * c + dy * s >= 0.82 * d) then
                set bd = d
                set mejor = u
            endif
        endif
    endloop
    if mejor != null then
        set dx = GetUnitX(mejor)
        set dy = GetUnitY(mejor)
        call Cop_Rayo(Cop_HX, Cop_HY, mejor)
        call GroupAddUnit(Ivn_G, mejor)
        call DestroyEffect(AddSpecialEffect("Abilities\\Weapons\\Bolt\\BoltImpact.mdl", dx, dy))
        call Cop_Opc()
        call Cop_Area(p, null, 0., dx, dy, 150., 250.)
        call Ivn_Saltos(p, dx, dy, 2 + Ivn_Tier(p, 107), 500., 250., 150.)
        call GroupClear(Ivn_G)
    else
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Other\\Monsoon\\MonsoonBoltTarget.mdl", Cop_PX, Cop_PY))
    endif
    set Cop_Fac = 1.
    set Cop_AFac = 1.
    set src = null
    set o = null
    set mejor = null
endfunction

// W Boreas: nova alrededor de Ivan; congela (aturde) 1 s en el 40 % central.
function Ivn_Boreas takes nothing returns nothing
    local integer p = Cop_Inicio()
    local real r
    local real a
    local integer i = 0
    if p < 0 then
        return
    endif
    set r = 450. + 50. * (Ivn_Tier(p, 108) - 1)
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Undead\\FrostNova\\FrostNovaTarget.mdl", Cop_HX, Cop_HY))
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Orc\\WarStomp\\WarStompCaster.mdl", Cop_HX, Cop_HY))
    loop
        exitwhen i >= 10
        set a = i * bj_PI / 5.
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Undead\\FrostNova\\FrostNovaTarget.mdl", Cop_HX + 0.75 * r * Cop_AFac * Cos(a), Cop_HY + 0.75 * r * Cop_AFac * Sin(a)))
        set i = i + 1
    endloop
    call Ivn_Pieza('hIv8', Cop_HX, Cop_HY, 1., 20)
    call Cop_Opc()
    set Cop_oFre = 3.
    call Cop_Area(p, null, 0., Cop_HX, Cop_HY, r, 600.)
    call Cop_Opc()
    set Cop_oAtu = 1.
    call Cop_Area(p, null, 0., Cop_HX, Cop_HY, r * 0.4, 0.)
    call Cop_Opc()
    set Cop_Fac = 1.
    set Cop_AFac = 1.
endfunction

// E Energy Shield: al acabar (6 s) o al romperse, onda que daña, empuja y aturde.
function Ivn_EscudoFin takes nothing returns nothing
    local timer t = GetExpiredTimer()
    local integer p = 0
    local unit h
    local real f
    local real af
    loop
        exitwhen p > 7
        exitwhen Ive_T[p] == t
        set p = p + 1
    endloop
    set t = null
    if p > 7 then
        return
    endif
    if not Ive_On[p] then
        return
    endif
    set Ive_On[p] = false
    set Ive_Pool[p] = 0.
    call PauseTimer(Ive_T[p])
    if Ive_Fx[p] != null then
        call DestroyEffect(Ive_Fx[p])
        set Ive_Fx[p] = null
    endif
    set h = Game_Hero[p]
    if h != null and UnitAlive(h) then
        set f = Cop_Fac
        set af = Cop_AFac
        set Cop_Fac = Ive_Fac[p]
        set Cop_AFac = Ive_AFac[p]
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Orc\\WarStomp\\WarStompCaster.mdl", GetUnitX(h), GetUnitY(h)))
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\Thunderclap\\ThunderClapCaster.mdl", GetUnitX(h), GetUnitY(h)))
        call Cop_Opc()
        set Cop_oEmp = 350.
        set Cop_oAtu = 1.
        call Cop_Area(p, null, 0., GetUnitX(h), GetUnitY(h), 450., 600.)
        call Cop_Opc()
        set Cop_Fac = f
        set Cop_AFac = af
    endif
    set h = null
endfunction

// Vida que no cabía bajo el máximo en el momento del golpe: se devuelve al acabar el evento.
function Ivn_EscudoResto takes nothing returns nothing
    local timer t = GetExpiredTimer()
    local integer p = 0
    loop
        exitwhen p > 7
        exitwhen Ive_RT[p] == t
        set p = p + 1
    endloop
    set t = null
    if p > 7 then
        return
    endif
    if UnitAlive(Game_Hero[p]) then
        call SetWidgetLife(Game_Hero[p], GetWidgetLife(Game_Hero[p]) + Ive_Resto[p])
    endif
    set Ive_Resto[p] = 0.
endfunction

// Golpe a Ivan con escudo: la parte absorbida se suma a la vida antes de que entre el daño.
function Ivn_EscudoDano takes nothing returns nothing
    local unit u = GetTriggerUnit()
    local integer p = GetPlayerId(GetOwningPlayer(u))
    local real d = GetEventDamage()
    local real a
    local real l
    local real m
    if p < 0 or p > 7 or u != Game_Hero[p] or not Ive_On[p] or Ive_Pool[p] <= 0. or d <= 0. then
        set u = null
        return
    endif
    set a = RMinBJ(d, Ive_Pool[p])
    set Ive_Pool[p] = Ive_Pool[p] - a
    set l = GetWidgetLife(u)
    set m = GetUnitState(u, UNIT_STATE_MAX_LIFE)
    if l + a <= m then
        call SetWidgetLife(u, l + a)
    else
        call SetWidgetLife(u, m)
        set Ive_Resto[p] = Ive_Resto[p] + l + a - m
        call TimerStart(Ive_RT[p], 0., false, function Ivn_EscudoResto)
    endif
    if Ive_Pool[p] <= 0. then
        call TimerStart(Ive_T[p], 0., false, function Ivn_EscudoFin)
    endif
    set u = null
endfunction

function Ivn_Escudo takes nothing returns nothing
    local integer p = Cop_Inicio()
    if p < 0 then
        return
    endif
    if Ive_T[p] == null then
        set Ive_T[p] = CreateTimer()
        set Ive_RT[p] = CreateTimer()
    endif
    set Ive_Fac[p] = Cop_Fac
    set Ive_AFac[p] = Cop_AFac
    set Ive_Pool[p] = 600. * Cop_Fac
    if Ive_Fx[p] == null then
        set Ive_Fx[p] = AddSpecialEffectTarget("Abilities\\Spells\\Human\\ManaShield\\ManaShieldCaster.mdl", Game_Hero[p], "origin")
    endif
    set Ive_On[p] = true
    call TimerStart(Ive_T[p], 6., false, function Ivn_EscudoFin)
    set Cop_Fac = 1.
    set Cop_AFac = 1.
endfunction

// R Twilight's Eve, versión rápida (como A0Y4 de Evo): todo al instante en el punto, sin cámara ni esperas.
function Ivn_Ocaso takes nothing returns nothing
    local integer p = Cop_Inicio()
    local real x
    local real y
    if p < 0 then
        return
    endif
    set x = Cop_PX
    set y = Cop_PY
    if not Cop_Dentro(x, y) then
        set x = Cop_HX
        set y = Cop_HY
    endif
    call Ivn_Pieza('hIv2', x, y, 1., 30)
    call Ivn_Pieza('hIv5', x, y, 1., 40)
    call Ivn_Pieza('hIv7', x, y, 1., 40)
    call Ivn_Pieza('hIv3', x + 250., y, 1., 30)
    call Ivn_Pieza('hIv3', x - 200., y + 200., 1., 30)
    call Ivn_Pieza('hIv3', x - 100., y - 250., 1., 30)
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\Thunderclap\\ThunderClapCaster.mdl", x, y))
    call Cop_Opc()
    set Cop_oFre = 3.
    set Cop_oPct = 0.04
    call Cop_Area(p, null, 0., x, y, 650., 3000.)
    call Cop_Opc()
    set Cop_Fac = 1.
    set Cop_AFac = 1.
endfunction
''')

# --- precarga de los modelos de Ivan (sólo caché de archivos) ---
cambia('    call Preload("dummy.mdx")\n', '    call Preload("dummy.mdx")\n    // v27g: Ivan.\n' + ''.join(
    f'    call Preload("{m}")\n' for m in (
        'war3mapImported\\\\LaserStrike.mdx', 'war3mapImported\\\\NuclearExplosion.mdx',
        'war3mapImported\\\\ExplosionBIG.mdx', 'war3mapImported\\\\NewMassiveEX.mdx',
        'war3mapImported\\\\RetratoIvan.mdx', 'war3mapImported\\\\MvpFrenteIvan.mdx',
        'units\\\\human\\\\Kael\\\\Kael.mdx')))

# --- selección: icono, retrato, voces y panel de técnicas ---
cambia("    // v25q: oculto (sólo Tauren y Cairne). set Hero_Icon[2] = 'DT4G'\n",
       "    // v25q: oculto (sólo Tauren y Cairne). set Hero_Icon[2] = 'DT4G'\n"
       "    // v27g: la celda 2 es Ivan.\n    set Hero_Icon[2] = 'DT4I'\n")
cambia("    call Ret_Crear(2, 'dpg2')\n", "    // v27g: Ivan (retrato de Kael).\n    call Ret_Crear(2, 'dpi2')\n")
cambia('''    call Hero_NewVoice(5, "Units\\\\Orc\\\\Cairne\\\\CairneYes1.wav", 1457)
''', '''    call Hero_NewVoice(5, "Units\\\\Orc\\\\Cairne\\\\CairneYes1.wav", 1457)
    // v27g: Ivan (voces de Kael; duración medida de los wav de War3xlocal.mpq).
    call Hero_NewVoice(6, "Units\\\\Human\\\\Kael\\\\KaelWhat1.wav", 1494)
    call Hero_NewVoice(7, "Units\\\\Human\\\\Kael\\\\KaelReady1.wav", 1249)
    call Hero_NewVoice(8, "Units\\\\Human\\\\Kael\\\\KaelYes1.wav", 915)
''')
cambia_en('Hero_StopVoices', 'exitwhen i > 5', 'exitwhen i > 8')
cambia_en('Hab_Mostrar', 'exitwhen i > 104', 'exitwhen i > 109')
ICO = [(107, 1403.0, 'DL0H'), (108, 1445.0, 'DL0I'), (109, 1487.0, 'DL0J'), (105, 1529.0, 'DL0F'), (106, 1571.0, 'DL0G')]
cambia('    call SetUnitScale(Hab_Ico[104], 0, 0, 0)\n', '    call SetUnitScale(Hab_Ico[104], 0, 0, 0)\n    // v27g: Ivan.\n' + ''.join(
    f"    set Hab_Ico[{x}] = Title_Pic('uidb', {px}, 528, 38, 38, 402, '{c}')\n"
    f"    call SetUnitScale(Hab_Ico[{x}], 0, 0, 0)\n" for x, px, c in ICO))
HAB = {
    105: ("Twilight's Eve (|cffffcc00R|r)", ['Definitiva rápida, sin cinemática: un', 'láser cae sobre el punto y estalla en',
          'una explosión enorme. Mucho daño en', 'área (más el 4 % de la vida máxima) y', 'frena 3 s a los que sobreviven.'],
          'Recarga 90 s, sin maná.'),
    106: ('Chispa arcana (pasiva)', ['Al acertar con las armas, un rayo cae', 'sobre el enemigo con más vida cerca y',
          'daña en área. Salta a 2 enemigos más', 'y uno más cada 2 tiers.'], 'Como mucho una vez cada 2 s.'),
    107: ('Lightning Avenger (|cffffcc00Q|r)', ['Un rayo sale hacia el punto (hasta', '1500) y salta entre enemigos: 4 en T1',
          'y uno más por tier (10 en T7). Cada', 'salto daña al enemigo y a los de su', 'lado.'], 'Recarga 20 s, sin maná.'),
    108: ('Boreas (|cffffcc00W|r)', ['Nova de hielo alrededor de Ivan: daña', 'y frena 3 s a los enemigos; los del',
          'centro quedan congelados 1 s. El radio', 'crece con el tier.'], 'Recarga 30 s, sin maná.'),
    109: ('Energy Shield (|cffffcc00E|r)', ['Un escudo absorbe el daño durante 6 s.', 'Al romperse o al acabar suelta una',
          'onda que daña, empuja y aturde 1 s a', 'los enemigos de alrededor.'], 'Recarga 30 s, sin maná.'),
}
t = '    // v27g: la celda 2 es Ivan (Q W E R y la pasiva).\n    set Hab_N[2] = 5\n'
for i, x in enumerate((107, 108, 109, 105, 106)):
    t += f'    set Hab_Orden[{16 + i}] = {x}\n'
for x, (nom, lin, cd) in HAB.items():
    assert len(lin) <= 7 and all(len(l) <= 40 for l in lin), x
    t += f'    set Hab_Nom[{x}] = "{nom}"\n'
    t += ''.join(f'    set Hab_L[{x * 8 + k}] = "{l}"\n' for k, l in enumerate(lin))
    t += f'    set Hab_L[{x * 8 + 7}] = "|cff808080{cd}|r"\n'
f = funcion('Hab_Datos')
assert f.endswith('endfunction\n') and src.count(f) == 1
src = src.replace(f, f[:-len('endfunction\n')] + U(t) + 'endfunction\n')

# Nombres de registros v27f -> v27g.
var = ''
mm = re.search(r'call Reg\("inicio v27f-([a-z0-9-]+)"\)', src)
if mm:
    var = mm.group(1)
    cambia('call Reg("inicio v27f-%s")' % var, 'call Reg("inicio v27g-%s")' % var)
for x, y in (('call PreloadGenEnd("lat\\\\v27f-1.txt")', 'call PreloadGenEnd("lat\\\\v27g-1.txt")'),
             ('"lat\\\\v27f-lan-j"', '"lat\\\\v27g-lan-j"'),
             ('"lat\\\\v27f-registro-j"', '"lat\\\\v27g-registro-j"')):
    assert src.count(x) <= 1, x
    src = src.replace(x, y)
assert 'v27f-' not in re.sub(r'//[^\n]*', '', src), 'quedan nombres v27f'
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v27g: Ivan en la celda 2 (técnicas 105-109, R rápida)', var and '(registro %s)' % var)
