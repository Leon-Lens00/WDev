#!/usr/bin/env python3
"""v25d (26/11/2026), sobre el j de v25c: recargas más cortas, premio al matar un jefe y refuerzos lanzados.

Pedido de Leon del 26/11:
- Recargas de las habilidades de personaje (Q W E R X T A S) al 65 %; la R al 50 %. Aquí, los textos del libro V
  (Hab_L "Recarga N s"); los puentes en objetos_v25d.py. Power Up de Trunks decía 30 s pero su puente tiene 10: el
  texto pasa al valor real (6,5 s).
- Al morir un jefe, cada jugador gana 4 mejoras al azar (2 de Armas y 2 de técnicas), aplicadas sin elegir. Un panel
  sube desde abajo con "¡Jefe derrotado! Recompensas", y por carta su icono, nombre (color del tier) y descripción;
  dura 10 s y baja. Si está el cuadro de resultados, espera a que se vaya.
  Armas: una mano de ArmC_Cartas sin malditas (la mano guardada se restaura); técnicas como Tec_Cartas; si faltan,
  Filo/Afilado (Car_Filo).
- Los refuerzos de las llamadas salen del jefe y se lanzan a un ángulo al azar, 550-950 de distancia (con línea
  libre: DevWave_Abierto), en 0,6 s frenando (1 - (1 - a)^3).
Uso: v25d.py ENTRADA.j SALIDA.j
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


def tramo_cambia(ini, fin, nuevo):
    """Sustituye desde ini (incluido) hasta fin (excluido)."""
    global src
    ini, fin = U(ini), U(fin)
    assert src.count(ini) == 1, ini[:80]
    i = src.index(ini)
    j = src.index(fin, i)
    src = src[:i] + U(nuevo) + src[j:]




# --- Globales ---
cambia('integer DevWave_RepJ = - 1\n', '''integer DevWave_RepJ = - 1
// v25d: refuerzo del jefe por reserva y su destino; lanzamientos en curso; premio del jefe por jugador.
boolean array DevWave_PsJefe
real array DevWave_PsLx
real array DevWave_PsLy
real DevWave_LzX = 0.
real DevWave_LzY = 0.
unit array Lanz_U
real array Lanz_X0
real array Lanz_Y0
real array Lanz_X1
real array Lanz_Y1
real array Lanz_T
integer Lanz_N = 0
timer Lanz_Reloj = null
boolean array Premio_On
boolean array Premio_Ok
boolean array Premio_Vis
real array Premio_T
integer array Premio_Ver
integer array Premio_Visto
integer array Premio_X
integer array Premio_Ln
integer array Premio_R
integer array Premio_G
integer array Premio_B
string array Premio_Nom
string array Premio_Des
unit array Premio_Bg
unit array Premio_Ico
integer array Premio_TT
integer Premio_JefeN = 0
integer Premio_P = 0
''')

# --- Recargas en el libro V ---
nom = {int(a): b for a, b in re.findall(r'set Hab_Nom\[(\d+)\] = "([^"]*)"', src)}


def _cd(m):
    i = int(m.group(2))
    x = i // 8
    assert i % 8 == 7, i
    tecla = re.search(r'\|cffffcc00(.)\|r', nom[x]).group(1)
    v = 10 if x == 56 else int(m.group(3))
    v = v * (0.5 if tecla == 'R' else 0.65)
    t = ('%.2f' % v).rstrip('0').rstrip('.').replace('.', ',')
    _cd.n += 1
    return m.group(1) + t + m.group(4)


_cd.n = 0
src = re.sub(r'(set Hab_L\[(\d+)\] = "[^"]*Recarga )(\d+)( s)', _cd, src)
assert _cd.n == 50, _cd.n

# --- Lanzamiento de los refuerzos ---
cambia('    function PendingSpawn_execute takes nothing returns nothing\n', '''    // v25d: lanzamientos de refuerzos del jefe: 0,6 s frenando, cada 0,02 s; la unidad va pausada.
    function Lanz_Paso takes nothing returns nothing
        local integer i= 0
        local unit u
        local real a
        local real f
        loop
            exitwhen i >= Lanz_N
            set u=Lanz_U[i]
            set Lanz_T[i]=Lanz_T[i] + 0.02
            set a=RMinBJ(1., Lanz_T[i] / 0.6)
            if u == null or GetUnitTypeId(u) == 0 or GetWidgetLife(u) <= 0.405 then
                set a=1.
            else
                set f=1. - ( 1. - a ) * ( 1. - a ) * ( 1. - a )
                call SetUnitX(u, Lanz_X0[i] + ( Lanz_X1[i] - Lanz_X0[i] ) * f)
                call SetUnitY(u, Lanz_Y0[i] + ( Lanz_Y1[i] - Lanz_Y0[i] ) * f)
            endif
            if a >= 1. then
                if u != null and GetUnitTypeId(u) != 0 then
                    call PauseUnit(u, false)
                endif
                set Lanz_N=Lanz_N - 1
                set Lanz_U[i]=Lanz_U[Lanz_N]
                set Lanz_X0[i]=Lanz_X0[Lanz_N]
                set Lanz_Y0[i]=Lanz_Y0[Lanz_N]
                set Lanz_X1[i]=Lanz_X1[Lanz_N]
                set Lanz_Y1[i]=Lanz_Y1[Lanz_N]
                set Lanz_T[i]=Lanz_T[Lanz_N]
                set Lanz_U[Lanz_N]=null
            else
                set i=i + 1
            endif
        endloop
        if Lanz_N == 0 then
            call PauseTimer(Lanz_Reloj)
        endif
        set u=null
    endfunction

    function Lanz_Empezar takes unit u,real x,real y returns nothing
        local real x0
        local real y0
        if u == null or GetUnitTypeId(u) == 0 or Lanz_N >= 300 then
            return
        endif
        set x0=GetUnitX(u)
        set y0=GetUnitY(u)
        if ( x - x0 ) * ( x - x0 ) + ( y - y0 ) * ( y - y0 ) < 2500. then
            return
        endif
        set Lanz_U[Lanz_N]=u
        set Lanz_X0[Lanz_N]=x0
        set Lanz_Y0[Lanz_N]=y0
        set Lanz_X1[Lanz_N]=x
        set Lanz_Y1[Lanz_N]=y
        set Lanz_T[Lanz_N]=0.
        set Lanz_N=Lanz_N + 1
        call PauseUnit(u, true)
        call SetUnitFacing(u, bj_RADTODEG * Atan2(y - y0, x - x0))
        if Lanz_Reloj == null then
            set Lanz_Reloj=CreateTimer()
        endif
        if Lanz_N == 1 then
            call TimerStart(Lanz_Reloj, 0.02, true, function Lanz_Paso)
        endif
    endfunction

    function PendingSpawn_execute takes nothing returns nothing
''')
cambia('''            call sc__Wave_registerWaveUnit(s__PendingSpawn_wave[ps],u , s__PendingSpawn_slot[ps] , s__WaveSlot_isBoss[s__PendingSpawn_slot[ps]] , false)
''', '''            call sc__Wave_registerWaveUnit(s__PendingSpawn_wave[ps],u , s__PendingSpawn_slot[ps] , s__WaveSlot_isBoss[s__PendingSpawn_slot[ps]] , false)
            // v25d: refuerzo del jefe: se lanza a su destino.
            if DevWave_PsJefe[ps] then
                set DevWave_PsJefe[ps]=false
                call Lanz_Empezar(u , DevWave_PsLx[ps] , DevWave_PsLy[ps])
            endif
''')
cambia('    function s__Wave_start takes integer this returns nothing\n', '''    // v25d: destino del lanzamiento desde el jefe (bx, by): ángulo al azar, 550-950 con línea libre; 8 intentos,
    // cada uno un 8 % más corto. Sin ninguno, se queda donde sale.
    function DevWave_Destino takes real bx,real by returns nothing
        local integer i= 0
        local real a
        local real d
        set DevWave_LzX=bx
        set DevWave_LzY=by
        loop
            exitwhen i >= 8
            set a=GetRandomReal(0., 6.283185)
            set d=GetRandomReal(550., 950.) * ( 1. - 0.08 * i )
            if DevWave_Abierto(bx , by , bx + d * Cos(a) , by + d * Sin(a)) then
                set DevWave_LzX=bx + d * Cos(a)
                set DevWave_LzY=by + d * Sin(a)
                return
            endif
            set i=i + 1
        endloop
    endfunction

    function s__Wave_start takes integer this returns nothing
''')
cambia('''            set DevWave_PsJug[ps]=DevWave_RepJ
''', '''            set DevWave_PsJug[ps]=DevWave_RepJ
            set DevWave_PsJefe[ps]=DevWave_DesdeJefe
            if DevWave_DesdeJefe then
                call DevWave_Destino(s__Wave_spawnX[this] , s__Wave_spawnY[this])
                set DevWave_PsLx[ps]=DevWave_LzX
                set DevWave_PsLy[ps]=DevWave_LzY
            endif
''')

# --- Premio del jefe: panel ---
cambia('function HealthBarsUpdate takes nothing returns nothing\n', '''// v25d: panel del premio del jefe: sube desde abajo en 0,5 s (frenando), 10 s en total y baja en 0,5 s
// (acelerando). 4 cajas con icono, nombre y descripción, y el título; 9 textos locales sólo mientras se ve.
// Espera mientras está el cuadro de resultados (Punt_T).
function Premio_Hud takes integer p, integer cam returns nothing
    local boolean shown
    local boolean txt
    local integer k = 0
    local integer s
    local integer a8 = 0
    local real dy = 0.
    local real a
    local real cx
    if not Premio_On[p] and not Premio_Vis[p] then
        return
    endif
    if not Premio_Ok[p] then
        if GetLocalPlayer() == Player(p) then
            set a8 = 255
        endif
        loop
            exitwhen k > 3
            set Premio_Bg[p * 4 + k] = Punt_Pieza(p, 250. * 412. / 400., 260. * 412. / 400., 'DS1V')
            call SetUnitVertexColor(Premio_Bg[p * 4 + k], 255, 255, 255, a8)
            set k = k + 1
        endloop
        set k = 0
        loop
            exitwhen k > 8
            set Premio_TT[p * 9 + k] = s__UIText_createEx(Player(p), 0., 0., 1.)
            call Racha_TTQuitar(Premio_TT[p * 9 + k])
            set k = k + 1
        endloop
        set Premio_Vis[p] = false
        set Premio_Ok[p] = true
    endif
    if Premio_On[p] and Punt_T < 0. then
        set Premio_T[p] = Premio_T[p] + 0.01
        if Premio_T[p] >= 10. then
            set Premio_On[p] = false
        endif
    endif
    set shown = Premio_On[p] and Punt_T < 0. and HealthBars__Visible and Game_On[p] and not Shop_Open[p] and not Cua_Open[p]
    if shown != Premio_Vis[p] then
        set Premio_Vis[p] = shown
        set k = 0
        loop
            exitwhen k > 8
            if shown then
                call Racha_TTCrear(p, Premio_TT[p * 9 + k])
            else
                call s__UIText_show(Premio_TT[p * 9 + k], false, cam)
                call Racha_TTQuitar(Premio_TT[p * 9 + k])
            endif
            set k = k + 1
        endloop
        set Premio_Visto[p] = -1
    endif
    set k = 0
    loop
        exitwhen k > 3
        call Hud_Ver(Premio_Bg[p * 4 + k], shown)
        call Hud_Ver(Premio_Ico[p * 4 + k], shown)
        set k = k + 1
    endloop
    if not shown then
        return
    endif
    if Premio_Visto[p] != Premio_Ver[p] then
        set Premio_Visto[p] = Premio_Ver[p]
        call JefeTx_Texto(Premio_TT[p * 9], s__UIText_text[Premio_TT[p * 9]], "¡Jefe derrotado! Recompensas", 0.028)
        call JefeTx_Color(Premio_TT[p * 9], s__UIText_text[Premio_TT[p * 9]], 255, 204, 0)
        set k = 0
        loop
            exitwhen k > 3
            set s = p * 4 + k
            call JefeTx_Texto(Premio_TT[p * 9 + 1 + k], s__UIText_text[Premio_TT[p * 9 + 1 + k]], Premio_Nom[s], 0.016)
            call JefeTx_Color(Premio_TT[p * 9 + 1 + k], s__UIText_text[Premio_TT[p * 9 + 1 + k]], Premio_R[s], Premio_G[s], Premio_B[s])
            call JefeTx_Texto(Premio_TT[p * 9 + 5 + k], s__UIText_text[Premio_TT[p * 9 + 5 + k]], Premio_Des[s], 0.0125)
            call JefeTx_Color(Premio_TT[p * 9 + 5 + k], s__UIText_text[Premio_TT[p * 9 + 5 + k]], 240, 236, 230)
            set k = k + 1
        endloop
    endif
    if Premio_T[p] < 0.5 then
        set a = RMaxBJ(0., 1. - Premio_T[p] / 0.5)
        set dy = 700. * a * a * a
    elseif Premio_T[p] > 9.5 then
        set a = RMinBJ(1., (Premio_T[p] - 9.5) / 0.5)
        set dy = 700. * a * a
    endif
    set txt = dy < 220.
    set k = 0
    loop
        exitwhen k > 8
        call s__UIText_show(Premio_TT[p * 9 + k], txt, cam)
        set k = k + 1
    endloop
    set k = 0
    loop
        exitwhen k > 3
        set s = p * 4 + k
        set cx = 960. + 260. * k - 390.
        call HealthBars__Place(Premio_Bg[s], cam, cx, 690. + dy, 412.)
        if Premio_Ico[s] != null then
            call HealthBars__Place(Premio_Ico[s], cam, cx, 625. + dy, 398.)
        endif
        if txt then
            call Punt_Pos(Premio_TT[p * 9 + 1 + k], cx - StringLength(Premio_Nom[s]) * 0.016 * 235., 700. + dy, 0.016)
            // El texttag crece hacia arriba desde su último renglón (13 px a 0,0125).
            call Punt_Pos(Premio_TT[p * 9 + 5 + k], cx - 112., 730. + 13. * (Premio_Ln[s] - 1) + dy, 0.0125)
        endif
        set k = k + 1
    endloop
    if txt then
        call Punt_Pos(Premio_TT[p * 9], 960. - 28. * 0.028 * 235., 528. + dy, 0.028)
    endif
endfunction

function HealthBarsUpdate takes nothing returns nothing
''')
cambia('''            call Mut_Hud(p , cam)
''', '''            call Mut_Hud(p , cam)
            call Premio_Hud(p , cam)
''')

# --- Premio del jefe: reparto ---
cambia('function Cua_MuestraEmpezar takes nothing returns nothing\n', '''// v25d: renglones de un texto (separados por |n).
function Premio_Lineas takes string s returns integer
    local integer i = 0
    local integer n = 1
    local integer l = StringLength(s)
    loop
        exitwhen i >= l - 1
        if SubString(s, i, i + 2) == "|n" then
            set n = n + 1
        endif
        set i = i + 1
    endloop
    return n
endfunction

// v25d: premio i (0-1 Armas, 2-3 técnicas) de p con la carta del hueco c de la mano de Armas (Cua_Modo = 3):
// texto e icono con la descripción de antes de aplicarla; después se aplica.
function Premio_Uno takes integer p, integer i, integer c returns nothing
    local integer k = p * 50 + 45 + c
    local integer x = Cua_HCand[k]
    local integer e = Her_Tipo[k]
    local integer q = Her_Cal[k]
    local integer s = p * 4 + i
    set Premio_X[s] = x
    set Premio_Nom[s] = Her_Nombre(p, c)
    set Premio_R[s] = Her_R
    set Premio_G[s] = Her_G
    set Premio_B[s] = Her_B
    set Premio_Des[s] = Her_Des(p, c)
    set Premio_Ln[s] = Premio_Lineas(Premio_Des[s])
    if Premio_Ico[s] != null then
        call RemoveUnit(Premio_Ico[s])
    endif
    set Premio_Ico[s] = Punt_Pieza(p, 72. * 398. / 400., 72. * 398. / 400., Pan_Tex(x))
    if i < 2 then
        call ArmC_Efecto(p, x, e, q)
    else
        set Her_TipoSel = e
        call Her_Aplicar(p, x, q)
        call Pan_Registrar(p, x, q)
    endif
endfunction

// v25d: al morir un jefe (DevJefe_Muere, por ExecuteFunc), 4 mejoras al azar a cada jugador: 2 de una mano de Armas
// sin malditas y 2 técnicas que se puedan subir (o Filo/Afilado si faltan). La mano de Armas guardada se restaura.
// Un hilo por jugador (Premio_Jug, jugador Premio_P) para no sumar operaciones de 12 jugadores en uno.
function Premio_Jug takes nothing returns nothing
    local integer p = Premio_P
    local integer i
    local integer c
    local integer n
    local integer j
    local integer x
    local integer k0
    local integer array gx
    local integer array gt
    local integer array gq
    local integer array l
    local boolean esp
    local integer espn
    local integer modo
        if Game_On[p] and Game_Hero[p] != null and HealthBars__Bound[p] then
            set k0 = p * 50 + 45
            set c = 0
            loop
                exitwhen c > 4
                set gx[c] = Cua_HCand[k0 + c]
                set gt[c] = Her_Tipo[k0 + c]
                set gq[c] = Her_Cal[k0 + c]
                set Cua_HCand[k0 + c] = 0
                set c = c + 1
            endloop
            set esp = ArmC_Esp[p]
            set espn = ArmC_EspN[p]
            set modo = Cua_Modo[p]
            set Cua_Modo[p] = 3
            set ArmC_Esp[p] = false
            call ArmC_Cartas(p)
            set n = 0
            set c = 0
            loop
                exitwhen c > 4
                set x = Cua_HCand[k0 + c]
                if x > 0 and x != 86 and x != 87 and not Her_EsMaldita(x) then
                    set l[n] = c
                    set n = n + 1
                endif
                set c = c + 1
            endloop
            set i = 0
            loop
                exitwhen i > 1 or n <= 0
                set j = GetRandomInt(0, n - 1)
                set c = l[j]
                set n = n - 1
                set l[j] = l[n]
                call Premio_Uno(p, i, c)
                set i = i + 1
            endloop
            loop
                exitwhen i > 1
                set Cua_HCand[k0] = Car_Filo(p)
                set Her_Tipo[k0] = -1
                set Her_Cal[k0] = Her_TiraCal(p)
                call Premio_Uno(p, i, 0)
                set i = i + 1
            endloop
            call Tec_Rango(p)
            set n = 0
            set x = Tec_A
            loop
                exitwhen x >= Tec_A + Tec_N
                if Tec_Puede(p, x) then
                    set l[n] = x
                    set n = n + 1
                endif
                set x = x + 1
            endloop
            loop
                exitwhen i > 3
                if n > 0 then
                    set j = GetRandomInt(0, n - 1)
                    set x = l[j]
                    set n = n - 1
                    set l[j] = l[n]
                    set Cua_HCand[k0] = x
                    set Her_Tipo[k0] = -1
                    set Her_Cal[k0] = Tec_Cal(p, x)
                else
                    set Cua_HCand[k0] = Car_Filo(p)
                    set Her_Tipo[k0] = -1
                    set Her_Cal[k0] = Her_TiraCal(p)
                endif
                call Premio_Uno(p, i, 0)
                set i = i + 1
            endloop
            set c = 0
            loop
                exitwhen c > 4
                set Cua_HCand[k0 + c] = gx[c]
                set Her_Tipo[k0 + c] = gt[c]
                set Her_Cal[k0 + c] = gq[c]
                set c = c + 1
            endloop
            set ArmC_Esp[p] = esp
            set ArmC_EspN[p] = espn
            set Cua_Modo[p] = modo
            set Premio_T[p] = 0.
            set Premio_Ver[p] = Premio_Ver[p] + 1
            set Premio_On[p] = true
            set Cop_Log = "premio jefe " + I2S(Premio_JefeN) + " j" + I2S(p) + ": " + I2S(Premio_X[p * 4]) + " " + I2S(Premio_X[p * 4 + 1]) + " " + I2S(Premio_X[p * 4 + 2]) + " " + I2S(Premio_X[p * 4 + 3])
            call ExecuteFunc("Cop_Anotar")
        endif
endfunction

function Premio_Dar takes nothing returns nothing
    local integer p = 0
    set Premio_JefeN = Premio_JefeN + 1
    loop
        exitwhen p > 11
        set Premio_P = p
        call ExecuteFunc("Premio_Jug")
        set p = p + 1
    endloop
endfunction

function Cua_MuestraEmpezar takes nothing returns nothing
''')
cambia('''function DevJefe_Muere takes nothing returns nothing
    if DevJefe != null and GetWaveEventUnit() == DevJefe then
''', '''function DevJefe_Muere takes nothing returns nothing
    if DevJefe != null and GetWaveEventUnit() == DevJefe then
        // v25d: premio del jefe (4 mejoras al azar por jugador).
        call ExecuteFunc("Premio_Dar")
''')

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v25d: recargas del libro, premio del jefe y refuerzos lanzados')
