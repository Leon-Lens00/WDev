#!/usr/bin/env python3
"""v27j (29/11/2026), sobre v27i. Ivan al nivel de Tauren y Cairne.

Leon: "el ulti de Ivan hay que reducirlo al nivel como esta del tauren o cairne, tambien me diras si es multi
instancia para que varias ejecuciones, el escudo sera una pasiva, se activara sola cada cierto tiempo luego de ser
usado, cada tier lo hace menos, y hay que reducir su CD ya que es algo alto tambien, el Q o rayo ahora sera un dummy o
copia de kael que se lanza a un punto y castea su rayo cada vez, la W tambien, se lanzara y el area ira creciendo 5
veces, con las mejoras tier crecera mas, los CD ajustalos como las de cairne y tauren".

- R (Ivn_Ocaso*): estallido 1500 de base (2900 en T6, antes 3000/5800) y 2 % de la vida máxima (antes 4 %); la Q y la
  W de dentro al 30 % (antes 60 %); atracción 40 -> 300 por segundo (antes 400). Sigue a 1300 y 10 s. Multiinstancia:
  hasta 8 cargas a la vez en ranuras propias (Ivo_P[s]), también del mismo jugador; v27i sólo admitía una por jugador.
  Ivn_Pieza admite 128.
- E Energy Shield pasa a pasiva (sin botón, Tec_Tecla "", desde el inicio como Chispa): Ivn_EscudoEn se activa sola
  cada 0,5 s si no está puesta y acabó la espera; la espera empieza al terminar el escudo: 15 s en T1, 4/3 s menos por
  tier (7 s en T7).
- Q (Ivn_QLanzar): una copia de Kael (hCpI) vuela al punto (150-1200) en 0,5 s y al caer suelta el rayo: al enemigo más
  cercano a 900 y 2 + tier saltos, daño completo de la Q.
- W (Ivn_WLanzar): la copia vuela al punto (150-900) y canaliza 5 novas cada 0,4 s cuyo radio crece: 150 + g × n con
  g = 60 + 15 por tier (T1 210 -> 450, T7 300 -> 900); 150 de base por nova y frena 3 s; la última congela 1 s el 40 %
  central.
- Recargas como Cairne/Tauren en objetos_v27j.py: Q 9,75, W 14,62, R 27.
Uso: v27j.py ENTRADA_V27I.j SALIDA.j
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
    global src
    f = funcion(nombre)
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(f) == 1 and f.count(viejo) == 1, (f.count(viejo), viejo[:120])
    src = src.replace(f, f.replace(viejo, nuevo))


for n in ('Ivl_', 'Ivp_', 'Ive_Cd', 'Ivo_P[', 'Ivn_QLanzar', 'Ivn_EscudoEn'):
    assert n not in src, n

cambia('\nboolean array Ivo_On\n', '''
boolean array Ivo_On
// v27j: dueño de cada ranura de carga (hasta 8 a la vez).
integer array Ivo_P
// v27j: espera del escudo pasivo y copias lanzadas de la Q y la W.
real array Ive_Cd
timer Ivp_Reloj = null
unit array Ivl_U
integer array Ivl_P
integer array Ivl_T
integer array Ivl_K
integer array Ivl_NT
integer array Ivl_Fase
integer array Ivl_N
real array Ivl_SX
real array Ivl_SY
real array Ivl_TX
real array Ivl_TY
real array Ivl_Fac
real array Ivl_AFac
integer Ivl_Cnt = 0
timer Ivl_Reloj = null
''')
cambia_en('Ivn_Pieza', '    if Ivn_N >= 64 then\n', '    // v27j: 128 (varias cargas de la R a la vez).\n    if Ivn_N >= 128 then\n')

# --- escudo: espera al terminar ---
cambia_en('Ivn_EscudoFin', '''    set Ive_On[p] = false
    set Ive_Pool[p] = 0.
''', '''    set Ive_On[p] = false
    set Ive_Pool[p] = 0.
    // v27j: pasiva; vuelve sola tras 15 s en T1 y 4/3 s menos por tier (7 s en T7).
    set Ive_Cd[p] = 15. - 4. / 3. * I2R(Ivn_Tier(p, 109) - 1)
''')

# --- bloque de la R, la Q y la W lanzadas y el escudo pasivo (sustituye de Ivn_OcasoFin a Ivn_Ocaso) ---
a = src.index('// R Twilight\'s Eve, versión rápida'.encode('utf-8').decode('latin-1'))
f = funcion('Ivn_Ocaso')
b = src.index(f) + len(f)
assert src[a:b].count('\nfunction ') == 6

nuevo = r'''// v27j: escudo pasivo de Ivan (antes la E): lo pone Ivn_Pasiva cuando acaba la espera.
function Ivn_EscudoEn takes integer p returns nothing
    set Cop_Fac = Tec_FacAb(p, 'AIq3')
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
function Ivn_Pasiva takes nothing returns nothing
    local integer p = 0
    local integer this
    local unit h
    loop
        exitwhen p > 7
        set h = Game_Hero[p]
        if h != null and GetUnitTypeId(h) == 'hIvb' and UnitAlive(h) and not Ive_On[p] then
            set this = s__RapidPair_fromController(Game_Ctrl[p])
            if this != 0 and not s__RapidPair_down[this] then
                set Ive_Cd[p] = Ive_Cd[p] - 0.5
                if Ive_Cd[p] <= 0. then
                    call Ivn_EscudoEn(p)
                endif
            endif
        endif
        set p = p + 1
    endloop
    set h = null
endfunction
function Ivn_PasivaArrancar takes nothing returns nothing
    if Ivp_Reloj == null then
        set Ivp_Reloj = CreateTimer()
        call TimerStart(Ivp_Reloj, 0.5, true, function Ivn_Pasiva)
    endif
endfunction
// v27j: rayo de la Q desde (x, y) al enemigo más cercano a menos de r y 2 + tier saltos; m multiplica el factor de la Q.
function Ivn_QDesde takes integer p, real x, real y, real r, real m returns nothing
    local unit src = Cop_Fuente(p)
    local player o = Player(p)
    local unit u
    local unit mejor = null
    local real bd = 100000000.
    local real dx
    local real dy
    local real d
    set Cop_Fac = Tec_FacAb(p, 'AIq1') * m
    if Cop_Enum == null then
        set Cop_Enum = CreateGroup()
    endif
    if Ivn_G == null then
        set Ivn_G = CreateGroup()
    endif
    call GroupEnumUnitsInRange(Cop_Enum, x, y, r, null)
    loop
        set u = FirstOfGroup(Cop_Enum)
        exitwhen u == null
        call GroupRemoveUnit(Cop_Enum, u)
        if s__GroundCollision_isTarget(u, src, o) then
            set dx = GetUnitX(u) - x
            set dy = GetUnitY(u) - y
            set d = dx * dx + dy * dy
            if d < bd then
                set bd = d
                set mejor = u
            endif
        endif
    endloop
    if mejor != null then
        set dx = GetUnitX(mejor)
        set dy = GetUnitY(mejor)
        call Cop_Rayo(x, y, mejor)
        call GroupAddUnit(Ivn_G, mejor)
        call DestroyEffect(AddSpecialEffect("Abilities\\Weapons\\Bolt\\BoltImpact.mdl", dx, dy))
        call Cop_Opc()
        call Cop_Area(p, null, 0., dx, dy, 150., 250.)
        call Ivn_Saltos(p, dx, dy, 2 + Ivn_Tier(p, 107), 500., 250., 150.)
        call GroupClear(Ivn_G)
    else
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Other\\Monsoon\\MonsoonBoltTarget.mdl", x, y))
    endif
    set Cop_Fac = 1.
    set Cop_AFac = 1.
    set src = null
    set o = null
    set mejor = null
endfunction
// v27j: una nova de la W en (x, y) de radio r (sin el factor de área); dano de base, m multiplica el factor de la W;
// la última congela 1 s el 40 % central.
function Ivn_Nova takes integer p, real x, real y, real r, real dano, real m, boolean ultima returns nothing
    local real a
    local integer i = 0
    local integer n
    set Cop_Fac = Tec_FacAb(p, 'AIq2') * m
    set n = 8 + R2I(r / 100.)
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Undead\\FrostNova\\FrostNovaTarget.mdl", x, y))
    loop
        exitwhen i >= n
        set a = 2. * bj_PI * I2R(i) / I2R(n)
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Undead\\FrostNova\\FrostNovaTarget.mdl", x + 0.85 * r * Cop_AFac * Cos(a), y + 0.85 * r * Cop_AFac * Sin(a)))
        set i = i + 1
    endloop
    call Cop_Opc()
    set Cop_oFre = 3.
    call Cop_Area(p, null, 0., x, y, r, dano)
    if ultima then
        call Cop_Opc()
        set Cop_oAtu = 1.
        call Cop_Area(p, null, 0., x, y, r * 0.4, 0.)
    endif
    call Cop_Opc()
    set Cop_Fac = 1.
    set Cop_AFac = 1.
endfunction
// v27j: W dentro del área de la R, al 30 %.
function Ivn_OcasoW takes integer p, real x, real y returns nothing
    call Ivn_Pieza('hIv8', x, y, 1., 20)
    call Ivn_Nova(p, x, y, 450. + 50. * (Ivn_Tier(p, 108) - 1), 600., 0.3, true)
endfunction
function Ivn_WRadio takes integer p, integer n returns real
    return 150. + (60. + 15. * I2R(Ivn_Tier(p, 108) - 1)) * I2R(n)
endfunction
// --- copias lanzadas de la Q (T 1) y la W (T 2), pasos de 0,03 s ---
function Ivn_LanzaQuitar takes integer i returns nothing
    local integer j
    if Ivl_U[i] != null then
        call RemoveUnit(Ivl_U[i])
    endif
    set Ivl_Cnt = Ivl_Cnt - 1
    set j = Ivl_Cnt
    set Ivl_U[i] = Ivl_U[j]
    set Ivl_P[i] = Ivl_P[j]
    set Ivl_T[i] = Ivl_T[j]
    set Ivl_K[i] = Ivl_K[j]
    set Ivl_NT[i] = Ivl_NT[j]
    set Ivl_Fase[i] = Ivl_Fase[j]
    set Ivl_N[i] = Ivl_N[j]
    set Ivl_SX[i] = Ivl_SX[j]
    set Ivl_SY[i] = Ivl_SY[j]
    set Ivl_TX[i] = Ivl_TX[j]
    set Ivl_TY[i] = Ivl_TY[j]
    set Ivl_Fac[i] = Ivl_Fac[j]
    set Ivl_AFac[i] = Ivl_AFac[j]
    set Ivl_U[j] = null
endfunction
function Ivn_LanzaTick takes nothing returns nothing
    local integer i = Ivl_Cnt - 1
    local integer p
    local real t
    local real x
    local real y
    local unit u
    loop
        exitwhen i < 0
        set u = Ivl_U[i]
        set p = Ivl_P[i]
        set Ivl_K[i] = Ivl_K[i] + 1
        if Ivl_Fase[i] == 0 then
            set t = RMinBJ(1., I2R(Ivl_K[i]) / I2R(Ivl_NT[i]))
            set x = Ivl_SX[i] + (Ivl_TX[i] - Ivl_SX[i]) * t
            set y = Ivl_SY[i] + (Ivl_TY[i] - Ivl_SY[i]) * t
            call SetUnitX(u, x)
            call SetUnitY(u, y)
            call SetUnitFlyHeight(u, 4. * 250. * t * (1. - t), 0.)
            if t >= 1. then
                set Ivl_Fase[i] = 1
                set Ivl_K[i] = 0
                call SetUnitFlyHeight(u, 0., 0.)
                call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\Thunderclap\\ThunderClapCaster.mdl", x, y))
                if Ivl_T[i] == 1 then
                    call SetUnitAnimation(u, "spell")
                    call Ivn_QDesde(p, x, y, 900., 1.)
                    // Se va a los 0,6 s.
                    set Ivl_NT[i] = 20
                else
                    call SetUnitAnimation(u, "spell channel")
                    call Ivn_Pieza('hIv8', x, y, 1., 22)
                    set Ivl_N[i] = 0
                    set Ivl_NT[i] = 13
                    set Ivl_K[i] = 13
                endif
            endif
        endif
        if Ivl_Fase[i] == 1 then
            if Ivl_T[i] == 1 then
                if Ivl_K[i] >= Ivl_NT[i] then
                    set Ivl_Fase[i] = 2
                    set Ivl_K[i] = 0
                endif
            elseif Ivl_K[i] >= 13 then
                // Cinco novas cada 0,4 s, cada una más grande.
                set Ivl_K[i] = 0
                set Ivl_N[i] = Ivl_N[i] + 1
                set Cop_AFac = Ivl_AFac[i]
                call Ivn_Nova(p, GetUnitX(u), GetUnitY(u), Ivn_WRadio(p, Ivl_N[i]), 150., 1., Ivl_N[i] >= 5)
                if Ivl_N[i] >= 5 then
                    set Ivl_Fase[i] = 2
                    set Ivl_K[i] = 0
                endif
            endif
        elseif Ivl_Fase[i] == 2 then
            call SetUnitVertexColor(u, 140, 210, 255, IMaxBJ(0, 150 - 15 * Ivl_K[i]))
            if Ivl_K[i] >= 10 then
                call Ivn_LanzaQuitar(i)
            endif
        endif
        set i = i - 1
    endloop
    set u = null
    call Cop_Arrancar()
    if Ivl_Cnt <= 0 then
        set Ivl_Cnt = 0
        call PauseTimer(Ivl_Reloj)
    endif
endfunction
// La copia de Kael sale del héroe hacia (Cop_PX, Cop_PY) en 0,5 s.
function Ivn_Lanzar takes integer p, integer tipo returns nothing
    local integer i = Ivl_Cnt
    local unit u
    if i >= 32 then
        return
    endif
    set u = CreateUnit(Player(p), 'hCpI', Cop_HX, Cop_HY, Cop_LA * bj_RADTODEG)
    call SetUnitVertexColor(u, 140, 210, 255, 150)
    call SetUnitPathing(u, false)
    if UnitAddAbility(u, 'Amrf') then
        call UnitRemoveAbility(u, 'Amrf')
    endif
    call SetUnitAnimation(u, "walk")
    set Ivl_U[i] = u
    set Ivl_P[i] = p
    set Ivl_T[i] = tipo
    set Ivl_K[i] = 0
    set Ivl_NT[i] = 17
    set Ivl_Fase[i] = 0
    set Ivl_N[i] = 0
    set Ivl_SX[i] = Cop_HX
    set Ivl_SY[i] = Cop_HY
    set Ivl_TX[i] = Cop_PX
    set Ivl_TY[i] = Cop_PY
    set Ivl_Fac[i] = Cop_Fac
    set Ivl_AFac[i] = Cop_AFac
    set Ivl_Cnt = i + 1
    if Ivl_Reloj == null then
        set Ivl_Reloj = CreateTimer()
    endif
    if Ivl_Cnt == 1 then
        call TimerStart(Ivl_Reloj, 0.03, true, function Ivn_LanzaTick)
    endif
    set u = null
endfunction
function Ivn_QLanzar takes nothing returns nothing
    local integer p = Cop_Inicio()
    if p < 0 then
        return
    endif
    call Cop_Punto(150., 1200.)
    call Ivn_Lanzar(p, 1)
    set Cop_Fac = 1.
    set Cop_AFac = 1.
endfunction
function Ivn_WLanzar takes nothing returns nothing
    local integer p = Cop_Inicio()
    if p < 0 then
        return
    endif
    call Cop_Punto(150., 900.)
    call Ivn_Lanzar(p, 2)
    set Cop_Fac = 1.
    set Cop_AFac = 1.
endfunction
// --- R Twilight's Eve: carga de 10 s por ranura s (hasta 8 a la vez) ---
function Ivn_OcasoFin takes integer s returns nothing
    local integer p = Ivo_P[s]
    local real x = Ivo_X[s]
    local real y = Ivo_Y[s]
    call Ivn_Pieza('hIv5', x, y, 1., 40)
    call Ivn_Pieza('hIv7', x, y, 1., 40)
    call Ivn_Pieza('hIv3', x + 450., y, 1., 30)
    call Ivn_Pieza('hIv3', x - 350., y + 350., 1., 30)
    call Ivn_Pieza('hIv3', x - 200., y - 450., 1., 30)
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\Thunderclap\\ThunderClapCaster.mdl", x, y))
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Orc\\WarStomp\\WarStompCaster.mdl", x, y))
    if Ivo_Fx[s] != null then
        call DestroyEffect(Ivo_Fx[s])
        set Ivo_Fx[s] = null
    endif
    if Ivo_Sig[s] != null then
        call RemoveUnit(Ivo_Sig[s])
        set Ivo_Sig[s] = null
    endif
    if Ivo_We[s] != null then
        call RemoveWeatherEffect(Ivo_We[s])
        set Ivo_We[s] = null
    endif
    if Ivo_Rect[s] != null then
        call RemoveRect(Ivo_Rect[s])
        set Ivo_Rect[s] = null
    endif
    set Ivo_C[s] = null
    set Cop_Fac = Ivo_Fac[s]
    set Cop_AFac = Ivo_AFac[s]
    call Cop_Anillo(x, y, 1300. * Cop_AFac, 16)
    call Cop_Opc()
    set Cop_oFre = 3.
    // v27j: al nivel de Cairne y el Tauren (antes 3000 y 4 %).
    set Cop_oPct = 0.02
    call Cop_Area(p, null, 0., x, y, 1300., 1500.)
    call Cop_Opc()
    set Cop_Fac = 1.
    set Cop_AFac = 1.
endfunction
function Ivn_OcasoPaso takes integer s, integer k returns nothing
    local integer p = Ivo_P[s]
    local real x = Ivo_X[s]
    local real y = Ivo_Y[s]
    local real r = (400. + 9. * I2R(k)) * Ivo_AFac[s]
    local real a
    local real d
    local integer n
    local unit c = Ivo_C[s]
    // Atracción: radio 400 -> 1300, fuerza 4 -> 30 por décima (v27j; antes hasta 40).
    call Cop_Atraer(p, x, y, r, 4. + 0.26 * I2R(k), 80.)
    if ModuloInteger(k, 5) == 0 then
        call Cop_Anillo(x, y, r, 12)
    endif
    if k == 3 then
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\FlameStrike\\FlameStrikeTarget.mdl", x, y))
    elseif k == 6 then
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\Thunderclap\\ThunderClapCaster.mdl", x, y))
    elseif k == 9 then
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Other\\Monsoon\\MonsoonBoltTarget.mdl", x, y))
    elseif k == 12 then
        call DestroyEffect(AddSpecialEffect("war3mapImported\\Great Lightning.mdx", x, y))
    elseif k == 15 then
        if c != null then
            call SetUnitTimeScale(c, 0.4)
            call SetUnitAnimation(c, "spell")
        endif
    elseif k == 20 then
        set Ivo_Sig[s] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'hIv0', x, y, 270.)
        call SetUnitTimeScale(Ivo_Sig[s], 0.4)
        set Ivo_Rect[s] = Rect(x - 900., y - 900., x + 900., y + 900.)
        set Ivo_We[s] = AddWeatherEffect(Ivo_Rect[s], 'LRma')
        call EnableWeatherEffect(Ivo_We[s], true)
        if c != null then
            call SetUnitTimeScale(c, 1.)
            call SetUnitAnimation(c, "spell channel")
        endif
    elseif k == 60 then
        if Ivo_Sig[s] != null then
            call SetUnitTimeScale(Ivo_Sig[s], 0.05)
        endif
        call Ivn_Pieza('hIv2', x, y, 0.7, 30)
    elseif k == 85 then
        call Ivn_Pieza('hIv5', x, y, 0.4, 30)
        if Ivo_Fx[s] != null then
            call DestroyEffect(Ivo_Fx[s])
            set Ivo_Fx[s] = null
        endif
    elseif k == 90 then
        call Ivn_Pieza('hIv6', x, y, 0.6, 15)
    elseif k == 94 then
        call Ivn_Pieza('hIv7', x, y, 0.4, 30)
    elseif k == 97 then
        call Ivn_Pieza('hIv5', x, y, 1., 30)
    endif
    if k >= 20 and k < 59 and ModuloInteger(k - 20, 3) == 0 then
        set n = (k - 20) / 3
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\ReviveHuman\\ReviveHuman.mdl", x + GetRandomReal(-400., 400.), y + GetRandomReal(-400., 400.)))
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Other\\Monsoon\\MonsoonBoltTarget.mdl", x + GetRandomReal(-400., 400.), y + GetRandomReal(-400., 400.)))
        call DestroyEffect(AddSpecialEffect("Objects\\Spawnmodels\\Undead\\UCancelDeath\\UCancelDeath.mdl", x + GetRandomReal(-400., 400.), y + GetRandomReal(-400., 400.)))
        call Ivn_Pieza('hIv1', x + GetRandomReal(-400., 400.), y + GetRandomReal(-400., 400.), 1., 10)
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\NightElf\\Starfall\\StarfallCaster.mdl", x + GetRandomReal(-400., 400.), y + GetRandomReal(-400., 400.)))
        if n == 4 or n == 8 or n == 12 then
            call DestroyEffect(AddSpecialEffect("war3mapImported\\Great Lightning.mdx", x, y))
            call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\Thunderclap\\ThunderClapCaster.mdl", x, y))
            call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Orc\\WarStomp\\WarStompCaster.mdl", x, y))
        endif
    endif
    if k >= 65 and k <= 83 and ModuloInteger(k - 65, 2) == 0 then
        call Ivn_Pieza('hIv3', x + GetRandomReal(-400., 400.), y + GetRandomReal(-400., 400.), 1., 20)
    endif
    // Q y W dentro del área, al 30 % (v27j; antes 60 %).
    if k == 15 or k == 39 or k == 63 or k == 87 then
        set a = GetRandomReal(0., 2. * bj_PI)
        set d = GetRandomReal(0., 0.5) * r
        set Cop_AFac = Ivo_AFac[s]
        call Ivn_QDesde(p, x + d * Cos(a), y + d * Sin(a), r, 0.3)
    elseif k == 27 or k == 51 or k == 75 or k == 99 then
        set a = GetRandomReal(0., 2. * bj_PI)
        set d = GetRandomReal(0., 0.5) * r
        call Ivn_OcasoW(p, x + d * Cos(a), y + d * Sin(a))
    endif
    set c = null
endfunction
function Ivn_OcasoTick takes nothing returns nothing
    local integer s = 0
    local integer k
    loop
        exitwhen s > 7
        if Ivo_On[s] then
            set k = Ivo_K[s] + 1
            set Ivo_K[s] = k
            call Ivn_OcasoPaso(s, k)
            if k >= 100 then
                set Ivo_On[s] = false
                set Ivo_Act = Ivo_Act - 1
                call Ivn_OcasoFin(s)
            endif
        endif
        set s = s + 1
    endloop
    call Cop_Arrancar()
    if Ivo_Act <= 0 then
        set Ivo_Act = 0
        call PauseTimer(Ivo_Reloj)
    endif
endfunction
// R Twilight's Eve (v27j): como v27i (copia que la carga 10 s, atracción, Q y W dentro, estallido a 1300) con el daño de
// Cairne/Tauren y en ranuras: hasta 8 cargas a la vez, también del mismo jugador.
function Ivn_Ocaso takes nothing returns nothing
    local integer p = Cop_Inicio()
    local integer s = 0
    local integer i
    local real x
    local real y
    if p < 0 then
        return
    endif
    loop
        exitwhen s > 7 or not Ivo_On[s]
        set s = s + 1
    endloop
    if s > 7 then
        set Cop_Fac = 1.
        set Cop_AFac = 1.
        return
    endif
    set x = Cop_PX
    set y = Cop_PY
    if not Cop_Dentro(x, y) then
        set x = Cop_HX
        set y = Cop_HY
    endif
    set Ivo_P[s] = p
    set Ivo_X[s] = x
    set Ivo_Y[s] = y
    set Ivo_K[s] = 0
    set Ivo_Fac[s] = Cop_Fac
    set Ivo_AFac[s] = Cop_AFac
    set Ivo_On[s] = true
    set Ivo_Act = Ivo_Act + 1
    set Ivo_C[s] = null
    set i = Cop_Nuevo(p, 8)
    if i >= 0 then
        call Cop_Unidad(i, 'hCpI', Cop_HX, Cop_HY, Atan2(y - Cop_HY, x - Cop_HX))
        call SetUnitAnimation(Cop_U[i], "spell channel")
        set Cop_NT[i] = 334
        set Ivo_C[s] = Cop_U[i]
        set Cop_E[i] = AddSpecialEffectTarget("Abilities\\Weapons\\DragonHawkMissile\\DragonHawkMissile.mdl", Cop_U[i], "right hand")
        if Ivo_Fx[s] != null then
            call DestroyEffect(Ivo_Fx[s])
        endif
        set Ivo_Fx[s] = AddSpecialEffectTarget("Abilities\\Weapons\\DragonHawkMissile\\DragonHawkMissile.mdl", Cop_U[i], "left hand")
    endif
    if Ivo_Reloj == null then
        set Ivo_Reloj = CreateTimer()
    endif
    if Ivo_Act == 1 then
        call TimerStart(Ivo_Reloj, 0.1, true, function Ivn_OcasoTick)
    endif
    set Cop_Fac = 1.
    set Cop_AFac = 1.
    call Cop_Arrancar()
endfunction
'''
src = src[:a] + U(nuevo) + src[b:]
for x in ('function Cop_Punto takes', 'function Tec_FacAb takes', 'function s__RapidPair_fromController takes',
          'function Ivn_EscudoFin takes', 'function Ivn_Saltos takes'):
    assert src.index(x) < src.index('function Ivn_EscudoEn takes'), x

# --- botones, eventos y cuerpo ---
cambia('''        // v27g: Ivan (Q Lightning Avenger, W Boreas, E Energy Shield, R Twilight's Eve).
        call UnitAddAbility(Game_Ctrl[p], 'AIq1')
        call UnitAddAbility(Game_Ctrl[p], 'AIq2')
        call UnitAddAbility(Game_Ctrl[p], 'AIq3')
        call UnitAddAbility(Game_Ctrl[p], 'AIq4')
''', '''        // v27g: Ivan (Q Lightning Avenger, W Boreas, R Twilight's Eve); v27j: el Energy Shield es pasivo, sin botón.
        call UnitAddAbility(Game_Ctrl[p], 'AIq1')
        call UnitAddAbility(Game_Ctrl[p], 'AIq2')
        call UnitAddAbility(Game_Ctrl[p], 'AIq4')
''')
cambia("    call RegisterSpellEffectEvent('AIq1', function Ivn_Vengador)\n",
       "    // v27j: la Q y la W lanzan una copia de Kael.\n    call RegisterSpellEffectEvent('AIq1', function Ivn_QLanzar)\n")
cambia("    call RegisterSpellEffectEvent('AIq2', function Ivn_Boreas)\n", "    call RegisterSpellEffectEvent('AIq2', function Ivn_WLanzar)\n")
cambia("    call RegisterSpellEffectEvent('AIq3', function Ivn_Escudo)\n", "")
cambia('''        call TriggerRegisterUnitEvent(Ive_Tr, Game_Hero[p], EVENT_UNIT_DAMAGED)
        set Ive_Pool[p] = 0.
''', '''        call TriggerRegisterUnitEvent(Ive_Tr, Game_Hero[p], EVENT_UNIT_DAMAGED)
        set Ive_Pool[p] = 0.
        // v27j: escudo pasivo; el primero sale a los 3 s.
        set Ive_Cd[p] = 3.
        call Ivn_PasivaArrancar()
''')
cambia_en('Tec_Aplicar', '''        elseif x == 106 then
            // v27g: Chispa arcana (pasiva de Ivan), sin botón.
            set v = false
''', '''        elseif x == 106 or x == 109 then
            // v27g: Chispa arcana (pasiva de Ivan), sin botón; v27j: también el Energy Shield.
            set v = false
''')
cambia('    set Tec_Tecla[109] = "E"\n    set Tec_Ini[109] = 0\n', '    set Tec_Tecla[109] = ""\n    set Tec_Ini[109] = 1\n')
cambia('    set Cua_Nom[109] = "Energy Shield"\n    set Cua_Des[109] = "Técnica."\n',
       '    set Cua_Nom[109] = "Energy Shield"\n    set Cua_Des[109] = "Pasiva: escudo que se pone solo|ncada cierto tiempo."\n')

# --- panel ---
HAB = {
    105: ("Twilight's Eve (|cffffcc00R|r)", ['Una copia de Ivan la carga 10 s: el', 'punto atrae a los enemigos cada vez',
          'más fuerte y lejos, y la Q y la W saltan', 'dentro. Luego estalla en área doble y', 'frena 3 s.'],
          'Recarga 27 s, sin maná.'),
    107: ('Lightning Avenger (|cffffcc00Q|r)', ['Lanza una copia de Ivan al punto. Al', 'caer suelta un rayo que salta entre',
          'enemigos: 4 en T1 y uno más por tier', '(10 en T7). Cada salto daña al', 'enemigo y a los de su lado.'],
          'Recarga 9,75 s, sin maná.'),
    108: ('Boreas (|cffffcc00W|r)', ['Lanza una copia de Ivan al punto. Al', 'caer suelta 5 novas de hielo, cada una',
          'más grande (más aún con el tier): daña', 'y frena 3 s; la última congela 1 s el', 'centro.'],
          'Recarga 14,62 s, sin maná.'),
    109: ('Energy Shield (pasiva)', ['Un escudo se pone solo y absorbe el', 'daño durante 6 s. Al romperse o al',
          'acabar suelta una onda que daña, empuja', 'y aturde 1 s a los de alrededor.'],
          'Vuelve tras 15 s en T1, 7 s en T7.'),
}
t = '    // v27j: Ivan (Q y W lanzadas, E pasiva, R al nivel de Cairne/Tauren).\n'
for x, (nom, lin, cd) in HAB.items():
    assert len(lin) <= 7 and all(len(l) <= 40 for l in lin), x
    t += f'    set Hab_Nom[{x}] = "{nom}"\n'
    t += ''.join(f'    set Hab_L[{x * 8 + k}] = "{lin[k] if k < len(lin) else ""}"\n' for k in range(7))
    t += f'    set Hab_L[{x * 8 + 7}] = "|cff808080{cd}|r"\n'
f = funcion('Hab_Datos')
assert f.endswith('endfunction\n') and src.count(f) == 1
src = src.replace(f, f[:-len('endfunction\n')] + U(t) + 'endfunction\n')

var = ''
mm = re.search(r'call Reg\("inicio v27i-([a-z0-9-]+)"\)', src)
if mm:
    var = mm.group(1)
    cambia('call Reg("inicio v27i-%s")' % var, 'call Reg("inicio v27j-%s")' % var)
for x, y in (('call PreloadGenEnd("lat\\\\v27i-1.txt")', 'call PreloadGenEnd("lat\\\\v27j-1.txt")'),
             ('"lat\\\\v27i-lan-j"', '"lat\\\\v27j-lan-j"'),
             ('"lat\\\\v27i-registro-j"', '"lat\\\\v27j-registro-j"')):
    assert src.count(x) <= 1, x
    src = src.replace(x, y)
assert 'v27i-' not in re.sub(r'//[^\n]*', '', src), 'quedan nombres v27i'
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v27j: Ivan al nivel de Cairne/Tauren (Q y W lanzadas, escudo pasivo, R multiinstancia)', var and '(registro %s)' % var)
