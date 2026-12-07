#!/usr/bin/env python3
"""v30n (04/12/2026), sobre v30m. Ajustes de Leon al ver la v30m (sólo Rush):
- Misión de la wave: 17 s en grande antes de que empiece la wave (la wave arranca al acabar); armas centradas
  si son 2; texto del héroe oculto mientras; palabras clave y progreso en color.
- Armas: MVP +150 %; nombre del tipo de arma (Subfusil, Rifle…) en tarjetas y HUD; mismo daño por segundo en cada
  tier para las 6 armas (el cuchillo no cambia).
- Baraja (cartas del héroe y Evo) 17 s; textos de tarjetas más arriba; iconos delante de los cuadros (380) e
  indicadores del borde delante de todo (330); icono de cada indicador puesto al verse (rescate con barril).
- HUD: panel de vida ×0,65; arma, sobrecarga y dash pequeños a su derecha; rachas 60 más a la derecha; título de
  la wave en la esquina derecha (a la izquierda de las barras de los jefes cuando están).
- Listos: sin los cuadros «?» vacíos; icono del personaje detrás del retrato (se ve aunque el retrato no salga).
Uso: v30n.py ENTRADA_V30M.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'Evo_ElegirC' in src and 'Mis_Previa' not in src and 'Lan_Reg' not in src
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
cambia('real Evo_T0 = -100.\n', '''real Evo_T0 = -100.
// v30n
real Mis_PreT = -100.
boolean Mis_PreHecha = false
integer array Obj_IcoK
''')

# ---------------------------------------------------------------- MVP +150 % y misión previa de 17 s
cambia_en('Mvp_Sortear', 'set Arm_MvpD[p * 7 + l[a]] = 1.35', 'set Arm_MvpD[p * 7 + l[a]] = 1.5')
antes_de('Mis_Tic2', '''
// v30n: la misión de la wave se enseña 17 s antes de que empiece la wave.
function Mis_Previa takes nothing returns boolean
    return TimerGetElapsed(s__RapidPair_clock) - Mis_PreT < 17.
endfunction
''')
cambia_en('Barras_Heroes', 'call SetTextTagVisibility(Barras_Heroe[p], Barras_Visible(u) and not Ola_PremioOn)',
          'call SetTextTagVisibility(Barras_Heroe[p], Barras_Visible(u) and not Ola_PremioOn and not Mis_Previa())')

# Inicio del mapa: Ronda_Lanzar enseña la misión y lanza la wave a los 17 s.
f = funcion('Ronda_Lanzar')
g = f.replace('function Ronda_Lanzar takes', 'function Ronda_LanzarYa takes', 1)
viejo = U('''    // v30i: wave 1 del mapa.
    set Mis_Ola = 1
    call ExecuteFunc("Mis_Empezar")
''')
assert g.count(viejo) == 1
g = g.replace(viejo, U('''    // v30i: wave 1 del mapa (v30n: ya enseñada 17 s antes en el Rush).
    if not Mis_PreHecha then
        set Mis_Ola = 1
        call ExecuteFunc("Mis_Empezar")
    endif
    set Mis_PreHecha = false
    set Mis_T0 = TimerGetElapsed(s__RapidPair_clock)
'''))
src = src.replace(f, g + U('''
function Ronda_LanzarFin takes nothing returns nothing
    call DestroyTimer(GetExpiredTimer())
    call Ronda_LanzarYa()
endfunction

// v30n: en el Rush, la misión de la wave 1 sale 17 s antes de la wave.
function Ronda_Lanzar takes nothing returns nothing
    if Rush_Modo then
        set Mis_Ola = 1
        call ExecuteFunc("Mis_Empezar")
        set Mis_PreHecha = true
        set Mis_PreT = TimerGetElapsed(s__RapidPair_clock)
        call TimerStart(CreateTimer(), 17., false, function Ronda_LanzarFin)
        return
    endif
    call Ronda_LanzarYa()
endfunction
'''))
# Waves 2 y 3: igual.
f = funcion('Ola_Seguir')
g = f.replace('function Ola_Seguir takes', 'function Ola_SeguirYa takes', 1)
viejo = U('''    // v30i: misión, armas MVP y maldiciones de la wave.
    set Mis_Ola = Mis_Ola + 1
    call ExecuteFunc("Mis_Empezar")
''')
assert g.count(viejo) == 1
g = g.replace(viejo, '    set Mis_T0 = TimerGetElapsed(s__RapidPair_clock)\n')
src = src.replace(f, g + U('''
function Ola_SeguirFin takes nothing returns nothing
    call DestroyTimer(GetExpiredTimer())
    call Ola_SeguirYa()
endfunction

// v30n: misión, armas MVP y maldiciones de la wave siguiente; la wave empieza 17 s después.
function Ola_Seguir takes nothing returns nothing
    set Mis_Ola = Mis_Ola + 1
    call ExecuteFunc("Mis_Empezar")
    set Mis_PreT = TimerGetElapsed(s__RapidPair_clock)
    call TimerStart(CreateTimer(), 17., false, function Ola_SeguirFin)
endfunction
'''))

# La presa de la Caza no sale mientras se enseña la misión.
cambia('if Caz_Fase == 1 and now - Mis_T0 >= 8. then', 'if Caz_Fase == 1 and now - Mis_T0 >= 8. and not Mis_Previa() then')

# ---------------------------------------------------------------- baraja 17 s
cambia_en('Premio_Hud', 'if Premio_T[p] >= 8. then', 'if Premio_T[p] >= 17. then')
cambia_en('Premio_Hud', '''    elseif Premio_T[p] > 7.5 then
        set a = RMinBJ(1., (Premio_T[p] - 7.5) / 0.5)''', '''    elseif Premio_T[p] > 16.5 then
        set a = RMinBJ(1., (Premio_T[p] - 16.5) / 0.5)''')
cambia_en('Evo_Hud', 'Premio_T[p] >= 7.5 )', 'Premio_T[p] >= 16.5 )')
cambia_en('Ola_Premiar', 'call TimerStart(CreateTimer(), 8.1, false, function Ola_PremioFin)',
          'call TimerStart(CreateTimer(), 17.1, false, function Ola_PremioFin)')

# ---------------------------------------------------------------- textos de misión con color
for a, b in [('"Rescata a los "', '"|cff8cc8ffRescata|r a los "'),
             ('Los marca un fuego azul."', 'Los marca un |cff5aa0fffuego azul|r."'),
             ('"Recoge "', '"|cff60ff60Recoge|r "'), ('" muestras verdes de Evo', '" |cff60ff60muestras verdes|r de Evo'),
             ('" caídas como mucho', '" |cffff5050caídas|r como mucho'),
             ('"Destruye los "', '"|cffff5050Destruye|r los "'),
             ('Los marca un fuego morado."', 'Los marca un |cffc080fffuego morado|r."'),
             ('"Toma las "', '"|cffffcc00Toma|r las "'), ('quédate 15 s en el círculo', 'quédate |cffffcc0015 s|r en el círculo'),
             ('Las marca un fuego dorado."', 'Las marca un |cffffcc00fuego dorado|r."'),
             ('"Protege el objetivo', '"|cff60ff60Protege|r el objetivo'), ('Lo marca un fuego verde."', 'Lo marca un |cff60ff60fuego verde|r."'),
             ('Lleva un fuego morado. Mátalo antes de 60 s."', 'Lleva un |cffc080fffuego morado|r. |cffff5050Mátalo|r antes de |cffffcc0060 s|r."'),
             ('"Mata a los dos jefes en menos de "', '"|cffff5050Mata a los dos jefes|r en menos de "')]:
    cambia_en('Mis_Texto', a, b)
cambia_en('Mis_Hud', '"|nProgreso: " + Mis_ProgTx() + s, 0.0145)', '"|nProgreso: |cffffcc00" + Mis_ProgTx() + "|r" + s, 0.0145)')
cambia_en('Mis_Hud', '"|n" + Mis_ProgTx() + s, 0.0105)', '"|n|cffffcc00" + Mis_ProgTx() + "|r" + s, 0.0105)')
cambia_en('Mis_Hud', '|nProgreso: " + I2S(Mis_LargaProg) + "/" + I2S(Mis_LargaMeta) + s + "|n|cffa0a0a0Premio', '|nProgreso: |cffffcc00" + I2S(Mis_LargaProg) + "/" + I2S(Mis_LargaMeta) + "|r" + s + "|n|cffa0a0a0Premio')
cambia_en('Mis_Hud', 'Cristales de Evo|n" + I2S(Mis_LargaProg) + "/" + I2S(Mis_LargaMeta) + s, 0.0105)', 'Cristales de Evo|n|cffffcc00" + I2S(Mis_LargaProg) + "/" + I2S(Mis_LargaMeta) + "|r" + s, 0.0105)')
cambia_en('Mis_Hud', 'Recoge " + I2S(Mis_LargaMeta) + " cristales azules', '|cff8cc8ffRecoge|r " + I2S(Mis_LargaMeta) + " |cff8cc8ffcristales azules|r')

# ---------------------------------------------------------------- misiones y armas: 17 s grandes, centradas, más arriba
cambia_en('Mis_Hud', 'set big = ( t >= 0. and t < 12. ) or Premio_Vis[p]', 'set big = Mis_Previa() or Premio_Vis[p]')
cambia_en('Mis_Hud', 'and ( Ronda_Activa or Premio_Vis[p] or ( t >= 0. and t < 12. ) )', 'and ( Ronda_Activa or Premio_Vis[p] or Mis_Previa() )')
cambia_en('Mis_Hud', 'set vis = base and not oc and Ronda_Activa and n > 0 and Mis_Tipo != 0', 'set vis = base and not oc and ( Ronda_Activa or Mis_Previa() ) and n > 0 and Mis_Tipo != 0')
cambia_en('Mis_Hud', '''    if t >= 0. and t < 12. then
        set ArmK_F[p]''', '''    if Mis_Previa() then
        set ArmK_F[p]''')
cambia_en('Mis_Hud', '''                        call Punt_Pos(MisC_TT[p * 3 + k], cx - 210. * f, cy + 1060. * tam * ( ln - 1 ) / 2. + 1., tam)''',
          '''                        if chico then
                            call Punt_Pos(MisC_TT[p * 3 + k], cx - 92., cy + 1060. * tam * ( ln - 1 ) / 2. - 6., tam)
                        else
                            call Punt_Pos(MisC_TT[p * 3 + k], cx - 210. * f, cy + 1060. * tam * ( ln - 1 ) / 2. - 3., tam)
                        endif''')
cambia_en('Mis_Hud', 'call Punt_Pos(MisC_TT[p * 3 + k], cx - 135., cy + 1060. * tam * ( ln - 1 ) / 2. + 1., tam)',
          'call Punt_Pos(MisC_TT[p * 3 + k], cx - 135., cy + 1060. * tam * ( ln - 1 ) / 2. - 6., tam)')
# Armas: 2 tarjetas centradas; nombre del tipo; más arriba; bajo el panel de vida más pequeño.
cambia_en('Mis_Hud', '''        set cx = 960. + ( k - 1 ) * 380. + ( 159. - 960. - ( k - 1 ) * 380. ) * e
        set cy = 480. + ( 166. + 48. * k - 480. ) * e
        set f = 1. - 0.25 * e''', '''        // v30n: con 2 tarjetas, centradas; luego bajo el panel de vida (×0,65).
        if n > 2 then
            set cx = 960. + ( k - 1 ) * 380.
        else
            set cx = 960. + ( k - 0.5 ) * 380.
        endif
        set cx = cx + ( 150. - cx ) * e
        set cy = 480. + ( 150. + 44. * k - 480. ) * e
        set f = 1. - 0.3 * e''')
cambia_en('Mis_Hud', 'call Punt_Pos(ArmK_TT[p * 3 + k], cx - 82. * f, cy + 1060. * tam * ( ln - 1 ) / 2. + 1., tam)',
          'call Punt_Pos(ArmK_TT[p * 3 + k], cx - 82. * f, cy + 1060. * tam * ( ln - 1 ) / 2. - 7., tam)')
cambia_en('Mis_Hud', '"|cffffcc00MVP +135 %|r|n" + Arm_Nombre[c * 7 + IMaxBJ(1, Arm_Tier[p * 7 + c]) - 1]', '"|cffffcc00MVP +150 %|r|n" + Cat_Uno[c]')
cambia_en('Mis_Hud', 'set s = Arm_Nombre[c * 7 + IMaxBJ(1, Arm_Tier[p * 7 + c]) - 1] + ", cuchillo"', 'set s = Cat_Uno[c] + ", cuchillo"')
cambia_en('Mis_Hud', 'set s = s + Arm_Nombre[c * 7 + IMaxBJ(1, Arm_Tier[p * 7 + c]) - 1]', 'set s = s + Cat_Uno[c]')
cambia_en('Mis_Hud', "set n = Mvp_ListaN[p]\n", "set n = Mvp_ListaN[p]\n")  # sanity

# ---------------------------------------------------------------- iconos delante de los cuadros (380)
for nombre, veces in [('Mis_Hud', None), ('Evo_Hud', None)]:
    f = funcion(nombre)
    g = f.replace('64. * 398. / 400.', '64. * 380. / 400.').replace('84. * 398. / 400., 42. * 398. / 400.', '84. * 380. / 400., 42. * 380. / 400.')
    g = g.replace('52. * 398. / 400.', '52. * 380. / 400.')
    g = re.sub(r'(HealthBars__Place\((?:MisC_Ico|Mis_ArmIco|Evo_Ico)\[[^\]]*\], cam, [^\n]*?), 398\.\)', r'\1, 380.)', g)
    assert g != f, nombre
    src = src.replace(f, g)
assert 'MisC_Ico[p * 3 + k], cam, cx - 255. * f, cy, 380.)' in src and 'Evo_Ico[p * 8 + m], cam, cx - 150. * f, cy, 380.)' in src
cambia_en('Evo_Hud', 'cy + 1060. * tam * ( Evo_CLn[m] - 1 ) / 2. + 1., tam)', 'cy + 1060. * tam * ( Evo_CLn[m] - 1 ) / 2. - 7., tam)')

# ---------------------------------------------------------------- indicadores del borde delante de todo (330)
cambia_en('Mis_Hud', 'local real sc = 60. * ( 0.544 / 718.18930543 ) * 397. / ( 2. * 78.54 )', 'local real sc = 60. * ( 0.544 / 718.18930543 ) * 331. / ( 2. * 78.54 )')
cambia_en('Mis_Hud', "Punt_Pieza(p, 40. * 397. / 400., 40. * 397. / 400., 'DMB0')", "Punt_Pieza(p, 40. * 330. / 400., 40. * 330. / 400., 'DMB0')")
cambia_en('Mis_Hud', "Punt_Pieza(p, 36. * 397. / 400., 36. * 397. / 400., 'DMB9')", "Punt_Pieza(p, 36. * 330. / 400., 36. * 330. / 400., 'DMB9')")
cambia_en('Mis_Hud', "Punt_Pieza(p, 48. * 398. / 400., 48. * 398. / 400., 'DMB7')", "Punt_Pieza(p, 48. * 330. / 400., 48. * 330. / 400., 'DMB7')")
for nombre in ('Res_Poner', 'Mst_Poner', 'Caz_Poner'):
    f = funcion(nombre)
    g = f.replace(', 397.)', ', 330.)').replace(', 398.)', ', 331.)')
    g = g.replace('local real sc = 60. * ( 0.544 / 718.18930543 ) * 397. / ( 2. * 78.54 )', 'local real sc = 60. * ( 0.544 / 718.18930543 ) * 331. / ( 2. * 78.54 )')
    g = g.replace('local real s0 = 0.5 * 48. * 398. / 400. * ( 0.544 / 718.18930543 ) * 400.', 'local real s0 = 0.5 * 48. * 330. / 400. * ( 0.544 / 718.18930543 ) * 400.')
    assert g != f, nombre
    src = src.replace(f, g)
# Icono del indicador: se pone cuando el indicador ya se ve (oculto no prende).
cambia_en('Mis_Hud', 'call Ico_Skin(Obj_Ico[p * 6 + k], Obj_IcoTex[p])', 'set Obj_IcoK[p * 6 + k] = 0')
cambia_en('Res_Poner', '''                        call QueueUnitAnimation(Obj_Esf[p * 6 + n], "stand")
                    endif
''', '''                        call QueueUnitAnimation(Obj_Esf[p * 6 + n], "stand")
                    endif
                    // v30n: el icono de la misión, ya visible (oculto no se aplica).
                    if Obj_IcoK[p * 6 + n] != Obj_IcoTex[p] then
                        set Obj_IcoK[p * 6 + n] = Obj_IcoTex[p]
                        call UserInterface_ApplySkin(u, Obj_IcoTex[p])
                    endif
''')

# ---------------------------------------------------------------- panel izquierdo ×0,65; arma, sobrecarga y dash a su derecha
cambia('''                call SetUnitScale(HealthBars__HeroBars[p], 0.8, 0.8, 0.8)
                call SetUnitScale(HealthBars__Icons[p], 0.8, 0.8, 0.8)''', '''                call SetUnitScale(HealthBars__HeroBars[p], 0.65, 0.65, 0.65)
                call SetUnitScale(HealthBars__Icons[p], 0.65, 0.65, 0.65)''')
cambia('( 71.04 - I2R(StringLength(label)) * 3.6 - 960. ) / 728. , ( 420. - 136.9 ) / 390.)',
       '( 62.22 - I2R(StringLength(label)) * 2.925 - 960. ) / 728. , ( 420. - 120.36 ) / 390.)')
cambia('label, 0.0136)', 'label, 0.0112)')
cambia('call Bat_Ancho(Bat_Barra[p], RMaxBJ(1., 1.2528 * pct), 16.96)', 'call Bat_Ancho(Bat_Barra[p], RMaxBJ(1., 1.0179 * pct), 13.78)')
cambia('call Arm_TextoX(Bat_UI[p], s, 0.012, 124.8, 136.1)', 'call Arm_TextoX(Bat_UI[p], s, 0.0105, 105.9, 119.7)')
cambia('call HealthBars__Place(Bat_Barra[p], cam, 126.16 + 0.6264 * pct, 108.9, 385.)', 'call HealthBars__Place(Bat_Barra[p], cam, 107. + 0.50895 * pct, 97.61, 385.)')
cambia_en('Arm_Hud', '''        call HealthBars__Place(Arm_Icono[p], cam, 400., 160., 400.)
        call EvoH_Esc(Arm_Blindaje[p], 165., 20., 0.8)
        call HealthBars__Place(Arm_Blindaje[p], cam, 188.8, 108.9, 400.)
        call HealthBars__Place(Dash_Ico[p], cam, 372., 230., 400.)
''', '''        // v30n: a la derecha del panel de vida (×0,65): icono del arma, nombre del tipo, sobrecarga y dash.
        call EvoH_Esc(Arm_Icono[p], 108., 54., 0.55)
        call HealthBars__Place(Arm_Icono[p], cam, 268., 72., 400.)
        call EvoH_Esc(Arm_Blindaje[p], 165., 20., 0.65)
        call HealthBars__Place(Arm_Blindaje[p], cam, 157.9, 97.61, 400.)
        call EvoH_Esc(Dash_Ico[p], 46., 46., 0.6)
        call HealthBars__Place(Dash_Ico[p], cam, 422., 72., 400.)
''')
cambia_en('Arm_Hud', 'call Arm_TextoX(Arm_NombreUI[p], Arm_Nombre[w] + " " + Arm_TierTexto(Arm_Tier[i]), 0.016, 462., 146.)',
          'call Arm_TextoX(Arm_NombreUI[p], Cat_Uno[c] + " " + Arm_TierTexto(Arm_Tier[i]), 0.0125, 302., 61.)')
cambia_en('Sob_Hud', 'call Bat_Ancho(Sob_Barra[p], RMaxBJ(1., 1.566 * pct), 21.2)', 'call Bat_Ancho(Sob_Barra[p], RMaxBJ(1., 0.8613 * pct), 11.66)')
cambia_en('Sob_Hud', 'call HealthBars__Place(Sob_Marco[p], cam, 544., 176., 400.)', '''call EvoH_Esc(Sob_Marco[p], 165., 20., 0.55)
    call HealthBars__Place(Sob_Marco[p], cam, 347., 86., 400.)''')
cambia_en('Sob_Hud', 'call HealthBars__Place(Sob_Barra[p], cam, 465.7 + 0.783 * pct, 176., 385.)', 'call HealthBars__Place(Sob_Barra[p], cam, 303.94 + 0.43065 * pct, 86., 385.)')
cambia_en('Dash_Hud', 'call s__UIText_setPosition(Dash_CargaUI[p], (402. - 960.) / 728., (420. - 210.) / 390.)',
          'call s__UIText_setPosition(Dash_CargaUI[p], (440. - 960.) / 728., (420. - 64.) / 390.)')
cambia_en('Dash_Hud', '"x" + I2S(n), 0.022)', '"x" + I2S(n), 0.016)')
cambia_en('Dash_Hud', 'call s__UIText_setPosition(Dash_RecUI[p], (402. - 960.) / 728., (420. - 234.) / 390.)',
          'call s__UIText_setPosition(Dash_RecUI[p], (440. - 960.) / 728., (420. - 84.) / 390.)')
cambia_en('Dash_Hud', 'call JefeTx_Texto(Dash_RecUI[p], s__UIText_text[Dash_RecUI[p]], s, 0.015)', 'call JefeTx_Texto(Dash_RecUI[p], s__UIText_text[Dash_RecUI[p]], s, 0.011)')
# Rachas 60 más a la derecha (también las del tutorial, que las imitan).
cambia('set cx = 705. + 420. * ModuloInteger(Racha_CHueco[k], 2)', 'set cx = 765. + 420. * ModuloInteger(Racha_CHueco[k], 2)')
cambia('local real cx= 705. + 420. * ModuloInteger(h, 2)', 'local real cx= 765. + 420. * ModuloInteger(h, 2)')
# Título de la wave a la esquina derecha; con las barras de los jefes, a su izquierda.
cambia_en('Ronda_Hud', '''    local string c
''', '''    local string c
    local real xr = 1890.
''')
cambia_en('Ronda_Hud', '''        if ( Ronda_Descanso and Ronda_Fase != 2''', '''        // v30n: a la esquina derecha, alineado por la derecha; con las barras de los jefes, a su izquierda.
        if JefeBarra_Estado != 0 then
            set xr = 1545.
        endif
        call s__UIText_setPosition(Ronda_Titulo[p], ( xr - StringLength(Ronda_TituloVisto[p]) * 0.017 * 470. - 960. ) / 728., ( 420. - Ronda_TITULO_Y ) / 390.)
        call s__UIText_setPosition(Ronda_Cifra[p], ( xr - StringLength(Ronda_CifraVista[p]) * 0.024 * 470. - 960. ) / 728., ( 420. - Ronda_CIFRA_Y ) / 390.)
        if ( Ronda_Descanso and Ronda_Fase != 2''')

# ---------------------------------------------------------------- daño igual por segundo (Rush): 690 · 990 · 1680 · 2580 · 4130 · 6680 · 10690
DANO = {0: [184, 264, 448, 688, 1101, 1781, 2851], 1: [69, 99, 168, 258, 413, 668, 1069], 2: [86, 124, 210, 322, 516, 835, 1336],
        3: [460, 660, 1120, 1720, 2753, 4453, 7127], 4: [102, 147, 249, 382, 612, 990, 1584], 6: [230, 330, 480, 737, 1032, 1670, 2376]}
lin = '    // v30n: mismo daño por segundo en cada tier para las 6 armas (el cuchillo no cambia; escopeta por perdigón).\n'
for c, v in DANO.items():
    for k, d in enumerate(v):
        lin += f'    set Arm_Dano[{c * 7 + k}] = {d}.\n'
f = funcion('Arm_Datos')
assert f.endswith('endfunction\n')
src = src.replace(f, f[:-len('endfunction\n')] + lin + 'endfunction\n')

# ---------------------------------------------------------------- pantalla de listos: sin «?»; icono detrás del retrato
cambia_en('Lst_Piezas', '''            call SetUnitScale(Lst_Ret[i], 0., 0., 0.)
        else
            set Lst_Q[i] = Cua_Pic(Lst_PX(i), Lst_PY(i), 280., 280., 402., 'DT2O')
        endif''', '''            call SetUnitScale(Lst_Ret[i], 0., 0., 0.)
            // v30n: icono del personaje detrás del retrato (si el retrato no se ve, queda el icono).
            set Lst_Q[i] = Cua_Pic(Lst_PX(i), Lst_PY(i), 176., 176., 420., Pj_IcoDe(GetUnitTypeId(Game_Hero[i])))
        endif''')

out = src.replace('\n', '\r\n') if crlf else src
Path(sys.argv[2]).write_bytes(out.encode('latin-1'))
print('v30n listo')
