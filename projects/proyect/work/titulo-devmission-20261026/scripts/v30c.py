#!/usr/bin/env python3
"""v30c (03/12/2026), sobre v30b-motor: 3 waves por mapa en Rush, 4 mejoras por wave, pantalla de listos entre mapas
y entrada con teletransporte.

Leon:
- "vale, vamos a simplificar a 3 rondas ahora, usemos la version de motor, el flujo sera el mismo boss a la mitad de
  unidades kileadas ... en caso de VP ... sera una Wave por tramo ahora, se ocultara el inidicador de tienda tambien".
- "el jugador ya no comprara, ahora al terminar la wave 1 - 2 - 3, incluyendo matar a todos los enemigos, asi como el
  cuadro de resultados bajaran cuatro cuadros, con 2 mejoras de armas y 2 de habilidades, estaran por 8 segundos, al
  centro de ellos sobre arriba dira Ganaste 4 mejoras ... al terminar las waves, seguira el efecto de fade, solo que en
  la tienda llevara directo a las mejoras que el jugador gano ... al dar entendido llevara a otro apartado que mostrara
  8 cuadros algo grandes ... arriba los nombres y debajo si esta listo ... sobre los slots vacios solo estara un ? ...
  tendran 45segundos, en caso todos ya dan listo rapidamente ese tiempo baja a 3 ... al acabar el tiempo a 0, llevara
  a todos con un listo automatico ... y mostrara el cuadro de jugadores por 3 segundos mas ... a cambio de ir su
  incono ahora ira su portrait ... 2 filas 4 arriba y los otro 4 abajo".
- Durante el diálogo los héroes ocultos y quietos; tras el READY aparecen con el teletransporte de los enemigos.
- "la 2da parte de la musica entraria a mitad de la wave 2 cuando salen los jefes ... sonara el nuevo tema al entrar
  ya la presentacion".

Cambios (sólo Rush, Rush_Modo es true):
- Jefes: 6 por mapa, la pareja A + B de cada wave según la tabla aceptada (Jefe_K, índices k de la raza). Puertas
  6..1; JefePres_N (A) y JefePres_NB (B) salen de la tabla; la presentación, la barra y la precarga usan los dos.
- Ola_W hasta 3; tipos de comunes 4, 7 y 10 (3w + 1); vida de los jefes con las tandas 6, 8 y 10 (2w + 4); refuerzos
  y portales con la vida de los tipos 3w - 1 y 3w; cajas de munición ceil(N w / 3).
- Fin de wave 1 y 2: muertos los dos jefes, espera a que no quede ningún enemigo; 4 mejoras (RefP_Jug: 2 de Armas y
  2 técnicas) en una fila de 4 cuadros que baja desde arriba con "Ganaste 4 mejoras", 8 s; luego la wave siguiente.
  Wave 3: al acabar la oleada del motor, las 4 mejoras y después el cuadro de resultados.
- VP: el tramo cambia tras las waves 1 y 2 (una wave por tramo), sin esperar más (Tramo_Ya).
- Fin de mapa: sin golem ni compra. Fundido; cada jugador en "Tus mejoras" (sin Esc ni Salir); con Entendido, la
  pantalla de listos en la escena de la tienda (X 2400): 8 cuadros en 2 filas con el retrato del héroe, nombre arriba
  y Listo/Esperando debajo, "?" en los huecos. 45 s; todos listos: 3 s; a 0, listo automático y 3 s más. Fundido y
  mapa siguiente (Etapa_Empezar ya en negro).
- Indicador de la tienda (localizador y aviso del golem) oculto.
- Diálogo de llegada: héroes ocultos, invulnerables y en pausa (también el controlador); 0,5 s antes del final del
  READY el círculo de MassTeleportCaster y al final aparecen con MassTeleportTarget.
- Música: el segundo tema empieza con la presentación de los jefes de la wave 2 (antes, con los jefes de la wave 3
  al salir a la arena).
Uso: v30c.py ENTRADA_V30B_MOTOR.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src and 'set Pb_Mot[this]=false' in src and 'Jefe_K' not in src
# 66 líneas acaban en \r\r\n (parches antiguos): todo a LF; el \r de más no significa nada en JASS.
src = src.replace('\r\n', '\n').replace('\r', '')


def u8(s):
    # El j guarda los textos en UTF-8 y se lee como latin-1.
    return s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, n=1):
    global src
    viejo, nuevo = u8(viejo), u8(nuevo)
    assert src.count(viejo) == n, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


def antes(ancla, nuevo):
    cambia(ancla, nuevo + ancla)


# ---- Globals ----
cambia('integer Ola_JefesMuertos = 0\n', '''integer Ola_JefesMuertos = 0
// v30c: 3 waves por mapa, 4 mejoras por wave, pantalla de listos y entrada con teletransporte.
integer JefePres_NB = 3
boolean Ola_PremioOn = false
boolean Ola_Esperando = false
integer Ola_Quietos = 0
timer Ola_Reloj = null
boolean array Pj_Oculto
boolean Pj_Circulo = false
boolean Lst_On = false
boolean Lst_Negro = false
integer Lst_Fase = 0
integer Lst_T = 0
timer Lst_Reloj = null
boolean array Lst_Listo
boolean array Lst_Visto
unit array Lst_Marco
unit array Lst_Q
unit array Lst_Ret
texttag array Lst_TN
texttag array Lst_TE
texttag Lst_TT = null
''')

# ---- Ola_W, tabla de jefes y vida ----
cambia('''function Ola_W takes nothing returns integer
    return IMinBJ(5, IMaxBJ(1, (JefePres_Ronda + 1) / 2))
endfunction
''', '''function Ola_W takes nothing returns integer
    // v30c Rush: 3 waves (JefePres_Ronda 1, 3, 5).
    if Rush_Modo then
        return IMinBJ(3, IMaxBJ(1, (JefePres_Ronda + 1) / 2))
    endif
    return IMinBJ(5, IMaxBJ(1, (JefePres_Ronda + 1) / 2))
endfunction

// v30c: jefes de cada wave por raza (tabla aceptada por Leon), 6 cifras: k de A1 B1 A2 B2 A3 B3.
function Jefe_Cod takes integer r returns integer
    if r == 5 then
        return 124689
    elseif r == 6 then
        return 153789
    elseif r == 0 then
        return 124789
    elseif r == 7 then
        return 134679
    elseif r == 1 then
        return 124689
    elseif r == 2 or r == 8 then
        return 124589
    elseif r == 3 then
        return 234589
    elseif r == 4 then
        return 215389
    endif
    return 124689
endfunction

// v30c: k del jefe i (0..5: A y B de la wave i / 2 + 1) de la raza del mapa.
function Jefe_K takes integer i returns integer
    local integer d = 100000
    local integer j = 0
    loop
        exitwhen j >= i
        set d = d / 10
        set j = j + 1
    endloop
    return ModuloInteger(Jefe_Cod(Raza) / d, 10)
endfunction
''')
cambia('''    if Rush_Modo then
        return Ola_W() + 5
    endif
    return Rush_Tanda()
''', '''    // v30c Rush: tandas 6, 8 y 10.
    if Rush_Modo then
        return 2 * Ola_W() + 4
    endif
    return Rush_Tanda()
''')

# ---- Título del HUD: Mapa N - Wave w ----
cambia('set t="Mapa " + I2S(Etapa_Hechas + 1) + " - Wave " + I2S(IMaxBJ(1, IMinBJ(Ronda_Numero, DevWave_NTipos)))',
       'set t="Mapa " + I2S(Etapa_Hechas + 1) + " - Wave " + I2S(IMinBJ(3, IMaxBJ(1, (JefePres_Ronda + 1) / 2)))')

# ---- Cajas de munición: ceil(N w / 3) ----
cambia('set n = IMaxBJ(1, (Esc_RecN[Esc_Elegido] * Ola_W() + 4) / 5)',
       'set n = IMaxBJ(1, (Esc_RecN[Esc_Elegido] * Ola_W() + 2) / 3)')

# ---- Indicador de la tienda oculto ----
cambia('    if Shop_Golem == null or not Ronda_Activa or not HealthBars__Visible then\n',
       '    // v30c Rush: sin localizador del golem.\n'
       '    if Shop_Golem == null or Rush_Modo or not Ronda_Activa or not HealthBars__Visible then\n')
cambia('        elseif DevTienda_Cerca(p) or Ref_Cerca(p) then\n',
       '        elseif not Rush_Modo and ( DevTienda_Cerca(p) or Ref_Cerca(p) ) then\n')

# ---- Presentación y barra: jefe B de la tabla (JefePres_NB) ----
cambia('    return Rush_Modo and JefePres_N < 10\n', '    return Rush_Modo\n')
cambia('HealthBars__Dummy(id + 1, p)', 'HealthBars__Dummy(id + JefePres_NB - JefePres_N, p)')
cambia("JefePres_Dummy('uidb', nombre + 1, 384.", "JefePres_Dummy('uidb', nombre + JefePres_NB - JefePres_N, 384.")
cambia("JefePres_Dummy('uidb', nombre + 1, 960.", "JefePres_Dummy('uidb', nombre + JefePres_NB - JefePres_N, 960.")
cambia('JefePres_Dummy(id + 1, 0, 0., 0., 0., 0.)', 'JefePres_Dummy(id + JefePres_NB - JefePres_N, 0, 0., 0., 0., 0.)')
cambia('JefePres_Escala[JefePres_N + 1]', 'JefePres_Escala[JefePres_NB]', 3)
cambia('JefePres_OX[JefePres_N + 1]', 'JefePres_OX[JefePres_NB]')
cambia('JefePres_OY[JefePres_N + 1]', 'JefePres_OY[JefePres_NB]')
cambia('''    local integer n = IMinBJ(10, IMaxBJ(1, JefePres_Ronda))
    local integer id
    local unit u
    if JefePres_Paso >= 4 or n + JefePres_Paso / 2 > 10 then
        call PauseTimer(JefePres_PreReloj)
        return
    endif
    if ModuloInteger(JefePres_Paso, 2) == 0 then
        set id = 'yp00' + JefePres_Raza * 256 + n - 1 + JefePres_Paso / 2
    else
        set id = 'yk00' + JefePres_Raza * 256 + n - 1 + JefePres_Paso / 2
    endif
''', '''    local integer n = IMinBJ(10, IMaxBJ(1, JefePres_Ronda))
    local integer id
    local unit u
    local integer kk
    if JefePres_Paso >= 4 or n + JefePres_Paso / 2 > 10 then
        call PauseTimer(JefePres_PreReloj)
        return
    endif
    set kk = n - 1 + JefePres_Paso / 2
    // v30c Rush: la pareja de la wave según la tabla (Jefe_K).
    if Rush_Modo then
        set kk = Jefe_K(IMinBJ(5, 2 * Ola_W() - 2 + JefePres_Paso / 2))
    endif
    if ModuloInteger(JefePres_Paso, 2) == 0 then
        set id = 'yp00' + JefePres_Raza * 256 + kk
    else
        set id = 'yk00' + JefePres_Raza * 256 + kk
    endif
''')
cambia('''function JefePres_Empezar takes nothing returns nothing
    set JefePres_N = IMinBJ(10, IMaxBJ(1, JefePres_Ronda))
''', '''function JefePres_Empezar takes nothing returns nothing
    set JefePres_N = IMinBJ(10, IMaxBJ(1, JefePres_Ronda))
    set JefePres_NB = JefePres_N + 1
    // v30c Rush: A y B de la wave según la tabla de la raza; el segundo tema empieza con la presentación de la wave 2.
    if Rush_Modo then
        set JefePres_N = Jefe_K(2 * Ola_W() - 2) + 1
        set JefePres_NB = Jefe_K(2 * Ola_W() - 1) + 1
        if Ola_W() >= 2 and not Rush_TemaB then
            call ExecuteFunc("Ola_TemaB")
        endif
    endif
''')

# ---- Panel del premio: fila de 4 que baja desde arriba, 8 s ----
cambia('''        if Premio_T[p] >= 10. then
            set Premio_On[p] = false
''', '''        if Premio_T[p] >= 8. then
            set Premio_On[p] = false
''')
cambia('''    local real a
    local real cx
    if not Premio_On[p] and not Premio_Vis[p] then
''', '''    local real a
    local real cx
    local real cy
    if not Premio_On[p] and not Premio_Vis[p] then
''')
cambia('''    // v25t: columna a la derecha; dy es el desplazamiento hacia la derecha.
    if Premio_T[p] < 0.5 then
        set a = RMaxBJ(0., 1. - Premio_T[p] / 0.5)
        set dy = 520. * a * a * a
    elseif Premio_T[p] > 9.5 then
        set a = RMinBJ(1., (Premio_T[p] - 9.5) / 0.5)
        set dy = 520. * a * a
    endif
''', '''    // v30c: fila de 4 centrada; dy es el desplazamiento hacia arriba (baja en 0,5 s y sube en los últimos 0,5 de 8).
    if Premio_T[p] < 0.5 then
        set a = RMaxBJ(0., 1. - Premio_T[p] / 0.5)
        set dy = 520. * a * a * a
    elseif Premio_T[p] > 7.5 then
        set a = RMinBJ(1., (Premio_T[p] - 7.5) / 0.5)
        set dy = 520. * a * a
    endif
''')
cambia('''        // v25u: filas cada 168 desde Y 228, icono dentro del marco.
        set cx = 1680. + dy
        call HealthBars__Place(Premio_Bg[s], cam, cx, 228. + 168. * k, 412.)
        if Premio_Ico[s] != null then
            call HealthBars__Place(Premio_Ico[s], cam, cx - 112., 228. + 168. * k, 398.)
        endif
        if Premio_Ico2[s] != null then
            call HealthBars__Place(Premio_Ico2[s], cam, cx + 120., 228. + 168. * k - 34., 370.)
        endif
        if txt then
            // v25t: nombre y descripción a la derecha del icono, alineados a la izquierda.
            call Punt_Pos(Premio_TT[p * 9 + 1 + k], cx - 62., 228. + 168. * k - 30., 0.021)
            call Punt_Pos(Premio_TT[p * 9 + 5 + k], cx - 62., 228. + 168. * k + 8. + 17. * (Premio_Ln[s] - 1), 0.016)
        endif
        set k = k + 1
    endloop
    if txt then
        call Punt_Pos(Premio_TT[p * 9], 1680. + dy - 28. * 0.028 * 235., 128., 0.028)
    endif
''', '''        // v30c: cuadros cada 436 desde X 306, a la altura 330; icono dentro del marco.
        set cx = 306. + 436. * k
        set cy = 330. - dy
        call HealthBars__Place(Premio_Bg[s], cam, cx, cy, 412.)
        if Premio_Ico[s] != null then
            call HealthBars__Place(Premio_Ico[s], cam, cx - 112., cy, 398.)
        endif
        if Premio_Ico2[s] != null then
            call HealthBars__Place(Premio_Ico2[s], cam, cx + 120., cy - 34., 370.)
        endif
        if txt then
            // v25t: nombre y descripción a la derecha del icono, alineados a la izquierda.
            call Punt_Pos(Premio_TT[p * 9 + 1 + k], cx - 62., cy - 30., 0.021)
            call Punt_Pos(Premio_TT[p * 9 + 5 + k], cx - 62., cy + 8. + 17. * (Premio_Ln[s] - 1), 0.016)
        endif
        set k = k + 1
    endloop
    if txt then
        // v30c: el título centrado encima de la fila.
        call Punt_Pos(Premio_TT[p * 9], 960. - StringLength(Premio_Tit) * 0.028 * 235., 330. - dy - 120., 0.028)
    endif
''')

# ---- Música: segundo tema con la presentación de la wave 2 ----
antes('function Vidas_Derrota takes nothing returns nothing\n', '''// v30c Rush: segundo tema al empezar la presentación de los jefes de la wave 2 (JefePres_Empezar, por nombre).
function Ola_TemaB takes nothing returns nothing
    set Rush_TemaB = true
    if Ronda_TemaActual == null or Ronda_TemaN != Ronda_TemaIndice() then
        call Ronda_TemaParar()
        call Ronda_TemaEmpezar()
    endif
endfunction

''')
cambia('''    // v27e Rush: segundo tema con los jefes de la wave 3.
    if Rush_Modo and Ola_W() >= 3 and not Rush_TemaB then
        set Rush_TemaB = true
        if Ronda_TemaActual == null or Ronda_TemaN != Ronda_TemaIndice() then
            call Ronda_TemaParar()
            call Ronda_TemaEmpezar()
        endif
    endif
''', '''    // v30c: el segundo tema ya empezó con la presentación de la wave 2 (JefePres_Empezar, Ola_TemaB).
''')

# ---- Jefes: 6 por mapa y B por la tabla ----
cambia('            set DevWave_NTipos=IMinBJ(n, k0 + 2)\n', '            set DevWave_NTipos=IMinBJ(n, k0 + 4)\n')
cambia('''        set JefePres_Raza=Raza
        set JefePres_Lista=false
        loop
            exitwhen k >= n
''', '''        set JefePres_Raza=Raza
        set JefePres_Lista=false
        // v30c Rush: 6 jefes (A y B de las 3 waves, Jefe_K), puertas 6..1.
        if Rush_Modo then
            set Jefe_Pend=6
            set k=0
            loop
                exitwhen k > 5
                call WaveAddSlotExByPlayer(w , DevJefe_Id(Jefe_K(k)) , 1 , false , 1 , 2 , 2 , 6 - k , true , Player(WAVE_DEFAULT_OWNER_MIN) , DevWave_PerfilJ(Jefe_K(k)) , 0 , 0 , 1.)
                set k=k + 1
            endloop
            return
        endif
        loop
            exitwhen k >= n
''')
cambia('        return 1.25 * RMaxBJ(Vida_Comun(2 * w - 2), Vida_Comun(2 * w - 1))\n',
       '        // v30c: los dos tipos nuevos de la wave (3w - 1 y 3w).\n'
       '        return 1.25 * RMaxBJ(Vida_Comun(3 * w - 1), Vida_Comun(IMinBJ(9, 3 * w)))\n')
cambia('    set b=Rush_Modo and ModuloInteger(IMaxBJ(0, RazaJ_K(GetUnitTypeId(u))), 2) == 1\n',
       '    // v30c: el B de la wave según la tabla (Jefe_K).\n'
       '    set b=Rush_Modo and RazaJ_K(GetUnitTypeId(u)) == Jefe_K(2 * Ola_W() - 1)\n')
cambia('        set m = IMinBJ(Ronda_Numero, 2 * Ola_W())\n',
       '        // v30c: 4, 7 y 10 tipos.\n        set m = IMinBJ(Ronda_Numero, 3 * Ola_W() + 1)\n')

# ---- Fin de wave: todos muertos, 4 mejoras y la siguiente ----
cambia('''function Ola_Siguiente takes nothing returns nothing
    set Ola_JefesMuertos = 0
    if Jefe_Pend <= 2 then
        set Jefe_Pend = 0
        return
    endif
''', '''// v30c Rush: tras las 4 mejoras, la wave siguiente (en VP, el tramo siguiente tras las waves 1 y 2).
function Ola_Seguir takes nothing returns nothing
    set Jefe_Pend = Jefe_Pend - 2
    set JefePres_Ronda = JefePres_Ronda + 2
    set JefePres_Lista = false
    set Jefe_Libre = false
    set Jefe_Espera = false
    call Recarga_Ronda()
    call ExecuteFunc("JefePres_Precargar")
    if Esc_Elegido == 3 and ( ( Tramo == 0 and JefePres_Ronda >= 3 ) or ( Tramo == 1 and JefePres_Ronda >= 5 ) ) then
        set Jefe_Espera = true
        set Tramo_Cogida = false
        call ExecuteFunc("Tramo_Ya")
    else
        call Fase_Siguiente()
    endif
endfunction

function Ola_PremioFin takes nothing returns nothing
    call DestroyTimer(GetExpiredTimer())
    set Ola_PremioOn = false
    if Ola_Esperando then
        set Ola_Esperando = false
        call Ola_Seguir()
    endif
endfunction

// v30c: 4 mejoras a cada jugador (2 de Armas y 2 técnicas, como el Refuerzo: RefP_Jug) en el panel del premio, 8 s.
function Ola_Premiar takes nothing returns nothing
    local integer p = 0
    loop
        exitwhen p > 11
        if Game_On[p] then
            set Premio_P = p
            call ExecuteFunc("RefP_Jug")
        endif
        set p = p + 1
    endloop
    set Premio_Tit = "Ganaste 4 mejoras"
    set Ola_PremioOn = true
    call TimerStart(CreateTimer(), 8.1, false, function Ola_PremioFin)
endfunction

// v30c: cada 0,5 s, sin enemigos en el mapa ni por salir salvo jefes (1 s seguido), o 12 s sin nadie en el mapa.
function Ola_Tic takes nothing returns nothing
    local integer w = Ronda_Wave
    local integer i = 0
    local integer s
    local boolean vacia = true
    if w == 0 or not s__Wave_isOperational(w) then
        call PauseTimer(Ola_Reloj)
        return
    endif
    if s__Wave_activeOnMap[w] > 0 then
        set Ola_Quietos = 0
        return
    endif
    loop
        exitwhen i >= s__Wave_slotCount[w]
        set s = s___Wave_slots[s__Wave_slots[w] + i]
        if s != 0 and not s__WaveSlot_isBoss[s] and ( s__WaveSlot_remaining[s] > 0 or s__WaveSlot_active[s] > 0 ) then
            set vacia = false
        endif
        set i = i + 1
    endloop
    set Ola_Quietos = Ola_Quietos + 1
    if ( vacia and Ola_Quietos >= 2 ) or Ola_Quietos >= 24 then
        call PauseTimer(Ola_Reloj)
        call Ola_Premiar()
    endif
endfunction

function Ola_Siguiente takes nothing returns nothing
    set Ola_JefesMuertos = 0
    if Jefe_Pend <= 2 then
        set Jefe_Pend = 0
        return
    endif
    // v30c Rush: la wave acaba sin enemigos; mientras, los jefes siguientes no salen (Jefe_Espera).
    if Rush_Modo then
        set Jefe_Espera = true
        set Ola_Esperando = true
        set Ola_Quietos = 0
        if Ola_Reloj == null then
            set Ola_Reloj = CreateTimer()
        endif
        call TimerStart(Ola_Reloj, 0.5, true, function Ola_Tic)
        return
    endif
''')

# ---- VP: cambio de tramo sin esperar ----
antes('// Desde Bolsa_Tick (por nombre): aviso y espera.\nfunction Tramo_Esperar', '''// v30c: con la wave ya limpia (Ola_Seguir, por nombre), el cambio de tramo sin esperar.
function Tramo_Ya takes nothing returns nothing
    call Pres_Black(0, 255, 0.35)
    call TimerStart(CreateTimer(), 0.45, false, function Tramo_Mover)
endfunction

''')

# ---- Wave 3: mejoras antes de los resultados ----
cambia('''function Punt_Esperar takes nothing returns nothing
    set Punt_Espera = Punt_Espera + 0.5
''', '''function Punt_Esperar takes nothing returns nothing
    // v30c: primero las 4 mejoras de la última wave (Ola_Premiar).
    if Ola_PremioOn then
        return
    endif
    set Punt_Espera = Punt_Espera + 0.5
''')
cambia('''        call Ronda_TemaParar()
        set Punt_Espera = 0.
''', '''        call Ronda_TemaParar()
        // v30c: 4 mejoras de la wave 3 antes del cuadro de resultados.
        if Rush_Modo then
            call Ola_Premiar()
        endif
        set Punt_Espera = 0.
''')

# ---- Fin de mapa: Tus mejoras y pantalla de listos ----
cambia('''        call ExecuteFunc("Dlg_Epilogo")
        return
    endif
    set Ronda_Resta = Ronda_DESCANSO
''', '''        call ExecuteFunc("Dlg_Epilogo")
        return
    endif
    // v30c Rush: sin compra ni golem: "Tus mejoras" y la pantalla de listos (Lst_Empezar).
    if Rush_Modo then
        call ExecuteFunc("Lst_Empezar")
        return
    endif
    set Ronda_Resta = Ronda_DESCANSO
''')
cambia('''function Etapa_Empezar takes nothing returns nothing
    call Pres_Black(0, 255, 1.0)
''', '''function Etapa_Empezar takes nothing returns nothing
    // v30c: desde la pantalla de listos ya está en negro.
    if Lst_Negro then
        set Lst_Negro = false
        call Pres_Black(255, 255, 0.1)
    else
        call Pres_Black(0, 255, 1.0)
    endif
''')

# ---- Héroes ocultos en el diálogo y entrada con teletransporte ----
antes('function Ronda_Lanzar takes nothing returns nothing\n', '''// v30c: héroes ocultos, invulnerables y en pausa (también el controlador) durante el diálogo de llegada.
function Pj_Ocultar takes nothing returns nothing
    local integer p = 0
    loop
        exitwhen p > 11
        if Game_On[p] and Game_Hero[p] != null and GetUnitTypeId(Game_Hero[p]) != 0 and not Pj_Oculto[p] then
            set Pj_Oculto[p] = true
            if Game_Pair[p] != 0 then
                call s__RapidPair_finish(Game_Pair[p], false)
                set s__GroundMotion_hasGoal[s__RapidPair_motion[Game_Pair[p]]] = false
            endif
            call IssueImmediateOrder(Game_Hero[p], "stop")
            call SetUnitInvulnerable(Game_Hero[p], true)
            call PauseUnit(Game_Hero[p], true)
            call ShowUnit(Game_Hero[p], false)
            if Game_Ctrl[p] != null then
                call PauseUnit(Game_Ctrl[p], true)
            endif
        endif
        set p = p + 1
    endloop
endfunction

// v30c: entrada como la de los enemigos (WaveSpawnFx 1): círculo en el suelo 0,5 s antes y aparición.
function Pj_Circulos takes nothing returns nothing
    local integer p = 0
    loop
        exitwhen p > 11
        if Pj_Oculto[p] then
            call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Human\\\\MassTeleport\\\\MassTeleportCaster.mdl", GetUnitX(Game_Hero[p]), GetUnitY(Game_Hero[p])))
        endif
        set p = p + 1
    endloop
endfunction

function Pj_Aparecer takes nothing returns nothing
    local integer p = 0
    loop
        exitwhen p > 11
        if Pj_Oculto[p] then
            set Pj_Oculto[p] = false
            call ShowUnit(Game_Hero[p], true)
            call PauseUnit(Game_Hero[p], false)
            if Game_Ctrl[p] != null then
                call PauseUnit(Game_Ctrl[p], false)
            endif
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\\\Spells\\\\Human\\\\MassTeleport\\\\MassTeleportTarget.mdl", Game_Hero[p], "origin"))
            if GetLocalPlayer() == Player(p) then
                call ClearSelection()
                call SelectUnit(Game_Ctrl[p], true)
            endif
        endif
        set p = p + 1
    endloop
endfunction

''')
cambia('''function Ronda_Lanzar takes nothing returns nothing
    local integer o
    local integer p = 0
''', '''function Ronda_Lanzar takes nothing returns nothing
    local integer o
    local integer p = 0
    // v30c: por si el READY no llegó a sacarlos.
    call Pj_Aparecer()
''')
cambia('''    if Ready_T >= 3.75 then
        call PauseTimer(Ready_Reloj)
        call Ready_Quitar()
''', '''    // v30c: los héroes entran con el teletransporte de los enemigos.
    if Ready_T >= 3.25 and not Pj_Circulo then
        set Pj_Circulo = true
        call Pj_Circulos()
    endif
    if Ready_T >= 3.75 then
        call PauseTimer(Ready_Reloj)
        call Ready_Quitar()
        call Pj_Aparecer()
''')
cambia('''    set Ready_T = 0.
    set Ready_Sono = false
''', '''    set Ready_T = 0.
    set Ready_Sono = false
    set Pj_Circulo = false
''')
cambia('''function ConversationUI___Montar takes nothing returns nothing
    local integer i= 0
    local integer eye
''', '''function ConversationUI___Montar takes nothing returns nothing
    local integer i= 0
    local integer eye
    // v30c: en el diálogo de llegada, héroes ocultos y quietos hasta el READY.
    if not Dlg_Epi then
        call Pj_Ocultar()
    endif
''')
cambia('''    if ConversationUI___Active then
        return
    endif
    if Shop_Open[p] then
        call Shop_Volver(p)
''', '''    if ConversationUI___Active or Pj_Oculto[p] then
        return
    endif
    if Shop_Open[p] then
        call Shop_Volver(p)
''')

# ---- Tienda: sin Esc, sin otros botones y Entendido a la pantalla de listos ----
cambia('''function Shop_Volver takes integer p returns nothing
    if Cua_MuestraOn then
        return
    endif
''', '''function Shop_Volver takes integer p returns nothing
    if Cua_MuestraOn then
        return
    endif
    // v30c: entre mapas no se sale de la tienda.
    if Lst_On then
        call UI_Error(p)
        return
    endif
''')
cambia('''        if k == 51 then
            call Info_Siguiente(p)
        endif
        return
    endif
''', '''        if k == 51 then
            call Info_Siguiente(p)
        endif
        return
    endif
    // v30c: en la pantalla de listos no hay botones.
    if Lst_On then
        return
    endif
''')

LST = r'''// v30c Rush: fin de mapa. "Tus mejoras" en la tienda (sin compra ni Esc) y, con Entendido, la pantalla de listos en
// la escena de la tienda (X 2400): 8 cuadros (2 filas de 4) con el retrato del héroe de cada jugador, el nombre arriba
// y Listo/Esperando debajo; los huecos, "?". 45 s; todos listos: 3 s; a 0, todos listos y 3 s más; luego el mapa.
function Lst_PX takes integer i returns real
    return 465. + 330. * ModuloInteger(i, 4)
endfunction

function Lst_PY takes integer i returns real
    return 330. + 420. * (i / 4)
endfunction

function Lst_Hay takes integer p returns boolean
    return p < 8 and Game_On[p] and Game_Hero[p] != null and GetPlayerSlotState(Player(p)) == PLAYER_SLOT_STATE_PLAYING and GetPlayerController(Player(p)) == MAP_CONTROL_USER
endfunction

function Lst_Todos takes nothing returns boolean
    local integer p = 0
    loop
        exitwhen p > 7
        if Lst_Hay(p) and not Lst_Listo[p] then
            return false
        endif
        set p = p + 1
    endloop
    return true
endfunction

// Celda del héroe de p (Pj_Celda; si no, la elegida en la intro).
function Lst_Celda takes integer p returns integer
    local integer r = Pj_Fila(GetUnitTypeId(Game_Hero[p]))
    if r >= 0 then
        return Pj_Celda[r]
    endif
    return IMaxBJ(0, IMinBJ(8, Hero_Choice[p]))
endfunction

// Retrato de la celda (los de la selección: 'dta0', 'dca0' y Ret_Crear).
function Lst_RetId takes integer c returns integer
    if c == 1 then
        return 'dca0'
    elseif c == 2 then
        return 'dpi2'
    elseif c == 3 then
        return 'dpf3'
    elseif c == 4 then
        return 'dpv4'
    elseif c == 5 then
        return 'dps5'
    elseif c == 6 then
        return 'dpl6'
    elseif c == 7 then
        return 'dpy7'
    elseif c == 8 then
        return 'dpk8'
    endif
    return 'dta0'
endfunction

// Piezas en código sincronizado, ocultas (alfa 0, retratos a escala 0); cada cliente las enseña al ver la pantalla.
function Lst_Piezas takes nothing returns nothing
    local integer i = 0
    local integer c
    local real d
    local real x
    local real y
    loop
        exitwhen i > 7
        set Lst_Marco[i] = Cua_Pic(Lst_PX(i), Lst_PY(i), 280., 280., 401., 'DT2P')
        if Lst_Hay(i) then
            set c = Lst_Celda(i)
            set d = Ret_Prof(c)
            set x = Title_WX(Shop_PY(Lst_PY(i)), d)
            set y = Title_WY(Lst_PX(i), d)
            set Lst_Ret[i] = CreateUnit(CAMERA_DUMMY_PLAYER, Lst_RetId(c), x, y, 0)
            call SetUnitX(Lst_Ret[i], x)
            call SetUnitY(Lst_Ret[i], y)
            call UnitAddAbility(Lst_Ret[i], s__Interface_DESTROYER_FORM_ID)
            call UnitRemoveAbility(Lst_Ret[i], s__Interface_DESTROYER_FORM_ID)
            call UnitAddAbility(Lst_Ret[i], s__Interface_LOCUST_ID)
            call UnitRemoveAbility(Lst_Ret[i], s__Interface_LOCUST_ID)
            call SetUnitFlyHeight(Lst_Ret[i], Shop_OJO - d - UserInterface_GetTerrainZ(x, y), 0)
            if c == 0 then
                call SetUnitAnimationByIndex(Lst_Ret[i], DIALOGUE_RIGHT_IDLE)
            else
                call SetUnitAnimationByIndex(Lst_Ret[i], 0)
            endif
            call SetUnitScale(Lst_Ret[i], 0., 0., 0.)
        else
            set Lst_Q[i] = Cua_Pic(Lst_PX(i), Lst_PY(i), 280., 280., 402., 'DT2O')
        endif
        set i = i + 1
    endloop
endfunction

function Lst_Texto takes texttag t, string s, real px, real py, real size returns nothing
    call SetTextTagText(t, s, size)
    call Shop_At(t, px, py, size, StringLength(s) * size * 470.)
endfunction

function Lst_Color takes texttag t, integer p returns nothing
    if p == 0 then
        call SetTextTagColor(t, 255, 60, 60, 255)
    elseif p == 1 then
        call SetTextTagColor(t, 70, 130, 255, 255)
    elseif p == 2 then
        call SetTextTagColor(t, 28, 230, 185, 255)
    elseif p == 3 then
        call SetTextTagColor(t, 170, 90, 255, 255)
    elseif p == 4 then
        call SetTextTagColor(t, 255, 252, 1, 255)
    elseif p == 5 then
        call SetTextTagColor(t, 254, 138, 14, 255)
    elseif p == 6 then
        call SetTextTagColor(t, 32, 210, 0, 255)
    else
        call SetTextTagColor(t, 229, 91, 176, 255)
    endif
endfunction

// Textos de la pantalla; sólo existen en el cliente que la ve (Lst_Ver), así que aquí todo es visual.
function Lst_Pintar takes nothing returns nothing
    local integer i = 0
    local string s = "Siguiente mapa en " + I2S(IMaxBJ(0, Lst_T))
    if Lst_TT == null then
        return
    endif
    if Lst_Fase == 1 then
        set s = "¡Todos listos! Siguiente mapa en " + I2S(IMaxBJ(0, Lst_T))
    endif
    call Lst_Texto(Lst_TT, s, 960., 70., 0.030)
    call SetTextTagColor(Lst_TT, 255, 204, 0, 255)
    loop
        exitwhen i > 7
        if Lst_Hay(i) then
            call Lst_Texto(Lst_TN[i], GetPlayerName(Player(i)), Lst_PX(i), Lst_PY(i) - 185., 0.024)
            call Lst_Color(Lst_TN[i], i)
            if Lst_Listo[i] then
                call Lst_Texto(Lst_TE[i], "Listo", Lst_PX(i), Lst_PY(i) + 165., 0.024)
                call SetTextTagColor(Lst_TE[i], 90, 230, 110, 255)
            else
                call Lst_Texto(Lst_TE[i], "Esperando...", Lst_PX(i), Lst_PY(i) + 165., 0.022)
                call SetTextTagColor(Lst_TE[i], 190, 190, 200, 255)
            endif
        else
            call SetTextTagText(Lst_TN[i], "", 0.02)
            call SetTextTagText(Lst_TE[i], "", 0.02)
        endif
        set i = i + 1
    endloop
endfunction

// Sólo en el cliente de p: piezas a la vista y textos (17, creados aquí y quitados al cerrar, como Cua_Textos).
function Lst_Ver takes integer p, boolean on returns nothing
    local integer i = 0
    local integer a = 0
    local real s
    if GetLocalPlayer() != Player(p) then
        return
    endif
    if on then
        set a = 255
    endif
    loop
        exitwhen i > 7
        if Lst_Marco[i] != null then
            call SetUnitVertexColor(Lst_Marco[i], 255, 255, 255, a)
        endif
        if Lst_Q[i] != null then
            call SetUnitVertexColor(Lst_Q[i], 255, 255, 255, a)
        endif
        if Lst_Ret[i] != null then
            set s = 0.
            if on then
                // Retrato de 240 px de alto (como Ret_Pon: 21,4 de alto a escala 1, misma medida a cualquier distancia).
                set s = 240. * (0.302 / 387.73819261) * Ret_Prof(Lst_Celda(i)) / 21.4
            endif
            call SetUnitScale(Lst_Ret[i], s, s, s)
        endif
        if on and Lst_TN[i] == null then
            set Lst_TN[i] = Cua_Tag()
            set Lst_TE[i] = Cua_Tag()
        elseif not on and Lst_TN[i] != null then
            call DestroyTextTag(Lst_TN[i])
            call DestroyTextTag(Lst_TE[i])
            set Lst_TN[i] = null
            set Lst_TE[i] = null
        endif
        set i = i + 1
    endloop
    if on and Lst_TT == null then
        set Lst_TT = Cua_Tag()
    elseif not on and Lst_TT != null then
        call DestroyTextTag(Lst_TT)
        set Lst_TT = null
    endif
endfunction

// p listo: fuera "Tus mejoras" y a la pantalla de listos (clic en Entendido o listo automático).
function Lst_Entrar takes integer p, boolean clic returns nothing
    if Lst_Visto[p] then
        return
    endif
    if clic then
        call UI_Click(p)
    endif
    set Lst_Listo[p] = true
    set Lst_Visto[p] = true
    set Info_Visto[p] = true
    set Cua_Modo[p] = 0
    call Info_Ocultar(p)
    if Cua_Open[p] then
        set Cua_Open[p] = false
        call Cua_Mostrar(p, false)
    endif
    call Shop_Camara(p)
    call Fondo_Ver(p, 1, 2400., true)
    call Lst_Ver(p, true)
    if Lst_Fase == 0 and Lst_Todos() then
        set Lst_Fase = 1
        set Lst_T = IMinBJ(Lst_T, 3)
        set Ronda_Resta = Lst_T
    endif
    call Lst_Pintar()
endfunction

function Lst_Cerrar takes nothing returns nothing
    local integer i = 0
    set Lst_On = false
    loop
        exitwhen i > 11
        if Lst_Visto[i] then
            call Fondo_Ver(i, 1, 2400., false)
            call Lst_Ver(i, false)
        endif
        set Lst_Visto[i] = false
        set Lst_Listo[i] = false
        set i = i + 1
    endloop
    set i = 0
    loop
        exitwhen i > 7
        if Lst_Marco[i] != null then
            call RemoveUnit(Lst_Marco[i])
            set Lst_Marco[i] = null
        endif
        if Lst_Q[i] != null then
            call RemoveUnit(Lst_Q[i])
            set Lst_Q[i] = null
        endif
        if Lst_Ret[i] != null then
            call RemoveUnit(Lst_Ret[i])
            set Lst_Ret[i] = null
        endif
        set i = i + 1
    endloop
endfunction

// En negro: fuera la pantalla y las tiendas; Cua_MuestraFin cierra el descanso y lleva al mapa siguiente
// (Ronda_Siguiente → Etapa_Empezar, que sigue en negro por Lst_Negro).
function Lst_Salir takes nothing returns nothing
    call DestroyTimer(GetExpiredTimer())
    call Lst_Cerrar()
    set Lst_Negro = true
    call Shop_CerrarTodos()
    call Cua_MuestraFin()
endfunction

function Lst_Tic takes nothing returns nothing
    local integer p = 0
    set Lst_T = Lst_T - 1
    if Lst_Fase == 0 and Lst_Todos() then
        set Lst_Fase = 1
        set Lst_T = IMinBJ(Lst_T, 3)
    endif
    if Lst_T <= 0 then
        if Lst_Fase == 0 then
            // A 0: listo automático para quien falte y 3 s más con el cuadro de jugadores.
            set Lst_Fase = 1
            set Lst_T = 3
            loop
                exitwhen p > 11
                if Lst_Hay(p) and not Lst_Visto[p] then
                    call Lst_Entrar(p, false)
                endif
                set p = p + 1
            endloop
        else
            call PauseTimer(Lst_Reloj)
            set Ronda_Resta = 0
            call Pres_Black(0, 255, 1.0)
            call TimerStart(CreateTimer(), 1.1, false, function Lst_Salir)
            return
        endif
    elseif Lst_T <= 5 then
        call Ronda_Tic()
    endif
    set Ronda_Resta = Lst_T
    call Lst_Pintar()
endfunction

// En negro: cada jugador en la tienda, directo a "Tus mejoras"; fundido de entrada y 45 s.
function Lst_Abrir takes nothing returns nothing
    local integer p = 0
    call DestroyTimer(GetExpiredTimer())
    call Lst_Piezas()
    set Lst_Fase = 0
    set Lst_T = 45
    set Ronda_Resta = 45
    loop
        exitwhen p > 11
        set Lst_Listo[p] = false
        set Lst_Visto[p] = false
        if Lst_Hay(p) then
            if Game_Pair[p] != 0 then
                call s__RapidPair_finish(Game_Pair[p], false)
            endif
            call IssueImmediateOrder(Game_Hero[p], "stop")
            set Arm_Fin[p] = 0.
            if not Shop_Open[p] then
                set Shop_Open[p] = true
                set Shop_Abiertos = Shop_Abiertos + 1
            endif
            if GetLocalPlayer() == Player(p) then
                call ResetToGameCamera(0)
                call SetCameraBoundsToRect(bj_mapInitialCameraBounds)
            endif
            set Cua_Open[p] = true
            set Info_Visto[p] = false
            call Info_Ir(p)
            call Shop_Camara(p)
            if GetLocalPlayer() == Player(p) then
                call ClearSelection()
            endif
            call Cua_Mostrar(p, true)
        endif
        set p = p + 1
    endloop
    call Pres_Black(255, 0, 0.6)
    if Lst_Reloj == null then
        set Lst_Reloj = CreateTimer()
    endif
    call TimerStart(Lst_Reloj, 1., true, function Lst_Tic)
endfunction

// Desde Ronda_DescansoEmpezar (por nombre), al cerrarse el cuadro de resultados del mapa.
function Lst_Empezar takes nothing returns nothing
    set Lst_On = true
    call Pres_Black(0, 255, 0.6)
    call TimerStart(CreateTimer(), 0.7, false, function Lst_Abrir)
endfunction

'''
antes('// v25g Rush: Entendido: la pantalla siguiente; tras la del jugador, la tienda (pantalla de inicio).\n', LST)
cambia('''function Info_Siguiente takes integer p returns nothing
    local integer i = 0
''', '''function Info_Siguiente takes integer p returns nothing
    local integer i = 0
    // v30c: entre mapas, Entendido lleva a la pantalla de listos.
    if Lst_On then
        call Lst_Entrar(p, true)
        return
    endif
''')

Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v30c listo')
