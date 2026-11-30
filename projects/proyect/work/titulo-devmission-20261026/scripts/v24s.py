#!/usr/bin/env python3
"""v24s (26/11/2026), sobre el j de v24r: cartas a 7 tiers y subida T1 -> T2 de las cartas al pasar de mapa.

Pedido de Leon del 26/11 (tercera parte): "adaptar todas las cartas a 7 tiers" y, al cambiar de mapa, que las mejoras
de tier/nivel 1 suban solas, salvo las Raras y Únicas del jugador.
- Calidad de carta q = tier - 1 (0..6): T6 = 5 naranja, T7 = 6 rojo. El lila de las malditas pasa a un código propio
  (Her_ColorTxt(9)); las malditas, Purga y Rara siguen igual.
- Her_Tabla pasa de x*5+q a x*7+q; T6 y T7 de cada carta = T5 + 1 y 2 veces el último salto (T5 - T4), sobre los
  valores efectivos (V24k_Cartas manda); Perforación y Perdigones 2 y 3; las de valor fijo no cambian.
- Tiradas: las normales siguen hasta T3; las compradas (Her_TiraCalBruto) llegan a T6 con más de 105 y a T7 con más
  de 115 (sólo con suerte, Trébol o estrellas).
- Subir tier: la carta lleva el color del tier nuevo (T6 naranja, T7 rojo). Técnicas: su T6 (el máximo) es naranja.
- Etapa_Subir: cada carta T1 del registro del jugador (Pan_HX/HQ) sube a T2 aplicando sólo la diferencia de valor
  (Her_SubirCarta). No suben técnicas, malditas, Rara ni las cartas de valor fijo (Únicas: Impulso, Pacto, Batería…).
Uso: v24s.py ENTRADA.j SALIDA.j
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


def funcion(nombre):
    i = src.index('\nfunction ' + nombre + ' takes') + 1
    j = src.index('\nendfunction', i) + len('\nendfunction')
    return i, j


def en_funcion(nombre, viejo, nuevo, veces=1):
    global src
    i, j = funcion(nombre)
    cuerpo = src[i:j]
    viejo, nuevo = U(viejo), U(nuevo)
    assert cuerpo.count(viejo) == veces, (nombre, cuerpo.count(viejo), viejo[:120])
    src = src[:i] + cuerpo.replace(viejo, nuevo) + src[j:]


def antes_de(nombre, texto):
    global src
    i = src.index('\nfunction ' + nombre + ' takes') + 1
    src = src[:i] + U(texto) + src[i:]


# 1. Valores efectivos de Her_Tabla (V24k_Cartas se ejecuta la última) y nuevo índice x*7+q.
pat = re.compile(r'set Her_Tabla\[(\d+)\] = (-?\d+)\n')
val = {}
for nombre in ('Tec_Init', 'Cua_Construir', 'V24k_Cartas'):
    i, j = funcion(nombre)
    for m in pat.finditer(src[i:j]):
        val[int(m.group(1))] = int(m.group(2))
assert len(val) == 205 and all(n // 5 * 5 + q in val for n in val for q in range(5)), len(val)
src = pat.sub(lambda m: f'set Her_Tabla[{int(m.group(1)) // 5 * 7 + int(m.group(1)) % 5}] = {m.group(2)}\n', src)
assert len(re.findall(r'set Her_Tabla\[', src)) == 285
cambia('    return Her_Tabla[x * 5 + q]', '    return Her_Tabla[x * 7 + q]')
nuevos = '    // v24s: T6 y T7 de cada carta (T5 + 1 y 2 veces el último salto).\n'
tabla = []
for x in sorted({n // 5 for n in val}):
    v = [val[x * 5 + q] for q in range(5)]
    if x in (117, 118):
        t6, t7 = 2, 3
    else:
        d = v[4] - v[3]
        t6, t7 = v[4] + d, v[4] + 2 * d
    tabla.append((x, v, t6, t7))
    nuevos += f'    set Her_Tabla[{x * 7 + 5}] = {t6}\n    set Her_Tabla[{x * 7 + 6}] = {t7}\n'
i, j = funcion('V24k_Cartas')
k = src.rindex('\nendfunction', i, j) + 1
src = src[:k] + nuevos + src[k:]

# 2. Colores de calidad: 5 naranja, 6 rojo; malditas lila con el código 9.
en_funcion('Her_ColorTxt', '''    elseif q == 5 then
        set Her_R = 192
        set Her_G = 112
        set Her_B = 255
    elseif q == 6 then''', '''    elseif q == 5 then
        set Her_R = 253
        set Her_G = 122
        set Her_B = 0
    elseif q == 9 then
        set Her_R = 192
        set Her_G = 112
        set Her_B = 255
    elseif q == 6 then''')
cambia('call Her_ColorTxt(5)', 'call Her_ColorTxt(9)', 2)
en_funcion('Her_Tinte', '''    elseif q == 6 then
        set Her_R = 225''', '''    elseif q == 5 then
        set Her_R = 235
        set Her_G = 120
        set Her_B = 20
    elseif q == 6 then
        set Her_R = 225''')

# 3. Calidades nuevas.
en_funcion('Her_TiraCalBruto', '''    if r > 97 then
        return 4''', '''    if r > 115 then
        return 6
    elseif r > 105 then
        return 5
    elseif r > 97 then
        return 4''')
en_funcion('ArmC_Poner', '''        set Her_Cal[k] = t - 1
        if t >= 6 then
            set Her_Cal[k] = 6
        endif
''', '''        // v24s: color del tier nuevo (T6 naranja = 5, T7 rojo = 6).
        set Her_Cal[k] = t - 1
''')
en_funcion('HerC_AbrirA', ' or (t < 5 and Her_Cal[k + c] != t) or (t >= 5 and Her_Cal[k + c] != 6) then',
           ' or Her_Cal[k + c] != t then')
en_funcion('Tec_Cal', '''    elseif t >= 6 then
        return 6''', '''    elseif t >= 6 then
        // v24s: T6 de técnica (su máximo) naranja.
        return 5''')
en_funcion('Cua_Hacer', 'set Her_Cal[k] = IMinBJ(4, Her_Cal[k])', 'set Her_Cal[k] = IMinBJ(6, Her_Cal[k])')

# 4. Subida T1 -> T2 de las cartas al pasar de mapa.
antes_de('Etapa_Subir', '''// v24s: aplica a p sólo la diferencia de la carta x de valor a a valor b (subida de tier al pasar de mapa).
function Her_SubirCarta takes integer p, integer x, integer a, integer b, integer e returns nothing
    local unit u = Game_Hero[p]
    local integer d = b - a
    local integer i
    local integer ev
    local real f = d / 100.
    if e < 0 or e > 6 then
        set e = 1
    endif
    set i = p * 7 + e
    if x == 20 or x == 108 then
        set Her_Filo[p] = Her_Filo[p] + f
    elseif x == 21 or x == 105 then
        if u != null then
            call BM_VidaMax(u, d)
            call SetWidgetLife(u, GetWidgetLife(u) + d)
        endif
    elseif x == 22 or x == 106 then
        if u != null then
            call SetUnitMoveSpeed(u, GetUnitMoveSpeed(u) + d)
        endif
        set Her_Zancada[p] = Her_Zancada[p] + d
        if Game_Pair[p] != 0 then
            set s__GroundMotion_speed[s__RapidPair_motion[Game_Pair[p]]] = 350. + Her_Zancada[p]
        endif
    elseif x == 23 then
        set Her_Crit[p] = Her_Crit[p] + f
    elseif x == 26 or x == 107 then
        set Her_Botin[p] = Her_Botin[p] + f
    elseif x == 18 or x == 37 then
        set Her_Interes[p] = Her_Interes[p] + d
    elseif x == 19 or x == 110 then
        set Her_Iman[p] = Her_Iman[p] + d
    elseif x == 38 then
        set Her_Doble[p] = Her_Doble[p] + f
    elseif x == 83 or x == 109 then
        set Arm_Calibre[i] = Arm_Calibre[i] + f
    elseif x == 84 then
        set Arm_Agil[i] = RMinBJ(0.6, Arm_Agil[i] + f)
    elseif x == 25 then
        set Dash_RecRed[p] = RMinBJ(1. - 3.5 / 6., Dash_RecRed[p] + f)
        set Dash_DistB[p] = RMinBJ(0.6, Dash_DistB[p] + f)
    elseif x == 78 then
        set Dash_DistB[p] = RMinBJ(0.36, Dash_DistB[p] + f)
    elseif x == 79 then
        set Dash_DurB[p] = RMinBJ(0.3, Dash_DurB[p] + f)
    elseif x == 121 then
        if u != null then
            call BM_Add(u, 2, d)
        endif
    elseif x == 122 then
        if u != null then
            call BM_Add(u, 0, d)
            set ev = 5 * IMaxBJ(1, (b + 1) / 3) - 5 * IMaxBJ(1, (a + 1) / 3)
            if ev > 0 then
                if Her_Evasion[p] >= 5 then
                    call UnitRemoveAbility(u, 'SpE0' + Her_Evasion[p] / 5 - 1)
                endif
                set Her_Evasion[p] = IMinBJ(50, Her_Evasion[p] + ev)
                call UnitAddAbility(u, 'SpE0' + Her_Evasion[p] / 5 - 1)
                call UnitMakeAbilityPermanent(u, true, 'SpE0' + Her_Evasion[p] / 5 - 1)
            endif
        endif
    elseif x == 123 then
        set Her_Robo[p] = Her_Robo[p] + 0.5 * f
        set Her_CuraK[p] = Her_CuraK[p] + d
        set Vamp_Reg[p] = Vamp_Reg[p] + RMinBJ(0.25 + 0.25 * b, 1.) + RMaxBJ(0., 0.5 * (b - 3)) - RMinBJ(0.25 + 0.25 * a, 1.) - RMaxBJ(0., 0.5 * (a - 3))
    elseif x == 124 then
        set Her_CuraK[p] = Her_CuraK[p] + d
    elseif x == 125 then
        set Her_Aliento[p] = Her_Aliento[p] + d
    elseif x == 126 then
        set Her_Trebol[p] = Her_Trebol[p] + d
    elseif x == 115 then
        set Arm_BMag[i] = Arm_BMag[i] + f
        set Arm_BRes[i] = Arm_BRes[i] + f
        set Arm_Agil[i] = RMinBJ(0.6, Arm_Agil[i] + 0.7 * f)
    elseif x >= 111 and x <= 120 then
        call Car_ArmAplicar(p, x, d, e)
    endif
    set u = null
endfunction

// v24s: las cartas T1 que p ya tiene pasan a T2 (salvo técnicas, malditas, Rara y las de valor fijo).
function Her_SubirT1 takes integer p returns integer
    local integer i = 0
    local integer n = 0
    local integer x
    local integer a
    local integer b
    loop
        exitwhen i >= Pan_HN[p]
        set x = Pan_HX[p * 60 + i]
        if Pan_HQ[p * 60 + i] == 0 and x >= 18 and x != 85 and not Tec_EsTec(x) and not Her_EsMaldita(x) then
            set a = Her_Valor(x, 0)
            set b = Her_Valor(x, 1)
            if b > a then
                call Her_SubirCarta(p, x, a, b, Pan_HT[p * 60 + i])
                set Pan_HQ[p * 60 + i] = 1
                set n = n + 1
            endif
        endif
        set i = i + 1
    endloop
    return n
endfunction

''')
en_funcion('Etapa_Subir', '''                call Arm_AlDia(p, c)
                set c = c + 1
            endloop
''', '''                call Arm_AlDia(p, c)
                set c = c + 1
            endloop
            set Her_CartasT1 = Her_SubirT1(p)
''')
cambia('integer Her_TipoSel = 0\n', 'integer Her_TipoSel = 0\ninteger Her_CartasT1 = 0\n')

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
if len(sys.argv) > 3:
    with open(sys.argv[3], 'w', encoding='utf-8') as f:
        for x, v, t6, t7 in tabla:
            print(x, *v, t6, t7, sep='\t', file=f)
print('v24s: cartas a 7 tiers,', len(tabla), 'tablas')
