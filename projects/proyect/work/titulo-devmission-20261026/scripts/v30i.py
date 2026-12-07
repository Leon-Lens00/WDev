#!/usr/bin/env python3
"""v30i (03/12/2026), sobre v30h.

Arreglos:
- First Blood en cada wave del Rush (3 por mapa; antes una vez por mapa, por Ronda_Numero): va por Racha_OlaId.
- Charla: el retrato queda detrás de un marco ('DCH1', objetos_v30i.py) que le tapa los bordes, como en el diálogo
  inicial; retrato al 92 %, nombre y renglones algo más abajo.
- Muertes: la risa espera a que acabe «perdió su racha»/«rompió su combo» y el insulto entra 1 s después de empezar la
  risa (antes al acabarla).
- Jefes: reciben el 20 % del daño de las técnicas (se les devuelve el 80 % con Jefe_Resiste; las armas, 100 %); su
  vida sube +75 % por jugador (Jefe_JugF y la mejora 'Rdjv' en objetos_v30i.py; antes +35 %).
Nuevo (sólo Rush):
- Armas MVP: al empezar cada wave, por jugador y entre sus armas (no el cuchillo), una al azar hace +135 % (×2,35),
  otra el 100 % y el resto el 50 %; el cuchillo siempre el 100 % (Leon). Se ven en fila bajo el cuadro de misión.
- Misiones: al empezar cada wave baja un cuadro «Misión a completar» (14 s) con la misión de la wave, la misión larga
  del mapa y las armas MVP; después queda un resumen a la izquierda. Wave 1 Rescate (supervivientes en los puntos de
  la tienda con la marca del golem y localizador en el borde), wave 2 Muestras de Evo (las bolsas son muestras), wave
  3 Sin caídas. Misión larga: 20 muestras en el mapa.
- Misión fracasada: 4 cartas malditas (rojas) en lugar de las 4 mejoras, para la wave siguiente (la 3 pasa a la wave 1
  del mapa siguiente). Misión larga fracasada: 2 maldiciones para todo el mapa siguiente (se anuncian en el cuadro).
  En el último mapa no hay maldiciones: cada misión fallida quita una estrella.
- Maldiciones por jugador (16 menos «Recargas lentas», que 1.27b no permite): R/Q/W/E al 25 %, técnica sellada,
  2 armas −40 %, sobrecarga lenta, −25 % velocidad, dash ×2, Sin aliento (no se cura con nada; cajas de vida rojas
  sólo para él), sin maná por bajas, revivir en 45 s, menos luz, sin cajas de munición, recompensa de 2 cartas.
- Resultados: una fila con las 3 misiones y la larga.
Uso: v30i.py ENTRADA_V30H.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'Chat_Agregar' in src and 'Mis_Empezar' not in src and 'Lan_Reg' not in src
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


def funcion(nombre):
    m = re.search(r'^function ' + nombre + r' takes.*?^endfunction\n', src, re.S | re.M)
    assert m, nombre
    return m.group(0)


def cambia_en(nombre, viejo, nuevo):
    global src
    f = funcion(nombre)
    viejo, nuevo = U(viejo), U(nuevo)
    assert f.count(viejo) == 1, (nombre, f.count(viejo), viejo[:120])
    src = src.replace(f, f.replace(viejo, nuevo))


# ---------------------------------------------------------------- globales
cambia('boolean Esc_Final = false\n', '''boolean Esc_Final = false
// v30i: misiones del Rush, armas MVP y maldiciones por jugador.
integer Mis_Tipo = 0
integer Mis_Ola = 0
integer Mis_Estado = 0
integer Mis_Prog = 0
integer Mis_Meta = 0
integer Mis_LargaProg = 0
integer Mis_LargaMeta = 20
integer Mis_LargaRes = 0
integer array Mis_Res
integer Mis_Fallos = 0
integer Mis_Ver = 0
real Mis_T0 = -100.
boolean Mis_Mapa = false
boolean Mis_Datos = false
timer Mis_Reloj = null
boolean array Mis_Ok
boolean array Mis_Vis
boolean array Mis_TrVis
boolean array Mis_RVis
integer array Mis_Visto
integer array Mis_TrVisto
integer array Mis_RVisto
integer array Mis_IcoTipo
integer array Mis_TT
integer array Mis_TrTT
integer array Mis_RTT
unit array Mis_Caja
unit array Mis_Ico
unit array Mis_ArmIco
integer array Mvp_Lista
integer array Mvp_ListaN
real array Arm_MvpD
unit array Res_U
effect array Res_Fx
real array Res_T
integer array Res_K
integer Res_N = 0
unit array Res_Ico
unit array Res_Esf
integer array Mal_Q
integer array Mal_Pend
integer array Mal_Carta
real array Mal_ArmD
real array Mal_VelD
real array Mal_DashD
real array Mal_SobD
integer array Mal_Sello
real array Mal_Vida
boolean array Mal_Codi
boolean Mal_PremioRojo = false
string array Mal_Nom
string array Mal_Des
integer array Mal_DesN
integer array Mal_Tex
string array Mal_LargaTx
''')

# ---------------------------------------------------------------- First Blood por wave
cambia('''    if Ronda_Activa and not Ronda_Descanso and Ronda_Numero != Racha_PrimeraRonda then
        set Racha_PrimeraRonda = Ronda_Numero''', '''    // v30i: una por wave (en el Rush, 3 por mapa; antes por Ronda_Numero, una por mapa).
    if Ronda_Activa and not Ronda_Descanso and Racha_OlaId != Racha_PrimeraRonda then
        set Racha_PrimeraRonda = Racha_OlaId''')
cambia('''call Racha_Poner("|cffff3333FIRST BLOOD|r (Wave " + I2S(Ola_N) + ")"''',
       '''call Racha_Poner("|cffff3333FIRST BLOOD|r (Wave " + I2S(IntegerTertiaryOp(Rush_Modo, Mis_Ola, Ola_N)) + ")"''')

# ---------------------------------------------------------------- risa tras la racha perdida, insulto a 1 s
cambia_en('Mue_Paso', '''    local integer i = 0
    if Mue_Espera > 0. then
        set Mue_Espera = Mue_Espera - 0.05
    elseif Mue_N > 0 then''', '''    local integer i = 0
    local boolean rompe = false
    // v30i: la risa espera a que suene la racha perdida o el combo roto (tipo 4) que siga en la cola.
    loop
        exitwhen i >= Racha_ColaN
        if Racha_ColaTipo[i] == 4 then
            set rompe = true
        endif
        set i = i + 1
    endloop
    set i = 0
    if Mue_Espera > 0. then
        set Mue_Espera = Mue_Espera - 0.05
    elseif Mue_N > 0 and not rompe then''')
cambia('''        set Racha_Espera = Racha_ColaDur[0] + 0.3
        set Racha_ColaN = Racha_ColaN - 1''', '''        set Racha_Espera = Racha_ColaDur[0] + 0.3
        // v30i: la risa de la muerte entra cuando acaba la racha perdida.
        if Racha_ColaTipo[0] == 4 then
            set Mue_Espera = RMaxBJ(Mue_Espera, Racha_ColaDur[0] + 0.3)
        endif
        set Racha_ColaN = Racha_ColaN - 1''')
cambia_en('Racha_Romper', '''        call Mue_Poner(Mue_Risa[k], Mue_RisaD[k], -1)''', '''        // v30i: el insulto entra 1 s después de empezar la risa (Leon: "luego de un segundo ya suena el insulto").
        call Mue_Poner(Mue_Risa[k], 0.8, -1)''')

# ---------------------------------------------------------------- charla: marco delante del retrato
cambia('set Chr_RetS = 108. * (0.302 / 387.73819261)', 'set Chr_RetS = 0.92 * 108. * (0.302 / 387.73819261)')
cambia('unit array Chr_Caja\n', 'unit array Chr_Caja\n// v30i: marco del retrato (DCH1), delante de él.\nunit array Chr_Marco\n')
cambia_en('Chr_Hud', '''        set Chr_Caja[p] = Punt_Pieza(p, 540. * 425. / 400., 170. * 425. / 400., 'DCH0')''',
          '''        set Chr_Caja[p] = Punt_Pieza(p, 540. * 425. / 400., 170. * 425. / 400., 'DCH0')
        set Chr_Marco[p] = Punt_Pieza(p, 540. * 396. / 400., 170. * 396. / 400., 'DCH1')''')
cambia_en('Chr_Hud', '''    call Hud_Ver(Chr_Caja[p], shown)''', '''    call Hud_Ver(Chr_Caja[p], shown)
    call Hud_Ver(Chr_Marco[p], shown)''')
cambia_en('Chr_Hud', '''    call HealthBars__Place(Chr_Caja[p], cam, 1650. + x, 745., 425.)''',
          '''    call HealthBars__Place(Chr_Caja[p], cam, 1650. + x, 745., 425.)
    // v30i: el marco tapa los bordes del retrato (que va a 405 o 418).
    call HealthBars__Place(Chr_Marco[p], cam, 1650. + x, 745., 396.)''')
cambia_en('Chr_Hud', 'call Punt_Pos(Chr_TT[p * 5], 1560. + x, 707., 0.022)',
          'call Punt_Pos(Chr_TT[p * 5], 1560. + x, 717., 0.022)')
cambia_en('Chr_Hud', 'call Punt_Pos(Chr_TT[p * 5 + 1 + k], 1560. + x, 734. + 22. * k, 0.0175)',
          'call Punt_Pos(Chr_TT[p * 5 + 1 + k], 1560. + x, 742. + 21. * k, 0.0175)')

# ---------------------------------------------------------------- jefes
cambia_en('Jefe_JugF', 'return 1. + 0.35 * (IMaxBJ(1, Jefe_JugVida) - 1)', 'return 1. + 0.75 * (IMaxBJ(1, Jefe_JugVida) - 1)')
cambia_en('Mvp_Golpe', '''            set d = RMinBJ(GetEventDamage(), GetWidgetLife(GetTriggerUnit()))''',
          '''            set d = RMinBJ(GetEventDamage(), GetWidgetLife(GetTriggerUnit()))
            // v30i: el jefe recibe el 20 % de lo que no es de armas (Leon); cuenta para el MVP sólo eso.
            if ( GetTriggerUnit() == DevJefe or ( DevJefeB != null and GetTriggerUnit() == DevJefeB ) ) and not Arm_DeArma then
                set d = 0.2 * d
                call Jefe_Resiste(GetTriggerUnit(), 0.8 * GetEventDamage())
            endif''')
cambia_en('Mvp_Golpe', '''            // v27o: las habilidades hacen el 100 % al jefe (antes se le devolvía la mitad con Jefe_Resiste).\n''', '')

# ---------------------------------------------------------------- armas MVP y maldiciones en los cálculos
cambia('        return d * ( 1. + Arm_Calibre[p * 7 + Arm_Cat[p]] )',
       '''        // v30i: arma MVP de la wave (+135 %, 100 % o -50 %) y Armas oxidadas (-40 %).
        return d * ( 1. + Arm_Calibre[p * 7 + Arm_Cat[p]] ) * ( 1. + Arm_MvpD[p * 7 + Arm_Cat[p]] ) * ( 1. + Mal_ArmD[p * 7 + Arm_Cat[p]] )''')
cambia_en('Tec_FacAb', 'return Tec_T6[x] / Tec_Base[x] * Tec_Curva[IMinBJ(7, IMaxBJ(1, Tec_Niv[p * 200 + x]))] * Rush_Fac(p, x)',
          'return Tec_T6[x] / Tec_Base[x] * Tec_Curva[IMinBJ(7, IMaxBJ(1, Tec_Niv[p * 200 + x]))] * Rush_Fac(p, x) * Mal_TecF(p, x)')
cambia_en('Tec_FacAb', 'return (1. + 0.3 * IMaxBJ(0, Tec_Niv[p * 200 + x] - 1)) * Rush_Fac(p, x)',
          'return (1. + 0.3 * IMaxBJ(0, Tec_Niv[p * 200 + x] - 1)) * Rush_Fac(p, x) * Mal_TecF(p, x)')
cambia('set Sob_Calor[i]=Sob_Calor[i] - 0.05 / 5.\n', 'set Sob_Calor[i]=Sob_Calor[i] - 0.05 / 5. * ( 1. - Mal_SobD[p] )\n')
cambia('set Sob_Calor[i]=Sob_Calor[i] - 0.05 / 12.\n', 'set Sob_Calor[i]=Sob_Calor[i] - 0.05 / 12. * ( 1. - Mal_SobD[p] )\n')
cambia('    return RMaxBJ(1., 2. * (1. - Dash_RecRed[p]))', '    return RMaxBJ(1., 2. * (1. - Dash_RecRed[p])) * (1. + Mal_DashD[p])')
cambia('s__GroundMotion_speed[s__RapidPair_motion[Game_Pair[p]]] = 350. + Her_Zancada[p]',
       's__GroundMotion_speed[s__RapidPair_motion[Game_Pair[p]]] = ( 350. + Her_Zancada[p] ) * ( 1. - Mal_VelD[p] )', 4)
cambia_en('Rev_Empezar', '''    set Rev_Resta[p] = 30''', '''    set Rev_Resta[p] = 30
    // v30i: Revivir lento.
    if Mal_Q[p * 20 + 12] > 0 then
        set Rev_Resta[p] = 45
    endif''')
cambia_en('Rev_Empezar', 'call SetTextTagText(Rev_Tx[p], "Revive en 30", 0.024)',
          'call SetTextTagText(Rev_Tx[p], "Revive en " + I2S(Rev_Resta[p]), 0.024)')
cambia_en('Man_Baja', '''    call Man_Dar(k, v, f)
    loop
        exitwhen j > 7
        if j != k and UnitAlive(Game_Hero[j]) and IsUnitInRangeXY(Game_Hero[j], x, y, 1200.) then''', '''    // v30i: Maná seco (esa maldición no da maná por bajas).
    if Mal_Q[k * 20 + 11] <= 0 then
        call Man_Dar(k, v, f)
    endif
    loop
        exitwhen j > 7
        if j != k and Mal_Q[j * 20 + 11] <= 0 and UnitAlive(Game_Hero[j]) and IsUnitInRangeXY(Game_Hero[j], x, y, 1200.) then''')
cambia('''function Luz_NivelDe takes integer p returns integer
    if GetUnitTypeId(Game_Hero[p]) == 0 or Bat_T[p] <= 0. then''', '''function Luz_NivelDe0 takes integer p returns integer
    if GetUnitTypeId(Game_Hero[p]) == 0 or Bat_T[p] <= 0. then''')
cambia('''    return IMinBJ(4, R2I(Bat_T[p] / 2.))
endfunction
''', '''    return IMinBJ(4, R2I(Bat_T[p] / 2.))
endfunction

// v30i: Noche cerrada: dos pasos menos de luz (sin apagarla).
function Luz_NivelDe takes integer p returns integer
    local integer n = Luz_NivelDe0(p)
    if n > 0 and Mal_Q[p * 20 + 13] > 0 then
        return IMaxBJ(0, n - 2)
    endif
    return n
endfunction
''')
cambia_en('Recarga_Cerca', 'if Recarga_On[z] and not Recarga_Usada[p * 100 + z] and IsUnitInRangeXY',
          'if Recarga_On[z] and not Recarga_Usada[p * 100 + z] and Mal_Q[p * 20 + 14] <= 0 and IsUnitInRangeXY')
cambia_en('Recarga_Pintar', '            if Recarga_Usada[p * 100 + z] then',
          '            // v30i: Sin munición: todas rojas para él.\n            if Recarga_Usada[p * 100 + z] or Mal_Q[p * 20 + 14] > 0 then')
cambia_en('Cur_Coger', '''    if Cur_Tipo[i] == 0 then
        set m = GetUnitState(h, UNIT_STATE_MAX_LIFE)''', '''    if Cur_Tipo[i] == 0 then
        // v30i: Sin aliento: no puede coger curaciones.
        if Mal_Q[p * 20 + 10] > 0 then
            set h = null
            set c = null
            return false
        endif
        set m = GetUnitState(h, UNIT_STATE_MAX_LIFE)''')

# ---------------------------------------------------------------- caídas, muestras y fin de wave
cambia('''    if not Ronda_Descanso then
        set Punt_Caidas = Punt_Caidas + 1
        set Punt_CaidasJ[p] = Punt_CaidasJ[p] + 1
    endif''', '''    if not Ronda_Descanso then
        set Punt_Caidas = Punt_Caidas + 1
        set Punt_CaidasJ[p] = Punt_CaidasJ[p] + 1
        // v30i: misión Sin caídas.
        if Rush_Modo and Mis_Tipo == 3 and Mis_Estado == 0 then
            call Mis_Fallar()
        endif
    endif''')
cambia_en('Bolsa_Coger', '''    set Punt_BolsasJ[p] = Punt_BolsasJ[p] + 1''', '''    set Punt_BolsasJ[p] = Punt_BolsasJ[p] + 1
    // v30i: en el Rush las bolsas son muestras de Evo.
    call Mis_Muestra()''')
cambia_en('Bolsa_Coger', '''        call SetTextTagText(t, "Bolsa " + I2S(''', '''        if Rush_Modo then
            call SetTextTagText(t, "+1 muestra de Evo", 0.024)
        else
            call SetTextTagText(t, "Bolsa " + I2S(''')
cambia_en('Bolsa_Coger', ''', 0.024)
        call SetTextTagPos(t, GetUnitX(u), GetUnitY(u), 60.)''', ''', 0.024)
        endif
        call SetTextTagPos(t, GetUnitX(u), GetUnitY(u), 60.)''')
cambia('''    // v30h: empieza la wave siguiente.
    set Racha_OlaId = Racha_OlaId + 1
    call Racha_Sonar("war3mapImported\\\\KZ_LetsGetItOn.mp3")''', '''    // v30h: empieza la wave siguiente.
    set Racha_OlaId = Racha_OlaId + 1
    call Racha_Sonar("war3mapImported\\\\KZ_LetsGetItOn.mp3")
    // v30i: misión, armas MVP y maldiciones de la wave.
    set Mis_Ola = Mis_Ola + 1
    call ExecuteFunc("Mis_Empezar")''')
cambia('''    // v30h: empieza la wave.
    set Racha_OlaId = Racha_OlaId + 1
    call Racha_Sonar("war3mapImported\\\\KZ_LetsGetItOn.mp3")''', '''    // v30h: empieza la wave.
    set Racha_OlaId = Racha_OlaId + 1
    call Racha_Sonar("war3mapImported\\\\KZ_LetsGetItOn.mp3")
    // v30i: wave 1 del mapa.
    set Mis_Ola = 1
    call ExecuteFunc("Mis_Empezar")''')
cambia_en('Ola_Premiar', '''    local integer p = 0
    loop
        exitwhen p > 11
        if Game_On[p] then
            set Premio_P = p
            call ExecuteFunc("RefP_Jug")
        endif
        set p = p + 1
    endloop
    set Premio_Tit = "Ganaste 4 mejoras"''', '''    local integer p = 0
    // v30i: la misión de la wave decide: mejoras o cartas malditas.
    call Mis_Fin()
    loop
        exitwhen p > 11
        if Game_On[p] then
            if Mal_PremioRojo then
                call Mal_Cartas(p)
            else
                set Premio_P = p
                call ExecuteFunc("RefP_Jug")
            endif
        endif
        set p = p + 1
    endloop
    set p = 0
    loop
        exitwhen p > 11
        set Mal_Codi[p] = false
        set p = p + 1
    endloop
    if Mal_PremioRojo then
        set Premio_Tit = "Misión fracasada · Maldiciones para la próxima wave"
    elseif Mis_Res[IMaxBJ(1, IMinBJ(3, Mis_Ola))] == 1 then
        set Premio_Tit = "Misión cumplida · Ganaste 4 mejoras"
    else
        set Premio_Tit = "Ganaste 4 mejoras"
    endif''')
cambia_en('Ola_PremioFin', '''    set Ola_PremioOn = false''', '''    set Ola_PremioOn = false
    set Mal_PremioRojo = false''')
cambia_en('RefP_Jug', '    call Premio_Uno(p, 1, 1)\n', '''    // v30i: Codicia castigada: sólo 2 cartas.
    if Mal_Codi[p] then
        call Mal_Vacia(p, 1)
    else
        call Premio_Uno(p, 1, 1)
    endif
''')
cambia_en('RefP_Jug', '    call Premio_Uno(p, 3, 1)\n', '''    if Mal_Codi[p] then
        call Mal_Vacia(p, 3)
    else
        call Premio_Uno(p, 3, 1)
    endif
''')
cambia_en('Premio_Hud', '''        call JefeTx_Color(Premio_TT[p * 9], s__UIText_text[Premio_TT[p * 9]], 255, 204, 0)''', '''        // v30i: cartas malditas en rojo.
        set a8 = 0
        if GetLocalPlayer() == Player(p) then
            set a8 = 255
        endif
        if Mal_PremioRojo then
            call JefeTx_Color(Premio_TT[p * 9], s__UIText_text[Premio_TT[p * 9]], 255, 80, 80)
        else
            call JefeTx_Color(Premio_TT[p * 9], s__UIText_text[Premio_TT[p * 9]], 255, 204, 0)
        endif
        set k = 0
        loop
            exitwhen k > 3
            if Mal_PremioRojo then
                call SetUnitVertexColor(Premio_Bg[p * 4 + k], 255, 110, 110, a8)
            else
                call SetUnitVertexColor(Premio_Bg[p * 4 + k], 255, 255, 255, a8)
            endif
            set k = k + 1
        endloop''')
cambia_en('Punt_Calcular', '    set Punt_Estrellas = IMinBJ(rb, rc)\n', '''    set Punt_Estrellas = IMinBJ(rb, rc)
    // v30i: en el último mapa cada misión fallida quita una estrella (no hay mapa siguiente para las maldiciones).
    if Rush_Modo and Esc_Final then
        set Punt_Estrellas = IMaxBJ(0, Punt_Estrellas - Mis_Fallos)
    endif
''')
cambia('            call Premio_Hud(p , cam)\n', '            call Premio_Hud(p , cam)\n            call Mis_Hud(p , cam)\n')

# ---------------------------------------------------------------- textos de las maldiciones
MAL = [
    ('Última débil', 'Tu R hace sólo el 25 %\nde su daño.', 'DMA0'),
    ('Q débil', 'Tu Q hace sólo el 25 %\nde su daño.', 'DMA1'),
    ('W débil', 'Tu W hace sólo el 25 %\nde su daño.', 'DMA2'),
    ('E débil', 'Tu E hace sólo el 25 %\nde su daño.', 'DMA3'),
    ('Técnica sellada', 'Una de tus técnicas\nno se puede usar.', 'DMA4'),
    ('Armas oxidadas', 'Dos de tus armas hacen\n-40 % de daño.', 'DMA5'),
    ('Sobrecarga lenta', 'Tus armas se enfrían\na la mitad de velocidad.', 'DMA6'),
    ('Recargas lentas', 'Tus técnicas tardan\nel doble en recargarse.', 'DMA7'),
    ('Piernas pesadas', '-25 % de velocidad\nde movimiento.', 'DMA8'),
    ('Dash torpe', 'El dash tarda el doble\nen recargarse.', 'DMA9'),
    ('Sin aliento', 'No te curas con nada:\nni cajas ni técnicas.', 'DMAA'),
    ('Maná seco', 'Tus bajas no dan\nmaná a la R.', 'DMAB'),
    ('Revivir lento', 'Revives en 45 s\nen vez de 30.', 'DMAC'),
    ('Noche cerrada', 'Tu linterna\nalumbra menos.', 'DMAD'),
    ('Sin munición', 'No puedes usar las\ncajas de munición.', 'DMAE'),
    ('Codicia castigada', 'Tu próxima recompensa\ntrae 2 cartas.', 'DMAF'),
]
datos = []
for m, (n, d, t) in enumerate(MAL):
    dj = d.replace('\n', '\\n')
    datos.append(f'    set Mal_Nom[{m}] = "{n}"\n    set Mal_Des[{m}] = "{dj}"\n    set Mal_DesN[{m}] = {d.count(chr(10)) + 1}\n'
                 f"    set Mal_Tex[{m}] = '{t}'\n")
DATOS = ''.join(datos)

BLOQUE = r'''// ---- v30i: misiones del Rush, armas MVP y maldiciones por jugador ----

// Textos y iconos de las maldiciones (0-15; la 7, Recargas lentas, no sale: 1.27b no deja alargar una recarga).
function Mal_Init takes nothing returns nothing
''' + DATOS + r'''    set Mis_Datos = true
endfunction

function Mal_Hay takes integer p returns boolean
    local integer m = 0
    loop
        exitwhen m > 15
        if Mal_Q[p * 20 + m] > 0 then
            return true
        endif
        set m = m + 1
    endloop
    return false
endfunction

// Factor de daño de la técnica x por las maldiciones R/Q/W/E al 25 %.
function Mal_TecF takes integer p, integer x returns real
    local string k
    if p < 0 or p > 11 then
        return 1.
    endif
    set k = Tec_Tecla[x]
    if ( k == "R" and Mal_Q[p * 20] > 0 ) or ( k == "Q" and Mal_Q[p * 20 + 1] > 0 ) or ( k == "W" and Mal_Q[p * 20 + 2] > 0 ) or ( k == "E" and Mal_Q[p * 20 + 3] > 0 ) then
        return 0.25
    endif
    return 1.
endfunction

function Mal_Tecla takes integer n returns string
    if n == 0 then
        return "Q"
    elseif n == 1 then
        return "W"
    elseif n == 2 then
        return "E"
    endif
    return "R"
endfunction

// Enciende (b) o apaga los efectos que no se leen al momento. Código común.
function Mal_Poner takes integer p, integer m, boolean b returns nothing
    local integer x = 0
    local integer c
    local integer n
    local integer i
    local string k
    if m == 4 then
        if b then
            set Mal_Sello[p] = GetRandomInt(0, 3)
        endif
        set k = Mal_Tecla(Mal_Sello[p])
        loop
            exitwhen x > 199
            if Tec_Puente[x] != 0 and Tec_Tecla[x] == k then
                call SetPlayerAbilityAvailable(Player(p), Tec_Puente[x], not b)
            endif
            set x = x + 1
        endloop
    elseif m == 5 then
        set c = 0
        loop
            exitwhen c > 6
            set Mal_ArmD[p * 7 + c] = 0.
            set c = c + 1
        endloop
        if b then
            set n = 0
            set i = 0
            loop
                exitwhen i > 40 or n >= 2
                set c = GetRandomInt(0, 6)
                if c != 5 and Arm_Tier[p * 7 + c] > 0 and Mal_ArmD[p * 7 + c] == 0. then
                    set Mal_ArmD[p * 7 + c] = -0.4
                    set n = n + 1
                endif
                set i = i + 1
            endloop
        endif
    elseif m == 6 then
        set Mal_SobD[p] = IntegerTertiaryOp(b, 1, 0) * 0.5
    elseif m == 8 then
        set Mal_VelD[p] = IntegerTertiaryOp(b, 1, 0) * 0.25
        if Game_Pair[p] != 0 then
            set s__GroundMotion_speed[s__RapidPair_motion[Game_Pair[p]]] = ( 350. + Her_Zancada[p] ) * ( 1. - Mal_VelD[p] )
        endif
    elseif m == 9 then
        set Mal_DashD[p] = IntegerTertiaryOp(b, 1, 0)
    elseif m == 10 then
        set Mal_Vida[p] = -1.
    elseif m == 14 then
        set x = 0
        loop
            exitwhen x >= Esc_RecN[Esc_Elegido]
            call Recarga_Pintar(p, x)
            set x = x + 1
        endloop
    endif
endfunction

// Sortea n maldiciones nuevas para p (ni activas ni pendientes); duran dur waves desde la siguiente.
// Deja las elegidas en Mal_Carta[p * 4 + k] (k desde base). Código común (GetRandomInt sincronizado).
function Mal_Sortear takes integer p, integer n, integer dur, integer base returns nothing
    local integer k = 0
    local integer m
    local integer i = 0
    loop
        exitwhen k >= n or i > 300
        set m = GetRandomInt(0, 15)
        if m != 7 and Mal_Q[p * 20 + m] <= 0 and Mal_Pend[p * 20 + m] <= 0 then
            set Mal_Pend[p * 20 + m] = dur
            if base + k < 4 then
                set Mal_Carta[p * 4 + base + k] = m
            endif
            set k = k + 1
        endif
        set i = i + 1
    endloop
    loop
        exitwhen k >= n
        if base + k < 4 then
            set Mal_Carta[p * 4 + base + k] = -1
        endif
        set k = k + 1
    endloop
endfunction

// Al empezar la wave: las pendientes pasan a activas.
function Mal_Activar takes nothing returns nothing
    local integer p = 0
    local integer m
    loop
        exitwhen p > 11
        set m = 0
        loop
            exitwhen m > 15
            if Mal_Pend[p * 20 + m] > 0 then
                if Mal_Q[p * 20 + m] <= 0 then
                    set Mal_Q[p * 20 + m] = Mal_Pend[p * 20 + m]
                    call Mal_Poner(p, m, true)
                else
                    set Mal_Q[p * 20 + m] = IMaxBJ(Mal_Q[p * 20 + m], Mal_Pend[p * 20 + m])
                endif
                set Mal_Pend[p * 20 + m] = 0
            endif
            set m = m + 1
        endloop
        set p = p + 1
    endloop
endfunction

// Al acabar la wave: cada activa gasta una wave; la Codicia se guarda para esta recompensa.
function Mal_Gastar takes nothing returns nothing
    local integer p = 0
    local integer m
    loop
        exitwhen p > 11
        set Mal_Codi[p] = Mal_Q[p * 20 + 15] > 0
        set m = 0
        loop
            exitwhen m > 15
            if Mal_Q[p * 20 + m] > 0 then
                set Mal_Q[p * 20 + m] = Mal_Q[p * 20 + m] - 1
                if Mal_Q[p * 20 + m] == 0 then
                    call Mal_Poner(p, m, false)
                endif
            endif
            set m = m + 1
        endloop
        set p = p + 1
    endloop
endfunction

// Una carta del panel de recompensas con la maldición m (o vacía si m < 0).
function Mal_Una takes integer p, integer i, integer m returns nothing
    local integer s = p * 4 + i
    set Premio_X[s] = -1
    if Premio_Ico[s] != null then
        call RemoveUnit(Premio_Ico[s])
        set Premio_Ico[s] = null
    endif
    if Premio_Ico2[s] != null then
        call RemoveUnit(Premio_Ico2[s])
        set Premio_Ico2[s] = null
    endif
    if m < 0 then
        set Premio_Nom[s] = "Sin maldición"
        set Premio_Des[s] = ""
        set Premio_Ln[s] = 1
        set Premio_R[s] = 180
        set Premio_G[s] = 180
        set Premio_B[s] = 180
        return
    endif
    set Premio_Nom[s] = Mal_Nom[m]
    set Premio_Des[s] = Mal_Des[m]
    set Premio_Ln[s] = Mal_DesN[m]
    set Premio_W[s] = 0
    set Premio_R[s] = 255
    set Premio_G[s] = 90
    set Premio_B[s] = 90
    set Premio_Ico[s] = Punt_Pieza(p, 72. * 398. / 400., 72. * 398. / 400., Mal_Tex[m])
endfunction

function Mal_Cartas takes integer p returns nothing
    local integer i = 0
    loop
        exitwhen i > 3
        call Mal_Una(p, i, Mal_Carta[p * 4 + i])
        set i = i + 1
    endloop
    set Premio_T[p] = 0.
    set Premio_Ver[p] = Premio_Ver[p] + 1
    set Premio_On[p] = true
endfunction

// Codicia castigada: la carta i de la recompensa sale vacía.
function Mal_Vacia takes integer p, integer i returns nothing
    local integer s = p * 4 + i
    call Mal_Una(p, i, 15)
    set Premio_Nom[s] = "Sin carta"
    set Premio_Des[s] = "Codicia castigada: esta\nrecompensa trae 2 cartas."
    set Premio_Ln[s] = 2
    set Premio_R[s] = 170
    set Premio_G[s] = 170
    set Premio_B[s] = 170
endfunction

// ---- misiones ----

function Mis_Nombre takes integer t returns string
    if t == 1 then
        return "Rescate"
    elseif t == 2 then
        return "Muestras de Evo"
    elseif t == 3 then
        return "Sin caídas"
    endif
    return ""
endfunction

function Mis_Texto takes integer t returns string
    if t == 1 then
        return "Rescata a los " + I2S(Mis_Meta) + " supervivientes: quédate 2 s\njunto a cada uno. Están donde baja la tienda."
    elseif t == 2 then
        return "Recoge " + I2S(Mis_Meta) + " muestras de Evo: las sueltan\nlos enemigos al morir."
    elseif t == 3 then
        return "Acaba la wave sin que nadie\ndel equipo pierda una vida."
    endif
    return ""
endfunction

function Mis_Cumplir takes nothing returns nothing
    set Mis_Estado = 1
    set Mis_Ver = Mis_Ver + 1
    call Chat_AvisoTodos(6., "|cff60ff60Misión cumplida:|r " + Mis_Nombre(Mis_Tipo))
    call Racha_Sonar("Sound\\Interface\\QuestCompleted.wav")
endfunction

function Mis_Fallar takes nothing returns nothing
    set Mis_Estado = 2
    set Mis_Ver = Mis_Ver + 1
    call Chat_AvisoTodos(6., "|cffff5050Misión fracasada:|r " + Mis_Nombre(Mis_Tipo))
    call Racha_Sonar("Sound\\Interface\\QuestFailed.wav")
endfunction

function Mis_Avanza takes nothing returns nothing
    set Mis_Prog = Mis_Prog + 1
    set Mis_Ver = Mis_Ver + 1
    if Mis_Estado == 0 and Mis_Prog >= Mis_Meta then
        call Mis_Cumplir()
    endif
endfunction

// Desde Bolsa_Coger: una muestra para la misión de la wave y para la larga.
function Mis_Muestra takes nothing returns nothing
    if not Rush_Modo or Mis_Ola < 1 then
        return
    endif
    if Mis_Tipo == 2 then
        call Mis_Avanza()
    endif
    if Mis_LargaRes == 0 then
        set Mis_LargaProg = Mis_LargaProg + 1
        set Mis_Ver = Mis_Ver + 1
        if Mis_LargaProg >= Mis_LargaMeta then
            set Mis_LargaRes = 1
            call Chat_AvisoTodos(6., "|cff60ff60Misión larga cumplida:|r " + I2S(Mis_LargaMeta) + " muestras de Evo")
            call Racha_Sonar("Sound\\Interface\\QuestCompleted.wav")
        endif
    endif
endfunction

function Res_Limpiar takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i > 7
        if Res_U[i] != null then
            call RemoveUnit(Res_U[i])
            set Res_U[i] = null
        endif
        if Res_Fx[i] != null then
            call DestroyEffect(Res_Fx[i])
            set Res_Fx[i] = null
        endif
        set i = i + 1
    endloop
    set Res_N = 0
endfunction

// Supervivientes en puntos de la tienda al azar (no en el del golem si hay de sobra), con la marca del golem encima.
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
            set Res_K[Res_N] = k
            set Res_U[Res_N] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), id, DevTienda_X[k], DevTienda_Y[k], GetRandomReal(0., 360.))
            call SetUnitInvulnerable(Res_U[Res_N], true)
            call UnitAddAbility(Res_U[Res_N], 'Aloc')
            set Res_Fx[Res_N] = AddSpecialEffect("war3mapImported\\FountainOfSouls.mdx", DevTienda_X[k], DevTienda_Y[k])
            set Res_T[Res_N] = 0.
            set Res_N = Res_N + 1
        endif
        set i = i + 1
    endloop
    set Mis_Meta = Res_N
endfunction

// Cada 0,1 s: rescates, Sin aliento (la vida no sube) y cajas de vida rojas para el maldito.
function Mis_Tic takes nothing returns nothing
    local integer i = 0
    local integer p
    local boolean cerca
    local unit h
    local real v
    local boolean rojo
    if Mis_Tipo == 1 and Mis_Estado == 0 then
        loop
            exitwhen i >= Res_N
            if Res_U[i] != null then
                set cerca = false
                set p = 0
                loop
                    exitwhen p > 11 or cerca
                    set h = Game_Hero[p]
                    if Game_On[p] and h != null and UnitAlive(h) and IsUnitInRange(h, Res_U[i], 220.) then
                        set cerca = true
                    endif
                    set p = p + 1
                endloop
                if cerca then
                    set Res_T[i] = Res_T[i] + 0.1
                else
                    set Res_T[i] = RMaxBJ(0., Res_T[i] - 0.05)
                endif
                if Res_T[i] >= 2. then
                    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\Resurrect\\ResurrectTarget.mdl", GetUnitX(Res_U[i]), GetUnitY(Res_U[i])))
                    call RemoveUnit(Res_U[i])
                    set Res_U[i] = null
                    call DestroyEffect(Res_Fx[i])
                    set Res_Fx[i] = null
                    call Mis_Avanza()
                endif
            endif
            set i = i + 1
        endloop
    endif
    set p = 0
    loop
        exitwhen p > 11
        set h = Game_Hero[p]
        if Mal_Q[p * 20 + 10] > 0 and h != null then
            if not UnitAlive(h) then
                set Mal_Vida[p] = -1.
            else
                set v = GetWidgetLife(h)
                if Mal_Vida[p] < 0. or v < Mal_Vida[p] then
                    set Mal_Vida[p] = v
                elseif v > Mal_Vida[p] + 0.01 then
                    call SetWidgetLife(h, Mal_Vida[p])
                endif
            endif
        endif
        set p = p + 1
    endloop
    // Sólo visual, en el cliente del maldito.
    set rojo = Mal_Q[GetPlayerId(GetLocalPlayer()) * 20 + 10] > 0
    set i = 0
    loop
        exitwhen i >= Cur_N
        if Cur_Tipo[i] == 0 and Cur_U[i] != null then
            if rojo then
                call SetUnitVertexColor(Cur_U[i], 255, 60, 60, 255)
            else
                call SetUnitVertexColor(Cur_U[i], 255, 255, 255, 255)
            endif
        endif
        set i = i + 1
    endloop
    set h = null
endfunction

// Armas MVP de p para la wave: una +135 %, otra 100 %, el resto -50 %; el cuchillo (5) siempre 100 %.
function Mvp_Sortear takes integer p returns nothing
    local integer c = 0
    local integer n = 0
    local integer a
    local integer b
    local integer i
    local integer array l
    loop
        exitwhen c > 6
        set Arm_MvpD[p * 7 + c] = 0.
        if c != 5 and Arm_Tier[p * 7 + c] > 0 then
            set l[n] = c
            set n = n + 1
        endif
        set c = c + 1
    endloop
    set Mvp_ListaN[p] = n
    if n == 0 then
        return
    endif
    set a = GetRandomInt(0, n - 1)
    set b = -1
    if n >= 2 then
        set b = GetRandomInt(0, n - 2)
        if b >= a then
            set b = b + 1
        endif
    endif
    set Mvp_Lista[p * 6] = l[a]
    set Arm_MvpD[p * 7 + l[a]] = 1.35
    set c = 1
    if b >= 0 then
        set Mvp_Lista[p * 6 + 1] = l[b]
        set c = 2
    endif
    set i = 0
    loop
        exitwhen i >= n
        if i != a and i != b then
            set Arm_MvpD[p * 7 + l[i]] = -0.5
            set Mvp_Lista[p * 6 + c] = l[i]
            set c = c + 1
        endif
        set i = i + 1
    endloop
endfunction

// Al empezar cada wave del Rush (Mis_Ola ya puesto: 1, 2 o 3).
function Mis_Empezar takes nothing returns nothing
    local integer p = 0
    if not Rush_Modo then
        return
    endif
    if not Mis_Datos then
        call Mal_Init()
    endif
    if Mis_Ola <= 1 then
        set Mis_Ola = 1
        set Mis_LargaProg = 0
        set Mis_LargaRes = 0
        set Mis_Fallos = 0
        set Mis_Res[1] = 0
        set Mis_Res[2] = 0
        set Mis_Res[3] = 0
        set Mis_Mapa = true
    endif
    set Mis_Tipo = IMinBJ(3, Mis_Ola)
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
    endif
    call Mal_Activar()
    loop
        exitwhen p > 11
        if Game_On[p] then
            call Mvp_Sortear(p)
        endif
        set p = p + 1
    endloop
    set Mis_T0 = TimerGetElapsed(s__RapidPair_clock)
    set Mis_Ver = Mis_Ver + 1
    call Racha_Sonar("Sound\\Interface\\QuestNew.wav")
    if Mis_Reloj == null then
        set Mis_Reloj = CreateTimer()
        call TimerStart(Mis_Reloj, 0.1, true, function Mis_Tic)
    endif
endfunction

// Al acabar la wave (Ola_Premiar): cumplida o fracasada, maldiciones y misión larga.
function Mis_Fin takes nothing returns nothing
    local integer p = 0
    local integer m
    local boolean fallo
    set Mal_PremioRojo = false
    if not Rush_Modo or Mis_Tipo == 0 then
        return
    endif
    if Mis_Estado == 0 then
        if Mis_Tipo == 3 or Mis_Prog >= Mis_Meta then
            call Mis_Cumplir()
        else
            call Mis_Fallar()
        endif
    endif
    set Mis_Res[IMinBJ(3, Mis_Ola)] = Mis_Estado
    set fallo = Mis_Estado == 2
    call Res_Limpiar()
    call Mal_Gastar()
    if fallo then
        set Mis_Fallos = Mis_Fallos + 1
        if not Esc_Final then
            set Mal_PremioRojo = true
            loop
                exitwhen p > 11
                if Game_On[p] then
                    call Mal_Sortear(p, 4, 1, 0)
                endif
                set p = p + 1
            endloop
        endif
    endif
    if Mis_Ola >= 3 then
        // El aviso de la maldición del mapa vale sólo para el mapa siguiente al fallo.
        set p = 0
        loop
            exitwhen p > 11
            set Mal_LargaTx[p] = ""
            set p = p + 1
        endloop
        if Mis_LargaRes == 0 then
            set Mis_LargaRes = 2
            set Mis_Fallos = Mis_Fallos + 1
            call Chat_AvisoTodos(6., "|cffff5050Misión larga fracasada:|r " + I2S(Mis_LargaProg) + "/" + I2S(Mis_LargaMeta) + " muestras de Evo")
            if not Esc_Final then
                set p = 0
                loop
                    exitwhen p > 11
                    if Game_On[p] then
                        // Las 2 de la larga no van en las cartas (Mal_Carta de base 4): se anuncian en el cuadro.
                        call Mal_Sortear(p, 2, 3, 4)
                        set m = 0
                        loop
                            exitwhen m > 15
                            if Mal_Pend[p * 20 + m] == 3 then
                                if Mal_LargaTx[p] != "" then
                                    set Mal_LargaTx[p] = Mal_LargaTx[p] + ", "
                                endif
                                set Mal_LargaTx[p] = Mal_LargaTx[p] + Mal_Nom[m]
                            endif
                            set m = m + 1
                        endloop
                    endif
                    set p = p + 1
                endloop
            endif
        endif
    endif
    set Mis_Tipo = 0
    set Mis_Ver = Mis_Ver + 1
endfunction

// ---- HUD (código común; los textos sólo existen en el cliente de cada jugador) ----

function Mis_TxVer takes integer p, integer ui, boolean b, integer cam returns nothing
    if b then
        call Racha_TTCrear(p, ui)
    else
        call s__UIText_show(ui, false, cam)
        call Racha_TTQuitar(ui)
    endif
endfunction

function Mis_Pon takes integer ui, string s, real size, integer r, integer g, integer b returns nothing
    call JefeTx_Texto(ui, s__UIText_text[ui], s, size)
    call JefeTx_Color(ui, s__UIText_text[ui], r, g, b)
endfunction

function Mis_Largo takes string s returns integer
    local integer i = 0
    local integer n = 0
    local integer mx = 0
    loop
        exitwhen i >= StringLength(s)
        if SubString(s, i, i + 1) == "\n" then
            set mx = IMaxBJ(mx, n)
            set n = 0
        else
            set n = n + 1
        endif
        set i = i + 1
    endloop
    return IMaxBJ(mx, n)
endfunction

// Localizadores de los supervivientes en el borde de la pantalla (como Bolsa_Poner).
function Res_Poner takes integer p, integer cam returns nothing
    local integer e
    local integer i = 0
    local integer n = 0
    local real bx
    local real by
    local real dx
    local real dy
    local real dz
    local real r
    local real px
    local real py
    local real t
    local unit u
    if Mis_Tipo == 1 and Ronda_Activa and HealthBars__Visible and Game_On[p] and not Shop_Open[p] and not Cua_Open[p] then
        loop
            exitwhen i >= Res_N or n >= 4
            if Res_U[i] != null then
                set bx = GetUnitX(Res_U[i])
                set by = GetUnitY(Res_U[i])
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
                if not ( px >= 0. and px <= 1920. and py >= 0. and py <= 864. ) then
                    set dx=px - 961.
                    set dy=py - 432.323669
                    set t=1000000.
                    if dx > 0.01 then
                        set t=RMinBJ(t, ( 1863. - 961. ) / dx)
                    elseif dx < - 0.01 then
                        set t=RMinBJ(t, ( 100. - 961. ) / dx)
                    endif
                    if dy > 0.01 then
                        set t=RMinBJ(t, ( 803. - 432.323669 ) / dy)
                    elseif dy < - 0.01 then
                        set t=RMinBJ(t, ( 63. - 432.323669 ) / dy)
                    endif
                    set u = Res_Ico[p * 4 + n]
                    call HealthBars__Place(u , cam , 961. + dx * t , 432.323669 + dy * t , 397.)
                    call HealthBars__Place(Res_Esf[p * 4 + n] , cam , 961. + dx * t , 432.323669 + dy * t , 398.)
                    if IsUnitHidden(u) then
                        call ShowUnit(u, true)
                        call ShowUnit(Res_Esf[p * 4 + n], true)
                        call SetUnitAnimation(Res_Esf[p * 4 + n], "birth")
                        call QueueUnitAnimation(Res_Esf[p * 4 + n], "stand")
                    endif
                    set n = n + 1
                endif
            endif
            set i = i + 1
        endloop
    endif
    loop
        exitwhen n >= 4
        set u = Res_Ico[p * 4 + n]
        if not IsUnitHidden(u) then
            call ShowUnit(u, false)
            call ShowUnit(Res_Esf[p * 4 + n], false)
        endif
        set n = n + 1
    endloop
    set u = null
endfunction

function Mis_Hud takes integer p, integer cam returns nothing
    local boolean base
    local boolean caja
    local boolean tr
    local boolean res
    local real t
    local real a
    local real dy = 0.
    local real cy
    local real ix
    local integer k = 0
    local integer c
    local integer n
    local integer a8 = 0
    local string s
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
            exitwhen k > 3
            set Res_Ico[p * 4 + k] = Punt_Pieza(p, 40. * 397. / 400., 40. * 397. / 400., 'DMB0')
            set Res_Esf[p * 4 + k] = HealthBars__Dummy('ubjb', p)
            call UnitAddAbility(Res_Esf[p * 4 + k], s__Interface_LOCUST_ID)
            call UnitRemoveAbility(Res_Esf[p * 4 + k], s__Interface_LOCUST_ID)
            call SetUnitScale(Res_Esf[p * 4 + k], sc, sc, sc)
            call ShowUnit(Res_Esf[p * 4 + k], false)
            set k = k + 1
        endloop
        set k = 0
        loop
            exitwhen k > 6
            if k != 5 then
                set Mis_ArmIco[p * 7 + k] = Punt_Pieza(p, 84. * 398. / 400., 42. * 398. / 400., Cat_Tex[k])
            endif
            set k = k + 1
        endloop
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
        set Mis_Ico[p] = Punt_Pieza(p, 72. * 398. / 400., 72. * 398. / 400., 'DMB0' + Mis_Tipo - 1)
    endif
    call Hud_Ver(Mis_Caja[p], caja)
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
    // ---- cuadro que baja (0,5 s), se lee 13,5 s y sube (0,5 s)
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
            call Mis_Pon(Mis_TT[p * 12 + 1], Mis_Nombre(Mis_Tipo) + "  (Wave " + I2S(Mis_Ola) + ")", 0.021, 255, 230, 120)
            call Mis_Pon(Mis_TT[p * 12 + 2], Mis_Texto(Mis_Tipo), 0.016, 240, 236, 230)
            call Mis_Pon(Mis_TT[p * 12 + 3], "Misión larga: " + I2S(Mis_LargaMeta) + " muestras de Evo en el mapa  (" + I2S(Mis_LargaProg) + "/" + I2S(Mis_LargaMeta) + ")", 0.017, 140, 210, 255)
            set s = ""
            if Mis_Ola == 1 and Mal_LargaTx[p] != "" then
                set s = "Maldición del mapa: " + Mal_LargaTx[p]
            endif
            call Mis_Pon(Mis_TT[p * 12 + 4], s, 0.016, 255, 90, 90)
            call Mis_Pon(Mis_TT[p * 12 + 5], "Armas de esta wave", 0.018, 255, 204, 0)
            set k = 0
            loop
                exitwhen k > 5
                set s = ""
                if k < Mvp_ListaN[p] then
                    if k == 0 then
                        set s = "|cffffcc00MVP +135 %|r"
                    elseif k == 1 then
                        set s = "100 %"
                    else
                        set s = "|cffa0a0a050 %|r"
                    endif
                endif
                call Mis_Pon(Mis_TT[p * 12 + 6 + k], s, 0.016, 240, 236, 230)
                set k = k + 1
            endloop
        endif
        call HealthBars__Place(Mis_Caja[p], cam, 960., cy, 412.)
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
        call Punt_Pos(Mis_TT[p * 12 + 3], 688., cy + 46., 0.017)
        call Punt_Pos(Mis_TT[p * 12 + 4], 688., cy + 70., 0.016)
        call Punt_Pos(Mis_TT[p * 12 + 5], 960. - 18. * 0.018 * 235., cy + 132., 0.018)
        set n = Mvp_ListaN[p]
        set k = 0
        loop
            exitwhen k >= n
            set c = Mvp_Lista[p * 6 + k]
            set ix = 960. - 55. * (n - 1) + 110. * k
            call HealthBars__Place(Mis_ArmIco[p * 7 + c], cam, ix, cy + 165., 398.)
            if k == 0 then
                call Punt_Pos(Mis_TT[p * 12 + 6 + k], ix - 10. * 0.016 * 235., cy + 197., 0.016)
            elseif k == 1 then
                call Punt_Pos(Mis_TT[p * 12 + 6 + k], ix - 5. * 0.016 * 235., cy + 197., 0.016)
            else
                call Punt_Pos(Mis_TT[p * 12 + 6 + k], ix - 4. * 0.016 * 235., cy + 197., 0.016)
            endif
            set k = k + 1
        endloop
    endif
    // ---- resumen a la izquierda
    if tr then
        if Mis_TrVisto[p] != Mis_Ver then
            set Mis_TrVisto[p] = Mis_Ver
            set s = ""
            if Mis_Tipo != 0 then
                set s = "Wave " + I2S(Mis_Ola) + ": " + Mis_Nombre(Mis_Tipo)
                if Mis_Tipo != 3 then
                    set s = s + " " + I2S(Mis_Prog) + "/" + I2S(Mis_Meta)
                endif
                if Mis_Estado == 1 then
                    set s = s + "  |cff60ff60Cumplida|r"
                elseif Mis_Estado == 2 then
                    set s = s + "  |cffff5050Fracasada|r"
                endif
            endif
            call Mis_Pon(Mis_TrTT[p * 3], s, 0.016, 255, 230, 120)
            set s = "Larga: muestras " + I2S(Mis_LargaProg) + "/" + I2S(Mis_LargaMeta)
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

'''
cambia('function HealthBarsUpdate takes nothing returns nothing\n', BLOQUE + 'function HealthBarsUpdate takes nothing returns nothing\n')

out = src.replace('\n', '\r\n') if crlf else src
Path(sys.argv[2]).write_bytes(out.encode('latin-1'))
print('v30i listo')
