#!/usr/bin/env python3
"""v30p (04/12/2026), sobre v30o. Pedido de Leon tras jugar la v30o:
- Supervivientes y lo protegido quietos (sin Deambular 'Awan').
- Armas: todas las tiers con el daño de la T1 (v27s); v30n lo había pisado con una tabla por tier.
- Fallar la wave 3 ya no da maldiciones (antes salían justo antes de los resultados); la misión del mapa da sus 2
  mejoras siempre y su fallo ya no maldice el mapa siguiente.
- Cristales: hasta 10 por wave (sin tope de recogida).
- Resultados: 10 s más para leer al acabar.
- Proteger: cada golpe enemigo quita el 1 % de su vida máxima (aguanta 100). Zonas: cuentan aunque haya enemigos.
- Texttag encima de cada objetivo (zona, vida de lo protegido y de los objetivos, huida de la presa, contrarreloj).
- Village Protectors: el cambio de zona va antes de la misión de la wave (la misión se creaba en la zona vieja).
- Rachas: una tarjeta por jugador (lo nuevo del mismo jugador entra en la suya); al morir, la racha perdida corta su
  audio y entra delante, sin las rachas suyas pendientes (los multikill pendientes salen después).
- Jefes: refuerzos fijos (sin subir por jugadores); sin portales: cada 15 s sale un grupo desde el propio jefe, con el
  efecto de llamada y el nombre del mapa de origen 2 s, sin animación.
- 5 s tras limpiar la wave antes de cerrar la misión (para recoger lo último).
- Tus mejoras: también las que están al máximo (ya no sale «todas al máximo»).
- Caza: la presa con el doble de vida de una élite y 90 s para matarla.
- Village Protectors: todas las cajas de munición activas desde el principio de cada tramo.
Uso: v30p.py ENTRADA_V30O.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'PuntX_Hud' in src and 'Obj_TxTodo' not in src and 'Lan_Reg' not in src
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


def funcion(nombre):
    m = re.search(r'^ *function ' + nombre + r' takes.*?^ *endfunction\n', src, re.S | re.M)
    assert m, nombre
    return m.group(0)


def cambia_en(nombre, viejo, nuevo, veces=1):
    global src
    f = funcion(nombre)
    viejo, nuevo = U(viejo), U(nuevo)
    assert f.count(viejo) == veces, (nombre, f.count(viejo), viejo[:160])
    src = src.replace(f, f.replace(viejo, nuevo))


def reemplaza(nombre, nuevo):
    global src
    f = funcion(nombre)
    src = src.replace(f, U(nuevo.lstrip('\n')))


def antes_de(nombre, codigo):
    global src
    f = funcion(nombre)
    src = src.replace(f, U(codigo.lstrip('\n')) + '\n' + f)


def despues_de(nombre, codigo):
    global src
    f = funcion(nombre)
    src = src.replace(f, f + '\n' + U(codigo.lstrip('\n')))


# ---------------------------------------------------------------- globales
cambia('integer Cri_Sol = 0\n', '''integer Cri_Sol = 0
// v30p
texttag array Obj_TT
trigger Pro_Trg = null
boolean Ola_Gracia = false
boolean Tramo_Antes = false
integer Racha_ActPid = -1
integer Racha_ActTipo = 0
string Racha_ActSon = ""
''')

# ---------------------------------------------------------------- quietos
cambia_en('Res_Crear', "            call UnitAddAbility(Res_U[Res_N], 'Aloc')\n", "            call UnitAddAbility(Res_U[Res_N], 'Aloc')\n            call UnitRemoveAbility(Res_U[Res_N], 'Awan')\n")
cambia_en('Pro_Crear', '    call TriggerRegisterUnitEvent(Mis_Trg, Pro_U, EVENT_UNIT_DEATH)\n', '''    call TriggerRegisterUnitEvent(Mis_Trg, Pro_U, EVENT_UNIT_DEATH)
    call UnitRemoveAbility(Pro_U, 'Awan')
    call ExecuteFunc("Pro_RegistrarDano")
''')

# ---------------------------------------------------------------- armas: daño de la T1 en todas las tiers
cambia_en('Arm_Datos', '''    set Arm_Dano[48] = 2376.
''', '''    set Arm_Dano[48] = 2376.
    // v30p: otra vez todas las tiers con el daño de la T1 (v27s; Leon). Sólo las cartas de daño lo suben.
    set i = 0
    loop
        exitwhen i > 48
        set Arm_Dano[i] = Arm_Dano[i - ModuloInteger(i, 7)]
        set i = i + 1
    endloop
''')

# ---------------------------------------------------------------- maldiciones y premio de la misión del mapa
cambia_en('Mis_Fin', '''        if not Esc_Final then
            set Mal_PremioRojo = true''', '''        // v30p: la wave 3 ya no maldice (los resultados vienen detrás).
        if not Esc_Final and Mis_Ola < 3 then
            set Mal_PremioRojo = true''')
cambia_en('Mis_Fin', '                        call Mal_Sortear(p, 2, 3, 4)\n', '                        // v30p: sin maldiciones por la misión del mapa.\n')
cambia_en('Lar_Mapa', 'local boolean gana = Mis_LargaRes == 1 and not Esc_Final', 'local boolean gana = not Esc_Final')

# ---------------------------------------------------------------- cristales: hasta 10 por wave
cambia_en('Cri_Tope', 'return IMinBJ(Mis_LargaMeta, 7 * IMaxBJ(1, Mis_Ola))', 'return Mis_LargaMeta')
cambia_en('Bolsa_Soltar', 'or Mis_LargaProg >= Cri_Tope() or Cri_Sol >= Cri_Tope() - Cri_Base + 3 then', 'or Cri_Sol >= 10 then')

# ---------------------------------------------------------------- resultados: 10 s más
cambia_en('Punt_Calcular', '''    if Rush_Modo then
        call PuntG_Dar()
    endif''', '''    if Rush_Modo then
        call PuntG_Dar()
        // v30p: 10 s para leer todo al acabar.
        set Punt_Sale = Punt_Sale + 10.
    endif''')

# ---------------------------------------------------------------- 5 s de margen tras limpiar la wave
cambia('function Ola_Premiar takes nothing returns nothing\n', 'function Ola_PremiarYa takes nothing returns nothing\n')
despues_de('Ola_PremiarYa', '''
function Ola_PremiarFin takes nothing returns nothing
    call DestroyTimer(GetExpiredTimer())
    set Ola_Gracia = false
    call Ola_PremiarYa()
endfunction

// v30p: 5 s para recoger lo que dejaron los últimos antes de cerrar la misión.
function Ola_Premiar takes nothing returns nothing
    set Ola_Gracia = true
    call TimerStart(CreateTimer(), 5., false, function Ola_PremiarFin)
endfunction
''')
cambia('''    if Ola_PremioOn then
        return
    endif
    // v30k: el cuadro no tapa la charla''', '''    if Ola_PremioOn or Ola_Gracia then
        return
    endif
    // v30k: el cuadro no tapa la charla''')

# ---------------------------------------------------------------- proteger y zonas
despues_de('Jefe_Resiste', '''
// v30p: lo protegido pierde el 1 % de su vida máxima por golpe enemigo, sea cual sea el daño (aguanta 100).
function Pro_Golpe takes nothing returns nothing
    local unit u = GetTriggerUnit()
    local real d = GetEventDamage()
    local real m = GetUnitState(u, UNIT_STATE_MAX_LIFE) * 0.01
    local integer k = GetPlayerId(GetOwningPlayer(GetEventDamageSource()))
    if u != Pro_U or d <= 0. or GetWidgetLife(u) <= 0.405 then
        set u = null
        return
    endif
    if k < WAVE_DEFAULT_OWNER_MIN or k > WAVE_DEFAULT_OWNER_MAX then
        call Jefe_Resiste(u, d)
    elseif d > m then
        call Jefe_Resiste(u, d - m)
    elseif GetWidgetLife(u) - ( m - d ) > 0.405 then
        call SetWidgetLife(u, GetWidgetLife(u) - ( m - d ))
    endif
    set u = null
endfunction

function Pro_RegistrarDano takes nothing returns nothing
    if Pro_Trg == null then
        set Pro_Trg = CreateTrigger()
        call TriggerAddAction(Pro_Trg, function Pro_Golpe)
    endif
    if Pro_U != null then
        call TriggerRegisterUnitEvent(Pro_Trg, Pro_U, EVENT_UNIT_DAMAGED)
    endif
endfunction
''')
cambia_en('Mis_Tic2', '                if dentro and not enemigo then\n', '                // v30p: cuenta aunque haya enemigos dentro.\n                if dentro then\n')

# ---------------------------------------------------------------- texttags sobre los objetivos
antes_de('Mis_Previa', '''
// v30p: texttag i sobre un objetivo (para todos); s vacío lo quita. n: letras sin códigos de color.
function Obj_Tx takes integer i, string s, integer n, real x, real y, real z returns nothing
    if s == "" then
        if Obj_TT[i] != null then
            call DestroyTextTag(Obj_TT[i])
            set Obj_TT[i] = null
        endif
        return
    endif
    if Obj_TT[i] == null then
        set Obj_TT[i] = CreateTextTag()
        call SetTextTagPermanent(Obj_TT[i], true)
        call SetTextTagColor(Obj_TT[i], 255, 255, 255, 255)
    endif
    call SetTextTagText(Obj_TT[i], s, 0.024)
    call SetTextTagPos(Obj_TT[i], x - 5.5 * n, y, z)
endfunction

function Obj_Pct takes unit u returns integer
    return R2I(100. * GetWidgetLife(u) / RMaxBJ(1., GetUnitState(u, UNIT_STATE_MAX_LIFE)) + 0.5)
endfunction

// v30p: lo que se ve encima de cada objetivo según la misión.
function Obj_TxTodo takes nothing returns nothing
    local integer i = 0
    local integer v
    local string s
    loop
        exitwhen i > 7
        set s = ""
        if Mis_Estado == 0 and i < Obj_N then
            if Mis_Tipo == 5 and Obj_On[i] then
                set s = "Zona " + I2S(R2I(Obj_T[i])) + "/15 s"
                call Obj_Tx(i, "|cffffdc50" + s + "|r", StringLength(s), Obj_X[i], Obj_Y[i], 120.)
            elseif Mis_Tipo == 4 and Obj_On[i] and Obj_U[i] != null then
                set s = "Vida " + I2S(Obj_Pct(Obj_U[i])) + " %"
                call Obj_Tx(i, "|cffd080ff" + s + "|r", StringLength(s), GetUnitX(Obj_U[i]), GetUnitY(Obj_U[i]), 220.)
            elseif Mis_Tipo == 6 and i == 0 and Pro_U != null and UnitAlive(Pro_U) then
                set v = Obj_Pct(Pro_U)
                set s = "Vida " + I2S(v) + " %"
                if v > 50 then
                    call Obj_Tx(i, "|cff60ff60" + s + "|r", StringLength(s), GetUnitX(Pro_U), GetUnitY(Pro_U), 300.)
                else
                    call Obj_Tx(i, "|cffff5050" + s + "|r", StringLength(s), GetUnitX(Pro_U), GetUnitY(Pro_U), 300.)
                endif
            endif
        endif
        if Mis_Estado == 0 and Mis_Tipo == 7 and i == 0 and Caz_Fase == 2 and Caz_U != null and UnitAlive(Caz_U) then
            set s = "Escapa en " + I2S(Mis_Resta) + " s"
            call Obj_Tx(i, "|cffd080ff" + s + "|r", StringLength(s), GetUnitX(Caz_U), GetUnitY(Caz_U), 260.)
        elseif Mis_Estado == 0 and Mis_Tipo == 8 and Mis_CT0 >= 0. and i < 2 then
            set s = "Quedan " + I2S(Mis_Resta) + " s"
            if i == 0 and DevJefe != null and UnitAlive(DevJefe) then
                call Obj_Tx(i, "|cffff9050" + s + "|r", StringLength(s), GetUnitX(DevJefe), GetUnitY(DevJefe), 420.)
            elseif i == 1 and DevJefeB != null and UnitAlive(DevJefeB) then
                call Obj_Tx(i, "|cffff9050" + s + "|r", StringLength(s), GetUnitX(DevJefeB), GetUnitY(DevJefeB), 420.)
            else
                set s = ""
            endif
        endif
        if s == "" then
            call Obj_Tx(i, "", 0, 0., 0., 0.)
        endif
        set i = i + 1
    endloop
endfunction
''')
cambia_en('Mis_Tic2', '''    set h = null
    set e = null
endfunction''', '''    call Obj_TxTodo()
    set h = null
    set e = null
endfunction''')
cambia_en('Obj_Limpiar', '''        set Obj_On[i] = false
        set Obj_T[i] = 0.''', '''        set Obj_On[i] = false
        set Obj_T[i] = 0.
        if Obj_TT[i] != null then
            call DestroyTextTag(Obj_TT[i])
            set Obj_TT[i] = null
        endif''')

# ---------------------------------------------------------------- Village Protectors: zona antes de la misión
cambia_en('Ola_SeguirYa', '''    if Esc_Elegido == 3 and ( ( Tramo == 0 and JefePres_Ronda >= 3 ) or ( Tramo == 1 and JefePres_Ronda >= 5 ) ) then''', '''    if Tramo_Antes then
        // v30p: ya se cruzó al empezar la misión (Ola_Seguir).
        set Tramo_Antes = false
        call Fase_Siguiente()
    elseif Esc_Elegido == 3 and ( ( Tramo == 0 and JefePres_Ronda >= 3 ) or ( Tramo == 1 and JefePres_Ronda >= 5 ) ) then''')
reemplaza('Ola_Seguir', '''
function Ola_SeguirMis takes nothing returns nothing
    if GetExpiredTimer() != null then
        call DestroyTimer(GetExpiredTimer())
    endif
    call ExecuteFunc("Mis_Empezar")
    set Mis_PreT = TimerGetElapsed(s__RapidPair_clock)
    call TimerStart(CreateTimer(), 17., false, function Ola_SeguirFin)
endfunction

// v30n: misión, armas MVP y maldiciones de la wave siguiente; la wave empieza 17 s después.
// v30p: en Village Protectors, si toca cambiar de zona, primero se cruza y la misión se crea en la zona nueva.
function Ola_Seguir takes nothing returns nothing
    set Mis_Ola = Mis_Ola + 1
    if Esc_Elegido == 3 and ( ( Tramo == 0 and JefePres_Ronda + 2 >= 3 ) or ( Tramo == 1 and JefePres_Ronda + 2 >= 5 ) ) then
        set Tramo_Antes = true
        set Tramo_Cogida = false
        call ExecuteFunc("Tramo_Ya")
        call TimerStart(CreateTimer(), 1.2, false, function Ola_SeguirMis)
        return
    endif
    call Ola_SeguirMis()
endfunction
''')
cambia_en('Tramo_Entrar', '''    set Jefe_Espera = false
    if Tramo_Cogida then
        call ExecuteFunc("Ref_Empezar")
    endif
    call Fase_Siguiente()''', '''    // v30p: si se cruzó antes de la misión, la wave empieza después (Ola_SeguirYa).
    if Tramo_Antes then
        return
    endif
    set Jefe_Espera = false
    if Tramo_Cogida then
        call ExecuteFunc("Ref_Empezar")
    endif
    call Fase_Siguiente()''')

# ---------------------------------------------------------------- rachas: una tarjeta por jugador y racha perdida delante
antes_de('Racha_Poner', '''
// v30p: corta un sonido de racha que esté sonando.
function Racha_Callar takes string f returns nothing
    local integer i = 0
    loop
        exitwhen i >= Racha_SonN
        if Racha_SonF[i] == f then
            call StopSound(Racha_SonH[i], false, false)
        endif
        set i = i + 1
    endloop
endfunction
''')
cambia_en('Racha_Poner', '''    local integer i= 0
    if tipo == 2 or tipo == 3 then''', '''    local integer i= 0
    local integer j= 0
    // v30p: racha perdida o combo roto: fuera sus rachas pendientes, corta lo suyo que suena y entra delante.
    if tipo == 4 then
        loop
            exitwhen i >= Racha_ColaN
            if Racha_ColaPid[i] == p and Racha_ColaTipo[i] == 2 then
                set j = i
                loop
                    exitwhen j >= Racha_ColaN - 1
                    set Racha_ColaTexto[j] = Racha_ColaTexto[j + 1]
                    set Racha_ColaSon[j] = Racha_ColaSon[j + 1]
                    set Racha_ColaDur[j] = Racha_ColaDur[j + 1]
                    set Racha_ColaPid[j] = Racha_ColaPid[j + 1]
                    set Racha_ColaTipo[j] = Racha_ColaTipo[j + 1]
                    set j = j + 1
                endloop
                set Racha_ColaN = Racha_ColaN - 1
            else
                set i = i + 1
            endif
        endloop
        if Racha_Espera > 0. and Racha_ActPid == p and Racha_ActTipo != 4 then
            call Racha_Callar(Racha_ActSon)
            set Racha_Espera = 0.
        endif
        if Racha_ColaN >= 12 then
            set Racha_ColaN = 11
        endif
        set i = 0
        loop
            exitwhen i >= Racha_ColaN or Racha_ColaTipo[i] != 4
            set i = i + 1
        endloop
        set j = Racha_ColaN
        loop
            exitwhen j <= i
            set Racha_ColaTexto[j] = Racha_ColaTexto[j - 1]
            set Racha_ColaSon[j] = Racha_ColaSon[j - 1]
            set Racha_ColaDur[j] = Racha_ColaDur[j - 1]
            set Racha_ColaPid[j] = Racha_ColaPid[j - 1]
            set Racha_ColaTipo[j] = Racha_ColaTipo[j - 1]
            set j = j - 1
        endloop
        set Racha_ColaTexto[i] = texto
        set Racha_ColaSon[i] = son
        set Racha_ColaDur[i] = dur
        set Racha_ColaPid[i] = p
        set Racha_ColaTipo[i] = tipo
        set Racha_ColaN = Racha_ColaN + 1
        return
    endif
    if tipo == 2 or tipo == 3 then''')
cambia_en('Racha_Paso', '''        call Racha_Anunciar(Racha_ColaTexto[0], Racha_ColaPid[0])
        call Racha_Sonar(Racha_ColaSon[0])''', '''        call Racha_Anunciar(Racha_ColaTexto[0], Racha_ColaPid[0])
        set Racha_ActPid = Racha_ColaPid[0]
        set Racha_ActTipo = Racha_ColaTipo[0]
        set Racha_ActSon = Racha_ColaSon[0]
        call Racha_Sonar(Racha_ColaSon[0])''')
cambia_en('Racha_Anunciar', '''    // Huecos ocupados por tarjetas que se quedan''', '''    // v30p: una tarjeta por jugador: lo nuevo del mismo jugador entra en la suya (sea racha o multikill).
    loop
        exitwhen k > 4
        if Racha_CActiva[k] and not Racha_CSale[k] and Racha_CPid[k] == p then
            set Racha_CTexto[k] = texto
            set Racha_CAnchoL[k] = I2R(Racha_Largo(texto)) * 4.5 * 0.020 / 0.017
            set Racha_CFin[k] = 5.
            set Racha_CVer[k] = Racha_CVer[k] + 1
            set Racha_Ver = Racha_Ver + 1
            return
        endif
        set k = k + 1
    endloop
    set k = 0
    // Huecos ocupados por tarjetas que se quedan''')

# ---------------------------------------------------------------- jefes: refuerzos fijos y llamada desde el jefe
cambia('call Sorteo_Elites(( 4 + IMaxBJ(1, DevWave_Jug) ) / 2)', 'call Sorteo_Elites(( 4 + IntegerTertiaryOp(Rush_Modo, 1, IMaxBJ(1, DevWave_Jug)) ) / 2)')
cambia('call DevWave_Sorteo(DevWave_NTipos , ( 16 + IMaxBJ(1, DevWave_Jug) ) / 2)', 'call DevWave_Sorteo(DevWave_NTipos , ( 16 + IntegerTertiaryOp(Rush_Modo, 1, IMaxBJ(1, DevWave_Jug)) ) / 2)')
cambia_en('Por_Sacar', 'local integer n = ( 6 + IMaxBJ(1, DevWave_Jug) ) / 2', 'local integer n = 4')
cambia_en('Por_Sacar', '    call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Human\\\\MassTeleport\\\\MassTeleportCaster.mdl", Por_X[i], Por_Y[i]))\n', '')
cambia_en('Por_Tic', '''        elseif Por_Est[i] == 2 then''', '''        elseif Por_Est[i] == 3 then
            // v30p: efecto de llamada en el jefe durante 1,5 s.
            set alguno = true
            if t >= Por_Sig[i] then
                if Por_Fx[i] != null then
                    call DestroyEffect(Por_Fx[i])
                    set Por_Fx[i] = null
                endif
                set Por_Est[i] = 0
            endif
        elseif Por_Est[i] == 2 then''')
antes_de('Por_LanzarA', '''
// v30p: sin portales: el grupo sale del propio jefe b (0 A, 1 B), con el efecto de llamada y el nombre del mapa de
// origen 2 s encima, sin animación.
function Por_Llamar takes integer b returns nothing
    local unit j = DevJefe
    local integer f = b * 3
    local integer i
    local texttag t
    if b != 0 then
        set j = DevJefeB
    endif
    if j == null or GetWidgetLife(j) <= 0.405 or Ronda_Wave == 0 or not s__Wave_isOperational(Ronda_Wave) then
        set j = null
        return
    endif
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
    set Por_X[f] = GetUnitX(j)
    set Por_Y[f] = GetUnitY(j)
    if Por_Fx[f] != null then
        call DestroyEffect(Por_Fx[f])
    endif
    set Por_Fx[f] = AddSpecialEffectTarget("war3mapImported\\\\Bondage Blue SD.mdx", j, "origin")
    set Por_Sig[f] = TimerGetElapsed(s__RapidPair_clock) + 1.5
    set Por_Est[f] = 3
    if Por_Reloj == null then
        set Por_Reloj = CreateTimer()
    endif
    call TimerStart(Por_Reloj, 0.03, true, function Por_Tic)
    set t = CreateTextTag()
    call SetTextTagText(t, "|cffffcc00" + Esc_Nom[Por_Esc[f]] + "|r", 0.020)
    call SetTextTagPosUnit(t, j, 140.)
    call SetTextTagVelocity(t, 0., 0.0125)
    call SetTextTagPermanent(t, false)
    call SetTextTagLifespan(t, 2.)
    call SetTextTagFadepoint(t, 1.5)
    call Por_Sacar(f)
    set t = null
    set j = null
endfunction
''')
cambia_en('Por_LanzarA', '''        call Por_Lanzar(0)
        call TimerStart(DevJefe_Portal, GetRandomReal(30., 37.5), false, function Por_LanzarA)''', '''        call Por_Llamar(0)
        call TimerStart(DevJefe_Portal, 15., false, function Por_LanzarA)''')
cambia_en('Por_LanzarB', '''        call Por_Lanzar(1)
        call TimerStart(DevJefeB_Portal, GetRandomReal(30., 37.5), false, function Por_LanzarB)''', '''        call Por_Llamar(1)
        call TimerStart(DevJefeB_Portal, 15., false, function Por_LanzarB)''')

# ---------------------------------------------------------------- Tus mejoras: también las que están al máximo
cambia_en('Info_Llenar', '        if q > 0 and q < 7 then\n', '        if q > 0 then\n')
cambia_en('Info_Llenar', '        if t > 0 and t < 7 then\n', '        if t > 0 then\n')
cambia_en('Info_Llenar', '            if n > 0 and q < 7 then\n', '            if n > 0 then\n')

# ---------------------------------------------------------------- Caza: presa más dura y 90 s
cambia_en('Caz_Crear', '    call SetUnitMoveSpeed(Caz_U, 300.)\n', """    call SetUnitMoveSpeed(Caz_U, 300.)
    // v30p: el doble de vida que una élite de la wave (Leon).
    call BM_VidaMax(Caz_U, R2I(Bono_Base(Caz_U) + 0.5))
    call SetWidgetLife(Caz_U, GetUnitState(Caz_U, UNIT_STATE_MAX_LIFE))
""")
cambia_en('Caz_Crear', '    set Mis_Resta = 60\n', '    set Mis_Resta = 90\n')
cambia_en('Mis_Tic2', 'set k = IMaxBJ(0, 60 - R2I(now - Caz_T0))', 'set k = IMaxBJ(0, 90 - R2I(now - Caz_T0))')
cambia_en('Mis_Tic2', 'if now - Caz_T0 >= 60. then', 'if now - Caz_T0 >= 90. then')
cambia('|cffff5050Mátalo|r antes de |cffffcc0060 s|r."', '|cffff5050Mátalo|r antes de |cffffcc0090 s|r."')

# ---------------------------------------------------------------- Village Protectors: todas las cajas en cada tramo
cambia_en('Recarga_Ronda', """    if Rush_Modo then
        set n = IMaxBJ(1,""", """    // v30p: en Village Protectors cada tramo es su escenario: todas desde el principio (Leon).
    if Rush_Modo and Esc_Elegido != 3 then
        set n = IMaxBJ(1,""")

out = src.replace('\n', '\r\n') if crlf else src
Path(sys.argv[2]).write_bytes(out.encode('latin-1'))
print('v30p listo')
