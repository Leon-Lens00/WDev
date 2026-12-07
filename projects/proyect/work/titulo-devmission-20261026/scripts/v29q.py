#!/usr/bin/env python3
"""v29q (01/12/2026), sobre v29p. Leon: "ahora que propones para lob para que no sea muy simple y sean muy bueno sus
poderes y pasivas" -> propuesta aceptada ("suena interesante, implementa").

Lob gira alrededor del Sangrado y el Frenesí:
- Sangrado (sin carta): las técnicas de Lob ponen marcas (hasta 5 por enemigo, 6 s desde la última); cada marca quita
  45 por segundo por el factor de la técnica. Lista Lsg_* (hasta 160), barrida cada 33 pasos de Ink_Tick.
- Frenesí: cada enemigo que muere sangrando da 1 a Lob (hasta 10), +3 % de daño a Q W E R por punto; con 10 la
  siguiente técnica sale desatada y lo gasta. Zarpazos rojos (hLk1) giran alrededor de Lob, uno por punto.
- Q Embestida en cadena (tipo 25): salta al punto; al llegar salta a otro enemigo que sangre a 600 (hasta 3 saltos;
  desatada 5 y X carmesí 1200 a 400).
- W Aullido de la manada (lobos, tipo 29): frena 3 s y hace sangrar a 700 (300); 2 lobos fantasma cazan 8 s a los que
  sangran (mordisco 250); desatada 4 lobos que estallan al final.
- E Estallido de sangre (tipo 27): anillo de zarpazos y estalla el sangrado a 600 (350 por marca, cura 0,6 % por
  marca hasta 12 %); desatada, salta a los que sangran a 450 de cada estallido.
- R Luna de sangre (tipo 26 + copia de caza 28): 10 s (desatada 14) en 900: luna roja (planeta de Ivan), copia gigante
  que caza 12 presas (16), 4 lobos, zarpazos de la luna y disparos con doble sangrado; final 5800 en el área.
- Pasivas: Desgarro (disparos hacen sangrar; la quinta marca estalla como antes), Eco de garras (rebota a 2 que
  sangran), Manada (lobo 4 s que muerde a los que sangran, hasta 3).
Sólo -prueba: registro lat\\v29q-1.txt (desatadas, estallidos y final de la luna).
Uso: v29q.py ENTRADA_V29P.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')
assert 'v29p' in src and 'v29q' not in src and 'Lob_PasoAbanico' in src and 'Lsg_' not in src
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

# ---------------------------------------------------------------------------------------------------- globales
cambia('integer array Lob_ECapa\n', '''integer array Lob_ECapa
// v29q: Lob, sangrado (lista Lsg) y frenesí (zarpazos en órbita Lob_FreU, Lob_Orb en total).
unit array Lsg_U
integer array Lsg_P
integer array Lsg_C
real array Lsg_T
real array Lsg_F
integer Lsg_N = 0
integer Lsg_K = 0
integer Lsg_Ult = -1
integer array Lob_Fre
integer array Lob_FreC
unit array Lob_FreU
integer Lob_Orb = 0
real Lob_Giro = 0.
real array Lob_LunaFin
integer array Lob_ManN
unit Lob_Ult = null
group Lob_G = null
group Lob_GG = null
group Lob_GE = null
''')

# ---------------------------------------------------------------------------------------------------- sangrado y frenesí
antes_funcion('Lob_PasoEmb', r'''// ------------------------------------------------------------------------ v29q: sangrado y frenesí
// Marcas de sangrado de p sobre u (0 si no tiene o caducaron); deja el índice en Lsg_Ult.
function Lob_Sangra takes integer p, unit u returns integer
    local integer m = 0
    set Lsg_Ult = -1
    loop
        exitwhen m >= Lsg_N
        if Lsg_U[m] == u and Lsg_P[m] == p then
            if Lsg_C[m] <= 0 or TimerGetElapsed(s__RapidPair_clock) >= Lsg_T[m] or GetWidgetLife(u) <= 0.405 then
                return 0
            endif
            set Lsg_Ult = m
            return Lsg_C[m]
        endif
        set m = m + 1
    endloop
    return 0
endfunction

// Suma n marcas (hasta 5) de p a u; duran 6 s desde la última y queman 45 por marca y segundo por el factor f.
function Lob_Sangrar takes integer p, unit u, integer n, real f returns nothing
    local real ahora = TimerGetElapsed(s__RapidPair_clock)
    local integer m = 0
    if n <= 0 or u == null or GetWidgetLife(u) <= 0.405 or IsUnitType(u, UNIT_TYPE_STRUCTURE) then
        return
    endif
    loop
        exitwhen m >= Lsg_N
        if Lsg_U[m] == u and Lsg_P[m] == p then
            if Lsg_C[m] <= 0 or ahora >= Lsg_T[m] then
                set Lsg_C[m] = 0
                set Lsg_F[m] = f
            endif
            set Lsg_C[m] = IMinBJ(5, Lsg_C[m] + n)
            set Lsg_T[m] = ahora + 6.
            set Lsg_F[m] = RMaxBJ(Lsg_F[m], f)
            return
        endif
        set m = m + 1
    endloop
    if Lsg_N >= 160 then
        return
    endif
    set Lsg_U[m] = u
    set Lsg_P[m] = p
    set Lsg_C[m] = IMinBJ(5, n)
    set Lsg_T[m] = ahora + 6.
    set Lsg_F[m] = f
    set Lsg_N = m + 1
endfunction

function Lsg_Quitar takes integer m returns nothing
    set Lsg_N = Lsg_N - 1
    set Lsg_U[m] = Lsg_U[Lsg_N]
    set Lsg_P[m] = Lsg_P[Lsg_N]
    set Lsg_C[m] = Lsg_C[Lsg_N]
    set Lsg_T[m] = Lsg_T[Lsg_N]
    set Lsg_F[m] = Lsg_F[Lsg_N]
    set Lsg_U[Lsg_N] = null
endfunction

// Golpe de área de Lob: d (por fac) a los enemigos a r (por afac) de (x, y) y n marcas de sangrado a cada uno.
function Lob_Golpe takes integer p, real fac, real afac, real x, real y, real r, real d, integer n returns integer
    local unit u
    local integer c = 0
    if Lob_GG == null then
        set Lob_GG = CreateGroup()
    endif
    call GroupClear(Lob_GG)
    call Ink_Tocan(p, x, y, r * afac)
    loop
        set u = FirstOfGroup(Ink_Grupo)
        exitwhen u == null
        call GroupRemoveUnit(Ink_Grupo, u)
        call GroupAddUnit(Lob_GG, u)
    endloop
    loop
        set u = FirstOfGroup(Lob_GG)
        exitwhen u == null
        call GroupRemoveUnit(Lob_GG, u)
        set c = c + 1
        call Ink_Dano(p, u, d * fac)
        call Lob_Sangrar(p, u, n, fac)
    endloop
    return c
endfunction

// El enemigo que sangra (de p) más cercano a (x, y) dentro de r y fuera de g (g puede ser null), en Lob_Ult.
function Lob_PresaSangra takes integer p, real x, real y, real r, group g returns unit
    local unit u
    local real d
    local real m = 999999999.
    set Lob_Ult = null
    call Ink_Tocan(p, x, y, r)
    loop
        set u = FirstOfGroup(Ink_Grupo)
        exitwhen u == null
        call GroupRemoveUnit(Ink_Grupo, u)
        if ( g == null or not IsUnitInGroup(u, g) ) and Lob_Sangra(p, u) > 0 then
            set d = (GetUnitX(u) - x) * (GetUnitX(u) - x) + (GetUnitY(u) - y) * (GetUnitY(u) - y)
            if d < m then
                set m = d
                set Lob_Ult = u
            endif
        endif
    endloop
    return Lob_Ult
endfunction

// Blanco de un lobo fantasma: el más cercano a (x, y) dentro de r, y los que sangran cuentan a la mitad de distancia.
function Lob_Objetivo takes integer p, real x, real y, real r returns unit
    local unit u
    local real d
    local real m = 999999999.
    set Lob_Ult = null
    call Ink_Tocan(p, x, y, r)
    loop
        set u = FirstOfGroup(Ink_Grupo)
        exitwhen u == null
        call GroupRemoveUnit(Ink_Grupo, u)
        set d = (GetUnitX(u) - x) * (GetUnitX(u) - x) + (GetUnitY(u) - y) * (GetUnitY(u) - y)
        if Lob_Sangra(p, u) > 0 then
            set d = d * 0.25
        endif
        if d < m then
            set m = d
            set Lob_Ult = u
        endif
    endloop
    return Lob_Ult
endfunction

// Al lanzar Q W E R: +3 % de daño por punto de Frenesí; con 10 la técnica sale desatada (true) y lo gasta.
function Lob_Desata takes integer p returns boolean
    set Cop_Fac = Cop_Fac * (1. + 0.03 * I2R(Lob_Fre[p]))
    if Lob_Fre[p] < 10 then
        return false
    endif
    set Lob_Fre[p] = 0
    call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\NightElf\\BattleRoar\\RoarCaster.mdl", Game_Hero[p], "origin"))
''' + REG('"lob desatada " + I2S(p)') + r'''    return true
endfunction

// Un enemigo murió: si sangraba, su Lob gana 1 de Frenesí (la marca queda gastada; el barrido la quita).
function Lob_Muerte takes unit d returns nothing
    local real ahora = TimerGetElapsed(s__RapidPair_clock)
    local integer m = 0
    local integer p
    loop
        exitwhen m >= Lsg_N
        if Lsg_U[m] == d and Lsg_C[m] > 0 and ahora < Lsg_T[m] then
            set p = Lsg_P[m]
            set Lsg_C[m] = 0
            set Lsg_T[m] = 0.
            if Lob_Fre[p] < 10 and GetUnitTypeId(Game_Hero[p]) == 'hLob' and UnitAlive(Game_Hero[p]) then
                set Lob_Fre[p] = Lob_Fre[p] + 1
                if Lob_Fre[p] == 10 then
                    call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Other\\HowlOfTerror\\HowlCaster.mdl", Game_Hero[p], "origin"))
                    call Son_3D("Units\\Critters\\Wolf\\Wolf2.wav", GetUnitX(Game_Hero[p]), GetUnitY(Game_Hero[p]), 110, "SpellsEAX", Player(p))
                endif
            endif
        endif
        set m = m + 1
    endloop
endfunction

// Cada paso de Ink_Tick: sangrado cada 33 pasos (~1 s) y zarpazos del Frenesí en órbita.
function Lob_Tick takes nothing returns nothing
    local real ahora = TimerGetElapsed(s__RapidPair_clock)
    local integer m
    local integer p = 0
    local integer j
    local integer n
    local unit h
    local unit u
    local real a
    local real s
    set Lsg_K = Lsg_K + 1
    if Lsg_K >= 33 then
        set Lsg_K = 0
        set m = Lsg_N - 1
        loop
            exitwhen m < 0
            if m < Lsg_N then
                set u = Lsg_U[m]
                if Lsg_C[m] <= 0 or ahora >= Lsg_T[m] or GetUnitTypeId(u) == 0 or GetWidgetLife(u) <= 0.405 then
                    call Lsg_Quitar(m)
                else
                    call DestroyEffect(AddSpecialEffectTarget("Objects\\Spawnmodels\\Human\\HumanBlood\\HumanBloodFootman.mdl", u, "chest"))
                    call Ink_Dano(Lsg_P[m], u, 45. * I2R(Lsg_C[m]) * Lsg_F[m])
                endif
            endif
            set m = m - 1
        endloop
    endif
    set Lob_Giro = Lob_Giro + 0.09
    set Lob_Orb = 0
    loop
        exitwhen p > 7
        set h = Game_Hero[p]
        if Lob_Fre[p] > 0 and ( h == null or not UnitAlive(h) or GetUnitTypeId(h) != 'hLob' ) then
            set Lob_Fre[p] = 0
        endif
        set n = Lob_Fre[p]
        loop
            exitwhen Lob_FreC[p] <= n
            set Lob_FreC[p] = Lob_FreC[p] - 1
            set j = p * 10 + Lob_FreC[p]
            call Fnx_Soltar(Lob_FreU[j], 1)
            set Lob_FreU[j] = null
        endloop
        loop
            exitwhen Lob_FreC[p] >= n
            set j = p * 10 + Lob_FreC[p]
            set Lob_FreU[j] = Ink_Pieza('hLk1', GetUnitX(h), GetUnitY(h), 60., 0., 0.45, 1., 255, 255, 255, 0)
            call SetUnitAnimationByIndex(Lob_FreU[j], 0)
            set Lob_FreC[p] = Lob_FreC[p] + 1
        endloop
        if n > 0 then
            set s = 0.45
            if n >= 10 then
                set s = 0.7
            endif
            set j = 0
            loop
                exitwhen j >= n
                set a = Lob_Giro + 6.2832 * I2R(j) / I2R(n)
                set u = Lob_FreU[p * 10 + j]
                call SetUnitX(u, GetUnitX(h) + 95. * Cos(a))
                call SetUnitY(u, GetUnitY(h) + 95. * Sin(a))
                call SetUnitFacing(u, a * bj_RADTODEG + 90.)
                call SetUnitScale(u, s, s, s)
                // El zarpazo no se repite solo (Stand de 1 s sin bucle): se relanza cada 0,9 s, escalonado.
                if ModuloInteger(Lsg_K + 3 * j, 30) == 0 then
                    call SetUnitAnimationByIndex(u, 0)
                endif
                set j = j + 1
            endloop
        endif
        set Lob_Orb = Lob_Orb + Lob_FreC[p]
        set p = p + 1
    endloop
    set h = null
    set u = null
endfunction
''')

# ---------------------------------------------------------------------------------------------------- Q en cadena
pon('Lob_PasoEmb', r'''function Lob_PasoEmb takes integer i returns boolean
    local real q = I2R(Ink_K[i]) / Ink_D[i]
    local real f = Ink_A[i] * bj_RADTODEG
    local integer p = Ink_P[i]
    local real x
    local real y
    local integer k
    local unit u
    if q <= 1. then
        set x = Ink_X2[i] + (Ink_X[i] - Ink_X2[i]) * q
        set y = Ink_Y2[i] + (Ink_Y[i] - Ink_Y2[i]) * q
        call SetUnitX(Ink_U[i], x)
        call SetUnitY(Ink_U[i], y)
        if ModuloInteger(Ink_K[i], 3) == 0 then
            call Lob_Golpe(p, Ink_Fac[i], Ink_AFac[i], x, y, 150., 250., 1)
            call Lob_Garra(x, y, f, Ink_AFac[i])
        endif
        return false
    endif
    set x = Ink_X[i]
    set y = Ink_Y[i]
    set k = Ink_K[i] - R2I(Ink_D[i])
    if k == 1 then
        call SetUnitAnimationByIndex(Ink_U[i], 4)
        call Lob_Golpe(p, Ink_Fac[i], Ink_AFac[i], x, y, 250., 600., 1)
        call Lob_Garra(x, y, f + 45., 2. * Ink_AFac[i])
        call Lob_Sangre(p, x, y)
        // v29q: salta a otro enemigo que sangre a 600 (Ink_S saltos que quedan; Ink_G los ya elegidos).
        if Ink_S[i] >= 1. and Lob_PresaSangra(p, x, y, 600. * Ink_AFac[i], Ink_G[i]) != null then
            set u = Lob_Ult
            call GroupAddUnit(Ink_G[i], u)
            set Ink_S[i] = Ink_S[i] - 1.
            set Ink_X2[i] = x
            set Ink_Y2[i] = y
            set Ink_X[i] = GetUnitX(u)
            set Ink_Y[i] = GetUnitY(u)
            set Ink_A[i] = Atan2(Ink_Y[i] - y, Ink_X[i] - x)
            set Ink_D[i] = RMaxBJ(4., SquareRoot((Ink_X[i] - x) * (Ink_X[i] - x) + (Ink_Y[i] - y) * (Ink_Y[i] - y)) / 750. * 12.)
            set Ink_K[i] = 0
            call SetUnitFacing(Ink_U[i], Ink_A[i] * bj_RADTODEG)
            call SetUnitAnimationByIndex(Ink_U[i], 7)
            call Son_3D("Units\\Critters\\Wolf\\Wolf" + I2S(GetRandomInt(1, 2)) + ".wav", x, y, 90, "SpellsEAX", Player(p))
            set u = null
            return false
        endif
    endif
    if k == 6 then
        // El último salto cierra con el segundo zarpazo.
        call SetUnitAnimationByIndex(Ink_U[i], 5)
        call Lob_Golpe(p, Ink_Fac[i], Ink_AFac[i], x, y, 250., 600., 1)
        call Lob_Garra(x, y, f + 135., 2. * Ink_AFac[i])
        call Lob_Sangre(p, x, y)
    endif
    if Ink_Fase[i] == 2 and k == 11 then
        // Desatada: X carmesí.
        call Lob_Golpe(p, Ink_Fac[i], Ink_AFac[i], x, y, 400., 1200., 2)
        call Lob_Garra(x, y, f + 45., 3.2 * Ink_AFac[i])
        call Lob_Garra(x, y, f - 45., 3.2 * Ink_AFac[i])
        call DestroyEffect(AddSpecialEffect("Objects\\Spawnmodels\\Human\\HumanLargeDeathExplode\\HumanLargeDeathExplode.mdl", x, y))
        call Lob_Sangre(p, x, y)
    endif
    if k >= 12 + 4 * IMinBJ(1, Ink_Fase[i] / 2) then
        call SetUnitVertexColor(Ink_U[i], 255, 90, 90, 0)
        return true
    endif
    return false
endfunction
''')

# ---------------------------------------------------------------------------------------------------- piezas nuevas
quita('Lob_PasoAbanico', '// Abanico: 8 zarpazos de -50° a +50° avanzan 600 en 0,6 s; cada enemigo recibe 300 una sola vez y queda frenado 2 s.\n')
quita('Lob_PasoEspalda', '// Garras a la espalda: un zarpazo cada 0,06 s alrededor de Lob, de 90° a 270° respecto de la dirección lanzada,\n'
                         '// a 200 (+150 por capa); 300 a 170.\n')

antes_funcion('Lob_Presa', r'''// v29q Estallido de sangre: estalla el sangrado de p en u (350 por marca, por fac) y devuelve las marcas gastadas.
function Lob_Estalla takes integer p, unit u, real fac returns integer
    local integer n = Lob_Sangra(p, u)
    local integer m = Lsg_Ult
    if n <= 0 then
        return 0
    endif
    call DestroyEffect(AddSpecialEffect("Objects\\Spawnmodels\\Human\\HumanLargeDeathExplode\\HumanLargeDeathExplode.mdl", GetUnitX(u), GetUnitY(u)))
    // Primero el daño: si muere, Lob_Muerte aún ve la marca y da Frenesí.
    call Ink_Dano(p, u, 350. * I2R(n) * fac)
    if Lsg_U[m] == u then
        set Lsg_C[m] = 0
        set Lsg_T[m] = 0.
    endif
    return n
endfunction

// v29q Estallido de sangre (tipo 27): 8 zarpazos en anillo a 250 de Lob (300 a 170, sangran) en 8 pasos; en el 10
// estalla el sangrado a 600 y cura 0,6 % por marca (hasta 12 %). Desatada (Fase 1): cada estallido salta a los que
// sangran a 450 de él (una vez).
function Lob_PasoEstallido takes integer i returns boolean
    local integer p = Ink_P[i]
    local unit h = Game_Hero[p]
    local unit u
    local unit v
    local integer k = Ink_K[i]
    local integer n = 0
    local integer c = 0
    local real a
    local real x
    local real y
    if UnitAlive(h) then
        set Ink_X[i] = GetUnitX(h)
        set Ink_Y[i] = GetUnitY(h)
    endif
    if k <= 8 then
        set a = Ink_A[i] + I2R(k) * 0.7854
        set x = Ink_X[i] + 250. * Ink_AFac[i] * Cos(a)
        set y = Ink_Y[i] + 250. * Ink_AFac[i] * Sin(a)
        call Lob_Golpe(p, Ink_Fac[i], Ink_AFac[i], x, y, 170., 300., 1)
        call Lob_Garra(x, y, a * bj_RADTODEG + 90., 1.3 * Ink_AFac[i])
        if ModuloInteger(k, 2) == 0 then
            call Son_3D("Sound\\Units\\Combat\\MetalHeavySliceFlesh" + I2S(GetRandomInt(1, 3)) + ".wav", x, y, 80, "SpellsEAX", Player(p))
        endif
        set h = null
        return false
    endif
    if k == 10 then
        if Lob_G == null then
            set Lob_G = CreateGroup()
            set Lob_GE = CreateGroup()
        endif
        call GroupClear(Lob_G)
        call GroupClear(Lob_GE)
        call Ink_Tocan(p, Ink_X[i], Ink_Y[i], 600. * Ink_AFac[i])
        loop
            set u = FirstOfGroup(Ink_Grupo)
            exitwhen u == null
            call GroupRemoveUnit(Ink_Grupo, u)
            call GroupAddUnit(Lob_G, u)
        endloop
        loop
            set u = FirstOfGroup(Lob_G)
            exitwhen u == null
            call GroupRemoveUnit(Lob_G, u)
            set c = Lob_Estalla(p, u, Ink_Fac[i])
            if c > 0 then
                set n = n + c
                call GroupAddUnit(Lob_GE, u)
            endif
        endloop
        if Ink_Fase[i] == 1 then
            // Desatada: los que sangran cerca de cada estallido también estallan (como mucho 24 en total).
            call GroupAddGroup(Lob_GE, Lob_G)
            set c = 0
            loop
                set u = FirstOfGroup(Lob_G)
                exitwhen u == null or c >= 24
                call GroupRemoveUnit(Lob_G, u)
                call Ink_Tocan(p, GetUnitX(u), GetUnitY(u), 450. * Ink_AFac[i])
                loop
                    set v = FirstOfGroup(Ink_Grupo)
                    exitwhen v == null
                    call GroupRemoveUnit(Ink_Grupo, v)
                    if not IsUnitInGroup(v, Lob_GE) then
                        set k = Lob_Estalla(p, v, Ink_Fac[i])
                        if k > 0 then
                            set n = n + k
                            set c = c + 1
                            call GroupAddUnit(Lob_GE, v)
                        endif
                    endif
                endloop
            endloop
            call GroupClear(Lob_G)
            set k = 10
        endif
        call GroupClear(Lob_GE)
        call Lob_Garra(Ink_X[i], Ink_Y[i], Ink_A[i] * bj_RADTODEG + 45., 2.6 * Ink_AFac[i])
        call Lob_Sangre(p, Ink_X[i], Ink_Y[i])
        if n > 0 and UnitAlive(h) then
            call SetWidgetLife(h, GetWidgetLife(h) + RMinBJ(0.12, 0.006 * I2R(n)) * GetUnitState(h, UNIT_STATE_MAX_LIFE))
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\VampiricAura\\VampiricAuraTarget.mdl", h, "origin"))
        endif
''' + REG('"lob estallido marcas " + I2S(n)') + r'''    endif
    set h = null
    set u = null
    set v = null
    return k >= 12
endfunction

// v29q lobo fantasma (tipo 29): caza Ink_D pasos a los que sangran a 900 (mordisco 250 a 110 cada 0,6 s, suma
// sangrado); vuelve con Lob si se aleja más de 1400. Fase 0 W/R, 1 W desatada (estalla al final), 2 Manada.
function Lob_PasoLobo takes integer i returns boolean
    local integer p = Ink_P[i]
    local unit h = Game_Hero[p]
    local unit w = Ink_U[i]
    local real x = GetUnitX(w)
    local real y = GetUnitY(w)
    local real d
    local real a
    if Ink_K[i] >= R2I(Ink_D[i]) or not UnitAlive(h) then
        if Ink_Fase[i] == 1 then
            call Lob_Golpe(p, Ink_Fac[i], Ink_AFac[i], x, y, 300., 600., 2)
            call Lob_Garra(x, y, 45., 1.8 * Ink_AFac[i])
            call Lob_Garra(x, y, 135., 1.8 * Ink_AFac[i])
            call Lob_Sangre(p, x, y)
        elseif Ink_Fase[i] == 2 then
            set Lob_ManN[p] = IMaxBJ(0, Lob_ManN[p] - 1)
        endif
        call SetUnitVertexColor(w, 255, 60, 60, 0)
        set h = null
        set w = null
        return true
    endif
    if ModuloInteger(Ink_K[i], 8) == 1 then
        if Lob_Objetivo(p, x, y, 900.) == null or ( GetUnitX(h) - x ) * ( GetUnitX(h) - x ) + ( GetUnitY(h) - y ) * ( GetUnitY(h) - y ) > 1960000. then
            set Ink_X2[i] = GetUnitX(h) + 120. * Cos(I2R(i))
            set Ink_Y2[i] = GetUnitY(h) + 120. * Sin(I2R(i))
            set Ink_X[i] = 0.
        else
            set Ink_X2[i] = GetUnitX(Lob_Ult)
            set Ink_Y2[i] = GetUnitY(Lob_Ult)
            set Ink_X[i] = 1.
        endif
    endif
    set d = SquareRoot((Ink_X2[i] - x) * (Ink_X2[i] - x) + (Ink_Y2[i] - y) * (Ink_Y2[i] - y))
    set a = Atan2(Ink_Y2[i] - y, Ink_X2[i] - x)
    if Ink_X[i] > 0.5 and d <= 110. then
        if I2R(Ink_K[i]) >= Ink_S[i] then
            set Ink_S[i] = I2R(Ink_K[i] + 20)
            call SetUnitFacing(w, a * bj_RADTODEG)
            call SetUnitAnimationByIndex(w, 4 + GetRandomInt(0, 1))
            set Ink_Y[i] = 1.
            call Lob_Golpe(p, Ink_Fac[i], Ink_AFac[i], Ink_X2[i], Ink_Y2[i], 110., 250., 1)
            call Son_3D("Sound\\Units\\Combat\\MetalHeavySliceFlesh" + I2S(GetRandomInt(1, 3)) + ".wav", x, y, 70, "SpellsEAX", Player(p))
        endif
    elseif d > 70. then
        call SetUnitX(w, x + RMinBJ(d, 21.) * Cos(a))
        call SetUnitY(w, y + RMinBJ(d, 21.) * Sin(a))
        call SetUnitFacing(w, a * bj_RADTODEG)
        if Ink_Y[i] > 0.5 then
            set Ink_Y[i] = 0.
            call SetUnitAnimationByIndex(w, 7)
        endif
    endif
    set h = null
    set w = null
    return false
endfunction

// v29q Luna de sangre (tipo 26): Ink_D pasos sobre (Ink_X2, Ink_Y2); la luna (planeta de Ivan en rojo) crece en 1 s,
// cae un zarpazo de la luna cada 1,5 s en el área (300 a 250) y al final zarpazo enorme con el daño de la R
// (Tec_Base[51] a 900); la luna se apaga en 0,6 s.
function Lob_PasoLuna takes integer i returns boolean
    local integer p = Ink_P[i]
    local integer k = Ink_K[i]
    local integer d = R2I(Ink_D[i])
    local real r = 900. * Ink_AFac[i]
    local real cx = Ink_X2[i]
    local real cy = Ink_Y2[i]
    local real a
    local real e
    local real x
    local real y
    if k <= 30 and Ink_U[i] != null then
        set e = 2.2 * I2R(k) / 30.
        call SetUnitScale(Ink_U[i], e, e, e)
    endif
    if k < d and ModuloInteger(k, 50) == 25 then
        set a = GetRandomReal(0., 6.2832)
        set e = GetRandomReal(0., 0.85) * r
        set x = cx + e * Cos(a)
        set y = cy + e * Sin(a)
        call Lob_Golpe(p, Ink_Fac[i], Ink_AFac[i], x, y, 250., 300., 1)
        call Lob_Garra(x, y, GetRandomReal(0., 360.), 2.2 * Ink_AFac[i])
    endif
    if k == d then
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Other\\HowlOfTerror\\HowlCaster.mdl", cx, cy))
        call Son_3D("Units\\Critters\\Wolf\\Wolf2.wav", cx, cy, 127, "SpellsEAX", Player(p))
        call Lob_Golpe(p, Ink_Fac[i], 1., cx, cy, r, Tec_Base[51], 3)
        call Lob_Garra(cx, cy, 45., 4. * Ink_AFac[i])
        call Lob_Garra(cx, cy, 135., 4. * Ink_AFac[i])
        call Lob_Garra(cx, cy, 90., 4.6 * Ink_AFac[i])
        call DestroyEffect(AddSpecialEffect("Objects\\Spawnmodels\\Human\\HumanLargeDeathExplode\\HumanLargeDeathExplode.mdl", cx, cy))
        call Lob_Sangre(p, cx, cy)
''' + REG('"lob luna final " + I2S(p)') + r'''    endif
    if k > d and Ink_U[i] != null then
        call SetUnitVertexColor(Ink_U[i], 255, 40, 40, IMaxBJ(0, 255 - 13 * (k - d)))
    endif
    return k >= d + 20
endfunction
''')

# Cacería: hasta Ink_A presas (antes 8) y los golpes hacen sangrar 2.
cambia_en('Lob_PasoCaza', '''            call Cop_Opc()
            call Ink_Area(i, x, y, 250., 700.)
            if Ink_Fase[i] < 0 then
                // Jefe: el doble de zarpazos.
                call Cop_Opc()
                call Ink_Area(i, x, y, 250., 700.)
''', '''            call Lob_Golpe(Ink_P[i], Ink_Fac[i], Ink_AFac[i], x, y, 250., 700., 2)
            if Ink_Fase[i] < 0 then
                // Jefe: el doble de zarpazos.
                call Lob_Golpe(Ink_P[i], Ink_Fac[i], Ink_AFac[i], x, y, 250., 700., 2)
''')
cambia_en('Lob_PasoCaza', 'if IAbsBJ(Ink_Fase[i]) >= 8 or ', 'if IAbsBJ(Ink_Fase[i]) >= R2I(Ink_A[i]) or ')
cambia('// Cacería: ciclos de 0,6 s. Elige la presa más cercana a 900 de la copia, salta en 0,18 s y deja una cruz de 4\n'
       '// zarpazos (700 a 250; a los jefes otro golpe igual). Tras 8 presas o sin presa, vuelve a Lob en 0,24 s.\n',
       '// Cacería: ciclos de 0,6 s. Elige la presa más cercana a 900 de la copia, salta en 0,18 s y deja una cruz de 4\n'
       '// zarpazos (700 a 250; a los jefes otro golpe igual). Tras Ink_A presas (v29q: 12 o 16 en la Luna de sangre;\n'
       '// antes 8) o sin presa, vuelve a Lob en 0,24 s. v29q: los zarpazos ponen 2 marcas de sangrado.\n')

pon('Lob_Paso', '''function Lob_Paso takes integer i returns boolean
    local integer t = Ink_T[i]
    // v29q: 25 Embestida en cadena, 26 Luna de sangre, 27 Estallido de sangre, 28 copia de caza, 29 lobo fantasma.
    if t == 25 then
        return Lob_PasoEmb(i)
    elseif t == 26 then
        return Lob_PasoLuna(i)
    elseif t == 27 then
        return Lob_PasoEstallido(i)
    elseif t == 29 then
        return Lob_PasoLobo(i)
    endif
    return Lob_PasoCaza(i)
endfunction
''')

# ---------------------------------------------------------------------------------------------------- botones
pon('Lob_Carga', '''function Lob_Carga takes integer p, real hx, real hy, real x, real y, integer f returns integer
    local real d = SquareRoot((x - hx) * (x - hx) + (y - hy) * (y - hy))
    local integer i = Ink_Nueva(25, p, x, y)
    if i < 0 then
        return -1
    endif
    set Ink_X2[i] = hx
    set Ink_Y2[i] = hy
    set Ink_A[i] = Atan2(y - hy, x - hx)
    set Ink_D[i] = RMaxBJ(4., d / 750. * 12.)
    set Ink_Fase[i] = f
    set Ink_U[i] = Ink_Pieza('hLk2', hx, hy, 0., Ink_A[i] * bj_RADTODEG, 1., 1.5, 255, 90, 90, 0)
    call SetUnitVertexColor(Ink_U[i], 255, 90, 90, 170)
    call SetUnitAnimationByIndex(Ink_U[i], 7)
    call Son_3D("Units\\\\Critters\\\\Wolf\\\\Wolf" + I2S(GetRandomInt(1, 2)) + ".wav", hx, hy, 100, "SpellsEAX", Player(p))
    return i
endfunction
'''.replace('\\\\\\\\', '\\\\'))
cambia('// Copia de Lob que corre de (hx, hy) a (x, y): Embestida (f 0) o Manada (f 1).\n',
       '// Copia de Lob que corre de (hx, hy) a (x, y): Embestida (f 0; v29q: 2 desatada; devuelve la pieza).\n')

antes_funcion('Lob_BotQ', r'''// v29q: lobo fantasma de p en (x, y) que caza s segundos (Fase f: 0 W/R, 1 estalla al final, 2 Manada).
function Lob_Lobo takes integer p, real x, real y, real s, integer f returns integer
    local integer i = Ink_Nueva(29, p, x, y)
    if i < 0 then
        return -1
    endif
    set Ink_D[i] = s / 0.03
    set Ink_Fase[i] = f
    set Ink_S[i] = 0.
    set Ink_X[i] = 0.
    set Ink_Y[i] = 0.
    set Ink_X2[i] = x
    set Ink_Y2[i] = y
    set Ink_U[i] = Ink_Pieza('hLk2', x, y, 0., GetRandomReal(0., 360.), 0.8, 1.3, 255, 60, 60, 0)
    call SetUnitVertexColor(Ink_U[i], 255, 60, 60, 150)
    call SetUnitAnimationByIndex(Ink_U[i], 7)
    return i
endfunction

// v29q: copia gigante (escala s) que caza hasta n presas desde (hx, hy), la primera cerca de (px, py).
function Lob_Caza takes integer p, real hx, real hy, real px, real py, real s, integer n returns nothing
    local integer i = Ink_Nueva(28, p, px, py)
    if i < 0 then
        return
    endif
    set Ink_X2[i] = hx
    set Ink_Y2[i] = hy
    set Ink_A[i] = I2R(n)
    set Ink_G[i] = CreateGroup()
    set Ink_U[i] = Ink_Pieza('hLk2', hx, hy, 0., Atan2(py - hy, px - hx) * bj_RADTODEG, s, 1.5, 255, 90, 90, 0)
    call SetUnitVertexColor(Ink_U[i], 255, 90, 90, 190)
    call SetUnitAnimationByIndex(Ink_U[i], 7)
    if Lob_Presa(i, px, py, 900. * Ink_AFac[i]) == null then
        call Lob_Presa(i, hx, hy, 900. * Ink_AFac[i])
    endif
    if Sld_Ult == null then
        set Ink_S[i] = 1.
    else
        call GroupAddUnit(Ink_G[i], Sld_Ult)
        set Ink_X[i] = GetUnitX(Sld_Ult)
        set Ink_Y[i] = GetUnitY(Sld_Ult)
        set Ink_Fase[i] = 1
        if Sld_Ult == DevJefe or Sld_Ult == DevJefeB then
            set Ink_Fase[i] = -1
        endif
        call SetUnitFacing(Ink_U[i], Atan2(Ink_Y[i] - hy, Ink_X[i] - hx) * bj_RADTODEG)
    endif
endfunction
''')

pon('Lob_BotQ', '''function Lob_BotQ takes nothing returns nothing
    local integer p = Cop_Inicio()
    local boolean x
    local integer i
    if p < 0 then
        return
    endif
    set x = Lob_Desata(p)
    call Cop_Punto(150., 750.)
    // v29q: Embestida en cadena, 2 saltos más (desatada 4 y X carmesí).
    if x then
        set i = Lob_Carga(p, Cop_HX, Cop_HY, Cop_PX, Cop_PY, 2)
    else
        set i = Lob_Carga(p, Cop_HX, Cop_HY, Cop_PX, Cop_PY, 0)
    endif
    if i >= 0 then
        set Ink_G[i] = CreateGroup()
        set Ink_S[i] = 2.
        if x then
            set Ink_S[i] = 4.
        endif
    endif
    call Ink_Arrancar()
endfunction
''')

pon('Lob_BotW', '''function Lob_BotW takes nothing returns nothing
    local integer p = Cop_Inicio()
    local boolean x
    local integer n = 2
    local integer j = 0
    local real a
    local real f
    local real af
    if p < 0 then
        return
    endif
    // v29q Aullido de la manada: frena 3 s y hace sangrar a 700 (300); 2 lobos fantasma (desatada 4, que estallan).
    set x = Lob_Desata(p)
    set f = Cop_Fac
    set af = Cop_AFac
    call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Other\\\\HowlOfTerror\\\\HowlCaster.mdl", Cop_HX, Cop_HY))
    call Son_3D("Units\\\\Critters\\\\Wolf\\\\Wolf1.wav", Cop_HX, Cop_HY, 120, "SpellsEAX", Player(p))
    call Lob_Golpe(p, f, af, Cop_HX, Cop_HY, 700., 300., 1)
    call Cop_FrenarArea(p, Cop_HX, Cop_HY, 700. * af, 3.)
    // Una muerte en el golpe reinicia Cop_Fac (Ink_Arrancar): los lobos llevan el de la técnica.
    set Cop_Fac = f
    set Cop_AFac = af
    if x then
        set n = 4
    endif
    loop
        exitwhen j >= n
        set a = Cop_LA + 6.2832 * I2R(j) / I2R(n)
        if x then
            call Lob_Lobo(p, Cop_HX + 90. * Cos(a), Cop_HY + 90. * Sin(a), 8., 1)
        else
            call Lob_Lobo(p, Cop_HX + 90. * Cos(a), Cop_HY + 90. * Sin(a), 8., 0)
        endif
        set j = j + 1
    endloop
    call Ink_Arrancar()
endfunction
'''.replace('\\\\\\\\', '\\\\'))

pon('Lob_BotE', '''function Lob_BotE takes nothing returns nothing
    local integer p = Cop_Inicio()
    local boolean x
    local integer i
    if p < 0 then
        return
    endif
    // v29q Estallido de sangre (antes Garras a la espalda).
    set x = Lob_Desata(p)
    set i = Ink_Nueva(27, p, Cop_HX, Cop_HY)
    if i >= 0 then
        set Ink_A[i] = Cop_LA
        if x then
            set Ink_Fase[i] = 1
        endif
    endif
    call Ink_Arrancar()
endfunction
''')

pon('Lob_BotR', '''function Lob_BotR takes nothing returns nothing
    local integer p = Cop_Inicio()
    local boolean x
    local integer i
    local integer j = 0
    local real s = 10.
    local real a
    if p < 0 then
        return
    endif
    // v29q Luna de sangre: 10 s (desatada 14) en 900 alrededor del punto.
    set x = Lob_Desata(p)
    if x then
        set s = 14.
    endif
    call Cop_Punto(150., 1200.)
    set i = Ink_Nueva(26, p, Cop_PX, Cop_PY)
    if i >= 0 then
        set Ink_D[i] = s / 0.03
        set Ink_U[i] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'hIv4', Cop_PX, Cop_PY, 270.)
        call SetUnitX(Ink_U[i], Cop_PX)
        call SetUnitY(Ink_U[i], Cop_PY)
        if UnitAddAbility(Ink_U[i], 'Amrf') then
            call UnitRemoveAbility(Ink_U[i], 'Amrf')
        endif
        call SetUnitFlyHeight(Ink_U[i], 750., 0.)
        call SetUnitScale(Ink_U[i], 0.01, 0.01, 0.01)
        call SetUnitVertexColor(Ink_U[i], 255, 40, 40, 255)
    endif
    set Lob_LunaFin[p] = TimerGetElapsed(s__RapidPair_clock) + s
    call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Other\\\\HowlOfTerror\\\\HowlCaster.mdl", Cop_HX, Cop_HY))
    call Son_3D("Units\\\\Critters\\\\Wolf\\\\Wolf2.wav", Cop_HX, Cop_HY, 120, "SpellsEAX", Player(p))
    if x then
        call Lob_Caza(p, Cop_HX, Cop_HY, Cop_PX, Cop_PY, 2.1, 16)
    else
        call Lob_Caza(p, Cop_HX, Cop_HY, Cop_PX, Cop_PY, 1.6, 12)
    endif
    loop
        exitwhen j >= 4
        set a = 1.5708 * I2R(j)
        call Lob_Lobo(p, Cop_HX + 100. * Cos(a), Cop_HY + 100. * Sin(a), s, 0)
        set j = j + 1
    endloop
    call Ink_Arrancar()
endfunction
'''.replace('\\\\\\\\', '\\\\'))

pon('Lob_Pasivas', '''function Lob_Pasivas takes integer p, unit b returns nothing
    local real ahora = TimerGetElapsed(s__RapidPair_clock)
    local unit h = Game_Hero[p]
    local real c = RMaxBJ(0.04, RMinBJ(0.25, 0.25 * Arm_Int[Arm_W(p)]))
    local real x = GetUnitX(b)
    local real y = GetUnitY(b)
    local real a = Atan2(y - GetUnitY(h), x - GetUnitX(h))
    local boolean sangra = Lob_Sangra(p, b) > 0
    local unit u
    local integer j = 0
    local real f
    local real af
    // v29q: en la Luna de sangre todo disparo pone 2 marcas; con Desgarro, 1.
    if ahora < Lob_LunaFin[p] then
        if Tec_Niv[p * 200 + 52] > 0 then
            call Lob_Sangrar(p, b, 2, Tec_FacAb(p, 'ALqD'))
        else
            call Lob_Sangrar(p, b, 2, Tec_FacAb(p, 'ALq4'))
        endif
    elseif Tec_Niv[p * 200 + 52] > 0 then
        call Lob_Sangrar(p, b, 1, Tec_FacAb(p, 'ALqD'))
    endif
    // Desgarro: a la quinta marca de disparo, zarpazo grande (600 a 250) y cura el 3 % de la vida máxima por el factor.
    if Tec_Niv[p * 200 + 52] > 0 and Lyx_Marca(p, b, 0) >= 5 then
        set Mrk_N[Mrk_Ult] = 0
        set f = Tec_FacAb(p, 'ALqD')
        set af = Cop_AFac
        call Lob_Golpe(p, f, af, x, y, 250., 600., 1)
        call Lob_Garra(x, y, a * bj_RADTODEG + 45., 2.2 * af)
        call Lob_Sangre(p, x, y)
        call SetWidgetLife(h, GetWidgetLife(h) + RMaxBJ(0.01, 0.03 * f) * GetUnitState(h, UNIT_STATE_MAX_LIFE))
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\\\Spells\\\\Undead\\\\VampiricAura\\\\VampiricAuraTarget.mdl", h, "origin"))
    endif
    // Eco de garras: zarpazo detrás del blanco (300 a 200), como mucho cada 1 s; v29q: si el blanco sangra, rebota a
    // 2 enemigos más que sangren a 500 (300 a 150).
    if Tec_Niv[p * 200 + 53] > 0 and ahora >= Lob_EcoCd[p] and GetRandomReal(0., 1.) < c then
        set Lob_EcoCd[p] = ahora + 1.
        set f = Tec_FacAb(p, 'ALqE')
        set af = Cop_AFac
        set x = x + 100. * Cos(a)
        set y = y + 100. * Sin(a)
        call Lob_Golpe(p, f, af, x, y, 200., 300., 1)
        call Lob_Garra(x, y, a * bj_RADTODEG + 90., 1.4 * af)
        call Lob_Sangre(p, x, y)
        set x = GetUnitX(b)
        set y = GetUnitY(b)
        if sangra then
            if Lob_GE == null then
                set Lob_G = CreateGroup()
                set Lob_GE = CreateGroup()
            endif
            call GroupClear(Lob_GE)
            call GroupAddUnit(Lob_GE, b)
            loop
                exitwhen j >= 2 or Lob_PresaSangra(p, x, y, 500., Lob_GE) == null
                set u = Lob_Ult
                call GroupAddUnit(Lob_GE, u)
                set x = GetUnitX(u)
                set y = GetUnitY(u)
                call Lob_Golpe(p, f, af, x, y, 150., 300., 1)
                call Lob_Garra(x, y, GetRandomReal(0., 360.), 1.2 * af)
                set j = j + 1
            endloop
            call GroupClear(Lob_GE)
            set x = GetUnitX(b)
            set y = GetUnitY(b)
        endif
    endif
    // Manada (v29q): lobo fantasma que caza 4 s a los que sangran, hasta 3 a la vez, como mucho cada 5 s.
    if Tec_Niv[p * 200 + 54] > 0 and ahora >= Lob_ManCd[p] and Lob_ManN[p] < 3 and GetRandomReal(0., 1.) < c / 2.5 then
        set Lob_ManCd[p] = ahora + 5.
        set Cop_Fac = Tec_FacAb(p, 'ALqM')
        if Lob_Lobo(p, GetUnitX(h), GetUnitY(h), 4., 2) >= 0 then
            set Lob_ManN[p] = Lob_ManN[p] + 1
        endif
    endif
    set h = null
    set u = null
    call Ink_Arrancar()
endfunction
'''.replace('\\\\\\\\', '\\\\'))

# ---------------------------------------------------------------------------------------------------- reloj y muerte
cambia_en('Ink_Tick', '''    if Shi_Orb > 0 or Shi_MalN > 0 then
        call Shi_AlmaTick()
    endif
''', '''    if Shi_Orb > 0 or Shi_MalN > 0 then
        call Shi_AlmaTick()
    endif
    // v29q: sangrado y frenesí de Lob.
    if Lsg_N > 0 or Lob_Orb > 0 then
        call Lob_Tick()
    endif
''')
cambia_en('Ink_Tick', 'and Frz_N == 0 and Shi_Orb == 0 then\n', 'and Frz_N == 0 and Shi_Orb == 0 and Lsg_N == 0 and Lob_Orb == 0 then\n')
cambia_en('Ink_Arrancar', 'if not Ink_On and ( Ink_N > 0 or Frz_N > 0 or Shi_Orb > 0 ) then\n',
          'if not Ink_On and ( Ink_N > 0 or Frz_N > 0 or Shi_Orb > 0 or Lsg_N > 0 or Lob_Orb > 0 ) then\n')
cambia_en('Oro_Muerte', '''            call Shi_Muerte(k, GetTriggerUnit())
''', '''            call Shi_Muerte(k, GetTriggerUnit())
            // v29q: frenesí de Lob por los que mueren sangrando.
            if Lsg_N > 0 then
                call Lob_Muerte(GetTriggerUnit())
            endif
''')
cambia('        // v29e: Lob (Q Embestida, W Abanico de garras, E Garras a la espalda, R Cacería).\n',
       '        // v29e: Lob (v29q: Q Embestida en cadena, W Aullido de la manada, E Estallido de sangre, R Luna de sangre).\n')

# ---------------------------------------------------------------------------------------------------- textos
NOM = {48: ('Embestida', 'Embestida en cadena', 'Q'), 49: ('Abanico de garras', 'Aullido de la manada', 'W'),
       50: ('Garras a la espalda', 'Estallido de sangre', 'E'), 51: ('Cacería', 'Luna de sangre', 'R')}
for x, (viejo, nuevo, t) in NOM.items():
    cambia(f'    set Cua_Nom[{x}] = "{viejo}"\n', f'    set Cua_Nom[{x}] = "{nuevo}"\n')
    cambia(f'    set Hab_Nom[{x}] = "{viejo} (|cffffcc00{t}|r)"\n', f'    set Hab_Nom[{x}] = "{nuevo} (|cffffcc00{t}|r)"\n')
    cambia(f'    set Cua_Des[{x}] = "Técnica."\n', f'    set Cua_Des[{x}] = "Sangrado; cada muerte que sangra|nda Frenesí (10: desatada)."\n')
cambia('    set Cua_Des[52] = "Pasiva: a la quinta marca, zarpazo|ngrande que te cura."\n',
       '    set Cua_Des[52] = "Pasiva: tus disparos sangran;|nquinta marca: zarpazo que cura."\n')
cambia('    set Cua_Des[53] = "Pasiva: a veces un zarpazo|ndetrás del blanco."\n',
       '    set Cua_Des[53] = "Pasiva: zarpazo tras el blanco;|nrebota si sangra."\n')
cambia('    set Cua_Des[54] = "Pasiva: a veces carga un lobo|nfantasma."\n',
       '    set Cua_Des[54] = "Pasiva: lobo fantasma que caza|n4 s a los que sangran."\n')

R = '|cffff4040'
HAB = {
    48: ['Lob embiste hasta 750 con zarpazos', 'que hacen sangrar (250 a 150); al', 'llegar, 600 a 250 y salta a otro que',
         'sangre a 600 (hasta 3 saltos). El', 'último cierra con zarpazo doble.', R + 'Desatada: 5 saltos y X carmesí|r',
         R + '(1200 a 400).|r'],
    49: ['Aullido que frena 3 s y hace sangrar', 'a 700 (300). Salen 2 lobos fantasma', 'que cazan 8 s a los que sangran:',
         'mordisco 250 que suma sangrado.', '', R + 'Desatada: 4 lobos que al final|r', R + 'estallan (600 a 300).|r'],
    50: ['Anillo de zarpazos (300) y estalla', 'el sangrado a 600: 350 por marca.', 'Te cura un 0,6 % de vida por marca',
         '(hasta 12 %).', '', R + 'Desatada: el estallido salta a los|r', R + 'que sangran a 450.|r'],
    51: ['Luna de sangre 10 s en 900: copia', 'gigante que caza 12 presas (700 a', '250), 4 lobos fantasma y disparos con',
         'doble sangrado. Al final, zarpazo', 'enorme: 5800 en el área.', R + 'Desatada: 14 s y 16 presas.|r', ''],
    52: ['Tus disparos hacen sangrar: hasta 5', 'marcas, 45 por marca y segundo,', 'durante 6 s. A la quinta marca de',
         'disparo, zarpazo grande (600 a 250)', 'que te cura un 3 % de tu vida máxima.', '', ''],
    53: ['Al acertar con el arma, a veces sale un', 'zarpazo detrás del blanco: 300 a 200.', 'Si el blanco sangra, rebota a 2',
         'enemigos más que sangren (300 a 150).', '', '', ''],
    54: ['Al acertar con el arma, a veces un lobo', 'fantasma rojo caza 4 s a los que', 'sangran: mordisco 250 que suma',
         'sangrado. Hasta 3 lobos a la vez.', '', '', ''],
}
for x, lineas in HAB.items():
    assert len(lineas) == 7
    for l, t in enumerate(lineas):
        visible = re.sub(r'\|c[0-9a-f]{8}|\|r', '', t)
        assert len(visible) <= 39, (x, t)
        n = x * 8 + l
        m = re.findall(r'^    set Hab_L\[' + str(n) + r'\] = "[^"\n]*"\n', src, re.M)
        assert len(m) == 1, n
        src = src.replace(m[0], U(f'    set Hab_L[{n}] = "{t}"\n'))
cambia('    set Hab_L[439] = "|cff808080Como mucho uno cada 6 s.|r"\n', '    set Hab_L[439] = "|cff808080Como mucho uno cada 5 s.|r"\n')

assert 'Lob_PasoAbanico' not in src and 'Lob_PasoEspalda' not in src

if PRUEBA:
    cambia('call PreloadGenEnd("lat\\\\v29p-1.txt")', 'call PreloadGenEnd("lat\\\\v29q-1.txt")')
    cambia('call Reg("inicio v29p-prueba")', 'call Reg("inicio v29q-prueba")')

src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v29q listo', 'prueba' if PRUEBA else 'normal')
