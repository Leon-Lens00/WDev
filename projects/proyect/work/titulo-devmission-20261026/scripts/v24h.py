#!/usr/bin/env python3
"""v24h (25/11/2026), sobre v24g: 5 oleadas por defecto, 4+4 mejoras del jugador por oleada y la súper élite como
mutación de élite con niveles (plan docs/planes/devmission-rework-v24f.md, puntos 7 y 9).

- 5 oleadas: Ronda_Numero sigue siendo la dificultad (1..10) y sube de Ronda_Paso en Ronda_Paso (2; 1 = el modo de 10
  oleadas, que queda para elegirlo después). Las oleadas son las dificultades 2, 4, 6, 8 y 10: composición, vida, tiers
  de armas (Arm_Req/Ronda_Pasadas), música y final siguen la dificultad. Lo que se muestra ("Wave n", "Mutación Evo ·
  oleada n") es el número de oleada.
- Mejoras de enemigo: siguen 2 por grupo en cada paso de Mutación Evo (sin cambio).
- Mejoras del jugador por oleada dobles: Armas 4 elecciones (2 la primera vez; antes 2 y 1) y 4 pasos del héroe (antes
  2). Los pasos del héroe ocupan 5 casillas cada uno en Cua_HCand/Her_Cal/Her_Tipo: el bloque de cada jugador pasa de
  40 a 50 (4 base + 5 extra + la mano de Armas en 45). Her_Mald sigue en 40 (indexado por carta, no por paso).
- Súper élite (antes salía en todas las oleadas): ahora es la mutación 150 del grupo de élites (Mut_V 22; comunes
  23-38). Sin ella no hay panel de 4 casillas. Con ella, cada tirada sortea calidades 0-4 (Sup_Cal): más nivel, más
  probabilidad de calidad alta. Vida y daño ×M sobre la base (Bono_Base y Sup_Base, sin bonos anteriores); las
  estadísticas por calidad: daño % de la base, armadura, robo de vida, vel. de ataque, evasión, regeneración % de la
  vida base y carrera (antes por ronda, con daño plano de hasta 200). También el jefe, a la mitad de vida y daño extra.
Uso: v24h.py ENTRADA.j SALIDA.j
"""
import re
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from iconos_mut_v24h import ICONOS, rid

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:120])
    src = src.replace(viejo, nuevo)


# ---------------------------------------------------------------- 5 oleadas
cambia('integer Ronda_Numero = 1\n', '''// v24h: dificultad de la oleada (1..10); sube Ronda_Paso por oleada (2 = 5 oleadas; 1 = 10).
integer Ronda_Numero = 2
integer Ronda_Paso = 2
''')
cambia('''        set Ronda_Numero = Ronda_Numero + 1
        call Ronda_Lanzar()''', '''        set Ronda_Numero = Ronda_Numero + Ronda_Paso
        call Ronda_Lanzar()''')
cambia('''    set Ronda_Numero = Ronda_Numero + 1
    call Ronda_Lanzar()''', '''    set Ronda_Numero = Ronda_Numero + Ronda_Paso
    call Ronda_Lanzar()''')
OLA = '(Ronda_Numero + Ronda_Paso - 1) / Ronda_Paso'
cambia('"|cffff3333FIRST BLOOD|r (Wave " + I2S(Ronda_Numero) + ")"',
       '"|cffff3333FIRST BLOOD|r (Wave " + I2S(%s) + ")"' % OLA)
cambia('set t="Wave " + I2S(Ronda_Numero)', 'set t="Wave " + I2S(%s)' % OLA)
cambia('"Mutación Evo · oleada " + I2S(Ronda_Numero + 1)', '"Mutación Evo · oleada " + I2S(%s + 1)' % OLA)

# ---------------------------------------------------------------- 4 + 4 mejoras del jugador
n40 = len(re.findall(r'p \* 40\b', src))
src = re.sub(r'p \* 40\b', 'p * 50', src)
src = src.replace('Her_Mald[p * 50', 'Her_Mald[p * 40')
assert len(re.findall(r'p \* 50\b', src)) == n40 - 6, (n40, len(re.findall(r'p \* 50\b', src)))
for a, b in ((35, 45), (36, 46), (37, 47), (38, 48), (39, 49)):
    src = src.replace('p * 50 + %d' % a, 'p * 50 + %d' % b)
cambia('(k - 35) / 40', '(k - 45) / 50', 3)
assert not re.search(r'p \* 50 \+ 3[5-9]', src)
cambia('''function Her_FinDe takes integer p returns integer
    return 5 + Her_Extra[p]''', '''function Her_FinDe takes integer p returns integer
    // v24h: 4 pasos del héroe por oleada (antes 2).
    return 7 + Her_Extra[p]''')
cambia('''    if k < 2 then
        return "Mejora del héroe (" + I2S(k + 1) + "/2)"
    endif
    set x = Her_ExTipo[p * 8 + k - 2]''', '''    if k < 4 then
        return "Mejora del héroe (" + I2S(k + 1) + "/4)"
    endif
    set x = Her_ExTipo[p * 8 + k - 4]''')
cambia('Cua_Paso[p] >= 5', 'Cua_Paso[p] >= 7', 3)
cambia('Cua_Paso[p] - 5]', 'Cua_Paso[p] - 7]', 6)
cambia('2 + Her_Extra[p]', '4 + Her_Extra[p]', 17)
cambia('''                    if j < 2 then
                        set lx[m] = 6
                        set ln[m] = -1
                    else
                        set lx[m] = Her_ExTipo[p * 8 + j - 2]
                        set ln[m] = Her_ExMin[p * 8 + j - 2]''', '''                    if j < 4 then
                        set lx[m] = 6
                        set ln[m] = -1
                    else
                        set lx[m] = Her_ExTipo[p * 8 + j - 4]
                        set ln[m] = Her_ExMin[p * 8 + j - 4]''')
cambia('''            call Her_Cartas(p, p * 50, g)
            call Her_Cartas(p, p * 50 + 5, false)
''', '''            call Her_Cartas(p, p * 50, g)
            call Her_Cartas(p, p * 50 + 5, false)
            // v24h: 4 pasos del héroe por oleada.
            call Her_Cartas(p, p * 50 + 10, false)
            call Her_Cartas(p, p * 50 + 15, false)
''')
cambia('''            // v20w: 2 elecciones de Armas por oleada (1 la primera vez); las que no se eligen se acumulan, hasta 8.
            if not Her_Ok then
                set ArmC_Quedan[p] = 1
            else
                set ArmC_Quedan[p] = IMinBJ(8, ArmC_Quedan[p] + 2)
            endif''', '''            // v20w: 2 elecciones de Armas por oleada (1 la primera vez); las que no se eligen se acumulan, hasta 8.
            // v24h: 4 por oleada (2 la primera vez).
            if not Her_Ok then
                set ArmC_Quedan[p] = 2
            else
                set ArmC_Quedan[p] = IMinBJ(8, ArmC_Quedan[p] + 4)
            endif''')
cambia('en total, como mucho 7 pasos (2 + 5 extra)', 'en total, como mucho 9 pasos (4 + 5 extra; v24h)')
cambia('set Cua_PasoNom[3] = "Mejora del héroe (1/2)"', 'set Cua_PasoNom[3] = "Mejora del héroe (1/4)"')
cambia('set Cua_PasoNom[4] = "Mejora del héroe (2/2)"', 'set Cua_PasoNom[4] = "Mejora del héroe (2/4)"')

# ---------------------------------------------------------------- mutación 150: Súper élite
X = 150
icono = dict(ICONOS)[X]
cambia('''function Mut_Es takes integer x returns boolean
    return (x >= 0 and x <= 17) or (x >= 130 and x <= 149)''', '''function Mut_Es takes integer x returns boolean
    // v24h: y 150 (Súper élite).
    return (x >= 0 and x <= 17) or (x >= 130 and x <= 150)''')
cambia('''    elseif x < 8 or (x >= 133 and x <= 135) or x == 148 or x == 149 then
        return 1''', '''    elseif x < 8 or (x >= 133 and x <= 135) or x == 148 or x == 149 or x == 150 then
        return 1''')
cambia('exitwhen x > 149\n', 'exitwhen x > 150\n', 6)
cambia('exitwhen i > 149\n', 'exitwhen i > 150\n')
cambia('Mut_V[GetRandomInt(0, 37)]', 'Mut_V[GetRandomInt(0, 38)]', 2)
cambia('Cua_Libres(13, 9)', 'Cua_Libres(13, 10)')
cambia('Cua_Elegir(13, 9,', 'Cua_Elegir(13, 10,')
cambia('Cua_Libres(22, 16)', 'Cua_Libres(23, 16)')
cambia('Cua_ElegirPeso(22, 16,', 'Cua_ElegirPeso(23, 16,')
viejo = '\n'.join('    set Mut_V[%d] = %d' % (22 + i, x) for i, x in
                  enumerate((8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 136, 137, 138, 139, 140, 141))) + '\n'
nuevo = '    set Mut_V[22] = 150 // v24h: Súper élite (élites 13-22, comunes 23-38)\n' + \
    '\n'.join('    set Mut_V[%d] = %d' % (23 + i, x) for i, x in
              enumerate((8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 136, 137, 138, 139, 140, 141))) + '\n'
cambia(viejo, nuevo)
cambia('''    set Cua_Tex[149] = 'DY0M' // v24g: BTNRegenerationAura
''', '''    set Cua_Tex[149] = 'DY0M' // v24g: BTNRegenerationAura
    set Cua_Nom[150] = "Súper élite"
    set Cua_Des[150] = "Élites y jefe (a la mitad) ganan|ntiradas de súper élite."
    set Cua_Tex[150] = '%s' // v24h: BTN%s
''' % (rid(ICONOS.index((X, icono))), icono))
cambia('''    elseif x == 149 then
        return "|cffffa040Élites y jefe|r"
    endif''', '''    elseif x == 149 then
        return "|cffffa040Élites y jefe|r"
    elseif x == 150 then
        return "|cffffa040Élites y jefe|r"
    endif''')
cambia('''    elseif x == 149 then
        return "Élites y jefe recuperan|n" + Mut_Pc(0.125 * a) + " % de vida por segundo."
    endif''', '''    elseif x == 149 then
        return "Élites y jefe recuperan|n" + Mut_Pc(0.125 * a) + " % de vida por segundo."
    elseif x == 150 then
        // v24h: probabilidad de calidad 3-4 (Sup_Cal: > 80 con 1-100 + 6 por nivel).
        return "Tiradas de súper élite;|n" + I2S(14 + 6 * IMaxBJ(1, n)) + " % de calidad alta."
    endif''')

# Globales nuevas de la súper élite.
cambia('integer array Sup_RV\n', '''integer array Sup_RV
// v24h: calidad 0-4 de cada estadística (Sup_Q, Sup_RQ en la tirada), del multiplicador (Sup_QM, Sup_RQM) y su color.
integer array Sup_Q
integer array Sup_QM
integer array Sup_RQ
integer array Sup_RQM
string array Sup_QCol
''')
cambia('''    set Sup_StNom[0] = " de daño"''', '''    set Sup_StNom[0] = " % de daño"''')
cambia('''    set Sup_StNom[5] = " de vida por segundo"''', '''    set Sup_StNom[5] = " % de vida por segundo"''')
cambia('''    set Sup_PaId[0] = 'AIbx'
''', '''    // v24h: colores de calidad 0-4 (T1, T2, T3, T5 y T6 de las armas).
    set Sup_QCol[0] = "fdea00"
    set Sup_QCol[1] = "65fd00"
    set Sup_QCol[2] = "00e3fd"
    set Sup_QCol[3] = "963cff"
    set Sup_QCol[4] = "fd1e1e"
    set Sup_PaId[0] = 'AIbx'
''')

# Sorteo por calidad (antes del sorteo del juego, Sup_Crear).
cambia('''// v18d: sortea un juego de mejoras (sin unidad) y los 12 cambios de la tirada. Código común.
function Sup_Crear takes nothing returns nothing''', '''// v24h: calidad 0-4 con el nivel L de la mutación Súper élite: 1-100 más 6 por nivel sobre el 1.
// Nivel 1: 25 / 30 / 25 / 15 / 5 %; nivel 6: 0 / 24 / 25 / 15 / 36 %.
function Sup_Cal takes integer L returns integer
    local integer x = GetRandomInt(1, 100) + 6 * (IMaxBJ(1, L) - 1)
    if x > 95 then
        return 4
    elseif x > 80 then
        return 3
    elseif x > 55 then
        return 2
    elseif x > 25 then
        return 1
    endif
    return 0
endfunction

// v24h: valor de la estadística t con calidad q (daño y regeneración, sobre la base de cada unidad).
function Sup_StV takes integer t, integer q returns integer
    if t == 0 then
        // % del daño base.
        return 10 + 10 * q
    elseif t == 1 then
        return 1 + 2 * q
    elseif t == 2 or t == 4 then
        // Robo de vida y evasión: múltiplos de 5 (una habilidad por tramo).
        return 5 * (1 + q)
    elseif t == 3 then
        return 10 + 8 * q
    elseif t == 5 then
        // Décimas de % de la vida base por segundo: 0,5 .. 2,5.
        return 5 + 5 * q
    endif
    return 10 + 10 * q
endfunction

// v24h: multiplicador de vida y daño con calidad q: 1,25-1,35 .. 2,45-2,55.
function Sup_MQ takes integer q returns real
    return 1.25 + 0.3 * q + 0.05 * GetRandomInt(0, 2)
endfunction

// v24h: texto de una estadística con su color de calidad.
function Sup_StTxt takes integer t, integer v, integer q returns string
    local string s = I2S(v)
    if t == 5 then
        set s = I2S(v / 10) + "," + I2S(ModuloInteger(v, 10))
    endif
    return "|cff" + Sup_QCol[IMaxBJ(0, IMinBJ(4, q))] + "+" + s + Sup_StNom[t] + "|r"
endfunction

// v18d: sortea un juego de mejoras (sin unidad) y los 12 cambios de la tirada. Código común.
// v24h: por calidad (Sup_Cal con el nivel de la mutación 150), no por ronda.
function Sup_Crear takes nothing returns nothing''')
cambia('''    local integer r = IMaxBJ(1, Ronda_Numero)
    local integer i = Sup_N
    local integer k = 0
    local integer t
    local integer v
    local integer b
    set Sup_N = ModuloInteger(Sup_N + 1, Sup_MAX)
    // v18e: base de la ronda más una suma al azar de 0 a 0,60 (tope ×3).
    set Sup_M[i] = RMinBJ(3., 1.25 + 0.05 * (r - 1) + 0.05 * GetRandomInt(0, 12))''', '''    local integer L = Mut_Nivel[150]
    local integer i = Sup_N
    local integer k = 0
    local integer t
    local integer v
    local integer b
    set Sup_N = ModuloInteger(Sup_N + 1, Sup_MAX)
    set Sup_QM[i] = Sup_Cal(L)
    set Sup_M[i] = Sup_MQ(Sup_QM[i])''')
cambia('''    loop
        exitwhen k > 1
        set t = Sup_St[i * 2 + k]
        set v = IMaxBJ(1, Sup_Valor(t, r))
        if t == 0 then
            set v = IMinBJ(200, v)
        elseif t == 2 or t == 4 then
            // Evasión y robo de vida: una habilidad de un nivel por tramo de 5 % (5-50), redondeado.
            set v = 5 * IMinBJ(10, IMaxBJ(1, (v + 2) / 5))
        elseif t != 6 then
            set v = IMinBJ(127, v)
        endif
        set Sup_Val[i * 2 + k] = v
        set k = k + 1
    endloop''', '''    loop
        exitwhen k > 1
        set Sup_Q[i * 2 + k] = Sup_Cal(L)
        set Sup_Val[i * 2 + k] = Sup_StV(Sup_St[i * 2 + k], Sup_Q[i * 2 + k])
        set k = k + 1
    endloop''')
cambia('''        set Sup_RM[i * 12 + b] = RMinBJ(3., 1.25 + 0.05 * (r - 1) + 0.05 * GetRandomInt(0, 12))''',
       '''        set Sup_RQM[i * 12 + b] = GetRandomInt(0, 4)
        set Sup_RM[i * 12 + b] = Sup_MQ(Sup_RQM[i * 12 + b])''')
cambia('''            set t = Sup_RT[i * 48 + b * 4 + k]
            if t == 2 or t == 4 then
                set Sup_RV[i * 48 + b * 4 + k] = 5 * GetRandomInt(1, 10)
            else
                set Sup_RV[i * 48 + b * 4 + k] = GetRandomInt(1, 60)
            endif''', '''            set Sup_RQ[i * 48 + b * 4 + k] = GetRandomInt(0, 4)
            set Sup_RV[i * 48 + b * 4 + k] = Sup_StV(Sup_RT[i * 48 + b * 4 + k], Sup_RQ[i * 48 + b * 4 + k])''')

# Dar y quitar: sobre la base; el jefe a la mitad; regeneración por unidad guardada en Sup_HT 4.
cambia('''    local integer dano
    local real hp
    local real vida
    if i < 0 or HaveSavedInteger(Sup_HT, h, 3) or not UnitAlive(u) then
        return
    endif
    set hp = GetUnitState(u, UNIT_STATE_MAX_LIFE)
    set vida = GetWidgetLife(u)
    // v23l: sobre la vida base, no sobre la que ya trae bonos.
    set v = R2I(Bono_Base(u) * (Sup_M[i] - 1.) + 0.5)
    call BM_VidaMax(u, v)
    call SetWidgetLife(u, vida * GetUnitState(u, UNIT_STATE_MAX_LIFE) / hp)
    call SaveInteger(Sup_HT, h, 1, v)
    set dano = R2I(Sup_Base(GetUnitTypeId(u)) * (Sup_M[i] - 1.) + 0.5)
    loop
        exitwhen k > 1
        set t = Sup_St[i * 2 + k]
        set v = Sup_Val[i * 2 + k]
        if t == 0 then
            set dano = dano + v
        elseif''', '''    local integer dano
    local integer id = GetUnitTypeId(u)
    local real hp
    local real vida
    local real f
    local real base
    if i < 0 or HaveSavedInteger(Sup_HT, h, 3) or not UnitAlive(u) then
        return
    endif
    // v24h: élites ×M; el jefe (RazaJ_K) con la mitad de lo extra y su daño base (Mut_DanoBase: 2,5 × el común).
    set f = Sup_M[i] - 1.
    if RazaE_K(id) >= 0 then
        set base = Sup_Base(id)
    else
        set f = 0.5 * f
        set base = 2.5 * Sup_Base(Sup_Comun(RazaJ_K(id)))
    endif
    set hp = GetUnitState(u, UNIT_STATE_MAX_LIFE)
    set vida = GetWidgetLife(u)
    // v23l: sobre la vida base, no sobre la que ya trae bonos.
    set v = R2I(Bono_Base(u) * f + 0.5)
    call BM_VidaMax(u, v)
    call SetWidgetLife(u, vida * GetUnitState(u, UNIT_STATE_MAX_LIFE) / hp)
    call SaveInteger(Sup_HT, h, 1, v)
    set dano = R2I(base * f + 0.5)
    loop
        exitwhen k > 1
        set t = Sup_St[i * 2 + k]
        set v = Sup_Val[i * 2 + k]
        if t == 0 then
            // v24h: % del daño base (antes plano por ronda, hasta 200).
            set dano = dano + R2I(base * v / 100. + 0.5)
        elseif t == 5 then
            // v24h: décimas de % de la vida base por segundo.
            set v = R2I(Bono_Base(u) * v / 1000. + 0.5)
            call BM_Add(u, Sup_StHab[t], v)
            call SaveInteger(Sup_HT, h, 4, v)
        elseif''')
cambia('''        if t == 2 or t == 4 then
            call UnitRemoveAbility(u, Sup_StHab[t] + v / 5 - 1)
        elseif t == 6 then
            call SetUnitMoveSpeed(u, GetUnitMoveSpeed(u) - v)
        elseif t != 0 then''', '''        if t == 2 or t == 4 then
            call UnitRemoveAbility(u, Sup_StHab[t] + v / 5 - 1)
        elseif t == 6 then
            call SetUnitMoveSpeed(u, GetUnitMoveSpeed(u) - v)
        elseif t == 5 then
            call BM_Add(u, Sup_StHab[t], - LoadInteger(Sup_HT, h, 4))
        elseif t != 0 then''')
cambia('''            if RazaE_K(id) >= 0 and UnitAlive(u) then
                set n = n + 1
                if modo == 1 then
                    call Sup_Dar(u)''', '''            // v24h: también el jefe (Sup_Dar le da la mitad).
            if (RazaE_K(id) >= 0 or RazaJ_K(id) >= 0) and UnitAlive(u) then
                set n = n + 1
                if modo == 1 then
                    call Sup_Dar(u)''')
# Sólo con la mutación.
cambia('''    set Sup_Pausa = false
    call TimerStart(Sup_Reloj, 6., false, function Sup_Tick)
    loop''', '''    set Sup_Pausa = false
    // v24h: sólo con la mutación Súper élite (antes en todas las oleadas).
    if Mut_Nivel[150] > 0 then
        call TimerStart(Sup_Reloj, 6., false, function Sup_Tick)
    endif
    loop''')

# HUD: cabecera y cartas con color de calidad.
cambia('''        call Sup_Texto(Sup_TT[p * 5], "Élites: vida y daño ×" + R2SW(Sup_M[i], 1, 2), 30. - 420., 561., 0.017)
    endif
endfunction''', '''        call Sup_Texto(Sup_TT[p * 5], "Élites y jefe: vida y daño |cff" + Sup_QCol[Sup_QM[i]] + "×" + R2SW(Sup_M[i], 1, 2) + "|r", 30. - 420., 561., 0.017)
    endif
endfunction''')
cambia('''    local real m = Sup_M[i]
    // v18e: el multiplicador también se baraja (Sup_RM, sorteado en Sup_Crear); el último cambio fija el real.
    if not fin then
        set m = Sup_RM[i * 12 + Sup_Tiro[p] - 1]
    endif
    call Sup_Texto(Sup_TT[p * 5], "Élites: vida y daño ×" + R2SW(m, 1, 2), 30. - 420., 561., 0.017)''', '''    local real m = Sup_M[i]
    local integer qm = Sup_QM[i]
    // v18e: el multiplicador también se baraja (Sup_RM, sorteado en Sup_Crear); el último cambio fija el real.
    if not fin then
        set m = Sup_RM[i * 12 + Sup_Tiro[p] - 1]
        set qm = Sup_RQM[i * 12 + Sup_Tiro[p] - 1]
    endif
    call Sup_Texto(Sup_TT[p * 5], "Élites y jefe: vida y daño |cff" + Sup_QCol[qm] + "×" + R2SW(m, 1, 2) + "|r", 30. - 420., 561., 0.017)''')
cambia('''                call Sup_Poner(p, k, t, "+" + I2S(Sup_Val[i * 2 + k]) + Sup_StNom[t])''',
       '''                call Sup_Poner(p, k, t, Sup_StTxt(t, Sup_Val[i * 2 + k], Sup_Q[i * 2 + k]))''')
cambia('''                call Sup_Poner(p, k, t, "+" + I2S(Sup_RV[v]) + Sup_StNom[t])''',
       '''                call Sup_Poner(p, k, t, Sup_StTxt(t, Sup_RV[v], Sup_RQ[v]))''')

assert 'Ronda_Numero + 1\n' not in src
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v24h: bloque héroe %d → 50, mutación %d (%s)' % (n40 - 6, X, icono))
