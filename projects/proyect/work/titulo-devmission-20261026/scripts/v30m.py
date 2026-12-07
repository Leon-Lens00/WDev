#!/usr/bin/env python3
"""v30m (04/12/2026), sobre v30l. Sólo en el Rush. Lo que pidió Leon al ver la v30l:
- Evo enemiga: 8 cartas por wave, 2 de cada grupo (daño, parámetros, habilidades y conducta, nuevo, 23 cartas).
  Conducta con valores fijos (no escalan por mapa). Nunca juntas: Pocos pero fuertes con Horda; Explosivos,
  Último aliento y Estallido entre sí. Toda vida en porcentaje sobre Bono_Base (la vida base, sin otras mejoras).
- Tarjetas Evo en una columna a la izquierda, más altas: un texttag con nombre, frase (2 renglones) y valores en
  orden común / élite / jefe, cada clase con su color; cuadro teñido por grupo. Se esconden a la izquierda con la
  presentación del jefe, la charla, los diálogos y los resultados.
- 3 tarjetas de armas (MVP +135 %, Normal 100 % con el cuchillo, Resto 50 %): bajan con las misiones al centro y
  pasan bajo el panel de vida (×0,8). El arma, su sobrecarga y el dash van bajo el indicador de la wave.
- Misiones: 2 cuadros (mapa a la izquierda, wave a la derecha) con el diseño de las cartas; se encogen y se apilan a
  la derecha bajo las barras de los jefes, con la maldición como tercera tarjeta; al acabar la wave vuelven grandes
  arriba. Fuera el cuadro grande de la Evo, los 6 textos MVP y el resumen de la izquierda.
- Pantalla de listos: marco DT3E de la selección y retrato de 176 px, recolocado al mostrarse; mínimo 3 → 5 s.
- Las 4 mejoras del héroe con su tier «(T3)», iconos nativos StatUp (armas) y Skillz (técnicas), sin icono derecho.
- Rescate: texttag con el progreso encima del superviviente.
Uso: v30m.py ENTRADA_V30L.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'Ico_Skin' in src and 'Evo_ElegirC' not in src and 'Lan_Reg' not in src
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
cambia('boolean Mis_Mapa = false\n', '''boolean Mis_Mapa = false
// v30m
string array Evo_Fr
string array Evo_ValTx
integer Evo_TxLn = 0
integer array Evo_BgGr
real array EvoH_F
real Evo_T0 = -100.
real Evo_Ahora = 0.
boolean Evo_Asalto = false
boolean Evo_Lento = false
integer Evo_Presa = -1
integer EvoT_N = 0
timer Evo_Reloj = null
group Evo_TmpG = CreateGroup()
unit array Evo_EsU
real array Evo_EsR
integer Evo_EsN = 0
timer Evo_EsReloj = null
real array Lad_Fin
texttag array Res_TT
unit array MisC_Bg
unit array MisC_Ico
integer array MisC_TT
boolean array MisC_TV
real array MisC_F
integer array MisC_Clave
unit array ArmK_Bg
integer array ArmK_TT
boolean array ArmK_TV
real array ArmK_F
integer array ArmK_Clave
integer array MisC_Ln
integer array ArmK_Ln
''')

# ---------------------------------------------------------------- ayudas de HUD (antes de Bat_Hud y Arm_Hud)
despues_de('Arm_Texto', '''
// v30m: texto del HUD en una X propia (Arm_Texto la tiene fija en 150; el tutorial la sigue usando).
function Arm_TextoX takes integer ui, string s, real size, real x, real y returns nothing
    call s__UIText_setPosition(ui, (x - 960.) / 728., (420. - y) / 390.)
    call JefeTx_Texto(ui, s__UIText_text[ui], s, size)
endfunction

// v30m: escala uniforme f de una pieza hecha con Arm_Foto(wpx, hpx) (misma animación de proporción).
function EvoH_Esc takes unit u, real wpx, real hpx, real f returns nothing
    local real w = wpx * (0.544 / 718.18930543) * 400.
    local real h = hpx * (0.302 / 387.73819261) * 400.
    local real s = 0.5 * RMinBJ(w, h) * f
    call SetUnitScale(u, s, s, s)
endfunction

// v30m: renglones de un texto (|n o salto de línea).
function Evo_Lineas takes string s returns integer
    local integer i = 0
    local integer n = 1
    local integer l = StringLength(s)
    loop
        exitwhen i >= l
        if SubString(s, i, i + 2) == "|n" then
            set n = n + 1
            set i = i + 1
        elseif SubString(s, i, i + 1) == "\\n" then
            set n = n + 1
        endif
        set i = i + 1
    endloop
    return n
endfunction

// v30m: cartas, misiones y armas se apartan con la presentación del jefe, la charla, los diálogos y los resultados.
function EvoH_Oculto takes nothing returns boolean
    return JefePres_Activa or Chr_Fase != 0 or ConversationUI___Active or Dlg_Espera or Punt_T >= 0.
endfunction
''')

# ---------------------------------------------------------------- panel izquierdo: vida ×0,8, arma y dash bajo la wave
cambia('''                call HealthBars__Place(HealthBars__HeroBars[p] , cam , 24. , 48.6 , 400.)
                call HealthBars__Place(HealthBars__Icons[p] , cam , 24. , 48.6 , 401.)
''', '''                // v30m: panel de vida al 80 % (origen arriba a la izquierda).
                call SetUnitScale(HealthBars__HeroBars[p], 0.8, 0.8, 0.8)
                call SetUnitScale(HealthBars__Icons[p], 0.8, 0.8, 0.8)
                call HealthBars__Place(HealthBars__HeroBars[p] , cam , 24. , 48.6 , 400.)
                call HealthBars__Place(HealthBars__Icons[p] , cam , 24. , 48.6 , 401.)
''')
cambia('''( 82.8 - I2R(StringLength(label)) * 4.5 - 960. ) / 728. , ( 420. - 159. ) / 390.)''',
       '''( 71.04 - I2R(StringLength(label)) * 3.6 - 960. ) / 728. , ( 420. - 136.9 ) / 390.)''')
cambia('''call JefeTx_Texto(HealthBars__HeroValues[p], s__UIText_text[HealthBars__HeroValues[p]], label, 0.017)''',
       '''call JefeTx_Texto(HealthBars__HeroValues[p], s__UIText_text[HealthBars__HeroValues[p]], label, 0.0136)''')
cambia('call Bat_Ancho(Bat_Barra[p], RMaxBJ(1., 1.566 * pct), 21.2)', 'call Bat_Ancho(Bat_Barra[p], RMaxBJ(1., 1.2528 * pct), 16.96)')
cambia('call Arm_Texto(Bat_UI[p], s, 0.015, 158.)', 'call Arm_TextoX(Bat_UI[p], s, 0.012, 124.8, 136.1)')
cambia('call HealthBars__Place(Bat_Barra[p], cam, 151.7 + 0.783 * pct, 124., 385.)',
       'call HealthBars__Place(Bat_Barra[p], cam, 126.16 + 0.6264 * pct, 108.9, 385.)')
cambia('call HealthBars__Place(Sob_Marco[p], cam, 230., 211., 400.)', 'call HealthBars__Place(Sob_Marco[p], cam, 544., 176., 400.)')
cambia('call HealthBars__Place(Sob_Barra[p], cam, 151.7 + 0.783 * pct, 211., 385.)',
       'call HealthBars__Place(Sob_Barra[p], cam, 465.7 + 0.783 * pct, 176., 385.)')
cambia_en('Arm_Hud', '''        call HealthBars__Place(Arm_Icono[p], cam, 90., 215., 400.)
        call HealthBars__Place(Arm_Blindaje[p], cam, 230., 124., 400.)
        call HealthBars__Place(Dash_Ico[p], cam, 62., 276., 400.)
''', '''        // v30m: arma, sobrecarga y dash bajo el indicador de la wave; la batería sigue al panel de vida (×0,8).
        call HealthBars__Place(Arm_Icono[p], cam, 400., 160., 400.)
        call EvoH_Esc(Arm_Blindaje[p], 165., 20., 0.8)
        call HealthBars__Place(Arm_Blindaje[p], cam, 188.8, 108.9, 400.)
        call HealthBars__Place(Dash_Ico[p], cam, 372., 230., 400.)
''')
cambia_en('Arm_Hud', 'call Arm_Texto(Arm_NombreUI[p], Arm_Nombre[w] + " " + Arm_TierTexto(Arm_Tier[i]), 0.017, 192.)',
          'call Arm_TextoX(Arm_NombreUI[p], Arm_Nombre[w] + " " + Arm_TierTexto(Arm_Tier[i]), 0.016, 462., 146.)')
cambia_en('Arm_Hud', 'call Arm_Texto(Arm_BalasUI[p], s, 0.024, 222.)', 'call Arm_TextoX(Arm_BalasUI[p], s, 0.024, 462., 200.)')
cambia_en('Dash_Hud', 'call s__UIText_setPosition(Dash_CargaUI[p], (92. - 960.) / 728., (420. - 256.) / 390.)',
          'call s__UIText_setPosition(Dash_CargaUI[p], (402. - 960.) / 728., (420. - 210.) / 390.)')
cambia_en('Dash_Hud', 'call s__UIText_setPosition(Dash_RecUI[p], (92. - 960.) / 728., (420. - 280.) / 390.)',
          'call s__UIText_setPosition(Dash_RecUI[p], (402. - 960.) / 728., (420. - 234.) / 390.)')

# ---------------------------------------------------------------- Evo: datos de las cartas
FR = {0: "Más daño, sobre todo en los comunes.", 1: "Más daño por igual para todos.",
      2: "Mucho más daño en el jefe.", 3: "Más daño en comunes y élites.", 4: "Más daño, sobre todo en el jefe.",
      5: "Mucho más daño en las élites.", 6: "Ganan armadura.", 7: "Más vida máxima, sobre su vida base.",
      8: "Atacan más rápido.", 9: "Corren más rápido.", 10: "Recuperan vida cada segundo.",
      11: "Sus golpes pueden aturdir.", 12: "Sus golpes pueden ser críticos.", 13: "Reciben menos daño por golpe.",
      15: "Sus golpes dañan alrededor.", 16: "Sus golpes ralentizan.", 17: "Sus golpes envenenan y ralentizan."}
HAB = "|cffffa040Élites|r y |cffff6060jefe|r"
COND = [  # (id, nombre, textura, frase, valores)
    (18, "Explosivos", 'DMF0', "Los comunes estallan al morir y dañan a los héroes cercanos.", "|cffffe080Comunes|r · área 220"),
    (19, "Manada", 'DMF1', "Al caer uno, los de alrededor corren más durante 4 s.", "+30 % velocidad · radio 500"),
    (20, "Sanadores", 'DMF2', "Las élites curan a los enemigos cercanos.", "|cffffa040Élites|r: 2 % de vida/s a 450"),
    (21, "Refuerzos", 'DMF3', "Cada élite llega con 2 comunes más.", "+2 |cffffe080comunes|r por |cffffa040élite|r"),
    (22, "Rabia", 'DMF4', "Con menos del 30 % de vida pegan más fuerte.", "+50 % daño"),
    (23, "Escudo", 'DMF5', "Los primeros golpes que reciben no les hacen daño.",
     "|cffffe0802|r / |cffffa0404|r / |cffff60608|r golpes"),
    (24, "Cazadores", 'DMF6', "Van a por el héroe con menos vida.", "|cffffe080Comunes|r y |cffff6060jefe|r"),
    (25, "Ladrones", 'DMF7', "Cada golpe que te dan baja 4 s el tope de tu sobrecarga.", "Sobrecarga ×1,35"),
    (26, "Pocos pero fuertes", 'DY00', "Sale un cuarto de los comunes, mucho más fuertes.", "|cffffe080Comunes|r ×2,5 vida y daño"),
    (27, "Curtidos", 'DY0R', "Los comunes ganan vida y daño.", "|cffffe080+25 %|r vida y daño"),
    (28, "Furia", 'DY02', "Los jefes se enfurecen a media vida.", "|cffff6060+150 %|r vel. ataque, |cffff6060+90 %|r velocidad"),
    (29, "Escolta", 'DY01', "El jefe llega con 6 élites.", "|cffffa0406 élites|r con cada |cffff6060jefe|r"),
    (30, "Ascenso", 'DY0D', "Salen 3 élites más por tipo.", "+3 |cffffa040élites|r por tipo"),
    (31, "Promoción", 'DY0E', "El 30 % de los comunes sale como élite.", "|cffffe08030 %|r: ×2 vida y daño"),
    (32, "Último aliento", 'DY0G', "Élites y jefe estallan al morir.", "|cffffa040Élites|r y |cffff6060jefe|r · área 260"),
    (33, "Estallido", 'DY11', "El 30 % de los enemigos estalla al morir.", "Cualquier clase · área 200"),
    (34, "Veteranos", 'DY0P', "Los 3 tipos más antiguos se refuerzan.", "+90 % vida, +75 % daño"),
    (35, "Horda", 'DY0Q', "La oleada trae muchos más comunes.", "+60 % de unidades"),
    (36, "Marea creciente", 'DY10', "Los que salen pasados 30 s son más fuertes.", "+45 % vida, +30 % daño"),
    (37, "Asalto inicial", 'DY0U', "Los primeros 10 s salen el doble de rápido y corren más.", "Aparición ×2, +45 % velocidad"),
    (38, "Lluvia de flechas", 'DY0S', "Los de distancia atacan más rápido.", "+38 % vel. ataque"),
    (39, "Red de pesca", 'DY0T', "Los tipos nuevos de esta wave atacan y corren más.", "+45 % ataque y velocidad"),
    (40, "Vanguardia", 'DY0Z', "Los cuerpo a cuerpo ganan vida y velocidad.", "+52,5 % vida, +15 % velocidad"),
]
assert [c[0] for c in COND] == list(range(18, 41))
datos = ''
for c, fr in FR.items():
    datos += f'    set Evo_Fr[{c}] = "{fr}"\n'
for c in range(11, 18):
    datos += f'    set Evo_ValTx[{c}] = "{HAB}"\n'
for c, nom, tex, fr, val in COND:
    datos += (f'    set Evo_Nom[{c}] = "{nom}"\n    set Evo_Tex[{c}] = \'{tex}\'\n'
              f'    set Evo_Fr[{c}] = "{fr}"\n    set Evo_ValTx[{c}] = "{val}"\n')
cambia_en('Evo_Init', '    set Evo_Tab = InitHashtable()\n', '    // v30m: frases, valores fijos y el grupo de conducta.\n' + datos +
          '    set Evo_Tab = InitHashtable()\n')

# Sorteo: 2 + 2 + 2 + 2.
despues_de('Evo_Elegir', '''
// v30m: conducta (18-40): 2 cartas que no choquen (Pocos pero fuertes con Horda; Explosivos, Último aliento y
// Estallido entre sí).
function Evo_Choca takes integer a, integer b returns boolean
    if ( a == 26 and b == 35 ) or ( a == 35 and b == 26 ) then
        return true
    endif
    return ( a == 18 or a == 32 or a == 33 ) and ( b == 18 or b == 32 or b == 33 )
endfunction

function Evo_ElegirC takes nothing returns nothing
    local integer a = GetRandomInt(18, 40)
    local integer b = GetRandomInt(18, 39)
    if b >= a then
        set b = b + 1
    endif
    loop
        exitwhen not Evo_Choca(a, b)
        set b = GetRandomInt(18, 39)
        if b >= a then
            set b = b + 1
        endif
    endloop
    set Evo_Carta[Evo_N] = a
    set Evo_Carta[Evo_N + 1] = b
    set Evo_N = Evo_N + 2
endfunction

function Evo_ValC takes integer c, real v returns string
    if v < 0.5 then
        return "0"
    elseif c == 6 or c == 10 then
        return "+" + I2S(R2I(v + 0.5))
    endif
    return "+" + I2S(R2I(v + 0.5)) + " %"
endfunction

// v30m: texto de una tarjeta: nombre (color del grupo), frase (2 renglones) y valores común / élite / jefe.
function Evo_Texto takes integer c, real e returns string
    local string col = "ffc85a"
    local string fr = Chat_Partir(Evo_Fr[c], 40, 0)
    local string val = Evo_ValTx[c]
    local string u = " daño"
    if c <= 5 then
        set col = "ff8070"
    elseif c <= 10 then
        set col = "78beff"
    elseif c <= 17 then
        set col = "c88cff"
    endif
    if c <= 10 then
        if c == 6 then
            set u = " armadura"
        elseif c == 7 then
            set u = " vida"
        elseif c == 8 then
            set u = " vel. ataque"
        elseif c == 9 then
            set u = " velocidad"
        elseif c == 10 then
            set u = " vida/s"
        endif
        set val = "|cffffe080" + Evo_ValC(c, Evo_V[c * 3 + 2] * e) + "|r / |cffffa040" + Evo_ValC(c, Evo_V[c * 3 + 1] * e) + "|r / |cffff6060" + Evo_ValC(c, Evo_V[c * 3] * e) + "|r" + u
    endif
    set Evo_TxLn = 2 + Evo_Lineas(fr)
    return "|cff" + col + Evo_Nom[c] + "|r|n" + fr + "|n" + val
endfunction
''')
cambia_en('Evo_Sortear', '''    call Evo_Elegir(0, 6, 4)
    call Evo_Elegir(6, 5, 2)
    call Evo_Elegir(11, 7, 2)
''', '''    // v30m: 2 de daño, 2 de parámetros, 2 habilidades y 2 de conducta.
    call Evo_Elegir(0, 6, 2)
    call Evo_Elegir(6, 5, 2)
    call Evo_Elegir(11, 7, 2)
    call Evo_ElegirC()
''')
cambia_en('Evo_Sortear', '''    set c = 11
    loop
        exitwhen c > 17
        set Evo_HabOn[c] = false''', '''    set c = 11
    loop
        exitwhen c > 40
        set Evo_HabOn[c] = false''')
cambia_en('Evo_Sortear', '''    set Evo_On = false
    set Evo_Ver = Evo_Ver + 1
''', '''    // v30m: texto de cada tarjeta (nombre, frase y valores).
    set k = 0
    loop
        exitwhen k >= Evo_N
        set Evo_CDes[k] = Evo_Texto(Evo_Carta[k], e)
        set Evo_CLn[k] = Evo_TxLn
        set k = k + 1
    endloop
    call ExecuteFunc("Evo_Arranca")
    set Evo_On = false
    set Evo_Ver = Evo_Ver + 1
''')

despues_de('Evo_Empezar', '''
// v30m: carta c activa (sorteada para esta wave y sin acabar).
function Evo_Hay takes integer c returns boolean
    return Rush_Modo and Evo_N > 0 and Evo_HabOn[c]
endfunction

// Ladrones: 4 s con el tope de la sobrecarga más bajo (el calor sube ×1,35).
function Evo_LadF takes integer p returns real
    if Lad_Fin[p] > TimerGetElapsed(s__RapidPair_clock) then
        return 1.35
    endif
    return 1.
endfunction

// Horda (+60 %) y Pocos pero fuertes (un cuarto) en la cuenta de comunes.
function Evo_Cant takes nothing returns real
    if Evo_Hay(35) then
        return 1.6
    elseif Evo_Hay(26) then
        return 0.25
    endif
    return 1.
endfunction

// Asalto inicial: aparición ×2 los primeros 10 s (Evo_Tic la devuelve).
function Evo_AsaltoK takes nothing returns integer
    set Evo_T0 = TimerGetElapsed(s__RapidPair_clock)
    if Evo_Hay(37) then
        set Evo_Asalto = true
        call ExecuteFunc("Evo_Arranca")
        return 1
    endif
    set Evo_Asalto = false
    return 0
endfunction
''')

# ---------------------------------------------------------------- Evo: tarjetas en columna
reemplaza('Evo_Hud', r'''
function Evo_Hud takes integer p, integer cam returns nothing
    local boolean base
    local boolean dv
    local boolean pv
    local boolean tv
    local boolean tic = false
    local integer k = 0
    local integer m
    local integer c
    local integer g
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
    local real hx
    local real tam = 0.0125
    local sound snd
    if not Rush_Modo then
        return
    endif
    if GetLocalPlayer() == Player(p) then
        set a8 = 255
    endif
    if not Evo_Ok[p] then
        if Evo_N == 0 then
            return
        endif
        loop
            exitwhen k > 7
            // v30m: tarjeta 375 × 70 en la baraja y ×0,8 (300 × 56) en la columna.
            set Evo_Bg[p * 8 + k] = Punt_Pieza(p, 375. * 412. / 400., 70. * 412. / 400., 'DSC0')
            set Evo_BgGr[p * 8 + k] = -1
            set Evo_IcoTex[p * 8 + k] = 0
            set k = k + 1
        endloop
        set k = 0
        loop
            exitwhen k > 8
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
        set Evo_TV[p] = false
        set EvoH_F[p] = 0.
        set Evo_Ok[p] = true
    endif
    // Fases: 0 nada, 1 baraja (con las cartas del héroe), 2 hacia la izquierda (0,6 s), 3 columna de la izquierda.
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
        set k = 0
        loop
            exitwhen k > 7 or k >= Evo_N
            set tex = Evo_Tex[Evo_Carta[k]]
            if Evo_IcoTex[p * 8 + k] != tex then
                if Evo_Ico[p * 8 + k] != null then
                    call RemoveUnit(Evo_Ico[p * 8 + k])
                endif
                set Evo_Ico[p * 8 + k] = Punt_Pieza(p, 52. * 398. / 400., 52. * 398. / 400., tex)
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
    // La columna se esconde a la izquierda (0,35 s) con la presentación del jefe, la charla y los resultados.
    if EvoH_Oculto() and Evo_Fase[p] != 1 then
        set EvoH_F[p] = RMinBJ(1., EvoH_F[p] + 0.01 / 0.35)
    else
        set EvoH_F[p] = RMaxBJ(0., EvoH_F[p] - 0.01 / 0.35)
    endif
    set hx = -420. * EvoH_F[p] * EvoH_F[p]
    set base = HealthBars__Visible and Game_On[p] and not Shop_Open[p] and not Cua_Open[p] and Evo_N > 0
    set dv = base and Evo_Fase[p] == 1 and Premio_Vis[p]
    set pv = base and ( Evo_Fase[p] == 2 or ( Evo_Fase[p] == 3 and not Premio_Vis[p] ) ) and EvoH_F[p] < 0.999
    set tv = dv or ( pv and Evo_Fase[p] == 3 and EvoH_F[p] < 0.02 )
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
        set k = 0
        loop
            exitwhen k > 7
            call Mis_TxVer(p, Evo_TT[p * 12 + k], tv and k < Evo_N, cam)
            set k = k + 1
        endloop
        call Mis_TxVer(p, Evo_TT[p * 12 + 8], tv, cam)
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
    if not dv and not pv then
        return
    endif
    if Evo_Fase[p] != 1 then
        set tam = 0.0105
    endif
    set clave = Evo_Ver * 64 + Evo_Tiro[p] * 4 + Evo_Fase[p]
    if Evo_TxClave[p] != clave then
        set Evo_TxClave[p] = clave
        set k = 0
        loop
            exitwhen k > 7 or k >= Evo_N
            set m = k
            if Evo_Tiro[p] < 13 then
                set m = ModuloInteger(k + Evo_Tiro[p] * 3, Evo_N)
            endif
            call Mis_Pon(Evo_TT[p * 12 + k], Evo_CDes[m], tam, 240, 236, 230)
            // Cuadro teñido por grupo: daño, parámetros, habilidades y conducta.
            set c = Evo_Carta[m]
            set g = 3
            if c <= 5 then
                set g = 0
            elseif c <= 10 then
                set g = 1
            elseif c <= 17 then
                set g = 2
            endif
            if Evo_BgGr[p * 8 + k] != g then
                set Evo_BgGr[p * 8 + k] = g
                if g == 0 then
                    call SetUnitVertexColor(Evo_Bg[p * 8 + k], 255, 120, 110, a8)
                elseif g == 1 then
                    call SetUnitVertexColor(Evo_Bg[p * 8 + k], 120, 190, 255, a8)
                elseif g == 2 then
                    call SetUnitVertexColor(Evo_Bg[p * 8 + k], 200, 140, 255, a8)
                else
                    call SetUnitVertexColor(Evo_Bg[p * 8 + k], 255, 200, 90, a8)
                endif
            endif
            set k = k + 1
        endloop
        if Evo_Fase[p] == 1 then
            call Mis_Pon(Evo_TT[p * 12 + 8], "Evo enemiga de la próxima wave  (|cffffe080común|r / |cffffa040élite|r / |cffff6060jefe|r)", 0.018, 255, 90, 90)
        elseif Evo_On then
            call Mis_Pon(Evo_TT[p * 12 + 8], "Evo enemiga  (|cffffe080común|r / |cffffa040élite|r / |cffff6060jefe|r)", 0.012, 255, 90, 90)
        else
            call Mis_Pon(Evo_TT[p * 12 + 8], "Evo de la próxima wave  (|cffffe080común|r / |cffffa040élite|r / |cffff6060jefe|r)", 0.012, 255, 150, 150)
        endif
    endif
    if Premio_T[p] < 0.5 then
        set a = RMaxBJ(0., 1. - Premio_T[p] / 0.5)
        set dy = 520. * a * a * a
    endif
    // A la derecha de las tarjetas de la súper élite si están.
    if Sup_Fase[p] != 0 then
        set ox = 320.
    endif
    set k = 0
    loop
        exitwhen k > 7 or k >= Evo_N
        set m = k
        if Evo_Tiro[p] < 13 then
            set m = ModuloInteger(k + Evo_Tiro[p] * 3, Evo_N)
        endif
        set x0 = 960. + ( ModuloInteger(k, 4) - 1.5 ) * 390.
        set y0 = 560. + 80. * ( k / 4 )
        set x1 = 174. + ox + hx
        set y1 = 334. + 60. * k
        if dv then
            set cx = x0
            set cy = y0 - dy
            set f = 1.
        elseif Evo_Fase[p] == 2 then
            set t = RMinBJ(1., Evo_T[p] / 0.6)
            set t = 1. - ( 1. - t ) * ( 1. - t )
            set cx = x0 + ( x1 - x0 ) * t
            set cy = y0 + ( y1 - y0 ) * t
            set f = 1. - 0.2 * t
        else
            set cx = x1
            set cy = y1
            set f = 0.8
        endif
        call EvoH_Esc(Evo_Bg[p * 8 + k], 375. * 412. / 400., 70. * 412. / 400., f)
        call HealthBars__Place(Evo_Bg[p * 8 + k], cam, cx, cy, 412.)
        if Evo_Ico[p * 8 + m] != null then
            call EvoH_Esc(Evo_Ico[p * 8 + m], 52. * 398. / 400., 52. * 398. / 400., f)
            call HealthBars__Place(Evo_Ico[p * 8 + m], cam, cx - 150. * f, cy, 398.)
        endif
        if tv then
            call s__UIText_show(Evo_TT[p * 12 + k], true, cam)
            call Punt_Pos(Evo_TT[p * 12 + k], cx - 116. * f, cy + 1060. * tam * ( Evo_CLn[m] - 1 ) / 2. + 1., tam)
        endif
        set k = k + 1
    endloop
    if tv then
        call s__UIText_show(Evo_TT[p * 12 + 8], true, cam)
        if dv then
            call Punt_Pos(Evo_TT[p * 12 + 8], 960. - 60. * 0.018 * 235., 560. - 58. - dy, 0.018)
        else
            call Punt_Pos(Evo_TT[p * 12 + 8], 26. + ox + hx, 300., 0.012)
        endif
    endif
endfunction
''')

# ---------------------------------------------------------------- Evo: efectos al aparecer
reemplaza('Evo_Aparece', r'''
function Evo_Aparece takes nothing returns nothing
    local unit u = GetWaveEventUnit()
    local integer id
    local integer g = 2
    local integer h
    local integer n
    local integer k
    local integer c = 11
    local integer b = 1
    local integer bits = 0
    local integer ats
    local integer ola
    local real vida
    local real dano
    local real vel = 1.
    local real ahora = TimerGetElapsed(s__RapidPair_clock)
    local boolean dist
    if u == null or not Rush_Modo then
        set u = null
        return
    endif
    set id = GetUnitTypeId(u)
    // v30m: registro de la primera wave en que sale cada tipo (Red de pesca), también sin Evo.
    set ola = Etapa_Hechas * 10 + Mis_Ola
    if Evo_Tab == null then
        set Evo_Tab = InitHashtable()
    endif
    if not HaveSavedInteger(Evo_Tab, 1, id) then
        call SaveInteger(Evo_Tab, 1, id, ola)
    endif
    if not Evo_On then
        set u = null
        return
    endif
    if IsWaveEventBoss() or RazaJ_K(id) >= 0 then
        set g = 0
    elseif RazaE_K(id) >= 0 then
        set g = 1
    endif
    set h = GetHandleId(u)
    set dist = IsUnitType(u, UNIT_TYPE_RANGED_ATTACKER)
    set vida = Evo_Vida[g]
    set dano = Evo_Dano[g]
    set ats = Evo_AtS[g]
    if Evo_Vel[g] > 0. then
        set vel = 1. + Evo_Vel[g]
    endif
    // ---- v30m: conducta (vida en % sobre la base; daño sobre el daño base del tipo).
    set k = Mut_Comun(id)
    if g == 2 then
        if Evo_Hay(26) then
            set vida = vida + 1.5
            set dano = dano + 1.5
        endif
        if Evo_Hay(27) then
            set vida = vida + 0.25
            set dano = dano + 0.25
        endif
        if Evo_Hay(31) and GetRandomInt(1, 100) <= 30 then
            set vida = vida + 1.
            set dano = dano + 1.
        endif
        if Evo_Hay(34) and k >= 0 and k < 3 then
            set vida = vida + 0.9
            set dano = dano + 0.75
        endif
    endif
    if Evo_Hay(36) and ahora - Evo_T0 > 30. then
        set vida = vida + 0.45
        set dano = dano + 0.3
    endif
    if Evo_Hay(37) and ahora - Evo_T0 < 10. then
        set vel = vel * 1.45
    endif
    if Evo_Hay(38) and dist then
        set ats = ats + 38
    endif
    if Evo_Hay(39) and g >= 1 and LoadInteger(Evo_Tab, 1, id) == ola then
        set ats = ats + 45
        set vel = vel * 1.45
    endif
    if Evo_Hay(40) and not dist then
        set vida = vida + 0.525
        set vel = vel * 1.15
    endif
    set n = R2I(Mut_DanoBase(id) * dano + 0.5)
    if n > 0 then
        call BM_Add(u, 1, n)
        call SaveInteger(Evo_Tab, h, 0, n)
    endif
    if Evo_Arm[g] > 0 then
        call BM_Add(u, 0, Evo_Arm[g])
        call SaveInteger(Evo_Tab, h, 1, Evo_Arm[g])
    endif
    if ats > 0 then
        call BM_Add(u, 3, ats)
        call SaveInteger(Evo_Tab, h, 2, ats)
    endif
    if Evo_Reg[g] > 0 then
        call BM_Add(u, 2, Evo_Reg[g])
        call SaveInteger(Evo_Tab, h, 3, Evo_Reg[g])
    endif
    if vida > 0. then
        // v30m: sobre la vida base (Bono_Base), no sobre la que ya subieron otras mejoras.
        set n = R2I(Bono_Base(u) * vida + 0.5)
        if n > 0 then
            call BM_VidaMax(u, n)
            call SetWidgetLife(u, GetWidgetLife(u) + n)
            call SaveInteger(Evo_Tab, h, 4, n)
        endif
    endif
    if vel != 1. then
        call Mut_Velocidad(u, vel)
        call SaveReal(Evo_Tab, h, 5, vel)
    endif
    if g <= 1 then
        loop
            exitwhen c > 17
            if Evo_HabOn[c] and GetUnitAbilityLevel(u, Evo_Hab[c]) == 0 then
                call UnitAddAbility(u, Evo_Hab[c])
                set bits = bits + b
            endif
            set b = b * 2
            set c = c + 1
        endloop
        call SaveInteger(Evo_Tab, h, 6, bits)
    endif
    // Marcas para la muerte (Evo_Muere) y el reloj (Evo_Tic).
    if g == 2 and Evo_Hay(18) then
        call SaveInteger(Evo_Tab, h, 20, 1)
    elseif g <= 1 and Evo_Hay(32) then
        call SaveInteger(Evo_Tab, h, 20, 2)
    elseif Evo_Hay(33) and GetRandomInt(1, 100) <= 30 then
        call SaveInteger(Evo_Tab, h, 20, 3)
    endif
    if Evo_Hay(23) then
        if g == 0 then
            call SaveInteger(Evo_Tab, h, 12, 8)
        elseif g == 1 then
            call SaveInteger(Evo_Tab, h, 12, 4)
        else
            call SaveInteger(Evo_Tab, h, 12, 2)
        endif
    endif
    if g == 1 and Evo_Hay(20) then
        call SaveBoolean(Evo_Tab, h, 16, true)
    endif
    if Evo_Hay(22) then
        call SaveBoolean(Evo_Tab, h, 17, true)
    endif
    if g != 1 and Evo_Hay(24) then
        call SaveBoolean(Evo_Tab, h, 15, true)
    endif
    if g == 0 and Evo_Hay(28) then
        call SaveBoolean(Evo_Tab, h, 18, true)
    endif
    // Escolta: 6 élites de un tipo de la wave con cada jefe (repartidas entre los jugadores).
    if g == 0 and Evo_Hay(29) then
        set k = GetRandomInt(0, 9)
        set n = 0
        loop
            exitwhen DevWave_Sort[k] > 0 or n > 9
            set k = ModuloInteger(k + 1, 10)
            set n = n + 1
        endloop
        if DevWave_Sort[k] > 0 then
            call Mut_Elites(k, 990 + k, IMaxBJ(1, ( 6 + DevWave_Jug - 1 ) / DevWave_Jug))
        endif
    endif
    call SaveBoolean(Evo_Tab, h, 9, true)
    call GroupAddUnit(Evo_G, u)
    set u = null
endfunction
''')
cambia_en('Evo_Quitar', '''        if HaveSavedReal(Evo_Tab, h, 5) then
            call Mut_Velocidad(u, 1. / LoadReal(Evo_Tab, h, 5))
        endif
''', '''        if HaveSavedReal(Evo_Tab, h, 5) then
            call Mut_Velocidad(u, 1. / LoadReal(Evo_Tab, h, 5))
        endif
        // v30m: Manada en curso.
        if HaveSavedReal(Evo_Tab, h, 10) then
            call Mut_Velocidad(u, 1. / 1.3)
        endif
''')

# ---------------------------------------------------------------- Evo: muerte, reloj y escudo (antes de Mut_Aparece)
antes_de('Mut_Aparece', r'''
// v30m: explosiones (Explosivos, Último aliento, Estallido) y Manada al morir; antes de Evo_Quitar.
function Evo_Muere takes unit u, boolean ret returns nothing
    local integer h = GetHandleId(u)
    local integer t
    local integer p = 0
    local real x = GetUnitX(u)
    local real y = GetUnitY(u)
    local real r = 200.
    local real dano
    local unit v
    if ret or Evo_Tab == null or not HaveSavedBoolean(Evo_Tab, h, 9) then
        return
    endif
    set t = LoadInteger(Evo_Tab, h, 20)
    if t > 0 then
        if t == 1 then
            set r = 220.
            set dano = 8. + 4. * Rush_Tanda()
        elseif t == 2 then
            set r = 260.
            set dano = 30. + 15. * Rush_Tanda()
            if u == DevJefe or u == DevJefeB then
                set dano = dano * 0.5
            endif
        else
            set dano = 12. + 6. * Rush_Tanda()
        endif
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Other\\Incinerate\\FireLordDeathExplode.mdl", x, y))
        loop
            exitwhen p > 11
            if Game_On[p] and Game_Hero[p] != null and UnitAlive(Game_Hero[p]) and IsUnitInRangeXY(Game_Hero[p], x, y, r) then
                call UnitDamageTarget(u, Game_Hero[p], dano, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_NORMAL, WEAPON_TYPE_WHOKNOWS)
            endif
            set p = p + 1
        endloop
    endif
    if Evo_Hay(19) then
        call GroupEnumUnitsInRange(Evo_TmpG, x, y, 500., null)
        loop
            set v = FirstOfGroup(Evo_TmpG)
            exitwhen v == null
            call GroupRemoveUnit(Evo_TmpG, v)
            if v != u and UnitAlive(v) and IsUnitInGroup(v, Evo_G) and not HaveSavedReal(Evo_Tab, GetHandleId(v), 10) then
                call Mut_Velocidad(v, 1.3)
                call SaveReal(Evo_Tab, GetHandleId(v), 10, TimerGetElapsed(s__RapidPair_clock) + 4.)
            endif
        endloop
    endif
    set v = null
endfunction

function Evo_TicUno takes nothing returns nothing
    local unit u = GetEnumUnit()
    local integer h = GetHandleId(u)
    local integer n
    local real m
    local real r
    local unit v
    if not UnitAlive(u) then
        set u = null
        return
    endif
    if HaveSavedReal(Evo_Tab, h, 10) and Evo_Ahora >= LoadReal(Evo_Tab, h, 10) then
        call Mut_Velocidad(u, 1. / 1.3)
        call RemoveSavedReal(Evo_Tab, h, 10)
    endif
    set m = GetUnitState(u, UNIT_STATE_MAX_LIFE)
    // Rabia: +50 % del daño base al bajar del 30 %.
    if LoadBoolean(Evo_Tab, h, 17) and GetWidgetLife(u) < 0.3 * m then
        call RemoveSavedBoolean(Evo_Tab, h, 17)
        set n = R2I(Mut_DanoBase(GetUnitTypeId(u)) * 0.5 + 0.5)
        if n > 0 then
            call BM_Add(u, 1, n)
            call SaveInteger(Evo_Tab, h, 0, LoadInteger(Evo_Tab, h, 0) + n)
        endif
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Orc\\Bloodlust\\BloodlustTarget.mdl", u, "overhead"))
    endif
    // Furia: los dos jefes a media vida (+150 % vel. de ataque, +90 % velocidad).
    if LoadBoolean(Evo_Tab, h, 18) and GetWidgetLife(u) < 0.5 * m then
        call RemoveSavedBoolean(Evo_Tab, h, 18)
        call BM_Add(u, 3, 150)
        call SaveInteger(Evo_Tab, h, 2, LoadInteger(Evo_Tab, h, 2) + 150)
        call Mut_Velocidad(u, 1.9)
        set r = 1.
        if HaveSavedReal(Evo_Tab, h, 5) then
            set r = LoadReal(Evo_Tab, h, 5)
        endif
        call SaveReal(Evo_Tab, h, 5, r * 1.9)
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Orc\\Bloodlust\\BloodlustTarget.mdl", u, "overhead"))
    endif
    if Evo_Lento then
        // Sanadores: 2 % de vida por segundo a los enemigos a 450.
        if LoadBoolean(Evo_Tab, h, 16) then
            call GroupEnumUnitsInRange(Evo_TmpG, GetUnitX(u), GetUnitY(u), 450., null)
            loop
                set v = FirstOfGroup(Evo_TmpG)
                exitwhen v == null
                call GroupRemoveUnit(Evo_TmpG, v)
                if UnitAlive(v) and IsUnitInGroup(v, Evo_G) and GetWidgetLife(v) < GetUnitState(v, UNIT_STATE_MAX_LIFE) then
                    call SetWidgetLife(v, GetWidgetLife(v) + 0.02 * GetUnitState(v, UNIT_STATE_MAX_LIFE))
                endif
            endloop
            if ModuloInteger(EvoT_N, 8) == 0 then
                call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Human\\Heal\\HealTarget.mdl", u, "origin"))
            endif
        endif
        // Cazadores: siguen al héroe con menos vida.
        if Evo_Presa >= 0 and LoadBoolean(Evo_Tab, h, 15) then
            call SaveInteger(DevWave_HT, h, 1, Evo_Presa)
        endif
    endif
    set u = null
    set v = null
endfunction

function Evo_Tic takes nothing returns nothing
    local integer p = 0
    local real f
    local real mejor = 2.
    set Evo_Ahora = TimerGetElapsed(s__RapidPair_clock)
    // Asalto inicial: pasados 10 s, la aparición vuelve a su ritmo.
    if Evo_Asalto and Evo_Ahora - Evo_T0 >= 10. then
        set Evo_Asalto = false
        if Ronda_Wave != 0 and not s__Wave_isDestroyed[Ronda_Wave] then
            set s__Wave_interval[Ronda_Wave] = s__Wave_interval[Ronda_Wave] * 2.
            if s__Wave_loopTimer[Ronda_Wave] != null then
                call TimerStart(s__Wave_loopTimer[Ronda_Wave], s__Wave_interval[Ronda_Wave], true, function Wave_onTick)
            endif
        endif
    endif
    if not Evo_On or not Rush_Modo then
        return
    endif
    set EvoT_N = EvoT_N + 1
    set Evo_Lento = ModuloInteger(EvoT_N, 4) == 0
    if Evo_Lento then
        set Evo_Presa = -1
        if Evo_Hay(24) then
            loop
                exitwhen p > 11
                if Game_On[p] and Game_Hero[p] != null and UnitAlive(Game_Hero[p]) then
                    set f = GetWidgetLife(Game_Hero[p]) / RMaxBJ(1., GetUnitState(Game_Hero[p], UNIT_STATE_MAX_LIFE))
                    if f < mejor then
                        set mejor = f
                        set Evo_Presa = p
                    endif
                endif
                set p = p + 1
            endloop
        endif
    endif
    call ForGroup(Evo_G, function Evo_TicUno)
endfunction

function Evo_Arranca takes nothing returns nothing
    if Evo_Reloj == null then
        set Evo_Reloj = CreateTimer()
        call TimerStart(Evo_Reloj, 0.25, true, function Evo_Tic)
    endif
endfunction

function Evo_EsFin takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i >= Evo_EsN
        if Evo_EsU[i] != null and UnitAlive(Evo_EsU[i]) then
            call SetWidgetLife(Evo_EsU[i], GetWidgetLife(Evo_EsU[i]) + Evo_EsR[i])
        endif
        set Evo_EsU[i] = null
        set i = i + 1
    endloop
    set Evo_EsN = 0
endfunction

// Escudo: el golpe no hace daño mientras le queden cargas (como Jefe_Resiste, lo que no cabe vuelve tras 0 s).
function Evo_Escudo takes unit u, real d returns boolean
    local integer h = GetHandleId(u)
    local integer n
    local real v
    local real m
    if d <= 0. or Evo_Tab == null or not HaveSavedInteger(Evo_Tab, h, 12) then
        return false
    endif
    set n = LoadInteger(Evo_Tab, h, 12)
    if n <= 1 then
        call RemoveSavedInteger(Evo_Tab, h, 12)
    else
        call SaveInteger(Evo_Tab, h, 12, n - 1)
    endif
    set v = GetWidgetLife(u)
    set m = GetUnitState(u, UNIT_STATE_MAX_LIFE)
    if v + d <= m then
        call SetWidgetLife(u, v + d)
    else
        call SetWidgetLife(u, m)
        if Evo_EsN < 64 then
            set Evo_EsU[Evo_EsN] = u
            set Evo_EsR[Evo_EsN] = v + d - m
            set Evo_EsN = Evo_EsN + 1
        endif
        if Evo_EsReloj == null then
            set Evo_EsReloj = CreateTimer()
        endif
        call TimerStart(Evo_EsReloj, 0., false, function Evo_EsFin)
    endif
    call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Items\\SpellShieldAmulet\\SpellShieldCaster.mdl", u, "origin"))
    return true
endfunction
''')
cambia_en('Mut_Muere', '''    if u != null then
        call Evo_Quitar(u, false)''', '''    if u != null then
        call Evo_Muere(u, WaveEventIsRetired)
        call Evo_Quitar(u, false)''')
cambia_en('Mvp_Golpe', '''        if k >= 0 and k < 8 then
            set d = RMinBJ(GetEventDamage(), GetWidgetLife(GetTriggerUnit()))''', '''        if k >= 0 and k < 8 then
            // v30m: Escudo de la Evo: el golpe no cuenta.
            if Evo_Escudo(GetTriggerUnit(), GetEventDamage()) then
                set s = null
                return
            endif
            set d = RMinBJ(GetEventDamage(), GetWidgetLife(GetTriggerUnit()))''')
cambia_en('Pacto_Dano', '''    local integer p = GetPlayerId(GetOwningPlayer(u))
''', '''    local integer p = GetPlayerId(GetOwningPlayer(u))
    // v30m: Ladrones de la Evo: 4 s con el tope de la sobrecarga más bajo.
    if p >= 0 and p < 12 and s != null and GetEventDamage() > 0. and Evo_Hay(25) and IsUnitEnemy(s, GetOwningPlayer(u)) then
        set Lad_Fin[p] = TimerGetElapsed(s__RapidPair_clock) + 4.
    endif
''')
cambia('Arm_IntJ(p, w) * ( 1. / ( 10. * ( 1. + Sob_Mej[p * 7 + c] ) ) + 1. / 12. )',
       'Arm_IntJ(p, w) * ( 1. / ( 10. * ( 1. + Sob_Mej[p * 7 + c] ) ) + 1. / 12. ) * Evo_LadF(p)')

# Cuentas de la oleada: Horda / Pocos; Asalto; Ascenso y Refuerzos con las élites.
cambia('( 1. + RMinBJ(1., 0.2 * Cua_Activa[11]) )', '( 1. + RMinBJ(1., 0.2 * Cua_Activa[11]) ) * Evo_Cant()', 3)
cambia('/ ( 1 + Cua_Activa[9] ) , n , Ronda_TOTAL)', '/ ( 1 + Cua_Activa[9] + Evo_AsaltoK() ) , n , Ronda_TOTAL)')
cambia_en('DevWave_Elite', '''        if Cua_Activa[4] > 0 then
            set Mut_Cuenta[4] = Mut_Cuenta[4] + 1
            call Mut_Elites(k, 960 + k, Cua_Activa[4])
        endif
''', '''        if Cua_Activa[4] > 0 then
            set Mut_Cuenta[4] = Mut_Cuenta[4] + 1
            call Mut_Elites(k, 960 + k, Cua_Activa[4])
        endif
        // v30m: Evo Ascenso (+3 élites por tipo) y Refuerzos (2 comunes por élite).
        if Evo_Hay(30) then
            call Mut_Elites(k, 970 + k, 3)
        endif
        if Evo_Hay(21) and c > 0 and Ronda_Wave != 0 and not s__Wave_isDestroyed[Ronda_Wave] then
            call WaveUpsertSlotExByPlayer(Ronda_Wave , 980 + k , DevWave_TipoN(k) , 2 * c , false , 9999 , 1 , 99 , - 1 , false , Player(WAVE_DEFAULT_OWNER_MIN) , DevWave_PerfilN(k) , 0 , 0 , 1.)
        endif
''')

antes_de('Mis_Hud', '''
// v30m: texto de un cuadro de misión o de una tarjeta de armas, con sus renglones (para centrarlo).
function MisC_Pon takes integer i, string s, real size returns nothing
    call Mis_Pon(MisC_TT[i], s, size, 240, 236, 230)
    set MisC_Ln[i] = Evo_Lineas(s)
endfunction

function ArmK_Pon takes integer i, string s, real size returns nothing
    call Mis_Pon(ArmK_TT[i], s, size, 240, 236, 230)
    set ArmK_Ln[i] = Evo_Lineas(s)
endfunction
''')

# ---------------------------------------------------------------- misiones: 2 cuadros + maldición, y 3 tarjetas de armas
m = re.search(r'^function Mis_Hud takes.*?\n(    if not Mis_Ok\[p\] then\n.*?)    set base = HealthBars__Visible', src, re.S | re.M)
ini = m.group(1)
for quita in ['''        set Mis_Caja[p] = Punt_Pieza(p, 860. * 412. / 400., 160. * 412. / 400., 'DS1V')
        call SetUnitVertexColor(Mis_Caja[p], 255, 255, 255, a8)
        // v30k: cuadro aparte para la misión larga.
        set Mis_Caja2[p] = Punt_Pieza(p, 860. * 412. / 400., 112. * 412. / 400., 'DS1V')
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
''', '''        set Mis_Vis[p] = false
        set Mis_TrVis[p] = false
''']:
    q = U(quita)
    assert ini.count(q) == 1, quita[:80]
    ini = ini.replace(q, '')
ini = ini.replace(U('''        set Mis_RVis[p] = false
'''), U('''        set Mis_RVis[p] = false
        // v30m: cuadros de misión (mapa, wave, maldición) y tarjetas de armas (MVP, normal, resto).
        set k = 0
        loop
            exitwhen k > 2
            set MisC_Bg[p * 3 + k] = Punt_Pieza(p, 600. * 412. / 400., 130. * 412. / 400., 'DSC0')
            set MisC_TT[p * 3 + k] = s__UIText_createEx(Player(p), 0., 0., 1.)
            call Racha_TTQuitar(MisC_TT[p * 3 + k])
            set MisC_TV[p * 3 + k] = false
            set ArmK_Bg[p * 3 + k] = Punt_Pieza(p, 360. * 412. / 400., 60. * 412. / 400., 'DSC0')
            set ArmK_TT[p * 3 + k] = s__UIText_createEx(Player(p), 0., 0., 1.)
            call Racha_TTQuitar(ArmK_TT[p * 3 + k])
            set ArmK_TV[p * 3 + k] = false
            set k = k + 1
        endloop
        call SetUnitVertexColor(MisC_Bg[p * 3], 140, 200, 255, a8)
        call SetUnitVertexColor(MisC_Bg[p * 3 + 1], 255, 215, 120, a8)
        call SetUnitVertexColor(MisC_Bg[p * 3 + 2], 255, 90, 90, a8)
        call SetUnitVertexColor(ArmK_Bg[p * 3], 255, 205, 80, a8)
        call SetUnitVertexColor(ArmK_Bg[p * 3 + 1], 230, 230, 230, a8)
        call SetUnitVertexColor(ArmK_Bg[p * 3 + 2], 150, 150, 150, a8)
        set MisC_Ico[p * 3] = Punt_Pieza(p, 64. * 398. / 400., 64. * 398. / 400., 'DMB9')
        set MisC_F[p] = 1.
        set ArmK_F[p] = 1.
        set MisC_Clave[p] = -1
        set ArmK_Clave[p] = -1
'''), 1)
assert 'MisC_Bg[p * 3 + k] = Punt' in ini
res = re.search(r'^    // ---- fila del cuadro de resultados.*?^endfunction\n', funcion('Mis_Hud'), re.S | re.M).group(0)
res_body = res[:res.rindex('endfunction')]
tipo = re.search(r'^    if Mis_IcoTipo\[p\] != Mis_Tipo and Mis_Tipo != 0 then\n.*?^    endif\n', funcion('Mis_Hud'), re.S | re.M).group(0)
tipo2 = tipo.replace('''        if Mis_Ico[p] != null then
            call RemoveUnit(Mis_Ico[p])
        endif
        set Mis_Ico[p] = Punt_Pieza(p, 72. * 398. / 400., 72. * 398. / 400., Mis_IcoId(Mis_Tipo))''', '''        if MisC_Ico[p * 3 + 1] != null then
            call RemoveUnit(MisC_Ico[p * 3 + 1])
        endif
        set MisC_Ico[p * 3 + 1] = Punt_Pieza(p, 64. * 398. / 400., 64. * 398. / 400., Mis_IcoId(Mis_Tipo))''')
assert tipo2 != tipo
reemplaza('Mis_Hud', '''
function Mis_Hud takes integer p, integer cam returns nothing
    local boolean base
    local boolean oc
    local boolean res
    local boolean vis
    local boolean big
    local boolean ver
    local boolean txt
    local boolean chico
    local real t
    local real a
    local real dy = 0.
    local real e
    local real cx
    local real cy
    local real f
    local real bx
    local real by
    local real sx
    local real sy
    local real tam
    local integer k = 0
    local integer c
    local integer n
    local integer ln
    local integer a8 = 0
    local integer clave
    local string s
    local string nom
    local real sc = 60. * ( 0.544 / 718.18930543 ) * 397. / ( 2. * 78.54 )
    if not Rush_Modo then
        return
    endif
''' + ini + '''    set base = HealthBars__Visible and Game_On[p] and not Shop_Open[p] and not Cua_Open[p]
    set oc = EvoH_Oculto()
    set t = TimerGetElapsed(s__RapidPair_clock) - Mis_T0
    set res = Punt_Visible(p) and Punt_T >= 0.25 and Mis_Mapa
    if res != Mis_RVis[p] then
        set Mis_RVis[p] = res
        call Mis_TxVer(p, Mis_RTT[p], res, cam)
        set Mis_RVisto[p] = -1
    endif
''' + tipo2 + res_body + '''    call Res_Poner(p, cam)
    call Caz_Poner(p, cam)
    call Mst_Poner(p, cam)
    // ---- v30m: cuadros de misión: grandes arriba al empezar (12 s) y al acabar la wave; si no, pequeños a la derecha.
    set big = ( t >= 0. and t < 12. ) or Premio_Vis[p]
    set vis = base and not oc and Mis_Tipo != 0 and ( Ronda_Activa or Premio_Vis[p] or ( t >= 0. and t < 12. ) )
    if big then
        set MisC_F[p] = RMaxBJ(0., MisC_F[p] - 0.01 / 0.6)
    else
        set MisC_F[p] = RMinBJ(1., MisC_F[p] + 0.01 / 0.6)
    endif
    set e = MisC_F[p] * MisC_F[p] * ( 3. - 2. * MisC_F[p] )
    set chico = e > 0.5
    set clave = Mis_Ver * 8 + Mis_Ola * 2
    if chico then
        set clave = clave + 1
    endif
    set k = 0
    loop
        exitwhen k > 2
        if k == 2 then
            set ver = vis and Mal_Hay(p) and Ronda_Activa and e > 0.98
        else
            set ver = vis
        endif
        set txt = ver and ( e < 0.02 or e > 0.98 )
        if txt != MisC_TV[p * 3 + k] then
            set MisC_TV[p * 3 + k] = txt
            call Mis_TxVer(p, MisC_TT[p * 3 + k], txt, cam)
            set MisC_Clave[p] = -1
        endif
        call Hud_Ver(MisC_Bg[p * 3 + k], ver)
        if MisC_Ico[p * 3 + k] != null then
            call Hud_Ver(MisC_Ico[p * 3 + k], ver)
        endif
        set k = k + 1
    endloop
    if vis then
        if MisC_Clave[p] != clave then
            set MisC_Clave[p] = clave
            set s = ""
            if Mis_LargaRes == 1 then
                set s = "  |cff60ff60Cumplida|r"
            elseif Mis_LargaRes == 2 then
                set s = "  |cffff5050Fracasada|r"
            endif
            if chico then
                call MisC_Pon(p * 3, "|cff8cc8ffMapa:|r Cristales de Evo|n" + I2S(Mis_LargaProg) + "/" + I2S(Mis_LargaMeta) + s, 0.0105)
            else
                set nom = "|cff8cc8ffMisión principal del mapa|r|nCristales de Evo|nRecoge " + I2S(Mis_LargaMeta) + " cristales azules que sueltan los enemigos.|nProgreso: " + I2S(Mis_LargaProg) + "/" + I2S(Mis_LargaMeta) + s + "|n|cffa0a0a0Premio: 2 mejoras del héroe para el resto del Rush|r"
                if Mis_Ola == 1 and Mal_LargaTx[p] != "" then
                    set nom = nom + "|n|cffff5050Maldición del mapa: " + Mal_LargaTx[p] + "|r"
                endif
                call MisC_Pon(p * 3, nom, 0.0145)
            endif
            set s = ""
            if Mis_Estado == 1 then
                set s = "  |cff60ff60Cumplida|r"
            elseif Mis_Estado == 2 then
                set s = "  |cffff5050Fracasada|r"
            endif
            if chico then
                call MisC_Pon(p * 3 + 1, "|cffffcc00Wave " + I2S(Mis_Ola) + ":|r " + Mis_Nombre(Mis_Tipo) + "|n" + Mis_ProgTx() + s, 0.0105)
            else
                set nom = Mis_Nombre(Mis_Tipo)
                if nom != Mis_Clase(Mis_Tipo) then
                    set nom = nom + "  (" + Mis_Clase(Mis_Tipo) + ")"
                endif
                call MisC_Pon(p * 3 + 1, "|cffffcc00Misión de la wave " + I2S(Mis_Ola) + "|r|n" + nom + "|n" + Chat_Partir(Mis_Texto(Mis_Tipo), 64, 0) + "|nProgreso: " + Mis_ProgTx() + s, 0.0145)
            endif
            set s = ""
            set k = 0
            loop
                exitwhen k > 15
                if Mal_Q[p * 20 + k] > 0 then
                    if s != "" then
                        set s = s + ", "
                    endif
                    set s = s + Mal_Nom[k]
                endif
                set k = k + 1
            endloop
            call MisC_Pon(p * 3 + 2, "|cffff5050Maldito:|r " + Chat_Partir(s, 44, 0), 0.0105)
        endif
        set k = 0
        loop
            exitwhen k > 2
            if k == 0 then
                set bx = 640.
            else
                set bx = 1280.
            endif
            set by = 335.
            if Premio_Vis[p] then
                set by = 120.
            endif
            set sx = 1740.
            set sy = 316. + 72. * k
            if k == 2 then
                set cx = sx
                set cy = sy
                set f = 0.5
            else
                set cx = bx + ( sx - bx ) * e
                set cy = by + ( sy - by ) * e
                set f = 1. - 0.5 * e
            endif
            if k < 2 or ( Mal_Hay(p) and Ronda_Activa and e > 0.98 ) then
                call EvoH_Esc(MisC_Bg[p * 3 + k], 600. * 412. / 400., 130. * 412. / 400., f)
                call HealthBars__Place(MisC_Bg[p * 3 + k], cam, cx, cy, 412.)
                if MisC_Ico[p * 3 + k] != null then
                    call EvoH_Esc(MisC_Ico[p * 3 + k], 64. * 398. / 400., 64. * 398. / 400., f)
                    call HealthBars__Place(MisC_Ico[p * 3 + k], cam, cx - 255. * f, cy, 398.)
                endif
                if MisC_TV[p * 3 + k] then
                    set tam = 0.0145
                    if chico or k == 2 then
                        set tam = 0.0105
                    endif
                    set ln = MisC_Ln[p * 3 + k]
                    call s__UIText_show(MisC_TT[p * 3 + k], true, cam)
                    if k == 2 then
                        call Punt_Pos(MisC_TT[p * 3 + k], cx - 135., cy + 1060. * tam * ( ln - 1 ) / 2. + 1., tam)
                    else
                        call Punt_Pos(MisC_TT[p * 3 + k], cx - 210. * f, cy + 1060. * tam * ( ln - 1 ) / 2. + 1., tam)
                    endif
                endif
            endif
            set k = k + 1
        endloop
    endif
    // ---- v30m: 3 tarjetas de armas (MVP +135 %, normal 100 % con el cuchillo, resto 50 %): grandes en el centro al
    // empezar la wave y luego bajo el panel de vida.
    set n = Mvp_ListaN[p]
    set vis = base and not oc and Ronda_Activa and n > 0 and Mis_Tipo != 0
    if t >= 0. and t < 12. then
        set ArmK_F[p] = RMaxBJ(0., ArmK_F[p] - 0.01 / 0.6)
    else
        set ArmK_F[p] = RMinBJ(1., ArmK_F[p] + 0.01 / 0.6)
    endif
    set e = ArmK_F[p] * ArmK_F[p] * ( 3. - 2. * ArmK_F[p] )
    set chico = e > 0.5
    set clave = ( Mis_Ver * 8 + n ) * 2
    if chico then
        set clave = clave + 1
    endif
    set k = 0
    loop
        exitwhen k > 2
        set ver = vis and ( k < 2 or n > 2 )
        set txt = ver and ( e < 0.02 or e > 0.98 )
        if txt != ArmK_TV[p * 3 + k] then
            set ArmK_TV[p * 3 + k] = txt
            call Mis_TxVer(p, ArmK_TT[p * 3 + k], txt, cam)
            set ArmK_Clave[p] = -1
        endif
        call Hud_Ver(ArmK_Bg[p * 3 + k], ver)
        set k = k + 1
    endloop
    // Iconos: el primer arma de cada tarjeta; las demás, ocultas.
    set k = 0
    loop
        exitwhen k > 6
        if k != 5 then
            set c = 0
            set ver = false
            loop
                exitwhen c > 2 or ver
                if vis and c < n and Mvp_Lista[p * 6 + c] == k then
                    set ver = true
                endif
                set c = c + 1
            endloop
            call Hud_Ver(Mis_ArmIco[p * 7 + k], ver)
        endif
        set k = k + 1
    endloop
    if not vis then
        return
    endif
    set tam = 0.0135
    if chico then
        set tam = 0.0105
    endif
    if ArmK_Clave[p] != clave then
        set ArmK_Clave[p] = clave
        set c = Mvp_Lista[p * 6]
        call ArmK_Pon(p * 3, "|cffffcc00MVP +135 %|r|n" + Arm_Nombre[c * 7 + IMaxBJ(1, Arm_Tier[p * 7 + c]) - 1], tam)
        set s = "Cuchillo"
        if n > 1 then
            set c = Mvp_Lista[p * 6 + 1]
            set s = Arm_Nombre[c * 7 + IMaxBJ(1, Arm_Tier[p * 7 + c]) - 1] + ", cuchillo"
        endif
        call ArmK_Pon(p * 3 + 1, "|cffe8e8e8Normal 100 %|r|n" + s, tam)
        set s = ""
        set k = 2
        loop
            exitwhen k >= n
            set c = Mvp_Lista[p * 6 + k]
            if s != "" then
                set s = s + ", "
            endif
            set s = s + Arm_Nombre[c * 7 + IMaxBJ(1, Arm_Tier[p * 7 + c]) - 1]
            set k = k + 1
        endloop
        call ArmK_Pon(p * 3 + 2, "|cffa0a0a0Resto 50 %|r|n" + Chat_Partir(s, 40, 0), tam)
    endif
    set k = 0
    loop
        exitwhen k > 2 or ( k == 2 and n <= 2 )
        set cx = 960. + ( k - 1 ) * 380. + ( 159. - 960. - ( k - 1 ) * 380. ) * e
        set cy = 480. + ( 166. + 48. * k - 480. ) * e
        set f = 1. - 0.25 * e
        call EvoH_Esc(ArmK_Bg[p * 3 + k], 360. * 412. / 400., 60. * 412. / 400., f)
        call HealthBars__Place(ArmK_Bg[p * 3 + k], cam, cx, cy, 412.)
        if k < n then
            set c = Mvp_Lista[p * 6 + k]
            call EvoH_Esc(Mis_ArmIco[p * 7 + c], 84. * 398. / 400., 42. * 398. / 400., 0.9 * f)
            call HealthBars__Place(Mis_ArmIco[p * 7 + c], cam, cx - 132. * f, cy, 398.)
        endif
        if ArmK_TV[p * 3 + k] then
            set ln = ArmK_Ln[p * 3 + k]
            call s__UIText_show(ArmK_TT[p * 3 + k], true, cam)
            call Punt_Pos(ArmK_TT[p * 3 + k], cx - 82. * f, cy + 1060. * tam * ( ln - 1 ) / 2. + 1., tam)
        endif
        set k = k + 1
    endloop
''' + 'endfunction\n')

# ---------------------------------------------------------------- las 4 mejoras del héroe: tier, iconos nativos, sin icono derecho
cambia_en('Premio_Uno', '''    set Premio_Nom[s] = Her_Nombre(p, c)
''', '''    set Premio_Nom[s] = Her_Nombre(p, c)
    // v30m: tier entre paréntesis.
    if q >= 1 and q <= 7 then
        set Premio_Nom[s] = Premio_Nom[s] + " (T" + I2S(q) + ")"
    endif
''')
cambia_en('Premio_Uno', "set Premio_Ico[s] = Punt_Pieza(p, 72. * 398. / 400., 72. * 398. / 400., Pan_Tex(x))",
          "set Premio_Ico[s] = Punt_Pieza(p, 72. * 398. / 400., 72. * 398. / 400., IntegerTertiaryOp(i < 2, 'DMF8', 'DMF9'))")
cambia_en('Premio_Uno', '''    if i < 2 and e >= 0 and e <= 6 then
        set Premio_Ico2[s] = Punt_Pieza(p, 84. * 370. / 400., 42. * 370. / 400., Cat_Tex[e])
    elseif i >= 2 and (x == 153 or x == 154) and e > 0 then
        set Premio_Ico2[s] = Punt_Pieza(p, 52. * 370. / 400., 52. * 370. / 400., Pan_Tex(e))
    endif
''', '''    // v30m: sin el icono pequeño del arma o la técnica (la mejora vale para todas).
''')

# ---------------------------------------------------------------- pantalla de listos
cambia_en('Lst_Piezas', "set Lst_Marco[i] = Cua_Pic(Lst_PX(i), Lst_PY(i), 280., 280., 401., 'DT2P')",
          "set Lst_Marco[i] = Cua_Pic(Lst_PX(i), Lst_PY(i), 289.56, 281.6, 403., 'DT3E')")
cambia_en('Lst_Ver', '''    local real s
''', '''    local real s
    local integer c
    local real d
    local real x
    local real y
''')
cambia_en('Lst_Ver', '''            if on then
                // Retrato de 240 px de alto (como Ret_Pon: 21,4 de alto a escala 1, misma medida a cualquier distancia).
                set s = 240. * (0.302 / 387.73819261) * Ret_Prof(Lst_Celda(i)) / 21.4
            endif''', '''            if on then
                // v30m: 176 px (como en la selección) y recolocado al mostrarse (sitio, altura y animación).
                set c = Lst_Celda(i)
                set d = Ret_Prof(c)
                set s = 176. * (0.302 / 387.73819261) * d / 21.4
                set x = Title_WX(Shop_PY(Lst_PY(i)), d)
                set y = Title_WY(Lst_PX(i), d)
                call SetUnitX(Lst_Ret[i], x)
                call SetUnitY(Lst_Ret[i], y)
                call SetUnitFlyHeight(Lst_Ret[i], Shop_OJO - d - UserInterface_GetTerrainZ(x, y), 0)
                if c == 0 then
                    call SetUnitAnimationByIndex(Lst_Ret[i], DIALOGUE_RIGHT_IDLE)
                else
                    call SetUnitAnimationByIndex(Lst_Ret[i], 0)
                endif
                call SetUnitVertexColor(Lst_Ret[i], 255, 255, 255, 255)
            endif''')
cambia_en('Lst_Entrar', 'set Lst_T = IMinBJ(Lst_T, 3)', 'set Lst_T = IMinBJ(Lst_T, 5)')
cambia_en('Lst_Tic', 'set Lst_T = IMinBJ(Lst_T, 3)', 'set Lst_T = IMinBJ(Lst_T, 5)')
cambia_en('Lst_Tic', '''            set Lst_T = 3
''', '''            set Lst_T = 5
''')

# ---------------------------------------------------------------- rescate: progreso encima del superviviente
antes_de('Res_Limpiar', '''
// v30m: texttag con el progreso del rescate (para todos), sólo mientras avanza.
function Res_Tx takes integer i returns nothing
    if Res_U[i] != null and Res_T[i] > 0.001 then
        if Res_TT[i] == null then
            set Res_TT[i] = CreateTextTag()
            call SetTextTagPermanent(Res_TT[i], true)
            call SetTextTagColor(Res_TT[i], 140, 200, 255, 255)
        endif
        call SetTextTagText(Res_TT[i], "Rescatando " + R2SW(RMinBJ(2., Res_T[i]), 1, 1) + " / 2 s", 0.026)
        call SetTextTagPos(Res_TT[i], GetUnitX(Res_U[i]) - 90., GetUnitY(Res_U[i]), 330.)
    elseif Res_TT[i] != null then
        call DestroyTextTag(Res_TT[i])
        set Res_TT[i] = null
    endif
endfunction
''')
cambia_en('Res_Limpiar', '''        if Res_Fx[i] != null then''', '''        if Res_TT[i] != null then
            call DestroyTextTag(Res_TT[i])
            set Res_TT[i] = null
        endif
        if Res_Fx[i] != null then''')
cambia_en('Mis_Tic', '''                if Res_T[i] >= 2. then
                    call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Human\\\\Resurrect\\\\ResurrectTarget.mdl", GetUnitX(Res_U[i]), GetUnitY(Res_U[i])))
                    call RemoveUnit(Res_U[i])
                    set Res_U[i] = null''', '''                if Res_T[i] >= 2. then
                    call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Human\\\\Resurrect\\\\ResurrectTarget.mdl", GetUnitX(Res_U[i]), GetUnitY(Res_U[i])))
                    call RemoveUnit(Res_U[i])
                    set Res_U[i] = null
                    call Res_Tx(i)''')
cambia_en('Mis_Tic', '''                    set Res_T[i] = RMaxBJ(0., Res_T[i] - 0.05)
                endif
''', '''                    set Res_T[i] = RMaxBJ(0., Res_T[i] - 0.05)
                endif
                call Res_Tx(i)
''')

out = src.replace('\n', '\r\n') if crlf else src
Path(sys.argv[2]).write_bytes(out.encode('latin-1'))
print('v30m listo')
