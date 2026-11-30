#!/usr/bin/env python3
"""v24g (25/11/2026), sobre v24f: niveles en Mutación Evo y en las cartas del jugador, iconos de las mutaciones y
desventajas que ya no bloquean la suerte (plan docs/planes/devmission-rework-v24f.md, puntos 2 y 10).

- Mutación Evo con niveles 1-6 (Mut_Nivel) y color de tier (T1 amarillo .. T6 rojo, como Arm_TierTexto). La fuerza
  sale de Mut_Val: nivel 1 = 2, 2 = 3 (lo que daba una mutación en v23f-v24f), 3 = 4, 4 = 5, 5 = 6, 6 = 8, guardada
  en Cua_Activa, así que los efectos no cambian de código. Las descripciones (Mut_DesN) se calculan con el valor del
  nivel que se muestra: al votar, el siguiente; en el resultado y en el panel, el que tiene.
- Agotamiento: en cada grupo (jefe, élites, comunes) sólo se ofrecen las del nivel más bajo; si quedan menos que
  cuadros (Cua_NE), entran también las del siguiente (Cua_Libres). Purga baja un nivel; Pacto mutante sube uno.
- Cartas del jugador (Habilidades y Armas): igual, sin nivel 2 mientras queden del 1 (Car_Nivel). Subir tier y Arma
  nueva valen siempre. Las cartas siguen con el color de su calidad y "Nivel n/máx".
- Iconos: cada mutación con un BTN nativo acorde (iconos_mut_v24g.py, w3b 'DYnn').
- Sed de sangre: las runas de vida curan la mitad (antes no curaban). Codicia: la suerte sube la mitad (antes quedaba
  en 0) y da 150 de oro en cada descanso (el oro de bolsas que daba ya no existe desde v23g).
Uso: v24g.py ENTRADA.j SALIDA.j
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from iconos_mut_v24g import ICONOS, rid

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:120])
    src = src.replace(viejo, nuevo)


# --- Descripciones por nivel: a = Mut_Val (real), ai = Mut_Val (entero) ---
def P(e):
    return '" + Mut_Pc(' + e + ') + "'


def I(e):
    return '" + I2S(' + e + ') + "'


DES = {
    0: '"El jefe tiene|n+' + P('7.5 * a') + ' % de vida."',
    1: '"El jefe llega con|n' + I('2 * ai') + ' élites a su lado."',
    2: '"Con media vida, el jefe|nataca +' + I('50 * ai') + ' % y corre +' + I('30 * ai') + ' %."',
    3: '"El jefe gana " + Mut_Cnt(IMaxBJ(1, R2I(0.5 * a + 0.5)), "mejora", "mejoras") + "|nde súper élite."',
    4: '"Aparecen ' + I('ai') + ' élites más|npor tipo en la oleada."',
    5: '"El ' + I('10 * ai') + ' % de los comunes|nse vuelve élite."',
    6: '"Élites y jefe ganan|n" + Mut_Cnt(IMaxBJ(1, R2I(0.25 * a + 0.5)), "pasiva", "pasivas") + " de súper élite."',
    7: '"Al morir, élites y jefe|nsueltan una explosión de|n' + I('R2I((30. + 15. * Ronda_Numero) * a)') + ' de daño."',
    8: '"Comunes, élites y jefe|ntienen +' + P('12.5 * a') + ' % de vida."',
    9: '"Comunes, élites y jefe|ncorren un ' + P('10. * a') + ' % más."',
    10: '"Los 3 tipos más viejos:|n+' + P('30. * a') + ' % vida, +' + P('25. * a') + ' % daño."',
    11: '"La oleada trae|nun ' + I('20 * ai') + ' % más de unidades."',
    12: '"Un " + Mut_Parte(ai) + " de unidades,|ncon ×' + P('1. + 0.5 * a') + ' de vida y daño."',
    13: '"Élites y jefe devuelven ' + I('2 * ai') + ' %;|nrondas 3, 9 y 10 +' + I('R2I(1.5 * a + 0.5)') + ' arm."',
    14: '"Los de distancia atacan|nun ' + I('R2I(12.5 * a + 0.5)') + ' % más rápido."',
    15: 'Raza_Plural4() + " atacan y|ncorren un ' + I('15 * ai') + ' % más."',
    16: '"La oleada sale antes y|nlos primeros corren +' + P('15. * a') + ' %."',
    17: '"Todos recuperan|n' + P('0.25 * a') + ' % de vida por segundo."',
    130: '"El jefe tiene|n+' + I('R2I(1.25 * a + 0.5)') + ' de armadura."',
    131: '"El jefe recupera|n' + P('0.125 * a') + ' % de vida por segundo."',
    132: '"El jefe ataca un ' + I('R2I(5. * a + 0.5)') + ' %|ny corre un ' + I('R2I(3.75 * a + 0.5)') + ' % más."',
    133: '"Élites y jefe tienen|n+' + P('10. * a') + ' % de vida."',
    134: '"Élites y jefe hacen|nun ' + P('7.5 * a') + ' % más de daño."',
    135: '"Élites y jefe corren y|natacan un ' + I('R2I(5. * a + 0.5)') + ' % más."',
    136: '"Todos tienen|n+' + I('R2I(a + 0.5)') + ' de armadura."',
    137: '"Todos hacen|nun ' + P('10. * a') + ' % más de daño."',
    138: '"Todos atacan|nun ' + I('R2I(7.5 * a + 0.5)') + ' % más rápido."',
    139: '"Cuerpo a cuerpo: +' + P('17.5 * a') + ' %|nde vida y +' + P('5. * a') + ' % carrera."',
    140: '"Pasados 30 s, los que salen|ntienen +' + P('15. * a') + ' % vida y +' + P('10. * a') + ' % daño."',
    141: '"El ' + I('10 * ai') + ' % de los enemigos|nexplota al morir."',
    142: '"El jefe hace|nun ' + P('5. * a') + ' % más de daño."',
    143: '"El jefe: +' + I('R2I(0.75 * a + 0.5)') + ' de armadura|ny +' + P('2.5 * a') + ' % de vida."',
    144: '"El jefe ataca|nun ' + I('R2I(3.75 * a + 0.5)') + ' % más rápido."',
    145: '"El jefe corre|nun ' + P('2.5 * a') + ' % más."',
    146: '"El jefe: +' + P('3.75 * a') + ' % de vida|ny +' + P('2.5 * a') + ' % de daño."',
    147: '"El jefe: +' + P('5. * a / 3.') + ' % de vida, daño,|ncarrera y ataque."',
    148: '"Élites y jefe tienen|n+' + I('R2I(0.5 * a + 0.5)') + ' de armadura."',
    149: '"Élites y jefe recuperan|n' + P('0.125 * a') + ' % de vida por segundo."',
}
assert sorted(DES) == sorted(x for x, _ in ICONOS)
ramas = []
for k, x in enumerate(sorted(DES)):
    e = DES[x].replace(' + ""', '').replace('"" + ', '')
    ramas.append('    %s x == %d then\n        return %s\n' % ('if' if k == 0 else 'elseif', x, e))
DESN = ('''// v24g: descripción de la mutación x en el nivel n (con el valor de Mut_Val).
function Mut_DesN takes integer x, integer n returns string
    local integer ai = Mut_Val(IMaxBJ(1, n))
    local real a = ai
''' + ''.join(ramas) + '''    endif
    return Cua_Des[x]
endfunction
''')

# --- Globales ---
cambia('''integer Mut_Tope = 3
''', '''integer Mut_Tope = 3
// v24g: nivel (0-6) de cada mutación; su fuerza (Mut_Val) va en Cua_Activa.
integer array Mut_Nivel
''')

# --- Nivel y valor, antes de Car_MutLibre ---
cambia('''// v22r: mutación al azar que no esté al máximo (Pacto mutante); si todas lo están, cualquiera.
''', '''// v24g: fuerza de una mutación en el nivel n (lo que multiplica cada efecto; 3 era la mutación entera de v23f).
function Mut_Val takes integer n returns integer
    if n <= 0 then
        return 0
    elseif n >= 6 then
        return 8
    endif
    return n + 1
endfunction

// v24g: un nivel más (hasta 6). Pacto mutante y el recuento de Mutación Evo.
function Mut_Subir takes integer x returns nothing
    if x < 0 then
        return
    endif
    if Mut_Nivel[x] < 6 then
        set Mut_Nivel[x] = Mut_Nivel[x] + 1
    endif
    set Cua_Activa[x] = Mut_Val(Mut_Nivel[x])
    set Cua_ActN = Cua_ActN + 1
endfunction

// v22r: mutación al azar que no esté al máximo (Pacto mutante); si todas lo están, cualquiera.
''')
cambia('''        exitwhen Cua_Activa[e] < 3 or t >= 40
''', '''        exitwhen Mut_Nivel[e] < 6 or t >= 40
''')

# --- Nivel de una carta del jugador, tras Car_Contar ---
cambia('''// v22r: bonificación sin tope (105-110).
function Car_EsInf takes integer x returns boolean
''', '''// v24g: nivel tomado de la carta x (categoría e) para p; 0 si no lleva cuenta.
function Car_Nivel takes integer p, integer x, integer e returns integer
    if Car_S[x] > 0 then
        if e < 0 or e > 6 then
            return 0
        endif
        return Car_TomC[p * 112 + e * 16 + Car_S[x] - 1]
    elseif Car_Max[x] > 0 then
        return Car_Tom[p * 200 + x]
    endif
    return 0
endfunction

// v22r: bonificación sin tope (105-110).
function Car_EsInf takes integer x returns boolean
''')
cambia('''    if n == 0 then
        return 105
    endif
    return l[GetRandomInt(0, n - 1)]
endfunction
''', '''    // v24g: sólo las del nivel más bajo (el nivel 2 no sale mientras quede alguna de nivel 1).
    if n > 0 then
        set x = 99
        set j = 0
        loop
            exitwhen j >= n
            set x = IMinBJ(x, Car_Nivel(p, l[j], -1))
            set j = j + 1
        endloop
        set c = 0
        set j = 0
        loop
            exitwhen j >= n
            if Car_Nivel(p, l[j], -1) <= x then
                set l[c] = l[j]
                set c = c + 1
            endif
            set j = j + 1
        endloop
        set n = c
    endif
    if n == 0 then
        return 105
    endif
    return l[GetRandomInt(0, n - 1)]
endfunction
''')
cambia('''    loop
        exitwhen i > 4 or n <= 0
        set j = GetRandomInt(0, n - 1)
        call ArmC_Poner(p, i, lx[j], lt[j])
''', '''    loop
        exitwhen i > 4 or n <= 0
        // v24g: sólo las del nivel más bajo; Subir tier y Arma nueva valen siempre.
        set t = 99
        set j = 0
        loop
            exitwhen j >= n
            if lx[j] != 86 and lx[j] != 87 then
                set t = IMinBJ(t, Car_Nivel(p, lx[j], lt[j]))
            endif
            set j = j + 1
        endloop
        set nu = 0
        set j = 0
        loop
            exitwhen j >= n
            if lx[j] == 86 or lx[j] == 87 or Car_Nivel(p, lx[j], lt[j]) <= t then
                set u[nu] = j
                set nu = nu + 1
            endif
            set j = j + 1
        endloop
        set j = u[GetRandomInt(0, nu - 1)]
        call ArmC_Poner(p, i, lx[j], lt[j])
''')

# --- Ayudas de texto y color, antes de Mut_GanaDes ---
cambia('''function Mut_GanaDes takes integer k returns string
''', '''// v24g: número con coma y hasta 3 decimales, sin ceros al final.
function Mut_Pc takes real v returns string
    local integer n = R2I(v * 1000. + 0.5)
    local integer e = n / 1000
    local integer f = n - e * 1000
    if f == 0 then
        return I2S(e)
    elseif ModuloInteger(f, 100) == 0 then
        return I2S(e) + "," + I2S(f / 100)
    elseif ModuloInteger(f, 10) == 0 then
        if f < 100 then
            return I2S(e) + ",0" + I2S(f / 10)
        endif
        return I2S(e) + "," + I2S(f / 10)
    elseif f < 10 then
        return I2S(e) + ",00" + I2S(f)
    elseif f < 100 then
        return I2S(e) + ",0" + I2S(f)
    endif
    return I2S(e) + "," + I2S(f)
endfunction

function Mut_Cnt takes integer n, string uno, string varios returns string
    if n == 1 then
        return "1 " + uno
    endif
    return I2S(n) + " " + varios
endfunction

// v24g: Pocos pero fuertes: 1 / (1 + valor) de las unidades.
function Mut_Parte takes integer v returns string
    if v <= 2 then
        return "tercio"
    elseif v == 3 then
        return "cuarto"
    elseif v == 4 then
        return "quinto"
    elseif v == 5 then
        return "sexto"
    elseif v == 6 then
        return "séptimo"
    endif
    return "noveno"
endfunction

// v24g: color del tier del nivel n (T1 amarillo .. T6 rojo, como Arm_TierTexto), en Her_R/G/B o como código.
function Mut_TierRGB takes integer n returns nothing
    set Her_R = 253
    set Her_G = 234
    set Her_B = 0
    if n == 2 then
        set Her_R = 101
        set Her_G = 253
        set Her_B = 0
    elseif n == 3 then
        set Her_R = 0
        set Her_G = 227
        set Her_B = 253
    elseif n == 4 then
        set Her_R = 40
        set Her_G = 110
        set Her_B = 255
    elseif n == 5 then
        set Her_R = 150
        set Her_G = 60
        set Her_B = 255
    elseif n >= 6 then
        set Her_R = 253
        set Her_G = 30
        set Her_B = 30
    endif
endfunction

function Mut_TierCol takes integer n returns string
    if n == 2 then
        return "|cff65fd00"
    elseif n == 3 then
        return "|cff00e3fd"
    elseif n == 4 then
        return "|cff286eff"
    elseif n == 5 then
        return "|cff963cff"
    elseif n >= 6 then
        return "|cfffd1e1e"
    endif
    return "|cfffdea00"
endfunction

// v24g: nivel que se enseña de la mutación x a p: al votar, el que tendría; en el resultado, el que tiene.
function Mut_NivVer takes integer p, integer x returns integer
    if x < 0 then
        return 1
    elseif Cua_Modo[p] == 2 then
        return IMaxBJ(1, Mut_Nivel[x])
    endif
    return IMinBJ(6, Mut_Nivel[x] + 1)
endfunction

''' + DESN + '''
function Mut_DesV takes integer p, integer x returns string
    if x < 0 then
        return ""
    elseif Mut_Es(x) then
        return Mut_DesN(x, Mut_NivVer(p, x))
    endif
    return Cua_Des[x]
endfunction

function Mut_GanaDes takes integer k returns string
''')
cambia('''        set s = "|cffffcc00" + Cua_Nom[Cua_Gana[k]] + "|r|n" + Mut_Para(Cua_Gana[k]) + "|n" + Cua_Des[Cua_Gana[k]]
''', '''        // v24g: con el color y el valor de su nivel.
        set s = Mut_TierCol(Mut_Nivel[Cua_Gana[k]]) + Cua_Nom[Cua_Gana[k]] + " · Nivel " + I2S(Mut_Nivel[Cua_Gana[k]]) + "|r|n" + Mut_Para(Cua_Gana[k]) + "|n" + Mut_DesN(Cua_Gana[k], Mut_Nivel[Cua_Gana[k]])
''')
cambia('''        set s = s + "|n|n|cffffcc00" + Cua_Nom[Cua_Gana[3 + k]] + "|r|n" + Mut_Para(Cua_Gana[3 + k]) + "|n" + Cua_Des[Cua_Gana[3 + k]]
''', '''        set s = s + "|n|n" + Mut_TierCol(Mut_Nivel[Cua_Gana[3 + k]]) + Cua_Nom[Cua_Gana[3 + k]] + " · Nivel " + I2S(Mut_Nivel[Cua_Gana[3 + k]]) + "|r|n" + Mut_Para(Cua_Gana[3 + k]) + "|n" + Mut_DesN(Cua_Gana[3 + k], Mut_Nivel[Cua_Gana[3 + k]])
''')

# --- Purga: un nivel menos ---
cambia('''    // v23f: sin niveles: fuera entera (o un refuerzo).
    set Cua_Activa[x] = IMaxBJ(0, Cua_Activa[x] - 3)
    set Cua_ActN = IMaxBJ(0, Cua_ActN - 1)
    call DisplayTimedTextToForce(GetPlayersAll(), 6., "|cff9cffb0Purga|r: se quita " + Cua_Nom[x] + ".")
''', '''    // v24g: un nivel menos.
    set Mut_Nivel[x] = IMaxBJ(0, Mut_Nivel[x] - 1)
    set Cua_Activa[x] = Mut_Val(Mut_Nivel[x])
    set Cua_ActN = IMaxBJ(0, Cua_ActN - 1)
    if Mut_Nivel[x] > 0 then
        call DisplayTimedTextToForce(GetPlayersAll(), 6., "|cff9cffb0Purga|r: " + Cua_Nom[x] + " baja a nivel " + I2S(Mut_Nivel[x]) + ".")
    else
        call DisplayTimedTextToForce(GetPlayersAll(), 6., "|cff9cffb0Purga|r: se quita " + Cua_Nom[x] + ".")
    endif
''')

# --- Panel de mutaciones activas ---
cambia('''            // v23f: ×2 sólo con refuerzo (cada mutación entra con 3).
            if Cua_Activa[x] > 3 then
                set s = s + " |cffffcc00×" + I2S(Cua_Activa[x] / 3) + "|r"
            endif
''', '''            // v24g: nivel con el color de su tier.
            set s = s + " " + Mut_TierCol(Mut_Nivel[x]) + "Nv " + I2S(Mut_Nivel[x]) + "|r"
''')
cambia('''        set s = Cua_Nom[x]
        if Cua_Activa[x] > 3 then
            set s = s + " ×" + I2S(Cua_Activa[x] / 3)
        endif
        call Cua_Centro(p, Pan_TT[6], s, 210, 650, 0.024)
        call SetTextTagColor(Pan_TT[6], 255, 120, 130, 255)
''', '''        // v24g: nombre y nivel con el color de su tier.
        set s = Cua_Nom[x] + " · Nivel " + I2S(Mut_Nivel[x])
        call Cua_Centro(p, Pan_TT[6], s, 210, 650, 0.024)
        call Mut_TierRGB(Mut_Nivel[x])
        call SetTextTagColor(Pan_TT[6], Her_R, Her_G, Her_B, 255)
''')
cambia('''        call Cua_Izq(p, Pan_TT[8], s + Cua_Des[x], 95, 722, 0.021)
''', '''        call Cua_Izq(p, Pan_TT[8], s + Mut_DesN(x, Mut_Nivel[x]), 95, 722, 0.021)
''')

# --- Texto de nivel en la carta ---
cambia('''    elseif Cua_Activa[x] >= 3 then
        return "|n|cffffcc00Ya activa: refuerzo ×" + I2S(Cua_Activa[x] / 3 + 1) + "|r"
    endif
    return ""
endfunction
''', '''    elseif Cua_Modo[p] == 2 then
        return "|n" + Mut_TierCol(Mut_NivVer(p, x)) + "Nivel " + I2S(Mut_NivVer(p, x)) + "/6|r"
    elseif Mut_Nivel[x] >= 6 then
        return "|n|cffffcc00Nivel máximo (6/6)|r"
    endif
    // v24g: nivel que tendría al votarla, con el color de su tier.
    return "|n" + Mut_TierCol(Mut_NivVer(p, x)) + "Nivel " + I2S(Mut_NivVer(p, x)) + "/6|r"
endfunction
''')

# --- Colores de la carta de mutación: aro, banda, nombre y descripción ---
cambia('''                if not inicio and Cua_EsCarta(p) then
                    call Her_Tinte(p, c / 2)
                    set r = Her_R
                    set g = Her_G
                    set b = Her_B
                endif
''', '''                if not inicio and Cua_EsCarta(p) then
                    call Her_Tinte(p, c / 2)
                    set r = Her_R
                    set g = Her_G
                    set b = Her_B
                elseif not inicio and Mut_Es(Cua_Item(p, c / 2)) then
                    // v24g: aro de la mutación con el color del tier de su nivel.
                    call Mut_TierRGB(Mut_NivVer(p, Cua_Item(p, c / 2)))
                    set r = Her_R
                    set g = Her_G
                    set b = Her_B
                endif
''')
cambia('''                    set fr = 230
                    set fg = 50
                    set fb = 60
                    set Her_R = 235
                    set Her_G = 60
                    set Her_B = 60
                    set ba = a
''', '''                    set fr = 230
                    set fg = 50
                    set fb = 60
                    // v24g: banda con el color del tier de su nivel.
                    call Mut_TierRGB(Mut_NivVer(p, Cua_Item(p, k)))
                    set ba = a
''')
cambia('''                call Cua_Centro(p, Cua_TN[c], Cua_Nom[Cua_Item(p, c)], Cua_PX(s), 440, 0.025)
                call SetTextTagColor(Cua_TN[c], 235, 240, 245, 255)
''', '''                call Cua_Centro(p, Cua_TN[c], Cua_Nom[Cua_Item(p, c)], Cua_PX(s), 440, 0.025)
                call SetTextTagColor(Cua_TN[c], 235, 240, 245, 255)
                // v24g: nombre de la mutación con el color del tier de su nivel.
                if not inicio and Mut_Es(Cua_Item(p, c)) then
                    call Mut_TierRGB(Mut_NivVer(p, Cua_Item(p, c)))
                    call SetTextTagColor(Cua_TN[c], Her_R, Her_G, Her_B, 255)
                endif
''')
cambia('''Cua_Des[Cua_Item(p, c)] + Mut_NivTxt(p, Cua_Item(p, c))''', '''Mut_DesV(p, Cua_Item(p, c)) + Mut_NivTxt(p, Cua_Item(p, c))''')

# --- Sorteo por agotamiento ---
cambia('Cua_Activa[x] >= Mut_Tope', 'Mut_Nivel[x] >= Mut_Tope', 2)
cambia('''function Cua_Libres takes integer ini, integer tam returns integer
    local integer n = 0
    local integer v = ini
    // v22u: [ini, ini + tam) en Mut_V.
    loop
        exitwhen v >= ini + tam
        if Cua_Activa[Mut_V[v]] < 3 then
            set n = n + 1
        endif
        set v = v + 1
    endloop
    set Mut_Tope = 3
    // v23f: hacen falta 2 por paso.
    if n < 2 then
''', '''// v24g: mutaciones del grupo [ini, ini + tam) por debajo del nivel tope.
function Mut_Bajo takes integer ini, integer tam, integer tope returns integer
    local integer n = 0
    local integer v = ini
    loop
        exitwhen v >= ini + tam
        if Mut_Nivel[Mut_V[v]] < tope then
            set n = n + 1
        endif
        set v = v + 1
    endloop
    return n
endfunction

// v24g: sólo el nivel más bajo del grupo; con menos que cuadros (Cua_NE), también el siguiente. Mut_Tope es un nivel.
function Cua_Libres takes integer ini, integer tam returns integer
    local integer n
    local integer v = ini
    local integer m = 6
    loop
        exitwhen v >= ini + tam
        set m = IMinBJ(m, Mut_Nivel[Mut_V[v]])
        set v = v + 1
    endloop
    set Mut_Tope = IMinBJ(6, m + 1)
    set n = Mut_Bajo(ini, tam, Mut_Tope)
    if n < Cua_NE and Mut_Tope < 6 then
        set Mut_Tope = Mut_Tope + 1
        set n = Mut_Bajo(ini, tam, Mut_Tope)
    endif
    // v23f: hacen falta 2 por paso.
    if n < 2 then
''')
cambia('''    if Cua_Activa[x] < 3 then
        set Cua_Activa[x] = 3
    else
        set Cua_Activa[x] = Cua_Activa[x] + 3
    endif
    set Cua_ActN = Cua_ActN + 1
endfunction
''', '''    // v24g: un nivel más.
    call Mut_Subir(x)
endfunction
''')
cambia('''        // v23f: entera (3) o, si ya estaba, refuerzo.
        set Cua_Activa[e] = Cua_Activa[e] + 3
        set Cua_ActN = Cua_ActN + 1
''', '''        // v24g: un nivel más.
        call Mut_Subir(e)
''')

# --- Iconos ---
for i, (x, nom) in enumerate(ICONOS):
    a = src.count("    set Cua_Tex[%d] = 'DC" % x)
    assert a == 1, (x, a)
    j = src.index("    set Cua_Tex[%d] = 'DC" % x)
    k = src.index('\n', j)
    src = src[:j] + "    set Cua_Tex[%d] = '%s' // v24g: BTN%s" % (x, rid(i), nom) + src[k:]

# --- Sed de sangre y Codicia sin bloquear la suerte ---
cambia('''    set Cua_Des[33] = "+50 % de daño de armas;|nlas runas de vida no curan."
''', '''    set Cua_Des[33] = "+50 % de daño de armas;|nlas runas de vida curan la mitad."
''')
cambia('''    set Cua_Des[34] = "+100 % de oro de bolsas;|nsuerte a 0 y no sube."
''', '''    set Cua_Des[34] = "+150 de oro en cada descanso;|nla suerte sube la mitad."
''')
cambia('''    if Cur_Tipo[i] == 0 and Her_Sed[p] then
        set h = null
        set c = null
        return false
    endif
''', '')
cambia('''        call SetWidgetLife(h, RMinBJ(m, GetWidgetLife(h) + 0.25 * m))
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\\\Spells\\\\Items\\\\AIhe\\\\AIheTarget.mdl", h, "origin"))
''', '''        // v24g: Sed de sangre cura la mitad (antes no se podían coger).
        if Her_Sed[p] then
            call SetWidgetLife(h, RMinBJ(m, GetWidgetLife(h) + 0.125 * m))
        else
            call SetWidgetLife(h, RMinBJ(m, GetWidgetLife(h) + 0.25 * m))
        endif
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\\\Spells\\\\Items\\\\AIhe\\\\AIheTarget.mdl", h, "origin"))
''')
cambia('''    elseif x == 34 then
        set Her_Botin[p] = Her_Botin[p] + 1.
        set Her_Suerte[p] = 0
        set Her_Codicia[p] = true
''', '''    elseif x == 34 then
        // v24g: ya no deja la suerte en 0 (Her_Sortear, Bolsa_Coger).
        set Her_Codicia[p] = true
''')
cambia('''            set Her_Suerte[p] = Her_Suerte[p] + IMaxBJ(0, Punt_Estrellas)
            if Her_Codicia[p] then
                set Her_Suerte[p] = 0
            endif
''', '''            // v24g: Codicia: la mitad de suerte y 150 de oro.
            if Her_Codicia[p] then
                set Her_Suerte[p] = Her_Suerte[p] + IMaxBJ(0, Punt_Estrellas) / 2
                call Oro_Dar(p, 150)
            else
                set Her_Suerte[p] = Her_Suerte[p] + IMaxBJ(0, Punt_Estrellas)
            endif
''')
cambia('''    if ModuloInteger(Punt_BolsasJ[p], 5) == 0 and not Her_Codicia[p] then
''', '''    // v24g: con Codicia, +1 cada 10 bolsas (antes nunca).
    if ModuloInteger(Punt_BolsasJ[p], IntegerTertiaryOp(Her_Codicia[p], 10, 5)) == 0 then
''')
cambia('''"Bolsa " + I2S(ModuloInteger(Punt_BolsasJ[p] - 1, 5) + 1) + "/5"''',
       '''"Bolsa " + I2S(ModuloInteger(Punt_BolsasJ[p] - 1, IntegerTertiaryOp(Her_Codicia[p], 10, 5)) + 1) + "/" + I2S(IntegerTertiaryOp(Her_Codicia[p], 10, 5))''')

assert 'Cua_Activa[x] / 3' not in src and 'Cua_Activa[e] + 3' not in src
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v24g: %d descripciones por nivel, %d iconos' % (len(DES), len(ICONOS)))
