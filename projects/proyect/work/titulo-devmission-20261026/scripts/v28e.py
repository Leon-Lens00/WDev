#!/usr/bin/env python3
"""v28e (30/11/2026), sobre v28d. W del Fénix rehecha a petición de Leon.

Leon: "ya no activará misiles en si, ahora hará esto, al activar la unidades que mate del cuerpo o del punto de la
unidad caída saldrá un proyectil de W que se va dirigir hacia el hero unidad y empezará a orbitar en su alrededor, los
nuevos proyectiles sumados se acomodaran y a cantidad formaría como un círculo orbital, ahora al terminar el tiempo esos
proyectiles se van a dirigir a blancos aleatorios y explotar en ellos, pongamos le área de 1500 en caso no encontrar
nada desaparecerán, en caso de haber solo 1 todos irán hacia esa unidad, en caso de 2 mitad mitad y si hay para todos,
irá uno a cada uno, maximo 10 que podrá acumular".
- W (AFq2) activa 15 s (500 pasos; volver a lanzarla renueva el tiempo) con fuego en el Fénix (ImmolationRedTarget).
- Cada enemigo de oleada que mate el jugador mientras dura (Oro_Muerte) suelta en su sitio un espíritu (hFsp) que vuela
  al Fénix (40 por paso) y orbita; los espíritus se reparten por igual en el círculo (radio 180 + 12 por espíritu),
  máximo 10.
- Al acabar: enemigos válidos a 1500 del Fénix, barajados; con m blancos y n espíritus, el espíritu j va al blanco
  j mod min(m, n) (1 blanco: todos; 2: mitad y mitad; m ≥ n: uno a cada uno) y estalla como la W (bomba 2900 y rayo del
  cielo). Sin blancos, desaparecen.
- Sin botón de lanzar: AFq5 no se da al controlador.
Uso: v28e.py ENTRADA_V28D.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')
REG = 'function Reg takes string s returns nothing' in src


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


def cambia_en(nombre, viejo, nuevo, veces=1):
    global src
    f = funcion(nombre)
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(f) == 1 and f.count(viejo) == veces, (nombre, f.count(viejo), viejo[:120])
    src = src.replace(f, f.replace(viejo, nuevo))


def reemplaza_funcion(nombre, texto):
    global src
    f = funcion(nombre)
    assert src.count(f) == 1
    src = src.replace(f, U(texto))


def antes_funcion(nombre, texto):
    global src
    f = funcion(nombre)
    assert src.count(f) == 1
    src = src.replace(f, U(texto) + f)


assert 'Fnx_Acerca' in src and 'Fnx_WT' not in src

cambia('\ninteger array Fnx_BotT\n', '\ninteger array Fnx_BotT\n// v28e: W activa (pasos que quedan), su factor, fuego del Fénix, giro y '
       'puesto de cada espíritu, blancos al soltar.\ninteger array Fnx_WT\nreal array Fnx_WFac\nreal array Fnx_WAFac\n'
       'effect array Fnx_WE\nreal array Fnx_WAng\ninteger array Fnx_Slot\nunit array Fnx_Bl\ngroup Fnx_GW = null\n')

# --- sin botón de lanzar ---
cambia('''        call UnitAddAbility(Game_Ctrl[p], 'AFq5')
        call SetPlayerAbilityAvailable(Player(p), 'AFq2', Fnx_Esp[p] == 0)
        call SetPlayerAbilityAvailable(Player(p), 'AFq5', Fnx_Esp[p] > 0)
''', '''        // v28e: la W ya no lanza espíritus; AFq5 no se da.
        call SetPlayerAbilityAvailable(Player(p), 'AFq2', true)
        call SetPlayerAbilityAvailable(Player(p), 'AFq5', false)
''')
n0 = src.count('v and Fnx_Esp[p] == 0')
src = src.replace('v and Fnx_Esp[p] == 0', 'v').replace('v and Fnx_Esp[p] > 0', 'false')
assert n0 in (2, 3)

# --- W: activar 15 s ---
reemplaza_funcion('Fnx_W', r'''function Fnx_W takes nothing returns nothing
    local integer p = Cop_Inicio()
    if p < 0 then
        return
    endif
    // v28e: 15 s en los que cada enemigo que mate suelta un espíritu que viene a orbitar (máx. 10).
    set Fnx_WT[p] = 500
    set Fnx_WFac[p] = Cop_Fac
    set Fnx_WAFac[p] = Cop_AFac
    if Fnx_WE[p] == null and Game_Hero[p] != null then
        set Fnx_WE[p] = AddSpecialEffectTarget("Abilities\\Spells\\Other\\ImmolationRed\\ImmolationRedTarget.mdl", Game_Hero[p], "origin")
    endif
    call DestroyEffect(AddSpecialEffect("war3mapImported\\FireNova2.mdx", Cop_HX, Cop_HY))
    call Son_3D("Abilities\\Spells\\Human\\FlameStrike\\FlameStrikeBirth1.wav", Cop_HX, Cop_HY, 95, "SpellsEAX", Player(p))
    call Fnx_Arrancar()
    call TimerStart(Fnx_Reloj, 0.03, true, function Fnx_Tick)
endfunction
''')

# --- espíritu: viene al Fénix y ocupa su puesto en el círculo ---
reemplaza_funcion('Fnx_PasoEsp', r'''function Fnx_PasoEsp takes integer i returns boolean
    local integer p = Fnx_P[i]
    local unit h = Game_Hero[p]
    local integer n = IMaxBJ(1, Fnx_EspN[p])
    local real a
    local real r
    local real tx
    local real ty
    set Fnx_K[i] = Fnx_K[i] + 1
    if h == null or not UnitAlive(h) or GetUnitTypeId(h) != 'hFnx' then
        call DestroyEffect(AddSpecialEffect("war3mapImported\\Firaga_2.mdx", GetUnitX(Fnx_U[i]), GetUnitY(Fnx_U[i])))
        set Fnx_Esp[p] = IMaxBJ(0, Fnx_Esp[p] - 1)
        set h = null
        return true
    endif
    // v28e: puesto j de n repartido por igual en el círculo, que gira.
    set a = Fnx_WAng[p] + 2. * bj_PI * I2R(Fnx_Slot[i]) / I2R(n)
    set r = 180. + 12. * I2R(n)
    set tx = GetUnitX(h) + r * Cos(a)
    set ty = GetUnitY(h) + r * Sin(a)
    if Fnx_Fase[i] == 0 then
        if Fnx_Acerca(Fnx_U[i], tx, ty, 40.) then
            set Fnx_Fase[i] = 1
        endif
    else
        call Fnx_Acerca(Fnx_U[i], tx, ty, 30.)
        call SetUnitFacing(Fnx_U[i], (a + bj_PI / 2.) * bj_RADTODEG)
    endif
    set h = null
    return false
endfunction
''')

# --- soltar al acabar ---
REG_SOLTAR = ('    call Reg("fnx-wsoltar p=" + I2S(p) + " espiritus=" + I2S(n) + " blancos=" + I2S(m) + " usados=" + I2S(j))\n'
              if REG else '')
antes_funcion('Fnx_Tick', r'''// v28e: fin de la W: cada espíritu va a un blanco al azar a 1500 (repartidos si hay menos blancos) y estalla como la
// W; sin blancos, desaparecen.
function Fnx_WSoltar takes integer p returns nothing
    local unit h = Game_Hero[p]
    local unit u
    local integer m = 0
    local integer n = 0
    local integer i
    local integer j
    local real x
    local real y
    local real d
    if Fnx_WE[p] != null then
        call DestroyEffect(Fnx_WE[p])
        set Fnx_WE[p] = null
    endif
    if Fnx_GW == null then
        set Fnx_GW = CreateGroup()
    endif
    if h != null and UnitAlive(h) then
        call GroupEnumUnitsInRange(Fnx_GW, GetUnitX(h), GetUnitY(h), 1500., null)
        loop
            set u = FirstOfGroup(Fnx_GW)
            exitwhen u == null
            call GroupRemoveUnit(Fnx_GW, u)
            if m < 64 and Fnx_Valido(p, u) then
                set Fnx_Bl[m] = u
                set m = m + 1
            endif
        endloop
    endif
    set i = 0
    loop
        exitwhen i >= Fnx_Cnt
        if Fnx_T[i] == 5 and Fnx_P[i] == p then
            set n = n + 1
        endif
        set i = i + 1
    endloop
    // Baraja: los min(m, n) primeros, al azar y distintos.
    set j = 0
    loop
        exitwhen j >= m or j >= n
        set i = GetRandomInt(j, m - 1)
        set u = Fnx_Bl[i]
        set Fnx_Bl[i] = Fnx_Bl[j]
        set Fnx_Bl[j] = u
        set j = j + 1
    endloop
''' + REG_SOLTAR + r'''    set n = 0
    set i = Fnx_Cnt - 1
    loop
        exitwhen i < 0
        if Fnx_T[i] == 5 and Fnx_P[i] == p then
            set x = GetUnitX(Fnx_U[i])
            set y = GetUnitY(Fnx_U[i])
            if j == 0 then
                call DestroyEffect(AddSpecialEffect("war3mapImported\\Firaga_2.mdx", x, y))
                call Fnx_Quitar(i)
            else
                set u = Fnx_Bl[ModuloInteger(n, j)]
                set n = n + 1
                set d = SquareRoot((GetUnitX(u) - x) * (GetUnitX(u) - x) + (GetUnitY(u) - y) * (GetUnitY(u) - y))
                // Pasa a ser un espíritu lanzado (tipo 2, como la W de antes) hacia el blanco.
                set Fnx_T[i] = 2
                set Fnx_M[i] = 0
                set Fnx_K[i] = 0
                set Fnx_Fase[i] = 0
                set Fnx_SX[i] = x
                set Fnx_SY[i] = y
                set Fnx_TX[i] = GetUnitX(u)
                set Fnx_TY[i] = GetUnitY(u)
                set Fnx_NT[i] = IMaxBJ(8, R2I(d / 45.))
                set Fnx_Fac[i] = Fnx_WFac[p]
                set Fnx_AFac[i] = Fnx_WAFac[p]
                call SetUnitFacing(Fnx_U[i], Atan2(Fnx_TY[i] - y, Fnx_TX[i] - x) * bj_RADTODEG)
            endif
        endif
        set i = i - 1
    endloop
    if n > 0 and h != null then
        call Son_3D("Abilities\\Weapons\\PhoenixMissile\\PhoenixAttack.wav", GetUnitX(h), GetUnitY(h), 120, "SpellsEAX", Player(p))
    endif
    set i = 0
    loop
        exitwhen i >= m
        set Fnx_Bl[i] = null
        set i = i + 1
    endloop
    set Fnx_Esp[p] = 0
    set h = null
    set u = null
endfunction
// v28e: muerte de un enemigo de oleada a manos de p con la W activa: espíritu en su sitio (máx. 10).
function Fnx_Muerte takes integer p, unit d returns nothing
    local integer i
    local unit h = Game_Hero[p]
    if Fnx_WT[p] <= 0 or Fnx_Esp[p] >= 10 or h == null or not UnitAlive(h) or GetUnitTypeId(h) != 'hFnx' then
        set h = null
        return
    endif
    set Cop_Fac = Fnx_WFac[p]
    set Cop_AFac = Fnx_WAFac[p]
    set i = Fnx_Nueva(5, p)
    if i >= 0 then
        set Fnx_U[i] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'hFsp', GetUnitX(d), GetUnitY(d), 0.)
        call SetUnitX(Fnx_U[i], GetUnitX(d))
        call SetUnitY(Fnx_U[i], GetUnitY(d))
        call SetUnitFlyHeight(Fnx_U[i], 170., 0.)
        set Fnx_Esp[p] = Fnx_Esp[p] + 1
        call DestroyEffect(AddSpecialEffect("war3mapImported\\Firaga_2.mdx", GetUnitX(d), GetUnitY(d)))
    endif
    set Cop_Fac = 1.
    set Cop_AFac = 1.
    set h = null
endfunction
''')

# --- Tick: puestos antes del paso, tiempo de la W después ---
cambia_en('Fnx_Tick', '''    local boolean fin
''', '''    local boolean fin
    // v28e: puesto de cada espíritu en el círculo de su jugador y giro del círculo.
    set t = 0
    loop
        exitwhen t >= 8
        set Fnx_EspN[t] = 0
        set Fnx_WAng[t] = Fnx_WAng[t] + 0.06
        set t = t + 1
    endloop
    set i = 0
    loop
        exitwhen i >= Fnx_Cnt
        if Fnx_T[i] == 5 and Fnx_P[i] >= 0 and Fnx_P[i] < 8 then
            set Fnx_Slot[i] = Fnx_EspN[Fnx_P[i]]
            set Fnx_EspN[Fnx_P[i]] = Fnx_EspN[Fnx_P[i]] + 1
        endif
        set i = i + 1
    endloop
    set i = Fnx_Cnt - 1
''')
cambia_en('Fnx_Tick', '''    set Cop_Fac = 1.
    set Cop_AFac = 1.
    call Cop_Arrancar()
''', '''    // v28e: fin de la W de cada jugador (o si murió el Fénix).
    set t = 0
    loop
        exitwhen t >= 8
        if Fnx_WT[t] > 0 then
            set Fnx_WT[t] = Fnx_WT[t] - 1
            if Game_Hero[t] == null or not UnitAlive(Game_Hero[t]) then
                set Fnx_WT[t] = 0
            endif
            if Fnx_WT[t] == 0 then
                call Fnx_WSoltar(t)
            endif
        endif
        set t = t + 1
    endloop
    set Cop_Fac = 1.
    set Cop_AFac = 1.
    call Cop_Arrancar()
''')
cambia_en('Fnx_Tick', '        exitwhen t >= 8 or Fnx_BotT[t] > 0\n',
          '        exitwhen t >= 8 or Fnx_BotT[t] > 0 or Fnx_WT[t] > 0\n')

# --- enganche a las muertes de oleada ---
cambia_en('Oro_Muerte', '''            call Mvp_Muerte(k, GetTriggerUnit())
''', '''            call Mvp_Muerte(k, GetTriggerUnit())
            // v28e: W del Fénix.
            call Fnx_Muerte(k, GetTriggerUnit())
''')
assert src.index(U('function Fnx_Muerte takes')) < src.index(U('function Oro_Muerte takes'))
assert src.index(U('function Fnx_Tick takes')) < src.index(U('function Fnx_W takes'))
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v28e: j listo' + (' (con registro)' if REG else ''))
