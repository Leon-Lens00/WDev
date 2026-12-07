#!/usr/bin/env python3
"""v30j (03/12/2026), sobre v30i. Sólo en el Rush.

- Premio de la misión larga: al cumplirla, cada jugador gana 2 mejoras al azar (sin repetir) de las 17 que eligió
  Leon: Vitalidad, Fortaleza, Regeneración, Armadura, Robo de vida y Curación al matar (sólo con armas), Evasión,
  Golpe de suerte, Puntería letal, Filo, Afilado, Zancada, Paso ligero, Impulso extra, Enfriamiento, Dash largo y Dash
  veloz. Van al tier del mapa siguiente (Etapa_Hechas + 1, como las armas) y en cada mapa suben todas las que ya
  tiene. Salen las primeras en «Tus mejoras» de la tienda. Valores propios (Lar_V); Vitalidad pareja
  80-120-170-230-300-380-470. No hay premio en el último mapa.
- Evo de los enemigos: al acabar cada wave (bajo las 4 cartas del héroe, en fila, como baraja) salen 8 cartas Evo:
  4 de daño (se multiplican), 2 parámetros (armadura, vida, velocidad de ataque, carrera o regeneración) y 2
  habilidades (las pasivas del súper élite; sólo jefe y élites). Valores distintos para jefe, élites y comunes, que
  crecen con el tier del mapa (×1 en T1 a ×4,3 en T7). Después las cartas van abajo a la izquierda. Valen la wave
  siguiente: al salir cada unidad se le dan con BonusMod (y Mut_Velocidad), se le quitan antes de morir y a todas
  al caer los 2 jefes de esa wave. Al empezar la wave se anuncian en el cuadro de misión: «Jefe: …», «Élites: …»,
  «Comunes: …».
Uso: v30j.py ENTRADA_V30I.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'Mis_Empezar' in src and 'Evo_Sortear' not in src and 'Lan_Reg' not in src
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


# ---------------------------------------------------------------- globales
cambia('boolean Esc_Final = false\n', '''boolean Esc_Final = false
// v30j: premio de la misión larga (Lar_*) y Evo de los enemigos (Evo_*).
boolean Lar_Datos = false
integer array Lar_Tiene
integer array Lar_Orden
integer array Lar_N
integer array Lar_Card
real array Lar_V
string array Lar_Nom
real array Lar_Robo
real array Lar_Cura
real array Lar_Afil
boolean Evo_Datos = false
boolean Evo_On = false
integer Evo_N = 0
integer Evo_Ver = 0
integer array Evo_Carta
real array Evo_V
real array Evo_Esc
string array Evo_Nom
integer array Evo_Tex
integer array Evo_Hab
boolean array Evo_HabOn
real array Evo_Dano
integer array Evo_Arm
integer array Evo_AtS
integer array Evo_Reg
real array Evo_Vida
real array Evo_Vel
string array Evo_CDes
integer array Evo_CLn
string array Evo_Linea
hashtable Evo_Tab = null
group Evo_G = CreateGroup()
boolean array Evo_Ok
unit array Evo_Bg
unit array Evo_Ico
integer array Evo_IcoTex
unit array Evo_Caja
integer array Evo_TT
integer array Evo_Fase
real array Evo_T
integer array Evo_Visto
integer array Evo_TxVisto
boolean array Evo_DV
boolean array Evo_PV
boolean array Evo_BV
''')

# ---------------------------------------------------------------- enganches
# Afilado en el daño de las armas.
cambia('        return d * ( 1. + Arm_Calibre[p * 7 + Arm_Cat[p]] ) * ( 1. + Arm_MvpD[p * 7 + Arm_Cat[p]] ) * ( 1. + Mal_ArmD[p * 7 + Arm_Cat[p]] )',
       '        // v30j: Afilado (premio de la misión larga).\n'
       '        return d * ( 1. + Arm_Calibre[p * 7 + Arm_Cat[p]] ) * ( 1. + Arm_MvpD[p * 7 + Arm_Cat[p]] ) * ( 1. + Mal_ArmD[p * 7 + Arm_Cat[p]] ) * ( 1. + Lar_Afil[p] )')
# Robo de vida, sólo con armas (y no con Sin aliento, maldición 10).
cambia_en('Mvp_Golpe', '''                set Mvp_Dano[k] = Mvp_Dano[k] + d
''', '''                set Mvp_Dano[k] = Mvp_Dano[k] + d
                // v30j: Robo de vida del premio de la misión larga, sólo con armas.
                if Lar_Robo[k] > 0. and Arm_DeArma and Mal_Q[k * 20 + 10] == 0 and UnitAlive(Game_Hero[k]) then
                    call SetWidgetLife(Game_Hero[k], GetWidgetLife(Game_Hero[k]) + d * Lar_Robo[k])
                endif
''')
# Curación al matar, sólo con armas (la muerte llega dentro de UnitDamageTarget: Arm_DeArma sigue puesto).
cambia_en('Racha_Muerte', '''        call Bat_Matar(p)
''', '''        call Bat_Matar(p)
        // v30j: Curación al matar del premio de la misión larga, sólo con armas.
        if Lar_Cura[p] > 0. and Arm_DeArma and Mal_Q[p * 20 + 10] == 0 and UnitAlive(Game_Hero[p]) then
            call SetWidgetLife(Game_Hero[p], GetWidgetLife(Game_Hero[p]) + Lar_Cura[p])
        endif
''')
# Premio y subida al acabar la wave 3 (Etapa_Hechas ya cuenta el mapa terminado).
cambia_en('Mis_Fin', '''    set Mis_Tipo = 0
    set Mis_Ver = Mis_Ver + 1
''', '''    // v30j: 2 mejoras si se cumplió la misión larga y las que ya tiene, al tier del mapa siguiente.
    if Mis_Ola >= 3 then
        call ExecuteFunc("Lar_Mapa")
    endif
    set Mis_Tipo = 0
    set Mis_Ver = Mis_Ver + 1
''')
# Las cartas Evo sorteadas al acabar la wave anterior valen desde que empieza ésta.
cambia_en('Mis_Empezar', '''    call Mal_Activar()
''', '''    call Mal_Activar()
    // v30j: Evo de los enemigos de esta wave.
    call ExecuteFunc("Evo_Empezar")
''')
# Sorteo Evo con el premio de la wave (después de Mis_Fin y de las cartas del héroe).
cambia_en('Ola_Premiar', '''    else
        set Premio_Tit = "Ganaste 4 mejoras"
    endif
''', '''    else
        set Premio_Tit = "Ganaste 4 mejoras"
    endif
    // v30j: cartas Evo de los enemigos para la wave siguiente, en fila bajo las del héroe.
    call Evo_Sortear()
''')
# Fuera al caer los dos jefes.
cambia_en('DevJefe_Muere', '''            call Luz_JefeFin()
            // v30d''', '''            call Luz_JefeFin()
            // v30j: los enemigos pierden su Evo.
            call ExecuteFunc("Evo_Fin")
            // v30d''')
# Al salir y al morir cada unidad de la wave.
cambia('''function Mut_Aparece takes nothing returns nothing
endfunction
''', '''function Mut_Aparece takes nothing returns nothing
    // v30j: Evo de los enemigos.
    call Evo_Aparece()
endfunction
''')
cambia_en('Mut_Muere', '''    local real dano
''', '''    local real dano
    // v30j: se le quita su Evo antes de morir.
    if u != null then
        call Evo_Quitar(u, false)
        call GroupRemoveUnit(Evo_G, u)
    endif
''')
# HUD.
cambia('            call Mis_Hud(p , cam)\n', '            call Mis_Hud(p , cam)\n            call Evo_Hud(p , cam)\n')
# «Tus mejoras»: primero el premio de la misión larga.
cambia_en('Info_Llenar', '''    // v25n: sin rótulos de sección; cada mejora en su cuadro con su icono.
''', '''    // v30j: primero lo ganado con la misión larga.
    set i = 0
    loop
        exitwhen i >= Lar_N[p]
        set x = Lar_Orden[p * 17 + i]
        set q = Lar_Tiene[p * 17 + x]
        call Info_Add2(Pan_Tex(Lar_Card[x]), Mut_TierCol(q) + "Misión larga · " + Lar_Nom[x] + " · T" + I2S(q) + "|r|n" + Lar_Des(x, Lar_Valor(x, q)))
        set i = i + 1
    endloop
    // v25n: sin rótulos de sección; cada mejora en su cuadro con su icono.
''')

# ---------------------------------------------------------------- datos
# (nombre, carta de su icono, valores T1..T7)
LAR = [
    ('Vitalidad', 21, [80, 120, 170, 230, 300, 380, 470]),
    ('Fortaleza', 105, [25, 45, 70, 95, 125, 150, 180]),
    ('Regeneración', 121, [1, 2, 3, 4, 5, 6, 7]),
    ('Armadura', 122, [2, 3, 5, 6, 8, 9, 11]),
    ('Robo de vida', 123, [0.2, 0.4, 0.6, 0.8, 1.0, 1.2, 1.4]),
    ('Curación al matar', 124, [0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5]),
    ('Evasión', 27, [5, 5, 10, 15, 15, 20, 25]),
    ('Golpe de suerte', 23, [4, 8, 12, 16, 20, 24, 28]),
    ('Puntería letal', 120, [3, 7, 11, 15, 20, 24, 28]),
    ('Filo', 20, [12, 18, 25, 35, 45, 55, 65]),
    ('Afilado', 108, [2, 3, 4, 6, 7, 8, 10]),
    ('Zancada', 22, [10, 25, 40, 55, 70, 85, 100]),
    ('Paso ligero', 106, [3, 6, 9, 12, 15, 18, 21]),
    ('Impulso extra', 24, [1, 1, 1, 1, 1, 1, 1]),
    ('Enfriamiento', 25, [10, 15, 20, 26, 31, 37, 42]),
    ('Dash largo', 78, [6, 8, 11, 13, 16, 18, 21]),
    ('Dash veloz', 79, [5, 7, 9, 11, 13, 15, 17]),
]
assert len(LAR) == 17
lar = []
for m, (n, card, vals) in enumerate(LAR):
    lar.append(f'    set Lar_Nom[{m}] = "{n}"\n    set Lar_Card[{m}] = {card}\n')
    for t, v in enumerate(vals, 1):
        lar.append(f'    set Lar_V[{m * 8 + t}] = {float(v)!r}\n')
LAR_DATOS = ''.join(lar)

# (nombre, icono, jefe, élites, comunes) — % salvo Armadura (puntos) y Regeneración (vida/s); habilidades sin valores.
EVO = [
    ('Garras afiladas', 'DME0', 6, 8, 10),
    ('Sed de sangre', 'DME1', 8, 8, 8),
    ('Furia del jefe', 'DME2', 15, 4, 0),
    ('Aullido de la manada', 'DME3', 0, 6, 12),
    ('Mordida', 'DME4', 10, 6, 6),
    ('Calavera de élite', 'DME5', 4, 14, 4),
    ('Armadura', 'DME6', 3, 2, 1),
    ('Vitalidad', 'DME7', 8, 12, 15),
    ('Frenesí', 'DME8', 8, 12, 15),
    ('Carrera', 'DME9', 4, 6, 8),
    ('Regeneración', 'DMEA', 10, 3, 1),
    ('Golpe aplastante', 'DMEB', 'AIbx'),
    ('Golpe crítico', 'DMEC', 'AIcs'),
    ('Piel endurecida', 'DMED', 'Assk'),
    ('Caparazón espinoso', 'DMEE', 'ANth'),
    ('Ataque hendiente', 'DMEF', 'ACce'),
    ('Orbe de escarcha', 'DMEG', 'AIob'),
    ('Veneno lento', 'DMEH', 'AIsz'),
]
assert len(EVO) == 18
evo = []
for c, e in enumerate(EVO):
    evo.append(f'    set Evo_Nom[{c}] = "{e[0]}"\n    set Evo_Tex[{c}] = \'{e[1]}\'\n')
    if len(e) == 5:
        for k in range(3):
            evo.append(f'    set Evo_V[{c * 3 + k}] = {float(e[2 + k])!r}\n')
    else:
        evo.append(f"    set Evo_Hab[{c}] = '{e[2]}'\n")
for t, v in enumerate([1.0, 1.3, 1.7, 2.2, 2.8, 3.5, 4.3], 1):
    evo.append(f'    set Evo_Esc[{t}] = {v!r}\n')
EVO_DATOS = ''.join(evo)

# ---------------------------------------------------------------- bloque A (antes de HealthBarsUpdate)
BLOQUE = r'''// ---- v30j: premio de la misión larga y Evo de los enemigos (Rush) ----
function Lar_Init takes nothing returns nothing
''' + LAR_DATOS + r'''    set Lar_Datos = true
endfunction

function Lar_Valor takes integer m, integer t returns real
    if t <= 0 then
        return 0.
    endif
    return Lar_V[m * 8 + IMinBJ(7, t)]
endfunction

function Lar_Des takes integer m, real v returns string
    local string n = I2S(R2I(v + 0.5))
    if m <= 1 then
        return "+" + n + " de vida máxima."
    elseif m == 2 then
        return "+" + n + " de vida por segundo."
    elseif m == 3 then
        return "+" + n + " de armadura."
    elseif m == 4 then
        return "+" + R2SW(v, 1, 1) + " % del daño de tus|narmas como vida."
    elseif m == 5 then
        return "+" + R2SW(v, 1, 1) + " de vida por cada baja|ncon armas."
    elseif m == 6 then
        return "+" + n + " % de evasión."
    elseif m == 7 then
        return n + " % de golpes dobles|ncon armas."
    elseif m == 8 then
        return "-" + n + " % de dispersión|nde las armas."
    elseif m <= 10 then
        return "+" + n + " % de daño de armas."
    elseif m <= 12 then
        return "+" + n + " de velocidad|nde movimiento."
    elseif m == 13 then
        return "+1 carga de dash."
    elseif m == 14 then
        return "-" + n + " % de recarga del dash."
    elseif m == 15 then
        return "+" + n + " % de distancia del dash."
    endif
    return "-" + n + " % de duración del dash."
endfunction

// Suma d (diferencia entre el valor nuevo y el que tenía) de la mejora m al jugador p.
function Lar_Aplicar takes integer p, integer m, real d returns nothing
    local unit u = Game_Hero[p]
    local integer n = R2I(d + 0.5)
    local integer e
    local integer c = 0
    if m <= 1 then
        if u != null and n > 0 then
            call BM_VidaMax(u, n)
            set Her_CVida[p] = Her_CVida[p] + n
            call SetWidgetLife(u, GetWidgetLife(u) + n)
        endif
    elseif m == 2 then
        if u != null and n > 0 then
            call BM_Add(u, 2, n)
            set Her_CReg[p] = Her_CReg[p] + n
        endif
    elseif m == 3 then
        if u != null and n > 0 then
            call BM_Add(u, 0, n)
            set Her_CArm[p] = Her_CArm[p] + n
        endif
    elseif m == 4 then
        set Lar_Robo[p] = Lar_Robo[p] + d / 100.
    elseif m == 5 then
        set Lar_Cura[p] = Lar_Cura[p] + d
    elseif m == 6 then
        if u != null and n > 0 then
            set e = IMinBJ(50, Her_Evasion[p] + n)
            if Her_Evasion[p] >= 5 then
                call UnitRemoveAbility(u, 'SpE0' + Her_Evasion[p] / 5 - 1)
            endif
            set Her_Evasion[p] = e
            call UnitAddAbility(u, 'SpE0' + e / 5 - 1)
            call UnitMakeAbilityPermanent(u, true, 'SpE0' + e / 5 - 1)
        endif
    elseif m == 7 then
        set Her_Crit[p] = Her_Crit[p] + d / 100.
    elseif m == 8 then
        loop
            exitwhen c > 6
            if c != 5 then
                set Arm_BPrec[p * 7 + c] = RMinBJ(0.8, Arm_BPrec[p * 7 + c] + d / 100.)
            endif
            set c = c + 1
        endloop
    elseif m == 9 then
        set Her_Filo[p] = Her_Filo[p] + d / 100.
    elseif m == 10 then
        set Lar_Afil[p] = Lar_Afil[p] + d / 100.
    elseif m <= 12 then
        if n > 0 then
            if u != null then
                call SetUnitMoveSpeed(u, GetUnitMoveSpeed(u) + n)
            endif
            set Her_Zancada[p] = Her_Zancada[p] + n
            if Game_Pair[p] != 0 then
                set s__GroundMotion_speed[s__RapidPair_motion[Game_Pair[p]]] = ( 350. + Her_Zancada[p] ) * ( 1. - Mal_VelD[p] )
            endif
        endif
    elseif m == 13 then
        if n > 0 then
            set Dash_Extra[p] = IMinBJ(2, Dash_Extra[p] + 1)
        endif
    elseif m == 14 then
        set Dash_RecRed[p] = RMinBJ(1. - 3.5 / 6., Dash_RecRed[p] + d / 100.)
    elseif m == 15 then
        set Dash_DistB[p] = RMinBJ(0.6, Dash_DistB[p] + d / 100.)
    else
        set Dash_DurB[p] = RMinBJ(0.3, Dash_DurB[p] + d / 100.)
    endif
    set u = null
endfunction

// La mejora m del jugador p al tier t (sólo sube).
function Lar_Subir takes integer p, integer m, integer t returns nothing
    local integer a = Lar_Tiene[p * 17 + m]
    if a >= t then
        return
    endif
    call Lar_Aplicar(p, m, Lar_Valor(m, t) - Lar_Valor(m, a))
    set Lar_Tiene[p * 17 + m] = t
endfunction

// 2 mejoras nuevas al azar (de las que no tiene) al tier t; devuelve sus nombres.
function Lar_Ganar takes integer p, integer t returns string
    local integer array l
    local integer n = 0
    local integer m = 0
    local integer k = 0
    local integer j
    local integer x
    local string s = ""
    loop
        exitwhen m > 16
        if Lar_Tiene[p * 17 + m] == 0 then
            set l[n] = m
            set n = n + 1
        endif
        set m = m + 1
    endloop
    loop
        exitwhen k >= 2 or k >= n
        set j = GetRandomInt(k, n - 1)
        set x = l[j]
        set l[j] = l[k]
        set l[k] = x
        call Lar_Subir(p, x, t)
        set Lar_Orden[p * 17 + Lar_N[p]] = x
        set Lar_N[p] = Lar_N[p] + 1
        if s != "" then
            set s = s + " y "
        endif
        set s = s + Lar_Nom[x]
        set k = k + 1
    endloop
    return s
endfunction

// Al acabar la wave 3 (Mis_Fin): premio si se cumplió la misión larga y todo al tier del mapa siguiente.
function Lar_Mapa takes nothing returns nothing
    local integer p = 0
    local integer m
    local integer t = IMinBJ(7, IMaxBJ(1, Etapa_Hechas + 1))
    local boolean gana = Mis_LargaRes == 1 and not Esc_Final
    local string s
    if not Rush_Modo then
        return
    endif
    if not Lar_Datos then
        call Lar_Init()
    endif
    loop
        exitwhen p > 11
        if Game_On[p] then
            if gana then
                set s = Lar_Ganar(p, t)
                if s != "" then
                    call Chat_Aviso(Player(p), 8., "|cff60ff60Premio de la misión larga:|r " + s + " (T" + I2S(t) + "). Lo verás en Tus mejoras.")
                endif
            endif
            set m = 0
            loop
                exitwhen m > 16
                if Lar_Tiene[p * 17 + m] > 0 then
                    call Lar_Subir(p, m, t)
                endif
                set m = m + 1
            endloop
        endif
        set p = p + 1
    endloop
endfunction

function Evo_Init takes nothing returns nothing
''' + EVO_DATOS + r'''    set Evo_Tab = InitHashtable()
    set Evo_Datos = true
endfunction

// k cartas distintas de a .. a + n - 1, al final de Evo_Carta.
function Evo_Elegir takes integer a, integer n, integer k returns nothing
    local integer array t
    local integer i = 0
    local integer j
    local integer x
    loop
        exitwhen i >= n
        set t[i] = a + i
        set i = i + 1
    endloop
    set i = 0
    loop
        exitwhen i >= k
        set j = GetRandomInt(i, n - 1)
        set x = t[i]
        set t[i] = t[j]
        set t[j] = x
        set Evo_Carta[Evo_N] = t[i]
        set Evo_N = Evo_N + 1
        set i = i + 1
    endloop
endfunction

function Evo_Num takes integer c, real v returns string
    if v < 0.5 then
        return "-"
    elseif c == 6 then
        return "+" + I2S(R2I(v + 0.5)) + " armadura"
    elseif c == 10 then
        return "+" + I2S(R2I(v + 0.5)) + " vida/s"
    endif
    return "+" + I2S(R2I(v + 0.5)) + " %"
endfunction

// Al acabar cada wave del Rush (Ola_Premiar): 8 cartas para la wave siguiente.
function Evo_Sortear takes nothing returns nothing
    local integer k = 0
    local integer c
    local integer g
    local real e
    local real v
    local real array f
    local string s
    if not Rush_Modo or Mis_Ola < 1 then
        return
    endif
    if Evo_N > 0 then
        call ExecuteFunc("Evo_Fin")
    endif
    // En el último mapa, tras la wave 3 no hay más.
    if Esc_Final and Mis_Ola >= 3 then
        return
    endif
    if not Evo_Datos then
        call Evo_Init()
    endif
    set Evo_N = 0
    call Evo_Elegir(0, 6, 4)
    call Evo_Elegir(6, 5, 2)
    call Evo_Elegir(11, 7, 2)
    set e = Evo_Esc[IMinBJ(7, IMaxBJ(1, Etapa_Hechas + 1))]
    set g = 0
    loop
        exitwhen g > 2
        set f[g] = 1.
        set Evo_Arm[g] = 0
        set Evo_AtS[g] = 0
        set Evo_Reg[g] = 0
        set Evo_Vida[g] = 0.
        set Evo_Vel[g] = 0.
        set g = g + 1
    endloop
    set c = 11
    loop
        exitwhen c > 17
        set Evo_HabOn[c] = false
        set c = c + 1
    endloop
    loop
        exitwhen k >= Evo_N
        set c = Evo_Carta[k]
        if c >= 11 then
            set Evo_HabOn[c] = true
            set Evo_CDes[k] = "|cffffcc66" + Evo_Nom[c] + "|r|nJefe y élites"
            set Evo_CLn[k] = 2
        else
            set g = 0
            loop
                exitwhen g > 2
                set v = Evo_V[c * 3 + g] * e
                if c <= 5 then
                    set f[g] = f[g] * (1. + v / 100.)
                elseif c == 6 then
                    set Evo_Arm[g] = Evo_Arm[g] + R2I(v + 0.5)
                elseif c == 7 then
                    set Evo_Vida[g] = Evo_Vida[g] + v / 100.
                elseif c == 8 then
                    set Evo_AtS[g] = Evo_AtS[g] + R2I(v + 0.5)
                elseif c == 9 then
                    set Evo_Vel[g] = Evo_Vel[g] + v / 100.
                else
                    set Evo_Reg[g] = Evo_Reg[g] + R2I(v + 0.5)
                endif
                set g = g + 1
            endloop
            set Evo_CDes[k] = "|cffffcc66" + Evo_Nom[c] + "|r|nJefe " + Evo_Num(c, Evo_V[c * 3] * e) + "|nÉlites " + Evo_Num(c, Evo_V[c * 3 + 1] * e) + "|nComunes " + Evo_Num(c, Evo_V[c * 3 + 2] * e)
            set Evo_CLn[k] = 4
        endif
        set k = k + 1
    endloop
    set g = 0
    loop
        exitwhen g > 2
        set Evo_Dano[g] = f[g] - 1.
        set s = ""
        if Evo_Dano[g] > 0.005 then
            set s = "+" + I2S(R2I(100. * Evo_Dano[g] + 0.5)) + " % daño"
        endif
        if Evo_Arm[g] > 0 then
            set s = s + ", +" + I2S(Evo_Arm[g]) + " armadura"
        endif
        if Evo_Vida[g] > 0.005 then
            set s = s + ", +" + I2S(R2I(100. * Evo_Vida[g] + 0.5)) + " % vida"
        endif
        if Evo_AtS[g] > 0 then
            set s = s + ", +" + I2S(Evo_AtS[g]) + " % vel. de ataque"
        endif
        if Evo_Vel[g] > 0.005 then
            set s = s + ", +" + I2S(R2I(100. * Evo_Vel[g] + 0.5)) + " % velocidad"
        endif
        if Evo_Reg[g] > 0 then
            set s = s + ", +" + I2S(Evo_Reg[g]) + " vida/s"
        endif
        if g <= 1 then
            set c = 11
            loop
                exitwhen c > 17
                if Evo_HabOn[c] then
                    set s = s + ", " + Evo_Nom[c]
                endif
                set c = c + 1
            endloop
        endif
        if SubString(s, 0, 2) == ", " then
            set s = SubString(s, 2, StringLength(s))
        endif
        if s == "" then
            set s = "sin cambios"
        endif
        if g == 0 then
            set Evo_Linea[g] = "|cffff6060Jefe:|r " + s
        elseif g == 1 then
            set Evo_Linea[g] = "|cffffa040Élites:|r " + s
        else
            set Evo_Linea[g] = "|cffffe080Comunes:|r " + s
        endif
        set g = g + 1
    endloop
    set Evo_On = false
    set Evo_Ver = Evo_Ver + 1
endfunction

// Al empezar la wave (Mis_Empezar): las cartas sorteadas valen desde ahora.
function Evo_Empezar takes nothing returns nothing
    if Rush_Modo and Evo_N > 0 and not Evo_On then
        set Evo_On = true
        set Evo_Ver = Evo_Ver + 1
    endif
endfunction

function Evo_TxVer takes integer p, integer a, integer b, boolean v, integer cam returns nothing
    loop
        exitwhen a > b
        call Mis_TxVer(p, Evo_TT[p * 12 + a], v, cam)
        set a = a + 1
    endloop
endfunction

// Baraja bajo las cartas del héroe al acabar la wave, que luego va abajo a la izquierda; y el apartado del cuadro
// de misión al empezar la wave. Igual en todos los clientes (piezas con alfa local de Punt_Pieza).
function Evo_Hud takes integer p, integer cam returns nothing
    local boolean base
    local boolean dv
    local boolean pv
    local boolean bv
    local integer k = 0
    local integer a8 = 0
    local integer tex
    local real dy = 0.
    local real a
    local real cy
    local real cx
    local real x0
    local real y0
    local real x1
    local real y1
    local real t
    local string s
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
            set Evo_Bg[p * 8 + k] = Punt_Pieza(p, 200. * 412. / 400., 104. * 412. / 400., 'DS1V')
            call SetUnitVertexColor(Evo_Bg[p * 8 + k], 255, 200, 200, a8)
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
        set Evo_TxVisto[p] = -1
        set Evo_DV[p] = false
        set Evo_PV[p] = false
        set Evo_BV[p] = false
        set Evo_Ok[p] = true
    endif
    // Fases: 0 nada, 1 baraja (con las cartas del héroe), 2 hacia la izquierda (0,6 s), 3 abajo a la izquierda.
    if Evo_Visto[p] != Evo_Ver then
        set Evo_Visto[p] = Evo_Ver
        if Evo_N == 0 then
            set Evo_Fase[p] = 0
        elseif not Evo_On then
            set Evo_Fase[p] = 1
        elseif Evo_Fase[p] <= 1 then
            set Evo_Fase[p] = 3
        endif
        set Evo_TxVisto[p] = -1
        // Iconos de las cartas nuevas.
        set k = 0
        loop
            exitwhen k > 7 or k >= Evo_N
            set tex = Evo_Tex[Evo_Carta[k]]
            if Evo_IcoTex[p * 8 + k] != tex then
                if Evo_Ico[p * 8 + k] != null then
                    call RemoveUnit(Evo_Ico[p * 8 + k])
                endif
                set Evo_Ico[p * 8 + k] = Punt_Pieza(p, 44. * 398. / 400., 44. * 398. / 400., tex)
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
    set base = HealthBars__Visible and Game_On[p] and not Shop_Open[p] and not Cua_Open[p] and Evo_N > 0
    set dv = base and Evo_Fase[p] == 1 and Premio_Vis[p]
    set pv = base and ( Evo_Fase[p] == 2 or ( Evo_Fase[p] == 3 and not Premio_Vis[p] ) )
    set bv = base and Evo_On and Mis_Vis[p]
    if dv != Evo_DV[p] then
        set Evo_DV[p] = dv
        call Evo_TxVer(p, 0, 8, dv, cam)
        set Evo_TxVisto[p] = -1
    endif
    if pv != Evo_PV[p] then
        set Evo_PV[p] = pv
        call Evo_TxVer(p, 9, 9, pv, cam)
        set Evo_TxVisto[p] = -1
    endif
    if bv != Evo_BV[p] then
        set Evo_BV[p] = bv
        call Evo_TxVer(p, 10, 11, bv, cam)
        set Evo_TxVisto[p] = -1
    endif
    set k = 0
    loop
        exitwhen k > 7
        call Hud_Ver(Evo_Bg[p * 8 + k], dv and k < Evo_N)
        if Evo_Ico[p * 8 + k] != null then
            call Hud_Ver(Evo_Ico[p * 8 + k], ( dv or pv ) and k < Evo_N)
        endif
        set k = k + 1
    endloop
    call Hud_Ver(Evo_Caja[p], bv)
    if not dv and not pv and not bv then
        return
    endif
    if Evo_TxVisto[p] != Evo_Ver then
        set Evo_TxVisto[p] = Evo_Ver
        set k = 0
        loop
            exitwhen k > 7
            set s = ""
            if k < Evo_N then
                set s = Evo_CDes[k]
            endif
            call Mis_Pon(Evo_TT[p * 12 + k], s, 0.0135, 240, 236, 230)
            set k = k + 1
        endloop
        call Mis_Pon(Evo_TT[p * 12 + 8], "Evo de los enemigos · próxima wave", 0.02, 255, 90, 90)
        if Evo_On then
            call Mis_Pon(Evo_TT[p * 12 + 9], "Evo enemiga activa", 0.015, 255, 90, 90)
        else
            call Mis_Pon(Evo_TT[p * 12 + 9], "Evo enemiga · próxima wave", 0.015, 255, 150, 150)
        endif
        call Mis_Pon(Evo_TT[p * 12 + 10], "Evo de los enemigos en esta wave", 0.018, 255, 90, 90)
        call Mis_Pon(Evo_TT[p * 12 + 11], Evo_Linea[0] + "|n" + Evo_Linea[1] + "|n" + Evo_Linea[2], 0.015, 240, 236, 230)
    endif
    // Baraja: entra y sale como las cartas del héroe (Premio_Hud), 215 px más abajo.
    if Premio_T[p] < 0.5 then
        set a = RMaxBJ(0., 1. - Premio_T[p] / 0.5)
        set dy = 520. * a * a * a
    endif
    set cy = 545. - dy
    set k = 0
    loop
        exitwhen k > 7 or k >= Evo_N
        set cx = 225. + 210. * k
        set x0 = cx - 68.
        set y0 = 525.
        set x1 = 52. + 46. * ModuloInteger(k, 4)
        set y1 = 450. + 46. * (k / 4)
        if dv then
            call HealthBars__Place(Evo_Bg[p * 8 + k], cam, cx, cy, 412.)
            call HealthBars__Place(Evo_Ico[p * 8 + k], cam, x0, cy - 20., 398.)
            call Punt_Pos(Evo_TT[p * 12 + k], cx - 38., cy - 32. + 15. * (Evo_CLn[k] - 1), 0.0135)
        elseif pv then
            if Evo_Fase[p] == 2 then
                set t = RMinBJ(1., Evo_T[p] / 0.6)
                set t = 1. - (1. - t) * (1. - t)
                call HealthBars__Place(Evo_Ico[p * 8 + k], cam, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, 398.)
            else
                call HealthBars__Place(Evo_Ico[p * 8 + k], cam, x1, y1, 398.)
            endif
        endif
        set k = k + 1
    endloop
    if dv then
        call Punt_Pos(Evo_TT[p * 12 + 8], 960. - 34. * 0.02 * 235., cy - 72., 0.02)
    endif
    if pv then
        call Punt_Pos(Evo_TT[p * 12 + 9], 30., 420., 0.015)
    endif
    // Apartado del cuadro de misión (Mis_Hud): baja y sube con él.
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
        call HealthBars__Place(Evo_Caja[p], cam, 960., cy + 268., 412.)
        call Punt_Pos(Evo_TT[p * 12 + 10], 960. - 32. * 0.018 * 235., cy + 228., 0.018)
        call Punt_Pos(Evo_TT[p * 12 + 11], 680., cy + 252. + 17. * 2., 0.015)
    endif
endfunction

'''

# ---------------------------------------------------------------- bloque B (antes de Mut_Aparece: usa Mut_Velocidad y Mut_DanoBase)
BLOQUE_B = r'''// v30j: Evo de cada unidad de la wave: al salir (Mut_Aparece) se le da con BonusMod lo de su clase y se guarda en
// Evo_Tab; se le quita antes de morir (Mut_Muere) y a todas al caer los 2 jefes (Evo_Fin).
function Evo_Aparece takes nothing returns nothing
    local unit u = GetWaveEventUnit()
    local integer id
    local integer g = 2
    local integer h
    local integer n
    local integer c = 11
    local integer b = 1
    local integer bits = 0
    if not Evo_On or u == null or not Rush_Modo then
        set u = null
        return
    endif
    set id = GetUnitTypeId(u)
    if IsWaveEventBoss() or RazaJ_K(id) >= 0 then
        set g = 0
    elseif RazaE_K(id) >= 0 then
        set g = 1
    endif
    set h = GetHandleId(u)
    set n = R2I(Mut_DanoBase(id) * Evo_Dano[g] + 0.5)
    if n > 0 then
        call BM_Add(u, 1, n)
        call SaveInteger(Evo_Tab, h, 0, n)
    endif
    if Evo_Arm[g] > 0 then
        call BM_Add(u, 0, Evo_Arm[g])
        call SaveInteger(Evo_Tab, h, 1, Evo_Arm[g])
    endif
    if Evo_AtS[g] > 0 then
        call BM_Add(u, 3, Evo_AtS[g])
        call SaveInteger(Evo_Tab, h, 2, Evo_AtS[g])
    endif
    if Evo_Reg[g] > 0 then
        call BM_Add(u, 2, Evo_Reg[g])
        call SaveInteger(Evo_Tab, h, 3, Evo_Reg[g])
    endif
    if Evo_Vida[g] > 0. then
        set n = R2I(GetUnitState(u, UNIT_STATE_MAX_LIFE) * Evo_Vida[g] + 0.5)
        if n > 0 then
            call BM_VidaMax(u, n)
            call SetWidgetLife(u, GetWidgetLife(u) + n)
            call SaveInteger(Evo_Tab, h, 4, n)
        endif
    endif
    if Evo_Vel[g] > 0. then
        call Mut_Velocidad(u, 1. + Evo_Vel[g])
        call SaveReal(Evo_Tab, h, 5, 1. + Evo_Vel[g])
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
    call SaveBoolean(Evo_Tab, h, 9, true)
    call GroupAddUnit(Evo_G, u)
    set u = null
endfunction

// Quita lo dado; viva, conserva la proporción de vida (al restar la vida máxima nunca baja de 1).
function Evo_Quitar takes unit u, boolean viva returns nothing
    local integer h = GetHandleId(u)
    local integer n
    local integer c = 11
    local integer b = 1
    local integer bits
    local real f
    if Evo_Tab == null or not HaveSavedBoolean(Evo_Tab, h, 9) then
        return
    endif
    set n = LoadInteger(Evo_Tab, h, 0)
    if n > 0 then
        call BM_Add(u, 1, - n)
    endif
    set n = LoadInteger(Evo_Tab, h, 1)
    if n > 0 then
        call BM_Add(u, 0, - n)
    endif
    set n = LoadInteger(Evo_Tab, h, 2)
    if n > 0 then
        call BM_Add(u, 3, - n)
    endif
    set n = LoadInteger(Evo_Tab, h, 3)
    if n > 0 then
        call BM_Add(u, 2, - n)
    endif
    if viva then
        set n = LoadInteger(Evo_Tab, h, 4)
        if n > 0 then
            set f = GetWidgetLife(u) / RMaxBJ(1., GetUnitState(u, UNIT_STATE_MAX_LIFE))
            call BM_VidaMax(u, - n)
            call SetWidgetLife(u, RMaxBJ(1., f * GetUnitState(u, UNIT_STATE_MAX_LIFE)))
        endif
        if HaveSavedReal(Evo_Tab, h, 5) then
            call Mut_Velocidad(u, 1. / LoadReal(Evo_Tab, h, 5))
        endif
    endif
    set bits = LoadInteger(Evo_Tab, h, 6)
    loop
        exitwhen c > 17 or bits == 0
        if ModuloInteger(bits / b, 2) == 1 then
            call UnitRemoveAbility(u, Evo_Hab[c])
        endif
        set b = b * 2
        set c = c + 1
    endloop
    call FlushChildHashtable(Evo_Tab, h)
endfunction

function Evo_FinUno takes nothing returns nothing
    call Evo_Quitar(GetEnumUnit(), UnitAlive(GetEnumUnit()))
endfunction

// Al caer los 2 jefes de la wave (DevJefe_Muere) o antes de un sorteo nuevo.
function Evo_Fin takes nothing returns nothing
    if Evo_N == 0 and not Evo_On then
        return
    endif
    set Evo_On = false
    call ForGroup(Evo_G, function Evo_FinUno)
    call GroupClear(Evo_G)
    set Evo_N = 0
    set Evo_Ver = Evo_Ver + 1
endfunction

'''

cambia('function HealthBarsUpdate takes nothing returns nothing\n', BLOQUE + 'function HealthBarsUpdate takes nothing returns nothing\n')
cambia('function Mut_Aparece takes nothing returns nothing\n', BLOQUE_B + 'function Mut_Aparece takes nothing returns nothing\n')

out = src.replace('\n', '\r\n') if crlf else src
Path(sys.argv[2]).write_bytes(out.encode('latin-1'))
print('v30j listo')
