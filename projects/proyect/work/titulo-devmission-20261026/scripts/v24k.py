#!/usr/bin/env python3
"""v24k (25/11/2026), sobre v24j: auditoría de mejoras (docs/planes/devmission-mejoras-v24k.md), aprobada por Leon
("si, tal cual"), con las respuestas por defecto a sus preguntas (primera sangre sigue, T4 tras la oleada 5, 300 de
oro, MVP sólo con 2+ jugadores, bolsas con suerte, curación enemiga fuera de combate). Además, a petición:
- Armas: más alcance en los tiers bajos; rifle y escopeta disparan un 50 % más rápido; daño por tier ×1,6 (cuerpo a
  cuerpo ×1,5) sobre el DPS del T1.
- Refuerzos del jefe: multiplicador 2, 3, 5, 6, 8… (+1 y +2 alternos) sin depender de los jugadores.
Economía: 2 pasos del héroe y 2 cartas de Armas por oleada; 300 de oro; rachas sin pulls; MVP +1 Armas y +1 héroe;
un tier nuevo cada 2 oleadas. Cartas: 22 (fusiones); mutaciones: 30 (fusiones), curación sólo sin daño en 3 s.
El alcance de los enemigos a distancia va en el w3u (objetos_v24k.py).
Uso: v24k.py ENTRADA.j SALIDA.j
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


# ---------------------------------------------------------------- armas: daño, intervalo y alcance
i0 = src.index('function Arm_Datos takes nothing returns nothing')
i1 = src.index('endfunction', i0)
arm = src[i0:i1]
d = {}
for k, i, v in re.findall(r'set Arm_(\w+)\[(\d+)\] = (.+)', arm):
    d.setdefault(int(i), {})[k] = v.strip()
ALC = {0: [1200] * 6, 1: [950, 1000, 1050, 1100, 1150, 1200], 2: [1250, 1300, 1350, 1400, 1500, 1650],
       4: [650, 675, 700, 725, 750, 800], 6: [900, 925, 950, 975, 1000, 1050]}
tabla = []
for c in range(7):
    ints = []
    for t in range(6):
        x = d[c * 6 + t]
        iv = float(x['Int'])
        if c in (2, 4):
            iv = round(iv / 1.5, 4)
        ints.append(iv)
    perd = int(d[c * 6]['Perd'])
    dps1 = float(d[c * 6]['Dano']) * perd / ints[0]
    r = 1.5 if c == 5 else 1.6
    for t in range(6):
        w = c * 6 + t
        x = d[w]
        dano = round(dps1 * r ** t * ints[t] / perd) if t else int(float(x['Dano']))
        rep = {'Dano': f'{dano}.', 'Int': f'{ints[t]:g}' if '.' in f'{ints[t]:g}' else f'{ints[t]:g}.'}
        if c in ALC:
            rep['Alc'] = f'{ALC[c][t]}.'
        for campo, nv in rep.items():
            viejo = f'set Arm_{campo}[{w}] = {x[campo]}\n'
            assert arm.count(viejo) == 1, viejo
            arm = arm.replace(viejo, f'set Arm_{campo}[{w}] = {nv}\n')
        if 'Alc' in rep:
            arm, n = re.subn(r'(set Arm_Rasgo\[%d\] = "\|cff7fd4ffAlcance )\d+' % w, r'\g<1>%d' % ALC[c][t], arm)
            assert n <= 1
        tabla.append((w, c, t + 1, dano, ints[t], dano * perd / ints[t], rep.get('Alc', x['Alc'])))
src = src[:i0] + arm + src[i1:]

# Un tier nuevo cada 2 oleadas: T2 tras la 1, T3 tras la 3, T4 tras la 5… (en unidades de Ronda_Numero).
cambia('''function Arm_Req takes integer t returns integer
    if t <= 1 then
        return 0
    elseif t <= 3 then
        return t - 1
    endif
    return 2 * (t - 2)
endfunction''', '''function Arm_Req takes integer t returns integer
    // v24k: un tier nuevo cada 2 oleadas (Leon): T2 tras la oleada 1, T3 tras la 3, T4 tras la 5...
    if t <= 1 then
        return 0
    endif
    return (2 * t - 3) * Ronda_Paso
endfunction''')

# ---------------------------------------------------------------- economía
cambia('''                // v20w: oro fijo al ganar la wave. v23g: 200, dos barajas.
                call Oro_Dar(p, 200)''', '''                // v20w: oro fijo al ganar la wave. v23g: 200, dos barajas. v24k: 300 (1 de Armas + 2 de héroe).
                call Oro_Dar(p, 300)''')
cambia('''                set Her_Suerte[p] = Her_Suerte[p] + IMaxBJ(0, Punt_Estrellas) / 2
                call Oro_Dar(p, 150)''', '''                set Her_Suerte[p] = Her_Suerte[p] + IMaxBJ(0, Punt_Estrellas) / 2
                // v24k: 100 (antes 150).
                call Oro_Dar(p, 100)''')
cambia('    set Cua_Des[34] = "+150 de oro en cada descanso;|nla suerte sube la mitad."',
       '    set Cua_Des[34] = "+100 de oro en cada descanso;|nla suerte sube la mitad."')
# Ahorro (antes Interés y Reembolso): oro fijo al empezar el descanso.
cambia('''            if Her_Interes[p] > 0 then
                call Oro_Dar(p, IMinBJ(250, GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD) * Her_Interes[p] / 100))
            endif''', '''            // v24k: Ahorro, oro fijo (antes Interés, % del oro guardado).
            if Her_Interes[p] > 0 then
                call Oro_Dar(p, Her_Interes[p])
            endif''')
cambia('''            if not Her_Ok then
                set ArmC_Quedan[p] = 2
            else
                set ArmC_Quedan[p] = IMinBJ(8, ArmC_Quedan[p] + 4)
            endif''', '''            // v24k: 2 por oleada (hasta 6 guardadas) y +1 al MVP.
            if not Her_Ok then
                set ArmC_Quedan[p] = 2
            else
                set ArmC_Quedan[p] = IMinBJ(6, ArmC_Quedan[p] + 2)
            endif
            if Her_MVP[p] then
                set ArmC_Quedan[p] = ArmC_Quedan[p] + 1
            endif''')
cambia('''            call Her_Cartas(p, p * 50 + 5, false)
            // v24h: 4 pasos del héroe por oleada.
            call Her_Cartas(p, p * 50 + 10, false)
            call Her_Cartas(p, p * 50 + 15, false)''', '''            call Her_Cartas(p, p * 50 + 5, false)
            // v24k: 2 pasos del héroe por oleada (v24h: 4).''')
cambia('            set e = IMinBJ(2, Racha_Pts[p] / 3)',
       '            // v24k: las rachas ya no dan pulls.\n            set e = 0')
# 2 pasos base del héroe (antes 4).
cambia('    return 7 + Her_Extra[p]', '    // v24k: 2 pasos base.\n    return 5 + Her_Extra[p]')
cambia('''    if k < 4 then
        return "Mejora del héroe (" + I2S(k + 1) + "/4)"
    endif
    set x = Her_ExTipo[p * 8 + k - 4]''', '''    if k < 2 then
        return "Mejora del héroe (" + I2S(k + 1) + "/2)"
    endif
    set x = Her_ExTipo[p * 8 + k - 2]''')
cambia('"Mejora del héroe (1/4)"', '"Mejora del héroe (1/2)"')
cambia('"Mejora del héroe (2/4)"', '"Mejora del héroe (2/2)"')
cambia('I2S(4 + Her_Extra[p])', 'I2S(2 + Her_Extra[p])', 4)
cambia('exitwhen j >= 4 + Her_Extra[p] or m >= 5', 'exitwhen j >= 2 + Her_Extra[p] or m >= 5')
cambia('''                    if j < 4 then
                        set lx[m] = 6
                        set ln[m] = -1
                    else
                        set lx[m] = Her_ExTipo[p * 8 + j - 4]
                        set ln[m] = Her_ExMin[p * 8 + j - 4]''', '''                    if j < 2 then
                        set lx[m] = 6
                        set ln[m] = -1
                    else
                        set lx[m] = Her_ExTipo[p * 8 + j - 2]
                        set ln[m] = Her_ExMin[p * 8 + j - 2]''')
cambia('(4 + Her_Extra[p]) * 5', '(2 + Her_Extra[p]) * 5', 12)
cambia('Cua_Paso[p] >= 7', 'Cua_Paso[p] >= 5', 3)
cambia('Cua_Paso[p] - 7]', 'Cua_Paso[p] - 5]', 6)
assert 'Cua_Paso[p] >= 7' not in src and '4 + Her_Extra' not in src

# ---------------------------------------------------------------- cartas: fusiones
QUITADAS = [19, 26, 27, 37, 38, 78, 79, 82, 84, 105, 106, 107, 109, 110, 113, 116, 119, 121, 124]
cambia('''    if x == 26 or x == 34 or x == 38 then
        return false
    endif''', '''    if x == 26 or x == 34 or x == 38 then
        return false
    endif
    // v24k: fusionadas en otras (Leon aprobó la lista de 22 cartas).
    if ''' + ' or '.join(f'x == {x}' for x in QUITADAS) + ''' then
        return false
    endif''')
cambia('''    elseif x == 25 then
        return Dash_RecRed[p] < 0.41
    elseif x == 78 then''', '''    elseif x == 25 then
        // v24k: Dash (recarga y distancia).
        return Dash_RecRed[p] < 0.41 or Dash_DistB[p] < 0.595
    elseif x == 78 then''')
cambia('''        elseif c == 19 then
            set x = 110
        else
            set x = 89 + c
        endif''', '''        elseif c == 16 then
            // v24k: un solo relleno, Afilado.
            set x = 108
        else
            set x = 0
        endif''')
cambia('''    if n == 0 then
        return 105
    endif
    return l[GetRandomInt(0, n - 1)]''', '''    if n == 0 then
        return 108
    endif
    return l[GetRandomInt(0, n - 1)]''')
cambia('''        set c = 0
        loop
            exitwhen c > 6
            if Arm_Tier[p * 7 + c] > 0 then
                set lx[n] = 109
                set lt[n] = c
                set n = n + 1
            endif
            set c = c + 1
        endloop''', '''        // v24k: sin Calibre menor (fusionada en Calibre).''')
# Efectos fusionados.
cambia('''    elseif x == 122 then
        if u != null then
            call BM_Add(u, 0, v)
        endif
    elseif x == 123 then
        set Her_Robo[p] = Her_Robo[p] + v / 100.''', '''    elseif x == 122 then
        // v24k: Defensa = Armadura + Evasión.
        if u != null then
            call BM_Add(u, 0, v)
            set e = IMinBJ(50, Her_Evasion[p] + 5 * IMaxBJ(1, (v + 1) / 3))
            if Her_Evasion[p] >= 5 then
                call UnitRemoveAbility(u, 'SpE0' + Her_Evasion[p] / 5 - 1)
            endif
            set Her_Evasion[p] = e
            call UnitAddAbility(u, 'SpE0' + e / 5 - 1)
            call UnitMakeAbilityPermanent(u, true, 'SpE0' + e / 5 - 1)
        endif
    elseif x == 123 then
        // v24k: Vampirismo = Robo de vida + Curación al matar + Regeneración.
        set Her_Robo[p] = Her_Robo[p] + v / 100.
        set Her_CuraK[p] = Her_CuraK[p] + 4 * v
        if u != null then
            call BM_Add(u, 2, 2 * v)
        endif''')
cambia('''    else
        set Her_Trebol[p] = Her_Trebol[p] + v
    endif
    set u = null
endfunction''', '''    else
        set Her_Trebol[p] = Her_Trebol[p] + v
        // v24k: Trébol = Trébol + Imán.
        set Her_Iman[p] = Her_Iman[p] + 100
    endif
    set u = null
endfunction''')
cambia('''function Car_HerAplicar takes integer p, integer x, integer v returns nothing
    local unit u = Game_Hero[p]''', '''function Car_HerAplicar takes integer p, integer x, integer v returns nothing
    local unit u = Game_Hero[p]
    local integer e''')
cambia('''    elseif x == 18 then
        set Her_Reembolso[p] = RMinBJ(0.5, Her_Reembolso[p] + v / 100.)''', '''    elseif x == 18 then
        // v24k: Ahorro = Reembolso + Interés: oro fijo al empezar cada descanso.
        set Her_Interes[p] = Her_Interes[p] + v''')
cambia('''        set Bat_Pilas[p] = IMinBJ(3, Bat_Pilas[p] + 1)''', '''        set Bat_Pilas[p] = IMinBJ(3, Bat_Pilas[p] + 1)
        // v24k: Batería = Pilas reforzadas + Recarga rápida.
        set Bat_Rapida[p] = IMinBJ(2, Bat_Rapida[p] + 1)''')
cambia('''        set Dash_RecRed[p] = RMinBJ(1. - 3.5 / 6., Dash_RecRed[p] + v / 100.)''', '''        set Dash_RecRed[p] = RMinBJ(1. - 3.5 / 6., Dash_RecRed[p] + v / 100.)
        // v24k: Dash = Enfriamiento + Dash largo (+ Dash veloz).
        set Dash_DistB[p] = RMinBJ(0.6, Dash_DistB[p] + v / 100.)''')
cambia('''    elseif x == 112 then
        set Arm_BAlc[i] = Arm_BAlc[i] + f''', '''    elseif x == 112 then
        // v24k: Alcance = Alcance + Bala rápida.
        set Arm_BAlc[i] = Arm_BAlc[i] + f
        set Arm_BVel[i] = Arm_BVel[i] + f''')
cambia('''        set Arm_BMag[i] = Arm_BMag[i] + f
        set Arm_NMag[i] = Arm_NMag[i] + 1''', '''        set Arm_BMag[i] = Arm_BMag[i] + f
        set Arm_NMag[i] = Arm_NMag[i] + 1
        // v24k: Cargador = Cargador ampliado + Cartuchos extra + Cargador ágil.
        set Arm_BRes[i] = Arm_BRes[i] + f
        set Arm_Agil[i] = RMinBJ(0.6, Arm_Agil[i] + 0.7 * f)''')
cambia('''    elseif x == 120 then
        set Arm_BCrit[i] = Arm_BCrit[i] + f''', '''    elseif x == 120 then
        // v24k: Puntería = Puntería letal + Precisión.
        set Arm_BCrit[i] = Arm_BCrit[i] + f
        set Arm_BPrec[i] = RMinBJ(0.8, Arm_BPrec[i] + 2.5 * f)''')
# Pacto mutante con tope.
cambia('set d=d * ( 1. + Her_Filo[p] + Her_Mutante[p] * Cua_ActN )',
       '// v24k: Pacto mutante, como mucho +40 %.\n'
       '        set d=d * ( 1. + Her_Filo[p] + RMinBJ(0.4, Her_Mutante[p] * Cua_ActN) )')
# Descripciones.
cambia('''    elseif x == 112 then
        return "+" + I2S(v) + " % de alcance|nde " + t + "."''', '''    elseif x == 112 then
        return "+" + I2S(v) + " % de alcance y de|nvelocidad de bala de " + t + "."''')
cambia('''        return "+" + I2S(v) + " % de cargador de|n" + t + " (mín. +1)."''',
       '''        return "+" + I2S(v) + " % de cargador y reserva,|n-" + I2S(7 * v / 10) + " % de recarga de " + t + "."''')
cambia('''    return "+" + I2S(v) + " % de crítico (×2)|nde " + t + "."
endfunction''', '''    return "+" + I2S(v) + " % de crítico (×2) y|n-" + I2S(5 * v / 2) + " % de dispersión de " + t + "."
endfunction''')
cambia('''    elseif x == 122 then
        return "+" + I2S(v) + " de armadura."
    elseif x == 123 then
        return "Te curas el " + I2S(v) + " % del|ndaño que haces."''', '''    elseif x == 122 then
        return "+" + I2S(v) + " de armadura y|n+" + I2S(5 * IMaxBJ(1, (v + 1) / 3)) + " % de evasión."
    elseif x == 123 then
        return "Robas el " + I2S(v) + " % del daño,|n+" + I2S(4 * v) + " de vida por baja|ny +" + I2S(2 * v) + " de vida por segundo."''')
cambia('''    return "+" + I2S(v) + " de suerte para|nla calidad de las cartas."
endfunction''', '''    return "+" + I2S(v) + " de suerte para la calidad|nde las cartas y +100 de radio|npara coger bolsas."
endfunction''')
cambia('''        return "Te devuelve el " + I2S(v) + " % de lo|nque gastes en pulls."''',
       '''        return "Al empezar el descanso,|n+" + I2S(v) + " de oro."''')
cambia('''Her_Txt + "La batería dura +25 %|n(hasta 3 veces)."''',
       '''Her_Txt + "La batería dura +25 % y|n+50 % al matar (hasta 3 veces)."''', 2)
cambia('''Her_Txt + "-" + I2S(v) + " % de recarga|ndel dash (mín. 3,5 s)."''',
       '''Her_Txt + "-" + I2S(v) + " % de recarga y +" + I2S(v) + " %|nde distancia del dash."''', 2)
# Valores, topes y nombres (al final de Tec_Init y de Cua_Construir, que los fijaban antes).
VAL = {20: (12, 18, 25, 35, 45), 23: (6, 9, 12, 16, 20), 83: (20, 30, 40, 55, 70), 111: (8, 12, 16, 22, 28),
       112: (10, 15, 20, 28, 35), 114: (12, 18, 25, 35, 45), 115: (15, 22, 30, 40, 50), 120: (6, 9, 12, 16, 20),
       21: (150, 220, 320, 450, 600), 122: (2, 3, 4, 5, 7), 123: (2, 3, 4, 5, 6), 22: (20, 30, 40, 55, 70),
       25: (10, 14, 18, 24, 30), 126: (3, 5, 7, 9, 12), 18: (20, 30, 45, 60, 80), 108: (4, 5, 6, 7, 8)}
MAX = {20: 4, 23: 3, 83: 4, 111: 4, 112: 3, 114: 3, 115: 4, 120: 3, 21: 4, 122: 4, 123: 4, 22: 3, 126: 3, 18: 2}
NOM = {18: 'Ahorro', 25: 'Dash', 81: 'Batería', 115: 'Cargador', 120: 'Puntería', 122: 'Defensa', 123: 'Vampirismo'}
cuerpo = ['// v24k: cartas fusionadas: valores T1..T5, niveles máximos y nombres (docs/planes/devmission-mejoras-v24k.md).',
          'function V24k_Cartas takes nothing returns nothing']
for x, vs in VAL.items():
    cuerpo += [f'    set Her_Tabla[{x * 5 + q}] = {v}' for q, v in enumerate(vs)]
cuerpo += [f'    set Car_Max[{x}] = {m}' for x, m in MAX.items()]
cuerpo += [f'    set Cua_Nom[{x}] = "{n}"' for x, n in NOM.items()]
cuerpo += ['endfunction', '', '']
cambia('function Don_Init takes nothing returns nothing\n', '\n'.join(cuerpo) + 'function Don_Init takes nothing returns nothing\n')
cambia('    call Tec_Init()\n', '    call Tec_Init()\n    call V24k_Cartas()\n')
cambia('    call Cua_Construir()\n', '    call Cua_Construir()\n    call V24k_Cartas()\n')

# ---------------------------------------------------------------- mutaciones: fusiones y tope
MUT = [0, 1, 2, 3, 130, 131, 132, 142, 147,          # jefe 9
       4, 6, 7, 133, 134, 149, 150,                  # élites 7
       8, 9, 10, 11, 12, 13, 15, 17, 136, 137, 138, 139, 140, 141]  # todos 14
i0 = src.index('    set Mut_V[0] = 0\n')
i1 = src.index('    set Mut_V[38] = 141\n') + len('    set Mut_V[38] = 141\n')
src = src[:i0] + '    // v24k: 30 mutaciones (jefe 0-8, élites 9-15, todos 16-29).\n' + \
    ''.join(f'    set Mut_V[{i}] = {x}\n' for i, x in enumerate(MUT)) + src[i1:]
cambia('''    set Cua_Cnt[0] = IMinBJ(Cua_NE, Cua_Libres(0, 13))
    call Cua_Elegir(0, 13, Cua_Cnt[0], false, 0)
    set Cua_Cnt[1] = IMinBJ(Cua_NE, Cua_Libres(13, 10))
    call Cua_Elegir(13, 10, Cua_Cnt[1], false, 5)
    set Cua_Cnt[2] = IMinBJ(Cua_NE, Cua_Libres(23, 16))
    call Cua_ElegirPeso(23, 16, Cua_Cnt[2], 10)''', '''    set Cua_Cnt[0] = IMinBJ(Cua_NE, Cua_Libres(0, 9))
    call Cua_Elegir(0, 9, Cua_Cnt[0], false, 0)
    set Cua_Cnt[1] = IMinBJ(Cua_NE, Cua_Libres(9, 7))
    call Cua_Elegir(9, 7, Cua_Cnt[1], false, 5)
    set Cua_Cnt[2] = IMinBJ(Cua_NE, Cua_Libres(16, 14))
    call Cua_ElegirPeso(16, 14, Cua_Cnt[2], 10)''')
cambia('Mut_V[GetRandomInt(0, 38)]', 'Mut_V[GetRandomInt(0, 29)]', 2)
# Efectos sumados de las fusionadas (las quitadas ya no se activan).
cambia('''            set f = f + 0.3 * Cua_Activa[0]
        endif''', '''            set f = f + 0.45 * Cua_Activa[0]
            // v24k: Coloso = Coloso + Gigante.
            set d = d + 0.1 * Cua_Activa[0]
        endif''')
cambia('''            set arm = arm + 5 * Cua_Activa[130]
        endif''', '''            set arm = arm + 5 * Cua_Activa[130]
            // v24k: Caparazón = Caparazón + Coraza ancestral.
            set f = f + 0.1 * Cua_Activa[130]
        endif''')
cambia('''            set ata = ata + 20 * Cua_Activa[132]
            set v = v + 0.15 * Cua_Activa[132]''', '''            // v24k: Embestida = Embestida + Ira + Paso firme.
            set ata = ata + 35 * Cua_Activa[132]
            set v = v + 0.25 * Cua_Activa[132]''')
cambia('''            set f = f + 0.4 * Cua_Activa[133]
        endif''', '''            set f = f + 0.4 * Cua_Activa[133]
            // v24k: Élite robusta = Robusta + Blindada.
            set arm = arm + 2 * Cua_Activa[133]
        endif''')
cambia('''            set d = d + 0.3 * Cua_Activa[134]
        endif''', '''            set d = d + 0.3 * Cua_Activa[134]
            // v24k: Élite furiosa = Furiosa + Ágil.
            set ata = ata + 20 * Cua_Activa[134]
            set v = v + 0.2 * Cua_Activa[134]
        endif''')
cambia('''        if Cua_Activa[5] > 0 and GetRandomInt(1, 100) <= 10 * Cua_Activa[5] then
            set Mut_Cuenta[5] = Mut_Cuenta[5] + 1''', '''        // v24k: Ascenso = Ascenso + Promoción (a la mitad).
        if Cua_Activa[4] > 0 and GetRandomInt(1, 100) <= 5 * Cua_Activa[4] then
            set Mut_Cuenta[4] = Mut_Cuenta[4] + 1''')
cambia('''    if Cua_Activa[16] > 0 and t < 10. then
        set Mut_Cuenta[16] = Mut_Cuenta[16] + 1
        set v = v + 0.3 * Cua_Activa[16]
    endif''', '''    // v24k: Marea rápida = Marea rápida + Asalto inicial.
    if Cua_Activa[9] > 0 and t < 10. then
        set v = v + 0.3 * Cua_Activa[9]
    endif''')
cambia('0.10 / ( 1 + Cua_Activa[16] )', '0.10 / ( 1 + Cua_Activa[9] )')
cambia('''        set ata = ata + 15 * Cua_Activa[138]
    endif''', '''        set ata = ata + 15 * Cua_Activa[138]
        // v24k: Frenesí = Frenesí + Lluvia de flechas.
        if Raza_Distancia(k) then
            set ata = ata + 25 * Cua_Activa[138]
        endif
    endif''')
# Topes: Furia, Escolta y Horda.
cambia('''        call BM_Add(DevJefe, 3, 50 * Cua_Activa[2])
        call Mut_Velocidad(DevJefe, 1. + 0.3 * Cua_Activa[2])''', '''        // v24k: con tope (+200 % de ataque, +120 % de carrera).
        call BM_Add(DevJefe, 3, IMinBJ(200, 50 * Cua_Activa[2]))
        call Mut_Velocidad(DevJefe, 1. + RMinBJ(1.2, 0.3 * Cua_Activa[2]))''')
cambia('call Mut_Elites(DevWave_NTipos - 1, 980, 2 * Cua_Activa[1])',
       'call Mut_Elites(DevWave_NTipos - 1, 980, IMinBJ(10, 2 * Cua_Activa[1]))')
cambia('( 1. + 0.2 * Cua_Activa[11] )', '( 1. + RMinBJ(1., 0.2 * Cua_Activa[11]) )')
# Curación enemiga sólo sin recibir daño en 3 s, con tope del 2 % de la vida por segundo.
cambia('integer DevWave_Refuerzo= 2\n', '''integer DevWave_Refuerzo= 2
// v24k: curación de enemigos fuera de combate (Reg_*).
group Reg_G= null
trigger Reg_Tr= null
timer Reg_T= null
hashtable Reg_HT= InitHashtable()
''')
REG = '''// v24k: curación de los enemigos (mutaciones y súper élite) sólo si llevan 3 s sin recibir daño, como mucho el 2 % de
// su vida máxima por segundo (Leon: el jefe se curaba más de lo que quitaba un arma de tier temprano). Código común.
function Reg_Golpe takes nothing returns nothing
    call SaveReal(Reg_HT, GetHandleId(GetTriggerUnit()), 1, TimerGetElapsed(s__RapidPair_clock))
endfunction

function Reg_Uno takes nothing returns nothing
    local unit u = GetEnumUnit()
    local integer h = GetHandleId(u)
    local real a
    if not UnitAlive(u) then
        call GroupRemoveUnit(Reg_G, u)
        call FlushChildHashtable(Reg_HT, h)
    elseif TimerGetElapsed(s__RapidPair_clock) - LoadReal(Reg_HT, h, 1) >= 3. then
        set a = RMinBJ(LoadReal(Reg_HT, h, 0), 0.02 * GetUnitState(u, UNIT_STATE_MAX_LIFE))
        if a > 0. then
            call SetWidgetLife(u, GetWidgetLife(u) + 0.5 * a)
        endif
    endif
    set u = null
endfunction

function Reg_Tick takes nothing returns nothing
    call ForGroup(Reg_G, function Reg_Uno)
endfunction

// Suma a (vida por segundo; negativo para quitar) a la curación fuera de combate de u.
function Reg_Poner takes unit u, real a returns nothing
    local integer h = GetHandleId(u)
    if Reg_G == null then
        set Reg_G = CreateGroup()
        set Reg_Tr = CreateTrigger()
        call TriggerAddAction(Reg_Tr, function Reg_Golpe)
        set Reg_T = CreateTimer()
        call TimerStart(Reg_T, 0.5, true, function Reg_Tick)
    endif
    if not HaveSavedReal(Reg_HT, h, 0) then
        call GroupAddUnit(Reg_G, u)
        call TriggerRegisterUnitEvent(Reg_Tr, u, EVENT_UNIT_DAMAGED)
        call SaveReal(Reg_HT, h, 1, -100.)
        call SaveReal(Reg_HT, h, 0, 0.)
    endif
    call SaveReal(Reg_HT, h, 0, RMaxBJ(0., LoadReal(Reg_HT, h, 0) + a))
endfunction

'''
cambia('function Sup_Dar takes unit u returns nothing\n', REG + 'function Sup_Dar takes unit u returns nothing\n')
cambia('''            call BM_Add(u, Sup_StHab[t], v)
            call SaveInteger(Sup_HT, h, 4, v)''', '''            // v24k: fuera de combate.
            call Reg_Poner(u, v)
            call SaveInteger(Sup_HT, h, 4, v)''')
cambia('''            call BM_Add(u, Sup_StHab[t], - LoadInteger(Sup_HT, h, 4))''',
       '''            call Reg_Poner(u, - LoadInteger(Sup_HT, h, 4))''')
cambia('''        call BM_Add(u, 2, IMaxBJ(1, R2I(GetUnitState(u, UNIT_STATE_MAX_LIFE) * reg + 0.5)))''',
       '''        // v24k: fuera de combate, con tope del 2 %/s.
        call Reg_Poner(u, GetUnitState(u, UNIT_STATE_MAX_LIFE) * RMinBJ(0.02, reg))''')
# Textos de las mutaciones cambiadas.
DES = {
    'return "El jefe tiene|n+" + Mut_Pc(7.5 * a) + " % de vida."':
        'return "El jefe tiene +" + Mut_Pc(11.25 * a) + " %|nde vida y +" + Mut_Pc(2.5 * a) + " % de daño."',
    'return "El jefe llega con|n" + I2S(2 * ai) + " élites a su lado."':
        'return "El jefe llega con|n" + I2S(IMinBJ(10, 2 * ai)) + " élites a su lado."',
    'return "Con media vida, el jefe|nataca +" + I2S(50 * ai) + " % y corre +" + I2S(30 * ai) + " %."':
        'return "Con media vida, el jefe|nataca +" + I2S(IMinBJ(200, 50 * ai)) + " % y corre +" + I2S(IMinBJ(120, 30 * ai)) + " %."',
    'return "Aparecen " + I2S(ai) + " élites más|npor tipo en la oleada."':
        'return "Aparecen " + I2S(ai) + " élites más por tipo|ny el " + I2S(5 * ai) + " % de los comunes|nse vuelve élite."',
    'return "Comunes, élites y jefe|ncorren un " + Mut_Pc(10. * a) + " % más."':
        'return "Todos corren un " + Mut_Pc(10. * a) + " % más;|nla oleada sale antes y los|nprimeros corren +" + Mut_Pc(15. * a) + " %."',
    'return "La oleada trae|nun " + I2S(20 * ai) + " % más de unidades."':
        'return "La oleada trae|nun " + I2S(IMinBJ(100, 20 * ai)) + " % más de unidades."',
    'return "Élites y jefe devuelven " + I2S(2 * ai) + " %;|nrondas 3, 9 y 10 +" + I2S(R2I(1.5 * a + 0.5)) + " arm."':
        'return "Élites y jefe devuelven " + I2S(2 * ai) + " %;|ntipos 3, 9 y 10: +" + I2S(R2I(1.5 * a + 0.5)) + " arm."',
    'return "Todos recuperan|n" + Mut_Pc(0.25 * a) + " % de vida por segundo."':
        'return "Todos recuperan " + Mut_Pc(0.25 * a) + " %|nde vida por segundo tras|n3 s sin recibir daño."',
    'return "El jefe tiene|n+" + I2S(R2I(1.25 * a + 0.5)) + " de armadura."':
        'return "El jefe tiene +" + I2S(R2I(1.25 * a + 0.5)) + " de|narmadura y +" + Mut_Pc(2.5 * a) + " % de vida."',
    'return "El jefe recupera|n" + Mut_Pc(0.125 * a) + " % de vida por segundo."':
        'return "El jefe recupera " + Mut_Pc(0.125 * a) + " %|nde vida por segundo tras|n3 s sin recibir daño."',
    'return "El jefe ataca un " + I2S(R2I(5. * a + 0.5)) + " %|ny corre un " + I2S(R2I(3.75 * a + 0.5)) + " % más."':
        'return "El jefe ataca un " + I2S(R2I(8.75 * a + 0.5)) + " %|ny corre un " + I2S(R2I(6.25 * a + 0.5)) + " % más."',
    'return "Élites y jefe tienen|n+" + Mut_Pc(10. * a) + " % de vida."':
        'return "Élites y jefe: +" + Mut_Pc(10. * a) + " %|nde vida y +" + I2S(R2I(0.5 * a + 0.5)) + " de armadura."',
    'return "Élites y jefe hacen|nun " + Mut_Pc(7.5 * a) + " % más de daño."':
        'return "Élites y jefe: +" + Mut_Pc(7.5 * a) + " %|nde daño, +" + I2S(R2I(5. * a + 0.5)) + " % de ataque|ny de carrera."',
    'return "Todos atacan|nun " + I2S(R2I(7.5 * a + 0.5)) + " % más rápido."':
        'return "Todos atacan un " + I2S(R2I(7.5 * a + 0.5)) + " %|nmás rápido; los de distancia,|n+" + I2S(R2I(12.5 * a + 0.5)) + " % más."',
    'return "Élites y jefe recuperan|n" + Mut_Pc(0.125 * a) + " % de vida por segundo."':
        'return "Élites y jefe recuperan " + Mut_Pc(0.125 * a) + " %|nde vida por segundo tras|n3 s sin recibir daño."',
}
for a, b in DES.items():
    cambia(a, b)

# ---------------------------------------------------------------- refuerzos del jefe
cambia('''    set o=IMinBJ(DevJefe_Llamadas, 6)''', '''    // v24k: multiplicador 2, 3, 5, 6, 8... (+1 y +2 alternos; Leon), sin depender de los jugadores.
    set o=( 3 * IMinBJ(DevJefe_Llamadas, 12) + 1 ) / 2''')
cambia('''        set e=o * DevWave_Refuerzo
        if k == DevWave_NTipos - 1 then''', '''        set e=o
        if k == DevWave_NTipos - 1 then''')

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v24k: armas (categoría, tier, daño, intervalo, DPS, alcance)')
for w, c, t, dano, iv, dps, alc in tabla:
    print(f'  {w:2d} c{c} T{t} daño {dano:4d} int {iv:<7g} dps {dps:6.0f} alc {alc}')
