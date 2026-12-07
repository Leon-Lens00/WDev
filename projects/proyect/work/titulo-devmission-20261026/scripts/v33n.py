#!/usr/bin/env python3
"""v33n (07/12/2026), sobre v33m: pedidos de Leon tras jugar v33m 2 h sin cierre.

- Iconos de jefe: Hud_EscTipo tenía la escala 0,5 sólo hasta 'yi89'; las razas 9 (ESD, 'yi90'-'yi99') y 10-13
  ('yiA0'-'yiD9', Raza_Off) salían a escala 1 (grandes desde el bosque). Se añaden.
- Pozo del Sol (VP): invulnerable y neutral hasta el tramo del centro (Tramo 2); allí pasa al primer jugador, se puede
  atacar (cada golpe enemigo le quita el 0,4 % de su vida máxima, como Pro_Golpe con el 1 %; el daño que no es de la
  oleada se devuelve con Jefe_Resiste), es blanco de la IA de oleadas y avisa a la mitad y al 25 %. Si cae, derrota.
  Al acabar VP (Pozo_Dorar) vuelve a ser invulnerable y neutral. Sin Aloc en el w3u (objetos_v33n.py).
- Muestras Evo y cristales (Bolsa_Soltar): si caen en agua profunda u otro sitio sin paso a pie, un objeto creado allí
  ('ches') da el punto transitable más cercano (el motor lo mueve) y la bolsa sale en ese punto. Radio de recogida
  160 -> 250 (más el imán).
- Overcraft: sus puertas (destructibles 'Bo04', 'Bo05', 'Bo07' y 'Bo08', las que abre el script original con
  ModifyGateBJ) se abren al empezar la partida (muerte + "death alternate", como ModifyGateBJ).
- Indicadores: misión (Obj_Ico) y muestras (Mue_Ico) creaban 5 piezas por jugador y usaban 1; ahora una, como la caza
  (Caz_Ico). Las tres llevan su esfera como efecto pegado (Esf_Ruta/Esf_Ver).
- Torre: decorado como el mapa original (torre_v33n.py) en el tramo actual, al entrar en la Torre y en cada cambio de
  tramo (en negro, Tramo_Mover); se quita el del tramo anterior. Puertas con su ciclo (Tor_Tic cada 0,25 s).
Uso: v33n.py ENTRADA_V33M.j SALIDA.j TORRE.j (salida de torre_v33n.py)
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'Chr_Aparece' in src and 'Tor_Entrar' not in src
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
torre = Path(sys.argv[3]).read_text('latin-1')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


# ---- globales
cambia('\nendglobals\n', '''
// v33n: Pozo del Sol defendible, puertas de Overcraft y decorado de la Torre.
boolean Pozo_Def = false
boolean Pozo_Av50 = false
boolean Pozo_Av25 = false
trigger Pozo_Trg = null
boolean Ovc_Hecho = false
destructable array Tor_D
integer Tor_N = 0
destructable array Tor_PV
integer array Tor_PB
integer array Tor_PBN
real array Tor_PInt
real array Tor_PEsp
boolean array Tor_PUna
boolean array Tor_PAb
integer Tor_PN = 0
destructable array Tor_B
integer Tor_BN = 0
integer Tor_T = -1
timer Tor_Reloj = null
endglobals
''')

# ---- iconos de jefe de las razas 9 y 10-13
nuevos = ''.join("    call SaveReal(UI_HT, 3, 'yi%s%d', 0.5)\n" % (c, k) for c in '9ABCD' for k in range(10))
cambia("    call SaveReal(UI_HT, 3, 'yi89', 0.5)\n",
       "    call SaveReal(UI_HT, 3, 'yi89', 0.5)\n"
       "    // v33n: iconos de jefe de la raza 9 y de las razas 10-13 (Raza_Off: 'yiA0'-'yiD9'); salían a escala 1.\n"
       + nuevos)

# ---- Pozo del Sol defendible
cambia('''// Al acabar la última tanda: su color de siempre (Stand: agua azul y partículas doradas).
function Pozo_Dorar takes nothing returns nothing
    if Pozo_U == null then
        return
    endif
''', '''// v33n: en el tramo del centro, cada golpe enemigo quita el 0,4 % de la vida máxima (aguanta 250); el daño que no es
// de la oleada no cuenta (Jefe_Resiste). Avisos a la mitad y al 25 %.
function Pozo_Golpe takes nothing returns nothing
    local unit u = GetTriggerUnit()
    local real d = GetEventDamage()
    local real mx = GetUnitState(u, UNIT_STATE_MAX_LIFE)
    local real m = mx * 0.004
    local integer k = GetPlayerId(GetOwningPlayer(GetEventDamageSource()))
    local real v
    local integer p = 0
    local string s = null
    if u != Pozo_U or not Pozo_Def or d <= 0. or GetWidgetLife(u) <= 0.405 then
        set u = null
        return
    endif
    if k < WAVE_DEFAULT_OWNER_MIN or k > WAVE_DEFAULT_OWNER_MAX then
        call Jefe_Resiste(u, d)
        set u = null
        return
    elseif d > m then
        call Jefe_Resiste(u, d - m)
    elseif GetWidgetLife(u) - ( m - d ) > 0.405 then
        call SetWidgetLife(u, GetWidgetLife(u) - ( m - d ))
    endif
    set v = ( GetWidgetLife(u) - RMinBJ(d, m) ) / RMaxBJ(1., mx)
    if v <= 0.25 and not Pozo_Av25 then
        set Pozo_Av25 = true
        set Pozo_Av50 = true
        set s = "|cffff5050¡El Pozo del Sol está a punto de caer!|r"
    elseif v <= 0.5 and not Pozo_Av50 then
        set Pozo_Av50 = true
        set s = "|cffffcc00El Pozo del Sol ha perdido la mitad de su vida.|r"
    endif
    if s != null then
        loop
            exitwhen p > 11
            if Game_On[p] and GetPlayerController(Player(p)) == MAP_CONTROL_USER then
                call Chat_Aviso(Player(p), 6., s)
            endif
            set p = p + 1
        endloop
    endif
    set u = null
endfunction

// v33n: si cae el Pozo del Sol, se pierde la partida (como Vidas_Derrota, sin esperar a las vidas).
function Pozo_Muere takes nothing returns nothing
    local integer p = 0
    if GetTriggerUnit() != Pozo_U or not Pozo_Def then
        return
    endif
    set Pozo_Def = false
    set Vidas_Perdida = true
    call Ronda_TemaParar()
    loop
        exitwhen p > 11
        if GetPlayerSlotState(Player(p)) == PLAYER_SLOT_STATE_PLAYING and GetPlayerController(Player(p)) == MAP_CONTROL_USER then
            call CustomDefeatBJ(Player(p), "El Pozo del Sol ha caído")
        endif
        set p = p + 1
    endloop
endfunction

// v33n: desde Tramo_Entrar al llegar al centro de VP (Tramo 2): pasa al primer jugador y se puede atacar.
function Pozo_Defender takes nothing returns nothing
    local integer p = 0
    local trigger t
    if Pozo_U == null or Pozo_Def or not UnitAlive(Pozo_U) then
        return
    endif
    loop
        exitwhen p > 7 or Game_On[p]
        set p = p + 1
    endloop
    if p > 7 then
        return
    endif
    set Pozo_Def = true
    set Pozo_Av50 = false
    set Pozo_Av25 = false
    call SetUnitOwner(Pozo_U, Player(p), false)
    call UnitRemoveAbility(Pozo_U, 'Avul')
    call SetUnitInvulnerable(Pozo_U, false)
    call SetWidgetLife(Pozo_U, GetUnitState(Pozo_U, UNIT_STATE_MAX_LIFE))
    if Pozo_Trg == null then
        set Pozo_Trg = CreateTrigger()
        call TriggerRegisterUnitEvent(Pozo_Trg, Pozo_U, EVENT_UNIT_DAMAGED)
        call TriggerAddAction(Pozo_Trg, function Pozo_Golpe)
        set t = CreateTrigger()
        call TriggerRegisterUnitEvent(t, Pozo_U, EVENT_UNIT_DEATH)
        call TriggerAddAction(t, function Pozo_Muere)
        set t = null
    endif
    call WaveAIRegisterTarget(Pozo_U)
endfunction

// v33n: al acabar VP, otra vez invulnerable y neutral.
function Pozo_Soltar takes nothing returns nothing
    if Pozo_U == null or not Pozo_Def then
        return
    endif
    set Pozo_Def = false
    call WaveAIUnregisterTarget(Pozo_U)
    call SetUnitInvulnerable(Pozo_U, true)
    call SetUnitOwner(Pozo_U, Player(PLAYER_NEUTRAL_PASSIVE), false)
endfunction

// Al acabar la última tanda: su color de siempre (Stand: agua azul y partículas doradas).
function Pozo_Dorar takes nothing returns nothing
    if Pozo_U == null then
        return
    endif
    call Pozo_Soltar()
''')
cambia('''    if Esc_Elegido == 3 and Tramo == 2 then
        set s = "|cffffcc00Centro de la aldea: protege el Pozo del Sol.|r"
''', '''    if Esc_Elegido == 3 and Tramo == 2 then
        set s = "|cffffcc00Centro de la aldea: protege el Pozo del Sol.|r"
        // v33n: desde aquí el Pozo se puede atacar; si cae, derrota.
        call Pozo_Defender()
''')

# ---- muestras en agua profunda y radio de recogida
cambia('''    local integer id = 'nbg0' + tipo
    local integer k = -1
    if Bolsa_N >= 60 or Bolsa_C <= 0 then''', '''    local integer id = 'nbg0' + tipo
    local integer k = -1
    local item it
    if Bolsa_N >= 60 or Bolsa_C <= 0 then''')
cambia('''    set Bolsa_U[Bolsa_N] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), id, x, y, GetRandomReal(0., 360.))
''', '''    // v33n: en agua profunda (o donde no se llega a pie), al punto transitable más cercano: el motor mueve allí el objeto.
    if IsTerrainPathable(x, y, PATHING_TYPE_WALKABILITY) then
        set it = CreateItem('ches', x, y)
        set x = GetItemX(it)
        set y = GetItemY(it)
        call RemoveItem(it)
        set it = null
    endif
    set Bolsa_U[Bolsa_N] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), id, x, y, GetRandomReal(0., 360.))
''')
cambia('if dx * dx + dy * dy <= (160. + Her_Iman[p]) * (160. + Her_Iman[p]) then',
       'if dx * dx + dy * dy <= (250. + Her_Iman[p]) * (250. + Her_Iman[p]) then')

# ---- indicadores de una sola pieza
for arr in ('Obj_Ico', 'Mue_Ico'):
    cambia('''    set i = 1
    loop
        exitwhen i > 4
        if not Hud_Oculto(%s[p * 6 + i]) then
            call Hud_Ver(%s[p * 6 + i], false)
            call Esf_Ver(%s[p * 6 + i], false)
        endif
        set i = i + 1
    endloop
''' % (arr, arr, arr), '    // v33n: una sola pieza por jugador (%s[p * 6]).\n' % arr)
cambia('''        set k = 0
        loop
            exitwhen k > 4
            set Obj_Ico[p * 6 + k] = Punt_Pieza(''', '''        // v33n: una pieza de misión y una de muestras por jugador (antes 5 de cada, sólo se usaba la primera).
        set k = 0
        loop
            exitwhen k > 0
            set Obj_Ico[p * 6 + k] = Punt_Pieza(''')
cambia('''        set k = 0
        loop
            exitwhen k > 4
            set Obj_IcoK[p * 6 + k] = 0''', '''        set k = 0
        loop
            exitwhen k > 0
            set Obj_IcoK[p * 6 + k] = 0''')

# ---- Overcraft y Torre (antes de Tramo_Entrar)
cambia('function Tramo_Entrar takes nothing returns nothing\n', '''// v33n: puertas de Overcraft abiertas desde el principio (las que abre su script original con ModifyGateBJ).
function Ovc_Puerta takes nothing returns nothing
    local destructable d = GetEnumDestructable()
    local integer id = GetDestructableTypeId(d)
    if id == 'Bo04' or id == 'Bo05' or id == 'Bo07' or id == 'Bo08' then
        call SetDestructableInvulnerable(d, false)
        call KillDestructable(d)
        call SetDestructableAnimation(d, "death alternate")
    endif
    set d = null
endfunction

function Ovc_Puertas takes nothing returns nothing
    local rect r
    if Ovc_Hecho then
        return
    endif
    set Ovc_Hecho = true
    set r = Rect(5800., 16000., 16600., 27000.)
    call EnumDestructablesInRect(r, null, function Ovc_Puerta)
    call RemoveRect(r)
    set r = null
endfunction

// v33n: pieza del decorado de la Torre (destructible invulnerable, sin selección; su paso frena a héroes y enemigos).
function Tor_P takes integer id, real x, real y, real f, real s returns nothing
    set Tor_D[Tor_N] = CreateDestructable(id, x, y, f, s, 0)
    call SetDestructableInvulnerable(Tor_D[Tor_N], true)
    set Tor_N = Tor_N + 1
endfunction

// v33n: abre (muere, "death alternate", sin paso) o cierra una puerta de la Torre con sus bloqueadores 'YTpc'.
function Tor_Abrir takes integer i, boolean b returns nothing
    local integer k = Tor_PB[i]
    local destructable d = Tor_PV[i]
    set Tor_PAb[i] = b
    call SetDestructableInvulnerable(d, false)
    if b then
        call KillDestructable(d)
        call SetDestructableAnimation(d, "death alternate")
    else
        call DestructableRestoreLife(d, GetDestructableMaxLife(d), true)
        call SetDestructableAnimation(d, "stand")
    endif
    call SetDestructableInvulnerable(d, true)
    loop
        exitwhen k >= Tor_PB[i] + Tor_PBN[i]
        set d = Tor_B[k]
        call SetDestructableInvulnerable(d, false)
        if b then
            call KillDestructable(d)
        else
            call DestructableRestoreLife(d, GetDestructableMaxLife(d), false)
        endif
        call SetDestructableInvulnerable(d, true)
        set k = k + 1
    endloop
    set d = null
endfunction

// v33n: puerta del generador del original (Gate): pieza sin paso y bloqueadores cada 128 a lo largo del hueco.
// Ciclo: intervalo, una vez, simultáneas (espera el intervalo) o intercaladas (espera al azar), abierta al empezar.
function Tor_Puerta takes integer id, real x, real y, real f, real w, real inter, boolean una, boolean sim, boolean ab returns nothing
    local integer n = IMaxBJ(1, IMinBJ(20, R2I(( w + 64. ) / 128.)))
    local real a = ( f + 90. ) * bj_DEGTORAD
    local real o = - I2R(n - 1) * 64.
    local integer i = Tor_PN
    set Tor_PV[i] = CreateDestructable(id, x, y, f, 1., 0)
    call SetDestructableInvulnerable(Tor_PV[i], true)
    set Tor_PB[i] = Tor_BN
    set Tor_PBN[i] = n
    loop
        exitwhen n <= 0
        set Tor_B[Tor_BN] = CreateDestructable('YTpc', x + o * Cos(a), y + o * Sin(a), 270., 1., 0)
        call SetDestructableInvulnerable(Tor_B[Tor_BN], true)
        set Tor_BN = Tor_BN + 1
        set o = o + 128.
        set n = n - 1
    endloop
    set Tor_PInt[i] = inter
    set Tor_PUna[i] = una
    set Tor_PAb[i] = false
    set Tor_PN = Tor_PN + 1
    if ab then
        call Tor_Abrir(i, true)
    endif
    if inter <= 0. then
        set Tor_PEsp[i] = 0.
    elseif sim then
        set Tor_PEsp[i] = inter
    else
        set Tor_PEsp[i] = GetRandomReal(0.1, inter)
    endif
endfunction

function Tor_Tic takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i >= Tor_PN
        if Tor_PInt[i] > 0. then
            set Tor_PEsp[i] = Tor_PEsp[i] - 0.25
            if Tor_PEsp[i] <= 0. then
                call Tor_Abrir(i, not Tor_PAb[i])
                if Tor_PUna[i] then
                    set Tor_PInt[i] = 0.
                else
                    set Tor_PEsp[i] = Tor_PInt[i]
                endif
            endif
        endif
        set i = i + 1
    endloop
endfunction

''' + torre + '''
// v33n: el decorado del tramo actual de la Torre; quita el del anterior. Al entrar en la Torre y en Tramo_Mover.
function Tor_Entrar takes nothing returns nothing
    local integer t = Tramo_Base() + Tramo
    local integer i = 0
    if t == Tor_T then
        return
    endif
    loop
        exitwhen i >= Tor_N
        call RemoveDestructable(Tor_D[i])
        set Tor_D[i] = null
        set i = i + 1
    endloop
    set i = 0
    loop
        exitwhen i >= Tor_PN
        call RemoveDestructable(Tor_PV[i])
        set Tor_PV[i] = null
        set Tor_PInt[i] = 0.
        set i = i + 1
    endloop
    set i = 0
    loop
        exitwhen i >= Tor_BN
        call RemoveDestructable(Tor_B[i])
        set Tor_B[i] = null
        set i = i + 1
    endloop
    set Tor_N = 0
    set Tor_PN = 0
    set Tor_BN = 0
    set Tor_T = t
    call Tor_Deco(t)
    if Tor_Reloj == null then
        set Tor_Reloj = CreateTimer()
        call TimerStart(Tor_Reloj, 0.25, true, function Tor_Tic)
    endif
endfunction

function Tramo_Entrar takes nothing returns nothing
''')
cambia('''    if e == 3 then
        call Pozo_Crear()
    endif
''', '''    if e == 3 then
        call Pozo_Crear()
    endif
    // v33n: Overcraft con sus puertas abiertas; la Torre con el decorado de su primer tramo.
    call Ovc_Puertas()
    if e == 13 then
        call Tor_Entrar()
    endif
''', 2)
cambia('''    set t = Tramo_Base() + Tramo
    call DevWave_Marcadores()
''', '''    set t = Tramo_Base() + Tramo
    // v33n: decorado del tramo nuevo de la Torre, en negro y antes de mover a los héroes.
    if Esc_Elegido == 13 then
        call Tor_Entrar()
    endif
    call DevWave_Marcadores()
''')

# 'yiD9' en la tabla y en su comentario.
assert src.count("'yiD9'") == 2 and len(re.findall(r'^function Tor_Deco\d+ takes', src, re.M)) == 5
out = src.replace('\n', '\r\n') if crlf else src
Path(sys.argv[2]).write_bytes(out.encode('latin-1'))
print('v33n listo:', Path(sys.argv[2]).name)
