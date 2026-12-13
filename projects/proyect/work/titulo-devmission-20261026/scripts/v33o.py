#!/usr/bin/env python3
r"""v33o (07/12/2026), sobre v33n: el juego se simplifica para lo que viene (Leon).

- Misiones: fuera las de cada wave (y con ellas las maldiciones por fallarlas). Queda una sola, la «Misión Secreta»
  del mapa: rescatar a 10 supervivientes, siempre 10. Van en los puntos de la tienda y, si no alcanzan, en puntos de
  aparición de enemigos al azar (separados 300). Sin indicador en el borde: hay que buscarlos por el mapa. Al rescatar
  a los 10 se llama a Res_Evento (vacío: el evento se desarrolla después). En los mapas con tramos (VP, Torre) los que
  falten se recolocan en el tramo nuevo. Un solo cuadro (MisCuadro.mdx de cuadro_v33o.py): grande al empezar el mapa y
  luego pequeño arriba a la derecha. Estrellas del mapa por rescatados (10: 3, 7-9: 2, 4-6: 1).
- Sin muestras de Evo ni cristales ni runas de curación al morir los enemigos.
- Linterna infinita: los jefes ya no bajan la batería ni llevan luz; el renglón de la luz sale del texto del héroe.
- Armas: el código queda; el héroe sólo tiene el rifle, que pasa a llamarse «Disparo básico», sin libro V ni F/G, sin
  armas nuevas por mapa y sin sobrecarga (dispara sin parar; fuera la barra del texto del héroe). Las cartas de
  premio y de Tus mejoras son de Potencia para el disparo.
- Técnicas: los héroes no reciben Q W E R ni pasivas (nivel 0, sin botones, sin el escudo de Ivan). Quedan Atacar
  (A), Dash y ocultar la interfaz.
Uso: v33o.py ENTRADA_V33N.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'Tor_Entrar' in src and 'Res_Evento' not in src
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


def funcion(nombre, nuevo):
    """Sustituye la función entera (de su cabecera al primer endfunction)."""
    global src
    m = list(re.finditer(r'^function %s takes[^\n]*\n.*?^endfunction\n' % nombre, src, re.M | re.S))
    assert len(m) == 1, (nombre, len(m))
    src = src[:m[0].start()] + U(nuevo) + src[m[0].end():]


# ---- globales
cambia('\nendglobals\n', '''
// v33o: juego simplificado (Misión Secreta, sin botín, linterna infinita, sólo Disparo básico, sin técnicas).
boolean V33o_SinBotin = true
boolean Luz_Infinita = true
boolean Arm_SoloBasico = true
boolean Tec_Sin = true
integer Res_Tramo = -1
endglobals
''')

# ---- Misión Secreta: 10 supervivientes por mapa
cambia('''    loop
        exitwhen i > 7
        if Res_U[i] != null then''', '''    // v33o: hasta 10 supervivientes.
    loop
        exitwhen i > 11
        if Res_U[i] != null then''')

cambia('// Cada 0,1 s: rescates, Sin aliento (la vida no sube) y cajas de vida rojas para el maldito.\n', r'''// v33o: el evento de la Misión Secreta (se desarrollará después).
function Res_Evento takes nothing returns nothing
endfunction

// v33o: un superviviente rescatado; con los 10, Misión Secreta cumplida.
function Res_Avanza takes nothing returns nothing
    set Mis_LargaProg = Mis_LargaProg + 1
    set Mis_Ver = Mis_Ver + 1
    if Mis_LargaRes == 0 and Mis_LargaProg >= Mis_LargaMeta then
        set Mis_LargaRes = 1
        call Chat_AvisoTodos(6., "|cff60ff60Misión Secreta cumplida:|r los " + I2S(Mis_LargaMeta) + " supervivientes están a salvo.")
        call Racha_Sonar("Sound\\Interface\\QuestCompleted.wav")
        call Res_Evento()
    else
        call Chat_AvisoTodos(4., "|cff8cc8ffSuperviviente rescatado:|r " + I2S(Mis_LargaProg) + "/" + I2S(Mis_LargaMeta))
    endif
endfunction

// v33o: m supervivientes: primero los puntos de la tienda (en orden al azar) y, si no alcanzan, puntos de aparición de
// enemigos al azar separados 300 de los ya usados. Mismo tipo, escala y fuego azul que Res_Crear.
function Res_Crear10 takes integer m returns nothing
    local integer n = Esc_TiendaN[Esc_Elegido]
    local integer w = DevWave_Marcas
    local integer array l
    local integer i = 0
    local integer j
    local integer k
    local integer id
    local integer intentos = 0
    local boolean ok
    local real x
    local real y
    call Res_Limpiar()
    loop
        exitwhen i >= n
        set l[i] = i
        set i = i + 1
    endloop
    set i = 0
    loop
        exitwhen i >= n
        set j = GetRandomInt(i, n - 1)
        set k = l[j]
        set l[j] = l[i]
        set l[i] = k
        set i = i + 1
    endloop
    set i = 0
    loop
        exitwhen Res_N >= m or ( i >= n and ( w <= 0 or intentos > 300 ) )
        if i < n then
            set x = DevTienda_X[l[i]]
            set y = DevTienda_Y[l[i]]
            set i = i + 1
            set ok = true
        else
            set k = GetRandomInt(0, w - 1)
            set x = DevWave_MarcaX[k]
            set y = DevWave_MarcaY[k]
            set intentos = intentos + 1
            set ok = true
            set j = 0
            loop
                exitwhen j >= Res_N or not ok
                if ( x - Obj_X[j] ) * ( x - Obj_X[j] ) + ( y - Obj_Y[j] ) * ( y - Obj_Y[j] ) < 90000. then
                    set ok = false
                endif
                set j = j + 1
            endloop
        endif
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
            set Res_U[Res_N] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), id, x, y, GetRandomReal(0., 360.))
            call SetUnitInvulnerable(Res_U[Res_N], true)
            call UnitAddAbility(Res_U[Res_N], 'Aloc')
            call UnitRemoveAbility(Res_U[Res_N], 'Awan')
            call Esc_Pon(Res_U[Res_N], 3., 3., 3.)
            set Res_Fx[Res_N] = AddSpecialEffectTarget("war3mapImported\\FountainOfSoulsAzul.mdx", Res_U[Res_N], "origin")
            set Res_T[Res_N] = 0.
            set Obj_X[Res_N] = x
            set Obj_Y[Res_N] = y
            set Obj_On[Res_N] = true
            set Res_N = Res_N + 1
        endif
    endloop
    set Obj_N = Res_N
endfunction

// Cada 0,1 s: rescates, Sin aliento (la vida no sube) y cajas de vida rojas para el maldito.
''')
cambia('''    if Mis_Tipo == 1 and Mis_Estado == 0 then
        loop
            exitwhen i >= Res_N''', '''    // v33o: rescates de la Misión Secreta (todo el mapa, también en el descanso).
    if Mis_LargaRes == 0 and Res_N > 0 then
        loop
            exitwhen i >= Res_N''')
cambia('''                    call DestroyEffect(Res_Fx[i])
                    set Res_Fx[i] = null
                    set Obj_On[i] = false
                    call Mis_Avanza()''', '''                    call DestroyEffect(Res_Fx[i])
                    set Res_Fx[i] = null
                    set Obj_On[i] = false
                    call Res_Avanza()''')

funcion('Mis_Empezar', r'''function Mis_Empezar takes nothing returns nothing
    local integer p = 0
    local integer c
    if not Mis_Datos then
        call Mal_Init()
        call Mis_PlanInit()
    endif
    if Mis_Trg == null then
        set Mis_Trg = CreateTrigger()
        call TriggerAddAction(Mis_Trg, function Mis_Muere)
        set Mis_G = CreateGroup()
    endif
    // v33o: sin misión por wave; la Misión Secreta (10 rescates) dura todo el mapa.
    if Mis_Ola <= 1 then
        set Mis_Ola = 1
        set Mis_LargaProg = 0
        set Mis_LargaMeta = 10
        set Mis_LargaRes = 0
        set Mis_Fallos = 0
        set c = 0
        loop
            exitwhen c > 10
            set Mis_Res[c] = 0
            set Mis_ResTipo[c] = 0
            set c = c + 1
        endloop
        set Mis_Mapa = true
        call Res_Limpiar()
        call Obj_Limpiar()
        set Res_Tramo = -1
        call Racha_Sonar("Sound\\Interface\\QuestNew.wav")
    endif
    set Mis_Tipo = 1
    set Mis_Estado = 0
    set Mis_Prog = 0
    set Mis_Meta = 0
    set Mis_Resta = 0
    // En VP y la Torre, los que falten pasan al tramo nuevo.
    if Mis_LargaRes == 0 and Res_Tramo != Tramo then
        set Res_Tramo = Tramo
        call Res_Crear10(Mis_LargaMeta - Mis_LargaProg)
    endif
    call Mal_Activar()
    call ExecuteFunc("Evo_Empezar")
    // Sin armas MVP (sólo hay un arma).
    loop
        exitwhen p > 11
        set Mvp_ListaN[p] = 0
        set c = 0
        loop
            exitwhen c > 6
            set Arm_MvpD[p * 7 + c] = 0.
            set c = c + 1
        endloop
        set p = p + 1
    endloop
    set Mis_T0 = TimerGetElapsed(s__RapidPair_clock)
    set Mis_Ver = Mis_Ver + 1
    if Mis_Reloj == null then
        set Mis_Reloj = CreateTimer()
        call TimerStart(Mis_Reloj, 0.1, true, function Mis_Tic)
    endif
endfunction
''')

funcion('Mis_Fin', r'''function Mis_Fin takes nothing returns nothing
    local integer p = 0
    set Mal_PremioRojo = false
    if Mis_Tipo == 0 then
        return
    endif
    // v33o: sin misión por wave ni maldiciones; al acabar el mapa se cierra la Misión Secreta.
    set Mis_Res[Mis_I()] = 0
    set Mis_ResTipo[Mis_I()] = 0
    call ExecuteFunc("Bolsa_Vaciar")
    call Mal_Gastar()
    if Mis_Ola >= Ola_Max() then
        loop
            exitwhen p > 11
            set Mal_LargaTx[p] = ""
            set p = p + 1
        endloop
        if Mis_LargaRes == 0 then
            set Mis_LargaRes = 2
            call Chat_AvisoTodos(6., "|cffff5050Misión Secreta sin cumplir:|r " + I2S(Mis_LargaProg) + "/" + I2S(Mis_LargaMeta) + " supervivientes")
        endif
        call Res_Limpiar()
        call Obj_Limpiar()
        call ExecuteFunc("Lar_Mapa")
        set Mis_Tipo = 0
    endif
    set Mis_Ver = Mis_Ver + 1
endfunction
''')

# Sin indicador de los supervivientes (hay que buscarlos).
cambia('if ( Mis_Tipo == 1 or Mis_Tipo == 4 or Mis_Tipo == 5 or Mis_Tipo == 6 ) and Mis_Estado == 0',
       'if ( Mis_Tipo == 4 or Mis_Tipo == 5 or Mis_Tipo == 6 ) and Mis_Estado == 0')

# Un solo cuadro: grande sólo al empezar el mapa, en el centro (MisCuadro de cuadro_v33o.py).
cambia('set big = Mis_Previa() or Premio_Vis[p] or ( Ronda_Activa and TimerGetElapsed(s__RapidPair_clock) - Mis_FinT < 4. )',
       'set big = Mis_Previa() and Mis_Ola <= 1')
cambia('''        if k == 2 then
            // v30o: la maldición va en sus propias tarjetas (MalC_Hud).''', '''        if k >= 1 then
            // v33o: sólo el cuadro de la Misión Secreta (k 0). v30o: la maldición va en sus propias tarjetas.''')
cambia('''            if k == 0 then
                set bx = 640.''', '''            if k == 0 then
                set bx = 960.''')
# El modelo nuevo no tiene la pose baja del premio: el cuadro no baja a y 120 ni se ve en el premio.
cambia('''            set by = 335.
            if Premio_Vis[p] then
                set by = 120.
            endif''', '''            set by = 335.''')
cambia('set vis = base and not oc and Mis_Tipo != 0 and ( Ronda_Activa or Premio_Vis[p] or Mis_Previa() )',
       'set vis = base and not oc and Mis_Tipo != 0 and ( Ronda_Activa or Mis_Previa() )')
n0 = src.count(U('call MisC_Pon(p * 3, "|cff8cc8ffMapa:|r Cristales de Evo'))
assert n0 == 1
src = re.sub(U(r'                call MisC_Pon\(p \* 3, "\|cff8cc8ffMapa:\|r Cristales de Evo[^\n]*\n'),
             lambda m: U('                call MisC_Pon(p * 3, "|cff8cc8ffMisión Secreta|r|n|cffffcc00" + I2S(Mis_LargaProg) + "/" + I2S(Mis_LargaMeta) + "|r" + s, 0.0105)\n'),
             src)
assert src.count(U('set nom = "|cff8cc8ffMisión principal del mapa|r|nCristales de Evo')) == 1
src = re.sub(U(r'                set nom = "\|cff8cc8ffMisión principal del mapa\|r\|nCristales de Evo[^\n]*\n'),
             lambda m: U('                set nom = "|cff8cc8ffMisión Secreta|r|nRescate|nHay |cff8cc8ff" + I2S(Mis_LargaMeta) + " supervivientes|r escondidos por el mapa.|nBúscalos y quédate 2 s junto a cada uno.|nProgreso: |cffffcc00" + I2S(Mis_LargaProg) + "/" + I2S(Mis_LargaMeta) + "|r" + s\n'),
             src)

# Resultados del mapa: tarjeta y estrellas de la Misión Secreta.
cambia("    set PuntM_Tex[3] = 'DMB9'", "    set PuntM_Tex[3] = 'DMB0'")
cambia('''        if Mis_LargaRes == 1 then
            set n = n + 1
        endif
        set Punt_Estrellas = IMaxBJ(0, n - 1)''', '''        // v33o: estrellas por supervivientes rescatados (10: 3, 7-9: 2, 4-6: 1).
        set Punt_Estrellas = IMinBJ(3, Mis_LargaProg * 3 / IMaxBJ(1, Mis_LargaMeta))''')

# ---- sin botín de los enemigos
cambia('''function Bolsa_Muerte takes unit u, boolean comun returns nothing
    local integer id = GetUnitTypeId(u)
    local real a
    local integer k = 0
''', '''function Bolsa_Muerte takes unit u, boolean comun returns nothing
    local integer id = GetUnitTypeId(u)
    local real a
    local integer k = 0
    // v33o: sin muestras ni cristales de Evo.
    if V33o_SinBotin then
        return
    endif
''')
cambia('''    if WaveEventIsRetired or u == null or RazaE_K(id) < 0 then
        set u = null
        return
    endif
    set a = GetRandomReal(0., 360.)''', '''    // v33o: sin runas de curación de las élites.
    if WaveEventIsRetired or u == null or RazaE_K(id) < 0 or V33o_SinBotin then
        set u = null
        return
    endif
    set a = GetRandomReal(0., 360.)''')

# ---- linterna infinita, jefes sin luz
cambia('''function Luz_JefeEmpieza takes nothing returns nothing
    local integer p = 0
''', '''function Luz_JefeEmpieza takes nothing returns nothing
    local integer p = 0
    // v33o: linterna infinita; el jefe no la gasta ni lleva luz.
    if Luz_Infinita then
        return
    endif
''')
cambia('+ "|n" + Arm_Lin[p] + "|n" + Dash_Lin[p] + "|n" + Bat_Lin[p], 0.014)',
       '+ "|n" + Arm_Lin[p] + "|n" + Dash_Lin[p], 0.014)')

# ---- sólo Disparo básico, sin sobrecarga
cambia('set Cat_Uno[2] = "Rifle"', 'set Cat_Uno[2] = "Disparo básico"')
cambia('''        local unit u= Game_Ctrl[p]
        local integer c= 0
        if u == null then
            return
        endif
        if GetUnitAbilityLevel(u, 'AWlb') == 0 then''', '''        local unit u= Game_Ctrl[p]
        local integer c= 0
        // v33o: sin libro de armas (sólo el Disparo básico).
        if u == null or Arm_SoloBasico then
            set u=null
            return
        endif
        if GetUnitAbilityLevel(u, 'AWlb') == 0 then''')
cambia('''        local unit u= Game_Ctrl[p]
        local integer c= 0
        if Arm_Tier[p * 7 + 1] == 0 then''', '''        local unit u= Game_Ctrl[p]
        local integer c= 0
        // v33o: sólo el rifle (Disparo básico), sin F/G ni libro.
        if Arm_SoloBasico then
            if Arm_Tier[p * 7 + 2] == 0 then
                set Arm_Tier[p * 7 + 2]=1
                set Arm_Clip[p * 7 + 2]=Arm_Mag[14]
                set Arm_Rva[p * 7 + 2]=Arm_Res[14]
            endif
            set Arm_Cat[p]=2
            set u=null
            return
        endif
        if Arm_Tier[p * 7 + 1] == 0 then''')
cambia('''    local integer w = e * 7 + t - 1
    if e < 0 or e > 6 or t > 7 then''', '''    local integer w = e * 7 + t - 1
    // v33o: no se ganan otras armas.
    if e < 0 or e > 6 or t > 7 or ( Arm_SoloBasico and e != 2 ) then''')
cambia('                call Rush_ArmNuevaDar(p)\n', '''                // v33o: sin arma nueva por mapa.
                if not Arm_SoloBasico then
                    call Rush_ArmNuevaDar(p)
                endif
''')
cambia('''            // v27e: calor en lugar de bala.
            set Sob_Calor[p * 7 + c]=Sob_Calor[p * 7 + c] + Arm_IntJ(p, w) * ( 1. / ( 10. * ( 1. + Sob_Mej[p * 7 + c] ) ) + 1. / 12. ) * Evo_LadF(p)
            if Sob_Calor[p * 7 + c] >= 1. then''', '''            // v27e: calor en lugar de bala. v33o: sin sobrecarga (Arm_SoloBasico).
            if not Arm_SoloBasico then
                set Sob_Calor[p * 7 + c]=Sob_Calor[p * 7 + c] + Arm_IntJ(p, w) * ( 1. / ( 10. * ( 1. + Sob_Mej[p * 7 + c] ) ) + 1. / 12. ) * Evo_LadF(p)
            endif
            if Sob_Calor[p * 7 + c] >= 1. then''')
cambia('''    if c == 5 then
        set s = s
    else''', '''    // v33o: sin barra de sobrecarga.
    if c == 5 or Arm_SoloBasico then
        set s = s
    else''')
# Cartas: Potencia (151) del disparo; sin Cargador extra (refrigeración) ni cartas de técnicas.
cambia('''            if GetRandomInt(1, 100) <= 50 then
                set Cua_HCand[k] = 152''', '''            if GetRandomInt(1, 100) <= 50 and not Arm_SoloBasico then
                set Cua_HCand[k] = 152''')
cambia('''    local integer r = Pj_Fila(GetUnitTypeId(Game_Hero[p]))
    if r >= 0 then
        set x = Pj_TecA[r]''', '''    local integer r = Pj_Fila(GetUnitTypeId(Game_Hero[p]))
    // v33o: sin técnicas, la mano es de Potencia para el Disparo básico.
    if Tec_Sin then
        loop
            exitwhen i > 4
            set Cua_HCand[k + i] = 151
            set Her_Tipo[k + i] = 2
            set Her_Cal[k + i] = Her_TiraCalBruto(p)
            set i = i + 1
        endloop
        return
    endif
    if r >= 0 then
        set x = Pj_TecA[r]''')

# ---- sin técnicas
cambia('            set Tec_Niv[p * 200 + x] = IMaxBJ(1, Tec_Ini[x])',
       '            // v33o: sin técnicas (nivel 0: sin botón ni pasiva).\n'
       '            set Tec_Niv[p * 200 + x] = IntegerTertiaryOp(Tec_Sin, 0, IMaxBJ(1, Tec_Ini[x]))')
cambia('''    // v28p: el Fénix sólo marca Plumas ardientes en cada impacto.
    if t == 'hFnx' then
        call Fpl_Marca(p, Prc_T)''', '''    // v33o: sin pasivas de los personajes al impactar.
    if Tec_Sin then
        set h = null
        return
    endif
    // v28p: el Fénix sólo marca Plumas ardientes en cada impacto.
    if t == 'hFnx' then
        call Fpl_Marca(p, Prc_T)''')
cambia('''function Don_Botones takes integer p, integer id returns nothing
''', '''function Don_Botones takes integer p, integer id returns nothing
    // v33o: sin botones de técnicas.
    if Tec_Sin then
        return
    endif
''')
cambia('''    if id == 'hIvb' then
        if Ive_Tr == null then''', '''    // v33o: sin el escudo pasivo de Ivan.
    if id == 'hIvb' and not Tec_Sin then
        if Ive_Tr == null then''')

out = src.replace('\n', '\r\n') if crlf else src
Path(sys.argv[2]).write_bytes(out.encode('latin-1'))
print('v33o listo:', Path(sys.argv[2]).name)
