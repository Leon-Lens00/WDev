#!/usr/bin/env python3
"""v24n (25/11/2026), sobre v24m: tres escenarios seguidos y READY (docs/planes/devmission-v24n.md).

- Sólo se elige héroe: sin votación de escenario (vuelve más adelante); tras la selección, la presentación y Swamped.
- 3 oleadas por escenario: Wave 1 = rondas 1-4 (4 jefes: la élite del tipo 0 y los tipos 1-3), Wave 2 = 5-7 (tipos
  4-6), Wave 3 = 8-10 (tipos 7-9). Ronda_Numero 4, 7, 10 y Ronda_Paso 4, 3, 3.
- Al cerrar el descanso de la Wave 3: fundido, escenario siguiente (Swamped → Ciudadela → Gold Port) con su diálogo y
  READY; todo lo ganado sigue. Victoria al acabar Gold Port.
- Comunes +50 % de vida por escenario pasado (sobre su vida doble); élites y jefes igual.
- Mutaciones: se conservan; desde el primer cambio de escenario también sale el nivel 2.
- Tiers: T2 al pasar al 2.º escenario, T3 al 3.º (en el descanso que cierra el escenario); armas nuevas en el primer
  descanso y en los que cierran un escenario.
- Vampirismo: robo 1-3 %, +1-5 de vida por baja, +0,5-2 de vida por segundo.
- Cajas de munición de las élites: +1 cargador al tope (hasta ×10); al acabar la oleada vuelve al normal.
- READY tras el diálogo: música ya, el modelo Ready (efectos_v24n.py, 'ubrd') y la voz (Ready.wav) a 1,9 s; la oleada
  a 3,75 s.
Uso: v24n.py ENTRADA.j SALIDA.j
"""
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


# ---------------------------------------------------------------- globales
cambia('''integer Esc_Elegido = 2
''', '''// v24n: sin votación, empieza en Swamped y sigue Ciudadela y Gold Port.
integer Esc_Elegido = 0
''')
cambia('''integer Ronda_Numero = 2
integer Ronda_Paso = 2
''', '''// v24n: 3 oleadas por escenario: Ronda_Numero 4, 7, 10 con Ronda_Paso 4, 3, 3.
integer Ronda_Numero = 4
integer Ronda_Paso = 4
// v24n: escenarios terminados (0-2) y si es el último (Gold Port).
integer Etapa_Hechas = 0
boolean Esc_Final = false
// v24n: cargadores de más por cajas de élites (0-9) y regeneración de Vampirismo (vida/s).
integer array Mag_Extra
real array Vamp_Reg
// v24n: aviso READY.
unit array Ready_U
timer Ready_Reloj = null
real Ready_T = 0.
boolean Ready_Sono = false
boolean Ready_Primera = true
sound Ready_Snd = null
''')

# ---------------------------------------------------------------- número de oleada (1-3 en cada escenario)
cambia('''I2S((Ronda_Numero + Ronda_Paso - 1) / Ronda_Paso + 1)''',
       '''I2S(ModuloInteger((Ronda_Numero - 1) / 3, 3) + 1)''')
cambia('''(Ronda_Numero + Ronda_Paso - 1) / Ronda_Paso''', '''(Ronda_Numero - 1) / 3''', 2)
cambia('''    set Bolsa_NC = 2 + jug + IMaxBJ(0, (r + Ronda_Paso - 1) / Ronda_Paso - 1)''',
       '''    set Bolsa_NC = 2 + jug + IMaxBJ(0, (r - 1) / 3 - 1)''')
cambia('''elseif Gua_Ronda[p] != Ronda_Numero and''', '''elseif Gua_Ronda[p] != Ronda_Numero + 16 * Etapa_Hechas and''')
cambia('''set Gua_Ronda[p] = Ronda_Numero''', '''set Gua_Ronda[p] = Ronda_Numero + 16 * Etapa_Hechas''')

# ---------------------------------------------------------------- final de escenario y de partida
cambia('''    return Ronda_Activa and Ronda_Descanso and Ronda_Numero < Ronda_TOTAL and DevTienda_Estado == 2''',
       '''    return Ronda_Activa and Ronda_Descanso and (Ronda_Numero < Ronda_TOTAL or not Esc_Final) and DevTienda_Estado == 2''')
cambia('''not Ronda_Descanso or Ronda_Numero >= Ronda_TOTAL or not UnitAlive(Game_Hero[p])''',
       '''not Ronda_Descanso or (Ronda_Numero >= Ronda_TOTAL and Esc_Final) or not UnitAlive(Game_Hero[p])''')
cambia('''    set Ronda_Fase = 0
    if Ronda_Numero >= Ronda_TOTAL then
        return''', '''    set Ronda_Fase = 0
    // v24n: sólo el último escenario acaba sin descanso.
    if Ronda_Numero >= Ronda_TOTAL and Esc_Final then
        return''')
cambia('''        if Ronda_Numero >= Ronda_TOTAL then
            call TimerStart(CreateTimer(), 2., false, function Ronda_Victoria)''', '''        if Ronda_Numero >= Ronda_TOTAL and Esc_Final then
            call TimerStart(CreateTimer(), 2., false, function Ronda_Victoria)''')
cambia('''    if GetWaveEventWave() == Ronda_Wave then
        // v21c: sin Frm_Fin (las transformaciones por muertes están quitadas).
        call ExecuteFunc("ArmC_Municion")''', '''    if GetWaveEventWave() == Ronda_Wave then
        // v24n: los cargadores de élite vuelven al normal; al cerrar un escenario, uno más hecho (tiers, mutaciones
        // de nivel 2 y vida de los comunes).
        loop
            exitwhen p > 11
            set Mag_Extra[p] = 0
            set p = p + 1
        endloop
        set p = 0
        if Ronda_Numero >= Ronda_TOTAL and not Esc_Final then
            set Etapa_Hechas = Etapa_Hechas + 1
        endif
        // v21c: sin Frm_Fin (las transformaciones por muertes están quitadas).
        call ExecuteFunc("ArmC_Municion")''')

# ---------------------------------------------------------------- avance de oleada
cambia('''        set Ronda_Numero = Ronda_Numero + Ronda_Paso
        call Ronda_Lanzar()
''', '''        // v24n: oleada siguiente o escenario siguiente (Ronda_Siguiente).
        call ExecuteFunc("Ronda_Siguiente")
''')
cambia('''    set Ronda_Numero = Ronda_Numero + Ronda_Paso
    call Ronda_Lanzar()
''', '''    // v24n: oleada siguiente o escenario siguiente (Ronda_Siguiente).
    call ExecuteFunc("Ronda_Siguiente")
''')
cambia('''    call Ronda_TemaEmpezar()
    call Sup_Ronda()''', '''    // v24n: con READY la música ya empezó al cerrarse el diálogo.
    if Ronda_TemaActual == null then
        call Ronda_TemaEmpezar()
    endif
    call Sup_Ronda()''')

# ---------------------------------------------------------------- tiers por escenario
cambia('''function Ronda_Pasadas takes nothing returns integer
    if Ronda_Descanso then
        return Ronda_Numero
    endif
    return Ronda_Numero - 1
endfunction''', '''function Ronda_Pasadas takes nothing returns integer
    // v24n: escenarios terminados (cuenta desde el descanso que cierra el escenario).
    return Etapa_Hechas
endfunction''')
cambia('''    if t <= 1 then
        return 0
    endif
    return (2 * t - 1) * Ronda_Paso
endfunction''', '''    // v24n: un tier más por escenario (T2 al pasar al 2.º, T3 al 3.º).
    if t <= 1 then
        return 0
    endif
    return t - 1
endfunction''')
cambia('''"Tras la oleada " + I2S(Arm_Req(k + 1) / Ronda_Paso)''', '''"Tras el escenario " + I2S(Arm_Req(k + 1))''')
cambia('''"Disponible tras la oleada " + I2S(Arm_Req(t) / Ronda_Paso)''', '''"Disponible tras el escenario " + I2S(Arm_Req(t))''')
cambia('''    local integer r = Ronda_Numero - 1
    local integer q = 0
    if Tec_Niv[p * 200 + x] >= Tec_Max[x] then
        return false
    elseif Tec_T6[x] <= 0. then
        return true
    endif
    if Ronda_Descanso then
        set r = Ronda_Numero
    endif
    // v24l: como las armas (Arm_Req): T2 tras la oleada 3, T3 tras la 5...
    if t <= 1 then
        set q = 0
    else
        set q = (2 * t - 1) * Ronda_Paso
    endif
    return r >= q''', '''    local integer q = 0
    if Tec_Niv[p * 200 + x] >= Tec_Max[x] then
        return false
    elseif Tec_T6[x] <= 0. then
        return true
    endif
    // v24n: como las armas (Arm_Req): un tier más por escenario terminado.
    if t > 1 then
        set q = t - 1
    endif
    return Etapa_Hechas >= q''')
cambia('''            elseif ModuloInteger(Ronda_Numero, 2) == 0 then
                set Her_Refrescos[p] = Her_Refrescos[p] + 1''', '''            else
                // v24n: cada descanso (antes en rondas pares, que eran todas).
                set Her_Refrescos[p] = Her_Refrescos[p] + 1''')
cambia('''            if not ArmC_Esp[p] and Ronda_Pasadas() >= Ronda_Paso and ModuloInteger(Ronda_Pasadas() / Ronda_Paso, 2) == 1 then''',
       '''            // v24n: en el primer descanso y en los que cierran un escenario (con el tier nuevo).
            if not ArmC_Esp[p] and ((Etapa_Hechas == 0 and Ronda_Numero == 4) or Ronda_Numero >= Ronda_TOTAL) then''')

# ---------------------------------------------------------------- mutaciones de nivel 2 desde el 2.º escenario
cambia('''    set Mut_Tope = IMinBJ(6, m + 1)
''', '''    set Mut_Tope = IMinBJ(6, m + 1)
    // v24n: desde el cambio de escenario también el nivel 2.
    if Etapa_Hechas > 0 then
        set Mut_Tope = IMaxBJ(Mut_Tope, 2)
    endif
''')

# ---------------------------------------------------------------- comunes +50 % por escenario
cambia('''    if g == 2 then
        set f = f + 1.
    endif''', '''    if g == 2 then
        set f = f + 1.
        // v24n: +50 % de su vida (doble) por escenario pasado: ×1,5 en Ciudadela y ×2 en Gold Port.
        set f = f + Etapa_Hechas
    endif''')

# ---------------------------------------------------------------- munición de élite hasta ×10
cambia('''        if not falta then
            set h = null
            set c = null
            return false
        endif''', '''        // v24n: cada caja de élite sube el tope del cargador un cargador más, hasta ×10 (Ronda_AlTerminar lo devuelve).
        if Mag_Extra[p] < 9 then
            set Mag_Extra[p] = Mag_Extra[p] + 1
            set falta = true
        endif
        if not falta then
            set h = null
            set c = null
            return false
        endif''')
cambia('''        return Arm_Mag[w] + IMaxBJ(Arm_NMag[i], R2I(I2R(Arm_Mag[w]) * Arm_BMag[i] + 0.5))''',
       '''        // v24n: × (1 + cargadores de élite).
        return ( Arm_Mag[w] + IMaxBJ(Arm_NMag[i], R2I(I2R(Arm_Mag[w]) * Arm_BMag[i] + 0.5)) ) * ( 1 + Mag_Extra[p] )''')

# ---------------------------------------------------------------- Vampirismo
cambia('''    set Her_Tabla[615] = 2
    set Her_Tabla[616] = 3
    set Her_Tabla[617] = 4
    set Her_Tabla[618] = 5
    set Her_Tabla[619] = 6
''', '''    // v24n: Vampirismo por calidad 1-5 (antes 2-6).
    set Her_Tabla[615] = 1
    set Her_Tabla[616] = 2
    set Her_Tabla[617] = 3
    set Her_Tabla[618] = 4
    set Her_Tabla[619] = 5
''')
REG = 'RMinBJ(0.25 + 0.25 * v, 1.) + RMaxBJ(0., 0.5 * (v - 3))'
cambia('''        return "Robas el " + I2S(v) + " % del daño,|n+" + I2S(4 * v) + " de vida por baja|ny +" + I2S(2 * v) + " de vida por segundo."''',
       '''        // v24n: 1-3 %, 1-5 por baja y 0,5-2 por segundo (Leon).
        return "Robas el " + Mut_Pc(0.5 + 0.5 * v) + " % del daño,|n+" + I2S(v) + " de vida por baja|ny +" + Mut_Pc(''' + REG + ''') + " de vida por segundo."''')
cambia('''        set Her_Robo[p] = Her_Robo[p] + v / 100.
        set Her_CuraK[p] = Her_CuraK[p] + 4 * v
        if u != null then
            call BM_Add(u, 2, 2 * v)
        endif''', '''        // v24n: 1-3 %, +1-5 por baja y 0,5-2 vida/s (Vamp_Reg en Bat_Paso, admite decimales).
        set Her_Robo[p] = Her_Robo[p] + (0.5 + 0.5 * v) / 100.
        set Her_CuraK[p] = Her_CuraK[p] + v
        set Vamp_Reg[p] = Vamp_Reg[p] + ''' + REG)
cambia('''        call Luz_Ajustar(p, false)
        set p = p + 1
    endloop
endfunction

function Bat_Recargar''', '''        call Luz_Ajustar(p, false)
        // v24n: regeneración de Vampirismo, cada 0,1 s.
        if Vamp_Reg[p] > 0. and UnitAlive(Game_Hero[p]) then
            call SetWidgetLife(Game_Hero[p], GetWidgetLife(Game_Hero[p]) + 0.1 * Vamp_Reg[p])
        endif
        set p = p + 1
    endloop
endfunction

function Bat_Recargar''')

# ---------------------------------------------------------------- sin votación de escenario
cambia('''// Called by Title_Tick every 0.05 s: one second every 20 ticks; at 0 the choices stay as they are.''',
       '''// v24n: sin selección de escenario (volverá más adelante): Swamped Temple y la presentación de siempre.
function Esc_Saltar takes nothing returns nothing
    local integer i = 0
    call DestroyTimer(GetExpiredTimer())
    if Title_Exited or not Hero_Active then
        return
    endif
    set Esc_Elegido = 0
    set Esc_Final = false
    loop
        exitwhen i > 7
        call Title_Show(Hero_Bg[i], false)
        set i = i + 1
    endloop
    call Esc_SinTablero()
    call Pres_Begin()
endfunction

// Called by Title_Tick every 0.05 s: one second every 20 ticks; at 0 the choices stay as they are.''')
cambia('''            call TimerStart(CreateTimer(), 5, false, function Boss_Start)''',
       '''            call TimerStart(CreateTimer(), 5, false, function Esc_Saltar)''')

# ---------------------------------------------------------------- diálogo de nuevo en cada escenario
i0 = src.index(U('''    // The dialogue still has one camera and one owner: the first player.\n'''))
fin = U('''    call TimerStart(CreateTimer(), 1.5, false, function Dlg_Abrir)\n''')
i1 = src.index(fin, i0) + len(fin)
bloque = src[i0:i1]
assert src.count(bloque) == 1 and src.rindex(U('function ConversationUI___Start'), 0, i0) > 0
src = src[:i0] + U('''    // v24n: el panel y sus piezas, también al llegar a cada escenario (ConversationUI___Montar).
    call ConversationUI___Montar()
''') + src[i1:]
cambia('''function ConversationUI___Start takes nothing returns nothing''',
       '''// v24n: panel, retratos y textos del diálogo de llegada (antes dentro de ConversationUI___Start); Dlg_Fin los quita.
function ConversationUI___Montar takes nothing returns nothing
    local integer i= 0
    local integer eye
''' + bloque.encode('latin-1').decode('utf-8') + '''endfunction

function ConversationUI___Start takes nothing returns nothing''')

# ---------------------------------------------------------------- READY tras el diálogo
cambia('''    call TimerStart(CreateTimer(), 3., false, function DevWave_Arrancar)
endfunction''', '''    // v24n: READY y luego la oleada (antes 3 s de espera).
    call Ready_Empezar()
endfunction''')
cambia('''// v24e: diálogo de llegada. Si no llega a abrirse, las oleadas no se quedan esperando.''', '''// v24n: READY al cerrarse el diálogo (Leon): la música ya, el modelo Ready (ModelEditor ready-nebula-v4, Birth de
// 2,76 s) delante de la cámara de cada jugador (sólo su alfa es local), la voz a 1,9 s con las letras ya dibujadas y la
// oleada a 3,75 s, al acabar la voz. La primera de la partida arranca los relojes (DevWave_Arrancar); las de los
// escenarios siguientes, Ronda_Lanzar.
function Ready_Quitar takes nothing returns nothing
    local integer p = 0
    loop
        exitwhen p > 11
        if Ready_U[p] != null then
            call RemoveUnit(Ready_U[p])
            set Ready_U[p] = null
        endif
        set p = p + 1
    endloop
endfunction

function Ready_Tick takes nothing returns nothing
    local integer p = 0
    set Ready_T = Ready_T + 0.02
    if Ready_T < 2.8 then
        loop
            exitwhen p > 11
            if Ready_U[p] != null then
                call HealthBars__Place(Ready_U[p], Game_Cam[p], 961., 432.323669, 395.)
            endif
            set p = p + 1
        endloop
    else
        call Ready_Quitar()
    endif
    if Ready_T >= 1.9 and not Ready_Sono then
        set Ready_Sono = true
        call StartSound(Ready_Snd)
    endif
    if Ready_T >= 3.75 then
        call PauseTimer(Ready_Reloj)
        call Ready_Quitar()
        if Ready_Primera then
            set Ready_Primera = false
            call TimerStart(CreateTimer(), 0., false, function DevWave_Arrancar)
        else
            call Ronda_Lanzar()
        endif
    endif
endfunction

function Ready_Empezar takes nothing returns nothing
    local integer p = 0
    local unit u
    if Ronda_TemaActual == null then
        call Ronda_TemaEmpezar()
    endif
    if Ready_Snd == null then
        set Ready_Snd = CreateSound("war3mapImported\\\\Ready.wav", false, false, false, 10, 10, "")
        call SetSoundDuration(Ready_Snd, 1960)
        call SetSoundVolume(Ready_Snd, 127)
    endif
    if Ready_Reloj == null then
        set Ready_Reloj = CreateTimer()
    endif
    loop
        exitwhen p > 11
        if Game_On[p] and p != Bot_P and Game_Cam[p] != 0 then
            // Facing 0: la X del modelo a la derecha de la pantalla (la cámara de juego mira a +Y).
            set u = CreateUnit(CAMERA_DUMMY_PLAYER, 'ubrd', 0., 0., 0.)
            call UnitAddAbility(u, s__Interface_DESTROYER_FORM_ID)
            call UnitRemoveAbility(u, s__Interface_DESTROYER_FORM_ID)
            call UnitAddAbility(u, s__Interface_LOCUST_ID)
            call UnitRemoveAbility(u, s__Interface_LOCUST_ID)
            call SetUnitInvulnerable(u, true)
            call SetUnitBlendTime(u, 0.)
            // Letras de 1024 a ~1000 px de ancho a 395 de distancia.
            call SetUnitScale(u, 0.29, 0.29, 0.29)
            if GetLocalPlayer() == Player(p) then
                call SetUnitVertexColor(u, 255, 255, 255, 255)
            else
                call SetUnitVertexColor(u, 255, 255, 255, 0)
            endif
            call HealthBars__Place(u, Game_Cam[p], 961., 432.323669, 395.)
            call SetUnitAnimationByIndex(u, 0)
            set Ready_U[p] = u
        endif
        set p = p + 1
    endloop
    set u = null
    set Ready_T = 0.
    set Ready_Sono = false
    call TimerStart(Ready_Reloj, 0.02, true, function Ready_Tick)
endfunction

// v24e: diálogo de llegada. Si no llega a abrirse, las oleadas no se quedan esperando.''')

# ---------------------------------------------------------------- paso de escenario
cambia('''// v10r: the presentation's end, in the dark (from Pres_Tick by name).''', '''// v24n: tres escenarios seguidos (Leon): al cerrar el descanso de la Wave 3, fundido a negro; el escenario siguiente
// (Swamped 0 → Ciudadela 1 → Gold Port 2) con su raza, puntos de oleada, tienda, munición, límites, héroes en su
// inicio y visión; fundido de entrada, su diálogo (Dlg_Abrir por Esc_Elegido) y READY. Armas, cartas, oro, vidas y
// mutaciones siguen.
function Etapa_Ver takes nothing returns nothing
    call DestroyTimer(GetExpiredTimer())
    call Pres_Black(255, 0, 1.0)
    call ConversationUI___Montar()
endfunction

function Etapa_Montar takes nothing returns nothing
    local integer e
    local integer p = 0
    local integer s
    call DestroyTimer(GetExpiredTimer())
    set Esc_Elegido = IMinBJ(2, Esc_Elegido + 1)
    set e = Esc_Elegido
    set Esc_Final = e >= 2
    set Raza = Raza_DeEsc(e)
    set Ronda_Paso = 4
    set Ronda_Numero = 4
    call DevWave_Marcadores()
    call DevTienda_Datos()
    set DevTienda_Punto = -1
    call DevTienda_Mudar()
    call RemoveRect(Arena_Camara)
    set Arena_Camara = Rect(Esc_Cam[e * 4] + GetCameraMargin(CAMERA_MARGIN_LEFT), Esc_Cam[e * 4 + 1] + GetCameraMargin(CAMERA_MARGIN_BOTTOM), Esc_Cam[e * 4 + 2] - GetCameraMargin(CAMERA_MARGIN_RIGHT), Esc_Cam[e * 4 + 3] - GetCameraMargin(CAMERA_MARGIN_TOP))
    call SetCameraBoundsToRect(Arena_Camara)
    loop
        exitwhen p > 11
        if Camera_DummyUnit[p] != null then
            call SetUnitX(Camera_DummyUnit[p], Esc_CX[e])
            call SetUnitY(Camera_DummyUnit[p], Esc_CY[e])
        endif
        if Game_On[p] and p < 8 then
            set Vidas_X[p] = Esc_SX[e * 8 + p]
            set Vidas_Y[p] = Esc_SY[e * 8 + p]
            if GetUnitTypeId(Game_Hero[p]) != 0 then
                call SetUnitPosition(Game_Hero[p], Vidas_X[p], Vidas_Y[p])
                set s__GroundMotion_hasGoal[s__RapidPair_motion[Game_Pair[p]]] = false
            endif
            call FogModifierStart(CreateFogModifierRect(Player(p), FOG_OF_WAR_VISIBLE, Rect(Esc_Vis[e * 4], Esc_Vis[e * 4 + 1], Esc_Vis[e * 4 + 2], Esc_Vis[e * 4 + 3]), true, true))
        endif
        set p = p + 1
    endloop
    set s = GetPlayerId(GetLocalPlayer())
    if s > 7 then
        set s = 0
    endif
    call SetCameraPosition(Esc_SX[e * 8 + s], Esc_SY[e * 8 + s])
    call TimerStart(CreateTimer(), 1.0, false, function Etapa_Ver)
endfunction

function Etapa_Empezar takes nothing returns nothing
    call Pres_Black(0, 255, 1.0)
    call TimerStart(CreateTimer(), 1.2, false, function Etapa_Montar)
endfunction

// v24n: tras el descanso (Ronda_Cuenta o Cua_MuestraFin, por nombre): la oleada siguiente o el escenario siguiente.
function Ronda_Siguiente takes nothing returns nothing
    if Ronda_Numero >= Ronda_TOTAL and not Esc_Final then
        call Etapa_Empezar()
        return
    endif
    set Ronda_Paso = 3
    set Ronda_Numero = Ronda_Numero + 3
    call Ronda_Lanzar()
endfunction

// v10r: the presentation's end, in the dark (from Pres_Tick by name).''')

# Lo que queda de Ronda_Paso: los jefes de la oleada (n - Ronda_Paso .. n - 1) y lo de v24n.
assert src.count("Ronda_Paso") == 7, src.count("Ronda_Paso")

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v24n: 3 escenarios × 3 oleadas, READY, sin votación de escenario, Vampirismo, munición de élite ×10')
