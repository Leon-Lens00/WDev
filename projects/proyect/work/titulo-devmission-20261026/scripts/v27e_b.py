# v27e B: portales de los jefes (lo ejecuta v27e.py con exec; usa src, cambia, tras_funcion…).
# Cada jefe lanza un proyectil en arco a un nPto cercano; allí queda un portal morado ('dumi' con ShimmeringPortal) con
# el nombre del mapa de donde vienen sus unidades. Cada 10 s saca 5 + 1 por jugador; un portal nuevo cada 20-25 s,
# máximo 3 por jefe; se van al morir su jefe. Mapa 1: los tipos de su propia wave; después, un mapa ya jugado al azar
# con 5 tipos al azar. Las unidades entran como externas de la wave (WaveRegisterExternalUnit), con la vida uniforme
# de los refuerzos (Vida_ComunR con Por_Creando).

# Arreglos de nombres de la parte A.
cambia('''function DevJefeBB_Poner''', '''function DevJefeB_Poner''')
cambia('''    set b=Rush_Modo and ModuloInteger(DevFuego_Tipo(GetUnitTypeId(u)), 2) == 1
    // v23j: icono 'yi' r k del jefe 'zj' r k (también la élite del tipo 0, 'yi' r 0).
    set icono='yi00' + JefePres_Raza * 256 + IMaxBJ(0, DevFuego_Tipo(GetUnitTypeId(u)))''',
       '''    set b=Rush_Modo and ModuloInteger(IMaxBJ(0, RazaJ_K(GetUnitTypeId(u))), 2) == 1
    // v23j: icono 'yi' r k del jefe 'zj' r k (también la élite del tipo 0, 'yi' r 0).
    set icono='yi00' + JefePres_Raza * 256 + IMaxBJ(0, RazaJ_K(GetUnitTypeId(u)))''')

cambia('integer Ola_JefesMuertos = 0\n', '''integer Ola_JefesMuertos = 0
// v27e: portales (0-2 del jefe A, 3-5 del B). Est 0 libre, 1 en vuelo, 2 abierto.
timer DevJefe_Portal = null
timer DevJefeB_Portal = null
timer Por_Reloj = null
boolean Por_Creando = false
integer Por_K = 0
integer array Por_Est
unit array Por_U
effect array Por_Fx
texttag array Por_Tt
real array Por_X0
real array Por_Y0
real array Por_X
real array Por_Y
real array Por_T0
real array Por_Sig
integer array Por_Esc
integer array Por_Tipo
integer Por_NJug = 0
integer array Por_Jug
''')

# Mapas ya jugados (para el origen de los portales): el que se deja al pasar de mapa.
cambia('''    call DestroyTimer(GetExpiredTimer())
    // v26a: seis escenarios; la zona militar usa el segundo juego de diálogo. v26b: el último, el campo de Yetix.''',
       '''    call DestroyTimer(GetExpiredTimer())
    // v27e: el mapa que se deja, para los portales.
    if Por_NJug < 20 then
        set Por_Jug[Por_NJug] = Esc_Elegido
        set Por_NJug = Por_NJug + 1
    endif
    // v26a: seis escenarios; la zona militar usa el segundo juego de diálogo. v26b: el último, el campo de Yetix.''')

antes_funcion('DevJefe_Aparece', r'''// v27e: jefe dueño del portal i.
function Por_Jefe takes integer i returns unit
    if i < 3 then
        return DevJefe
    endif
    return DevJefeB
endfunction

function Por_Quitar takes integer i returns nothing
    if Por_Fx[i] != null then
        call DestroyEffect(Por_Fx[i])
        set Por_Fx[i] = null
    endif
    if Por_U[i] != null then
        call RemoveUnit(Por_U[i])
        set Por_U[i] = null
    endif
    if Por_Tt[i] != null then
        call DestroyTextTag(Por_Tt[i])
        set Por_Tt[i] = null
    endif
    set Por_Est[i] = 0
endfunction

function Por_QuitarA takes nothing returns nothing
    call Por_Quitar(0)
    call Por_Quitar(1)
    call Por_Quitar(2)
endfunction

function Por_QuitarB takes nothing returns nothing
    call Por_Quitar(3)
    call Por_Quitar(4)
    call Por_Quitar(5)
endfunction

// Saca las unidades del portal i (externas de la wave, con la raza de su mapa mientras se registran).
function Por_Sacar takes integer i returns nothing
    local unit j = Por_Jefe(i)
    local integer n = 5 + IMaxBJ(1, DevWave_Jug)
    local integer c = 0
    local integer r = Raza
    local integer k
    local unit u
    if j == null or GetWidgetLife(j) <= 0.405 or Ronda_Wave == 0 or not s__Wave_isOperational(Ronda_Wave) then
        set j = null
        return
    endif
    // Tope de seguridad de unidades en el mapa.
    if s__Wave_activeOnMap[Ronda_Wave] >= 140 then
        set j = null
        return
    endif
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\MassTeleport\\MassTeleportCaster.mdl", Por_X[i], Por_Y[i]))
    set Raza = Raza_DeEsc(Por_Esc[i])
    loop
        exitwhen c >= n
        set k = Por_Tipo[i * 5 + GetRandomInt(0, 4)]
        set u = CreateUnit(Player(WAVE_DEFAULT_OWNER_MIN), 'zc00' + Raza * 256 + k, Por_X[i] + GetRandomReal(-90., 90.), Por_Y[i] + GetRandomReal(-90., 90.), GetRandomReal(0., 360.))
        if u != null then
            call SaveInteger(DevWave_HT, GetHandleId(u), 0, DevWave_Azar())
            call RemoveSavedInteger(DevWave_HT, GetHandleId(u), 1)
            call RemoveSavedInteger(DevWave_HT, GetHandleId(u), 6)
            call SaveInteger(DevWave_HT, GetHandleId(u), 2, 0)
            call SaveInteger(DevWave_HT, GetHandleId(u), 3, 0)
            set Por_Creando = true
            set Por_K = k
            call WaveRegisterExternalUnit(j, u, false)
            set Por_Creando = false
        endif
        set c = c + 1
    endloop
    set Raza = r
    set u = null
    set j = null
endfunction

function Por_Tic takes nothing returns nothing
    local integer i = 0
    local real t = TimerGetElapsed(s__RapidPair_clock)
    local real f
    local boolean alguno = false
    loop
        exitwhen i >= 6
        if Por_Est[i] == 1 then
            set alguno = true
            set f = RMinBJ(1., (t - Por_T0[i]) / 0.9)
            call SetUnitX(Por_U[i], Por_X0[i] + (Por_X[i] - Por_X0[i]) * f)
            call SetUnitY(Por_U[i], Por_Y0[i] + (Por_Y[i] - Por_Y0[i]) * f)
            call SetUnitFlyHeight(Por_U[i], 60. + 1600. * f * (1. - f), 0.)
            if f >= 1. then
                call DestroyEffect(Por_Fx[i])
                call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Undead\\DeathPact\\DeathPactTarget.mdl", Por_X[i], Por_Y[i]))
                call SetUnitFlyHeight(Por_U[i], 0., 0.)
                // ShimmeringPortal (War3x) mide ~680 de ancho y abre en 9,3 s («Birth»): a 0,35 y a ×3.
                call SetUnitScale(Por_U[i], 0.35, 0.35, 0.35)
                call SetUnitTimeScale(Por_U[i], 3.)
                set Por_Fx[i] = AddSpecialEffectTarget("Doodads\\Cinematic\\ShimmeringPortal\\ShimmeringPortal.mdl", Por_U[i], "origin")
                set Por_Tt[i] = CreateTextTag()
                call SetTextTagText(Por_Tt[i], Esc_Nom[Por_Esc[i]], 0.022)
                call SetTextTagPos(Por_Tt[i], Por_X[i] - 60., Por_Y[i], 260.)
                call SetTextTagPermanent(Por_Tt[i], true)
                set Por_Est[i] = 2
                set Por_Sig[i] = t + 3.1
            endif
        elseif Por_Est[i] == 2 then
            set alguno = true
            if t >= Por_Sig[i] then
                set Por_Sig[i] = t + 10.
                call SetUnitTimeScale(Por_U[i], 1.)
                call Por_Sacar(i)
            endif
        endif
        set i = i + 1
    endloop
    if not alguno then
        call PauseTimer(Por_Reloj)
    endif
endfunction

// Lanza un portal del jefe b (0 A, 1 B) si tiene hueco (3 por jefe).
function Por_Lanzar takes integer b returns nothing
    local unit j
    local integer i = b * 3
    local integer f = - 1
    local integer w = Ronda_Wave
    local integer q
    local integer n = 0
    local integer e
    local real x
    local real y
    local real d
    if b == 0 then
        set j = DevJefe
    else
        set j = DevJefeB
    endif
    if j == null or GetWidgetLife(j) <= 0.405 or w == 0 or not s__Wave_isOperational(w) or s__Wave_pointCount[w] <= 0 then
        set j = null
        return
    endif
    loop
        exitwhen i >= b * 3 + 3 or f >= 0
        if Por_Est[i] == 0 then
            set f = i
        endif
        set i = i + 1
    endloop
    if f < 0 then
        set j = null
        return
    endif
    // nPto cercano: hasta 12 intentos al azar a 400-1400 del jefe; si no, el más cercano a 400 o más.
    set q = - 1
    loop
        exitwhen n >= 12 or q >= 0
        set i = GetRandomInt(0, s__Wave_pointCount[w] - 1)
        set x = s___Wave_pointX[s__Wave_pointX[w] + i] - GetUnitX(j)
        set y = s___Wave_pointY[s__Wave_pointY[w] + i] - GetUnitY(j)
        set d = x * x + y * y
        if d >= 160000. and d <= 1960000. then
            set q = i
        endif
        set n = n + 1
    endloop
    if q < 0 then
        set q = DevWave_PuntoCercano(w, GetUnitX(j), GetUnitY(j))
    endif
    if q < 0 then
        set j = null
        return
    endif
    set Por_X0[f] = GetUnitX(j)
    set Por_Y0[f] = GetUnitY(j)
    set Por_X[f] = s___Wave_pointX[s__Wave_pointX[w] + q]
    set Por_Y[f] = s___Wave_pointY[s__Wave_pointY[w] + q]
    // Origen: en el mapa 1 su propia wave; después un mapa ya jugado al azar, con 5 tipos al azar.
    if Por_NJug <= 0 then
        set Por_Esc[f] = Esc_Elegido
        set i = 0
        loop
            exitwhen i >= 5
            set Por_Tipo[f * 5 + i] = GetRandomInt(0, IMaxBJ(0, DevWave_NTipos - 1))
            set i = i + 1
        endloop
    else
        set Por_Esc[f] = Por_Jug[GetRandomInt(0, Por_NJug - 1)]
        set i = 0
        loop
            exitwhen i >= 5
            set Por_Tipo[f * 5 + i] = GetRandomInt(0, 9)
            set i = i + 1
        endloop
    endif
    set s__UnitDex_Enabled = false
    set Por_U[f] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'dumi', Por_X0[f], Por_Y0[f], 0.)
    set s__UnitDex_Enabled = true
    call PauseUnit(Por_U[f], true)
    call SetUnitFlyHeight(Por_U[f], 60., 0.)
    set Por_Fx[f] = AddSpecialEffectTarget("Abilities\\Weapons\\AvengerMissile\\AvengerMissile.mdl", Por_U[f], "origin")
    set Por_T0[f] = TimerGetElapsed(s__RapidPair_clock)
    set Por_Est[f] = 1
    if Por_Reloj == null then
        set Por_Reloj = CreateTimer()
    endif
    call TimerStart(Por_Reloj, 0.03, true, function Por_Tic)
    set j = null
endfunction

function Por_LanzarA takes nothing returns nothing
    if DevJefe_Vivo() then
        call Por_Lanzar(0)
        call TimerStart(DevJefe_Portal, GetRandomReal(20., 25.), false, function Por_LanzarA)
    endif
endfunction

function Por_LanzarB takes nothing returns nothing
    if DevJefeB_Vivo() then
        call Por_Lanzar(1)
        call TimerStart(DevJefeB_Portal, GetRandomReal(20., 25.), false, function Por_LanzarB)
    endif
endfunction
''')
