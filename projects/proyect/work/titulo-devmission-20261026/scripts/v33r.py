#!/usr/bin/env python3
r"""v33r (07/12/2026), sobre v33q: vuelve la selección de personaje, ahora con la cámara horizontal (Leon, a partir de
la selección de Dark Carnival). Sustituye al personaje al azar de v32z (Ent_Azar), que queda en el código.

- Escenario en la franja llana de los menús (suelo 209): cámara en (3600, 10500), distancia 800, ángulo 360 (en
  horizontal), giro 90 (mira a +Y), ZOFFSET 117, fov 70; el ojo queda en (3600, 9700, suelo + 117). Hora 12 mientras
  dura (se devuelve la de antes al cerrar). Visión VISIBLE en el rectángulo del escenario.
- Interfaz fija en un solo modelo con billboard ('usP0', SelPantalla.mdx de seleccion_v33r.py) a 150 delante del ojo:
  cuadro de datos a la izquierda con el diseño de los cuadros de misión (SupCaja), panel de abajo con los 9 personajes
  y Azar, botón LISTO, placa del reloj y el logo de Dev Mission arriba a la derecha. Telón detrás ('usF0' a 1600),
  suelo oscuro y un aro de luz por jugador.
- Cada jugador tiene su pedestal (en el orden de los jugadores); al hacer clic en un icono su personaje aparece en él,
  con el color del jugador y la linterna al mínimo (BatLuz0), habla (Hero_Say 0) y el cuadro de la izquierda muestra
  su icono, nombre, vida, daño del Disparo básico y velocidad (sólo para ese jugador). Se puede cambiar hasta pulsar
  LISTO (Hero_Say 2, animación de ataque). Un personaje fijado por otro no se puede fijar. Azar elige uno libre.
- Debajo de cada pedestal, el nombre del jugador con su color y «LISTO» al fijar. Reloj de 45 s arriba; al acabar, o
  1,5 s después de que todos estén listos, se fija lo elegido que no esté repetido y al resto le toca uno libre al azar
  (Ent_Libre). Después sigue como antes (Inicio_Entrar -> partida con diálogo).
- Las piezas de un jugador (marca, resalte, icono del cuadro) son de dueño local (UI_HT 4, Hud_Loc): sólo las ve él.
  Los textos de datos se escriben en bloque local. Clic y paso del ratón con placas verticales (SelHitCelda/Listo).
- Chat «-seltexto F»: multiplica el tamaño de los textos (por si hay que ajustarlos al probar).
Uso: v33r.py ENTRADA_V33Q.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'Por_LanzarC' in src and 'Sel_Abrir' not in src
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:120])
    src = src.replace(viejo, nuevo)


cambia('\nendglobals\n', '''
    // v33r: selección con la cámara horizontal.
    boolean Sel_On = false
    boolean Sel_Cerrado = false
    real Sel_CX = 3600.
    real Sel_HY = 10500.
    real Sel_GZ = 0.
    real Sel_EX = 0.
    real Sel_EY = 0.
    real Sel_EZ = 0.
    real Sel_Hora = 12.
    real Sel_TxF = 1.
    integer Sel_N = 0
    integer Sel_Seg = 45
    unit Sel_Ancla = null
    unit Sel_Pant = null
    unit Sel_Fondo = null
    effect Sel_Suelo = null
    timer Sel_CamT = null
    timer Sel_RelojT = null
    timer Sel_FinT = null
    trigger Sel_HitT = null
    trigger Sel_EncT = null
    hashtable Sel_HT = null
    integer array Sel_Id
    string array Sel_Nom
    integer array Sel_Pick
    integer array Sel_Slot
    integer array Sel_Enc
    boolean array Sel_Jug
    boolean array Sel_Listo
    unit array Sel_Heroe
    unit array Sel_Ret
    unit array Sel_Hov
    unit array Sel_HovL
    unit array Sel_Mar
    effect array Sel_Luz
    effect array Sel_Ped
    fogmodifier array Sel_Vis
    texttag array Sel_Tx
endglobals
''')

FUN = r'''
// ---------------------------------------------------------------------------------------------------------------
// v33r: selección con la cámara horizontal (scripts/v33r.py; modelos de scripts/seleccion_v33r.py).
// Píxeles de la maqueta 1920×1080 (centro 961, 432.323669) a r delante del ojo; la cámara mira a +Y.
function Sel_PX takes real px, real r returns real
    return Sel_EX + (px - 961.) * (0.544 / 718.18930543) * r
endfunction

function Sel_PZ takes real py, real r returns real
    return Sel_EZ + (432.323669 - py) * (0.302 / 387.73819261) * r
endfunction

function Sel_Mover takes unit u, real px, real py, real r returns nothing
    call SetUnitX(u, Sel_PX(px, r))
    call SetUnitY(u, Sel_EY + r)
    call SetUnitFlyHeight(u, Sel_PZ(py, r) - Sel_GZ, 0)
endfunction

// Pieza de imagen de un jugador (sólo la ve él: UI_HT 4, como Hud_Loc), oculta al crearla.
function Sel_Pieza takes integer kind, real px, real py, real w, real h, real r, integer tex, integer p returns unit
    local unit u = Title_Pic(kind, px, py, w, h, r, tex)
    call SaveInteger(UI_HT, 4, GetHandleId(u), p + 1)
    call Sel_Mover(u, px, py, r)
    call Title_Show(u, false)
    set bj_lastCreatedUnit = u
    set u = null
    return bj_lastCreatedUnit
endfunction

// Unidad de modelo fijo (pantalla o telón) centrada en la vista a r.
function Sel_Modelo takes integer id, real r returns unit
    local real s = (0.544 / 718.18930543) * r
    local unit u = CreateUnit(CAMERA_DUMMY_PLAYER, id, Sel_EX, Sel_EY + r, 270.)
    call UnitAddAbility(u, s__Interface_DESTROYER_FORM_ID)
    call UnitRemoveAbility(u, s__Interface_DESTROYER_FORM_ID)
    call UnitAddAbility(u, s__Interface_LOCUST_ID)
    call UnitRemoveAbility(u, s__Interface_LOCUST_ID)
    call Sel_Mover(u, 961., 432.323669, r)
    call Esc_Pon(u, s, s, s)
    set bj_lastCreatedUnit = u
    set u = null
    return bj_lastCreatedUnit
endfunction

// Texto i a la manera de Tx_At (n caracteres visibles), a 150 delante del ojo.
function Sel_TxPon takes integer i, string s, real size, real px, real py, integer n returns nothing
    local real w = n * 0.43 * size * 1080.
    call SetTextTagText(Sel_Tx[i], s, size * Sel_TxF * 150. / 400.)
    call SetTextTagPos(Sel_Tx[i], Sel_PX(px - w / 2. + 150. * size, 150.), Sel_EY + 150., Sel_PZ(py + 0.75 * 1080. * size, 150.) - Sel_GZ)
endfunction

function Sel_CeldaPX takes integer k returns real
    return 447. + 92. * k
endfunction

function Sel_SlotPX takes integer i returns real
    return 1010. + (i - (Sel_N - 1) / 2.) * RMinBJ(300., 1050. / IMaxBJ(1, Sel_N))
endfunction

function Sel_Color takes integer p returns string
    if p == 0 then
        return "|cffff0303"
    elseif p == 1 then
        return "|cff0042ff"
    elseif p == 2 then
        return "|cff1ce6b9"
    elseif p == 3 then
        return "|cff8c3cff"
    elseif p == 4 then
        return "|cfffffc01"
    elseif p == 5 then
        return "|cfffe8a0e"
    elseif p == 6 then
        return "|cff20c000"
    endif
    return "|cffe55bb0"
endfunction

// ¿Fijó otro jugador el personaje k?
function Sel_Tomado takes integer p, integer k returns boolean
    local integer i = 0
    loop
        exitwhen i > 11
        if i != p and Hero_Locked[i] and Hero_Choice[i] == k then
            return true
        endif
        set i = i + 1
    endloop
    return false
endfunction

function Sel_Reloj takes nothing returns nothing
    local integer s = Sel_Seg - Sel_Seg / 60 * 60
    call Sel_TxPon(0, "|cffd9edff" + I2S(Sel_Seg / 60) + ":" + I2S(s / 10) + I2S(s - s / 10 * 10) + "|r", 0.04, 961., 70., 4)
endfunction

function Sel_NomPon takes integer p returns nothing
    local string s = Sel_Color(p) + GetPlayerName(Player(p)) + "|r"
    local integer n = StringLength(GetPlayerName(Player(p)))
    if Sel_Listo[p] then
        set s = s + " |cff40ff60LISTO|r"
        set n = n + 6
    endif
    call Sel_TxPon(8 + Sel_Slot[p], s, 0.022, Sel_SlotPX(Sel_Slot[p]), 660., n)
endfunction

// Datos del cuadro de la izquierda (sólo para p).
function Sel_Datos takes integer p returns nothing
    local integer k = Sel_Pick[p]
    local string v = ""
    if k >= 0 and Sel_Heroe[p] != null then
        set v = I2S(R2I(GetUnitState(Sel_Heroe[p], UNIT_STATE_MAX_LIFE)))
    endif
    if GetLocalPlayer() == Player(p) then
        if k < 0 then
            call Sel_TxPon(3, "|cff96cdffElige un personaje|r", 0.026, 215., 185., 18)
            call Sel_TxPon(4, " ", 0.022, 215., 430., 1)
            call Sel_TxPon(5, " ", 0.022, 215., 475., 1)
            call Sel_TxPon(6, " ", 0.022, 215., 520., 1)
            call Sel_TxPon(7, " ", 0.022, 215., 565., 1)
        else
            call Sel_TxPon(3, "|cffffd060" + Sel_Nom[k] + "|r", 0.03, 215., 185., StringLength(Sel_Nom[k]))
            call Sel_TxPon(4, "|cff96cdffVida:|r " + v, 0.022, 215., 430., 6 + StringLength(v))
            call Sel_TxPon(5, "|cff96cdffDaño:|r " + I2S(R2I(Arm_Dano[14])), 0.022, 215., 475., 6 + StringLength(I2S(R2I(Arm_Dano[14]))))
            call Sel_TxPon(6, "|cff96cdffVelocidad:|r 350", 0.022, 215., 520., 14)
            call Sel_TxPon(7, "|cff96cdffArma:|r Disparo básico", 0.022, 215., 565., 20)
        endif
    endif
endfunction

function Sel_Fijos takes nothing returns nothing
    local integer p = 0
    call Sel_Reloj()
    call Sel_TxPon(1, "|cffd9edffELIGE TU PERSONAJE|r", 0.026, 961., 730., 18)
    call Sel_TxPon(2, "|cff10200aLISTO|r", 0.028, 1430., 805., 5)
    loop
        exitwhen p > 7
        if Sel_Jug[p] then
            call Sel_NomPon(p)
            call Sel_Datos(p)
        endif
        set p = p + 1
    endloop
endfunction

function Sel_PonHeroe takes integer p returns nothing
    local integer k = Sel_Pick[p]
    local real x = Sel_PX(Sel_SlotPX(Sel_Slot[p]), 800.)
    if Sel_Luz[p] != null then
        call DestroyEffect(Sel_Luz[p])
        set Sel_Luz[p] = null
    endif
    if Sel_Heroe[p] != null then
        call RemoveUnit(Sel_Heroe[p])
        set Sel_Heroe[p] = null
    endif
    if k < 0 then
        return
    endif
    set Sel_Heroe[p] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), Sel_Id[k], x, Sel_HY, 270.)
    call UnitAddAbility(Sel_Heroe[p], 'Aloc')
    call SetUnitInvulnerable(Sel_Heroe[p], true)
    call SetUnitPathing(Sel_Heroe[p], false)
    call SetUnitX(Sel_Heroe[p], x)
    call SetUnitY(Sel_Heroe[p], Sel_HY)
    call SetUnitFacing(Sel_Heroe[p], 270.)
    call SetUnitColor(Sel_Heroe[p], GetPlayerColor(Player(p)))
    call SetUnitAnimation(Sel_Heroe[p], "stand")
    // Leon: la linterna al mínimo.
    set Sel_Luz[p] = AddSpecialEffectTarget("war3mapImported\\BatLuz0.mdx", Sel_Heroe[p], "origin")
endfunction

function Sel_Cerrar takes nothing returns nothing
    local integer p = 0
    if Sel_Cerrado then
        return
    endif
    set Sel_Cerrado = true
    set Sel_On = false
    call PauseTimer(Sel_RelojT)
    call PauseTimer(Sel_CamT)
    // Lo elegido sin fijar, si nadie lo fijó (por orden de jugador); al resto, uno libre al azar.
    loop
        exitwhen p > 7
        if Sel_Jug[p] and not Sel_Listo[p] then
            set Hero_Locked[p] = false
            set Hero_Choice[p] = -1
            if Sel_Pick[p] >= 0 and not Sel_Tomado(p, Sel_Pick[p]) then
                set Hero_Choice[p] = Sel_Pick[p]
                set Hero_Locked[p] = true
            endif
        endif
        set p = p + 1
    endloop
    set p = 0
    loop
        exitwhen p > 7
        if Sel_Jug[p] and not Hero_Locked[p] and GetPlayerSlotState(Player(p)) == PLAYER_SLOT_STATE_PLAYING then
            set Hero_Choice[p] = Ent_Libre(p)
            set Hero_Locked[p] = Hero_Choice[p] >= 0
        endif
        set p = p + 1
    endloop
    set p = 0
    loop
        exitwhen p > 11
        if Sel_Heroe[p] != null then
            call DestroyEffect(Sel_Luz[p])
            set Sel_Luz[p] = null
            call RemoveUnit(Sel_Heroe[p])
            set Sel_Heroe[p] = null
        endif
        if Sel_Ret[p] != null then
            call RemoveUnit(Sel_Ret[p])
            call RemoveUnit(Sel_Hov[p])
            call RemoveUnit(Sel_HovL[p])
            call RemoveUnit(Sel_Mar[p])
            set Sel_Ret[p] = null
            set Sel_Hov[p] = null
            set Sel_HovL[p] = null
            set Sel_Mar[p] = null
        endif
        if Sel_Ped[p] != null then
            call DestroyEffect(Sel_Ped[p])
            set Sel_Ped[p] = null
        endif
        if Sel_Vis[p] != null then
            call DestroyFogModifier(Sel_Vis[p])
            set Sel_Vis[p] = null
        endif
        set p = p + 1
    endloop
    set p = 0
    loop
        exitwhen p > 15
        call DestroyTextTag(Sel_Tx[p])
        set Sel_Tx[p] = null
        set p = p + 1
    endloop
    call RemoveUnit(Sel_Pant)
    call RemoveUnit(Sel_Fondo)
    call RemoveUnit(Sel_Ancla)
    call DestroyEffect(Sel_Suelo)
    set Sel_Pant = null
    set Sel_Fondo = null
    set Sel_Ancla = null
    set Sel_Suelo = null
    call Hero_StopVoices()
    call SetFloatGameState(GAME_STATE_TIME_OF_DAY, Sel_Hora)
    call SuspendTimeOfDay(false)
    call TimerStart(CreateTimer(), 0., false, function Inicio_Entrar)
endfunction

function Sel_FinTic takes nothing returns nothing
    call Sel_Cerrar()
endfunction

function Sel_Tic takes nothing returns nothing
    if not Sel_On then
        return
    endif
    set Sel_Seg = Sel_Seg - 1
    call Sel_Reloj()
    if Sel_Seg <= 0 then
        call Sel_Cerrar()
    endif
endfunction

function Sel_Camara takes nothing returns nothing
    if not Sel_On then
        return
    endif
    call SetCameraField(CAMERA_FIELD_TARGET_DISTANCE, 800., 0)
    call SetCameraField(CAMERA_FIELD_ANGLE_OF_ATTACK, 360., 0)
    call SetCameraField(CAMERA_FIELD_ROTATION, 90., 0)
    call SetCameraField(CAMERA_FIELD_ROLL, 0., 0)
    call SetCameraField(CAMERA_FIELD_FIELD_OF_VIEW, 70., 0)
    call SetCameraField(CAMERA_FIELD_ZOFFSET, 117., 0)
    call SetCameraField(CAMERA_FIELD_FARZ, 5000., 0)
endfunction

function Sel_TodosListos takes nothing returns boolean
    local integer p = 0
    loop
        exitwhen p > 7
        if Sel_Jug[p] and not Sel_Listo[p] and GetPlayerSlotState(Player(p)) == PLAYER_SLOT_STATE_PLAYING then
            return false
        endif
        set p = p + 1
    endloop
    return true
endfunction

// Azar: un personaje que nadie haya fijado y distinto del que se muestra (si hay otro).
function Sel_Azar takes integer p returns integer
    local integer k = 0
    local integer n = 0
    local integer array c
    loop
        exitwhen k > 8
        if not Sel_Tomado(p, k) and k != Sel_Pick[p] then
            set c[n] = k
            set n = n + 1
        endif
        set k = k + 1
    endloop
    if n == 0 then
        return Sel_Pick[p]
    endif
    return c[GetRandomInt(0, n - 1)]
endfunction

function Sel_Elegir takes integer p, integer k returns nothing
    if k < 0 then
        call UI_Error(p)
        return
    endif
    call UI_Click(p)
    set Sel_Pick[p] = k
    set Hero_Choice[p] = k
    call Sel_PonHeroe(p)
    call Sel_Mover(Sel_Mar[p], Sel_CeldaPX(k), 805., 125.)
    call Title_Show(Sel_Mar[p], true)
    call Title_Skin(Sel_Ret[p], Hero_Icon[k])
    call Title_Show(Sel_Ret[p], true)
    call Sel_Datos(p)
    call Hero_Say(p, 0)
endfunction

function Sel_Clic takes nothing returns nothing
    local integer h = GetHandleId(GetTriggeringTrackable())
    local integer p = LoadInteger(Sel_HT, h, 0)
    local integer c = LoadInteger(Sel_HT, h, 1)
    if not Sel_On or Sel_Cerrado then
        return
    endif
    if Sel_Listo[p] then
        call UI_Error(p)
        return
    endif
    if c < 9 then
        call Sel_Elegir(p, c)
    elseif c == 9 then
        call Sel_Elegir(p, Sel_Azar(p))
    elseif Sel_Pick[p] < 0 then
        call UI_Error(p)
    elseif Sel_Tomado(p, Sel_Pick[p]) then
        call UI_Error(p)
        call DisplayTimedTextToPlayer(Player(p), 0., 0., 4., "Ese personaje ya lo fijó otro jugador.")
    else
        call UI_Click(p)
        set Sel_Listo[p] = true
        set Hero_Choice[p] = Sel_Pick[p]
        set Hero_Locked[p] = true
        call SetUnitAnimation(Sel_Heroe[p], "attack")
        call QueueUnitAnimation(Sel_Heroe[p], "stand")
        call Sel_NomPon(p)
        call Hero_Say(p, 2)
        if Sel_TodosListos() then
            call TimerStart(Sel_FinT, 1.5, false, function Sel_FinTic)
        endif
    endif
endfunction

function Sel_Encima takes nothing returns nothing
    local integer h = GetHandleId(GetTriggeringTrackable())
    local integer p = LoadInteger(Sel_HT, h, 0)
    local integer c = LoadInteger(Sel_HT, h, 1)
    if not Sel_On or Sel_Enc[p] == c + 1 then
        return
    endif
    set Sel_Enc[p] = c + 1
    call UI_Over(p)
    if c < 10 then
        call Sel_Mover(Sel_Hov[p], Sel_CeldaPX(c), 805., 120.)
        call Title_Show(Sel_Hov[p], true)
        call Title_Show(Sel_HovL[p], false)
    else
        call Title_Show(Sel_Hov[p], false)
        call Title_Show(Sel_HovL[p], true)
    endif
endfunction

function Sel_Track takes integer p, string model, real px, integer kind returns nothing
    local string path = ""
    local trackable t
    if GetLocalPlayer() == Player(p) then
        set path = model
    endif
    set t = CreateTrackable(path, Sel_PX(px, 150.), Sel_EY + 150., 0.)
    call SaveInteger(Sel_HT, GetHandleId(t), 0, p)
    call SaveInteger(Sel_HT, GetHandleId(t), 1, kind)
    call TriggerRegisterTrackableHitEvent(Sel_HitT, t)
    call TriggerRegisterTrackableTrackEvent(Sel_EncT, t)
    set t = null
endfunction

function Sel_Texto takes nothing returns nothing
    local string s = GetEventPlayerChatString()
    if Sel_On then
        set Sel_TxF = RMaxBJ(0.1, S2R(SubString(s, 10, StringLength(s))))
        call Sel_Fijos()
    endif
endfunction

function Sel_Abrir takes nothing returns nothing
    local integer p = 0
    local integer k
    local location l = Location(Sel_CX, Sel_HY)
    local rect rc
    local trigger t = CreateTrigger()
    set Sel_GZ = GetLocationZ(l)
    call RemoveLocation(l)
    set l = null
    set Sel_EX = Sel_CX
    set Sel_EY = Sel_HY - 800.
    set Sel_EZ = Sel_GZ + 117.
    set Sel_HT = InitHashtable()
    set Sel_Id[0] = 'h005'
    set Sel_Id[1] = 'h006'
    set Sel_Id[2] = 'hIvb'
    set Sel_Id[3] = 'hFnx'
    set Sel_Id[4] = 'hInv'
    set Sel_Id[5] = 'hSld'
    set Sel_Id[6] = 'hLob'
    set Sel_Id[7] = 'hYtx'
    set Sel_Id[8] = 'hShi'
    set Sel_Nom[0] = "Tauren"
    set Sel_Nom[1] = "Cairne"
    set Sel_Nom[2] = "Ivan"
    set Sel_Nom[3] = "Fénix"
    set Sel_Nom[4] = "Invoker"
    set Sel_Nom[5] = "Soldado"
    set Sel_Nom[6] = "Lob"
    set Sel_Nom[7] = "Yetix"
    set Sel_Nom[8] = "Shinigami"
    // Los iconos de las celdas (Hero_Build ya no se llama): también los usa Ent_Libre.
    set Hero_Icon[0] = 'DT3Q'
    set Hero_Icon[1] = 'DT2R'
    set Hero_Icon[2] = 'DT4I'
    set Hero_Icon[3] = 'DT4F'
    set Hero_Icon[4] = 'DT4V'
    set Hero_Icon[5] = 'DT5S'
    set Hero_Icon[6] = 'DT6L'
    set Hero_Icon[7] = 'DT7Y'
    set Hero_Icon[8] = 'DT8K'
    set Sel_Hora = GetFloatGameState(GAME_STATE_TIME_OF_DAY)
    call SetFloatGameState(GAME_STATE_TIME_OF_DAY, 12.)
    call SuspendTimeOfDay(true)
    set rc = Rect(Sel_CX - 2200., Sel_EY - 300., Sel_CX + 2200., Sel_HY + 1500.)
    loop
        exitwhen p > 11
        set Hero_Choice[p] = -1
        set Hero_Locked[p] = false
        set Sel_Pick[p] = -1
        set Sel_Listo[p] = false
        set Sel_Jug[p] = false
        set Sel_Enc[p] = 0
        set Sel_Vis[p] = CreateFogModifierRect(Player(p), FOG_OF_WAR_VISIBLE, rc, true, true)
        call FogModifierStart(Sel_Vis[p])
        if p < 8 and GetPlayerController(Player(p)) == MAP_CONTROL_USER and GetPlayerSlotState(Player(p)) == PLAYER_SLOT_STATE_PLAYING then
            set Sel_Jug[p] = true
            set Sel_Slot[p] = Sel_N
            set Sel_N = Sel_N + 1
        endif
        set p = p + 1
    endloop
    call RemoveRect(rc)
    set rc = null
    set Sel_Ancla = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'dumi', Sel_CX, Sel_HY, 0.)
    set Sel_Pant = Sel_Modelo('usP0', 150.)
    set Sel_Fondo = Sel_Modelo('usF0', 1600.)
    set Sel_Suelo = AddSpecialEffect("war3mapImported\\SelSuelo.mdx", Sel_CX, Sel_HY + 100.)
    set Sel_HitT = CreateTrigger()
    call TriggerAddAction(Sel_HitT, function Sel_Clic)
    set Sel_EncT = CreateTrigger()
    call TriggerAddAction(Sel_EncT, function Sel_Encima)
    call TriggerAddAction(t, function Sel_Texto)
    set p = 0
    loop
        exitwhen p > 15
        set Sel_Tx[p] = CreateTextTag()
        call SetTextTagPermanent(Sel_Tx[p], true)
        call SetTextTagVisibility(Sel_Tx[p], true)
        set p = p + 1
    endloop
    set p = 0
    loop
        exitwhen p > 7
        if Sel_Jug[p] then
            set Sel_Ped[p] = AddSpecialEffect("war3mapImported\\SelPedestal.mdx", Sel_PX(Sel_SlotPX(Sel_Slot[p]), 800.), Sel_HY)
            set Sel_Ret[p] = Sel_Pieza('uidb', 215., 310., 150., 150., 110., 'DT3Q', p)
            set Sel_Mar[p] = Sel_Pieza('uidb', Sel_CeldaPX(0), 805., 96., 96., 125., 'DT33', p)
            set Sel_Hov[p] = Sel_Pieza('uidg', Sel_CeldaPX(0), 805., 100., 100., 120., 'DT33', p)
            set Sel_HovL[p] = Sel_Pieza('uidg', 1430., 805., 190., 84., 120., 'DT33', p)
            set k = 0
            loop
                exitwhen k > 9
                call Sel_Track(p, "war3mapImported\\SelHitCelda.mdx", Sel_CeldaPX(k), k)
                set k = k + 1
            endloop
            call Sel_Track(p, "war3mapImported\\SelHitListo.mdx", 1430., 10)
            call TriggerRegisterPlayerChatEvent(t, Player(p), "-seltexto ", false)
        endif
        set p = p + 1
    endloop
    set Sel_On = true
    call Sel_Fijos()
    call SetCameraBoundsToRect(bj_mapInitialCameraBounds)
    call SetCameraTargetController(Sel_Ancla, 0., 0., false)
    call Sel_Camara()
    set Sel_CamT = CreateTimer()
    call TimerStart(Sel_CamT, 0.03, true, function Sel_Camara)
    set Sel_RelojT = CreateTimer()
    call TimerStart(Sel_RelojT, 1., true, function Sel_Tic)
    set Sel_FinT = CreateTimer()
    set t = null
endfunction

function Inicio_Arranque takes nothing returns nothing
'''
cambia('\nfunction Inicio_Arranque takes nothing returns nothing\n', FUN)
cambia('''    if not Title_Exited then
        call Ent_Azar()
        call TimerStart(CreateTimer(), 0., false, function Inicio_Entrar)
        return
    endif''', '''    if not Title_Exited then
        // v33r: la selección con la cámara horizontal (antes v32z: Ent_Azar y directo a la partida).
        call Sel_Abrir()
        return
    endif''')

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v33r: selección horizontal')
