"""v33j (07/12/2026), sobre v33i. Pedidos de Leon antes de la prueba general:
- Presentación de jefes: el efecto va en 'upjE' (copia de 'dumi' con inclinación máxima 0, objetos_v33j.py); 'dumi' es un
  soldado de a pie y se inclinaba con el terreno.
- Subfusil +25 % de daño (todas sus tiers).
- Armas MVP: la MVP 150 %, la otra 125 %, el resto (y el cuchillo) 100 % (antes 250 / 100 / 50 %).
- «Entendido» entre mapas: también los botones 50 y 52 de esa fila y aviso rojo de depuración con la zona pulsada.
- Misiones: la muestra antes de la wave dura la mitad (17 -> 8,5 s; la wave empieza antes).
- Jefes: salen al no quedar ningún enemigo de la wave (antes a la mitad de los comunes).
- Al morir un jefe mueren en cola (25 por segundo) sus refuerzos: A sus élites (1100+k), B sus comunes (800-899); lo que
  faltaba por salir de esas llamadas se cancela.
- Enemigos lejos (> 2600 del héroe más cercano) corren a 522 hasta entrar a 2000; luego vuelven a su velocidad.
Uso: v33j.py J_ENTRADA J_SALIDA [--tienda]   (--tienda: prueba que va a «Tus mejoras» y listos en vez de la wave 1)
"""
import re
import sys
from pathlib import Path

J_IN, J_OUT = sys.argv[1:3]
TIENDA = '--tienda' in sys.argv
src = Path(J_IN).read_text(encoding='latin-1')


def L(s):
    return s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, n=1):
    global src
    viejo, nuevo = L(viejo), L(nuevo)
    assert src.count(viejo) == n, (src.count(viejo), viejo[:100])
    src = src.replace(viejo, nuevo)


# ---- globales ----
cambia('\nendglobals', '''
// v33j
unit array Rfz_U
integer Rfz_I = 0
integer Rfz_N = 0
timer Rfz_Reloj = null
group Lej_G = null
hashtable Lej_HT = InitHashtable()
boolean Prueba_Tienda = %s
boolean Prueba_TiendaHecha = false
endglobals''' % ('true' if TIENDA else 'false'))

# ---- presentación de jefes sin inclinación ----
cambia("set JefePres_U = CreateUnit(CAMERA_DUMMY_PLAYER, 'dumi', 0., 0., 270.)",
       "set JefePres_U = CreateUnit(CAMERA_DUMMY_PLAYER, 'upjE', 0., 0., 270.)  // v33j: sin inclinación del terreno")
cambia("    call RemoveUnit(CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'dumi', 0., 0., 0.))\n",
       "    call RemoveUnit(CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'dumi', 0., 0., 0.))\n"
       "    call RemoveUnit(CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'upjE', 0., 0., 0.))\n")

# ---- subfusil +25 % ----
i = src.index(L('// v30p: otra vez todas las tiers con el daño de la T1'))
j = src.index('    endloop\n', i) + len('    endloop\n')
src = src[:j] + L('''    // v33j: subfusil +25 % (Leon).
    set i = 7
    loop
        exitwhen i > 13
        set Arm_Dano[i] = Arm_Dano[i] * 1.25
        set i = i + 1
    endloop
''') + src[j:]

# ---- armas MVP 150 / 125 / 100 ----
cambia('// Armas MVP de p para la wave: una +135 %, otra 100 %, el resto -50 %; el cuchillo (5) siempre 100 %.',
       '// Armas MVP de p para la wave. v33j: una 150 %, otra 125 %, el resto y el cuchillo 100 % (Leon).')
cambia('    set Arm_MvpD[p * 7 + l[a]] = 1.5\n', '    set Arm_MvpD[p * 7 + l[a]] = 0.5\n')
cambia('''        set Mvp_Lista[p * 6 + 1] = l[b]
        set c = 2''', '''        set Mvp_Lista[p * 6 + 1] = l[b]
        set Arm_MvpD[p * 7 + l[b]] = 0.25
        set c = 2''')
cambia('            set Arm_MvpD[p * 7 + l[i]] = -0.5\n', '            set Arm_MvpD[p * 7 + l[i]] = 0.\n')
cambia('call ArmK_Pon(p * 3, "|cffffcc00MVP +150 %|r|n" + Cat_Uno[c], tam)',
       'call ArmK_Pon(p * 3, "|cffffcc00MVP 150 %|r|n" + Cat_Uno[c], tam)')
cambia('''        set s = "Cuchillo"
        if n > 1 then
            set c = Mvp_Lista[p * 6 + 1]
            set s = Cat_Uno[c] + ", cuchillo"
        endif
        call ArmK_Pon(p * 3 + 1, "|cffe8e8e8Normal 100 %|r|n" + s, tam)''', '''        if n > 1 then
            set c = Mvp_Lista[p * 6 + 1]
            call ArmK_Pon(p * 3 + 1, "|cffe8e8e8Segunda 125 %|r|n" + Cat_Uno[c], tam)
        else
            call ArmK_Pon(p * 3 + 1, "|cffe8e8e8Normal 100 %|r|nCuchillo", tam)
        endif''')
cambia('call ArmK_Pon(p * 3 + 2, "|cffa0a0a0Resto 50 %|r|n" + Chat_Partir(s, 40, 0), tam)',
       'call ArmK_Pon(p * 3 + 2, "|cffa0a0a0Resto 100 %|r|n" + Chat_Partir(s + ", cuchillo", 40, 0), tam)')

# ---- Entendido entre mapas ----
cambia('''    if Lst_On then
        if k == 51 then
            call Lst_Entrar(p, true)
        endif
        return
    endif''', '''    if Lst_On then
        // v33j: depuración (Leon: Entendido no se podía pulsar); también los botones vecinos de esa fila.
        call DisplayTimedTextToPlayer(Player(p), 0., 0., 6., "|cffff2020Clic en zona " + I2S(k) + "|r")
        if k >= 50 and k <= 52 then
            call Lst_Entrar(p, true)
        endif
        return
    endif''')

# ---- misiones a la mitad ----
cambia('return TimerGetElapsed(s__RapidPair_clock) - Mis_PreT < 17.', 'return TimerGetElapsed(s__RapidPair_clock) - Mis_PreT < 8.5')
cambia('call TimerStart(CreateTimer(), 17., false, function Ola_SeguirFin)', 'call TimerStart(CreateTimer(), 8.5, false, function Ola_SeguirFin)  // v33j: 17 -> 8,5')
cambia('call TimerStart(CreateTimer(), 17., false, function Ronda_LanzarFin)', 'call TimerStart(CreateTimer(), 8.5, false, function Ronda_LanzarFin)  // v33j: 17 -> 8,5')

# ---- jefes al no quedar enemigos ----
cambia('''                if s != 0 and s__WaveSlot_slotGroupId[s] >= 700 and s__WaveSlot_slotGroupId[s] < 800 and ( s__WaveSlot_remaining[s] > 0 or s__WaveSlot_active[s] > 0 ) then''',
       '''                // v33j: ningún enemigo de la wave (no sólo los comunes 700-799).
                if s != 0 and not s__WaveSlot_isBoss[s] and ( s__WaveSlot_remaining[s] > 0 or s__WaveSlot_active[s] > 0 ) then''')
cambia('''            // v27l: también en Rush a la mitad (Leon; v27e esperaba a todas).
            if Fase_Muertos * 2 > Fase_Total then
                set Jefe_Libre=true
            endif
''', '''            // v33j: sin salida a la mitad; los jefes esperan a que no quede ningún enemigo (Ola_Limpia).
''')

# ---- refuerzos del jefe y enemigos lejanos ----
cambia('function DevJefe_Muere takes nothing returns nothing\n', '''// v33j: al morir un jefe, sus llamadas: lo que falta por salir se cancela y los vivos mueren en cola (Rfz_Tic).
function Rfz_Tic takes nothing returns nothing
    local unit u
    loop
        exitwhen Rfz_I >= Rfz_N
        set u = Rfz_U[Rfz_I]
        set Rfz_U[Rfz_I] = null
        set Rfz_I = Rfz_I + 1
        if u != null and GetWidgetLife(u) > 0.405 then
            call KillUnit(u)
            set u = null
            return
        endif
    endloop
    set Rfz_I = 0
    set Rfz_N = 0
    call PauseTimer(Rfz_Reloj)
    set u = null
endfunction

function Rfz_Matar takes integer g0, integer g1 returns nothing
    local integer i = 0
    local integer s
    local integer k
    local integer o = WAVE_DEFAULT_OWNER_MIN
    local group g = CreateGroup()
    local unit u
    if Ronda_Wave != 0 and not s__Wave_isDestroyed[Ronda_Wave] then
        loop
            exitwhen i >= s__Wave_slotCount[Ronda_Wave]
            set s = s___Wave_slots[s__Wave_slots[Ronda_Wave] + i]
            if s != 0 and not s__WaveSlot_isBoss[s] and s__WaveSlot_slotGroupId[s] >= g0 and s__WaveSlot_slotGroupId[s] < g1 then
                call s__Wave_cancelSlotRemaining(Ronda_Wave, s)
            endif
            set i = i + 1
        endloop
        call s__Wave_clampCoreCounters(Ronda_Wave)
    endif
    if Rfz_I >= Rfz_N then
        set Rfz_I = 0
        set Rfz_N = 0
    endif
    loop
        exitwhen o > WAVE_DEFAULT_OWNER_MAX
        call GroupEnumUnitsOfPlayer(g, Player(o), null)
        loop
            set u = FirstOfGroup(g)
            exitwhen u == null
            call GroupRemoveUnit(g, u)
            if GetWidgetLife(u) > 0.405 and HaveSavedInteger(DevWave_HT, GetHandleId(u), 3) and Rfz_N < 8000 then
                set k = LoadInteger(DevWave_HT, GetHandleId(u), 3)
                if k >= g0 and k < g1 then
                    set Rfz_U[Rfz_N] = u
                    set Rfz_N = Rfz_N + 1
                endif
            endif
        endloop
        set o = o + 1
    endloop
    call DestroyGroup(g)
    set g = null
    if Rfz_N > Rfz_I then
        if Rfz_Reloj == null then
            set Rfz_Reloj = CreateTimer()
        endif
        call TimerStart(Rfz_Reloj, 0.04, true, function Rfz_Tic)
    endif
endfunction

// v33j: enemigos de la wave a más de 2600 del héroe vivo más cercano corren a 522; al entrar a 2000 recuperan su
// velocidad (guardada en Lej_HT, que DevFuego_Muere limpia).
function Lej_Tic takes nothing returns nothing
    local integer o = WAVE_DEFAULT_OWNER_MIN
    local integer p
    local integer h
    local unit u
    local real x
    local real y
    local real dx
    local real dy
    local real d
    local real m
    if Lej_G == null then
        set Lej_G = CreateGroup()
    endif
    loop
        exitwhen o > WAVE_DEFAULT_OWNER_MAX
        call GroupEnumUnitsOfPlayer(Lej_G, Player(o), null)
        loop
            set u = FirstOfGroup(Lej_G)
            exitwhen u == null
            call GroupRemoveUnit(Lej_G, u)
            set h = GetHandleId(u)
            if GetWidgetLife(u) > 0.405 and HaveSavedInteger(DevWave_HT, h, 3) and GetUnitDefaultMoveSpeed(u) > 0. then
                set x = GetUnitX(u)
                set y = GetUnitY(u)
                set m = -1.
                set p = 0
                loop
                    exitwhen p > 7
                    if Game_On[p] and Game_Hero[p] != null and GetWidgetLife(Game_Hero[p]) > 0.405 then
                        set dx = GetUnitX(Game_Hero[p]) - x
                        set dy = GetUnitY(Game_Hero[p]) - y
                        set d = dx * dx + dy * dy
                        if m < 0. or d < m then
                            set m = d
                        endif
                    endif
                    set p = p + 1
                endloop
                if m >= 0. then
                    if HaveSavedReal(Lej_HT, h, 0) then
                        if m <= 4000000. then
                            call SetUnitMoveSpeed(u, LoadReal(Lej_HT, h, 0))
                            call RemoveSavedReal(Lej_HT, h, 0)
                        endif
                    elseif m > 6760000. then
                        call SaveReal(Lej_HT, h, 0, GetUnitMoveSpeed(u))
                        call SetUnitMoveSpeed(u, 522.)
                    endif
                endif
            endif
        endloop
        set o = o + 1
    endloop
endfunction

function DevJefe_Muere takes nothing returns nothing
''')
cambia('''        if a then
            call DevJefe_Limpiar()
        else
            call DevJefeB_Limpiar()
        endif
        // v27e: muertos los dos''', '''        if a then
            call DevJefe_Limpiar()
            // v33j: mueren sus élites llamadas.
            call Rfz_Matar(1100, 1200)
        else
            call DevJefeB_Limpiar()
            // v33j: mueren sus refuerzos.
            call Rfz_Matar(800, 900)
        endif
        // v27e: muertos los dos''')
cambia('''function DevFuego_Muere takes nothing returns nothing
    local integer h= GetHandleId(GetWaveEventUnit())
    local integer g
''', '''function DevFuego_Muere takes nothing returns nothing
    local integer h= GetHandleId(GetWaveEventUnit())
    local integer g
    // v33j: velocidad guardada por Lej_Tic.
    call RemoveSavedReal(Lej_HT, h, 0)
''')
cambia('''    set Shop_Hit = CreateTrigger()
    call TriggerAddAction(Shop_Hit, function Shop_Clic)
''', '''    set Shop_Hit = CreateTrigger()
    call TriggerAddAction(Shop_Hit, function Shop_Clic)
    // v33j: enemigos lejanos a velocidad máxima.
    call TimerStart(CreateTimer(), 0.5, true, function Lej_Tic)
''')

# ---- prueba de tienda ----
cambia('''function Ronda_Lanzar__0 takes nothing returns nothing
''', '''function Ronda_Lanzar__0 takes nothing returns nothing
        // v33j: prueba de tienda: en vez de la wave 1, el descanso entre mapas («Tus mejoras» y listos).
        if Prueba_Tienda and not Prueba_TiendaHecha then
            set Prueba_TiendaHecha = true
            call ExecuteFunc("Cua_Sortear")
            set Ronda_Fase = 2
            set Ronda_Descanso = true
            call ExecuteFunc("Ronda_DescansoEmpezar")
            return
        endif
''')
Path(J_OUT).write_text(src, encoding='latin-1')
print('v33j ok', '(tienda)' if TIENDA else '')
