#!/usr/bin/env python3
r"""v33z (07/12/2026), sobre v33y (Leon): portal más atrás y más grande ('usG0' a 1650, escala 1,3), nebulosa centrada
(a 2430, escala 2,14, centro bajado) y telón a 3000. Al cerrar la selección se quita toda la interfaz; los personajes
caminan al portal con su secuencia Walk por índice (repetida a su duración) y un zoom ligero (800 → 700); al entrar se
ocultan. Luego la cámara sube con el portal (766 en 2,1 s, nebulosa y telón con ella), se aleja deprisa (1280, +234
de altura en 0,6 s) y aparece el menú de escenarios: 12 hexágonos con el icono del jefe final de cada mapa alrededor
del portal (orden del viaje en sentido horario desde arriba), la esfera de la antigua selección de jefes sobre el
portal, el nombre en el centro, reloj de 30 s (al acabar, uno libre al azar). Sólo elige el anfitrión (el jugador
usuario de menor número). Tras cada mapa se vuelve al menú (Etapa_Montar → Men_Volver → Etapa_MontarEn); los mapas
jugados salen en gris y no se eligen; con los 12 hechos, el centro abre la Torre AAA (13).
Modelos y texturas: seleccion_v33z.py; objetos: objetos_v33z.py.
Uso: v33z.py ENTRADA_V33Y.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v33y:' in src and 'v33z:' not in src
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


# Longitud visible de cada nombre (para centrar los texttags).
NOMN = {}
for m in re.finditer(r'set Esc_Nom\[(\d+)\] = "(.*)"', src):
    NOMN.setdefault(int(m.group(1)), len(re.sub(r'\|c[0-9a-fA-F]{8}|\|r', '', m.group(2))))
assert sorted(NOMN) == list(range(14)), NOMN

# Huecos del menú: (escenario, px, py, fila de placa). Orden del viaje en sentido horario desde arriba.
DIG = '0123456789ABC'
HUECOS = [(0, 961, 123, 0), (1, 1166, 141, 1), (2, 1452, 253, 2), (3, 1561, 428, 3), (9, 1452, 603, 4),
          (6, 1166, 715, 5), (7, 961, 733, 6), (10, 756, 715, 5), (11, 470, 603, 4), (12, 361, 428, 3),
          (4, 470, 253, 2), (5, 756, 141, 1)]
datos = ''
for i, (e, px, py, f) in enumerate(HUECOS):
    datos += ("    set Men_Esc[%d] = %d\n    set Men_PX[%d] = %d.\n    set Men_PY[%d] = %d.\n    set Men_Fila[%d] = %d\n"
              "    set Men_Piel[%d] = 'XM0%s'\n    set Men_PielG[%d] = 'XM1%s'\n"
              % (i, e, i, px, i, py, i, f, i, DIG[e], i, DIG[e]))
datos += ''.join('    set Men_NomN[%d] = %d\n' % (e, n) for e, n in sorted(NOMN.items()))

# Walk de cada personaje (índice de secuencia y duración en ticks de 0,03 s, leídos de los modelos).
WALK = [(2, 1000), (3, 1000), (2, 933), (4, 666), (2, 933), (3, 833), (7, 866), (4, 667), (6, 834)]
walk = ''.join('    set Sel_WalkI[%d] = %d\n    set Sel_WalkN[%d] = %d\n' % (k, i, k, round(ms / 30.))
               for k, (i, ms) in enumerate(WALK))

cambia('''    boolean Sel_Saliendo = false
''', '''    boolean Sel_Saliendo = false
    // v33z: cámara de la selección por variables; vuelo con el portal y menú de escenarios.
    real Sel_CamD = 800.
    real Sel_CamZ = 117.
    real Sel_CamDur = 0.
    integer array Sel_WalkI
    integer array Sel_WalkN
    boolean Men_Cam = false
    boolean Men_On = false
    boolean Men_Primera = false
    integer Men_Fase = 0
    integer Men_T = 0
    real Men_D0 = 0.
    integer Men_Host = 0
    integer Men_TrackDe = -1
    integer Men_Enc = -1
    integer Men_Seg = 30
    integer Men_Hechos = 0
    real Men_HoraV = 12.
    unit Men_Esfera = null
    unit Men_Hov = null
    unit Men_HovC = null
    timer Men_AnimT = null
    timer Men_RelojT = null
    trigger Men_HitT = null
    trigger Men_EncT = null
    hashtable Men_HT = null
    unit array Men_Hex
    integer array Men_Esc
    real array Men_PX
    real array Men_PY
    integer array Men_Fila
    integer array Men_Piel
    integer array Men_PielG
    integer array Men_NomN
    boolean array Men_Jugado
    fogmodifier array Men_Vis
''')

# Cámara: sigue durante el menú entre mapas (FollowCamera no la pisa).
cambia('''            if Ivan_Cine[p] then
''', '''            if Ivan_Cine[p] or Men_Cam then
''')

# Etapa_Montar: lo del mapa que se deja; el siguiente sale del menú.
cambia('''function Etapa_Montar takes nothing returns nothing
    local integer e
    local integer p = 0
    local integer s
    call DestroyTimer(GetExpiredTimer())
    call Bala_SueloVaciar()
    // v27e: el mapa que se deja, para los portales.
    if Por_NJug < 20 then
        set Por_Jug[Por_NJug] = Esc_Elegido
        set Por_NJug = Por_NJug + 1
    endif
''', '''function Etapa_Montar takes nothing returns nothing
    call DestroyTimer(GetExpiredTimer())
    call Bala_SueloVaciar()
    // v27e: el mapa que se deja, para los portales.
    if Por_NJug < 20 then
        set Por_Jug[Por_NJug] = Esc_Elegido
        set Por_NJug = Por_NJug + 1
    endif
    // v33z: el siguiente lo elige el anfitrión en el menú de escenarios (Men_Volver, luego Etapa_MontarEn).
    call ExecuteFunc("Men_Volver")
endfunction

// v33z: el resto de Etapa_Montar, con el escenario elegido en el menú.
function Etapa_MontarEn takes nothing returns nothing
    local integer e
    local integer p = 0
    local integer s
''')
cambia('''    set Esc_Elegido = Esc_Sig(Esc_Elegido)
    set e = Esc_Elegido
''', '''    // v33z: sin Esc_Sig; Esc_Elegido viene del menú.
    set e = Esc_Elegido
''')

# Cámara de la selección por variables (Sel_CamDur 0,03 suaviza los movimientos por ticks).
cambia('''function Sel_Camara takes nothing returns nothing
    if not Sel_On and not Sel_Saliendo then
        return
    endif
    call SetCameraField(CAMERA_FIELD_TARGET_DISTANCE, 800., 0)''', '''function Sel_Camara takes nothing returns nothing
    if not Sel_On and not Sel_Saliendo and not Men_Cam then
        return
    endif
    call SetCameraField(CAMERA_FIELD_TARGET_DISTANCE, Sel_CamD, Sel_CamDur)''')
cambia('''    call SetCameraField(CAMERA_FIELD_ZOFFSET, 117., 0)
    call SetCameraField(CAMERA_FIELD_FARZ, 5000., 0)''', '''    call SetCameraField(CAMERA_FIELD_ZOFFSET, Sel_CamZ, Sel_CamDur)
    call SetCameraField(CAMERA_FIELD_FARZ, 5000., 0)''')

# Sel_Abrir.
cambia('''    set Sel_EZ = Sel_GZ + 117.
''', '''    set Sel_EZ = Sel_GZ + 117.
    set Sel_CamD = 800.
    set Sel_CamZ = 117.
    set Sel_CamDur = 0.
''')
cambia('''    set Sel_Id[8] = 'hShi'
''', '''    set Sel_Id[8] = 'hShi'
    // v33z: la secuencia Walk de cada uno (índice) y su duración en ticks de 0,03 s.
''' + walk)
cambia('''    set rc = Rect(Sel_CX - 2200., Sel_EY - 300., Sel_CX + 2200., Sel_HY + 1500.)''',
       '''    // v33z: también lo que se ve desde arriba y desde atrás (vuelo y menú).
    set rc = Rect(Sel_CX - 2600., Sel_EY - 800., Sel_CX + 2600., Sel_EY + 3600.)''')
cambia('''    set Sel_Fondo = Sel_Modelo('usF0', 1950.)
    set Sel_Nebula = Sel_Modelo('usN0', 1550.)
    call Esc_Pon(Sel_Nebula, 1.3, 1.3, 1.3)
    set Sel_Portal = Sel_Modelo('usG0', 1250.)
    call SetUnitFlyHeight(Sel_Portal, 0., 0.)
    call Esc_Pon(Sel_Portal, 0.9, 0.9, 0.9)
''', '''    // v33z: telón a 3000 (escala para cubrir también tras alejarse), nebulosa a 2430 con su centro más bajo (desde el
    // suelo; acaba a 540 px) y el portal más atrás y más grande (1650, escala 1,3).
    set Sel_Fondo = Sel_Modelo('usF0', 3000.)
    call Esc_Pon(Sel_Fondo, (0.544 / 718.18930543) * 3800., (0.544 / 718.18930543) * 3800., (0.544 / 718.18930543) * 3800.)
    set Sel_Nebula = Sel_Modelo('usN0', 2430.)
    call SetUnitFlyHeight(Sel_Nebula, 0., 0.)
    call Esc_Pon(Sel_Nebula, 2.14, 2.14, 2.14)
    set Sel_Portal = Sel_Modelo('usG0', 1650.)
    call SetUnitFlyHeight(Sel_Portal, 0., 0.)
    call Esc_Pon(Sel_Portal, 1.3, 1.3, 1.3)
''')
cambia('''    set Sel_Suelo = AddSpecialEffect("war3mapImported\\\\SelSuelo.mdx", Sel_CX, Sel_HY + 300.)''',
       '''    // v33z: suelo de 4600 × 3000 centrado 800 detrás del ancla.
    set Sel_Suelo = AddSpecialEffect("war3mapImported\\\\SelSuelo.mdx", Sel_CX, Sel_HY + 800.)''')

# Sel_Cerrar: hacia el portal nuevo, con su Walk por índice.
cambia('''            call SetUnitFacing(Sel_Heroe[p], bj_RADTODEG * Atan2(Sel_EY + 1250. - GetUnitY(Sel_Heroe[p]), Sel_CX - GetUnitX(Sel_Heroe[p])))
            call SetUnitAnimation(Sel_Heroe[p], "walk")''', '''            // v33z: portal a 1650 del ojo; la secuencia Walk por índice (Sel_Salir la repite).
            call SetUnitFacing(Sel_Heroe[p], bj_RADTODEG * Atan2(Sel_HY + 850. - GetUnitY(Sel_Heroe[p]), Sel_CX - GetUnitX(Sel_Heroe[p])))
            call SetUnitAnimationByIndex(Sel_Heroe[p], Sel_WalkI[Sel_Tipo(Sel_Heroe[p])])''')
cambia('''    set Sel_Saliendo = true
    set Sel_SalN = 0
''', '''    set Sel_Saliendo = true
    set Sel_SalN = 0
    set Sel_CamDur = 0.03
''')

MEN = r'''// v33z: k del personaje (Sel_Id) de la unidad u.
function Sel_Tipo takes unit u returns integer
    local integer k = 0
    loop
        exitwhen k > 8
        if GetUnitTypeId(u) == Sel_Id[k] then
            return k
        endif
        set k = k + 1
    endloop
    return 0
endfunction

// ---------------------------------------------------------------------------------------------------------------
// v33z: menú de escenarios (Leon, 07/12): como la antigua selección de jefes, con hexágonos (icono del jefe final)
// alrededor del portal. Cámara del menú: 1280 detrás del ancla y 1117 sobre el suelo (las placas MenHit* están
// hechas para ese ojo, a 150 delante). Sólo elige el anfitrión; tras cada mapa se vuelve aquí.
function Men_Anfitrion takes nothing returns integer
    local integer p = 0
    loop
        exitwhen p > 7
        if GetPlayerController(Player(p)) == MAP_CONTROL_USER and GetPlayerSlotState(Player(p)) == PLAYER_SLOT_STATE_PLAYING then
            return p
        endif
        set p = p + 1
    endloop
    return 0
endfunction

function Men_Quitar takes unit u returns nothing
    if u != null then
        call FlushChildHashtable(Title_HT, GetHandleId(u))
        call RemoveUnit(u)
    endif
endfunction

function Men_Textos takes nothing returns nothing
    local string s = GetPlayerName(Player(Men_Host))
    local integer r = IMaxBJ(0, Men_Seg) - IMaxBJ(0, Men_Seg) / 60 * 60
    call Sel_TxPon(0, "|cffd9edffELIGE EL ESCENARIO|r", 0.022, 300., 70., 18)
    call Sel_TxPon(1, "|cff9aa8b8Elige|r " + Sel_Color(Men_Host) + s + "|r", 0.018, 300., 108., 6 + StringLength(s))
    call Sel_TxPon(2, "|cffd9edffMapas " + I2S(Men_Hechos) + "/12|r", 0.022, 1650., 70., 9 + StringLength(I2S(Men_Hechos)))
    call Sel_TxPon(3, "|cffd9edff" + I2S(IMaxBJ(0, Men_Seg) / 60) + ":" + I2S(r / 10) + I2S(r - r / 10 * 10) + "|r", 0.03, 1650., 112., 4)
endfunction

// Nombre del hueco c (0-11; 12 = centro) sobre la esfera; -1 lo borra.
function Men_Nombre takes integer c returns nothing
    local integer e
    if c < 0 then
        call Sel_TxPon(4, "", 0.026, 961., 410., 0)
        call Sel_TxPon(5, "", 0.016, 961., 462., 0)
        return
    endif
    if c == 12 then
        call Sel_TxPon(4, Esc_Nom[13], 0.026, 961., 410., Men_NomN[13])
        if Men_Hechos >= 12 then
            call Sel_TxPon(5, "|cffffcc00El último mapa|r", 0.016, 961., 462., 14)
        else
            call Sel_TxPon(5, "|cff8a8a8aCompleta los 12 mapas|r", 0.016, 961., 462., 21)
        endif
        return
    endif
    set e = Men_Esc[c]
    call Sel_TxPon(4, Esc_Nom[e], 0.026, 961., 410., Men_NomN[e])
    if Men_Jugado[e] then
        call Sel_TxPon(5, "|cff8a8a8aCompletado|r", 0.016, 961., 462., 10)
    else
        call Sel_TxPon(5, "", 0.016, 961., 462., 0)
    endif
endfunction

// Fuera el menú, ya en negro. La primera vez sigue Sel_Fin (partida); entre mapas, Etapa_MontarEn.
function Men_Fin takes nothing returns nothing
    local integer i = 0
    call DestroyTimer(GetExpiredTimer())
    loop
        exitwhen i > 11
        call Men_Quitar(Men_Hex[i])
        set Men_Hex[i] = null
        set i = i + 1
    endloop
    call Men_Quitar(Men_Hov)
    call Men_Quitar(Men_HovC)
    call RemoveUnit(Men_Esfera)
    set Men_Hov = null
    set Men_HovC = null
    set Men_Esfera = null
    set i = 0
    loop
        exitwhen i > 5
        call DestroyTextTag(Sel_Tx[i])
        set Sel_Tx[i] = null
        set i = i + 1
    endloop
    set Men_Cam = false
    if Men_Primera then
        set Men_Primera = false
        call TimerStart(CreateTimer(), 0., false, function Sel_Fin)
        return
    endif
    call PauseTimer(Sel_CamT)
    call RemoveUnit(Sel_Fondo)
    call RemoveUnit(Sel_Nebula)
    call RemoveUnit(Sel_Portal)
    call RemoveUnit(Sel_Ancla)
    set Sel_Fondo = null
    set Sel_Nebula = null
    set Sel_Portal = null
    set Sel_Ancla = null
    set i = 0
    loop
        exitwhen i > 11
        if Men_Vis[i] != null then
            call DestroyFogModifier(Men_Vis[i])
            set Men_Vis[i] = null
        endif
        set i = i + 1
    endloop
    call SetFloatGameState(GAME_STATE_TIME_OF_DAY, Men_HoraV)
    call ResetToGameCamera(0)
    call Etapa_MontarEn()
endfunction

function Men_Negro takes nothing returns nothing
    call DestroyTimer(GetExpiredTimer())
    if Men_Primera then
        call Title_Black(0, 255, 0.6)
    else
        call Pres_Black(0, 255, 0.6)
    endif
    call TimerStart(CreateTimer(), 0.7, false, function Men_Fin)
endfunction

function Men_Elegir takes integer e returns nothing
    set Men_On = false
    call PauseTimer(Men_RelojT)
    call UI_Click(Men_Host)
    set Esc_Elegido = e
    if e != 13 and not Men_Jugado[e] then
        set Men_Jugado[e] = true
        set Men_Hechos = Men_Hechos + 1
    endif
    if e == 13 then
        call Men_Nombre(12)
    else
        call Sel_TxPon(4, Esc_Nom[e], 0.026, 961., 410., Men_NomN[e])
        call Sel_TxPon(5, "", 0.016, 961., 462., 0)
    endif
    call SetUnitAnimation(Men_Esfera, "birth")
    call QueueUnitAnimation(Men_Esfera, "stand")
    call TimerStart(CreateTimer(), 1.0, false, function Men_Negro)
endfunction

// Reloj a cero: uno de los que faltan al azar (o la Torre).
function Men_Azar takes nothing returns nothing
    local integer i = 0
    local integer n = 0
    local integer r
    if Men_Hechos >= 12 then
        call Men_Elegir(13)
        return
    endif
    set r = GetRandomInt(1, 12 - Men_Hechos)
    loop
        exitwhen i > 11
        if not Men_Jugado[Men_Esc[i]] then
            set n = n + 1
            if n == r then
                call Men_Elegir(Men_Esc[i])
                return
            endif
        endif
        set i = i + 1
    endloop
    call Men_Elegir(13)
endfunction

function Men_Encima takes nothing returns nothing
    local integer c = LoadInteger(Men_HT, GetHandleId(GetTriggeringTrackable()), 0)
    if not Men_On or Men_Enc == c then
        return
    endif
    set Men_Enc = c
    call UI_Over(Men_Host)
    if c < 12 then
        call Sel_Mover(Men_Hov, Men_PX[c], Men_PY[c], 395.)
        call Title_Show(Men_Hov, true)
        call Title_Show(Men_HovC, false)
    else
        call Title_Show(Men_Hov, false)
        call Title_Show(Men_HovC, Men_Hechos >= 12)
    endif
    call Men_Nombre(c)
endfunction

function Men_Clic takes nothing returns nothing
    local integer c = LoadInteger(Men_HT, GetHandleId(GetTriggeringTrackable()), 0)
    if not Men_On then
        return
    endif
    if c == 12 then
        if Men_Hechos >= 12 then
            call Men_Elegir(13)
        else
            call UI_Error(Men_Host)
        endif
    elseif Men_Hechos >= 12 or Men_Jugado[Men_Esc[c]] then
        call UI_Error(Men_Host)
    else
        call Men_Elegir(Men_Esc[c])
    endif
endfunction

// Placa de clic (sólo el anfitrión tiene modelo) a 150 delante del ojo del menú.
function Men_Track takes string model, real px, integer kind returns nothing
    local string path = ""
    local trackable t
    if GetLocalPlayer() == Player(Men_Host) then
        set path = model
    endif
    set t = CreateTrackable(path, Sel_PX(px, 150.), Sel_EY + 150., 0.)
    call SaveInteger(Men_HT, GetHandleId(t), 0, kind)
    call TriggerRegisterTrackableHitEvent(Men_HitT, t)
    call TriggerRegisterTrackableTrackEvent(Men_EncT, t)
    set t = null
endfunction

// Placas del anfitrión actual (una vez por anfitrión: los trackables no se pueden quitar).
function Men_Pistas takes nothing returns nothing
    local integer i = 0
    if Men_TrackDe == Men_Host then
        return
    endif
    set Men_TrackDe = Men_Host
    loop
        exitwhen i > 11
        call Men_Track("war3mapImported\\MenHitF" + I2S(Men_Fila[i]) + ".mdx", Men_PX[i], i)
        set i = i + 1
    endloop
    call Men_Track("war3mapImported\\MenHitC.mdx", 961., 12)
endfunction

function Men_Datos takes nothing returns nothing
    if Men_HT != null then
        return
    endif
    set Men_HT = InitHashtable()
    set Men_HitT = CreateTrigger()
    call TriggerAddAction(Men_HitT, function Men_Clic)
    set Men_EncT = CreateTrigger()
    call TriggerAddAction(Men_EncT, function Men_Encima)
    set Men_RelojT = CreateTimer()
''' + datos + r'''endfunction

function Men_Tic takes nothing returns nothing
    local integer h
    if not Men_On then
        return
    endif
    set Men_Seg = Men_Seg - 1
    set h = Men_Anfitrion()
    if h != Men_Host then
        set Men_Host = h
        call Men_Pistas()
    endif
    call Men_Textos()
    if Men_Seg <= 0 then
        call Men_Azar()
    endif
endfunction

// Con la cámara ya en su sitio: hexágonos, brillos, esfera, textos, placas y reloj.
function Men_Mostrar takes nothing returns nothing
    local integer i = 0
    local integer k
    local real s
    call Men_Datos()
    set Sel_CamD = 1280.
    set Sel_CamZ = 1117.
    set Sel_CamDur = 0.
    set Sel_EX = Sel_CX
    set Sel_EY = Sel_HY - 1280.
    set Sel_EZ = Sel_GZ + 1117.
    set Men_Host = Men_Anfitrion()
    set Men_Enc = -1
    set Men_Seg = 30
    loop
        exitwhen i > 11
        set k = Men_Piel[i]
        if Men_Jugado[Men_Esc[i]] or Men_Hechos >= 12 then
            set k = Men_PielG[i]
        endif
        set Men_Hex[i] = Title_Pic('uidb', Men_PX[i], Men_PY[i], 170., 170., 400., k)
        call Sel_Mover(Men_Hex[i], Men_PX[i], Men_PY[i], 400.)
        set i = i + 1
    endloop
    set Men_Hov = Title_Pic('uidg', 961., 123., 184., 184., 395., 'XMbr')
    call Sel_Mover(Men_Hov, 961., 123., 395.)
    call Title_Show(Men_Hov, false)
    set Men_HovC = Title_Pic('uidg', 961., 432.323669, 440., 440., 1900., 'XMbr')
    call Sel_Mover(Men_HovC, 961., 432.323669, 1900.)
    call Title_Show(Men_HovC, false)
    // La esfera de la antigua selección de jefes (Boss_Efectos) sobre el portal: 380 px a 2000.
    set Men_Esfera = Sel_Modelo('ubs0', 2000.)
    set s = 380. * (0.544 / 718.18930543) * 2000. / (2. * 78.54)
    call Esc_Pon(Men_Esfera, s, s, s)
    call SetUnitAnimation(Men_Esfera, "birth")
    call QueueUnitAnimation(Men_Esfera, "stand")
    set i = 0
    loop
        exitwhen i > 5
        set Sel_Tx[i] = CreateTextTag()
        call SetTextTagPermanent(Sel_Tx[i], true)
        call SetTextTagVisibility(Sel_Tx[i], true)
        set i = i + 1
    endloop
    call Men_Pistas()
    call Men_Textos()
    call Men_Nombre(-1)
    set Men_On = true
    call TimerStart(Men_RelojT, 1., true, function Men_Tic)
endfunction

// Vuelo tras entrar al portal: fase 1 sube con él (766 en 70 ticks, tras 10 de pausa), fase 2 se aleja deprisa
// (hasta 1280 y 234 más arriba en 20 ticks). El telón sube con la cámara; la nebulosa de 0 a 872.
function Men_Anim takes nothing returns nothing
    local real f
    local real g
    local real z = Sel_CamZ
    set Men_T = Men_T + 1
    if Men_Fase == 1 then
        if Men_T <= 0 then
            return
        endif
        set f = Men_T / 70.
        set g = f * f * (3. - 2. * f)
        set z = 117. + 766. * g
        call SetUnitFlyHeight(Sel_Portal, 766. * g, RAbsBJ(z - Sel_CamZ) / 0.03)
        if Men_T >= 70 then
            set Men_Fase = 2
            set Men_T = 0
            set Men_D0 = Sel_CamD
        endif
    elseif Men_Fase == 2 then
        set f = Men_T / 20.
        set g = 1. - (1. - f) * (1. - f)
        set Sel_CamD = Men_D0 + (1280. - Men_D0) * g
        set z = 883. + 234. * g
    endif
    call SetUnitFlyHeight(Sel_Fondo, z, RAbsBJ(z - Sel_CamZ) / 0.03)
    call SetUnitFlyHeight(Sel_Nebula, 0.872 * (z - 117.), 0.872 * RAbsBJ(z - Sel_CamZ) / 0.03)
    set Sel_CamZ = z
    if Men_Fase == 2 and Men_T >= 20 then
        call PauseTimer(Men_AnimT)
        set Men_Fase = 0
        call Men_Mostrar()
    endif
endfunction

function Men_Subir takes nothing returns nothing
    set Men_Fase = 1
    set Men_T = -10
    if Men_AnimT == null then
        set Men_AnimT = CreateTimer()
    endif
    call TimerStart(Men_AnimT, 0.03, true, function Men_Anim)
endfunction

// v33z: cada 0,03 s, los personajes que quedan avanzan 10,5 (350/s) hacia el portal con su Walk (repetida a su
// duración) y la cámara se acerca un poco (800 → 700 en 2,4 s); al llegar se ocultan. Con todos dentro (o a los 3,9 s),
// el vuelo con el portal (Men_Subir) y el menú de escenarios.
function Sel_Salir takes nothing returns nothing
    local integer p = 0
    local integer n = 0
    local integer k
    local real x
    local real y
    local real dx
    local real dy
    local real d
    local real f
    set Sel_SalN = Sel_SalN + 1
    set f = RMinBJ(1., Sel_SalN / 80.)
    set Sel_CamD = 800. - 100. * f * f * (3. - 2. * f)
    loop
        exitwhen p > 11
        if Sel_Heroe[p] != null and not IsUnitHidden(Sel_Heroe[p]) then
            set x = GetUnitX(Sel_Heroe[p])
            set y = GetUnitY(Sel_Heroe[p])
            set dx = Sel_CX - x
            set dy = Sel_HY + 850. - y
            set d = SquareRoot(dx * dx + dy * dy)
            if d <= 10.5 or Sel_SalN >= 130 then
                call DestroyEffect(Sel_Luz[p])
                set Sel_Luz[p] = null
                call ShowUnit(Sel_Heroe[p], false)
            else
                call SetUnitX(Sel_Heroe[p], x + dx * 10.5 / d)
                call SetUnitY(Sel_Heroe[p], y + dy * 10.5 / d)
                set k = Sel_Tipo(Sel_Heroe[p])
                if ModuloInteger(Sel_SalN, Sel_WalkN[k]) == 0 then
                    call SetUnitAnimationByIndex(Sel_Heroe[p], Sel_WalkI[k])
                endif
                set n = n + 1
            endif
        endif
        set p = p + 1
    endloop
    if n == 0 then
        call PauseTimer(Sel_SalT)
        call DestroyTimer(Sel_SalT)
        set Sel_SalT = null
        set Men_Primera = true
        set Men_Cam = true
        call Men_Subir()
    endif
endfunction

'''
a = src.index(U('// v33y: cada 0,03 s, los personajes que quedan avanzan'))
b = src.index('function Sel_Cerrar takes nothing returns nothing\n')
assert a < b and src.count(U('// v33y: cada 0,03 s, los personajes que quedan avanzan')) == 1
src = src[:a] + U(MEN) + src[b:]

VOLVER = r'''// v33z: entre mapas (Etapa_Montar, por nombre, ya en negro): el menú de escenarios con la cámara donde acaba el vuelo.
function Men_Volver takes nothing returns nothing
    local location l = Location(Sel_CX, Sel_HY)
    local rect rc
    local integer p = 0
    local real s = (0.544 / 718.18930543) * 3800.
    set Sel_GZ = GetLocationZ(l)
    call RemoveLocation(l)
    set l = null
    set Sel_EX = Sel_CX
    set Sel_EY = Sel_HY - 1280.
    set Sel_EZ = Sel_GZ + 1117.
    // El mapa que se deja cuenta como jugado (también si se empezó sin menú).
    if Esc_Elegido >= 0 and Esc_Elegido <= 12 and Esc_Elegido != 8 and not Men_Jugado[Esc_Elegido] then
        set Men_Jugado[Esc_Elegido] = true
        set Men_Hechos = Men_Hechos + 1
    endif
    set Men_HoraV = GetFloatGameState(GAME_STATE_TIME_OF_DAY)
    call SetFloatGameState(GAME_STATE_TIME_OF_DAY, 19.)
    set rc = Rect(Sel_CX - 2600., Sel_HY - 1600., Sel_CX + 2600., Sel_HY + 2800.)
    loop
        exitwhen p > 11
        set Men_Vis[p] = CreateFogModifierRect(Player(p), FOG_OF_WAR_VISIBLE, rc, true, true)
        call FogModifierStart(Men_Vis[p])
        set p = p + 1
    endloop
    call RemoveRect(rc)
    set rc = null
    set Sel_Ancla = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'dumi', Sel_CX, Sel_HY, 0.)
    set Sel_Fondo = Sel_Modelo('usF0', 3480.)
    call Esc_Pon(Sel_Fondo, s, s, s)
    set Sel_Nebula = Sel_Modelo('usN0', 2910.)
    call Sel_Mover(Sel_Nebula, 961., 540., 2910.)
    call Esc_Pon(Sel_Nebula, 2.14, 2.14, 2.14)
    set Sel_Portal = Sel_Modelo('usG0', 2130.)
    call SetUnitFlyHeight(Sel_Portal, 766., 0.)
    call Esc_Pon(Sel_Portal, 1.3, 1.3, 1.3)
    call SetUnitAnimation(Sel_Portal, "birth")
    call QueueUnitAnimation(Sel_Portal, "stand")
    set Men_Primera = false
    set Men_Cam = true
    set Sel_CamD = 1280.
    set Sel_CamZ = 1117.
    set Sel_CamDur = 0.
    call SetCameraBoundsToRect(bj_mapInitialCameraBounds)
    call SetCameraTargetController(Sel_Ancla, 0., 0., false)
    if Sel_CamT == null then
        set Sel_CamT = CreateTimer()
    endif
    call Sel_Camara()
    call TimerStart(Sel_CamT, 0.03, true, function Sel_Camara)
    call Men_Mostrar()
    call Pres_Black(255, 0, 0.6)
endfunction

'''
cambia('function Inicio_Arranque takes nothing returns nothing\n', VOLVER + 'function Inicio_Arranque takes nothing returns nothing\n')

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v33z: vuelo con el portal y menú de escenarios')
