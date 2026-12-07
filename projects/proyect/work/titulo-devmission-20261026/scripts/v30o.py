#!/usr/bin/env python3
"""v30o (04/12/2026), sobre v30n. Pedido de Leon tras ver la v30n (sólo Rush):
- Maldiciones: una tarjeta roja por maldición (icono, nombre y efecto) bajo las misiones pequeñas.
- Cristales de la misión del mapa: en los resultados sobre 20 (perdidos = 20 - recogidos); las élites que llama el jefe
  (grupos 1100+) no sueltan; por wave como mucho 7, 14 y 20 recogidos (sueltan hasta 3 más que el tope; al llegar al
  tope el resto se va con sus indicadores).
- Resultados: 4 cuadros de misión (3 waves y mapa) con icono, logro y Cumplida/Fallida, uno tras otro en el recuento;
  las estrellas salen de las misiones (4 cumplidas 3, 3 dos, 2 una); las caídas sólo informan.
- Premio por estrellas a todos: 1 estrella 1+1 mejoras T1-T3, 2 estrellas 2+2 T1-T5, 3 estrellas 2+2 T7; tarjetas
  desde la izquierda. MVP: 1+1 mejoras T7 sólo para él, tarjetas desde la derecha (sin la carta extra antigua).
- Menos puntos: risa e insulto a la vez al caer (en vez de QuestFailed).
- (T1)-(T7) bien en las 4 mejoras del héroe (salía un tier menos).
Uso: v30o.py ENTRADA_V30N.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'Mis_Previa' in src and 'PuntX_Hud' not in src and 'Lan_Reg' not in src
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
cambia('real Mis_PreT = -100.\n', '''real Mis_PreT = -100.
// v30o
integer Cri_Sol = 0
integer Cri_Base = 0
boolean Cri_Cerrar = false
integer array Mis_ResTipo
integer array Mis_ResProg
integer array Mis_ResMeta
string array PuntM_Txt
integer array PuntM_Tex
integer array PuntM_Est
real PuntM_Ini = 1000000.
integer PuntM_Son = 0
unit array PuntM_Bg
unit array PuntM_Ico
unit array PuntG_Bg
unit array PuntG_Ico
integer array PuntX_TT
boolean array PuntX_TV
boolean array PuntX_Ok
string array PuntG_Txt
integer array PuntG_Ln
integer PuntG_N = 0
integer PuntG_NA = 0
integer PuntG_NT = 0
integer PuntG_NAv = 0
integer PuntG_Tmin = 1
integer PuntG_Tmax = 1
integer PuntG_Base = 0
integer PuntG_P = 0
integer PuntG_MvpP = -1
real PuntG_T = 1000000.
real PuntG_Espera = 0.
boolean PuntG_Son = false
string PuntG_Tit = ""
unit array MalC_Bg
unit array MalC_Ico
integer array MalC_TT
boolean array MalC_TV
integer array MalC_M
integer array MalC_Q
''')

# ---------------------------------------------------------------- (Tn) bien: la calidad va de 0 (T1) a 6 (T7)
cambia_en('Premio_Uno', '''    if q >= 1 and q <= 7 then
        set Premio_Nom[s] = Premio_Nom[s] + " (T" + I2S(q) + ")"''', '''    if q >= 0 and q <= 6 then
        set Premio_Nom[s] = Premio_Nom[s] + " (T" + I2S(q + 1) + ")"''')

# ---------------------------------------------------------------- cristales: tope por wave, sin los de las élites del jefe
antes_de('Mis_Muestra', '''
// v30o: cristales que se pueden recoger hasta esta wave: 7, 14 y 20.
function Cri_Tope takes nothing returns integer
    return IMinBJ(Mis_LargaMeta, 7 * IMaxBJ(1, Mis_Ola))
endfunction
''')
cambia_en('Mis_Muestra2', '''            call Racha_Sonar("Sound\\\\Interface\\\\QuestCompleted.wav")
        endif
    endif
endfunction''', '''            call Racha_Sonar("Sound\\\\Interface\\\\QuestCompleted.wav")
        elseif Mis_LargaProg >= Cri_Tope() then
            // v30o: tope de la wave (7, 14): los demás cristales se van (Bolsa_Tick).
            set Cri_Cerrar = true
            call Chat_AvisoTodos(5., "|cff80c0ffCristales de esta wave completos:|r " + I2S(Mis_LargaProg) + "/" + I2S(Mis_LargaMeta) + ". Los demás se van.")
        endif
    endif
endfunction''')
cambia_en('Bolsa_Soltar', '''            if Mis_LargaRes != 0 or Mis_Ola < 1 then
                return
            endif
            set id = 'nDS0\'''', '''            // v30o: como mucho 3 más que los que faltan para el tope de la wave (10 en la wave 1).
            if Mis_LargaRes != 0 or Mis_Ola < 1 or Mis_LargaProg >= Cri_Tope() or Cri_Sol >= Cri_Tope() - Cri_Base + 3 then
                return
            endif
            set Cri_Sol = Cri_Sol + 1
            set id = 'nDS0\'''')
cambia_en('Bolsa_Tick', '''    if Bolsa_N == 0 then
        call PauseTimer(Bolsa_Reloj)''', '''    // v30o: tope de cristales de la wave: se van los que queden (y sus indicadores).
    if Cri_Cerrar then
        set Cri_Cerrar = false
        set i = Bolsa_N - 1
        loop
            exitwhen i < 0
            if Bolsa_K[i] == 0 then
                call Bolsa_Quitar(i)
            endif
            set i = i - 1
        endloop
    endif
    if Bolsa_N == 0 then
        call PauseTimer(Bolsa_Reloj)''')
cambia_en('Bolsa_Muerte', '( Bolsa_Grupo >= 800 and Bolsa_Grupo < 900 ) ) ) then', '( Bolsa_Grupo >= 800 and Bolsa_Grupo < 900 ) or Bolsa_Grupo >= 1100 ) ) then')
cambia_en('Mis_Empezar', '''        set Mis_Res[3] = 0
''', '''        set Mis_Res[3] = 0
        set Mis_ResTipo[1] = 0
        set Mis_ResTipo[2] = 0
        set Mis_ResTipo[3] = 0
''')
cambia_en('Mis_Empezar', '    // v30k: misión fija del mapa (Mis_Plan).\n', '''    // v30o: cristales de esta wave.
    set Cri_Sol = 0
    set Cri_Base = Mis_LargaProg
    set Cri_Cerrar = false
    // v30k: misión fija del mapa (Mis_Plan).
''')
cambia_en('Mis_Fin', '    set Mis_Res[IMinBJ(3, Mis_Ola)] = Mis_Estado\n', '''    set Mis_Res[IMinBJ(3, Mis_Ola)] = Mis_Estado
    // v30o: para los cuadros de los resultados.
    set Mis_ResTipo[IMinBJ(3, Mis_Ola)] = Mis_Tipo
    set Mis_ResProg[IMinBJ(3, Mis_Ola)] = Mis_Prog
    if Mis_Tipo == 6 then
        set Mis_ResProg[IMinBJ(3, Mis_Ola)] = Mis_ProPct
    endif
    set Mis_ResMeta[IMinBJ(3, Mis_Ola)] = Mis_Meta
''')

# ---------------------------------------------------------------- tarjetas de maldiciones
antes_de('Mis_Hud', '''
// v30o: una tarjeta roja por maldición (hasta 6) bajo las misiones pequeñas de la derecha.
function MalC_Hud takes integer p, integer cam, boolean on returns nothing
    local integer m = 0
    local integer k = 0
    local integer n = 0
    local integer a8 = 0
    local real y
    local string s
    if MalC_Bg[p * 6] == null then
        if GetLocalPlayer() == Player(p) then
            set a8 = 255
        endif
        loop
            exitwhen k > 5
            set MalC_Bg[p * 6 + k] = Punt_Pieza(p, 600. * 412. / 400., 130. * 412. / 400., 'DSC0')
            call SetUnitVertexColor(MalC_Bg[p * 6 + k], 255, 120, 120, a8)
            set MalC_TT[p * 6 + k] = s__UIText_createEx(Player(p), 0., 0., 1.)
            call Racha_TTQuitar(MalC_TT[p * 6 + k])
            set MalC_M[p * 6 + k] = -1
            set k = k + 1
        endloop
        set k = 0
    endif
    loop
        exitwhen m > 15 or k > 5
        if on and Mal_Q[p * 20 + m] > 0 then
            if MalC_M[p * 6 + k] != m then
                set MalC_M[p * 6 + k] = m
                set MalC_Q[p * 6 + k] = -1
                if MalC_Ico[p * 6 + k] != null then
                    call RemoveUnit(MalC_Ico[p * 6 + k])
                endif
                set MalC_Ico[p * 6 + k] = Punt_Pieza(p, 40. * 380. / 400., 40. * 380. / 400., Mal_Tex[m])
            endif
            set k = k + 1
        endif
        set m = m + 1
    endloop
    set n = k
    set k = 0
    loop
        exitwhen k > 5
        set on = n > k
        call Hud_Ver(MalC_Bg[p * 6 + k], on)
        call Hud_Ver(MalC_Ico[p * 6 + k], on)
        if on != MalC_TV[p * 6 + k] then
            set MalC_TV[p * 6 + k] = on
            call Mis_TxVer(p, MalC_TT[p * 6 + k], on, cam)
            set MalC_Q[p * 6 + k] = -1
        endif
        if on then
            set m = MalC_M[p * 6 + k]
            if MalC_Q[p * 6 + k] != Mal_Q[p * 20 + m] then
                set MalC_Q[p * 6 + k] = Mal_Q[p * 20 + m]
                set s = "|cffff6060Maldición:|r " + Mal_Nom[m]
                if Mal_Q[p * 20 + m] >= 2 then
                    set s = s + " |cffa0a0a0(" + I2S(Mal_Q[p * 20 + m]) + " waves)|r"
                endif
                call Mis_Pon(MalC_TT[p * 6 + k], s + "|n" + Mal_Des[m], 0.0105, 240, 236, 230)
            endif
            set y = 460. + 62. * k
            call EvoH_Esc(MalC_Bg[p * 6 + k], 600. * 412. / 400., 130. * 412. / 400., 0.45)
            call HealthBars__Place(MalC_Bg[p * 6 + k], cam, 1740., y, 412.)
            call HealthBars__Place(MalC_Ico[p * 6 + k], cam, 1740. - 112., y, 380.)
            call s__UIText_show(MalC_TT[p * 6 + k], true, cam)
            call Punt_Pos(MalC_TT[p * 6 + k], 1740. - 88., y + 1060. * 0.0105 - 3., 0.0105)
        else
            set MalC_M[p * 6 + k] = -1
        endif
        set k = k + 1
    endloop
endfunction
''')
cambia_en('Mis_Hud', '''        if k == 2 then
            set ver = vis and Mal_Hay(p) and Ronda_Activa and e > 0.98''', '''        if k == 2 then
            // v30o: la maldición va en sus propias tarjetas (MalC_Hud).
            set ver = false''')
cambia_en('Mis_Hud', 'if k < 2 or ( Mal_Hay(p) and Ronda_Activa and e > 0.98 ) then', 'if k < 2 then')
cambia_en('Mis_Hud', '''    set chico = e > 0.5
    set clave = Mis_Ver * 8 + Mis_Ola * 2
''', '''    set chico = e > 0.5
    call MalC_Hud(p, cam, vis and Mal_Hay(p) and Ronda_Activa and e > 0.98 and not Mis_Previa())
    set clave = Mis_Ver * 8 + Mis_Ola * 2
''')
# La fila de texto de misiones de los resultados se sustituye por los cuadros (PuntX_Hud).
cambia_en('Mis_Hud', 'call s__UIText_show(Mis_RTT[p], dy > -380., cam)', 'call s__UIText_show(Mis_RTT[p], dy > -380. and not Rush_Modo, cam)')

# ---------------------------------------------------------------- resultados: cuadros de misión y tarjetas de premio
antes_de('Punt_Hud', '''
// v30o: texto de un cuadro de resultados (k: 0-3 misiones, 4-7 premio, 8-9 MVP, 10-11 títulos).
function PuntX_Tx takes integer p, integer k, boolean b, string s, real size, integer cam returns nothing
    local integer ui = PuntX_TT[p * 16 + k]
    if b != PuntX_TV[p * 16 + k] then
        set PuntX_TV[p * 16 + k] = b
        if b then
            call Racha_TTCrear(p, ui)
            call JefeTx_Color(ui, s__UIText_text[ui], 240, 236, 230)
            call JefeTx_Texto(ui, s__UIText_text[ui], s, size)
        else
            call s__UIText_show(ui, false, cam)
            call Racha_TTQuitar(ui)
        endif
    endif
    if b then
        call s__UIText_show(ui, true, cam)
    endif
endfunction

// v30o: cuadros de misión bajo la tabla, premio por estrellas a la izquierda y del MVP a la derecha.
function PuntX_Hud takes integer p, integer cam, boolean shown, real dy returns nothing
    local integer k = 0
    local integer q
    local boolean ver
    local real a
    local real x
    local real y
    local string s
    if not PuntX_Ok[p] then
        return
    endif
    set shown = shown and Rush_Modo and dy > -380.
    loop
        exitwhen k > 3
        set ver = shown and Punt_T >= PuntM_Ini + 0.45 * k
        call Hud_Ver(PuntM_Bg[p * 4 + k], ver)
        call Hud_Ver(PuntM_Ico[p * 4 + k], ver)
        call PuntX_Tx(p, k, ver, PuntM_Txt[k], 0.0125, cam)
        if ver then
            set x = 805. + ( k - 1.5 ) * 178.
            set y = 690. + dy
            call HealthBars__Place(PuntM_Bg[p * 4 + k], cam, x, y, 412.)
            call HealthBars__Place(PuntM_Ico[p * 4 + k], cam, x - 50., y, 380.)
            call Punt_Pos(PuntX_TT[p * 16 + k], x - 18., y + 1060. * 0.0125 - 2., 0.0125)
        endif
        set k = k + 1
    endloop
    // Premio por estrellas (todos): entra desde la izquierda.
    set a = 0.
    if Punt_T < PuntG_T + 0.5 then
        set a = RMaxBJ(0., 1. - ( Punt_T - PuntG_T ) / 0.5)
    endif
    set k = 0
    loop
        exitwhen k > 3
        set ver = shown and PuntG_N > k and Punt_T >= PuntG_T
        call Hud_Ver(PuntG_Bg[p * 6 + k], ver)
        call Hud_Ver(PuntG_Ico[p * 6 + k], ver)
        call PuntX_Tx(p, 4 + k, ver, PuntG_Txt[p * 6 + k], 0.0115, cam)
        if ver then
            set x = 222. - 480. * a * a * a
            set y = 262. + 112. * k + dy
            call HealthBars__Place(PuntG_Bg[p * 6 + k], cam, x, y, 412.)
            call HealthBars__Place(PuntG_Ico[p * 6 + k], cam, x - 145., y, 380.)
            call Punt_Pos(PuntX_TT[p * 16 + 4 + k], x - 106., y + 1060. * 0.0115 * ( PuntG_Ln[p * 6 + k] - 1 ) / 2. - 4., 0.0115)
        endif
        set k = k + 1
    endloop
    set ver = shown and PuntG_N > 0 and Punt_T >= PuntG_T
    call PuntX_Tx(p, 10, ver, PuntG_Tit, 0.016, cam)
    if ver then
        call Punt_Pos(PuntX_TT[p * 16 + 10], 222. - 480. * a * a * a - StringLength(PuntG_Tit) * 0.016 * 200., 185. + dy, 0.016)
    endif
    // MVP: sus 2 mejoras T7, desde la derecha (las ven todos).
    set q = PuntG_MvpP
    set a = 0.
    if Punt_T < Mvp_Fija + 1. then
        set a = RMaxBJ(0., 1. - ( Punt_T - Mvp_Fija - 0.5 ) / 0.5)
    endif
    set s = ""
    if q >= 0 then
        set s = "|cffffcc00MVP:|r " + Racha_NombreJ(q) + " · 2 mejoras T7"
    endif
    set k = 0
    loop
        exitwhen k > 1
        set ver = shown and q >= 0 and Punt_T >= Mvp_Fija + 0.5
        call Hud_Ver(PuntG_Bg[p * 6 + 4 + k], ver)
        call Hud_Ver(PuntG_Ico[p * 6 + 4 + k], ver)
        if q >= 0 then
            call PuntX_Tx(p, 8 + k, ver, PuntG_Txt[q * 6 + 4 + k], 0.0115, cam)
        endif
        if ver then
            set x = 1695. + 480. * a * a * a
            set y = 262. + 112. * k + dy
            call HealthBars__Place(PuntG_Bg[p * 6 + 4 + k], cam, x, y, 412.)
            call HealthBars__Place(PuntG_Ico[p * 6 + 4 + k], cam, x - 145., y, 380.)
            call Punt_Pos(PuntX_TT[p * 16 + 8 + k], x - 106., y + 1060. * 0.0115 * ( PuntG_Ln[q * 6 + 4 + k] - 1 ) / 2. - 4., 0.0115)
        endif
        set k = k + 1
    endloop
    set ver = shown and q >= 0 and Punt_T >= Mvp_Fija + 0.5
    call PuntX_Tx(p, 11, ver, s, 0.016, cam)
    if ver then
        call Punt_Pos(PuntX_TT[p * 16 + 11], 1695. + 480. * a * a * a - StringLength(s) * 0.016 * 200., 185. + dy, 0.016)
    endif
endfunction
''')
cambia_en('Punt_Hud', '''    if not shown then
        call Hud_Ver(Mvp_Mod[p * 2], false)''', '''    if not shown then
        call PuntX_Hud(p, cam, false, 0.)
        call Hud_Ver(Mvp_Mod[p * 2], false)''')
cambia_en('Punt_Hud', '''    call Punt_PosC(Punt_TT[p * 16 + 9], v, 894.0, 548 + dy, 0.028)
endfunction''', '''    call Punt_PosC(Punt_TT[p * 16 + 9], v, 894.0, 548 + dy, 0.028)
    call PuntX_Hud(p, cam, true, dy)
endfunction''')

# Sonidos del recuento: un tic por cuadro de misión y uno al llegar el premio.
cambia_en('Punt_Tick', '''    call Mvp_Tick()
''', '''    // v30o: cuadros de misión y premio por estrellas.
    if Rush_Modo and PuntM_Son < 4 and Punt_T >= PuntM_Ini + 0.45 * PuntM_Son then
        if PuntM_Est[PuntM_Son] == 1 then
            call Punt_Sonar("war3mapImported\\\\PuntTic.wav", 997, 127)
        else
            call Punt_Sonar("war3mapImported\\\\PuntPerdida.wav", 971, 127)
        endif
        set PuntM_Son = PuntM_Son + 1
    endif
    if Rush_Modo and not PuntG_Son and PuntG_N > 0 and Punt_T >= PuntG_T then
        set PuntG_Son = true
        call Punt_Sonar("war3mapImported\\\\PuntSubeFin.wav", 1311, 127)
    endif
    call Mvp_Tick()
''')
# Menos puntos: risa e insulto a la vez.
cambia_en('Mvp_Tick', '''        call Punt_Sonar("Sound\\\\Interface\\\\QuestFailed.wav", 4690, 120)''', '''        if Rush_Modo then
            // v30o: risa e insulto a la vez con la muerte de quien menos puntos hizo.
            call Racha_Sonar(Mue_Risa[GetRandomInt(0, 4)])
            call Racha_Sonar(Mue_Ins[GetRandomInt(0, 9)])
        else
            call Punt_Sonar("Sound\\\\Interface\\\\QuestFailed.wav", 4690, 120)
        endif''')
cambia_en('Mvp_Tick', '''                    call Mvp_Pon(9, "|cffffcc00Recompensa:|ncarta extra T3+|nen el descanso.|r")''', '''                    if Rush_Modo then
                        call Mvp_Pon(9, "|cffffcc00Recompensa:|n2 mejoras T7|n(a la derecha).|r")
                    else
                        call Mvp_Pon(9, "|cffffcc00Recompensa:|ncarta extra T3+|nen el descanso.|r")
                    endif''')
cambia_en('Mvp_Preparar', 'set Her_MVP[Mvp_Fila[Mvp_Gana]] = true', 'set Her_MVP[Mvp_Fila[Mvp_Gana]] = not Rush_Modo')
cambia_en('Mvp_Preparar', 'set Mvp_Ini = Punt_Ini[4] + 0.4 * Punt_Estrellas + 0.6', 'set Mvp_Ini = Punt_Ini[4] + 0.4 * Punt_Estrellas + 0.6 + PuntG_Espera')
cambia_en('Punt_Preparar', '''    set Punt_Ini[4] = Punt_Ini[3] + Punt_Paso[3] * Punt_Caidas + 0.4
''', '''    set Punt_Ini[4] = Punt_Ini[3] + Punt_Paso[3] * Punt_Caidas + 0.4
    // v30o Rush: 4 cuadros de misión antes de las estrellas.
    if Rush_Modo then
        set PuntM_Ini = Punt_Ini[4]
        set Punt_Ini[4] = PuntM_Ini + 4. * 0.45 + 0.3
    endif
''')

# Premio por estrellas: cartas de Armas y técnicas con el tier forzado (como RefP_Jug).
despues_de('ArmC_Efecto', '''
// v30o: dos cifras hexadecimales.
function PuntG_Hex takes integer v returns string
    local string h = "0123456789abcdef"
    set v = IMaxBJ(0, IMinBJ(255, v))
    return SubString(h, v / 16, v / 16 + 1) + SubString(h, ModuloInteger(v, 16), ModuloInteger(v, 16) + 1)
endfunction

// v30o: carta del hueco c (mano de Armas, Cua_Modo 3) al hueco s del premio de p: texto y efecto.
function PuntG_Uno takes integer p, integer s, integer c, boolean arma returns nothing
    local integer k = p * 50 + 45 + c
    local integer x = Cua_HCand[k]
    local integer e = Her_Tipo[k]
    local integer q = Her_Cal[k]
    local string nom = Her_Nombre(p, c)
    set PuntG_Txt[p * 6 + s] = "|cff" + PuntG_Hex(Her_R) + PuntG_Hex(Her_G) + PuntG_Hex(Her_B) + nom + " (T" + I2S(q + 1) + ")|r|n" + Her_Des(p, c)
    set PuntG_Ln[p * 6 + s] = Evo_Lineas(PuntG_Txt[p * 6 + s])
    if arma then
        call ArmC_Efecto(p, x, e, q)
    else
        set Her_TipoSel = e
        call Her_Aplicar(p, x, q)
        call Pan_Registrar(p, x, q)
    endif
endfunction

// v30o: PuntG_NA mejoras de Armas y PuntG_NT de técnicas, tier PuntG_Tmin-PuntG_Tmax, desde el hueco PuntG_Base.
function PuntG_Jug takes nothing returns nothing
    local integer p = PuntG_P
    local integer k0 = p * 50 + 45
    local integer c = 0
    local integer array gx
    local integer array gt
    local integer array gq
    local boolean esp = ArmC_Esp[p]
    local integer espn = ArmC_EspN[p]
    local integer modo = Cua_Modo[p]
    loop
        exitwhen c > 4
        set gx[c] = Cua_HCand[k0 + c]
        set gt[c] = Her_Tipo[k0 + c]
        set gq[c] = Her_Cal[k0 + c]
        set c = c + 1
    endloop
    set Cua_Modo[p] = 3
    call Rush_ArmCartas(p)
    set c = 0
    loop
        exitwhen c >= PuntG_NA
        set Her_Cal[k0 + c] = GetRandomInt(PuntG_Tmin, PuntG_Tmax) - 1
        call PuntG_Uno(p, PuntG_Base + c, c, true)
        set c = c + 1
    endloop
    call Rush_TecCartas(p, k0)
    set c = 0
    loop
        exitwhen c >= PuntG_NT
        set Her_Cal[k0 + c] = GetRandomInt(PuntG_Tmin, PuntG_Tmax) - 1
        call PuntG_Uno(p, PuntG_Base + PuntG_NA + c, c, false)
        set c = c + 1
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
endfunction
''')

antes_de('Punt_Calcular', '''
// v30o: textos e iconos de los 4 cuadros de misión de los resultados.
function PuntM_Textos takes nothing returns nothing
    local integer k = 1
    local integer t
    local string s
    loop
        exitwhen k > 3
        set t = Mis_ResTipo[k]
        if t == 0 then
            set s = "-"
        elseif t == 3 then
            set s = "Caídas " + I2S(Mis_ResProg[k]) + "/" + I2S(Mis_ResMeta[k])
        elseif t == 6 then
            set s = "Vida " + I2S(Mis_ResProg[k]) + " %"
        elseif t == 7 then
            set s = "Presa"
        elseif t == 8 then
            set s = "Jefes"
        else
            set s = I2S(Mis_ResProg[k]) + "/" + I2S(Mis_ResMeta[k])
        endif
        set PuntM_Est[k - 1] = Mis_Res[k]
        if Mis_Res[k] == 1 then
            set s = s + "|n|cff60ff60Cumplida|r"
        elseif Mis_Res[k] == 2 then
            set s = s + "|n|cffff5050Fallida|r"
        else
            set s = s + "|n|cffa0a0a0-|r"
        endif
        set PuntM_Txt[k - 1] = "|cffffcc00Wave " + I2S(k) + "|r|n" + s
        set PuntM_Tex[k - 1] = Mis_IcoId(t)
        set k = k + 1
    endloop
    set PuntM_Est[3] = Mis_LargaRes
    set s = "|cff8cc8ffMapa|r|n" + I2S(IMinBJ(Mis_LargaMeta, Mis_LargaProg)) + "/" + I2S(Mis_LargaMeta)
    if Mis_LargaRes == 1 then
        set s = s + "|n|cff60ff60Cumplida|r"
    else
        set s = s + "|n|cffff5050Fallida|r"
    endif
    set PuntM_Txt[3] = s
    set PuntM_Tex[3] = 'DMB9'
endfunction

// v30o: piezas de los resultados nuevos (código común: crea unidades); iconos según lo que toque esta vez.
function PuntX_Crear takes nothing returns nothing
    local integer p = 0
    local integer k
    local integer a8
    loop
        exitwhen p > 11
        if Punt_Ok[p] then
            set a8 = 0
            if GetLocalPlayer() == Player(p) then
                set a8 = 255
            endif
            if not PuntX_Ok[p] then
                set k = 0
                loop
                    exitwhen k > 3
                    set PuntM_Bg[p * 4 + k] = Punt_Pieza(p, 172. * 412. / 400., 118. * 412. / 400., 'DSC0')
                    set k = k + 1
                endloop
                set k = 0
                loop
                    exitwhen k > 5
                    set PuntG_Bg[p * 6 + k] = Punt_Pieza(p, 380. * 412. / 400., 100. * 412. / 400., 'DSC0')
                    set k = k + 1
                endloop
                set PuntG_Ico[p * 6 + 4] = Punt_Pieza(p, 64. * 380. / 400., 64. * 380. / 400., 'DMF8')
                set PuntG_Ico[p * 6 + 5] = Punt_Pieza(p, 64. * 380. / 400., 64. * 380. / 400., 'DMF9')
                set k = 0
                loop
                    exitwhen k > 11
                    set PuntX_TT[p * 16 + k] = s__UIText_createEx(Player(p), 0., 0., 1.)
                    call Racha_TTQuitar(PuntX_TT[p * 16 + k])
                    set PuntX_TV[p * 16 + k] = false
                    set k = k + 1
                endloop
                set PuntX_Ok[p] = true
            endif
            set k = 0
            loop
                exitwhen k > 3
                if PuntM_Ico[p * 4 + k] != null then
                    call RemoveUnit(PuntM_Ico[p * 4 + k])
                endif
                set PuntM_Ico[p * 4 + k] = Punt_Pieza(p, 48. * 380. / 400., 48. * 380. / 400., PuntM_Tex[k])
                if PuntM_Est[k] == 1 then
                    call SetUnitVertexColor(PuntM_Bg[p * 4 + k], 150, 255, 150, a8)
                elseif PuntM_Est[k] == 2 or k == 3 then
                    call SetUnitVertexColor(PuntM_Bg[p * 4 + k], 255, 120, 120, a8)
                else
                    call SetUnitVertexColor(PuntM_Bg[p * 4 + k], 255, 255, 255, a8)
                endif
                if PuntG_Ico[p * 6 + k] != null then
                    call RemoveUnit(PuntG_Ico[p * 6 + k])
                endif
                set PuntG_Ico[p * 6 + k] = Punt_Pieza(p, 64. * 380. / 400., 64. * 380. / 400., IntegerTertiaryOp(k < PuntG_NAv, 'DMF8', 'DMF9'))
                set k = k + 1
            endloop
            if PuntM_Est[3] == 1 then
                call SetUnitVertexColor(PuntM_Bg[p * 4 + 3], 150, 255, 150, a8)
            endif
        endif
        set p = p + 1
    endloop
endfunction

// v30o: premio por estrellas a todos y el del MVP (tras Punt_Preparar, que elige al MVP).
function PuntG_Dar takes nothing returns nothing
    local integer p = 0
    set PuntG_NA = 0
    set PuntG_NT = 0
    set PuntG_Tit = ""
    if Punt_Estrellas == 1 then
        set PuntG_NA = 1
        set PuntG_NT = 1
        set PuntG_Tmin = 1
        set PuntG_Tmax = 3
        set PuntG_Tit = "|cffffcc001 estrella:|r todos ganan 2 mejoras T1-T3"
    elseif Punt_Estrellas == 2 then
        set PuntG_NA = 2
        set PuntG_NT = 2
        set PuntG_Tmin = 1
        set PuntG_Tmax = 5
        set PuntG_Tit = "|cffffcc002 estrellas:|r todos ganan 4 mejoras T1-T5"
    elseif Punt_Estrellas >= 3 then
        set PuntG_NA = 2
        set PuntG_NT = 2
        set PuntG_Tmin = 7
        set PuntG_Tmax = 7
        set PuntG_Tit = "|cffffcc003 estrellas:|r todos ganan 4 mejoras T7"
    endif
    set PuntG_N = PuntG_NA + PuntG_NT
    set PuntG_NAv = PuntG_NA
    set PuntG_Base = 0
    loop
        exitwhen p > 11 or PuntG_N <= 0
        if Game_On[p] and Game_Hero[p] != null and HealthBars__Bound[p] then
            set PuntG_P = p
            call ExecuteFunc("PuntG_Jug")
        endif
        set p = p + 1
    endloop
    set PuntG_MvpP = -1
    if Mvp_Premio and Mvp_Gana >= 0 then
        set p = Mvp_Fila[Mvp_Gana]
        if Game_Hero[p] != null and HealthBars__Bound[p] then
            set PuntG_MvpP = p
            set PuntG_P = p
            set PuntG_Base = 4
            set PuntG_NA = 1
            set PuntG_NT = 1
            set PuntG_Tmin = 7
            set PuntG_Tmax = 7
            call ExecuteFunc("PuntG_Jug")
        endif
    endif
    set PuntG_T = Punt_Ini[4] + 0.4 * Punt_Estrellas + 0.4
    set PuntG_Son = false
    set PuntM_Son = 0
    call PuntX_Crear()
endfunction
''')
cambia_en('Punt_Calcular', '''    local integer rc = 1
''', '''    local integer rc = 1
    local integer n = 0
    local integer q = 1
    // v30o Rush: cristales de la misión del mapa sobre 20 (perdidos = los que faltan).
    if Rush_Modo then
        set Punt_Cogidas = IMinBJ(Mis_LargaMeta, Mis_LargaProg)
        set Punt_Perdidas = Mis_LargaMeta - Punt_Cogidas
        set Punt_Soltadas = Mis_LargaMeta
    endif
''')
cambia_en('Punt_Calcular', '''    if Rush_Modo and Esc_Final then
        set Punt_Estrellas = IMaxBJ(0, Punt_Estrellas - Mis_Fallos)
    endif
''', '''    // v30o Rush: las estrellas salen de las misiones (4 cumplidas 3, 3 dos, 2 una); las caídas sólo informan.
    set PuntG_Espera = 0.
    set PuntG_N = 0
    set PuntG_MvpP = -1
    if Rush_Modo then
        loop
            exitwhen q > 3
            if Mis_Res[q] == 1 then
                set n = n + 1
            endif
            set q = q + 1
        endloop
        if Mis_LargaRes == 1 then
            set n = n + 1
        endif
        set Punt_Estrellas = IMaxBJ(0, n - 1)
        call PuntM_Textos()
        if Punt_Estrellas > 0 then
            set PuntG_Espera = 2.
        endif
    endif
''')
cambia_en('Punt_Calcular', '''    call Punt_Preparar()
    set Punt_T = 0.''', '''    call Punt_Preparar()
    if Rush_Modo then
        call PuntG_Dar()
    endif
    set Punt_T = 0.''')

out = src.replace('\n', '\r\n') if crlf else src
Path(sys.argv[2]).write_bytes(out.encode('latin-1'))
print('v30o listo')
