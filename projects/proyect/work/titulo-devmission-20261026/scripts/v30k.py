#!/usr/bin/env python3
"""v30k (03/12/2026), sobre v30j. Sólo en el Rush, salvo los resultados (más rápidos también en el modo normal).

Ajustes que pidió Leon al ver la v30j:
- Armas MVP: debajo de la barra de sobrecarga, en filas de 3; bajo cada icono, en el mismo texttag, el porcentaje y
  el nombre del arma. Sólo mientras se ve el cuadro de misión.
- Sin caídas: tolera 3 caídas del equipo; la 4.ª la hace fracasar.
- Supervivientes a escala 3, con el fuego azul (FountainOfSouls) en su origin; se rescatan a 260.
- Sin la marca del golem (FountainOfSouls donde bajaba la tienda) en el Rush.
- Evo de los enemigos con las tarjetas anchas de la súper élite ('DSC0' tintadas de rojo, icono a la izquierda):
  bajan en dos filas de 4 bajo las cartas del héroe y se barajan 12 veces (una cada 0,2 s, con SupTic.wav); al irse
  las cartas del héroe se encogen (×0,72) y van abajo a la izquierda en 2 columnas, a la derecha de las de la súper
  élite si están. Los textos se muestran en cada tick (en v30j no se veían).
- Los resultados esperan a que acabe la charla (Chr_Fase, máx. 30 s); van un 25 % más rápidos; la animación de
  muerte de quien menos puntos hizo dura 0,35 s más antes de congelarse.
- Muestras: en el Rush los enemigos sueltan «cristales de Evo» azules (CrystalShard, misión larga) y, con la misión
  Muestras, además «muestras de Evo» verdes (Glyph). No caducan; desaparecen al acabar la wave. Indicadores propios
  ('DMB9' cristal, 'DMBA' muestra) y esfera azul o verde. Las unidades que llama el jefe (grupos 800) y las de los
  portales no sueltan nada. Tabla de resultados del Rush con «MUESTRAS» y un cristal ('DSP6', puntos_v30k.py).
- Cuadro aparte para la misión larga, bajo el de la wave; el apartado Evo baja con ellos.
Fase 5 (lo que faltaba):
- Misiones fijas por mapa (Mis_Plan, Mis_Sabor), con nombre de su historia: 4 Destruir (5 objetivos en puntos de los
  enemigos, 'nDB0' barriles o 'nDB1' tótems), 5 Tomar zonas (3 zonas de munición: círculo en el suelo y 15 s sin
  enemigos dentro), 6 Proteger ('nDP0-2', los enemigos van a por él), 7 Caza (élite marcado a los 8 s que huye; 60 s;
  su indicador sale grande en el centro y se encoge hacia el borde) y 8 Contrarreloj (90 s desde que sale el primer
  jefe hasta matar a los dos).
Uso: v30k.py ENTRADA_V30J.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'Evo_Sortear' in src and 'Mis_Plan' not in src and 'Lan_Reg' not in src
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


def cambia_en(nombre, viejo, nuevo):
    global src
    f = funcion(nombre)
    viejo, nuevo = U(viejo), U(nuevo)
    assert f.count(viejo) == 1, (nombre, f.count(viejo), viejo[:120])
    src = src.replace(f, f.replace(viejo, nuevo))


def reemplaza(nombre, nuevo):
    global src
    f = funcion(nombre)
    assert src.count(f) == 1, nombre
    src = src.replace(f, U(nuevo))


# ---------------------------------------------------------------- globales
cambia('integer Mis_Tipo = 0\n', '''// v30k: misiones por mapa, objetivos, caza, contrarreloj, cristales/muestras y baraja Evo de tarjetas.
integer array Mis_Plan
string array Mis_Sabor
integer Mis_Resta = 0
real Mis_CT0 = -1.
integer Mis_ProPct = 100
integer Mis_ZonaS = 0
group Mis_G = null
trigger Mis_Trg = null
real Mis_PX = 0.
real Mis_PY = 0.
boolean Mis_Fuera = false
real Punt_ChrEspera = 0.
unit array Obj_U
real array Obj_X
real array Obj_Y
real array Obj_T
boolean array Obj_On
integer Obj_N = 0
image array Zon_Img
effect array Zon_Fx
unit Pro_U = null
unit Caz_U = null
effect Caz_Fx = null
integer Caz_Fase = 0
real Caz_T0 = -100.
real Caz_Pensar = 0.
unit array Caz_Ico
unit array Caz_Esf
unit array Obj_Ico
unit array Obj_Esf
integer array Obj_IcoTex
unit array Mue_Ico
unit array Mue_Esf
integer array Mue_IcoK
unit array Mis_Caja2
integer array Bolsa_K
integer Bolsa_Grupo = -1
integer array Evo_Tiro
real array Evo_Rt
string array Evo_CCorta
boolean array Evo_TV
integer array Evo_TxClave
integer Mis_Tipo = 0
''')

# ---------------------------------------------------------------- nombres y textos de las misiones
PLAN = [(4, 'Barriles de natilla'), (1, 'Pescadores atrapados'), (3, ''),
        (1, 'Peruanos sanos'), (2, ''), (8, 'Jefes de la Ciudadela'),
        (2, ''), (6, 'Barco mercante'), (7, 'Contramaestre de EVO'),
        (5, 'Cristales del pozo'), (1, 'Aldeanos'), (6, 'Pozo del Sol'),
        (5, 'Antenas de radio'), (4, 'Cajas de natilla del comedor'), (3, ''),
        (1, 'Pingüinos sanos'), (7, 'Pingüino espía'), (8, 'Yetix de natilla'),
        (1, 'Militares del transporte'), (2, ''), (5, 'Radiobalizas'),
        (4, 'Tambores de guerra'), (5, 'Tótems'), (7, 'Chamán'),
        (4, 'Obeliscos del ritual'), (6, 'Fuente del ritual'), (8, "Kael'thas")]
init = ['function Mis_PlanInit takes nothing returns nothing']
for i, (t, s) in enumerate(PLAN):
    init.append(f'    set Mis_Plan[{i}] = {t}')
    init.append(f'    set Mis_Sabor[{i}] = "{s}"')
init.append('endfunction\n')
PLANINIT = '\n'.join(init) + '\n'

reemplaza('Mis_Nombre', PLANINIT + r'''// Tipo de misión (genérico).
function Mis_Clase takes integer t returns string
    if t == 1 then
        return "Rescate"
    elseif t == 2 then
        return "Muestras de Evo"
    elseif t == 3 then
        return "Sin caídas"
    elseif t == 4 then
        return "Destruir"
    elseif t == 5 then
        return "Tomar zonas"
    elseif t == 6 then
        return "Proteger"
    elseif t == 7 then
        return "Caza"
    elseif t == 8 then
        return "Contrarreloj"
    endif
    return ""
endfunction

// v30k: el nombre de la historia del mapa si la misión es la del plan (Res_Crear puede cambiarla a Sin caídas).
function Mis_Nombre takes integer t returns string
    local integer i = Esc_Elegido * 3 + IMinBJ(3, IMaxBJ(1, Mis_Ola)) - 1
    if Mis_Plan[i] == t and Mis_Sabor[i] != null and Mis_Sabor[i] != "" then
        return Mis_Sabor[i]
    endif
    return Mis_Clase(t)
endfunction

function Mis_IcoId takes integer t returns integer
    if t <= 3 then
        return 'DMB0' + IMaxBJ(0, t - 1)
    endif
    return 'DMB4' + t - 4
endfunction
''')

reemplaza('Mis_Texto', r'''function Mis_Texto takes integer t returns string
    if t == 1 then
        return "Rescata a los " + I2S(Mis_Meta) + " supervivientes: quédate 2 s\njunto a cada uno. Los marca un fuego azul."
    elseif t == 2 then
        return "Recoge " + I2S(Mis_Meta) + " muestras verdes de Evo: las sueltan\nlos enemigos al morir y se van al acabar la wave."
    elseif t == 3 then
        return "Acaba la wave con " + I2S(Mis_Meta) + " caídas como mucho\nentre todo el equipo."
    elseif t == 4 then
        return "Destruye los " + I2S(Mis_Meta) + " objetivos repartidos\npor los puntos de los enemigos."
    elseif t == 5 then
        return "Toma las " + I2S(Mis_Meta) + " zonas: quédate 15 s en el círculo\nsin enemigos vivos dentro."
    elseif t == 6 then
        return "Protege el objetivo hasta acabar la wave:\nlos enemigos irán a por él."
    elseif t == 7 then
        return "Un élite marcado sale a los 8 s y huye.\nMátalo antes de 60 s."
    elseif t == 8 then
        return "Mata a los dos jefes en menos de " + I2S(Mis_Meta) + " s\ndesde que sale el primero."
    endif
    return ""
endfunction
''')

# ---------------------------------------------------------------- objetivos (antes de Res_Limpiar)
cambia('function Res_Limpiar takes nothing returns nothing\n', r'''// v30k: cristales (k 0, misión larga) y muestras (k 1, misión Muestras), desde Bolsa_Coger.
function Mis_Muestra2 takes integer k returns nothing
    if not Rush_Modo or Mis_Ola < 1 then
        return
    endif
    if k == 1 then
        if Mis_Tipo == 2 and Mis_Estado == 0 then
            call Mis_Avanza()
        endif
        return
    endif
    if Mis_LargaRes == 0 then
        set Mis_LargaProg = Mis_LargaProg + 1
        set Mis_Ver = Mis_Ver + 1
        if Mis_LargaProg >= Mis_LargaMeta then
            set Mis_LargaRes = 1
            call Chat_AvisoTodos(6., "|cff60ff60Misión larga cumplida:|r " + I2S(Mis_LargaMeta) + " cristales de Evo")
            call Racha_Sonar("Sound\\Interface\\QuestCompleted.wav")
        endif
    endif
endfunction

// v30k: Sin caídas tolera Mis_Meta (3) caídas del equipo.
function Mis_Caida takes nothing returns nothing
    if Rush_Modo and Mis_Tipo == 3 and Mis_Estado == 0 then
        set Mis_Prog = Mis_Prog + 1
        set Mis_Ver = Mis_Ver + 1
        if Mis_Prog > Mis_Meta then
            call Mis_Fallar()
        endif
    endif
endfunction

// v30k: al caer los 2 jefes (Contrarreloj).
function Mis_JefesFin takes nothing returns nothing
    if Rush_Modo and Mis_Tipo == 8 and Mis_Estado == 0 and Mis_CT0 >= 0. then
        call Mis_Cumplir()
    endif
endfunction

// v30k: objetivos de la wave (barriles, zonas, lo protegido) y la presa de la Caza.
function Obj_Limpiar takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i > 7
        if Obj_U[i] != null then
            call RemoveUnit(Obj_U[i])
            set Obj_U[i] = null
        endif
        if Zon_Img[i] != null then
            call ShowImage(Zon_Img[i], false)
            call DestroyImage(Zon_Img[i])
            set Zon_Img[i] = null
        endif
        if Zon_Fx[i] != null then
            call DestroyEffect(Zon_Fx[i])
            set Zon_Fx[i] = null
        endif
        set Obj_On[i] = false
        set Obj_T[i] = 0.
        set i = i + 1
    endloop
    set Obj_N = 0
    set Pro_U = null
    if Caz_Fx != null then
        call DestroyEffect(Caz_Fx)
        set Caz_Fx = null
    endif
    if Caz_U != null then
        if UnitAlive(Caz_U) then
            call RemoveUnit(Caz_U)
        endif
        set Caz_U = null
    endif
    set Caz_Fase = 0
    set Mis_CT0 = -1.
    set Mis_ZonaS = 0
endfunction

// Muerte de un objetivo, de lo protegido o de la presa (Mis_Trg).
function Mis_Muere takes nothing returns nothing
    local unit u = GetTriggerUnit()
    local integer i = 0
    if u == Caz_U and Caz_Fase == 2 then
        set Caz_Fase = 3
        if Caz_Fx != null then
            call DestroyEffect(Caz_Fx)
            set Caz_Fx = null
        endif
        if Mis_Tipo == 7 and Mis_Estado == 0 then
            call Mis_Avanza()
        endif
    elseif u == Pro_U and Pro_U != null then
        set Obj_On[0] = false
        if Mis_Tipo == 6 and Mis_Estado == 0 then
            set Mis_Prog = 0
            set Mis_ProPct = 0
            call Mis_Fallar()
        endif
    else
        loop
            exitwhen i >= Obj_N
            if Obj_U[i] == u and Obj_On[i] then
                set Obj_On[i] = false
                if Mis_Tipo == 4 and Mis_Estado == 0 then
                    call Mis_Avanza()
                endif
            endif
            set i = i + 1
        endloop
    endif
    set u = null
endfunction

// 4 Destruir: 5 objetivos en puntos de aparición de enemigos (nPto), separados 600 si se puede.
function Bar_Crear takes nothing returns nothing
    local integer n = DevWave_Marcas
    local integer i = 0
    local integer j
    local integer k
    local integer id = 'nDB0'
    local boolean ok
    local real x
    local real y
    local real d
    if Esc_Elegido == 7 or Esc_Elegido == 8 then
        set id = 'nDB1'
    endif
    set Mis_Meta = IMinBJ(5, n)
    loop
        exitwhen Obj_N >= Mis_Meta or i > 300
        set k = GetRandomInt(0, n - 1)
        set x = DevWave_MarcaX[k]
        set y = DevWave_MarcaY[k]
        set d = 360000.
        if i > 150 then
            set d = 100.
        endif
        set ok = true
        set j = 0
        loop
            exitwhen j >= Obj_N
            if ( x - Obj_X[j] ) * ( x - Obj_X[j] ) + ( y - Obj_Y[j] ) * ( y - Obj_Y[j] ) < d then
                set ok = false
            endif
            set j = j + 1
        endloop
        if ok then
            set Obj_X[Obj_N] = x
            set Obj_Y[Obj_N] = y
            set Obj_U[Obj_N] = CreateUnit(Player(WAVE_DEFAULT_OWNER_MIN), id, x, y, GetRandomReal(0., 360.))
            call TriggerRegisterUnitEvent(Mis_Trg, Obj_U[Obj_N], EVENT_UNIT_DEATH)
            set Obj_On[Obj_N] = true
            set Obj_N = Obj_N + 1
        endif
        set i = i + 1
    endloop
    set Mis_Meta = Obj_N
endfunction

// 5 Tomar zonas: 3 zonas de munición separadas 1200 si se puede, con círculo de 300 en el suelo.
function Zon_Crear takes nothing returns nothing
    local integer n = Esc_RecN[Esc_Elegido]
    local integer i = 0
    local integer j
    local integer k
    local boolean ok
    local real x
    local real y
    local real d
    set Mis_Meta = IMinBJ(3, n)
    loop
        exitwhen Obj_N >= Mis_Meta or i > 300
        set k = GetRandomInt(0, n - 1)
        set x = Recarga_X[k]
        set y = Recarga_Y[k]
        set d = 1440000.
        if i > 150 then
            set d = 100.
        endif
        set ok = true
        set j = 0
        loop
            exitwhen j >= Obj_N
            if ( x - Obj_X[j] ) * ( x - Obj_X[j] ) + ( y - Obj_Y[j] ) * ( y - Obj_Y[j] ) < d then
                set ok = false
            endif
            set j = j + 1
        endloop
        if ok then
            set Obj_X[Obj_N] = x
            set Obj_Y[Obj_N] = y
            set Obj_On[Obj_N] = true
            set Obj_T[Obj_N] = 0.
            set Zon_Img[Obj_N] = CreateImage("ReplaceableTextures\\Selection\\SpellAreaOfEffect.blp", 600., 600., 0., x - 300., y - 300., 0., 0., 0., 0., 2)
            call SetImageConstantHeight(Zon_Img[Obj_N], false, 0.)
            call SetImageColor(Zon_Img[Obj_N], 120, 200, 255, 255)
            call SetImageRenderAlways(Zon_Img[Obj_N], true)
            call ShowImage(Zon_Img[Obj_N], true)
            set Zon_Fx[Obj_N] = AddSpecialEffect("war3mapImported\\FountainOfSouls.mdx", x, y)
            set Obj_N = Obj_N + 1
        endif
        set i = i + 1
    endloop
    set Mis_Meta = Obj_N
endfunction

// 6 Proteger: en un punto de la tienda, del primer jugador activo (los héroes no le pegan; los enemigos sí).
function Pro_Crear takes nothing returns nothing
    local integer n = Esc_TiendaN[Esc_Elegido]
    local integer k
    local integer id = 'nDP1'
    local integer p = 0
    local integer o = -1
    if n <= 0 then
        return
    endif
    set k = GetRandomInt(0, n - 1)
    if Esc_Elegido == 3 then
        set id = 'nDP0'
    elseif Esc_Elegido == 8 then
        set id = 'nDP2'
    endif
    loop
        exitwhen p > 11 or o >= 0
        if Game_On[p] then
            set o = p
        endif
        set p = p + 1
    endloop
    if o < 0 then
        return
    endif
    set Pro_U = CreateUnit(Player(o), id, DevTienda_X[k], DevTienda_Y[k], 270.)
    call TriggerRegisterUnitEvent(Mis_Trg, Pro_U, EVENT_UNIT_DEATH)
    set Obj_U[0] = Pro_U
    set Obj_X[0] = DevTienda_X[k]
    set Obj_Y[0] = DevTienda_Y[k]
    set Obj_On[0] = true
    set Obj_N = 1
    set Mis_Meta = 1
    set Mis_Prog = 1
    set Mis_ProPct = 100
    call ExecuteFunc("Pro_Registrar")
endfunction

// 7 Caza: zona de munición más lejos del héroe más cercano.
function Caz_Lejos takes nothing returns integer
    local integer n = Esc_RecN[Esc_Elegido]
    local integer i = 0
    local integer p
    local integer b = 0
    local real m
    local real d
    local real bm = -1.
    local unit h
    loop
        exitwhen i >= n
        set m = 1000000000.
        set p = 0
        loop
            exitwhen p > 11
            set h = Game_Hero[p]
            if Game_On[p] and h != null and UnitAlive(h) then
                set d = ( GetUnitX(h) - Recarga_X[i] ) * ( GetUnitX(h) - Recarga_X[i] ) + ( GetUnitY(h) - Recarga_Y[i] ) * ( GetUnitY(h) - Recarga_Y[i] )
                set m = RMinBJ(m, d)
            endif
            set p = p + 1
        endloop
        if m > bm then
            set bm = m
            set b = i
        endif
        set i = i + 1
    endloop
    set h = null
    return b
endfunction

function Caz_Crear takes nothing returns nothing
    local integer k = Caz_Lejos()
    set Caz_Fase = 0
    set Caz_U = CreateUnit(Player(WAVE_DEFAULT_OWNER_MIN), 'ze00' + Raza * 256 + GetRandomInt(0, 4), Recarga_X[k], Recarga_Y[k], GetRandomReal(0., 360.))
    if Caz_U == null then
        return
    endif
    call SetUnitMoveSpeed(Caz_U, 300.)
    call TriggerRegisterUnitEvent(Mis_Trg, Caz_U, EVENT_UNIT_DEATH)
    set Caz_Fx = AddSpecialEffectTarget("Abilities\\Spells\\Other\\TalkToMe\\TalkToMe.mdl", Caz_U, "overhead")
    set Caz_T0 = TimerGetElapsed(s__RapidPair_clock)
    set Caz_Pensar = 0.
    set Caz_Fase = 2
    set Mis_Resta = 60
    set Mis_Ver = Mis_Ver + 1
    call Chat_AvisoTodos(5., "|cffffcc00Caza:|r ha salido el élite marcado. ¡Que no escape!")
    call Racha_Sonar("Sound\\Interface\\QuestNew.wav")
endfunction

function Caz_Huir takes nothing returns nothing
    local integer k = Caz_Lejos()
    call IssuePointOrder(Caz_U, "move", Recarga_X[k] + GetRandomReal(-150., 150.), Recarga_Y[k] + GetRandomReal(-150., 150.))
endfunction

// Cada 0,1 s (Mis_Tic): zonas, caza, contrarreloj y vida de lo protegido.
function Mis_Tic2 takes nothing returns nothing
    local integer i = 0
    local integer p
    local integer k
    local unit h
    local unit e
    local boolean dentro
    local boolean enemigo
    local real now = TimerGetElapsed(s__RapidPair_clock)
    local real b = 0.
    if Mis_Tipo == 5 and Mis_Estado == 0 then
        loop
            exitwhen i >= Obj_N
            if Obj_On[i] then
                set dentro = false
                set p = 0
                loop
                    exitwhen p > 11 or dentro
                    set h = Game_Hero[p]
                    if Game_On[p] and h != null and UnitAlive(h) and IsUnitInRangeXY(h, Obj_X[i], Obj_Y[i], 300.) then
                        set dentro = true
                    endif
                    set p = p + 1
                endloop
                set enemigo = false
                if dentro then
                    call GroupEnumUnitsInRange(Mis_G, Obj_X[i], Obj_Y[i], 300., null)
                    loop
                        set e = FirstOfGroup(Mis_G)
                        exitwhen e == null
                        call GroupRemoveUnit(Mis_G, e)
                        set k = GetPlayerId(GetOwningPlayer(e))
                        if k >= WAVE_DEFAULT_OWNER_MIN and k <= WAVE_DEFAULT_OWNER_MAX and UnitAlive(e) then
                            set enemigo = true
                        endif
                    endloop
                endif
                if dentro and not enemigo then
                    set Obj_T[i] = Obj_T[i] + 0.1
                    call SetImageColor(Zon_Img[i], 255, 220, 80, 255)
                    if Obj_T[i] >= 15. then
                        set Obj_On[i] = false
                        call SetImageColor(Zon_Img[i], 90, 255, 90, 255)
                        if Zon_Fx[i] != null then
                            call DestroyEffect(Zon_Fx[i])
                            set Zon_Fx[i] = null
                        endif
                        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\Resurrect\\ResurrectTarget.mdl", Obj_X[i], Obj_Y[i]))
                        call Mis_Avanza()
                    endif
                elseif enemigo then
                    call SetImageColor(Zon_Img[i], 255, 90, 90, 255)
                else
                    call SetImageColor(Zon_Img[i], 120, 200, 255, 255)
                endif
                if Obj_On[i] then
                    set b = RMaxBJ(b, Obj_T[i])
                endif
            endif
            set i = i + 1
        endloop
        if R2I(b) != Mis_ZonaS then
            set Mis_ZonaS = R2I(b)
            set Mis_Ver = Mis_Ver + 1
        endif
    elseif Mis_Tipo == 6 and Mis_Estado == 0 and Pro_U != null and UnitAlive(Pro_U) then
        set k = R2I(100. * GetWidgetLife(Pro_U) / RMaxBJ(1., GetUnitState(Pro_U, UNIT_STATE_MAX_LIFE)) + 0.5)
        if k != Mis_ProPct then
            set Mis_ProPct = k
            set Mis_Ver = Mis_Ver + 1
        endif
    elseif Mis_Tipo == 7 and Mis_Estado == 0 then
        if Caz_Fase == 1 and now - Mis_T0 >= 8. then
            call Caz_Crear()
        elseif Caz_Fase == 2 and Caz_U != null and UnitAlive(Caz_U) then
            set k = IMaxBJ(0, 60 - R2I(now - Caz_T0))
            if k != Mis_Resta then
                set Mis_Resta = k
                set Mis_Ver = Mis_Ver + 1
            endif
            if now - Caz_T0 >= 60. then
                if Caz_Fx != null then
                    call DestroyEffect(Caz_Fx)
                    set Caz_Fx = null
                endif
                call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\MassTeleport\\MassTeleportCaster.mdl", GetUnitX(Caz_U), GetUnitY(Caz_U)))
                set Caz_Fase = 3
                call RemoveUnit(Caz_U)
                set Caz_U = null
                call Chat_AvisoTodos(5., "|cffff5050Caza:|r el élite marcado ha escapado")
                call Mis_Fallar()
            else
                set Caz_Pensar = Caz_Pensar - 0.1
                if Caz_Pensar <= 0. then
                    set Caz_Pensar = 2.
                    call Caz_Huir()
                endif
            endif
        endif
    elseif Mis_Tipo == 8 and Mis_Estado == 0 then
        if Mis_CT0 < 0. then
            if ( DevJefe != null and UnitAlive(DevJefe) ) or ( DevJefeB != null and UnitAlive(DevJefeB) ) then
                set Mis_CT0 = now
                set Mis_Resta = Mis_Meta
                set Mis_Ver = Mis_Ver + 1
            endif
        else
            set k = IMaxBJ(0, Mis_Meta - R2I(now - Mis_CT0))
            if k != Mis_Resta then
                set Mis_Resta = k
                set Mis_Ver = Mis_Ver + 1
            endif
            if now - Mis_CT0 >= Mis_Meta then
                call Mis_Fallar()
            endif
        endif
    endif
    set h = null
    set e = null
endfunction

function Res_Limpiar takes nothing returns nothing
''')

# Supervivientes: escala 3, fuego en su origin, unidad según el mapa, posiciones para el indicador.
reemplaza('Res_Crear', r'''// Supervivientes en puntos de la tienda al azar (no en el del golem si hay de sobra). v30k: escala 3 y el fuego azul
// en su origin; pingüinos en el Campo de Yetix y fusileros en la Base militar y la Costa del Caribe.
function Res_Crear takes nothing returns nothing
    local integer n = Esc_TiendaN[Esc_Elegido]
    local integer k
    local integer j
    local integer i = 0
    local boolean ok
    local integer id
    call Res_Limpiar()
    set Mis_Meta = IMinBJ(4, n)
    loop
        exitwhen Res_N >= Mis_Meta or i > 200
        set k = GetRandomInt(0, n - 1)
        set ok = not ( k == DevTienda_Punto and n > Mis_Meta )
        set j = 0
        loop
            exitwhen j >= Res_N
            if Res_K[j] == k then
                set ok = false
            endif
            set j = j + 1
        endloop
        if ok then
            set id = 'nvil'
            set j = GetRandomInt(0, 2)
            if j == 1 then
                set id = 'nvlw'
            elseif j == 2 then
                set id = 'nvlk'
            endif
            if Esc_Elegido == 5 then
                set id = 'npng'
            elseif Esc_Elegido == 4 or Esc_Elegido == 6 then
                set id = 'hrif'
            endif
            set Res_K[Res_N] = k
            set Res_U[Res_N] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), id, DevTienda_X[k], DevTienda_Y[k], GetRandomReal(0., 360.))
            call SetUnitInvulnerable(Res_U[Res_N], true)
            call UnitAddAbility(Res_U[Res_N], 'Aloc')
            call SetUnitScale(Res_U[Res_N], 3., 3., 3.)
            set Res_Fx[Res_N] = AddSpecialEffectTarget("war3mapImported\\FountainOfSouls.mdx", Res_U[Res_N], "origin")
            set Res_T[Res_N] = 0.
            set Obj_X[Res_N] = DevTienda_X[k]
            set Obj_Y[Res_N] = DevTienda_Y[k]
            set Obj_On[Res_N] = true
            set Res_N = Res_N + 1
        endif
        set i = i + 1
    endloop
    set Mis_Meta = Res_N
    set Obj_N = Res_N
endfunction
''')

cambia_en('Mis_Tic', '''    local boolean rojo
    if Mis_Tipo == 1 and Mis_Estado == 0 then''', '''    local boolean rojo
    // v30k: zonas, caza, contrarreloj y lo protegido.
    call Mis_Tic2()
    if Mis_Tipo == 1 and Mis_Estado == 0 then''')
cambia_en('Mis_Tic', 'IsUnitInRange(h, Res_U[i], 220.)', 'IsUnitInRange(h, Res_U[i], 260.)')
cambia_en('Mis_Tic', '''                    set Res_Fx[i] = null
                    call Mis_Avanza()''', '''                    set Res_Fx[i] = null
                    set Obj_On[i] = false
                    call Mis_Avanza()''')

# Mis_Empezar: misión del plan del mapa y su preparación.
cambia_en('Mis_Empezar', '''        call Mal_Init()
    endif''', '''        call Mal_Init()
        call Mis_PlanInit()
    endif
    if Mis_Trg == null then
        set Mis_Trg = CreateTrigger()
        call TriggerAddAction(Mis_Trg, function Mis_Muere)
        set Mis_G = CreateGroup()
    endif''')
cambia_en('Mis_Empezar', '''    set Mis_Tipo = IMinBJ(3, Mis_Ola)
    set Mis_Estado = 0
    set Mis_Prog = 0
    set Mis_Meta = 0
    if Mis_Tipo == 1 then
        call Res_Crear()
        if Mis_Meta == 0 then
            set Mis_Tipo = 3
        endif
    elseif Mis_Tipo == 2 then
        set Mis_Meta = 6
    endif''', '''    // v30k: misión fija del mapa (Mis_Plan).
    set Mis_Tipo = Mis_Plan[Esc_Elegido * 3 + IMinBJ(3, Mis_Ola) - 1]
    if Mis_Tipo <= 0 then
        set Mis_Tipo = IMinBJ(3, Mis_Ola)
    endif
    set Mis_Estado = 0
    set Mis_Prog = 0
    set Mis_Meta = 0
    set Mis_Resta = 0
    call Res_Limpiar()
    call Obj_Limpiar()
    if Mis_Tipo == 1 then
        call Res_Crear()
    elseif Mis_Tipo == 2 then
        set Mis_Meta = 6
    elseif Mis_Tipo == 4 then
        call Bar_Crear()
    elseif Mis_Tipo == 5 then
        call Zon_Crear()
    elseif Mis_Tipo == 6 then
        call Pro_Crear()
    elseif Mis_Tipo == 7 then
        if Esc_RecN[Esc_Elegido] > 0 then
            set Mis_Meta = 1
            set Caz_Fase = 1
        endif
    elseif Mis_Tipo == 8 then
        set Mis_Meta = 90
    endif
    // Sin caídas (y si un mapa no tiene sitios para la misión): 3 caídas como mucho.
    if Mis_Meta == 0 or Mis_Tipo == 3 then
        set Mis_Tipo = 3
        set Mis_Meta = 3
    endif''')
cambia_en('Mis_Fin', '''    call Res_Limpiar()
    call Mal_Gastar()''', '''    call Res_Limpiar()
    call Obj_Limpiar()
    // v30k: los cristales y muestras que queden se van al acabar la wave.
    call ExecuteFunc("Bolsa_Vaciar")
    call Mal_Gastar()''')

# Indicadores: proyección común y localizadores de objetivos, caza y cristales/muestras.
reemplaza('Res_Poner', r'''// v30k: proyección a la pantalla (Mis_PX, Mis_PY); fuera de ella, al borde (Mis_Fuera), como Bolsa_Poner.
function Mis_Proy takes integer cam, real bx, real by returns nothing
    local integer e = s__Camera_eye[cam]
    local real dx = bx - s__VECTOR3_x[e]
    local real dy = by - s__VECTOR3_y[e]
    local real dz = UserInterface_GetTerrainZ(bx, by) + 60. - s__VECTOR3_z[e]
    local real r
    local real px
    local real py
    local real t
    set e = s__Camera_axisZ[cam]
    set r = RMaxBJ(1., dx * s__VECTOR3_x[e] + dy * s__VECTOR3_y[e] + dz * s__VECTOR3_z[e])
    set e = s__Camera_axisX[cam]
    set px = 961. + ( dx * s__VECTOR3_x[e] + dy * s__VECTOR3_y[e] + dz * s__VECTOR3_z[e] ) / ( SCREEN_WIDTH * r ) * 718.18930543
    set e = s__Camera_axisY[cam]
    set py = 432.323669 - ( dx * s__VECTOR3_x[e] + dy * s__VECTOR3_y[e] + dz * s__VECTOR3_z[e] ) / ( SCREEN_HEIGHT * r ) * 387.73819261
    set Mis_Fuera = not ( px >= 0. and px <= 1920. and py >= 0. and py <= 864. )
    set Mis_PX = px
    set Mis_PY = py
    if Mis_Fuera then
        set dx = px - 961.
        set dy = py - 432.323669
        set t = 1000000.
        if dx > 0.01 then
            set t = RMinBJ(t, ( 1863. - 961. ) / dx)
        elseif dx < - 0.01 then
            set t = RMinBJ(t, ( 100. - 961. ) / dx)
        endif
        if dy > 0.01 then
            set t = RMinBJ(t, ( 803. - 432.323669 ) / dy)
        elseif dy < - 0.01 then
            set t = RMinBJ(t, ( 63. - 432.323669 ) / dy)
        endif
        set Mis_PX = 961. + dx * t
        set Mis_PY = 432.323669 + dy * t
    endif
endfunction

// Localizadores de los objetivos de la misión (supervivientes, objetivos, zonas, lo protegido) en el borde.
function Res_Poner takes integer p, integer cam returns nothing
    local integer i = 0
    local integer n = 0
    local real bx
    local real by
    local unit u
    if Obj_Ico[p * 6] == null then
        return
    endif
    if ( Mis_Tipo == 1 or Mis_Tipo == 4 or Mis_Tipo == 5 or Mis_Tipo == 6 ) and Mis_Estado == 0 and Ronda_Activa and HealthBars__Visible and Game_On[p] and not Shop_Open[p] and not Cua_Open[p] and Punt_T < 0. then
        loop
            exitwhen i >= Obj_N or n >= 5
            if Obj_On[i] then
                set bx = Obj_X[i]
                set by = Obj_Y[i]
                if Obj_U[i] != null then
                    set bx = GetUnitX(Obj_U[i])
                    set by = GetUnitY(Obj_U[i])
                endif
                call Mis_Proy(cam, bx, by)
                if Mis_Fuera then
                    set u = Obj_Ico[p * 6 + n]
                    call HealthBars__Place(u, cam, Mis_PX, Mis_PY, 397.)
                    call HealthBars__Place(Obj_Esf[p * 6 + n], cam, Mis_PX, Mis_PY, 398.)
                    if IsUnitHidden(u) then
                        call ShowUnit(u, true)
                        call ShowUnit(Obj_Esf[p * 6 + n], true)
                        call SetUnitAnimation(Obj_Esf[p * 6 + n], "birth")
                        call QueueUnitAnimation(Obj_Esf[p * 6 + n], "stand")
                    endif
                    set n = n + 1
                endif
            endif
            set i = i + 1
        endloop
    endif
    loop
        exitwhen n >= 5
        set u = Obj_Ico[p * 6 + n]
        if not IsUnitHidden(u) then
            call ShowUnit(u, false)
            call ShowUnit(Obj_Esf[p * 6 + n], false)
        endif
        set n = n + 1
    endloop
    set u = null
endfunction

// Caza: el indicador sale grande (×4) en el centro 0,6 s, se encoge hacia su sitio en 1 s y luego va al borde si
// la presa no se ve.
function Caz_Poner takes integer p, integer cam returns nothing
    local real t = TimerGetElapsed(s__RapidPair_clock) - Caz_T0
    local real a
    local real f = 1.
    local real x = 0.
    local real y = 0.
    local boolean ver = false
    local real sc = 60. * ( 0.544 / 718.18930543 ) * 397. / ( 2. * 78.54 )
    local real s0 = 0.5 * 48. * 398. / 400. * ( 0.544 / 718.18930543 ) * 400.
    if Caz_Ico[p] == null then
        return
    endif
    if Mis_Tipo == 7 and Caz_Fase == 2 and Caz_U != null and UnitAlive(Caz_U) and Ronda_Activa and HealthBars__Visible and Game_On[p] and not Shop_Open[p] and not Cua_Open[p] and Punt_T < 0. then
        call Mis_Proy(cam, GetUnitX(Caz_U), GetUnitY(Caz_U))
        set x = Mis_PX
        set y = Mis_PY
        if t < 1.6 then
            set ver = true
            if t < 0.6 then
                set x = 961.
                set y = 432.32
                set f = 4.
            else
                set a = RMinBJ(1., ( t - 0.6 ) / 1.)
                set a = 1. - ( 1. - a ) * ( 1. - a )
                set x = 961. + ( Mis_PX - 961. ) * a
                set y = 432.32 + ( Mis_PY - 432.32 ) * a
                set f = 4. - 3. * a
            endif
        else
            set ver = Mis_Fuera
        endif
    endif
    call Hud_Ver(Caz_Ico[p], ver)
    call Hud_Ver(Caz_Esf[p], ver)
    if ver then
        call SetUnitScale(Caz_Ico[p], s0 * f, s0 * f, s0 * f)
        call SetUnitScale(Caz_Esf[p], sc * f, sc * f, sc * f)
        call HealthBars__Place(Caz_Ico[p], cam, x, y, 397.)
        call HealthBars__Place(Caz_Esf[p], cam, x, y, 398.)
    endif
endfunction

// Cristales (azul, 'DMB9') y muestras (verde, 'DMBA') fuera de pantalla, hasta 5 (como Bolsa_Poner).
function Mst_Poner takes integer p, integer cam returns nothing
    local integer i = 0
    local integer n = 0
    local integer a8 = 0
    local unit u
    if Mue_Ico[p * 6] == null then
        return
    endif
    if GetLocalPlayer() == Player(p) then
        set a8 = 255
    endif
    if Bolsa_N > 0 and Ronda_Activa and HealthBars__Visible and Game_On[p] and GetUnitTypeId(Game_Hero[p]) != 0 and not Shop_Open[p] and not Cua_Open[p] and Punt_T < 0. then
        loop
            exitwhen i >= Bolsa_N or n >= 5
            if Bolsa_U[i] != null and Bolsa_K[i] >= 0 then
                call Mis_Proy(cam, GetUnitX(Bolsa_U[i]), GetUnitY(Bolsa_U[i]))
                if Mis_Fuera then
                    set u = Mue_Ico[p * 6 + n]
                    if Mue_IcoK[p * 6 + n] != Bolsa_K[i] then
                        set Mue_IcoK[p * 6 + n] = Bolsa_K[i]
                        if Bolsa_K[i] == 1 then
                            call UserInterface_ApplySkin(u, 'DMBA')
                            call SetUnitVertexColor(Mue_Esf[p * 6 + n], 120, 255, 120, a8)
                        else
                            call UserInterface_ApplySkin(u, 'DMB9')
                            call SetUnitVertexColor(Mue_Esf[p * 6 + n], 120, 180, 255, a8)
                        endif
                    endif
                    call HealthBars__Place(u, cam, Mis_PX, Mis_PY, 397.)
                    call HealthBars__Place(Mue_Esf[p * 6 + n], cam, Mis_PX, Mis_PY, 398.)
                    if IsUnitHidden(u) then
                        call ShowUnit(u, true)
                        call ShowUnit(Mue_Esf[p * 6 + n], true)
                        call SetUnitAnimation(Mue_Esf[p * 6 + n], "birth")
                        call QueueUnitAnimation(Mue_Esf[p * 6 + n], "stand")
                    endif
                    set n = n + 1
                endif
            endif
            set i = i + 1
        endloop
    endif
    loop
        exitwhen n >= 5
        set u = Mue_Ico[p * 6 + n]
        if not IsUnitHidden(u) then
            call ShowUnit(u, false)
            call ShowUnit(Mue_Esf[p * 6 + n], false)
        endif
        set n = n + 1
    endloop
    set u = null
endfunction

// Progreso de la misión de la wave para el resumen.
function Mis_ProgTx takes nothing returns string
    if Mis_Tipo == 3 then
        return "caídas " + I2S(Mis_Prog) + "/" + I2S(Mis_Meta)
    elseif Mis_Tipo == 5 then
        if Mis_ZonaS > 0 and Mis_Estado == 0 then
            return I2S(Mis_Prog) + "/" + I2S(Mis_Meta) + " (" + I2S(Mis_ZonaS) + "/15 s)"
        endif
    elseif Mis_Tipo == 6 then
        return "vida " + I2S(Mis_ProPct) + " %"
    elseif Mis_Tipo == 7 then
        if Caz_Fase == 1 then
            return "sale enseguida"
        elseif Caz_Fase == 2 then
            return "quedan " + I2S(Mis_Resta) + " s"
        endif
        return ""
    elseif Mis_Tipo == 8 then
        if Mis_CT0 < 0. then
            return "espera al primer jefe"
        endif
        return "quedan " + I2S(Mis_Resta) + " s"
    endif
    return I2S(Mis_Prog) + "/" + I2S(Mis_Meta)
endfunction
''')

reemplaza('Mis_Hud', r'''function Mis_Hud takes integer p, integer cam returns nothing
    local boolean base
    local boolean caja
    local boolean tr
    local boolean res
    local real t
    local real a
    local real dy = 0.
    local real cy
    local real ix
    local real iy
    local integer k = 0
    local integer c
    local integer n
    local integer a8 = 0
    local string s
    local string nom
    local real sc = 60. * ( 0.544 / 718.18930543 ) * 397. / ( 2. * 78.54 )
    if not Rush_Modo then
        return
    endif
    if not Mis_Ok[p] then
        if GetLocalPlayer() == Player(p) then
            set a8 = 255
        endif
        set Mis_Caja[p] = Punt_Pieza(p, 600. * 412. / 400., 222. * 412. / 400., 'DS1V')
        call SetUnitVertexColor(Mis_Caja[p], 255, 255, 255, a8)
        // v30k: cuadro aparte para la misión larga.
        set Mis_Caja2[p] = Punt_Pieza(p, 600. * 412. / 400., 104. * 412. / 400., 'DS1V')
        call SetUnitVertexColor(Mis_Caja2[p], 200, 225, 255, a8)
        loop
            exitwhen k > 11
            set Mis_TT[p * 12 + k] = s__UIText_createEx(Player(p), 0., 0., 1.)
            call Racha_TTQuitar(Mis_TT[p * 12 + k])
            set k = k + 1
        endloop
        set k = 0
        loop
            exitwhen k > 2
            set Mis_TrTT[p * 3 + k] = s__UIText_createEx(Player(p), 0., 0., 1.)
            call Racha_TTQuitar(Mis_TrTT[p * 3 + k])
            set k = k + 1
        endloop
        set Mis_RTT[p] = s__UIText_createEx(Player(p), 0., 0., 1.)
        call Racha_TTQuitar(Mis_RTT[p])
        set k = 0
        loop
            exitwhen k > 4
            set Obj_Ico[p * 6 + k] = Punt_Pieza(p, 40. * 397. / 400., 40. * 397. / 400., 'DMB0')
            set Obj_Esf[p * 6 + k] = HealthBars__Dummy('ubjb', p)
            call UnitAddAbility(Obj_Esf[p * 6 + k], s__Interface_LOCUST_ID)
            call UnitRemoveAbility(Obj_Esf[p * 6 + k], s__Interface_LOCUST_ID)
            call SetUnitScale(Obj_Esf[p * 6 + k], sc, sc, sc)
            call ShowUnit(Obj_Esf[p * 6 + k], false)
            set Mue_Ico[p * 6 + k] = Punt_Pieza(p, 36. * 397. / 400., 36. * 397. / 400., 'DMB9')
            set Mue_IcoK[p * 6 + k] = 0
            set Mue_Esf[p * 6 + k] = HealthBars__Dummy('ubjb', p)
            call UnitAddAbility(Mue_Esf[p * 6 + k], s__Interface_LOCUST_ID)
            call UnitRemoveAbility(Mue_Esf[p * 6 + k], s__Interface_LOCUST_ID)
            call SetUnitScale(Mue_Esf[p * 6 + k], sc * 0.9, sc * 0.9, sc * 0.9)
            call SetUnitVertexColor(Mue_Esf[p * 6 + k], 120, 180, 255, a8)
            call ShowUnit(Mue_Esf[p * 6 + k], false)
            set k = k + 1
        endloop
        set Caz_Ico[p] = Punt_Pieza(p, 48. * 398. / 400., 48. * 398. / 400., 'DMB7')
        set Caz_Esf[p] = HealthBars__Dummy('ubjb', p)
        call UnitAddAbility(Caz_Esf[p], s__Interface_LOCUST_ID)
        call UnitRemoveAbility(Caz_Esf[p], s__Interface_LOCUST_ID)
        call SetUnitScale(Caz_Esf[p], sc, sc, sc)
        call SetUnitVertexColor(Caz_Esf[p], 255, 90, 90, a8)
        call ShowUnit(Caz_Esf[p], false)
        set k = 0
        loop
            exitwhen k > 6
            if k != 5 then
                set Mis_ArmIco[p * 7 + k] = Punt_Pieza(p, 84. * 398. / 400., 42. * 398. / 400., Cat_Tex[k])
            endif
            set k = k + 1
        endloop
        set Obj_IcoTex[p] = 'DMB0'
        set Mis_IcoTipo[p] = -1
        set Mis_Vis[p] = false
        set Mis_TrVis[p] = false
        set Mis_RVis[p] = false
        set Mis_Ok[p] = true
    endif
    set base = HealthBars__Visible and Game_On[p] and not Shop_Open[p] and not Cua_Open[p]
    set t = TimerGetElapsed(s__RapidPair_clock) - Mis_T0
    set caja = base and Punt_T < 0. and t >= 0. and t < 14.5 and Mis_Tipo != 0 and not Premio_Vis[p]
    set tr = base and Punt_T < 0. and not caja and not Premio_Vis[p] and Ronda_Activa and ( Mis_Tipo != 0 or Mal_Hay(p) )
    set res = Punt_Visible(p) and Punt_T >= 0.25 and Mis_Mapa
    if caja != Mis_Vis[p] then
        set Mis_Vis[p] = caja
        set k = 0
        loop
            exitwhen k > 11
            call Mis_TxVer(p, Mis_TT[p * 12 + k], caja, cam)
            set k = k + 1
        endloop
        set Mis_Visto[p] = -1
    endif
    if tr != Mis_TrVis[p] then
        set Mis_TrVis[p] = tr
        set k = 0
        loop
            exitwhen k > 2
            call Mis_TxVer(p, Mis_TrTT[p * 3 + k], tr, cam)
            set k = k + 1
        endloop
        set Mis_TrVisto[p] = -1
    endif
    if res != Mis_RVis[p] then
        set Mis_RVis[p] = res
        call Mis_TxVer(p, Mis_RTT[p], res, cam)
        set Mis_RVisto[p] = -1
    endif
    if Mis_IcoTipo[p] != Mis_Tipo and Mis_Tipo != 0 then
        set Mis_IcoTipo[p] = Mis_Tipo
        if Mis_Ico[p] != null then
            call RemoveUnit(Mis_Ico[p])
        endif
        set Mis_Ico[p] = Punt_Pieza(p, 72. * 398. / 400., 72. * 398. / 400., Mis_IcoId(Mis_Tipo))
        if Obj_IcoTex[p] != Mis_IcoId(Mis_Tipo) then
            set Obj_IcoTex[p] = Mis_IcoId(Mis_Tipo)
            set k = 0
            loop
                exitwhen k > 4
                call UserInterface_ApplySkin(Obj_Ico[p * 6 + k], Obj_IcoTex[p])
                set k = k + 1
            endloop
        endif
    endif
    call Hud_Ver(Mis_Caja[p], caja)
    call Hud_Ver(Mis_Caja2[p], caja)
    call Hud_Ver(Mis_Ico[p], caja)
    set k = 0
    loop
        exitwhen k > 6
        if k != 5 then
            call Hud_Ver(Mis_ArmIco[p * 7 + k], caja and Arm_Tier[p * 7 + k] > 0 and Mvp_ListaN[p] > 0)
        endif
        set k = k + 1
    endloop
    call Res_Poner(p, cam)
    call Caz_Poner(p, cam)
    call Mst_Poner(p, cam)
    // ---- cuadros que bajan (0,5 s), se leen 13,5 s y suben (0,5 s)
    if caja then
        if t < 0.5 then
            set a = 1. - t / 0.5
            set dy = -420. * a * a * a
        elseif t > 14. then
            set a = RMinBJ(1., (t - 14.) / 0.5)
            set dy = -420. * a * a
        endif
        set cy = 185. + dy
        if Mis_Visto[p] != Mis_Ver then
            set Mis_Visto[p] = Mis_Ver
            call Mis_Pon(Mis_TT[p * 12], "Misión a completar", 0.024, 255, 204, 0)
            set nom = Mis_Nombre(Mis_Tipo)
            if nom != Mis_Clase(Mis_Tipo) then
                set nom = nom + "  (" + Mis_Clase(Mis_Tipo) + " · Wave " + I2S(Mis_Ola) + ")"
            else
                set nom = nom + "  (Wave " + I2S(Mis_Ola) + ")"
            endif
            call Mis_Pon(Mis_TT[p * 12 + 1], nom, 0.021, 255, 230, 120)
            call Mis_Pon(Mis_TT[p * 12 + 2], Mis_Texto(Mis_Tipo), 0.016, 240, 236, 230)
            call Mis_Pon(Mis_TT[p * 12 + 3], "Misión larga del mapa", 0.019, 140, 210, 255)
            set s = "Recoge " + I2S(Mis_LargaMeta) + " cristales azules de Evo  (" + I2S(Mis_LargaProg) + "/" + I2S(Mis_LargaMeta) + ")"
            if Mis_LargaRes == 1 then
                set s = s + "  |cff60ff60Cumplida|r"
            endif
            call Mis_Pon(Mis_TT[p * 12 + 4], s + "\nPremio: 2 mejoras del héroe para el resto del Rush", 0.016, 230, 236, 245)
            set s = ""
            if Mis_Ola == 1 and Mal_LargaTx[p] != "" then
                set s = "Maldición del mapa: " + Mal_LargaTx[p]
            endif
            call Mis_Pon(Mis_TT[p * 12 + 5], s, 0.015, 255, 90, 90)
            set k = 0
            loop
                exitwhen k > 5
                set s = ""
                if k < Mvp_ListaN[p] then
                    set c = Mvp_Lista[p * 6 + k]
                    set nom = Arm_Nombre[c * 7 + IMaxBJ(1, Arm_Tier[p * 7 + c]) - 1]
                    if k == 0 then
                        set s = "|cffffcc00MVP +135 %|r\n" + nom
                    elseif k == 1 then
                        set s = "|cffe8e8e8100 %|r\n" + nom
                    else
                        set s = "|cffa0a0a050 %|r\n" + nom
                    endif
                endif
                call Mis_Pon(Mis_TT[p * 12 + 6 + k], s, 0.012, 240, 236, 230)
                set k = k + 1
            endloop
        endif
        call HealthBars__Place(Mis_Caja[p], cam, 960., cy, 412.)
        call HealthBars__Place(Mis_Caja2[p], cam, 960., cy + 180., 412.)
        if Mis_Ico[p] != null then
            call HealthBars__Place(Mis_Ico[p], cam, 712., cy - 8., 398.)
        endif
        set k = 0
        loop
            exitwhen k > 11
            call s__UIText_show(Mis_TT[p * 12 + k], true, cam)
            set k = k + 1
        endloop
        call Punt_Pos(Mis_TT[p * 12], 960. - 18. * 0.024 * 235., cy - 78., 0.024)
        call Punt_Pos(Mis_TT[p * 12 + 1], 768., cy - 40., 0.021)
        call Punt_Pos(Mis_TT[p * 12 + 2], 768., cy - 14. + 17., 0.016)
        call Punt_Pos(Mis_TT[p * 12 + 3], 960. - 21. * 0.019 * 235., cy + 148., 0.019)
        call Punt_Pos(Mis_TT[p * 12 + 4], 688., cy + 192., 0.016)
        call Punt_Pos(Mis_TT[p * 12 + 5], 688., cy + 214., 0.015)
        // Armas MVP: bajo la barra de sobrecarga, en filas de 3, con su porcentaje y nombre debajo.
        set n = Mvp_ListaN[p]
        set k = 0
        loop
            exitwhen k >= n
            set c = Mvp_Lista[p * 6 + k]
            set ix = 150. + 100. * ModuloInteger(k, 3)
            set iy = 268. + 88. * (k / 3)
            call HealthBars__Place(Mis_ArmIco[p * 7 + c], cam, ix, iy, 398.)
            set nom = Arm_Nombre[c * 7 + IMaxBJ(1, Arm_Tier[p * 7 + c]) - 1]
            call Punt_Pos(Mis_TT[p * 12 + 6 + k], ix - IMaxBJ(10, StringLength(nom)) * 0.012 * 235., iy + 46., 0.012)
            set k = k + 1
        endloop
    endif
    // ---- resumen a la izquierda
    if tr then
        if Mis_TrVisto[p] != Mis_Ver then
            set Mis_TrVisto[p] = Mis_Ver
            set s = ""
            if Mis_Tipo != 0 then
                set s = "Wave " + I2S(Mis_Ola) + ": " + Mis_Nombre(Mis_Tipo) + " " + Mis_ProgTx()
                if Mis_Estado == 1 then
                    set s = s + "  |cff60ff60Cumplida|r"
                elseif Mis_Estado == 2 then
                    set s = s + "  |cffff5050Fracasada|r"
                endif
            endif
            call Mis_Pon(Mis_TrTT[p * 3], s, 0.016, 255, 230, 120)
            set s = "Larga: cristales " + I2S(Mis_LargaProg) + "/" + I2S(Mis_LargaMeta)
            if Mis_LargaRes == 1 then
                set s = s + "  |cff60ff60Cumplida|r"
            endif
            call Mis_Pon(Mis_TrTT[p * 3 + 1], s, 0.016, 140, 210, 255)
            set s = ""
            set k = 0
            loop
                exitwhen k > 15
                if Mal_Q[p * 20 + k] > 0 then
                    if s == "" then
                        set s = "Maldito: "
                    else
                        set s = s + ", "
                    endif
                    set s = s + Mal_Nom[k]
                endif
                set k = k + 1
            endloop
            call Mis_Pon(Mis_TrTT[p * 3 + 2], s, 0.015, 255, 90, 90)
        endif
        set k = 0
        loop
            exitwhen k > 2
            call s__UIText_show(Mis_TrTT[p * 3 + k], true, cam)
            call Punt_Pos(Mis_TrTT[p * 3 + k], 30., 332. + 22. * k, 0.016)
            set k = k + 1
        endloop
    endif
    // ---- fila del cuadro de resultados (sale y entra con él)
    if res then
        if Mis_RVisto[p] != Mis_Ver then
            set Mis_RVisto[p] = Mis_Ver
            set s = "Misiones:"
            set k = 1
            loop
                exitwhen k > 3
                set s = s + "  Wave " + I2S(k) + " "
                if Mis_Res[k] == 1 then
                    set s = s + "|cff60ff60cumplida|r"
                elseif Mis_Res[k] == 2 then
                    set s = s + "|cffff5050fracasada|r"
                else
                    set s = s + "-"
                endif
                set k = k + 1
            endloop
            set s = s + "  ·  Larga " + I2S(Mis_LargaProg) + "/" + I2S(Mis_LargaMeta) + " "
            if Mis_LargaRes == 1 then
                set s = s + "|cff60ff60cumplida|r"
            elseif Mis_LargaRes == 2 then
                set s = s + "|cffff5050fracasada|r"
            endif
            call Mis_Pon(Mis_RTT[p], s, 0.018, 255, 236, 200)
        endif
        if Punt_T < 0.75 then
            set a = RMaxBJ(0., 1. - (Punt_T - 0.25) / 0.5)
            set dy = -640. * a * a * a
        elseif Punt_T > Punt_Sale then
            set a = RMinBJ(1., (Punt_T - Punt_Sale) / 0.5)
            set dy = 960. * a * a
        else
            set dy = 0.
        endif
        call s__UIText_show(Mis_RTT[p], dy > -380., cam)
        call Punt_Pos(Mis_RTT[p], 960. - 46. * 0.018 * 235., 640. + dy, 0.018)
    endif
endfunction
''')

# ---------------------------------------------------------------- Evo: textos cortos de las tarjetas
cambia('function Evo_Sortear takes nothing returns nothing\n', r'''// v30k: valor corto para las tarjetas (J/É/C).
function Evo_NumC takes integer c, real v returns string
    if v < 0.5 then
        return "-"
    elseif c == 6 then
        return "+" + I2S(R2I(v + 0.5)) + " arm."
    elseif c == 10 then
        return "+" + I2S(R2I(v + 0.5)) + "/s"
    endif
    return "+" + I2S(R2I(v + 0.5)) + " %"
endfunction

function Evo_Sortear takes nothing returns nothing
''')
cambia_en('Evo_Sortear', '''            set Evo_CDes[k] = "|cffffcc66" + Evo_Nom[c] + "|r|nJefe y élites"
''', '''            set Evo_CDes[k] = "|cffffcc66" + Evo_Nom[c] + "|r|nJefe y élites"
            set Evo_CCorta[k] = "Jefe y élites"
''')
cambia_en('Evo_Sortear', '''            set Evo_CLn[k] = 4
''', '''            set Evo_CLn[k] = 4
            set Evo_CCorta[k] = "J " + Evo_NumC(c, Evo_V[c * 3] * e) + "   É " + Evo_NumC(c, Evo_V[c * 3 + 1] * e) + "   C " + Evo_NumC(c, Evo_V[c * 3 + 2] * e)
''')

# ---------------------------------------------------------------- Evo: baraja de tarjetas como la súper élite
reemplaza('Evo_Hud', r'''// v30k: tarjetas anchas como las de la súper élite (Sup_Hud): bajan en 2 filas de 4 bajo las cartas del héroe, se
// barajan 12 veces (una cada 0,2 s, SupTic.wav), y al irse las del héroe se encogen y van abajo a la izquierda.
// Igual en todos los clientes (piezas con alfa local de Punt_Pieza; el sonido sólo suena para p).
function Evo_Hud takes integer p, integer cam returns nothing
    local boolean base
    local boolean dv
    local boolean pv
    local boolean bv
    local boolean tv
    local boolean tic = false
    local integer k = 0
    local integer m
    local integer a8 = 0
    local integer tex
    local integer clave
    local real dy = 0.
    local real a
    local real cy
    local real cx
    local real x0
    local real y0
    local real x1
    local real y1
    local real f = 1.
    local real t
    local real ox = 0.
    local real tam = 0.0135
    local real s0 = 0.5 * 57.68 * ( 0.302 / 387.73819261 ) * 400.
    local real s1 = 0.5 * 46. * 380. / 400. * ( 0.544 / 718.18930543 ) * 400.
    local string s
    local sound snd
    if not Rush_Modo then
        return
    endif
    if not Evo_Ok[p] then
        if Evo_N == 0 then
            return
        endif
        if GetLocalPlayer() == Player(p) then
            set a8 = 255
        endif
        loop
            exitwhen k > 7
            set Evo_Bg[p * 8 + k] = Punt_Pieza(p, 309., 57.68, 'DSC0')
            call SetUnitVertexColor(Evo_Bg[p * 8 + k], 255, 110, 110, a8)
            set Evo_IcoTex[p * 8 + k] = 0
            set k = k + 1
        endloop
        set Evo_Caja[p] = Punt_Pieza(p, 600. * 412. / 400., 120. * 412. / 400., 'DS1V')
        call SetUnitVertexColor(Evo_Caja[p], 255, 200, 200, a8)
        set k = 0
        loop
            exitwhen k > 11
            set Evo_TT[p * 12 + k] = s__UIText_createEx(Player(p), 0., 0., 1.)
            call Racha_TTQuitar(Evo_TT[p * 12 + k])
            set k = k + 1
        endloop
        set Evo_Fase[p] = 0
        set Evo_Visto[p] = -1
        set Evo_TxClave[p] = -1
        set Evo_Tiro[p] = 13
        set Evo_DV[p] = false
        set Evo_PV[p] = false
        set Evo_BV[p] = false
        set Evo_TV[p] = false
        set Evo_Ok[p] = true
    endif
    // Fases: 0 nada, 1 baraja (con las cartas del héroe), 2 hacia la izquierda (0,6 s), 3 abajo a la izquierda.
    if Evo_Visto[p] != Evo_Ver then
        set Evo_Visto[p] = Evo_Ver
        if Evo_N == 0 then
            set Evo_Fase[p] = 0
        elseif not Evo_On then
            set Evo_Fase[p] = 1
            set Evo_Tiro[p] = 0
            set Evo_Rt[p] = 0.
        elseif Evo_Fase[p] <= 1 then
            set Evo_Fase[p] = 3
        endif
        // Iconos de las cartas nuevas.
        set k = 0
        loop
            exitwhen k > 7 or k >= Evo_N
            set tex = Evo_Tex[Evo_Carta[k]]
            if Evo_IcoTex[p * 8 + k] != tex then
                if Evo_Ico[p * 8 + k] != null then
                    call RemoveUnit(Evo_Ico[p * 8 + k])
                endif
                set Evo_Ico[p * 8 + k] = Punt_Pieza(p, 46. * 380. / 400., 46. * 380. / 400., tex)
                set Evo_IcoTex[p * 8 + k] = tex
            endif
            set k = k + 1
        endloop
    endif
    if Evo_Fase[p] == 1 and ( not Premio_On[p] or Premio_T[p] >= 7.5 ) then
        set Evo_Fase[p] = 2
        set Evo_T[p] = 0.
    elseif Evo_Fase[p] == 2 then
        set Evo_T[p] = Evo_T[p] + 0.01
        if Evo_T[p] >= 0.6 then
            set Evo_Fase[p] = 3
        endif
    endif
    if Evo_Fase[p] != 1 then
        set Evo_Tiro[p] = 13
    endif
    set base = HealthBars__Visible and Game_On[p] and not Shop_Open[p] and not Cua_Open[p] and Evo_N > 0
    set dv = base and Evo_Fase[p] == 1 and Premio_Vis[p]
    set pv = base and ( Evo_Fase[p] == 2 or ( Evo_Fase[p] == 3 and not Premio_Vis[p] ) )
    set bv = base and Evo_On and Mis_Vis[p]
    set tv = dv or ( pv and Evo_Fase[p] == 3 )
    // La tirada: 12 cambios (uno cada 0,2 s) mientras se ve la baraja; el 13.º deja las cartas reales.
    if dv and Evo_Tiro[p] < 13 then
        if Evo_Tiro[p] == 0 then
            set Evo_Tiro[p] = 1
            set Evo_Rt[p] = 0.
            set tic = true
        else
            set Evo_Rt[p] = Evo_Rt[p] + 0.01
            if Evo_Rt[p] >= 0.2 * Evo_Tiro[p] - 0.005 then
                set Evo_Tiro[p] = Evo_Tiro[p] + 1
                set tic = true
            endif
        endif
    endif
    if tic then
        // Como Sup_Hud: del grupo de 6, en todos los clientes; volumen sólo para p.
        set snd = SonP_Toma("war3mapImported\\SupTic.wav", 16, false, "DefaultEAXON", 6)
        call StopSound(snd, false, false)
        call SetSoundDuration(snd, 688)
        call SetSoundChannel(snd, 0)
        call SetSoundVolume(snd, 0)
        if GetLocalPlayer() == Player(p) then
            call SetSoundVolume(snd, 100)
        endif
        call StartSound(snd)
        set snd = null
    endif
    if tv != Evo_TV[p] then
        set Evo_TV[p] = tv
        call Evo_TxVer(p, 0, 7, tv, cam)
        set Evo_TxClave[p] = -1
    endif
    if dv != Evo_DV[p] then
        set Evo_DV[p] = dv
        call Evo_TxVer(p, 8, 8, dv, cam)
        set Evo_TxClave[p] = -1
    endif
    if pv != Evo_PV[p] then
        set Evo_PV[p] = pv
        call Evo_TxVer(p, 9, 9, pv, cam)
        set Evo_TxClave[p] = -1
    endif
    if bv != Evo_BV[p] then
        set Evo_BV[p] = bv
        call Evo_TxVer(p, 10, 11, bv, cam)
        set Evo_TxClave[p] = -1
    endif
    set k = 0
    loop
        exitwhen k > 7
        call Hud_Ver(Evo_Bg[p * 8 + k], ( dv or pv ) and k < Evo_N)
        if Evo_Ico[p * 8 + k] != null then
            call Hud_Ver(Evo_Ico[p * 8 + k], ( dv or pv ) and k < Evo_N)
        endif
        set k = k + 1
    endloop
    call Hud_Ver(Evo_Caja[p], bv)
    if not dv and not pv and not bv then
        return
    endif
    if Evo_Fase[p] != 1 then
        set tam = 0.011
    endif
    set clave = Evo_Ver * 64 + Evo_Tiro[p] * 4 + Evo_Fase[p]
    if Evo_TxClave[p] != clave then
        set Evo_TxClave[p] = clave
        set k = 0
        loop
            exitwhen k > 7
            set s = ""
            if k < Evo_N then
                set m = k
                if Evo_Tiro[p] < 13 then
                    set m = ModuloInteger(k + Evo_Tiro[p] * 3, Evo_N)
                endif
                if Evo_Fase[p] == 1 then
                    set s = "|cffffcc66" + Evo_Nom[Evo_Carta[m]] + "|r|n" + Evo_CCorta[m]
                else
                    set s = "|cffffcc66" + Evo_Nom[Evo_Carta[m]] + "|r"
                endif
            endif
            call Mis_Pon(Evo_TT[p * 12 + k], s, tam, 240, 236, 230)
            set k = k + 1
        endloop
        call Mis_Pon(Evo_TT[p * 12 + 8], "Evo de los enemigos · próxima wave", 0.02, 255, 90, 90)
        if Evo_On then
            call Mis_Pon(Evo_TT[p * 12 + 9], "Evo enemiga activa", 0.014, 255, 90, 90)
        else
            call Mis_Pon(Evo_TT[p * 12 + 9], "Evo enemiga · próxima wave", 0.014, 255, 150, 150)
        endif
        call Mis_Pon(Evo_TT[p * 12 + 10], "Evo de los enemigos en esta wave", 0.018, 255, 90, 90)
        call Mis_Pon(Evo_TT[p * 12 + 11], Evo_Linea[0] + "|n" + Evo_Linea[1] + "|n" + Evo_Linea[2], 0.015, 240, 236, 230)
    endif
    // Baraja: entra como las cartas del héroe (Premio_Hud), debajo de ellas.
    if Premio_T[p] < 0.5 then
        set a = RMaxBJ(0., 1. - Premio_T[p] / 0.5)
        set dy = 520. * a * a * a
    endif
    // A la derecha de las tarjetas de la súper élite si están.
    if Sup_Fase[p] != 0 then
        set ox = 340.
    endif
    set k = 0
    loop
        exitwhen k > 7 or k >= Evo_N
        set m = k
        if Evo_Tiro[p] < 13 then
            set m = ModuloInteger(k + Evo_Tiro[p] * 3, Evo_N)
        endif
        set x0 = 960. + ( ModuloInteger(k, 4) - 1.5 ) * 320.
        set y0 = 545. + 66. * ( k / 4 )
        set x1 = 135. + 232. * ModuloInteger(k, 2) + ox
        set y1 = 640. + 46. * ( k / 2 )
        if dv then
            set cx = x0
            set cy = y0 - dy
            set f = 1.
        elseif Evo_Fase[p] == 2 then
            set t = RMinBJ(1., Evo_T[p] / 0.6)
            set t = 1. - ( 1. - t ) * ( 1. - t )
            set cx = x0 + ( x1 - x0 ) * t
            set cy = y0 + ( y1 - y0 ) * t
            set f = 1. - 0.28 * t
        else
            set cx = x1
            set cy = y1
            set f = 0.72
        endif
        if dv or pv then
            call SetUnitScale(Evo_Bg[p * 8 + k], s0 * f, s0 * f, s0 * f)
            call HealthBars__Place(Evo_Bg[p * 8 + k], cam, cx, cy, 412.)
            if Evo_Ico[p * 8 + m] != null then
                call SetUnitScale(Evo_Ico[p * 8 + m], s1 * f, s1 * f, s1 * f)
                call HealthBars__Place(Evo_Ico[p * 8 + m], cam, cx - 120. * f, cy, 380.)
            endif
            if tv then
                call s__UIText_show(Evo_TT[p * 12 + k], true, cam)
                if dv then
                    call Punt_Pos(Evo_TT[p * 12 + k], cx - 88. * f, cy + 1., tam)
                else
                    call Punt_Pos(Evo_TT[p * 12 + k], cx - 88. * f, cy - 6., tam)
                endif
            endif
        endif
        set k = k + 1
    endloop
    if dv then
        call s__UIText_show(Evo_TT[p * 12 + 8], true, cam)
        call Punt_Pos(Evo_TT[p * 12 + 8], 960. - 34. * 0.02 * 235., 545. - 52. - dy, 0.02)
    endif
    if pv then
        call s__UIText_show(Evo_TT[p * 12 + 9], true, cam)
        call Punt_Pos(Evo_TT[p * 12 + 9], 26. + ox, 608., 0.014)
    endif
    // Apartado bajo los cuadros de misión (Mis_Hud): baja y sube con ellos.
    if bv then
        set t = TimerGetElapsed(s__RapidPair_clock) - Mis_T0
        set dy = 0.
        if t < 0.5 then
            set a = 1. - t / 0.5
            set dy = -420. * a * a * a
        elseif t > 14. then
            set a = RMinBJ(1., (t - 14.) / 0.5)
            set dy = -420. * a * a
        endif
        set cy = 185. + dy
        call s__UIText_show(Evo_TT[p * 12 + 10], true, cam)
        call s__UIText_show(Evo_TT[p * 12 + 11], true, cam)
        call HealthBars__Place(Evo_Caja[p], cam, 960., cy + 302., 412.)
        call Punt_Pos(Evo_TT[p * 12 + 10], 960. - 32. * 0.018 * 235., cy + 262., 0.018)
        call Punt_Pos(Evo_TT[p * 12 + 11], 680., cy + 286. + 17. * 2., 0.015)
    endif
endfunction
''')

# ---------------------------------------------------------------- bolsas -> cristales y muestras
cambia_en('Bolsa_Quitar', '''    set Bolsa_T[i] = Bolsa_T[Bolsa_N]
''', '''    set Bolsa_T[i] = Bolsa_T[Bolsa_N]
    set Bolsa_K[i] = Bolsa_K[Bolsa_N]
''')
cambia('function Bolsa_Coger takes integer i, integer p returns nothing\n', '''// v30k: al acabar la wave del Rush se van los cristales y muestras que queden (cuentan como perdidos).
function Bolsa_Vaciar takes nothing returns nothing
    if not Rush_Modo then
        return
    endif
    loop
        exitwhen Bolsa_N <= 0
        set Punt_Perdidas = Punt_Perdidas + 1
        call Bolsa_Quitar(0)
    endloop
endfunction

function Bolsa_Coger takes integer i, integer p returns nothing
''')
cambia_en('Bolsa_Coger', '''    call Mis_Muestra()
''', '''    // v30k: cristal (misión larga) o muestra (misión Muestras).
    call Mis_Muestra2(Bolsa_K[i])
''')
cambia_en('Bolsa_Coger', '''    call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Other\\\\Transmute\\\\PileofGold.mdl", GetUnitX(u), GetUnitY(u)))''',
          '''    if Rush_Modo then
        call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Items\\\\AIma\\\\AImaTarget.mdl", GetUnitX(u), GetUnitY(u)))
    else
        call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Other\\\\Transmute\\\\PileofGold.mdl", GetUnitX(u), GetUnitY(u)))
    endif''')
cambia_en('Bolsa_Coger', '''            call SetTextTagText(t, "+1 muestra de Evo", 0.024)''', '''            if Bolsa_K[i] == 1 then
                call SetTextTagText(t, "|cff80ff80+1 muestra de Evo|r", 0.024)
            else
                call SetTextTagText(t, "|cff80c0ff+1 cristal de Evo|r", 0.024)
            endif''')

reemplaza('Bolsa_Soltar', r'''// Tipo 0 común, 1 élite, 2 jefe. v30k: en el Rush, cristal de Evo (k 0, misión larga, mientras siga en juego) y, con
// la misión Muestras, además una muestra verde (tipo 10, k 1). No caducan: se van al acabar la wave (Bolsa_Vaciar).
function Bolsa_Soltar takes real x, real y, integer tipo returns nothing
    local integer v = Bolsa_C
    local integer id = 'nbg0' + tipo
    local integer k = -1
    if Bolsa_N >= 60 or Bolsa_C <= 0 then
        return
    endif
    if Rush_Modo then
        if tipo == 10 then
            set id = 'nDS1'
            set k = 1
        else
            if Mis_Tipo == 2 and Mis_Estado == 0 then
                call Bolsa_Soltar(x + 70., y, 10)
            endif
            if Mis_LargaRes != 0 or Mis_Ola < 1 then
                return
            endif
            set id = 'nDS0'
            set k = 0
        endif
    endif
    if tipo == 1 or tipo == 2 then
        set v = 20
    endif
    set Bolsa_U[Bolsa_N] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), id, x, y, GetRandomReal(0., 360.))
    set Bolsa_Oro[Bolsa_N] = v
    set Bolsa_K[Bolsa_N] = k
    // v24l: 60 s (antes 35). v30k: en el Rush no caducan.
    set Bolsa_T[Bolsa_N] = 60.
    if Rush_Modo then
        set Bolsa_T[Bolsa_N] = 100000.
    endif
    set Punt_Soltadas = Punt_Soltadas + 1
    set Bolsa_N = Bolsa_N + 1
    if Bolsa_Reloj == null then
        set Bolsa_Reloj = CreateTimer()
    endif
    if Bolsa_N == 1 then
        call TimerStart(Bolsa_Reloj, 0.1, true, function Bolsa_Tick)
    endif
endfunction
''')
cambia_en('Bolsa_Muerte', '''            call Bolsa_Soltar(GetUnitX(u), GetUnitY(u), 0)
        endif''', '''            call Bolsa_Soltar(GetUnitX(u), GetUnitY(u), 0)
        elseif Rush_Modo and Mis_Tipo == 2 and Mis_Estado == 0 and GetRandomInt(1, 100) <= 8 then
            // v30k: con la misión Muestras, más muestras verdes de los comunes de la wave.
            call Bolsa_Soltar(GetUnitX(u), GetUnitY(u), 10)
        endif''')
cambia_en('Bolsa_Muerte', '''        if LoadBoolean(DevWave_HT, GetHandleId(u), 5) then''',
          '''        // v30k: en el Rush, no las que llama el jefe (grupos 800) ni las de portales (grupo 0).
        if LoadBoolean(DevWave_HT, GetHandleId(u), 5) and not ( Rush_Modo and ( Bolsa_Grupo < 700 or ( Bolsa_Grupo >= 800 and Bolsa_Grupo < 900 ) ) ) then''')
cambia('''    // v14i: muertes de unidades normales (grupos 700 + k) para los eventos de élites a i × Total / (E + 1).
    if HaveSavedInteger(DevWave_HT, h, 3) then
        set g=LoadInteger(DevWave_HT, h, 3)
''', '''    // v30k: grupo de la unidad para Bolsa_Muerte (-1 sin grupo).
    set Bolsa_Grupo=-1
    // v14i: muertes de unidades normales (grupos 700 + k) para los eventos de élites a i × Total / (E + 1).
    if HaveSavedInteger(DevWave_HT, h, 3) then
        set g=LoadInteger(DevWave_HT, h, 3)
        set Bolsa_Grupo=g
''')
# Los localizadores de bolsas (cofre) no salen en el Rush: los pone Mst_Poner.
cambia_en('Bolsa_Poner', 'if Bolsa_N > 0 and Ronda_Activa and', 'if Bolsa_N > 0 and not Rush_Modo and Ronda_Activa and')

# ---------------------------------------------------------------- otros enganches
cambia('''        // v30i: misión Sin caídas.
        if Rush_Modo and Mis_Tipo == 3 and Mis_Estado == 0 then
            call Mis_Fallar()
        endif''', '''        // v30i: misión Sin caídas. v30k: tolera 3.
        call Mis_Caida()''')
cambia('''            // v30j: los enemigos pierden su Evo.
            call ExecuteFunc("Evo_Fin")''', '''            // v30j: los enemigos pierden su Evo.
            call ExecuteFunc("Evo_Fin")
            // v30k: Contrarreloj.
            call Mis_JefesFin()''')
cambia('''    set DevTienda_Marca=AddSpecialEffect("war3mapImported\\\\FountainOfSouls.mdx", DevTienda_X[k], DevTienda_Y[k])''',
       '''    // v30k: en el Rush la tienda no baja: sin marca.
    if not Rush_Modo then
        set DevTienda_Marca=AddSpecialEffect("war3mapImported\\\\FountainOfSouls.mdx", DevTienda_X[k], DevTienda_Y[k])
    endif''')
# Lo protegido: objetivo de la IA de las oleadas (después de WaveAI).
cambia('function Evo_Aparece takes nothing returns nothing\n', '''// v30k: lo protegido es objetivo de la IA de las oleadas (WaveAI quita solo las unidades borradas).
function Pro_Registrar takes nothing returns nothing
    if Pro_U != null then
        call WaveAIRegisterTarget(Pro_U)
    endif
endfunction

function Evo_Aparece takes nothing returns nothing
''')

# Resultados: tabla del Rush, espera a la charla, 25 % más rápidos y muerte 0,35 s más larga.
cambia_en('Punt_HudCrear', "set Punt_Cuadro[p] = Punt_Pieza(p, 720. * 412. / 400., 470. * 412. / 400., 'DSP4')",
          "set Punt_Cuadro[p] = Punt_Pieza(p, 720. * 412. / 400., 470. * 412. / 400., IntegerTertiaryOp(Rush_Modo, 'DSP6', 'DSP4'))")
cambia_en('Punt_Esperar', '''    if Ola_PremioOn then
        return
    endif''', '''    if Ola_PremioOn then
        return
    endif
    // v30k: el cuadro no tapa la charla de los jefes (como mucho 30 s).
    if Rush_Modo and Chr_Fase != 0 and Punt_ChrEspera < 30. then
        set Punt_ChrEspera = Punt_ChrEspera + 0.5
        return
    endif
    set Punt_ChrEspera = 0.''')
cambia_en('Punt_Tick', '''    if Rush_Modo then
        set Punt_T = Punt_T + 0.015
    else
        set Punt_T = Punt_T + 0.01
    endif''', '''    // v30k: un 25 % más rápido (0,015 -> 0,01875; 0,01 -> 0,0125).
    if Rush_Modo then
        set Punt_T = Punt_T + 0.01875
    else
        set Punt_T = Punt_T + 0.0125
    endif''')
cambia('''    elseif Mvp_ModEst == 3 and Punt_T >= Mvp_Fija + 3.2 then''',
       '''    // v30k: la muerte sigue 0,35 s más antes de congelarse (1,15 s en el Rush, 1,55 s fuera).
    elseif Mvp_ModEst == 3 and ( ( Rush_Modo and Punt_T >= Mvp_Fija + 4.156 ) or ( not Rush_Modo and Punt_T >= Mvp_Fija + 3.9375 ) ) then''')

# Las balas sólo tocan unidades con forma registrada (UnitHitShape_radius < 0 no choca): barriles y tótems.
cambia("""        call s__UnitHitShape_register('ze00' , 1.6 , 77.5)
""", """        call s__UnitHitShape_register('ze00' , 1.6 , 77.5)
        // v30k: objetivos de la misión Destruir (ussc igual que en el w3u).
        call s__UnitHitShape_register('nDB0' , 1.4 , 90.0)
        call s__UnitHitShape_register('nDB1' , 1.8 , 160.0)
""")

out = src.replace('\n', '\r\n') if crlf else src
Path(sys.argv[2]).write_bytes(out.encode('latin-1'))
print('v30k listo')
