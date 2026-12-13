#!/usr/bin/env python3
r"""v33p (07/12/2026), sobre v33o: menos waves, tres jefes por wave y final directo (Leon).

- Waves: 2 por mapa con 3 jefes cada una (los 6 jefes de antes). VP (escenario 3) y el Santuario (10), que tienen
  tramos, siguen con 3 waves, ahora también con 3 jefes (9 jefes: Jefe_Cod de 9 cifras para sus razas 7, 11 y 12).
  La Torre (13) no cambia: 10 waves de 2 jefes. La presentación muestra a los 3: A por la derecha, B por la
  izquierda y C bajando por el centro. El jefe C no llama refuerzos ni abre portales; tiene su icono fuera de la
  pantalla y su vida en el texto de los jefes. La wave sigue al morir los 3.
- Más enemigos desde el principio en todos los mapas: cada fase trae un 50 % más (y su tope a la vez, máximo 90).
  Con 2 waves, la primera trae 5 tipos y la segunda los 10.
- Al matar a los últimos jefes no hay 4 mejoras ni misión que fallar: se cierra la Misión Secreta y sale directo el
  cuadro de puntuación, con rescatados, caídas y MVP (sin estrellas, sin cuadros de misión, sin perdidas, sin premios
  de estrellas y el MVP sin mejoras).
- Al cambiar de mapa no hay subida de tier de armas/técnicas ni premio de la misión larga (Etapa_Subir y Lar_Mapa
  quedan en el código detrás de V33p_SinMapa, para usarlos más adelante).
- El Disparo básico vuelve al color del jugador (Shot II y su bala ligera del color del equipo).
Uso: v33p.py ENTRADA_V33O.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'Res_Evento' in src and 'DevJefeC' not in src
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


def cuerpo(nombre):
    m = list(re.finditer(r'^function %s takes[^\n]*\n.*?^endfunction\n' % nombre, src, re.M | re.S))
    assert len(m) == 1, (nombre, len(m))
    return m[0]


def funcion(nombre, nuevo):
    """Sustituye la función entera (de su cabecera al primer endfunction)."""
    global src
    m = cuerpo(nombre)
    src = src[:m.start()] + U(nuevo) + src[m.end():]


def en_funcion(nombre, viejo, nuevo, veces=1):
    """Cambia un trozo sólo dentro de la función dada."""
    global src
    m = cuerpo(nombre)
    t = m.group(0)
    viejo, nuevo = U(viejo), U(nuevo)
    assert t.count(viejo) == veces, (nombre, t.count(viejo), viejo[:160])
    src = src[:m.start()] + t.replace(viejo, nuevo) + src[m.end():]


def antes_de(nombre, texto):
    """Inserta texto justo antes de la cabecera de la función."""
    global src
    m = cuerpo(nombre)
    src = src[:m.start()] + U(texto) + src[m.start():]


def despues_de(nombre, texto):
    global src
    m = cuerpo(nombre)
    src = src[:m.end()] + U(texto) + src[m.end():]


# ---- globales
cambia('\nendglobals\n', '''
// v33p: 2 waves de 3 jefes (3 waves en VP y el Santuario), final directo al cuadro, sin bonos de mapa.
boolean V33p_SinMapa = true
boolean Punt_SinEst = true
boolean Arm_ColorEquipo = true
real Ola_Mas = 1.5
unit DevJefeC = null
unit array DevJefeC_Icono
integer JefePres_NC = 0
string JefePres_NomC = ""
integer Chr_ApaW = -1
endglobals
''')

# ---- waves y jefes por wave
funcion('Ola_Max', '''function Ola_Max takes nothing returns integer
    // v33p: 2 waves; 3 en los mapas con tramos (VP y el Santuario); la Torre, 10.
    if Esc_Elegido == 13 then
        return 10
    elseif Esc_Elegido == 3 or Esc_Elegido == 10 then
        return 3
    endif
    return 2
endfunction

// v33p: jefes por wave (3; la Torre sigue con 2).
function Jefe_NJ takes nothing returns integer
    if Esc_Elegido == 13 then
        return 2
    endif
    return 3
endfunction
''')
cambia('''                set t="Mapa " + I2S(Etapa_Hechas + 1) + " - Wave " + I2S(IMinBJ(IntegerTertiaryOp(Esc_Elegido == 13, 10, 3), ''',
       '''                set t="Mapa " + I2S(Etapa_Hechas + 1) + " - Wave " + I2S(IMinBJ(IntegerTertiaryOp(Esc_Elegido == 13, 10, IntegerTertiaryOp(Esc_Elegido == 3 or Esc_Elegido == 10, 3, 2)), ''')
en_funcion('Jefe_Cod', '''function Jefe_Cod takes integer r returns integer
''', '''function Jefe_Cod takes integer r returns integer
    // v33p: 3 jefes por wave. Con 2 waves las 6 cifras de siempre (A B C de la wave 1 y de la 2); con 3 waves (VP y
    // el Santuario) 9 cifras: las parejas de antes y el tipo que faltaba como C de cada wave.
    if Ola_Max() == 3 then
        if r == 7 then
            return 132465798
        elseif r == 11 then
            return 241563897
        elseif r == 12 then
            return 271463895
        endif
        return 123456789
    endif
''')
en_funcion('Jefe_K', '''    loop
        exitwhen j >= i
        set d = d / 10''', '''    // v33p: 9 cifras con 3 waves de 3 jefes.
    if Jefe_NJ() * Ola_Max() == 9 then
        set d = 100000000
    endif
    loop
        exitwhen j >= i
        set d = d / 10''')
en_funcion('Raza_JefeVisto', 'exitwhen i >= 2 * Ola_W()', 'exitwhen i >= Jefe_NJ() * Ola_W()')
en_funcion('Recarga_Ronda', '(Esc_RecN[Esc_Elegido] * Ola_W() + 2) / 3)',
           '(Esc_RecN[Esc_Elegido] * Ola_W() + Ola_Max() - 1) / Ola_Max())')

# Wave: 3 jefes por wave (puertas J * Ola_Max .. 1); salen los J de la wave al no quedar comunes.
cambia('''            set Jefe_Pend=2 * Ola_Max()
            set k=0
            loop
                exitwhen k >= 2 * Ola_Max()
                call WaveAddSlotExByPlayer(w , DevJefe_Id(Jefe_K(k)) , 1 , false , 1 , 2 , 2 , 2 * Ola_Max() - k , ''',
       '''            // v33p: Jefe_NJ jefes por wave.
            set Jefe_Pend=Jefe_NJ() * Ola_Max()
            set k=0
            loop
                exitwhen k >= Jefe_NJ() * Ola_Max()
                call WaveAddSlotExByPlayer(w , DevJefe_Id(Jefe_K(k)) , 1 , false , 1 , 2 , 2 , Jefe_NJ() * Ola_Max() - k , ''')
cambia('( s__WaveSlot_killGate[s] == Jefe_Pend or s__WaveSlot_killGate[s] == Jefe_Pend - 1 )',
       '( s__WaveSlot_killGate[s] <= Jefe_Pend and s__WaveSlot_killGate[s] > Jefe_Pend - Jefe_NJ() )', 2)
en_funcion('Ola_SeguirYa', '    set Jefe_Pend = Jefe_Pend - 2\n', '    set Jefe_Pend = Jefe_Pend - Jefe_NJ()\n')
en_funcion('Ola_Siguiente', '    if Jefe_Pend <= 2 then\n', '    if Jefe_Pend <= Jefe_NJ() then\n')

# Más enemigos desde el principio.
en_funcion('Fase_Siguiente', '''        set m = IMinBJ(Ronda_Numero, 3 * Ola_W() + 1)
''', '''        set m = IMinBJ(Ronda_Numero, 3 * Ola_W() + 1)
        // v33p: con 2 waves, 5 tipos y luego los 10.
        if Ola_Max() == 2 then
            set m = IMinBJ(Ronda_Numero, 5 * Ola_W())
        endif
''')
cambia('''            set DevWave_NTipos=IMinBJ(n, k0 + 4)
''', '''            set DevWave_NTipos=IMinBJ(n, k0 + 4)
            // v33p: con 2 waves, la primera trae 5 tipos.
            if Ola_Max() == 2 then
                set DevWave_NTipos=IMinBJ(n, k0 + 5)
            endif
''')
cambia('* ( 1. + RMinBJ(1., 0.2 * Cua_Activa[11]) ) * Evo_Cant() + 0.5))',
       '* ( 1. + RMinBJ(1., 0.2 * Cua_Activa[11]) ) * Evo_Cant() * Ola_Mas + 0.5))')
cambia('* ( 1. + 0.15 * ( DevWave_Jug - 1 ) ) + 0.5), 90)',
       '* ( 1. + 0.15 * ( DevWave_Jug - 1 ) ) * Ola_Mas + 0.5), 90)')

# ---- jefe C
despues_de('DevJefeB_Vivo', '''
// v33p: tercer jefe de la wave (C): sin llamadas ni portales; icono fuera de la pantalla como A y B.
function DevJefeC_Limpiar takes nothing returns nothing
    local integer p = 0
    if DevJefeC != null and GetUnitTypeId(DevJefeC) != 0 then
        call PauseUnit(DevJefeC, false)
    endif
    set DevJefeC = null
    loop
        exitwhen p > 11
        if DevJefeC_Icono[p] != null then
            call Esf_Quitar(DevJefeC_Icono[p])
            call RemoveUnit(DevJefeC_Icono[p])
            set DevJefeC_Icono[p] = null
        endif
        set p = p + 1
    endloop
endfunction
''')
m = cuerpo('DevJefeB_Poner')
clon = m.group(0).replace('DevJefeB', 'DevJefeC')
src = src[:m.end()] + '\n// v33p: icono del jefe C, copia de DevJefeB_Poner.\n' + clon + src[m.end():]
cambia('''            call DevJefeB_Poner(p , cam)
''', '''            call DevJefeB_Poner(p , cam)
            call DevJefeC_Poner(p , cam)
''')

en_funcion('DevJefe_Aparece', '''    local boolean b
''', '''    local boolean b
    local boolean c
''')
en_funcion('DevJefe_Aparece', '''    set b=true and RazaJ_K(GetUnitTypeId(u)) == Jefe_K(2 * Ola_W() - 1)
''', '''    // v33p: el segundo de la wave es el B y el tercero el C.
    set b=RazaJ_K(GetUnitTypeId(u)) == Jefe_K(Jefe_NJ() * ( Ola_W() - 1 ) + 1)
    set c=Jefe_NJ() >= 3 and RazaJ_K(GetUnitTypeId(u)) == Jefe_K(Jefe_NJ() * ( Ola_W() - 1 ) + 2)
''')
en_funcion('DevJefe_Aparece', '''    if b then
        call DevJefeB_Limpiar()''', '''    if c then
        call DevJefeC_Limpiar()
        set DevJefeC=u
    elseif b then
        call DevJefeB_Limpiar()''')
en_funcion('DevJefe_Aparece', '''    if not Luz_Jefe then
''', '''    // v33p: la charla una sola vez por wave (con la linterna infinita no hay Luz_Jefe).
    if not Luz_Jefe and Chr_ApaW != Etapa_Hechas * 100 + JefePres_Ronda then
        set Chr_ApaW = Etapa_Hechas * 100 + JefePres_Ronda
''')
en_funcion('DevJefe_Aparece', '''            if b then
                set DevJefeB_Icono[p]''', '''            if c then
                set DevJefeC_Icono[p]=HealthBars__Dummy(icono , p)
                call Hud_Ver(DevJefeC_Icono[p], false)
                call Esf_Ruta(DevJefeC_Icono[p], "war3mapImported\\\\EsfJefe.mdx")
            elseif b then
                set DevJefeB_Icono[p]''')
en_funcion('DevJefe_Aparece', '''    if b then
        call TimerStart(DevJefeB_Reloj''', '''    if c then
        // v33p: el C no llama ni abre portales.
    elseif b then
        call TimerStart(DevJefeB_Reloj''')

en_funcion('DevJefe_Muere', '''    local boolean b= DevJefeB != null and u == DevJefeB
    if not a and not b then''', '''    local boolean b= DevJefeB != null and u == DevJefeB
    local boolean c= DevJefeC != null and u == DevJefeC
    if not a and not b and not c then''')
en_funcion('DevJefe_Muere', '''        else
            call DevJefeB_Limpiar()
            // v33j: mueren sus refuerzos.
            call Rfz_Matar(800, 900)
        endif''', '''        elseif b then
            call DevJefeB_Limpiar()
            // v33j: mueren sus refuerzos.
            call Rfz_Matar(800, 900)
        else
            call DevJefeC_Limpiar()
        endif''')
en_funcion('DevJefe_Muere', '        if Ola_JefesMuertos >= 2 then\n',
           '        // v33p: muertos los de la wave (3; 2 en la Torre).\n        if Ola_JefesMuertos >= Jefe_NJ() then\n')

en_funcion('DevJefe_Mirar', '''    // v18x: Furia''', '''    if DevJefeC != null and not Jefe_UVivo(DevJefeC) then
        call DevJefeC_Limpiar()
    endif
    // v18x: Furia''')
en_funcion('DevJefe_Mirar', '    if DevJefe == null and DevJefeB == null then\n',
           '    if DevJefe == null and DevJefeB == null and DevJefeC == null then\n')
cambia('''    call WaveAIClearTargets()
    call DevJefe_Limpiar()
''', '''    call WaveAIClearTargets()
    call DevJefe_Limpiar()
    call DevJefeC_Limpiar()
''')

# Texto de vida de los jefes.
en_funcion('JefeBarra_Tick', '    set vivo = vivo or Jefe_UVivo(DevJefeB)\n',
           '    set vivo = vivo or Jefe_UVivo(DevJefeB) or Jefe_UVivo(DevJefeC)\n')
en_funcion('JefeBarra_Poner', '''    local integer pb = 0
''', '''    local integer pb = 0
    local integer pc = 0
''')
en_funcion('JefeBarra_Poner', '''            set label = "|cffff6060Jefes|r " + I2S(pct) + "%  " + I2S(pb) + "%"
        endif
''', '''            set label = "|cffff6060Jefes|r " + I2S(pct) + "%  " + I2S(pb) + "%"
            // v33p: y el C.
            if Jefe_NJ() >= 3 then
                if Jefe_UVivo(DevJefeC) then
                    set pc = HealthBars__Percent(DevJefeC)
                endif
                set label = label + "  " + I2S(pc) + "%"
            endif
        endif
''')

# ---- presentación con 3 jefes
en_funcion('JefePres_PreTic', '''    if JefePres_Paso >= 4 or 2 * Ola_W() - 2 + JefePres_Paso / 2 > 2 * Ola_Max() - 1 then''',
           '''    // v33p: Jefe_NJ jefes por wave.
    if JefePres_Paso >= 2 * Jefe_NJ() or Jefe_NJ() * ( Ola_W() - 1 ) + JefePres_Paso / 2 > Jefe_NJ() * Ola_Max() - 1 then''')
en_funcion('JefePres_PreTic', '''        set kk = Jefe_K(IMinBJ(2 * Ola_Max() - 1, 2 * Ola_W() - 2 + JefePres_Paso / 2))''',
           '''        set kk = Jefe_K(IMinBJ(Jefe_NJ() * Ola_Max() - 1, Jefe_NJ() * ( Ola_W() - 1 ) + JefePres_Paso / 2))''')
en_funcion('JefePres_Empezar', '''        set JefePres_N = Jefe_K(2 * Ola_W() - 2) + 1
        set JefePres_NB = Jefe_K(2 * Ola_W() - 1) + 1
''', '''        set JefePres_N = Jefe_K(Jefe_NJ() * ( Ola_W() - 1 )) + 1
        set JefePres_NB = Jefe_K(Jefe_NJ() * ( Ola_W() - 1 ) + 1) + 1
        // v33p: el tercero (C).
        set JefePres_NC = 0
        if Jefe_NJ() >= 3 then
            set JefePres_NC = Jefe_K(Jefe_NJ() * ( Ola_W() - 1 ) + 2) + 1
        endif
''')
en_funcion('JefePres_Iniciar', '''    set JefePres_NomB = ""
''', '''    set JefePres_NomB = ""
    set JefePres_NomC = ""
    if JefePres_NC > 0 then
        set JefePres_NomC = JefePres_Nom(JefePres_NC - 1)
    endif
''')
en_funcion('JefePres_Iniciar', '''                set JefePres_Pieza[b + 6] = JefePres_Efecto(p, p * 2 + 1, id + JefePres_NB - JefePres_N, JefePres_Escala[JefePres_NB])
            endif
''', '''                set JefePres_Pieza[b + 6] = JefePres_Efecto(p, p * 2 + 1, id + JefePres_NB - JefePres_N, JefePres_Escala[JefePres_NB])
            endif
            // v33p: jefe C (efecto 24 + p).
            if JefePres_NC > 0 then
                set JefePres_Pieza[b + 8] = JefePres_Efecto(p, 24 + p, id + JefePres_NC - JefePres_N, JefePres_Escala[JefePres_NC])
            endif
''')
en_funcion('JefePres_Iniciar', '''                call Racha_TTQuitar(JefePres_UI[p * 2 + 1])
                set JefePres_UIOk[p] = true
''', '''                call Racha_TTQuitar(JefePres_UI[p * 2 + 1])
                set JefePres_UI[24 + p] = s__UIText_createEx(Player(p), 0., 0., 1.)
                call Racha_TTQuitar(JefePres_UI[24 + p])
                set JefePres_UIOk[p] = true
''')
en_funcion('JefePres_Iniciar', '''                call JefePres_TxCrear(p, JefePres_UI[p * 2 + 1], JefePres_NomB, 200, 140, 255)
            endif
''', '''                call JefePres_TxCrear(p, JefePres_UI[p * 2 + 1], JefePres_NomB, 200, 140, 255)
            endif
            if JefePres_NomC != "" then
                call JefePres_TxCrear(p, JefePres_UI[24 + p], JefePres_NomC, 120, 230, 255)
            endif
''')
en_funcion('JefePres_Fin', '''        exitwhen i >= 24
''', '''        exitwhen i >= 36
''')
en_funcion('JefePres_Fin', '''            call Racha_TTQuitar(JefePres_UI[i * 2 + 1])
''', '''            call Racha_TTQuitar(JefePres_UI[i * 2 + 1])
            call s__UIText_show(JefePres_UI[24 + i], false, -1)
            call Racha_TTQuitar(JefePres_UI[24 + i])
''')
en_funcion('JefePres_Poner', '''    local real xb
''', '''    local real xb
    local real yc
''')
en_funcion('JefePres_Poner', '''    if JefePres_Pieza[b + 6] == null then''', '''    // v33p: con jefe C, A y B se abren 180 px y el C baja por el centro (sube al salir).
    if JefePres_Pieza[b + 8] != null then
        set xa = xa + 180.
        set xb = xb - 180.
        if t < 2.98 then
            set yc = -700. * ( 1. - JefePres_Frena((t - 0.50) / 0.15) )
        else
            set yc = -700. * JefePres_Acelera((t - 2.98) / 0.30)
        endif
        call HealthBars__Place(JefePres_Pieza[b + 8], cam, 960. + JefePres_OX[JefePres_NC], JefePres_OY[JefePres_NC] + yc, 264.)
        call Hud_Ver(JefePres_Pieza[b + 8], a > 0)
        call s__UIText_show(JefePres_UI[24 + p], a > 0, cam)
        if a > 0 then
            call Punt_Pos(JefePres_UI[24 + p], 960. - StringLength(JefePres_NomC) * 0.026 * 235., 655., 0.026)
        endif
    endif
    if JefePres_Pieza[b + 6] == null then''')

# ---- Santuario: al cambiar de raza en el tramo 1, los tipos y los jefes que quedan pasan a la raza nueva (antes
# seguían con los de Panda Wars, montados al empezar el mapa).
antes_de('Tramo_Mover', '''// v33p: tipos de comunes y jefes pendientes de la wave a la raza actual (Santuario, tramo 1).
function Tramo_Rehacer takes nothing returns nothing
    local integer k = 0
    local integer i = 0
    local integer s
    loop
        exitwhen k > 9
        set DevWave_Tipo[k] = DevWave_TipoN(k)
        set DevWave_Perfil[k] = DevWave_PerfilN(k)
        set k = k + 1
    endloop
    set JefePres_Raza = Raza
    if Ronda_Wave == 0 or s__Wave_isDestroyed[Ronda_Wave] then
        return
    endif
    loop
        exitwhen i >= s__Wave_slotCount[Ronda_Wave]
        set s = s___Wave_slots[s__Wave_slots[Ronda_Wave] + i]
        if s != 0 and s__WaveSlot_isBoss[s] and s__WaveSlot_killGate[s] > 0 then
            set k = Jefe_NJ() * Ola_Max() - s__WaveSlot_killGate[s]
            set s__WaveSlot_unitId[s] = DevJefe_Id(Jefe_K(k))
            set s__WaveSlot_aiProfileId[s] = DevWave_PerfilJ(Jefe_K(k))
        endif
        set i = i + 1
    endloop
endfunction

''')
en_funcion('Tramo_Mover', '''    set Raza = Raza_DeEsc(Esc_Elegido)
''', '''    set Raza = Raza_DeEsc(Esc_Elegido)
    if Esc_Elegido == 10 then
        call Tramo_Rehacer()
    endif
''')

# ---- final del mapa: directo al cuadro, sin bonos de mapa
cambia('''            call ExecuteFunc("Etapa_Subir")
''', '''            // v33p: sin subir tiers ni arma nueva al cambiar de mapa (se guarda para después).
            if not V33p_SinMapa then
                call ExecuteFunc("Etapa_Subir")
            endif
''')
cambia('''        // v30c: 4 mejoras de la wave 3 antes del cuadro de resultados.
            call Ola_Premiar()
''', '''        // v30c: 4 mejoras de la wave 3 antes del cuadro de resultados.
        // v33p: sin ellas; se cierra la Misión Secreta y sale directo el cuadro.
        if V33p_SinMapa then
            call Mis_Fin()
        else
            call Ola_Premiar()
        endif
''')
en_funcion('Mis_Fin', '''        call ExecuteFunc("Lar_Mapa")
''', '''        // v33p: sin premio ni subida de la misión larga al cambiar de mapa.
        if not V33p_SinMapa then
            call ExecuteFunc("Lar_Mapa")
        endif
''')

# ---- cuadro: rescatados, caídas y MVP
en_funcion('Punt_Calcular', '''        set Punt_Estrellas = IMinBJ(3, Mis_LargaProg * 3 / IMaxBJ(1, Mis_LargaMeta))
''', '''        set Punt_Estrellas = IMinBJ(3, Mis_LargaProg * 3 / IMaxBJ(1, Mis_LargaMeta))
        // v33p: sin estrellas ni perdidos (y sin sus premios): sólo rescatados, caídas y MVP.
        if Punt_SinEst then
            set Punt_Estrellas = 0
            set Punt_Perdidas = 0
        endif
''')
en_funcion('Punt_Preparar', '''        set Punt_Ini[4] = PuntM_Ini + 4. * 0.45 + 0.3
''', '''        set Punt_Ini[4] = PuntM_Ini + 4. * 0.45 + 0.3
        // v33p: sin cuadros de misión.
        if Punt_SinEst then
            set Punt_Ini[4] = PuntM_Ini
            set PuntM_Ini = 1000000.
        endif
''')
en_funcion('Mvp_Preparar', '    set Mvp_Premio = f >= 2\n',
           '    // v33p: el MVP no da mejoras.\n    set Mvp_Premio = f >= 2 and not Punt_SinEst\n')
cambia('''                else
                    call Mvp_Pon(9, "|cff909090Sin recompensa|ncon un solo|njugador.|r")
''', '''                elseif not Punt_SinEst then
                    call Mvp_Pon(9, "|cff909090Sin recompensa|ncon un solo|njugador.|r")
''')
antes_de('PuntX_Hud', '''// v33p: cifra de perdidos del cuadro (vacía sin estrellas).
function Punt_CifraPerd takes integer v returns string
    if Punt_SinEst then
        return ""
    endif
    return I2S(v)
endfunction

''')
en_funcion('Punt_Hud', '''        call Hud_Ver(Punt_Est[p * 6 + k], txt and k < n)
        call Hud_Ver(Punt_Est[p * 6 + 3 + k], txt and k >= n)
''', '''        call Hud_Ver(Punt_Est[p * 6 + k], txt and k < n and not Punt_SinEst)
        call Hud_Ver(Punt_Est[p * 6 + 3 + k], txt and k >= n and not Punt_SinEst)
''')
en_funcion('Punt_Hud', '''s__UIText_text[Punt_TT[p * 16 + 8]], I2S(v), 0.028)''',
           '''s__UIText_text[Punt_TT[p * 16 + 8]], Punt_CifraPerd(v), 0.028)''')

# ---- Disparo básico del color del equipo
cambia('''        call Arm_Bala(w / 7 , ModuloInteger(w, 7) + 1)
''', '''        call Arm_Bala(w / 7 , ModuloInteger(w, 7) + 1)
        // v33p: el Disparo básico (rifle) vuelve al color del jugador: Shot II y su bala ligera de ese color.
        if Arm_ColorEquipo and w / 7 == 2 then
            set Arm_BalaModelo=s__RapidBolt_modelOf(s__RapidPair_color(this) , s__RapidBolt_SHOTS_II)
            set Arm_BalaLigera="BalaLigera\\\\Fus_" + s__RapidBolt_originalColor(s__RapidPair_color(this)) + ".mdx"
        endif
''')

out = src.replace('\n', '\r\n') if crlf else src
Path(sys.argv[2]).write_bytes(out.encode('latin-1'))
print('v33p listo:', Path(sys.argv[2]).name)
