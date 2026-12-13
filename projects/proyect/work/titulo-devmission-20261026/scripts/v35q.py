#!/usr/bin/env python3
"""v35q (09/12/2026), sobre v35p (y v35p-8, v35p-pistas; v35q-lan sale de v35p). Leon tras jugar:
- Música +15 % (91 -> 105 de 127).
- Supervivientes de la Misión Secreta repartidos entre los tramos (VP 3, Santuario 2, Torre 5); los que queden
  pasan al tramo nuevo.
- Menú de escenario: 120 s (la -pistas sigue con 600).
- LISTO: se puede quitar 3 veces por menú; después queda fijo.
- En el menú tras un mapa, barras y textos de la partida ocultos (también «Tiempo de compra»).
- Jefes inmunes a aturdir, congelar, empujar, jalar, levantar y arrastrar (Jefe_Inmune).
- Torre: portales de otros mapas (3 + tramo), 1 enemigo/s cada uno durante 10 s, luego otros; se cierran y sus
  enemigos mueren al caer los jefes de la wave (Ptl_*; grupo 1300).
- Los jefes salen con la mitad de los enemigos de la wave muertos (antes, con la wave vacía).
Uso: v35q.py ENTRADA.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v35p:' in src and 'v35q' not in src and len(sys.argv) == 3


def r(a, b, n=1):
    global src
    a = a.encode('utf-8').decode('latin-1')
    b = b.encode('utf-8').decode('latin-1')
    assert src.count(a) == n, (src.count(a), a[:120])
    src = src.replace(a, b)


# 1) Música.
r('    call SetSoundVolume(Ronda_TemaNuevo, 91)\n', '    call SetSoundVolume(Ronda_TemaNuevo, 105)  // v35q: +15 %\n')

# 2) Supervivientes por tramo.
r('''        set Res_Tramo = Tramo
        call Res_Crear10(Mis_LargaMeta - Mis_LargaProg)
''', '''        set Res_Tramo = Tramo
        // v35q: repartidos entre los tramos (su parte y los que queden de los anteriores).
        if Tramo_Hay() then
            call Res_Crear10(IMaxBJ(0, Mis_LargaMeta * ( Tramo + 1 ) / ( Tramo_Max() + 1 ) - Mis_LargaProg))
        else
            call Res_Crear10(Mis_LargaMeta - Mis_LargaProg)
        endif
''')

# 3) Menú 120 s, barras ocultas y LISTO con 3 cambios.
if '    set Men_Seg = 60\n' in src:
    r('    set Men_Seg = 60\n', '    set Men_Seg = 120  // v35q: 2 min\n')
else:
    assert '    set Men_Seg = 600\n' in src
r('''    set Men_Host = Men_Anfitrion()
    set Men_Enc = -1
''', '''    set Men_Host = Men_Anfitrion()
    set Men_Enc = -1
    // v35q: tras un mapa, sin barras ni textos de la partida durante el menú.
    if not Men_Primera then
        call HealthBarsSetVisible(false)
    endif
''')
r('''    call ResetToGameCamera(0)
    call Etapa_MontarEn()
''', '''    call ResetToGameCamera(0)
    call HealthBarsSetVisible(true)
    call Etapa_MontarEn()
''')
r('    local boolean shown= HealthBars__Visible and Ronda_Activa and not Shop_Open[p]\n',
  '    local boolean shown= HealthBars__Visible and Ronda_Activa and not Shop_Open[p] and not Men_On\n')
r('''        set Men_Voto[j] = -1
        set Men_Listo[j] = false
''', '''        set Men_Voto[j] = -1
        set Men_Listo[j] = false
        set Men_Quita[j] = 0
''')
r('''    set Men_Listo[p] = not Men_Listo[p]
    call UI_Click(p)
''', '''    // v35q: el LISTO se quita 3 veces como mucho; después queda fijo.
    if Men_Listo[p] then
        if Men_Quita[p] >= 3 then
            call DisplayTimedTextToPlayer(Player(p), 0., 0., 4., "|cffff8080LISTO fijo: ya lo quitaste 3 veces.|r")
            return
        endif
        set Men_Quita[p] = Men_Quita[p] + 1
        if Men_Quita[p] >= 3 then
            call DisplayTimedTextToPlayer(Player(p), 0., 0., 4., "|cffffcc00La próxima vez que marques LISTO quedará fijo.|r")
        else
            call DisplayTimedTextToPlayer(Player(p), 0., 0., 4., "|cffffcc00Puedes quitar LISTO " + I2S(3 - Men_Quita[p]) + " vez/veces más.|r")
        endif
    endif
    set Men_Listo[p] = not Men_Listo[p]
    call UI_Click(p)
''')

# Globales.
r('integer Gota_P = -1\n', '''integer Gota_P = -1
// v35q: veces que cada jugador quitó LISTO en este menú.
integer array Men_Quita
// v35q: portales de la Torre.
boolean Ptl_On = false
integer Ptl_N = 0
integer Ptl_K = 0
unit array Ptl_U
effect array Ptl_Fx
texttag array Ptl_Tt
integer array Ptl_Esc
real array Ptl_X
real array Ptl_Y
timer Ptl_Reloj = null
''')

# 4) Jefes inmunes.
r('''// Empujón de 5 pasos (0,15 s).''', '''// v35q: los jefes de la wave no se aturden, congelan, empujan, jalan, levantan ni arrastran.
function Jefe_Inmune takes unit u returns boolean
    return u != null and ( u == DevJefe or u == DevJefeB or u == DevJefeC )
endfunction

// Empujón de 5 pasos (0,15 s).''')
r('''    if Emp_N >= 128 or IsUnitType(u, UNIT_TYPE_STRUCTURE) then
        return
    endif
    set Emp_U[Emp_N] = u''', '''    if Emp_N >= 128 or IsUnitType(u, UNIT_TYPE_STRUCTURE) or Jefe_Inmune(u) then
        return
    endif
    set Emp_U[Emp_N] = u''')
r('''function Cop_Aturdir takes unit u, real s returns nothing
    local integer i = 0
    local integer k = R2I(s / 0.03)
''', '''function Cop_Aturdir takes unit u, real s returns nothing
    local integer i = 0
    local integer k = R2I(s / 0.03)
    if Jefe_Inmune(u) then
        return
    endif
''')
r('''        if s__GroundCollision_isTarget(u, src, o) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) then
            set dx = x - GetUnitX(u)''', '''        if s__GroundCollision_isTarget(u, src, o) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not Jefe_Inmune(u) then
            set dx = x - GetUnitX(u)''')
r('''    if GetWidgetLife(u) > 0.405 then
        set dx = GetUnitX(u) - Arr_X''', '''    if GetWidgetLife(u) > 0.405 and not Jefe_Inmune(u) then
        set dx = GetUnitX(u) - Arr_X''')
r('                if Cop_oTirar and ( IsUnitType(u, UNIT_TYPE_FLYING) or IsTerrainWalkable(qx, qy) ) then\n',
  '                if Cop_oTirar and not Jefe_Inmune(u) and ( IsUnitType(u, UNIT_TYPE_FLYING) or IsTerrainWalkable(qx, qy) ) then\n')
r('    if Kup_N >= 64 or IsUnitType(u, UNIT_TYPE_STRUCTURE) or IsUnitType(u, UNIT_TYPE_FLYING) then\n',
  '    if Kup_N >= 64 or IsUnitType(u, UNIT_TYPE_STRUCTURE) or IsUnitType(u, UNIT_TYPE_FLYING) or Jefe_Inmune(u) then\n')
r('''function Ink_Empujar takes unit u, real ang, real dist returns nothing
    local integer i = 0
    if IsUnitType(u, UNIT_TYPE_STRUCTURE) then''', '''function Ink_Empujar takes unit u, real ang, real dist returns nothing
    local integer i = 0
    if IsUnitType(u, UNIT_TYPE_STRUCTURE) or Jefe_Inmune(u) then''')
r('''    if Lev_N >= 128 or IsUnitType(u, UNIT_TYPE_STRUCTURE) then
        return
    endif
    set Lev_U[Lev_N] = u''', '''    if Lev_N >= 128 or IsUnitType(u, UNIT_TYPE_STRUCTURE) or Jefe_Inmune(u) then
        return
    endif
    set Lev_U[Lev_N] = u''')
r('''    if u == DevJefe or u == DevJefeB then
        set s = s * 0.5
    endif
    set k = R2I(s / 0.03)''', '''    // v35q: los jefes no se congelan (antes, la mitad).
    if Jefe_Inmune(u) then
        return
    endif
    set k = R2I(s / 0.03)''')
r('''            if u == DevJefe or u == DevJefeB then
                set paso = paso * 0.5
            endif''', '''            // v35q: la cadena no mueve a los jefes (antes, a la mitad).
            if Jefe_Inmune(u) then
                set paso = 0.
            endif''')
r('        if u != DevJefe and u != DevJefeB then\n', '        if not Jefe_Inmune(u) then\n')
r('''    if u != null then
        call SetUnitX(u, Ink_X[i])
        call SetUnitY(u, Ink_Y[i])''', '''    if u != null and not Jefe_Inmune(u) then
        call SetUnitX(u, Ink_X[i])
        call SetUnitY(u, Ink_Y[i])''')
r('''    if IsUnitType(u, UNIT_TYPE_FLYING) or IsTerrainWalkable(x, y) then
        call SetUnitX(u, x)''', '''    if ( IsUnitType(u, UNIT_TYPE_FLYING) or IsTerrainWalkable(x, y) ) and not Jefe_Inmune(u) then
        call SetUnitX(u, x)''')
r('if Sld_Ult == DevJefe or Sld_Ult == DevJefeB then', 'if Jefe_Inmune(Sld_Ult) then', 2)

# 5) Torre: portales.
r('''// v33j: al morir un jefe, sus llamadas:''', '''// v35q: portales de la Torre. Durante la wave y hasta que caen sus jefes: 3 portales (+1 por tramo) en puntos de
// aparición al azar, cada uno de otro mapa con su nombre encima; 1 enemigo por segundo cada uno durante 10 s y luego
// otros. Sus enemigos llevan el grupo 1300 (Rfz_Matar los mata al caer los jefes).
function Ptl_Quitar takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i >= Ptl_N
        if Ptl_Fx[i] != null then
            call DestroyEffect(Ptl_Fx[i])
            set Ptl_Fx[i] = null
        endif
        if Ptl_U[i] != null then
            call RemoveUnit(Ptl_U[i])
            set Ptl_U[i] = null
        endif
        if Ptl_Tt[i] != null then
            call DestroyTextTag(Ptl_Tt[i])
            set Ptl_Tt[i] = null
        endif
        set i = i + 1
    endloop
    set Ptl_N = 0
endfunction

function Ptl_Abrir takes nothing returns nothing
    local integer n = IMinBJ(7, 3 + Tramo)
    local integer intentos = 0
    local integer i
    local integer j
    local integer e
    local boolean ok
    local real x
    local real y
    call Ptl_Quitar()
    if DevWave_Marcas <= 0 then
        return
    endif
    loop
        exitwhen Ptl_N >= n or intentos > 80
        set intentos = intentos + 1
        set j = GetRandomInt(0, DevWave_Marcas - 1)
        set x = DevWave_MarcaX[j]
        set y = DevWave_MarcaY[j]
        set ok = true
        set i = 0
        loop
            exitwhen i >= Ptl_N or not ok
            if ( x - Ptl_X[i] ) * ( x - Ptl_X[i] ) + ( y - Ptl_Y[i] ) * ( y - Ptl_Y[i] ) < 160000. then
                set ok = false
            endif
            set i = i + 1
        endloop
        if ok or intentos > 60 then
            loop
                set e = GetRandomInt(0, 12)
                exitwhen e != 8
            endloop
            set Ptl_X[Ptl_N] = x
            set Ptl_Y[Ptl_N] = y
            set Ptl_Esc[Ptl_N] = e
            set s__UnitDex_Enabled = false
            set Ptl_U[Ptl_N] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'dumi', x, y, 0.)
            set s__UnitDex_Enabled = true
            call PauseUnit(Ptl_U[Ptl_N], true)
            call Esc_Pon(Ptl_U[Ptl_N], 0.35, 0.35, 0.35)
            call SetUnitTimeScale(Ptl_U[Ptl_N], 3.)
            set Ptl_Fx[Ptl_N] = AddSpecialEffectTarget("Doodads\\\\Cinematic\\\\ShimmeringPortal\\\\ShimmeringPortal.mdl", Ptl_U[Ptl_N], "origin")
            call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Undead\\\\DeathPact\\\\DeathPactTarget.mdl", x, y))
            set Ptl_Tt[Ptl_N] = CreateTextTag()
            call SetTextTagText(Ptl_Tt[Ptl_N], "|cffffcc00" + Esc_Nom[e] + "|r", 0.022)
            call SetTextTagPos(Ptl_Tt[Ptl_N], x - 4.5 * StringLength(Esc_Nom[e]), y, 260.)
            call SetTextTagPermanent(Ptl_Tt[Ptl_N], true)
            set Ptl_N = Ptl_N + 1
        endif
    endloop
endfunction

// Como s__Wave_registerExternalUnit, sin invocador: la unidad entra a la wave w.
function Ptl_Registrar takes integer w, unit u returns nothing
    local integer o = GetPlayerId(GetOwningPlayer(u))
    if w == 0 or s__Wave_isDestroyed[w] or HaveSavedInteger(Table___ht, (WaveByUnit), (GetHandleId(u))) then
        return
    endif
    if ( o >= 0 ) and ( o < WAVE_TRACKED_PLAYER_SLOTS ) then
        set s___Wave_activeByPlayer[s__Wave_activeByPlayer[w]+o]=s___Wave_activeByPlayer[s__Wave_activeByPlayer[w]+o] + 1
    endif
    set s__Wave_activeOnMap[w]=s__Wave_activeOnMap[w] + 1
    set s__Wave_totalToSpawn[w]=s__Wave_totalToSpawn[w] + 1
    set s__Wave_toKillRemaining[w]=s__Wave_toKillRemaining[w] + 1
    set s__Wave_totalUnits[w]=s__Wave_totalUnits[w] + 1
    set s__Wave_toKillUnitsRemaining[w]=s__Wave_toKillUnitsRemaining[w] + 1
    set s__Wave_activeUnits[w]=s__Wave_activeUnits[w] + 1
    call SaveInteger(Table___ht, (WaveExternalOwnerPidByUnit), (GetHandleId(u)), ( o))
    call s__Wave_registerWaveUnit(w,u , 0 , false , true)
endfunction

function Ptl_Sacar takes integer i returns nothing
    local integer w = Ronda_Wave
    local integer r = Raza
    local integer o
    local integer k
    local unit u
    if s__Wave_activeOnMap[w] >= 140 then
        return
    endif
    set o = DevWave_Dueno(w)
    if o < 0 then
        return
    endif
    set Raza = Raza_DeEsc(Ptl_Esc[i])
    set k = GetRandomInt(0, 9)
    set u = CreateUnit(Player(o), Raza_ComunId(k), Ptl_X[i] + GetRandomReal(-90., 90.), Ptl_Y[i] + GetRandomReal(-90., 90.), GetRandomReal(0., 360.))
    if u != null then
        call SaveInteger(DevWave_HT, GetHandleId(u), 0, DevWave_Azar())
        call RemoveSavedInteger(DevWave_HT, GetHandleId(u), 1)
        call RemoveSavedInteger(DevWave_HT, GetHandleId(u), 6)
        call SaveInteger(DevWave_HT, GetHandleId(u), 2, 0)
        call SaveInteger(DevWave_HT, GetHandleId(u), 3, 1300)
        set Por_Creando = true
        set Por_K = k
        call Ptl_Registrar(w, u)
        set Por_Creando = false
        call DevWave_Destino(Ptl_X[i], Ptl_Y[i])
        set Lanz_Choca = DevWave_LzC
        call Lanz_Empezar(u, DevWave_LzX, DevWave_LzY)
        set Lanz_Choca = false
    endif
    set Raza = r
    set u = null
endfunction

function Ptl_Tic takes nothing returns nothing
    local integer i = 0
    if not Ptl_On or Esc_Elegido != 13 or not Ronda_Activa then
        set Ptl_On = false
        call Ptl_Quitar()
        call PauseTimer(Ptl_Reloj)
        return
    endif
    if Ronda_Descanso or Ronda_Wave == 0 or not s__Wave_isOperational(Ronda_Wave) then
        return
    endif
    if Ptl_N == 0 or Ptl_K >= 10 then
        set Ptl_K = 0
        call Ptl_Abrir()
        return
    endif
    loop
        exitwhen i >= Ptl_N
        call Ptl_Sacar(i)
        set i = i + 1
    endloop
    set Ptl_K = Ptl_K + 1
endfunction

function Ptl_Empezar takes nothing returns nothing
    if Esc_Elegido != 13 then
        return
    endif
    set Ptl_On = true
    set Ptl_K = 10
    if Ptl_Reloj == null then
        set Ptl_Reloj = CreateTimer()
    endif
    call TimerStart(Ptl_Reloj, 1., true, function Ptl_Tic)
endfunction

// v33j: al morir un jefe, sus llamadas:''')
r('''    set Racha_OlaId = Racha_OlaId + 1
    call Racha_Sonar("war3mapImported\\\\KZ_LetsGetItOn.mp3")
''', '''    set Racha_OlaId = Racha_OlaId + 1
    call Racha_Sonar("war3mapImported\\\\KZ_LetsGetItOn.mp3")
    call ExecuteFunc("Ptl_Empezar")  // v35q
''', 2)
r('''        if Ola_JefesMuertos >= Jefe_NJ() then
''', '''        if Ola_JefesMuertos >= Jefe_NJ() then
            // v35q: se cierran los portales de la Torre y mueren sus enemigos.
            if Ptl_On then
                set Ptl_On = false
                call Ptl_Quitar()
                call Rfz_Matar(1300, 1400)
            endif
''')

# 6) Jefes a la mitad de la wave.
r('''                if not Jefe_Libre and ( s__WaveSlot_killGate[s] <= Jefe_Pend and s__WaveSlot_killGate[s] > Jefe_Pend - Jefe_NJ() ) and Ola_Limpia(this) then''',
  '''                // v35q: con la mitad de los enemigos de la wave muertos (o la wave vacía).
                if not Jefe_Libre and ( s__WaveSlot_killGate[s] <= Jefe_Pend and s__WaveSlot_killGate[s] > Jefe_Pend - Jefe_NJ() ) and ( Ola_Limpia(this) or ( Fase_Total > 0 and Fase_Muertos * 2 >= Fase_Total ) ) then''')
r('            // v33j: sin salida a la mitad; los jefes esperan a que no quede ningún enemigo (Ola_Limpia).\n',
  '            // v33j: sin salida a la mitad (Ola_Limpia). v35q: otra vez a la mitad (Ola_Limpia o Fase_Muertos).\n')

a = ' v35p: R entera, gotas hacia el jugador, maná 50, élites a la mitad, Q W E a 7, localizador de supervivientes.'
r(a, a + ' v35q: música 105, supervivientes por tramo, menú 120 s, LISTO 3 veces, jefes inmunes, portales en la Torre, jefes a la mitad.')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v35q: cambio de bytes', len(src.encode('latin-1')) - len(Path(sys.argv[1]).read_bytes()))
