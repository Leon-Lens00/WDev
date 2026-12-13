#!/usr/bin/env python3
"""v35p (09/12/2026), sobre v35o (y v35o-8, v35o-pistas). Leon tras jugar:
- R siempre entera (nivel 4; el Tauren, con el Terremoto ancestral entero); el nivel comprado sólo baja la recarga.
- Las gotas (runas) que suelta una baja salen volando hacia quien la mató (0,4 s, en arco; caen a 100 de él).
- Gotas de maná: 50 (antes 10 y 30).
- Localizador de los supervivientes de la Misión Secreta: uno, al más cercano fuera de pantalla (Res_Poner).
(Objetos en objetos_v35p.py: élites a la mitad de vida, Q W E a 7 de maná, textos de la R.)
Uso: v35p.py ENTRADA.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v35o:' in src and 'v35p' not in src and len(sys.argv) == 3


def r(a, b, n=1):
    global src
    a = a.encode('utf-8').decode('latin-1')
    b = b.encode('utf-8').decode('latin-1')
    assert src.count(a) == n, (src.count(a), a[:120])
    src = src.replace(a, b)


# 1) R entera.
r('''            if Tec_Apr[p] > k then
                set n = IMinBJ(4, IMaxBJ(1, Tnd_Niv[p * 32 + k]))
            endif
            set Tec_Niv[p * 200 + x] = n
''', '''            if Tec_Apr[p] > k then
                set n = IMinBJ(4, IMaxBJ(1, Tnd_Niv[p * 32 + k]))
            endif
            // v35p: la R, siempre entera (nivel 4, también su daño); el nivel comprado sólo baja la recarga (Tnd_RNivel).
            if k == 3 and n > 0 then
                set n = 4
            endif
            set Tec_Niv[p * 200 + x] = n
''')
r('''    if Tnd_Niv[p * 32 + k] >= 5 then
        set carga = true
        set n = 4
    endif
''', '''    if Tnd_Niv[p * 32 + k] >= 5 then
        set carga = true
        set n = 4
    endif
    // v35p: la R sale entera; la del Tauren, con el Terremoto ancestral entero (su forma de nivel 5, daño normal).
    if k == 3 then
        set n = 4
        if xi >= 63 and xi <= 69 then
            set carga = true
        endif
    endif
''')
r('''        elseif x >= 0 and m == 3 then
            return Tec_MejTxt(x, n - 2, m) + "; recarga " + I2S(105 - 15 * n) + " s"
''', '''        elseif x >= 0 and m == 3 then
            // v35p: la R ya sale entera; el nivel sólo baja la recarga.
            return "recarga " + I2S(105 - 15 * n) + " s (sale siempre entera)"
''')

# 2) Gotas hacia quien mató.
r('integer Gota_T = 0\n', '''integer Gota_T = 0
// v35p: vuelo de las gotas hacia quien mató (Vue_*); Gota_P = jugador que mató (-1 sin vuelo).
integer Gota_P = -1
unit array Vue_U
real array Vue_X0
real array Vue_Y0
real array Vue_X1
real array Vue_Y1
integer array Vue_S
integer Vue_N = 0
timer Vue_Reloj = null
''')
r('''        set Gota_T = t
        call ExecuteFunc("Gota_Soltar")
''', '''        set Gota_T = t
        set Gota_P = k
        call ExecuteFunc("Gota_Soltar")
''')
r('''function Cur_Quitar takes integer i returns nothing
''', '''// v35p: deja de mover la gota u (antes de quitarla).
function Vue_Quitar takes unit u returns nothing
    local integer i = 0
    loop
        exitwhen i >= Vue_N
        if Vue_U[i] == u then
            set Vue_N = Vue_N - 1
            set Vue_U[i] = Vue_U[Vue_N]
            set Vue_X0[i] = Vue_X0[Vue_N]
            set Vue_Y0[i] = Vue_Y0[Vue_N]
            set Vue_X1[i] = Vue_X1[Vue_N]
            set Vue_Y1[i] = Vue_Y1[Vue_N]
            set Vue_S[i] = Vue_S[Vue_N]
            set Vue_U[Vue_N] = null
        else
            set i = i + 1
        endif
    endloop
endfunction

function Cur_Quitar takes integer i returns nothing
    call Vue_Quitar(Cur_U[i])
''')
r('''function Gota_Soltar takes nothing returns nothing
    call Cur_Soltar(Gota_X, Gota_Y, Gota_T)
endfunction
''', '''// v35p: 20 pasos de 0,02 s en arco (alto 160).
function Vue_Tic takes nothing returns nothing
    local integer i = 0
    local real f
    local unit u
    loop
        exitwhen i >= Vue_N
        set u = Vue_U[i]
        set Vue_S[i] = Vue_S[i] + 1
        set f = I2R(Vue_S[i]) / 20.
        call SetUnitX(u, Vue_X0[i] + (Vue_X1[i] - Vue_X0[i]) * f)
        call SetUnitY(u, Vue_Y0[i] + (Vue_Y1[i] - Vue_Y0[i]) * f)
        if Vue_S[i] >= 20 then
            call SetUnitFlyHeight(u, 0., 0.)
            call Vue_Quitar(u)
        else
            call SetUnitFlyHeight(u, 640. * f * (1. - f), 0.)
            set i = i + 1
        endif
    endloop
    if Vue_N == 0 then
        call PauseTimer(Vue_Reloj)
    endif
    set u = null
endfunction

// v35p: la gota u vuela hacia el héroe de p y cae a 100 de él (como mucho 450 de camino).
function Vue_Lanzar takes unit u, integer p returns nothing
    local unit h = Game_Hero[p]
    local real x0 = GetUnitX(u)
    local real y0 = GetUnitY(u)
    local real dx
    local real dy
    local real d
    local real c
    local real x
    local real y
    local item it
    if h == null or not UnitAlive(h) or Vue_N >= 40 then
        set h = null
        return
    endif
    set dx = GetUnitX(h) - x0
    set dy = GetUnitY(h) - y0
    set d = SquareRoot(dx * dx + dy * dy)
    set h = null
    set c = RMinBJ(450., d - 100.)
    if c < 40. then
        return
    endif
    set x = x0 + dx / d * c
    set y = y0 + dy / d * c
    if IsTerrainPathable(x, y, PATHING_TYPE_WALKABILITY) then
        set it = CreateItem('ches', x, y)
        set x = GetItemX(it)
        set y = GetItemY(it)
        call RemoveItem(it)
        set it = null
    endif
    call UnitAddAbility(u, 'Amrf')
    call UnitRemoveAbility(u, 'Amrf')
    set Vue_U[Vue_N] = u
    set Vue_X0[Vue_N] = x0
    set Vue_Y0[Vue_N] = y0
    set Vue_X1[Vue_N] = x
    set Vue_Y1[Vue_N] = y
    set Vue_S[Vue_N] = 0
    set Vue_N = Vue_N + 1
    if Vue_Reloj == null then
        set Vue_Reloj = CreateTimer()
    endif
    if Vue_N == 1 then
        call TimerStart(Vue_Reloj, 0.02, true, function Vue_Tic)
    endif
endfunction

function Gota_Soltar takes nothing returns nothing
    local integer n = Cur_N
    call Cur_Soltar(Gota_X, Gota_Y, Gota_T)
    if Cur_N > n and Gota_P >= 0 then
        call Vue_Lanzar(Cur_U[Cur_N - 1], Gota_P)
    endif
    set Gota_P = -1
endfunction
''')

# 3) Gotas de maná: 50.
r('''        if t == 4 then
            call SetUnitState(u, UNIT_STATE_MANA, GetUnitState(u, UNIT_STATE_MANA) + 10.)
        else
            call SetUnitState(u, UNIT_STATE_MANA, GetUnitState(u, UNIT_STATE_MANA) + 30.)
        endif
''', '''        // v35p: las dos, 50 de maná (antes 10 y 30).
        call SetUnitState(u, UNIT_STATE_MANA, GetUnitState(u, UNIT_STATE_MANA) + 50.)
''')

# 4) Localizador de supervivientes.
r('''    if ( Mis_Tipo == 4 or Mis_Tipo == 5 or Mis_Tipo == 6 ) and Mis_Estado == 0 and Ronda_Activa and HealthBars__Visible''',
  '''    // v35p: también los supervivientes de la Misión Secreta, todo el mapa (Res_N; los rescatados quedan sin Obj_On).
    if ( ( ( Mis_Tipo == 4 or Mis_Tipo == 5 or Mis_Tipo == 6 ) and Mis_Estado == 0 and Ronda_Activa ) or ( Mis_LargaRes == 0 and Res_N > 0 ) ) and HealthBars__Visible''')

a = ' v35o: vida de los jefes a 1,85 / 3.'
r(a, a + ' v35p: R entera, gotas hacia el jugador, maná 50, élites a la mitad, Q W E a 7, localizador de supervivientes.')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v35p: cambio de bytes', len(src.encode('latin-1')) - len(Path(sys.argv[1]).read_bytes()))
