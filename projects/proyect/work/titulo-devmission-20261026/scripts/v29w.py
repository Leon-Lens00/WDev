#!/usr/bin/env python3
"""v29w (01/12/2026): Tauren con Fisuras y Terremoto ancestral, Cairne con Carga ancestral y Estampida de 10 s, sobre v29v.

Uso: v29w.py ENTRADA.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')
assert 'v29v' in src and 'v29w' not in src and 'Cop_Bombardeo' in src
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

FIS0 = 'Doodads\\\\Barrens\\\\Rocks\\\\BarrensFissure\\\\BarrensFissure0.mdl'
FIS1 = 'Doodads\\\\Barrens\\\\Rocks\\\\BarrensFissure\\\\BarrensFissure1.mdl'
ROCA = 'Abilities\\\\Weapons\\\\AncientProtectorMissile\\\\AncientProtectorMissile.mdl'
POLVO = 'Objects\\\\Spawnmodels\\\\Undead\\\\ImpaleTargetDust\\\\ImpaleTargetDust.mdl'
PISO = 'Abilities\\\\Spells\\\\Orc\\\\WarStomp\\\\WarStompCaster.mdl'
TRUENO = 'Abilities\\\\Spells\\\\Human\\\\Thunderclap\\\\ThunderClapCaster.mdl'
CHISPA = 'Abilities\\\\Weapons\\\\Bolt\\\\BoltImpact.mdl'
ONDA = 'Abilities\\\\Spells\\\\Orc\\\\Shockwave\\\\ShockwaveMissile.mdl'

# ---------------------------------------------------------------- globales
cambia('integer Ray_N = 0\n', '''integer Ray_N = 0
// v29w: enemigos por el aire (Tauren), piezas de fisura que caducan, cuántas fisuras hay, cargas de Cairne, cadena de
// rayos y terremotos activos (ruido de cámara).
unit array Kup_U
integer array Kup_K
integer Kup_N = 0
unit array Fsv_U
effect array Fsv_E
integer array Fsv_K
integer Fsv_N = 0
integer Fis_Cuenta = 0
unit array Car_U
integer array Car_C
real array Car_T
integer Car_N = 0
group Cad_G = null
group Cad_H = null
integer Eq_N = 0
real Cop_oAire = 0.
''')
cambia_en('Cop_Opc', '    set Cop_oTirar = false\n', '    set Cop_oTirar = false\n    set Cop_oAire = 0.\n')

# ---------------------------------------------------------------- ayudas antes de Cop_EstadosTick (las usa Cop_Area)
antes_funcion('Cop_EstadosTick', r'''// v29w: rayo (lista Ray_*) entre dos puntos, alturas sobre el suelo.
function Cop_RayoXY takes string k, real x1, real y1, real z1, real x2, real y2, real z2 returns nothing
    if Ray_N >= 64 then
        return
    endif
    set Ray_L[Ray_N] = AddLightningEx(k, true, x1, y1, Cop_Z(x1, y1) + z1, x2, y2, Cop_Z(x2, y2) + z2)
    set Ray_K[Ray_N] = 8
    set Ray_N = Ray_N + 1
endfunction

// v29w Tauren: lanza al enemigo por el aire h (Amrf): 0,3 s arriba y 0,3 s abajo. Sin estructuras ni voladores.
function Cop_Elevar takes unit u, real h returns nothing
    local integer j = 0
    if Kup_N >= 64 or IsUnitType(u, UNIT_TYPE_STRUCTURE) or IsUnitType(u, UNIT_TYPE_FLYING) then
        return
    endif
    loop
        exitwhen j >= Kup_N
        if Kup_U[j] == u then
            return
        endif
        set j = j + 1
    endloop
    call UnitAddAbility(u, 'Amrf')
    call UnitRemoveAbility(u, 'Amrf')
    call SetUnitFlyHeight(u, GetUnitDefaultFlyHeight(u) + h, h / 0.3)
    set Kup_U[Kup_N] = u
    set Kup_K[Kup_N] = 20
    set Kup_N = Kup_N + 1
endfunction

function Cop_KupTick takes nothing returns nothing
    local integer j = Kup_N - 1
    loop
        exitwhen j < 0
        set Kup_K[j] = Kup_K[j] - 1
        if Kup_K[j] == 10 and GetUnitTypeId(Kup_U[j]) != 0 then
            call SetUnitFlyHeight(Kup_U[j], GetUnitDefaultFlyHeight(Kup_U[j]), 1000.)
        endif
        if Kup_K[j] <= 0 or GetUnitTypeId(Kup_U[j]) == 0 then
            if GetUnitTypeId(Kup_U[j]) != 0 then
                call SetUnitFlyHeight(Kup_U[j], GetUnitDefaultFlyHeight(Kup_U[j]), 0.)
            endif
            set Kup_N = Kup_N - 1
            set Kup_U[j] = Kup_U[Kup_N]
            set Kup_K[j] = Kup_K[Kup_N]
            set Kup_U[Kup_N] = null
        endif
        set j = j - 1
    endloop
endfunction

// v29w: piezas de fisura (BarrensFissure en una pieza 'dumi') que se quitan solas.
function Cop_FsvTick takes nothing returns nothing
    local integer j = Fsv_N - 1
    loop
        exitwhen j < 0
        set Fsv_K[j] = Fsv_K[j] - 1
        if Fsv_K[j] <= 0 then
            call DestroyEffect(Fsv_E[j])
            call RemoveUnit(Fsv_U[j])
            set Fsv_N = Fsv_N - 1
            set Fsv_U[j] = Fsv_U[Fsv_N]
            set Fsv_E[j] = Fsv_E[Fsv_N]
            set Fsv_K[j] = Fsv_K[Fsv_N]
            set Fsv_U[Fsv_N] = null
            set Fsv_E[Fsv_N] = null
        endif
        set j = j - 1
    endloop
endfunction

// v29w Carga ancestral de Cairne: cada golpe de técnica carga al enemigo (2 si lleva la Marca); con 4 cae un rayo del
// cielo: 300 × factor y aturde 0,5 s. Las cargas caducan a los 6 s sin golpes.
function Cop_Cargar takes integer p, unit u returns nothing
    local real ahora = TimerGetElapsed(s__RapidPair_clock)
    local integer j = 0
    local integer n = 1
    local real d
    local real x
    local real y
    local unit src
    if u == null or GetWidgetLife(u) <= 0.405 then
        return
    endif
    if Cop_Marcados != null then
        if IsUnitInGroup(u, Cop_Marcados) then
            set n = 2
        endif
    endif
    loop
        exitwhen j >= Car_N
        exitwhen Car_U[j] == u
        set j = j + 1
    endloop
    if j >= Car_N then
        if Car_N >= 128 then
            set j = Car_N - 1
            loop
                exitwhen j < 0
                if Car_T[j] < ahora or GetUnitTypeId(Car_U[j]) == 0 or GetWidgetLife(Car_U[j]) <= 0.405 then
                    set Car_N = Car_N - 1
                    set Car_U[j] = Car_U[Car_N]
                    set Car_C[j] = Car_C[Car_N]
                    set Car_T[j] = Car_T[Car_N]
                    set Car_U[Car_N] = null
                endif
                set j = j - 1
            endloop
            if Car_N >= 128 then
                return
            endif
        endif
        set j = Car_N
        set Car_N = Car_N + 1
        set Car_U[j] = u
        set Car_C[j] = 0
        set Car_T[j] = 0.
    endif
    if ahora > Car_T[j] then
        set Car_C[j] = 0
    endif
    set Car_C[j] = Car_C[j] + n
    set Car_T[j] = ahora + 6.
    if Car_C[j] >= 4 then
        set Car_C[j] = 0
        set x = GetUnitX(u)
        set y = GetUnitY(u)
        call Cop_RayoXY("CLPB", x + GetRandomReal(-120., 120.), y + GetRandomReal(-120., 120.), 1100., x, y, 40.)
        call DestroyEffect(AddSpecialEffect("''' + CHISPA + r'''", x, y))
        set src = Cop_Fuente(p)
        set d = Her_Dano(p, 300. * Cop_Fac)
        call UnitDamageTarget(src, u, d, false, false, Dano_Ataque(6), Dano_TipoArma, null)
        call Barras_Golpe(src, u)
        call Cop_Aturdir(u, 0.5)
        set src = null
    endif
endfunction

// v29w: rayo encadenado de Cairne desde u a n enemigos más (a 400 del anterior, sin repetir), d × 0,8 por salto.
function Cop_Cadena takes integer p, unit u, integer n, real d returns nothing
    local unit src = Cop_Fuente(p)
    local player o = Player(p)
    local unit a = u
    local unit b
    local unit v
    local real m
    local real e
    local real g
    if Cad_G == null then
        set Cad_G = CreateGroup()
        set Cad_H = CreateGroup()
    endif
    call GroupClear(Cad_H)
    call GroupAddUnit(Cad_H, u)
    loop
        exitwhen n <= 0
        set b = null
        set m = 160000.
        call GroupEnumUnitsInRange(Cad_G, GetUnitX(a), GetUnitY(a), 400., null)
        loop
            set v = FirstOfGroup(Cad_G)
            exitwhen v == null
            call GroupRemoveUnit(Cad_G, v)
            if not IsUnitInGroup(v, Cad_H) and s__GroundCollision_isTarget(v, src, o) then
                set e = ( GetUnitX(v) - GetUnitX(a) ) * ( GetUnitX(v) - GetUnitX(a) ) + ( GetUnitY(v) - GetUnitY(a) ) * ( GetUnitY(v) - GetUnitY(a) )
                if e < m then
                    set m = e
                    set b = v
                endif
            endif
        endloop
        exitwhen b == null
        call GroupAddUnit(Cad_H, b)
        call Cop_RayoXY("CLPB", GetUnitX(a), GetUnitY(a), 60., GetUnitX(b), GetUnitY(b), 60.)
        call DestroyEffect(AddSpecialEffect("''' + CHISPA + r'''", GetUnitX(b), GetUnitY(b)))
        set g = Her_Dano(p, d)
        call UnitDamageTarget(src, b, g, false, false, Dano_Ataque(6), Dano_TipoArma, null)
        call Barras_Golpe(src, b)
        call Cop_Cargar(p, b)
        set d = d * 0.8
        set a = b
        set n = n - 1
    endloop
    set src = null
    set o = null
    set a = null
    set b = null
endfunction
''')
cambia_en('Cop_EstadosTick', '    local real y\n', '    local real y\n    call Cop_KupTick()\n    call Cop_FsvTick()\n', 1)

# ---------------------------------------------------------------- Cop_Area: cargas de Cairne y por el aire
cambia_en('Cop_Area', '    local integer n = 0\n', "    local integer n = 0\n    // v29w: Carga ancestral si el héroe es Cairne.\n    local boolean cai = GetUnitTypeId(Game_Hero[p]) == 'h006'\n")
cambia_en('Cop_Area', '''                call Barras_Golpe(src, u)
                set Cop_oSuma = Cop_oSuma + d
''', '''                call Barras_Golpe(src, u)
                set Cop_oSuma = Cop_oSuma + d
                if cai then
                    call Cop_Cargar(p, u)
                endif
''')
cambia_en('Cop_Area', '''                if Cop_oAtu > 0. then
                    call Cop_Aturdir(u, Cop_oAtu)
                endif
''', '''                if Cop_oAtu > 0. then
                    call Cop_Aturdir(u, Cop_oAtu)
                endif
                if Cop_oAire > 0. then
                    call Cop_Elevar(u, Cop_oAire)
                endif
''')

# ---------------------------------------------------------------- fisuras (antes de Cop_Arrastrar: las usan T1 y T2)
antes_funcion('Cop_Arrastrar', r'''// v29w Fisuras del Tauren (tipo 21): grieta de (x1, y1) a (x2, y2) que dura 6 s; cada segundo daña d (× factor) a 90
// de la línea y frena 1 s. Se ven con piezas BarrensFissure cada ~280 (Fsv_*). La R las hace estallar (Cop_Erupcion).
// Como mucho 40 a la vez.
function Cop_Fisura takes integer p, real x1, real y1, real x2, real y2, real d returns nothing
    local integer i
    local integer k = 0
    local integer n
    local real l = SquareRoot(( x2 - x1 ) * ( x2 - x1 ) + ( y2 - y1 ) * ( y2 - y1 ))
    local real a = Atan2(y2 - y1, x2 - x1)
    local real s
    local real x
    local real y
    if Fis_Cuenta >= 40 or l < 60. or not Cop_Dentro(x1, y1) or not Cop_Dentro(x2, y2) then
        return
    endif
    set i = Cop_Nuevo(p, 21)
    if i < 0 then
        return
    endif
    set Fis_Cuenta = Fis_Cuenta + 1
    set Cop_SX[i] = x1
    set Cop_SY[i] = y1
    set Cop_TX[i] = x2
    set Cop_TY[i] = y2
    set Cop_X[i] = ( x1 + x2 ) / 2.
    set Cop_Y[i] = ( y1 + y2 ) / 2.
    set Cop_A[i] = a
    set Cop_D[i] = d
    set Cop_NT[i] = 200
    set n = IMinBJ(6, IMaxBJ(1, R2I(l / 280. + 0.5)))
    set s = RMinBJ(1.4, RMaxBJ(0.6, l / ( I2R(n) * 300. )))
    loop
        exitwhen k >= n or Fsv_N >= 160
        set x = x1 + ( x2 - x1 ) * ( I2R(k) + 0.5 ) / I2R(n)
        set y = y1 + ( y2 - y1 ) * ( I2R(k) + 0.5 ) / I2R(n)
        set Fsv_U[Fsv_N] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'dumi', x, y, a * bj_RADTODEG + GetRandomReal(-8., 8.))
        call SetUnitScale(Fsv_U[Fsv_N], s, s, s)
        call SetUnitFlyHeight(Fsv_U[Fsv_N], 0., 0.)
        if ModuloInteger(k, 2) == 0 then
            set Fsv_E[Fsv_N] = AddSpecialEffectTarget("''' + FIS0 + r'''", Fsv_U[Fsv_N], "origin")
        else
            set Fsv_E[Fsv_N] = AddSpecialEffectTarget("''' + FIS1 + r'''", Fsv_U[Fsv_N], "origin")
        endif
        set Fsv_K[Fsv_N] = 200
        set Fsv_N = Fsv_N + 1
        call DestroyEffect(AddSpecialEffect("''' + POLVO + r'''", x, y))
        set k = k + 1
    endloop
endfunction

// v29w: la R del Tauren hace estallar las fisuras del jugador: 400 a 120 de cada línea, aturde 1 s y lanza por el aire.
function Cop_Erupcion takes integer p returns integer
    local integer i = Cop_N - 1
    local integer n = 0
    loop
        exitwhen i < 0
        if Cop_T[i] == 21 and Cop_P[i] == p and Cop_Fase[i] != 99 then
            call DestroyEffect(AddSpecialEffect("''' + ROCA + r'''", Cop_SX[i], Cop_SY[i]))
            call DestroyEffect(AddSpecialEffect("''' + ROCA + r'''", Cop_X[i], Cop_Y[i]))
            call DestroyEffect(AddSpecialEffect("''' + ROCA + r'''", Cop_TX[i], Cop_TY[i]))
            call DestroyEffect(AddSpecialEffect("''' + PISO + r'''", Cop_X[i], Cop_Y[i]))
            call Cop_Opc()
            set Cop_oSeg = true
            set Cop_oX2 = Cop_TX[i]
            set Cop_oY2 = Cop_TY[i]
            set Cop_oAtu = 1.
            set Cop_oAire = 300.
            call Cop_Area(p, null, Cop_A[i], Cop_SX[i], Cop_SY[i], 120., 400.)
            call Cop_Opc()
            set Cop_Fase[i] = 99
            set Cop_K[i] = 0
            set n = n + 1
        endif
        set i = i - 1
    endloop
    return n
endfunction
''')
cambia_en('Cop_Quitar', '    local integer p = Cop_P[i]\n', '''    local integer p = Cop_P[i]
    // v29w: fisuras que quedan y Tauren gigante de la R.
    if Cop_T[i] == 21 then
        set Fis_Cuenta = Fis_Cuenta - 1
    endif
    if Cop_T[i] == 24 and Cop_Ob[i] != null then
        call RemoveUnit(Cop_Ob[i])
        set Cop_Ob[i] = null
    endif
''')

# ---------------------------------------------------------------- Q: fisura y por el aire
cambia_en('Cop_Embestida', "        call Cop_Unidad(i, 'hCp0', Cop_HX, Cop_HY, Cop_LA)\n",
          "        call Cop_Unidad(i, 'hCp0', Cop_HX, Cop_HY, Cop_LA)\n        // v29w: origen de la fisura.\n"
          "        set Cop_SX[i] = Cop_HX\n        set Cop_SY[i] = Cop_HY\n")
cambia_en('Cop_T1', '''            set Cop_Fase[i] = 2
            set Cop_K[i] = 0
            call SetUnitTimeScale(Cop_U[i], 1.5)
            call SetUnitAnimation(Cop_U[i], "attack slam")
''', '''            set Cop_Fase[i] = 2
            set Cop_K[i] = 0
            call SetUnitTimeScale(Cop_U[i], 1.5)
            call SetUnitAnimation(Cop_U[i], "attack slam")
            // v29w: la carga deja una fisura (80 por segundo).
            call Cop_Fisura(Cop_P[i], Cop_SX[i], Cop_SY[i], Cop_X[i], Cop_Y[i], 80.)
''')
cambia_en('Cop_T1', '''            call Cop_Opc()
            call Cop_Sumar(i, Cop_Area(Cop_P[i], Cop_G[i], Cop_A[i], Cop_X[i], Cop_Y[i], 140., 300.))
''', '''            call Cop_Opc()
            // v29w: lanza por el aire a quien toca.
            set Cop_oAire = 300.
            call Cop_Sumar(i, Cop_Area(Cop_P[i], Cop_G[i], Cop_A[i], Cop_X[i], Cop_Y[i], 140., 300.))
            call Cop_Opc()
''')
cambia_en('Cop_T1', '''        set Cop_oAtu = 1.
        call Cop_Sumar(i, Cop_Area(Cop_P[i], null, Cop_A[i], Cop_TX[i], Cop_TY[i], 260., 500.))
''', '''        set Cop_oAtu = 1.
        set Cop_oAire = 300.
        call Cop_Sumar(i, Cop_Area(Cop_P[i], null, Cop_A[i], Cop_TX[i], Cop_TY[i], 260., 500.))
        call Cop_Opc()
''')

# ---------------------------------------------------------------- W del Tauren: 3 fisuras al caer
cambia_en('Cop_T2', '''    local real d
    if Cop_Fase[i] == 0 then
''', '''    local real d
    local real a
    local integer k
    if Cop_Fase[i] == 0 then
''')
cambia_en('Cop_T2', '''            call Cop_Sumar(i, Cop_Area(Cop_P[i], null, 0., Cop_X[i], Cop_Y[i], 200., 250.))
            set Cop_Fase[i] = 1
''', '''            call Cop_Sumar(i, Cop_Area(Cop_P[i], null, 0., Cop_X[i], Cop_Y[i], 200., 250.))
            call Cop_Opc()
            // v29w: abre 3 fisuras de 450 alrededor (50 por segundo).
            set a = GetRandomReal(0., 2. * bj_PI)
            set k = 0
            loop
                exitwhen k >= 3
                call Cop_Fisura(Cop_P[i], Cop_X[i] + 80. * Cos(a), Cop_Y[i] + 80. * Sin(a), Cop_X[i] + 450. * Cos(a), Cop_Y[i] + 450. * Sin(a), 50.)
                set a = a + 2. * bj_PI / 3.
                set k = k + 1
            endloop
            set Cop_Fase[i] = 1
''')

# ---------------------------------------------------------------- piezas nuevas (antes de Cop_T18) y T19 con subida
NUEVAS = r'''// v29w 21 Fisura: cada segundo daña Cop_D a 90 de la línea (SX, SY)-(TX, TY) y frena 1 s; dura NT pasos.
function Cop_T21 takes integer i returns nothing
    if Cop_K[i] >= Cop_NT[i] then
        call Cop_Quitar(i)
        return
    endif
    if ModuloInteger(Cop_K[i], 33) == 0 then
        call Cop_Opc()
        set Cop_oSeg = true
        set Cop_oX2 = Cop_TX[i]
        set Cop_oY2 = Cop_TY[i]
        set Cop_oFre = 1.
        call Cop_Sumar(i, Cop_Area(Cop_P[i], null, Cop_A[i], Cop_SX[i], Cop_SY[i], 90., Cop_D[i]))
        call Cop_Opc()
    endif
endfunction

// v29w 23 Onda de la E del Tauren: avanza 30 por paso NT pasos, D a 150 (una vez) y aparta; al acabar deja una fisura
// (V por segundo) en su recorrido.
function Cop_T23 takes integer i returns nothing
    if Cop_K[i] > Cop_NT[i] or not Cop_Avanzar(i, 30., false) then
        call Cop_Fisura(Cop_P[i], Cop_SX[i], Cop_SY[i], Cop_X[i], Cop_Y[i], Cop_V[i])
        call Cop_Quitar(i)
        return
    endif
    call Cop_Opc()
    set Cop_oEmp = 60.
    set Cop_oLat = true
    call Cop_Sumar(i, Cop_Area(Cop_P[i], Cop_G[i], Cop_A[i], Cop_X[i], Cop_Y[i], 150., Cop_D[i]))
    call Cop_Opc()
endfunction

// v29w 25 Roca del terremoto: cae NT pasos desde arriba (ya en marcha) y estalla: D a 220, aturde 0,5 s.
function Cop_T25 takes integer i returns nothing
    if Cop_K[i] >= Cop_NT[i] then
        call DestroyEffect(AddSpecialEffect("''' + ROCA + r'''", Cop_X[i], Cop_Y[i]))
        call DestroyEffect(AddSpecialEffect("''' + POLVO + r'''", Cop_X[i], Cop_Y[i]))
        call Cop_Opc()
        set Cop_oAtu = 0.5
        call Cop_Sumar(i, Cop_Area(Cop_P[i], null, 0., Cop_X[i], Cop_Y[i], 220., Cop_D[i]))
        call Cop_Opc()
        call Cop_Quitar(i)
    endif
endfunction

// v29w 24 Terremoto ancestral (R del Tauren), NT pasos en (SX, SY), radio H × área: sello en tierra (Cop_U), lluvia de
// rocas cada 9 pasos, Tauren gigante (Cop_Ob) que cae al paso 282: 3500 en todo el área, aturde 2 s, por el aire, y
// 8 fisuras radiales. Ruido de cámara para los jugadores cerca (Eq_N terremotos activos).
function Cop_T24 takes integer i returns nothing
    local integer p = Cop_P[i]
    local real r = Cop_H[i] * Cop_AMul[i]
    local real cx = Cop_SX[i]
    local real cy = Cop_SY[i]
    local real a
    local real e
    local real x
    local real y
    local integer j
    local integer k
    if Cop_K[i] >= Cop_NT[i] then
        set Eq_N = Eq_N - 1
        if Eq_N <= 0 then
            set Eq_N = 0
            set j = 0
            loop
                exitwhen j >= 12
                call CameraClearNoiseForPlayer(Player(j))
                set j = j + 1
            endloop
        endif
        call Cop_Quitar(i)
        return
    endif
    if Cop_U[i] != null and Cop_K[i] > Cop_NT[i] - 30 then
        call SetUnitVertexColor(Cop_U[i], 255, 140, 50, IMaxBJ(0, 8 * ( Cop_NT[i] - Cop_K[i] )))
    endif
    if Cop_K[i] >= 20 and Cop_K[i] <= 250 and ModuloInteger(Cop_K[i], 9) == 0 and Cop_N < 185 then
        set a = GetRandomReal(0., 2. * bj_PI)
        set e = r * GetRandomReal(0.15, 0.9)
        set x = cx + e * Cos(a)
        set y = cy + e * Sin(a)
        if Cop_Dentro(x, y) then
            set j = Cop_Nuevo(p, 25)
            if j >= 0 then
                call Cop_Proyectil(j, "''' + ROCA + r'''", x, y, a, 1100.)
                call SetUnitScale(Cop_U[j], 2.2, 2.2, 2.2)
                call SetUnitFlyHeight(Cop_U[j], 0., 1100. / 0.54)
                set Cop_NT[j] = 18
                set Cop_D[j] = 250.
            endif
        endif
    endif
    if Cop_K[i] == 255 then
        set Cop_Ob[i] = CreateUnit(Player(p), 'hCp0', cx, cy, 270.)
        call SetUnitPathing(Cop_Ob[i], false)
        call SetUnitVertexColor(Cop_Ob[i], 140, 210, 255, 170)
        call SetUnitScale(Cop_Ob[i], 5., 5., 5.)
        call UnitAddAbility(Cop_Ob[i], 'Amrf')
        call UnitRemoveAbility(Cop_Ob[i], 'Amrf')
        call SetUnitFlyHeight(Cop_Ob[i], 2400., 0.)
        call SetUnitFlyHeight(Cop_Ob[i], 0., 2400. / 0.8)
        call SetUnitTimeScale(Cop_Ob[i], 0.6)
        call SetUnitAnimation(Cop_Ob[i], "attack slam")
    endif
    if Cop_K[i] == 282 then
        call DestroyEffect(AddSpecialEffect("''' + PISO + r'''", cx, cy))
        call DestroyEffect(AddSpecialEffect("''' + TRUENO + r'''", cx, cy))
        call Cop_Anillo(cx, cy, r * 0.33, 10)
        call Cop_Anillo(cx, cy, r * 0.66, 16)
        call Cop_Anillo(cx, cy, r * 0.95, 22)
        call Cop_Opc()
        set Cop_oAtu = 2.
        set Cop_oEmp = 150.
        set Cop_oAire = 300.
        call Cop_Sumar(i, Cop_Area(p, null, 0., cx, cy, Cop_H[i], 3500.))
        call Cop_Opc()
        set k = 0
        loop
            exitwhen k >= 8
            set a = I2R(k) * bj_PI / 4. + bj_PI / 8.
            call Cop_Fisura(p, cx + 150. * Cos(a), cy + 150. * Sin(a), cx + 0.8 * r * Cos(a), cy + 0.8 * r * Sin(a), 200.)
            set k = k + 1
        endloop
    endif
    if Cop_K[i] == 290 and Cop_Ob[i] != null then
        call SetUnitTimeScale(Cop_Ob[i], 1.)
        call SetUnitAnimation(Cop_Ob[i], "stand")
    endif
    if Cop_K[i] > 290 and Cop_Ob[i] != null then
        call SetUnitVertexColor(Cop_Ob[i], 140, 210, 255, IMaxBJ(0, 170 - 17 * ( Cop_K[i] - 290 )))
    endif
endfunction

// v29w 27 Kodo fantasma de la R de Cairne: corre hacia fuera 33 por paso (× área) NT pasos; D a 150 (una vez) y aparta.
function Cop_T27 takes integer i returns nothing
    if Cop_K[i] > Cop_NT[i] or not Cop_Avanzar(i, 33. * Cop_AMul[i], false) then
        set Cop_Fase[i] = 99
        set Cop_K[i] = 0
        return
    endif
    if ModuloInteger(Cop_K[i], 2) == 0 then
        call Cop_Opc()
        set Cop_oEmp = 80.
        call Cop_Sumar(i, Cop_Area(Cop_P[i], Cop_G[i], Cop_A[i], Cop_X[i], Cop_Y[i], 150., Cop_D[i]))
        call Cop_Opc()
    endif
    if ModuloInteger(Cop_K[i], 6) == 0 then
        call DestroyEffect(AddSpecialEffect("''' + POLVO + r'''", Cop_X[i], Cop_Y[i]))
    endif
endfunction

// v29w 26 Estampida de los ancestros (R de Cairne), NT pasos en (SX, SY), radio H × área: círculo espiritual (Cop_U),
// estampidas de 12 kodos a los pasos 15, 115 y 215, tormenta (rayo cada 6 pasos: 200 a 180) y trueno final de 2000
// en todo el área (aturde 1,5 s).
function Cop_T26 takes integer i returns nothing
    local integer p = Cop_P[i]
    local real r = Cop_H[i] * Cop_AMul[i]
    local real cx = Cop_SX[i]
    local real cy = Cop_SY[i]
    local real a
    local real e
    local real x
    local real y
    local integer j
    local integer k
    if Cop_K[i] >= Cop_NT[i] then
        set k = 0
        loop
            exitwhen k >= 8
            set a = I2R(k) * bj_PI / 4.
            call Cop_RayoXY("CLPB", cx + 0.35 * r * Cos(a), cy + 0.35 * r * Sin(a), 1500., cx, cy, 30.)
            call DestroyEffect(AddSpecialEffect("''' + CHISPA + r'''", cx + 0.5 * r * Cos(a), cy + 0.5 * r * Sin(a)))
            set k = k + 1
        endloop
        call DestroyEffect(AddSpecialEffect("''' + TRUENO + r'''", cx, cy))
        call DestroyEffect(AddSpecialEffect("''' + PISO + r'''", cx, cy))
        call Cop_Anillo(cx, cy, r * 0.5, 12)
        call Cop_Anillo(cx, cy, r * 0.95, 20)
        call Cop_Opc()
        set Cop_oAtu = 1.5
        call Cop_Sumar(i, Cop_Area(p, null, 0., cx, cy, Cop_H[i], 2000.))
        call Cop_Opc()
        call Cop_Quitar(i)
        return
    endif
    if Cop_U[i] != null and Cop_K[i] > Cop_NT[i] - 30 then
        call SetUnitVertexColor(Cop_U[i], 90, 200, 255, IMaxBJ(0, 8 * ( Cop_NT[i] - Cop_K[i] )))
    endif
    if ( Cop_K[i] == 15 or Cop_K[i] == 115 or Cop_K[i] == 215 ) and Cop_N < 170 then
        set k = 0
        loop
            exitwhen k >= 12
            set a = I2R(k) * bj_PI / 6. + I2R(Cop_K[i]) * 0.02
            set j = Cop_Nuevo(p, 27)
            if j >= 0 then
                set Cop_U[j] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'okod', cx + 80. * Cos(a), cy + 80. * Sin(a), a * bj_RADTODEG)
                call UnitAddAbility(Cop_U[j], 'Aloc')
                call SetUnitPathing(Cop_U[j], false)
                call SetUnitVertexColor(Cop_U[j], 140, 210, 255, 150)
                call SetUnitTimeScale(Cop_U[j], 2.)
                call SetUnitAnimation(Cop_U[j], "walk")
                set Cop_X[j] = cx + 80. * Cos(a)
                set Cop_Y[j] = cy + 80. * Sin(a)
                set Cop_A[j] = a
                set Cop_NT[j] = R2I(Cop_H[i] / 33.)
                set Cop_D[j] = 350.
                set Cop_G[j] = CreateGroup()
            endif
            set k = k + 1
        endloop
    endif
    if Cop_K[i] >= 10 and Cop_K[i] <= Cop_NT[i] - 10 and ModuloInteger(Cop_K[i], 6) == 0 then
        set a = GetRandomReal(0., 2. * bj_PI)
        set e = r * GetRandomReal(0.1, 0.9)
        set x = cx + e * Cos(a)
        set y = cy + e * Sin(a)
        if Cop_Dentro(x, y) then
            call Cop_RayoXY("CLPB", x + GetRandomReal(-150., 150.), y + GetRandomReal(-150., 150.), 1300., x, y, 20.)
            call DestroyEffect(AddSpecialEffect("''' + CHISPA + r'''", x, y))
            call Cop_Opc()
            call Cop_Sumar(i, Cop_Area(p, null, 0., x, y, 180., 200.))
            call Cop_Opc()
        endif
    endif
endfunction

'''
cambia('// 18 Tótem del trueno de la R de Cairne:', NUEVAS + '// 18 Tótem del trueno de la R de Cairne:')

cambia_en('Cop_T19', '''function Cop_T19 takes integer i returns nothing
    if Cop_Fase[i] == 0 then
''', '''function Cop_T19 takes integer i returns nothing
    // v29w: en la R (Rest > 0), tras golpear el centro sube a 1800, espera Rest pasos y cae: D × 1,5 a V × 1,3.
    if Cop_Fase[i] == 2 then
        if Cop_K[i] >= R2I(Cop_Rest[i]) then
            set Cop_Fase[i] = 3
            set Cop_K[i] = 0
            call SetUnitFlyHeight(Cop_U[i], 0., 1800. / 0.3)
            call Cop_GolpeAl(i, 10)
        endif
        return
    elseif Cop_Fase[i] == 3 then
        if Cop_K[i] >= 10 then
            call SetUnitFlyHeight(Cop_U[i], 0., 0.)
            call DestroyEffect(AddSpecialEffect("''' + PISO + r'''", Cop_X[i], Cop_Y[i]))
            call DestroyEffect(AddSpecialEffect("''' + TRUENO + r'''", Cop_X[i], Cop_Y[i]))
            call Cop_Anillo(Cop_X[i], Cop_Y[i], Cop_V[i] * 1.3 - 40., 12)
            call Cop_Opc()
            set Cop_oAtu = 1.5
            set Cop_oEmp = 120.
            set Cop_oAire = 250.
            call Cop_Sumar(i, Cop_Area(Cop_P[i], null, 0., Cop_X[i], Cop_Y[i], Cop_V[i] * 1.3, Cop_D[i] * 1.5))
            call Cop_Opc()
            set Cop_Fase[i] = 99
            set Cop_K[i] = 0
        endif
        return
    endif
    if Cop_Fase[i] == 0 then
''')
cambia_en('Cop_T19', '''        call Cop_Sumar(i, Cop_Area(Cop_P[i], null, 0., Cop_X[i], Cop_Y[i], Cop_V[i], Cop_D[i]))
        call Cop_Opc()
        set Cop_Fase[i] = 99
        set Cop_K[i] = 0
''', '''        call Cop_Sumar(i, Cop_Area(Cop_P[i], null, 0., Cop_X[i], Cop_Y[i], Cop_V[i], Cop_D[i]))
        call Cop_Opc()
        if Cop_Rest[i] > 0. then
            set Cop_Fase[i] = 2
            set Cop_K[i] = 0
            call SetUnitTimeScale(Cop_U[i], 1.)
            call SetUnitAnimation(Cop_U[i], "stand ready")
            call SetUnitFlyHeight(Cop_U[i], 1800., 1800. / 0.7)
            // Caen alrededor del centro (a 120), no los 4 en el mismo punto.
            set Cop_A[i] = GetRandomReal(0., 2. * bj_PI)
            set Cop_X[i] = Cop_TX[i] + 120. * Cos(Cop_A[i])
            set Cop_Y[i] = Cop_TY[i] + 120. * Sin(Cop_A[i])
            call SetUnitX(Cop_U[i], Cop_X[i])
            call SetUnitY(Cop_U[i], Cop_Y[i])
        else
            set Cop_Fase[i] = 99
            set Cop_K[i] = 0
        endif
''')

# ---------------------------------------------------------------- E del Tauren: fisura por bote y 4 ondas al final
cambia_en('Cop_T20', '''function Cop_T20 takes integer i returns nothing
    if Cop_Vuelo(i) then
''', '''function Cop_T20 takes integer i returns nothing
    local integer k
    local integer j
    if Cop_Vuelo(i) then
        // v29w: cada bote deja una fisura desde el anterior (60 por segundo).
        if Cop_Gen[i] > 0 then
            call Cop_Fisura(Cop_P[i], Cop_SX[i], Cop_SY[i], Cop_X[i], Cop_Y[i], 60.)
        endif
''')
cambia_en('Cop_T20', '''        if Cop_Gen[i] >= 3 or not Cop_Dentro(Cop_TX[i], Cop_TY[i]) then
            call SetUnitFlyHeight(Cop_U[i], 0., 0.)
''', '''        if Cop_Gen[i] >= 3 or not Cop_Dentro(Cop_TX[i], Cop_TY[i]) then
            call SetUnitFlyHeight(Cop_U[i], 0., 0.)
            // v29w: el último bote abre 4 ondas en cruz (240 a 150) que dejan fisuras.
            set k = 0
            loop
                exitwhen k >= 4
                set j = Cop_Nuevo(Cop_P[i], 23)
                if j >= 0 then
                    call Cop_Proyectil(j, "''' + ONDA + r'''", Cop_X[i], Cop_Y[i], Cop_A[i] + I2R(k) * bj_PI / 2., 30.)
                    set Cop_SX[j] = Cop_X[i]
                    set Cop_SY[j] = Cop_Y[i]
                    set Cop_NT[j] = 25
                    set Cop_D[j] = 240.
                    set Cop_V[j] = 60.
                    set Cop_G[j] = CreateGroup()
                endif
                set k = k + 1
            endloop
''')

# ---------------------------------------------------------------- Cop_Tick: tipos nuevos y reloj
cambia_en('Cop_Tick', '''            elseif t == 20 then
                call Cop_T20(i)
''', '''            elseif t == 20 then
                call Cop_T20(i)
            elseif t == 21 then
                call Cop_T21(i)
            elseif t == 23 then
                call Cop_T23(i)
            elseif t == 24 then
                call Cop_T24(i)
            elseif t == 25 then
                call Cop_T25(i)
            elseif t == 26 then
                call Cop_T26(i)
            elseif t == 27 then
                call Cop_T27(i)
''')
cambia_en('Cop_Tick', 'if Cop_N == 0 and Emp_N == 0 and Atu_N == 0 and Fre_N == 0 and Ray_N == 0 then',
          'if Cop_N == 0 and Emp_N == 0 and Atu_N == 0 and Fre_N == 0 and Ray_N == 0 and Kup_N == 0 and Fsv_N == 0 then')

# ---------------------------------------------------------------- R del Tauren
cambia_en('Cop_Bombardeo', '    local real y\n    if p < 0 then\n', '    local real y\n    local integer n = 0\n    if p < 0 then\n')
cambia_en('Cop_Bombardeo', '''    call Cop_Gesto(p, 'hCp0', "attack slam", 40)
''', '''    call Cop_Gesto(p, 'hCp0', "attack slam", 40)
    // v29w Terremoto ancestral: estallan las fisuras del jugador.
    set n = Cop_Erupcion(p)
''')
cambia_en('Cop_Bombardeo', '''            set Cop_D[i] = 900.
            set Cop_V[i] = 350. + 25. * I2R(t)
''', '''            set Cop_D[i] = 900.
            set Cop_V[i] = 350. + 25. * I2R(t)
            // v29w: tras golpear el centro sube y cae con los demás (al paso 255 + 5 k de la R).
            set Cop_Rest[i] = I2R(213 - 10 * k)
''')
cambia_en('Cop_Bombardeo', '''        set k = k + 1
    endloop
    call Cop_Arrancar()
''', '''        set k = k + 1
    endloop
    // v29w: el terremoto (10 s en 1500): sello de tierra, rocas, Tauren gigante y ruido de cámara.
    set i = Cop_Nuevo(p, 24)
    if i >= 0 then
        set Cop_SX[i] = Cop_PX
        set Cop_SY[i] = Cop_PY
        set Cop_H[i] = 1500.
        set Cop_NT[i] = 300
        set Cop_U[i] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'hIv0', Cop_PX, Cop_PY, 0.)
        call SetUnitScale(Cop_U[i], 1500. * Cop_AFac / 320., 1500. * Cop_AFac / 320., 1500. * Cop_AFac / 320.)
        call SetUnitTimeScale(Cop_U[i], 0.4)
        call SetUnitVertexColor(Cop_U[i], 255, 140, 50, 255)
        call SetUnitFlyHeight(Cop_U[i], 0., 0.)
        set Eq_N = Eq_N + 1
        set k = 0
        loop
            exitwhen k >= 12
            if Game_Hero[k] != null then
                if ( GetUnitX(Game_Hero[k]) - Cop_PX ) * ( GetUnitX(Game_Hero[k]) - Cop_PX ) + ( GetUnitY(Game_Hero[k]) - Cop_PY ) * ( GetUnitY(Game_Hero[k]) - Cop_PY ) < 6250000. then
                    call CameraSetEQNoiseForPlayer(Player(k), 3.)
                endif
            endif
            set k = k + 1
        endloop
    endif
''' + REG('"taur terremoto fisuras=" + I2S(n) + " Cop_N=" + I2S(Cop_N)') + '''    call Cop_Arrancar()
''')

# ---------------------------------------------------------------- R de Cairne
cambia_en('Cop_Estampida', '            set Cop_NT[i] = 267\n', '            // v29w: 10 s (antes 8).\n            set Cop_NT[i] = 333\n')
cambia_en('Cop_Estampida', '''    // v28q: Réplica sólo con el disparo (Prc_Golpe).
    call Cop_Arrancar()
''', '''    // v29w: 10 s en 1500: círculo espiritual, estampidas de kodos, tormenta y trueno final (tipo 26).
    set i = Cop_Nuevo(p, 26)
    if i >= 0 then
        set Cop_SX[i] = Cop_PX
        set Cop_SY[i] = Cop_PY
        set Cop_H[i] = 1500.
        set Cop_NT[i] = 333
        set Cop_U[i] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'hIv0', Cop_PX, Cop_PY, 0.)
        call SetUnitScale(Cop_U[i], 1500. * Cop_AFac / 320., 1500. * Cop_AFac / 320., 1500. * Cop_AFac / 320.)
        call SetUnitTimeScale(Cop_U[i], 0.4)
        call SetUnitVertexColor(Cop_U[i], 90, 200, 255, 255)
        call SetUnitFlyHeight(Cop_U[i], 0., 0.)
    endif
    // v28q: Réplica sólo con el disparo (Prc_Golpe).
''' + REG('"cai estampida Cop_N=" + I2S(Cop_N)') + '''    call Cop_Arrancar()
''')

# ---------------------------------------------------------------- W de Cairne: rayos que saltan a 2 más
cambia_en('Cop_Rayos', '''            set Cop_Golpes[i] = Cop_Golpes[i] + 1
            set Cop_Total[i] = Cop_Total[i] + d
''', '''            set Cop_Golpes[i] = Cop_Golpes[i] + 1
            set Cop_Total[i] = Cop_Total[i] + d
            // v29w: el rayo carga al enemigo y salta a 2 más (60 %, luego 48 %).
            if GetUnitTypeId(Game_Hero[p]) == 'h006' then
                call Cop_Cargar(p, u)
                call Cop_Cadena(p, u, 2, 270. * Cop_Fac)
            endif
''')

# ---------------------------------------------------------------- textos
TEXTOS = {
    'Nom63': 'Terremoto ancestral (|cffffcc00R|r)',
    'Nom68': 'Salto sísmico (|cffffcc00E|r)',
    63: ['Definitiva. Terremoto de 10 s en 1500:', 'estallan tus fisuras, caen rocas y 4',
         'espíritus golpean el centro, suben muy', 'alto y caen juntos con más daño. Al',
         'final un Tauren gigante pisa toda el', 'área (3500) y abre 8 fisuras.', ''],
    65: ['Una copia espiritual carga hasta el', 'punto (350 a 1500): golpea y lanza por',
         'el aire a cada enemigo que toca y deja', 'una fisura; al final golpea el suelo',
         'alrededor. El Tauren sigue libre.', '', ''],
    67: ['Lanza un tótem al punto (hasta 900):', 'daña, aturde 1 s y abre 3 fisuras. Se',
         'queda 4 s ralentizando un 50 % y da', 'pisotones que dañan y aturden 0,5 s',
         '(más seguidos con el tier); luego', 'vuelve al Tauren dañando a su paso.', ''],
    68: ['Una copia salta al punto (hasta 1000)', 'y bota 3 veces hacia delante: cada bote',
         'pisa, aturde y deja una fisura. El', 'último abre 4 ondas en cruz que dejan',
         'fisuras. Con cada tier el área es más', 'grande y la copia llega antes.', ''],
    70: ['Definitiva, 10 s en 1500: círculo', 'ancestral, 4 tótems del trueno que',
         'giran, 3 estampidas de kodos fantasma', 'desde el centro y una tormenta de',
         'rayos. Al final, un trueno enorme en', 'toda el área (aturde 1,5 s).', ''],
    71: ['Marca al enemigo con más vida a 400 del', 'punto; a los 3 s explota (500 en 300) y',
         'marca a 3 cercanos (250 en 250).', '|cff80c8ffCarga ancestral: cada golpe de|r',
         '|cff80c8fftécnica carga al enemigo (2 si está|r', '|cff80c8ffmarcado); con 4 cae un rayo (300).|r', ''],
    73: ['Lanza un tótem al punto (hasta 900) que', 'daña al caer. Dura 6 s: atrae a los',
         'enemigos a 600 y cada 0,5 s lanza rayos', 'a 3 de ellos (hasta 6 con el tier) que',
         'saltan a 2 enemigos más. La hace una', 'copia; el héroe sigue libre.', ''],
}
lineas = []
for x, ls in TEXTOS.items():
    if isinstance(x, str):
        lineas.append(f'    set Hab_Nom[{x[3:]}] = "{ls}"\n')
        continue
    assert len(ls) == 7
    for l, t in enumerate(ls):
        visible = re.sub(r'\|c[0-9a-f]{8}|\|r', '', t)
        assert len(visible) <= 39, (x, t)
        lineas.append(f'    set Hab_L[{x * 8 + l}] = "{t}"\n')
# Fisuras explicadas en la pasiva del Tauren (558-559 libres en la última versión de sus textos).
lineas.append('    set Hab_L[558] = "|cffd8a060Fisuras: 6 s, dañan cada 1 s y|r"\n')
lineas.append('    set Hab_L[559] = "|cffd8a060frenan; la R las hace estallar.|r"\n')
ancla = '    set Hab_L[559] = ""\n'
assert src.count(ancla) == 1
src = src.replace(ancla, ancla + '    // v29w: textos de Tauren y Cairne (R nuevas, fisuras, Carga ancestral).\n' + U(''.join(lineas)))
cambia('    set Cua_Nom[63] = "Bombardeo"\n', '    set Cua_Nom[63] = "Terremoto ancestral"\n')
cambia('    set Cua_Nom[68] = "Lanzar roca"\n', U('    set Cua_Nom[68] = "Salto sísmico"\n'))

if PRUEBA:
    cambia('call PreloadGenEnd("lat\\\\v29v-1.txt")', 'call PreloadGenEnd("lat\\\\v29w-1.txt")')
    cambia('call Reg("inicio v29v-prueba")', 'call Reg("inicio v29w-prueba")')

src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v29w listo', 'prueba' if PRUEBA else 'normal')
