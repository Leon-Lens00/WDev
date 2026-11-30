#!/usr/bin/env python3
"""v24l (25/11/2026), sobre v24k: lo que vio Leon al jugar v24k (docs/planes/devmission-v24l.md), aprobado con
"dicho esto adelante" y sus respuestas: T2 tras la oleada 3 y T3 tras la 5; indicador de bolsas en pantalla como el de
la tienda (icono y esfera dorada); Pacto de sombras "+20 % daño, +10 % vel.; los enemigos te hacen +25 %". Además:
palabras pegadas en los diálogos, sonidos del panel (abrir y tecleo, sacados de su grabación), ESC sólo del jugador
rojo y voces nativas de la unidad que habla.
Uso: v24l.py ENTRADA.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


# ---------------------------------------------------------------- globales nuevas
cambia('''integer DevWave_ColaF= 0
''', '''integer DevWave_ColaF= 0
// v24l: élite prevista de la oleada (suelta bolsa); las extra (refuerzos, cartas) no.
boolean array DevWave_ColaB
boolean Bolsa_Prev = false
unit array Bolsa_Icono
unit array Bolsa_Esfera
// v24l: mano especial de armas nuevas en los descansos de ciclo.
boolean array ArmC_Esp
integer array ArmC_EspN
integer Arm_LlenarP = 0
boolean Arm_DeArma = false
// v24l: el jefe resiste el 75 % del daño que no es de armas.
unit Jefe_ResU = null
real Jefe_ResPend = 0.
timer Jefe_ResReloj = null
// v24l: Pacto de sombras: +25 % de daño recibido.
boolean array Her_Pacto
trigger Pacto_Tr = null
// v24l: revivir a los 30 s sin vidas.
timer array Rev_Reloj
texttag array Rev_Tx
integer array Rev_Resta
integer Rev_P = -1
// v24l: sonidos y voces del diálogo.
sound Dlg_SndAbrir = null
sound Dlg_SndEscribir = null
boolean Dlg_Escribe = false
integer Dlg_VozPend = -1
''')

# ---------------------------------------------------------------- 1. mutaciones: valor por nivel y Súper élite
cambia('''    if n <= 0 then
        return 0
    elseif n >= 6 then
        return 8
    endif
    return n + 1
endfunction''', '''    // v24l: 1, 2, 3, 4, 5, 7 (antes 2-8; Leon: nivel 1 demasiado fuerte).
    if n <= 0 then
        return 0
    elseif n >= 6 then
        return 7
    endif
    return n
endfunction''')
cambia('''function Sup_Cal takes integer L returns integer
    local integer x = GetRandomInt(1, 100) + 6 * (IMaxBJ(1, L) - 1)''', '''function Sup_Cal0 takes integer L returns integer
    local integer x = GetRandomInt(1, 100) + 6 * (IMaxBJ(1, L) - 1)''')
cambia('''    return 0
endfunction

// v24h: valor de la estadística t con calidad q''', '''    return 0
endfunction

// v24l: la calidad no pasa de nivel - 1 (nivel 1: sólo q0).
function Sup_Cal takes integer L returns integer
    return IMinBJ(Sup_Cal0(L), IMinBJ(4, IMaxBJ(0, L - 1)))
endfunction

// v24h: valor de la estadística t con calidad q''')
cambia('''        set Sup_RQM[i * 12 + b] = GetRandomInt(0, 4)''',
       '''        set Sup_RQM[i * 12 + b] = GetRandomInt(0, IMinBJ(4, IMaxBJ(0, L - 1)))''')
cambia('''            set Sup_RQ[i * 48 + b * 4 + k] = GetRandomInt(0, 4)''',
       '''            set Sup_RQ[i * 48 + b * 4 + k] = GetRandomInt(0, IMinBJ(4, IMaxBJ(0, L - 1)))''')

# ---------------------------------------------------------------- 2-3. jefes: escala de la élite-jefe y llamadas
cambia('''        if IsWaveEventBoss() then
            set Jefe_Elite=u
        elseif DevWave_ColaI < DevWave_ColaF then
            set p=DevWave_ColaP[DevWave_ColaI]
            set DevWave_ColaI=DevWave_ColaI + 1
        endif''', '''        // v24l: sólo las élites previstas sueltan bolsa (clave 5; se escribe siempre por si se reusa el handle).
        call SaveBoolean(DevWave_HT, GetHandleId(u), 5, false)
        if IsWaveEventBoss() then
            set Jefe_Elite=u
            // v24l: como jefe, escala × 2,5 (élite 1,6 -> 4,0).
            call SetUnitScale(u, 4., 4., 4.)
        elseif DevWave_ColaI < DevWave_ColaF then
            set p=DevWave_ColaP[DevWave_ColaI]
            call SaveBoolean(DevWave_HT, GetHandleId(u), 5, DevWave_ColaB[DevWave_ColaI])
            set DevWave_ColaI=DevWave_ColaI + 1
        endif''')
cambia('''                    set DevWave_ColaP[DevWave_ColaF]=p
                    set DevWave_ColaF=DevWave_ColaF + 1''', '''                    set DevWave_ColaP[DevWave_ColaF]=p
                    set DevWave_ColaB[DevWave_ColaF]=false
                    set DevWave_ColaF=DevWave_ColaF + 1''')
cambia('''                set DevWave_ColaP[DevWave_ColaF]=p
                set DevWave_ColaF=DevWave_ColaF + 1''', '''                set DevWave_ColaP[DevWave_ColaF]=p
                set DevWave_ColaB[DevWave_ColaF]=Bolsa_Prev
                set DevWave_ColaF=DevWave_ColaF + 1''')
cambia('''                call DevWave_Elite(DevWave_EliteSig - 1)''', '''                set Bolsa_Prev=true
                call DevWave_Elite(DevWave_EliteSig - 1)
                set Bolsa_Prev=false''')
cambia('''    set DevJefe=GetWaveEventUnit()
    set DevJefe_Llamadas=0
''', '''    set DevJefe=GetWaveEventUnit()
    // v24l: las llamadas sólo vuelven a 0 al empezar la oleada (Ronda_Lanzar): el segundo jefe sigue la cuenta.
''')
cambia('''    set Mut_Inicio = TimerGetElapsed(s__RapidPair_clock)
    call Bolsa_Ronda()''', '''    set Mut_Inicio = TimerGetElapsed(s__RapidPair_clock)
    set DevJefe_Llamadas=0
    call Bolsa_Ronda()''')

# ---------------------------------------------------------------- 4. Mutación Evo: 1 votada y 1 sorpresa por grupo
cambia('''        if Cua_Primera[p] == 0 and Cua_Cnt[Cua_Paso[p]] >= 2 then''',
       '''        // v24l: una carta por grupo (la segunda sale al azar): la primera ya cierra el paso.
        if Cua_Primera[p] == 0 and Cua_Cnt[Cua_Paso[p]] >= 99 then''')
for k, g in ((0, 'jefe'), (1, 'élite'), (2, 'comunes')):
    cambia(f'''    set Cua_PasoNom[{k}] = "Mutación Evo · {g}, elige 2 ({k + 1}/3)"''',
           f'''    set Cua_PasoNom[{k}] = "Mutación Evo · {g}, elige 1 ({k + 1}/3)"''')
cambia('''function Cua_Recuento takes nothing returns nothing
    local integer k = 0
    local integer c
    loop
        exitwhen k > 2
        set c = Cua_GanaUna(k, - 1, k)
        call Cua_GanaUna(k, c, 3 + k)''', '''function Cua_Recuento takes nothing returns nothing
    local integer k = 0
    local integer c
    local integer r
    loop
        exitwhen k > 2
        set c = Cua_GanaUna(k, - 1, k)
        // v24l: la segunda, al azar entre las demás del grupo; se anuncia al empezar la oleada (Cua_MuestraFin).
        set Cua_Gana[3 + k] = - 1
        if Cua_Cnt[k] >= 2 then
            set r = GetRandomInt(0, Cua_Cnt[k] - 2)
            if r >= c then
                set r = r + 1
            endif
            set Cua_Gana[3 + k] = Cua_Cand[k * 5 + r]
            set Cua_GanaV[3 + k] = 0
            set Cua_GanaE[3 + k] = 2
        endif''')
# La muestra (8 s antes de la oleada) no enseña la sorpresa.
cambia('''    if Cua_Gana[3 + k] >= 0 then
        set s = s + "|n|n" + Mut_TierCol''', '''    if Cua_Gana[3 + k] >= 0 and not Cua_MuestraOn then
        set s = s + "|n|n" + Mut_TierCol''')
cambia('''        call Hud_Ver(Mut_Ico2[p * 3 + k], shown and Cua_Gana[3 + k] >= 0)''',
       '''        call Hud_Ver(Mut_Ico2[p * 3 + k], shown and Cua_Gana[3 + k] >= 0 and not Cua_MuestraOn)''')
cambia('''    local string s = Mut_GanaNom(0, "|cffff5064", "|r, ") + "|r, " + Mut_GanaNom(1, "|cffff5064", "|r, ") + "|r, " + Mut_GanaNom(2, "|cffff5064", "|r, ") + "|r"
    set Cua_MuestraOn = false''', '''    local string s = ""
    local string z = ""
    local integer k = 0
    set Cua_MuestraOn = false
    // v24l: las votadas y, aparte, las sorpresas (Cua_Gana[3 + k]).
    loop
        exitwhen k > 2
        if Cua_Gana[k] >= 0 then
            if s != "" then
                set s = s + ", "
            endif
            set s = s + "|cffff5064" + Cua_Nom[Cua_Gana[k]] + "|r"
        endif
        if Cua_Gana[3 + k] >= 0 then
            if z != "" then
                set z = z + ", "
            endif
            set z = z + "|cffffc040" + Cua_Nom[Cua_Gana[3 + k]] + "|r"
        endif
        set k = k + 1
    endloop''')
cambia('''            call DisplayTimedTextToPlayer(Player(p), 0, 0, 8, "Mutación Evo: " + s)''',
       '''            call DisplayTimedTextToPlayer(Player(p), 0, 0, 8, "Mutación Evo: " + s)
            if z != "" then
                call DisplayTimedTextToPlayer(Player(p), 0, 0, 10, "Mutación sorpresa: " + z)
            endif''')

# ---------------------------------------------------------------- 5. técnicas a nivel 1 y tiers como las armas
cambia('''            set Tec_Niv[p * 200 + x] = Tec_Ini[x]''', '''            // v24l: todas las técnicas empiezan en nivel 1 (sin cartas de aprender).
            set Tec_Niv[p * 200 + x] = IMaxBJ(1, Tec_Ini[x])''')
cambia('''    if t <= 1 then
        set q = 0
    elseif t <= 3 then
        set q = t - 1
    else
        set q = 2 * (t - 2)
    endif
    return r >= q''', '''    // v24l: como las armas (Arm_Req): T2 tras la oleada 3, T3 tras la 5...
    if t <= 1 then
        set q = 0
    else
        set q = (2 * t - 1) * Ronda_Paso
    endif
    return r >= q''')

# ---------------------------------------------------------------- 6. tiers y armas nuevas por ciclos de 2 oleadas
cambia('''    // v24k: un tier nuevo cada 2 oleadas (Leon): T2 tras la oleada 1, T3 tras la 3, T4 tras la 5...
    if t <= 1 then
        return 0
    endif
    return (2 * t - 3) * Ronda_Paso''', '''    // v24l: T2 tras la oleada 3, T3 tras la 5 (Leon; los mapas siguientes continúan las oleadas).
    if t <= 1 then
        return 0
    endif
    return (2 * t - 1) * Ronda_Paso''')
cambia('''            set s = "Tras la ronda " + I2S(Arm_Req(k + 1))''',
       '''            set s = "Tras la oleada " + I2S(Arm_Req(k + 1) / Ronda_Paso)''')
cambia('''        set s = "Disponible tras la ronda " + I2S(Arm_Req(t))''',
       '''        set s = "Disponible tras la oleada " + I2S(Arm_Req(t) / Ronda_Paso)''')
cambia('''    if nu > 0 then
        set su = u[GetRandomInt(0, nu - 1)]
        call ArmC_Poner(p, i, 86, su)''', '''    // v24l: mano especial de los descansos de ciclo: sólo armas que no tiene (hasta 5); elige 1.
    if ArmC_Esp[p] and nw > 0 then
        loop
            exitwhen i > 4 or nw <= 0
            set j = GetRandomInt(0, nw - 1)
            call ArmC_Poner(p, i, 87, w[j])
            set nw = nw - 1
            set w[j] = w[nw]
            set i = i + 1
        endloop
        set ArmC_EspN[p] = i
        set Cop_Log = "armas mano especial j" + I2S(p) + ": " + I2S(i) + " armas nuevas"
        call ExecuteFunc("Cop_Anotar")
        return
    endif
    // v24l: fuera de esa mano no salen armas nuevas.
    set ArmC_Esp[p] = false
    set nw = 0
    if nu > 0 then
        set su = u[GetRandomInt(0, nu - 1)]
        call ArmC_Poner(p, i, 86, su)''')
cambia('''    // v22v: 5 cartas en Armas.
    if Cua_Modo[p] == 3 then
        return 5''', '''    // v22v: 5 cartas en Armas. v24l: la mano especial, las que haya.
    if Cua_Modo[p] == 3 then
        if ArmC_Esp[p] then
            return ArmC_EspN[p]
        endif
        return 5''')
cambia('''            set ArmC_Total[p] = ArmC_Quedan[p]
            call ArmC_Cartas(p)''', '''            set ArmC_Total[p] = ArmC_Quedan[p]
            // v24l: descanso de ciclo (tras las oleadas 1, 3 y 5) con armas por tener: una mano especial más.
            if not ArmC_Esp[p] and Ronda_Pasadas() >= Ronda_Paso and ModuloInteger(Ronda_Pasadas() / Ronda_Paso, 2) == 1 then
                set j = 0
                loop
                    exitwhen j > 6 or ArmC_Esp[p]
                    if Arm_Tier[p * 7 + j] <= 0 then
                        set ArmC_Esp[p] = true
                    endif
                    set j = j + 1
                endloop
                if ArmC_Esp[p] then
                    set ArmC_Quedan[p] = ArmC_Quedan[p] + 1
                    set ArmC_Total[p] = ArmC_Total[p] + 1
                endif
            endif
            call ArmC_Cartas(p)''')
cambia('''    if ArmC_Quedan[p] <= 0 and not comp then
        return
    endif
    call ArmC_Efecto(p, x, e, Her_Cal[k])''', '''    if ArmC_Quedan[p] <= 0 and not comp then
        return
    endif
    set ArmC_Esp[p] = false
    call ArmC_Efecto(p, x, e, Her_Cal[k])''')
# Munición llena de un jugador (revivir); se llama por nombre con Arm_LlenarP.
cambia('''// v18y: al cerrarse el cuadro de resultados (Ronda_DescansoEmpezar, por nombre): suerte, refrescos y cartas.''',
       '''// v24l: al revivir (con vida o con la cuenta), sus armas llenas (por nombre, con Arm_LlenarP).
function ArmC_Llenar takes nothing returns nothing
    local integer p = Arm_LlenarP
    local integer c = 0
    local integer i
    loop
        exitwhen c > 6
        set i = p * 7 + c
        if c != 5 and Arm_Tier[i] > 0 then
            set Arm_Clip[i] = Arm_MagJ(p, c * 6 + Arm_Tier[i] - 1)
            set Arm_Rva[i] = Arm_ResJ(p, c * 6 + Arm_Tier[i] - 1)
        endif
        set c = c + 1
    endloop
endfunction

// v18y: al cerrarse el cuadro de resultados (Ronda_DescansoEmpezar, por nombre): suerte, refrescos y cartas.''')

# ---------------------------------------------------------------- 7. bolsas y runas
cambia('''    set Bolsa_NC = 2 + jug
''', '''    // v24l: crecen con la oleada: 2 + jugadores + (Wave - 1).
    set Bolsa_NC = 2 + jug + IMaxBJ(0, (r + Ronda_Paso - 1) / Ronda_Paso - 1)
''')
cambia('''    set Bolsa_T[Bolsa_N] = 35.''', '''    // v24l: 60 s (antes 35).
    set Bolsa_T[Bolsa_N] = 60.''')
cambia('''    elseif RazaE_K(id) >= 0 and u != Jefe_Elite then
        call Bolsa_Soltar(GetUnitX(u), GetUnitY(u), 1)
    elseif RazaJ_K(id) >= 0 or u == Jefe_Elite then
        set a = GetRandomReal(0., 360.)
        loop
            exitwhen k > 2
            call Bolsa_Soltar(GetUnitX(u) + 140. * Cos((a + 120. * k) * bj_DEGTORAD), GetUnitY(u) + 140. * Sin((a + 120. * k) * bj_DEGTORAD), 2)
            set k = k + 1
        endloop
    endif''', '''    elseif RazaE_K(id) >= 0 and u != Jefe_Elite then
        // v24l: sólo las élites previstas de la oleada (las extra sueltan runas, no bolsa).
        if LoadBoolean(DevWave_HT, GetHandleId(u), 5) then
            call RemoveSavedBoolean(DevWave_HT, GetHandleId(u), 5)
            call Bolsa_Soltar(GetUnitX(u), GetUnitY(u), 1)
        endif
    elseif RazaJ_K(id) >= 0 or u == Jefe_Elite then
        // v24l: cada jefe, 1 bolsa (antes 3).
        call Bolsa_Soltar(GetUnitX(u), GetUnitY(u), 2)
    endif''')
cambia('''    set Cur_T[Cur_N] = 30.''', '''    // v24l: 10 s (antes 30).
    set Cur_T[Cur_N] = 10.''')

# Localizador de la bolsa más cercana (como el de la tienda: icono y esfera, aquí dorada).
# (DevTienda_Poner acaba en CR CR LF: el ancla es el comentario siguiente.)
cambia('''// v14h (scripts/v14h.py): puntos de la tienda''', '''// v24l: localizador de la bolsa de oro más cercana a su héroe, en el borde de la pantalla (como el de la tienda).
function Bolsa_Poner takes integer p, integer cam returns nothing
    local integer e
    local integer i = 0
    local real bx = 0.
    local real by = 0.
    local real dx
    local real dy
    local real dz
    local real r
    local real px
    local real py
    local real t
    local real m = 1000000000000.
    local unit h = Game_Hero[p]
    local unit u = Bolsa_Icono[p]
    if u == null then
        set h = null
        return
    endif
    if Bolsa_N > 0 and Ronda_Activa and HealthBars__Visible and GetUnitTypeId(h) != 0 then
        loop
            exitwhen i >= Bolsa_N
            if Bolsa_U[i] != null then
                set dx = GetUnitX(Bolsa_U[i]) - GetUnitX(h)
                set dy = GetUnitY(Bolsa_U[i]) - GetUnitY(h)
                if dx * dx + dy * dy < m then
                    set m = dx * dx + dy * dy
                    set bx = GetUnitX(Bolsa_U[i])
                    set by = GetUnitY(Bolsa_U[i])
                endif
            endif
            set i = i + 1
        endloop
    endif
    if m >= 1000000000000. then
        if not IsUnitHidden(u) then
            call ShowUnit(u, false)
            call ShowUnit(Bolsa_Esfera[p], false)
        endif
        set u = null
        set h = null
        return
    endif
    set e=s__Camera_eye[cam]
    set dx=bx - s__VECTOR3_x[e]
    set dy=by - s__VECTOR3_y[e]
    set dz=UserInterface_GetTerrainZ(bx , by) + 60. - s__VECTOR3_z[e]
    set e=s__Camera_axisZ[cam]
    set r=RMaxBJ(1., dx * s__VECTOR3_x[e] + dy * s__VECTOR3_y[e] + dz * s__VECTOR3_z[e])
    set e=s__Camera_axisX[cam]
    set px=961. + ( dx * s__VECTOR3_x[e] + dy * s__VECTOR3_y[e] + dz * s__VECTOR3_z[e] ) / ( SCREEN_WIDTH * r ) * 718.18930543
    set e=s__Camera_axisY[cam]
    set py=432.323669 - ( dx * s__VECTOR3_x[e] + dy * s__VECTOR3_y[e] + dz * s__VECTOR3_z[e] ) / ( SCREEN_HEIGHT * r ) * 387.73819261
    if Shop_Open[p] or ( px >= 0. and px <= 1920. and py >= 0. and py <= 864. ) then
        if not IsUnitHidden(u) then
            call ShowUnit(u, false)
            call ShowUnit(Bolsa_Esfera[p], false)
        endif
    else
        set dx=px - 961.
        set dy=py - 432.323669
        set t=1000000.
        if dx > 0.01 then
            set t=RMinBJ(t, ( 1863. - 961. ) / dx)
        elseif dx < - 0.01 then
            set t=RMinBJ(t, ( 58. - 961. ) / dx)
        endif
        if dy > 0.01 then
            set t=RMinBJ(t, ( 803. - 432.323669 ) / dy)
        elseif dy < - 0.01 then
            set t=RMinBJ(t, ( 63. - 432.323669 ) / dy)
        endif
        call HealthBars__Place(u , cam , 961. + dx * t , 432.323669 + dy * t , 398.)
        call HealthBars__Place(Bolsa_Esfera[p] , cam , 961. + dx * t , 432.323669 + dy * t , 398.)
        if IsUnitHidden(u) then
            call ShowUnit(u, true)
            call ShowUnit(Bolsa_Esfera[p], true)
            call SetUnitAnimation(Bolsa_Esfera[p], "birth")
            call QueueUnitAnimation(Bolsa_Esfera[p], "stand")
        endif
    endif
    set u=null
    set h=null
endfunction

// v14h (scripts/v14h.py): puntos de la tienda''')
cambia('''        call ShowUnit(DevTienda_Esfera[p], false)
        // v18g: el aviso son dos piezas''', '''        call ShowUnit(DevTienda_Esfera[p], false)
        // v24l: localizador de bolsas (icono de cofre y esfera dorada; objetos_v24l.py, efectos_v24l.py).
        set Bolsa_Icono[p]=HealthBars__Dummy('hbjb' , p)
        call ShowUnit(Bolsa_Icono[p], false)
        set Bolsa_Esfera[p]=HealthBars__Dummy('ubjb' , p)
        call UnitAddAbility(Bolsa_Esfera[p], s__Interface_LOCUST_ID)
        call UnitRemoveAbility(Bolsa_Esfera[p], s__Interface_LOCUST_ID)
        call SetUnitScale(Bolsa_Esfera[p], 60. * ( 0.544 / 718.18930543 ) * 397. / ( 2. * 78.54 ), 60. * ( 0.544 / 718.18930543 ) * 397. / ( 2. * 78.54 ), 60. * ( 0.544 / 718.18930543 ) * 397. / ( 2. * 78.54 ))
        call ShowUnit(Bolsa_Esfera[p], false)
        // v18g: el aviso son dos piezas''')
cambia('''    call DevTienda_Poner(p , cam)
    // v16t-relojes''', '''    call DevTienda_Poner(p , cam)
    call Bolsa_Poner(p , cam)
    // v16t-relojes''')

# ---------------------------------------------------------------- 8. batería fuera; Pacto de sombras nuevo
cambia('''or x == 119 or x == 121 or x == 124 then
        return false''', '''or x == 119 or x == 121 or x == 124 or x == 81 or x == 88 then
        // v24l: fuera Batería (81; ya no hay recarga) y +1 vida (88).
        return false''')
cambia('''        set Bat_Limitada[p] = true
    elseif x == 85 then''', '''        // v24l: la maldición es recibir +25 % de daño (Pacto_Dano), no la batería.
        set Her_Pacto[p] = true
    elseif x == 85 then''')
cambia('''    set Cua_Des[80] = "+20 % daño, +10 % vel.;|nla batería se agota."''',
       '''    set Cua_Des[80] = "+20 % daño, +10 % vel.;|nlos enemigos te hacen|n+25 % de daño."''')
cambia('''function Game_Cuerpo takes integer p,real x,real y returns nothing''', '''// v24l: Pacto de sombras: el héroe recibe +25 % de daño de los enemigos (antes de aplicarse el golpe).
function Pacto_Dano takes nothing returns nothing
    local unit u = GetTriggerUnit()
    local unit s = GetEventDamageSource()
    local integer p = GetPlayerId(GetOwningPlayer(u))
    if p >= 0 and p < 12 and Her_Pacto[p] and s != null and GetEventDamage() > 0. and IsUnitEnemy(s, GetOwningPlayer(u)) and GetWidgetLife(u) > 0.405 then
        call SetWidgetLife(u, RMaxBJ(1., GetWidgetLife(u) - 0.25 * GetEventDamage()))
    endif
    set u = null
    set s = null
endfunction

function Game_Cuerpo takes integer p,real x,real y returns nothing''')
cambia('''    set Vidas_EnPartida[p] = true
    set Vidas_EnPie = Vidas_EnPie + 1
endfunction''', '''    set Vidas_EnPartida[p] = true
    set Vidas_EnPie = Vidas_EnPie + 1
    // v24l: Pacto de sombras (Pacto_Dano) y sin recarga de batería.
    if Pacto_Tr == null then
        set Pacto_Tr = CreateTrigger()
        call TriggerAddAction(Pacto_Tr, function Pacto_Dano)
    endif
    call TriggerRegisterUnitEvent(Pacto_Tr, Game_Hero[p], EVENT_UNIT_DAMAGED)
    call SetPlayerAbilityAvailable(Player(p), 'Aw0A', false)
endfunction''')

# ---------------------------------------------------------------- 9. vidas, revivir y barra del héroe
cambia('''constant integer Vidas_INICIO = 25''', '''// v24l: 5 al empezar y +3 por oleada (antes 25).
constant integer Vidas_INICIO = 5''')
cambia('''                call Oro_Dar(p, 300)
                set Bat_Cargas[p] = Bat_Cargas[p] + 2''', '''                call Oro_Dar(p, 300)
                // v24l: +3 vidas por oleada; con vidas, vuelve la reencarnación.
                set Vidas_Actual[p] = Vidas_Actual[p] + 3
                if UnitAlive(Game_Hero[p]) and GetUnitAbilityLevel(Game_Hero[p], 'Arei') == 0 then
                    call UnitAddAbility(Game_Hero[p], 'Arei')
                endif
                set Bat_Cargas[p] = Bat_Cargas[p] + 2''')
cambia('''                    call Vidas_Retirar(GetPlayerId(GetOwningPlayer(s__RapidPair_actor[this])))
                    call s__RapidPair_destroy(this)''', '''                    call Vidas_Retirar(GetPlayerId(GetOwningPlayer(s__RapidPair_actor[this])))
                    // v24l: sin vidas, revive a los 30 s (Rev_Empezar, por nombre).
                    set Rev_P = GetPlayerId(GetOwningPlayer(s__RapidPair_actor[this]))
                    call ExecuteFunc("Rev_Empezar")
                    call s__RapidPair_destroy(this)''')
cambia('''    call TimerStart(NewTimerEx(p), Vidas_INVULNERABLE, false, function Vidas_Fin)
    set u = null
endfunction''', '''    call TimerStart(NewTimerEx(p), Vidas_INVULNERABLE, false, function Vidas_Fin)
    // v24l: al revivir, armas llenas.
    set Arm_LlenarP = p
    call ExecuteFunc("ArmC_Llenar")
    set u = null
endfunction''')
cambia('''    call DestroyTimer(GetExpiredTimer())
    if Ronda_Descanso then
        return
    endif
    set Vidas_Perdida = true''', '''    call DestroyTimer(GetExpiredTimer())
    // v24l: si alguien revivió en la espera, no hay derrota.
    if Ronda_Descanso or Vidas_EnPie > 0 then
        return
    endif
    set Vidas_Perdida = true''')
cambia('''// v21d: -pj desbloquea todas las técnicas del personaje''', '''// v24l: sin vidas, el héroe revive a los 30 s donde cayó; cuenta en un texttag por encima de su barra (Leon).
function Rev_Quitar takes integer p returns nothing
    if Rev_Tx[p] != null then
        call DestroyTextTag(Rev_Tx[p])
        set Rev_Tx[p] = null
    endif
    if Rev_Reloj[p] != null then
        call PauseTimer(Rev_Reloj[p])
    endif
endfunction

function Rev_Tic takes nothing returns nothing
    local integer p = 0
    local integer o
    loop
        exitwhen p > 11 or Rev_Reloj[p] == GetExpiredTimer()
        set p = p + 1
    endloop
    if p > 11 then
        return
    endif
    if Vidas_EnPartida[p] or Vidas_Perdida or not Game_On[p] or ( p != Bot_P and GetPlayerSlotState(Player(p)) != PLAYER_SLOT_STATE_PLAYING ) then
        call Rev_Quitar(p)
        return
    endif
    set Rev_Resta[p] = Rev_Resta[p] - 1
    if Rev_Resta[p] > 0 then
        call SetTextTagText(Rev_Tx[p], "Revive en " + I2S(Rev_Resta[p]), 0.024)
        return
    endif
    call Rev_Quitar(p)
    call Game_Volver(p)
    if Vidas_Escudo[p] != null then
        call DestroyEffect(Vidas_Escudo[p])
    endif
    set Vidas_Escudo[p] = AddSpecialEffectTarget(Vidas_FX, Game_Hero[p], "origin")
    call TimerStart(NewTimerEx(p), Vidas_INVULNERABLE, false, function Vidas_Fin)
    if not Ronda_Descanso then
        call DevWave_AddTarget(Game_Hero[p])
        set o = WAVE_DEFAULT_OWNER_MIN
        loop
            exitwhen o > WAVE_DEFAULT_OWNER_MAX
            call UnitShareVision(Game_Hero[p], Player(o), true)
            set o = o + 1
        endloop
    endif
    set Arm_LlenarP = p
    call ExecuteFunc("ArmC_Llenar")
    call DisplayTimedTextToPlayer(Player(p), 0., 0., 4., "Has revivido.")
endfunction

function Rev_Empezar takes nothing returns nothing
    local integer p = Rev_P
    if p < 0 or p > 11 or Vidas_Perdida or Vidas_EnPartida[p] or not Game_On[p] then
        return
    endif
    if Rev_Reloj[p] == null then
        set Rev_Reloj[p] = CreateTimer()
    endif
    set Rev_Resta[p] = 30
    if Rev_Tx[p] == null then
        set Rev_Tx[p] = CreateTextTag()
    endif
    call SetTextTagText(Rev_Tx[p], "Revive en 30", 0.024)
    call SetTextTagPos(Rev_Tx[p], Vidas_X[p] - 60., Vidas_Y[p], 290.)
    call SetTextTagColor(Rev_Tx[p], 255, 210, 80, 255)
    call SetTextTagPermanent(Rev_Tx[p], true)
    call SetTextTagVisibility(Rev_Tx[p], true)
    call TimerStart(Rev_Reloj[p], 1., true, function Rev_Tic)
endfunction

// v21d: -pj desbloquea todas las técnicas del personaje''')
cambia('''            if e != Barras_HeroeEstado[p] then
                set Barras_HeroeEstado[p] = e
                if e > 100 then
                    call JefeTx_Texto(7000 + p, Barras_Heroe[p], Barras_Nombre(p), 0.018)
                else
                    call JefeTx_Texto(7000 + p, Barras_Heroe[p], Barras_Nombre(p) + "\\n" + Barras_Txt[e], 0.018)
                endif
            endif
            call SetTextTagPos(Barras_Heroe[p], GetUnitX(u) - 42., GetUnitY(u), 175. + GetUnitFlyHeight(u))''', '''            // v24l: también cambia con las vidas, que van detrás de la barra.
            if e + 1000 * IMaxBJ(0, Vidas_Actual[p]) != Barras_HeroeEstado[p] then
                set Barras_HeroeEstado[p] = e + 1000 * IMaxBJ(0, Vidas_Actual[p])
                if e > 100 then
                    call JefeTx_Texto(7000 + p, Barras_Heroe[p], Barras_Nombre(p), 0.018)
                else
                    call JefeTx_Texto(7000 + p, Barras_Heroe[p], Barras_Nombre(p) + "\\n" + Barras_Txt[e] + "  |cffff5064Vidas " + I2S(IMaxBJ(0, Vidas_Actual[p])) + "|r", 0.018)
                endif
            endif
            // v24l: más alta (antes 175) para no tapar la unidad.
            call SetTextTagPos(Barras_Heroe[p], GetUnitX(u) - 42., GetUnitY(u), 230. + GetUnitFlyHeight(u))''')

# ---------------------------------------------------------------- 10-11. sonido, barras y resistencia del jefe
cambia('''    call SetSoundVolume(s, IMaxBJ(1, R2I(I2R(v) * f + 0.5)))''',
       '''    // v24l: sonidos de D.O.N al 65 %.
    call SetSoundVolume(s, IMaxBJ(1, R2I(I2R(v) * f * 0.65 + 0.5)))''')
n = len(re.findall(r'call SetSoundVolume\(Ronda_Tema\[\d+\], 73\)', src))
assert n == 10, n
src = re.sub(r'call SetSoundVolume\(Ronda_Tema\[(\d+)\], 73\)', r'call SetSoundVolume(Ronda_Tema[\1], 84)', src)
armas = [l for l in re.findall(r'\n( *call UnitDamageTarget\([^\n]*Dano_TipoArma, null\))', src)
         if 'Dano_Ataque(6)' not in l]
assert len(armas) == 4, armas
for l in armas:
    sang = l[:len(l) - len(l.lstrip())]
    cambia('\n' + l + '\n', f'\n{sang}set Arm_DeArma = true\n{l}\n{sang}set Arm_DeArma = false\n')
cambia('''function Mvp_Golpe takes nothing returns nothing''', '''// v24l: el jefe recibe el 25 % del daño que no es de armas: se le devuelve el 75 % antes del golpe; si no cabe en
// su vida máxima, el resto en un temporizador de 0 s.
function Jefe_ResisteFin takes nothing returns nothing
    if Jefe_ResU != null and UnitAlive(Jefe_ResU) then
        call SetWidgetLife(Jefe_ResU, GetWidgetLife(Jefe_ResU) + Jefe_ResPend)
    endif
    set Jefe_ResPend = 0.
    set Jefe_ResU = null
endfunction

function Jefe_Resiste takes unit u, real r returns nothing
    local real v = GetWidgetLife(u)
    local real m = GetUnitState(u, UNIT_STATE_MAX_LIFE)
    if r <= 0. or v <= 0.405 then
        return
    endif
    if v + r <= m then
        call SetWidgetLife(u, v + r)
        return
    endif
    call SetWidgetLife(u, m)
    if Jefe_ResU != u then
        set Jefe_ResPend = 0.
    endif
    set Jefe_ResPend = Jefe_ResPend + v + r - m
    set Jefe_ResU = u
    if Jefe_ResReloj == null then
        set Jefe_ResReloj = CreateTimer()
    endif
    call TimerStart(Jefe_ResReloj, 0., false, function Jefe_ResisteFin)
endfunction

function Mvp_Golpe takes nothing returns nothing''')
cambia('''                if Her_Robo[k] > 0. and UnitAlive(Game_Hero[k]) then
                    call SetWidgetLife(Game_Hero[k], GetWidgetLife(Game_Hero[k]) + d * Her_Robo[k])
                endif
            endif
        endif''', '''                if Her_Robo[k] > 0. and UnitAlive(Game_Hero[k]) then
                    call SetWidgetLife(Game_Hero[k], GetWidgetLife(Game_Hero[k]) + d * Her_Robo[k])
                endif
            endif
            // v24l: el daño de cualquier habilidad también enciende la barra del enemigo.
            call Barras_Golpe(s, GetTriggerUnit())
            if GetTriggerUnit() == DevJefe and not Arm_DeArma then
                call Jefe_Resiste(GetTriggerUnit(), 0.75 * GetEventDamage())
            endif
        endif''')

# ---------------------------------------------------------------- 12. diálogos: ESC, sonidos, voces y huecos
cambia('''    call ConversationAdvance()
endfunction

function ConversationUI___ViewStart''', '''    // v24l: sólo el jugador rojo (dueño del diálogo) pasa las páginas.
    if GetPlayerId(GetTriggerPlayer()) != IMaxBJ(0, Game_First) then
        return
    endif
    call ConversationAdvance()
endfunction

function ConversationUI___ViewStart''')
# Voces nativas cada 2-3 páginas: (página, archivo); el hablante se comprueba con DialogueSpeaker.
VOCES = {0: 'TaurenWhat1', 3: 'CairneWhat2', 6: 'TaurenPissed2', 8: 'TaurenWhat2', 10: 'TaurenYes1', 13: 'CairneWarcry1',
         14: 'TaurenWhat3', 16: 'TaurenPissed3', 19: 'CairneWhat3', 22: 'TaurenWhat1', 25: 'CairneYes1',
         27: 'CairneWarcry1', 28: 'TaurenWhat2', 30: 'TaurenPissed4', 33: 'CairneWhat4', 36: 'TaurenWhat3',
         38: 'TaurenYes2', 41: 'CairneWarcry1'}
hab = dict((int(a), b) for a, b in re.findall(r'set DialogueSpeaker\[(\d+)\] = "(\w+)"', src))
for pg, f in VOCES.items():
    assert hab[pg] == ('TAUREN' if f.startswith('Tauren') else 'CAIRNE'), (pg, f, hab[pg])
ruta = lambda f: 'Units\\\\Orc\\\\' + ('Tauren' if f.startswith('Tauren') else 'Cairne') + '\\\\' + f + '.wav'
voz = '\n'.join(f'''    {'if' if i == 0 else 'elseif'} pg == {pg} then
        return "{ruta(f)}"''' for i, (pg, f) in enumerate(sorted(VOCES.items())))
cambia('''function ConversationUI___Render takes nothing returns nothing''', f'''// v24l: sonidos del panel (Leon; sacados de su grabación, sonidos_dialogo_v24l.py): al abrirse y un bucle de
// tecleo mientras se escribe.
function Dlg_Sonidos takes nothing returns nothing
    if Dlg_SndAbrir == null then
        set Dlg_SndAbrir = CreateSound("war3mapImported\\\\DialogoAbrir.wav", false, false, false, 10, 10, "")
        call SetSoundDuration(Dlg_SndAbrir, 1021)
        call SetSoundChannel(Dlg_SndAbrir, 0)
        set Dlg_SndEscribir = CreateSound("war3mapImported\\\\DialogoEscribir.wav", true, false, false, 10, 10, "")
        call SetSoundDuration(Dlg_SndEscribir, 2000)
        call SetSoundChannel(Dlg_SndEscribir, 0)
    endif
endfunction

function Dlg_Teclear takes boolean on returns nothing
    if on == Dlg_Escribe then
        return
    endif
    set Dlg_Escribe = on
    call Dlg_Sonidos()
    if on then
        call SetSoundVolume(Dlg_SndEscribir, 90)
        call StartSound(Dlg_SndEscribir)
    else
        call StopSound(Dlg_SndEscribir, false, false)
    endif
endfunction

// v24l: voz original de la unidad que habla, cada 2-3 páginas, según el tono de la línea.
function Dlg_VozArchivo takes integer pg returns string
{voz}
    endif
    return ""
endfunction

function Dlg_Voz takes nothing returns nothing
    local string f
    local sound s
    if Dlg_VozPend < 0 then
        return
    endif
    set f = Dlg_VozArchivo(Dlg_VozPend)
    set Dlg_VozPend = -1
    if f == "" then
        return
    endif
    set s = CreateSound(f, false, false, false, 10, 10, "")
    call SetSoundDuration(s, GetSoundFileDuration(f))
    call SetSoundChannel(s, 0)
    call SetSoundVolume(s, 120)
    call StartSound(s)
    call KillSoundWhenDone(s)
    set s = null
endfunction

function ConversationUI___Render takes nothing returns nothing''')
cambia('''    call ConversationUI___Render()
endfunction

function ConversationUI___ShowText''', '''    set Dlg_VozPend=ConversationUI___Page
    call ConversationUI___Render()
endfunction

function ConversationUI___ShowText''')
cambia('''    if ConversationUI___Closing > 0 then
        set ConversationUI___Closing=ConversationUI___Closing - 1''', '''    if ConversationUI___Closing > 0 then
        call Dlg_Teclear(false)
        set ConversationUI___Closing=ConversationUI___Closing - 1''')
cambia('''    call ConversationUI___PortraitState(not ConversationUI___Paused and ConversationUI___Cursor < DialogueEnd[ConversationUI___Page] , true)''',
       '''    call Dlg_Voz()
    call Dlg_Teclear(not ConversationUI___Paused and ConversationUI___Cursor < DialogueEnd[ConversationUI___Page])
    call ConversationUI___PortraitState(not ConversationUI___Paused and ConversationUI___Cursor < DialogueEnd[ConversationUI___Page] , true)''')
cambia('''    if DialogueLeft[ConversationUI___Page] then
        call SetUnitAnimationByIndex(ConversationUI___Frame, 4)
    else
        call SetUnitAnimationByIndex(ConversationUI___Frame, 2)
    endif
endfunction''', '''    if DialogueLeft[ConversationUI___Page] then
        call SetUnitAnimationByIndex(ConversationUI___Frame, 4)
    else
        call SetUnitAnimationByIndex(ConversationUI___Frame, 2)
    endif
    // v24l: sonido al abrirse el panel.
    call Dlg_Sonidos()
    call SetSoundVolume(Dlg_SndAbrir, 110)
    call StartSound(Dlg_SndAbrir)
endfunction''')
# Calentar los sonidos del diálogo y las voces (como Son_Calentar: el primer StartSound puede no sonar).
cambia('''function Son_CalentarOtra takes nothing returns nothing
    call Son_Calentar()''', '''// v24l: sonidos del diálogo y voces, a volumen 0 (no si ya se está escribiendo).
function Dlg_Calentar takes nothing returns nothing
    call Dlg_Sonidos()
    if not Dlg_Escribe and not ConversationUI___Active then
        call SetSoundVolume(Dlg_SndAbrir, 0)
        call StartSound(Dlg_SndAbrir)
        call StopSound(Dlg_SndAbrir, false, false)
        call SetSoundVolume(Dlg_SndEscribir, 0)
        call StartSound(Dlg_SndEscribir)
        call StopSound(Dlg_SndEscribir, false, false)
    endif
''' + ''.join(f'''    call Son_CeroP("{ruta(f)}", GetSoundFileDuration("{ruta(f)}"))
''' for f in sorted(set(VOCES.values()))) + '''endfunction

function Son_CalentarOtra takes nothing returns nothing
    call Dlg_Calentar()
    call Son_Calentar()''')

# Palabras pegadas: el hueco final de cada trozo no llega a verse; los trozos siguientes del mismo renglón se corren
# 1,1 espacios (0,0104 de pantalla por trozo, acumulado). Regresión de anchos: 0,0095 por espacio en fuente 0,027.
fin = {int(a): int(b) for a, b in re.findall(r'set DialogueEnd\[(\d+)\] = (\d+)', src)}
cuerpo = {(int(a), int(b)): c for a, b, c in re.findall(r'set DialogueBody(\d+)\[(\d+)\] = "([^"]*)"', src)}
ye = {(int(a), int(b)): c for a, b, c in re.findall(r'set DialogueY(\d+)\[(\d+)\] = (-?[\d.]+)', src)}
mover = {}
pares = 0
for pg, e in fin.items():
    acum = 0.
    for s in range(1, 12):
        if ye.get((s, pg)) != ye.get((s - 1, pg)):
            acum = 0.
            continue
        a, b = cuerpo.get((s - 1, e), ''), cuerpo.get((s, e), '')
        if a and b and a.endswith(' '):
            acum += 0.0104
            pares += 1
        if acum:
            mover[(s, pg)] = acum
assert pares == 103, pares


def corre(m):
    s, pg, v = int(m.group(1)), int(m.group(2)), m.group(3)
    if (s, pg) not in mover:
        return m.group(0)
    return f'set DialogueX{s}[{pg}] = {float(v) + mover[(s, pg)]:.6f}'


src, nx = re.subn(r'set DialogueX(\d+)\[(\d+)\] = (-?[\d.]+)', corre, src)
assert nx >= len(mover)

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print(f'v24l: {pares} huecos de diálogo, {len(mover)} trozos corridos; {len(VOCES)} voces; {len(armas)} daños de arma marcados')
