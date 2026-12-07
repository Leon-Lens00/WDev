#!/usr/bin/env python3
"""v28s (30/11/2026), sobre v28r. Leon: "ahora traeremos al invoker ... meteorito, el rayo ese que roba mana y se carga
en el suelo, tornado, muro de hielo, cataclims, y esa habilidad que empuja y quitar el ataque ... todos los danios
ajustaremos a como tenemos los otros personajes" y "los CD tambien seran como de nuestros personajes".

Invoker en la celda 4 (cuerpo hInv, técnicas 95-100), con piezas propias (Ink_*, reloj de 0,03 s):
- Q Chaos Meteor (95): cae en el punto (150-1200) a los 0,75 s, quema 500 a 300 y rueda 1550 a 300/s; cada 0,5 s 200 a 300.
- W EMP (96): carga de 2,9 s en el suelo del punto (crece ×4, rayos cortos desde el suelo); estalla 1800 a 700.
- E Tornado (97): recorre 3200 a 1000/s, radio 225; 200 al tocar y levanta 2,9 s (pausa, Amrf, altura +350,
  CycloneTarget). En el aire sigue siendo blanco de tierra (no invulnerable); al caer 500.
- R Cataclismo (98): copia hCpV sube 1,5 s al punto (300-1500) a 500 de altura con "spell channel" entre rayos; al llegar,
  Deafening Blast en anillo hasta 1000 (600, empuje 500, desarme 4 s con 'Abun'); luego 8 s de lluvia en 1200: Sun
  Strike 35 %, meteorito ×2,5 (tamaño y daño) 25 %, EMP ×2,5 20 %, tornado 20 %.
- Pasivas sólo por disparo (regla de Leon del 30/11): Muro de hielo (99) sobre el blanco, de través (15 bloques, 6 s,
  80 cada 0,5 s y frena), cada 5 s como mucho; Sun Strike (100) en un enemigo al azar a 1500 del héroe: marca 1,7 s y
  800 a 800 (4 veces el área de DotA), cada 3 s como mucho. Probabilidad como las otras pasivas (4-25 % según arma).
Uso: v28s.py ENTRADA_V28R.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:200])
    src = src.replace(viejo, nuevo)


def funcion(nombre):
    m = re.search(r'^( *)function ' + re.escape(nombre) + r' takes[^\n]*\n', src, re.M)
    assert m, nombre
    fin = src.index('\n' + m.group(1) + 'endfunction\n', m.end()) + len(m.group(1)) + len('endfunction\n') + 1
    return src[m.start():fin]


def cambia_en(nombre, viejo, nuevo, veces=1):
    global src
    f = funcion(nombre)
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(f) == 1 and f.count(viejo) == veces, (nombre, f.count(viejo), viejo[:120])
    src = src.replace(f, f.replace(viejo, nuevo))


def antes_funcion(nombre, texto):
    global src
    f = funcion(nombre)
    assert src.count(f) == 1
    src = src.replace(f, U(texto) + '\n' + f)


def grad(nombre):
    a, b = (0x96, 0xcd, 0xff), (0xfa, 0xfd, 0xff)
    n = len(nombre)
    out = []
    for k, ch in enumerate(nombre):
        t = 1 - abs((k - (n - 1) / 2) / ((n - 1) / 2)) if n > 1 else 1
        c = ''.join('%02x' % round(a[j] + (b[j] - a[j]) * t) for j in range(3))
        out.append('|cff%s%s|r' % (c, ch))
    return ''.join(out)


assert 'Ink_' not in src and 'hInv' not in src and 'v28s' not in src

# ---------------------------------------------------------------- globales
cambia('\nendglobals\n', r'''
// v28s: Invoker (piezas Ink, levantados Lev, empujes Kb, desarmes Dsa, rayos Ilr).
integer Ink_N = 0
boolean Ink_On = false
timer Ink_Reloj = null
group Ink_Grupo = null
integer array Ink_T
integer array Ink_P
integer array Ink_K
integer array Ink_Fase
real array Ink_X
real array Ink_Y
real array Ink_X2
real array Ink_Y2
real array Ink_A
real array Ink_D
real array Ink_S
real array Ink_Fac
real array Ink_AFac
unit array Ink_U
effect array Ink_E
group array Ink_G
unit array Ink_SU
effect array Ink_SE
real array Ink_IceCd
real array Ink_SunCd
integer Lev_N = 0
unit array Lev_U
integer array Lev_K
integer array Lev_P
real array Lev_Dano
boolean array Lev_Pausa
effect array Lev_E
integer Kb_N = 0
unit array Kb_U
real array Kb_VX
real array Kb_VY
integer array Kb_K
integer Dsa_N = 0
unit array Dsa_U
integer array Dsa_K
effect array Dsa_E
integer Ilr_N = 0
lightning array Ilr_L
integer array Ilr_K
endglobals
''')

# ---------------------------------------------------------------- técnicas: rangos, factor y botones
cambia(r'''    call Pj_Fijar('hFnx', 3, 0, 'hMfF', 0.55, 'DT4F', 'hbiF', "Fénix", 89, 6)
''', r'''    call Pj_Fijar('hFnx', 3, 0, 'hMfF', 0.55, 'DT4F', 'hbiF', "Fénix", 89, 6)
    // v28s: Invoker, celda 4; técnicas 95-100 (Q W E R y las pasivas Muro de hielo y Sun Strike).
    call Pj_Fijar('hInv', 4, 0, 'hMfV', 1., 'DT4V', 'hbiV', "Invoker", 95, 6)
''')
cambia_en('Tec_FacAb', '''        if x == 95 then
            set x = 104
        endif''', '''        // v28s: Invoker 95-100.
        if x == 101 then
            set x = 104
        endif''')
cambia_en('Tec_FacAb', '''            if x == 65 or x == 71 or x == 72 or x == 105 or ( x >= 89 and x <= 92 ) then''',
          '''            // v28s: también Q W E R del Invoker.
            if x == 65 or x == 71 or x == 72 or x == 105 or ( x >= 89 and x <= 92 ) or ( x >= 95 and x <= 98 ) then''')
cambia_en('Tec_Aplicar', '''        elseif x == 106 or x == 109 or x == 93 or x == 94 or x == 104 then''',
          '''        elseif x == 106 or x == 109 or x == 93 or x == 94 or x == 104 or x == 99 or x == 100 then
            // v28s: también Muro de hielo y Sun Strike (Invoker).''')

TEC = [(95, 'AVq1', 2900., 'Q', 1, 'Chaos Meteor', 'Técnica.', 'DL0S'),
       (96, 'AVq2', 2000., 'W', 0, 'EMP', 'Técnica.', 'DL0T'),
       (97, 'AVq3', 2100., 'E', 0, 'Tornado', 'Técnica.', 'DL0U'),
       (98, 'AVq4', 5800., 'R', 0, 'Cataclismo', 'Técnica.', 'DL0V'),
       (99, 'AVqH', 2900., '', 1, 'Muro de hielo', 'Pasiva: tus disparos alzan a veces|nun muro de hielo sobre el blanco.', 'DL0W'),
       (100, 'AVqS', 2900., '', 1, 'Sun Strike', 'Pasiva: tus disparos llaman a veces|nun Sun Strike sobre un enemigo.', 'DL0X')]
filas = ['    // v28s: técnicas del Invoker (T6 = base: el factor es la curva del tier; puentes AVqH y AVqS sólo identifican el\n'
         '    // factor de las pasivas).\n']
for x, pu, t6, tecla, ini, nom, des, cua in TEC:
    filas.append(f'''    set Tec_Puente[{x}] = '{pu}'
    set Tec_Real[{x}] = 0
    set Tec_Max[{x}] = 6
    set Tec_T6[{x}] = {t6:.1f}
    set Tec_Base[{x}] = {t6:.1f}
    set Tec_Tecla[{x}] = "{tecla}"
    set Tec_Ini[{x}] = {ini}
    set Cua_Nom[{x}] = "{nom}"
    set Cua_Des[{x}] = "{des}"
    set Cua_Tex[{x}] = '{cua}'
''')
cambia('''    set Cua_Tex[104] = 'DL0R'
''', '''    set Cua_Tex[104] = 'DL0R'
''' + ''.join(filas))

# ---------------------------------------------------------------- cuerpo, botones, impactos
cambia('''    if Hero_Choice[p] == 3 then
        set id='hFnx'
    endif
''', '''    if Hero_Choice[p] == 3 then
        set id='hFnx'
    endif
    // v28s: celda 4, Invoker.
    if Hero_Choice[p] == 4 then
        set id='hInv'
    endif
''')
cambia_en('Don_Botones', '''        call UnitAddAbility(Game_Ctrl[p], 'AFq3')
        call UnitAddAbility(Game_Ctrl[p], 'AFq4')
    else''', '''        call UnitAddAbility(Game_Ctrl[p], 'AFq3')
        call UnitAddAbility(Game_Ctrl[p], 'AFq4')
    elseif id == 'hInv' then
        // v28s: Invoker (Q Chaos Meteor, W EMP, E Tornado, R Cataclismo); las pasivas no tienen botón.
        call UnitAddAbility(Game_Ctrl[p], 'AVq1')
        call UnitAddAbility(Game_Ctrl[p], 'AVq2')
        call UnitAddAbility(Game_Ctrl[p], 'AVq3')
        call UnitAddAbility(Game_Ctrl[p], 'AVq4')
    else''')
cambia('''        call s__UnitHitShape_register('hFnx' , 1.6 , 48.) // v27x: Fénix, como Ivan
''', '''        call s__UnitHitShape_register('hFnx' , 1.6 , 48.) // v27x: Fénix, como Ivan
        call s__UnitHitShape_register('hInv' , 1.6 , 48.) // v28s: Invoker, como Ivan
''')
cambia(''' or GetUnitTypeId(Game_Hero[Prc_P]) == 'hFnx' ) then''',
       ''' or GetUnitTypeId(Game_Hero[Prc_P]) == 'hFnx' or GetUnitTypeId(Game_Hero[Prc_P]) == 'hInv' ) then''')
cambia('''    call RegisterSpellEffectEvent('AFq4', function Fnx_R)
''', '''    call RegisterSpellEffectEvent('AFq4', function Fnx_R)
    // v28s: Invoker.
    call RegisterSpellEffectEvent('AVq1', function Ink_BotQ)
    call RegisterSpellEffectEvent('AVq2', function Ink_BotW)
    call RegisterSpellEffectEvent('AVq3', function Ink_BotE)
    call RegisterSpellEffectEvent('AVq4', function Ink_BotR)
''')
cambia(r'''    call Preload("war3mapImported\\RetratoFenix.mdx")
''', r'''    call Preload("war3mapImported\\RetratoFenix.mdx")
    // v28s: Invoker.
    call Preload("war3mapImported\\RetratoInvoker.mdx")
    call Preload("war3mapImported\\InvokerKael.mdx")
''')
cambia_en('Pj_Cambiar', '''k < 0 or k > 3 or (k == 0 and n != "0") then''', '''k < 0 or k > 4 or (k == 0 and n != "0") then''')
cambia_en('Pj_Cambiar', '''"Uso: -pj N   0 Tauren, 1 Cairne, 2 Ivan, 3 Fénix"''',
          '''"Uso: -pj N   0 Tauren, 1 Cairne, 2 Ivan, 3 Fénix, 4 Invoker"''')

# ---------------------------------------------------------------- selección: icono, retrato, voces
cambia('''    set Hero_Icon[3] = 'DT4F'
''', '''    set Hero_Icon[3] = 'DT4F'
    // v28s: la celda 4 es el Invoker.
    set Hero_Icon[4] = 'DT4V'
''')
cambia('''    call Ret_Crear(3, 'dpf3')
''', '''    call Ret_Crear(3, 'dpf3')
    // v28s: Invoker (retrato de Ivan con la túnica blanca).
    call Ret_Crear(4, 'dpv4')
''')
cambia_en('Hero_Idle', '''    call SetUnitAnimationByIndex(Hero_Ret[3], 0)
''', '''    call SetUnitAnimationByIndex(Hero_Ret[3], 0)
    call SetUnitAnimationByIndex(Hero_Ret[4], 0)
''')
cambia_en('Hero_Say', '''        elseif Hero_Choice[p] == 2 or Hero_Choice[p] == 3 then''',
          '''        elseif Hero_Choice[p] == 2 or Hero_Choice[p] == 3 or Hero_Choice[p] == 4 then''')
cambia_en('Hero_StopVoices', '''        exitwhen i > 11''', '''        exitwhen i > 14''')
cambia(r'''    call Hero_NewVoice(11, "Units\\Human\\Phoenix\\PhoenixYes1.wav", 1553)
''', r'''    call Hero_NewVoice(11, "Units\\Human\\Phoenix\\PhoenixYes1.wav", 1553)
    // v28s: Invoker (otras frases de Kael que las de Ivan; duración medida de los wav de War3xlocal.mpq).
    call Hero_NewVoice(12, "Units\\Human\\Kael\\KaelWhat3.wav", 1871)
    call Hero_NewVoice(13, "Units\\Human\\Kael\\KaelYesAttack1.wav", 1340)
    call Hero_NewVoice(14, "Units\\Human\\Kael\\KaelYes3.wav", 1255)
''')

# ---------------------------------------------------------------- panel de habilidades
TEXTOS = {
    95: ('Chaos Meteor (|cffffcc00Q|r)', ['Un meteorito cae en el punto, quema a', '300 al caer y rueda 1550 hacia delante',
                                         'quemando cada 0,5 s lo que toca.', '', '', '', '',
                                         '|cff808080Recarga 9,75 s, sin maná.|r']),
    96: ('EMP (|cffffcc00W|r)', ['Una carga eléctrica crece 2,9 s en el', 'suelo del punto y al final estalla:',
                                 'daño fuerte a 700.', '', '', '', '', '|cff808080Recarga 14,62 s, sin maná.|r']),
    97: ('Tornado (|cffffcc00E|r)', ['Un tornado recorre 3200 hacia el punto', 'y levanta 2,9 s a los enemigos que',
                                     'toca. En el aire se les puede seguir', 'dañando; al caer reciben daño.', '', '', '',
                                     '|cff808080Recarga 14,62 s, sin maná.|r']),
    98: ('Cataclismo (|cffffcc00R|r)', ['Una copia sube al cielo sobre el punto', 'entre rayos y lanza Deafening Blast en',
                                        'círculo: empuja y quita el ataque 4 s.', 'Luego, 8 s de lluvia al azar: Sun',
                                        'Strike, meteoritos y EMP 2,5 veces', 'mayores y tornados.', '',
                                        '|cff808080Recarga 27 s, sin maná.|r']),
    99: ('Muro de hielo (pasiva)', ['Al acertar con el arma, a veces se alza', 'un muro de hielo de través sobre el',
                                    'blanco: 6 s, daña y frena a quien lo', 'toca.', '', '', '',
                                    '|cff808080Como mucho uno cada 5 s.|r']),
    100: ('Sun Strike (pasiva)', ['Al acertar con el arma, a veces un rayo', 'de sol cae 1,7 s después sobre un',
                                  'enemigo al azar: daño a 800 (4 veces', 'el área de DotA).', '', '', '',
                                  '|cff808080Como mucho uno cada 3 s.|r']),
}
datos = ['    // v28s: Invoker (celda 4).\n    set Hab_N[4] = 6\n']
for k, x in enumerate(range(95, 101)):
    datos.append('    set Hab_Orden[%d] = %d\n' % (32 + k, x))
for x, (nom, lineas) in TEXTOS.items():
    assert len(lineas) == 8 and all(len(l.replace('|cff808080', '').replace('|r', '')) <= 42 for l in lineas), x
    datos.append('    set Hab_Nom[%d] = "%s"\n' % (x, nom))
    for l, s in enumerate(lineas):
        datos.append('    set Hab_L[%d] = "%s"\n' % (x * 8 + l, s))
datos.append('    set Hab_NomTxt[4] = "%s"\n    set Hab_NomW[4] = %.1f\n' % (grad('Invoker'), len('Invoker') * 0.03 * 580))
cambia_en('Hab_Datos', '''    set Hab_L[623] = ""
''', '''    set Hab_L[623] = ""
''' + ''.join(datos))
iconos = []
for k, (x, carta) in enumerate(zip(range(95, 101), ['DL0S', 'DL0T', 'DL0U', 'DL0V', 'DL0W', 'DL0X'])):
    iconos.append("    set Hab_Ico[%d] = Title_Pic('uidb', %.1f, 528, 38, 38, 402, '%s')\n"
                  "    call SetUnitScale(Hab_Ico[%d], 0, 0, 0)\n" % (x, 1487 + 42 * (k - 2.5), carta, x))
cambia_en('Hab_Build', '''    call SetUnitScale(Hab_Ico[104], 0, 0, 0)
''', '''    call SetUnitScale(Hab_Ico[104], 0, 0, 0)
    // v28s: Invoker.
''' + ''.join(iconos))

# ---------------------------------------------------------------- pasivas por disparo
cambia_en('Prc_Golpe', '''    if t == 'hFnx' then
        call Fpl_Marca(p, Prc_T)
        set h = null
        return
    endif
''', '''    if t == 'hFnx' then
        call Fpl_Marca(p, Prc_T)
        set h = null
        return
    endif
    // v28s: el Invoker tira por separado Muro de hielo y Sun Strike, cada una con su recarga.
    if t == 'hInv' then
        if Prc_T != null and UnitAlive(h) then
            call Ink_Pasivas(p, Prc_T)
        endif
        set h = null
        return
    endif
''')

# ---------------------------------------------------------------- código del Invoker
antes_funcion('Prc_Golpe', r'''// ======================================================================== v28s: Invoker
// Daño de técnica del Invoker a u (d ya lleva su factor; Her_Dano suma las mejoras del héroe).
function Ink_Dano takes integer p, unit u, real d returns nothing
    local unit src = Cop_Fuente(p)
    if u != null and GetWidgetLife(u) > 0.405 and d > 0. then
        set d = Her_Dano(p, d)
        call UnitDamageTarget(src, u, d, false, false, Dano_Ataque(6), Dano_TipoArma, null)
        call Barras_Golpe(src, u)
    endif
    set src = null
endfunction
// Deja en Ink_Grupo los enemigos válidos que tocan el círculo (x, y, r) (r ya con el factor de área).
function Ink_Tocan takes integer p, real x, real y, real r returns nothing
    local unit src = Cop_Fuente(p)
    local player o = Player(p)
    local boolean antes = s__GroundCollision_shaped
    local unit u
    if Ink_Grupo == null then
        set Ink_Grupo = CreateGroup()
    endif
    if Cop_Enum == null then
        set Cop_Enum = CreateGroup()
    endif
    call GroupClear(Ink_Grupo)
    set s__GroundCollision_shaped = true
    call GroupEnumUnitsInRange(Cop_Enum, x, y, r + 128., null)
    loop
        set u = FirstOfGroup(Cop_Enum)
        exitwhen u == null
        call GroupRemoveUnit(Cop_Enum, u)
        if s__GroundCollision_isTarget(u, src, o) and s__GroundCollision_touches(u, x, y, r) then
            call GroupAddUnit(Ink_Grupo, u)
        endif
    endloop
    set s__GroundCollision_shaped = antes
    set src = null
    set o = null
endfunction
// Tornado: levanta 2,9 s (pausa propia, truco de Amrf, +350 de altura). Sigue siendo unidad de tierra: las técnicas
// le siguen pegando. Al caer, d de daño.
function Ink_Levantar takes integer p, unit u, real d returns nothing
    local integer i = 0
    loop
        exitwhen i >= Lev_N
        if Lev_U[i] == u then
            return
        endif
        set i = i + 1
    endloop
    if Lev_N >= 128 or IsUnitType(u, UNIT_TYPE_STRUCTURE) then
        return
    endif
    set Lev_U[Lev_N] = u
    set Lev_K[Lev_N] = 97
    set Lev_P[Lev_N] = p
    set Lev_Dano[Lev_N] = d
    set Lev_Pausa[Lev_N] = not IsUnitPaused(u)
    if Lev_Pausa[Lev_N] then
        call PauseUnit(u, true)
    endif
    if UnitAddAbility(u, 'Amrf') then
        call UnitRemoveAbility(u, 'Amrf')
    endif
    call SetUnitFlyHeight(u, GetUnitDefaultFlyHeight(u) + 350., 700.)
    set Lev_E[Lev_N] = AddSpecialEffectTarget("Abilities\\Spells\\NightElf\\Cyclone\\CycloneTarget.mdl", u, "origin")
    set Lev_N = Lev_N + 1
endfunction
function Ink_LevTick takes nothing returns nothing
    local integer i = Lev_N - 1
    local unit u
    loop
        exitwhen i < 0
        set u = Lev_U[i]
        set Lev_K[i] = Lev_K[i] - 1
        if GetUnitTypeId(u) == 0 or Lev_K[i] <= 0 or GetWidgetLife(u) <= 0.405 then
            if GetUnitTypeId(u) != 0 then
                call SetUnitFlyHeight(u, GetUnitDefaultFlyHeight(u), 2000.)
                if Lev_Pausa[i] then
                    call PauseUnit(u, false)
                endif
                call Ink_Dano(Lev_P[i], u, Lev_Dano[i])
            endif
            call DestroyEffect(Lev_E[i])
            set Lev_N = Lev_N - 1
            set Lev_U[i] = Lev_U[Lev_N]
            set Lev_K[i] = Lev_K[Lev_N]
            set Lev_P[i] = Lev_P[Lev_N]
            set Lev_Dano[i] = Lev_Dano[Lev_N]
            set Lev_Pausa[i] = Lev_Pausa[Lev_N]
            set Lev_E[i] = Lev_E[Lev_N]
            set Lev_U[Lev_N] = null
            set Lev_E[Lev_N] = null
        endif
        set i = i - 1
    endloop
    set u = null
endfunction
// Deafening Blast: empujón suave de 25 pasos (0,75 s) que va frenando; se para en suelo no transitable.
function Ink_Empujar takes unit u, real ang, real dist returns nothing
    local integer i = 0
    if IsUnitType(u, UNIT_TYPE_STRUCTURE) then
        return
    endif
    loop
        exitwhen i >= Kb_N
        if Kb_U[i] == u then
            set Kb_VX[i] = 2. * dist / 25. * Cos(ang)
            set Kb_VY[i] = 2. * dist / 25. * Sin(ang)
            set Kb_K[i] = 25
            return
        endif
        set i = i + 1
    endloop
    if Kb_N >= 128 then
        return
    endif
    set Kb_U[Kb_N] = u
    set Kb_VX[Kb_N] = 2. * dist / 25. * Cos(ang)
    set Kb_VY[Kb_N] = 2. * dist / 25. * Sin(ang)
    set Kb_K[Kb_N] = 25
    set Kb_N = Kb_N + 1
endfunction
function Ink_KbTick takes nothing returns nothing
    local integer i = Kb_N - 1
    local unit u
    local real f
    local real x
    local real y
    loop
        exitwhen i < 0
        set u = Kb_U[i]
        set Kb_K[i] = Kb_K[i] - 1
        if GetUnitTypeId(u) != 0 and GetWidgetLife(u) > 0.405 and Kb_K[i] >= 0 then
            set f = I2R(Kb_K[i] + 1) / 25.
            set x = GetUnitX(u) + Kb_VX[i] * f
            set y = GetUnitY(u) + Kb_VY[i] * f
            if Cop_Dentro(x, y) and ( IsUnitType(u, UNIT_TYPE_FLYING) or IsTerrainWalkable(x, y) ) then
                call SetUnitX(u, x)
                call SetUnitY(u, y)
            else
                set Kb_K[i] = -1
            endif
        endif
        if GetUnitTypeId(u) == 0 or GetWidgetLife(u) <= 0.405 or Kb_K[i] <= 0 then
            set Kb_N = Kb_N - 1
            set Kb_U[i] = Kb_U[Kb_N]
            set Kb_VX[i] = Kb_VX[Kb_N]
            set Kb_VY[i] = Kb_VY[Kb_N]
            set Kb_K[i] = Kb_K[Kb_N]
            set Kb_U[Kb_N] = null
        endif
        set i = i - 1
    endloop
    set u = null
endfunction
// Sin ataque s segundos: Abun (carga de madriguera) quita el ataque mientras la tiene. No se toca a quien ya la tenga.
function Ink_Desarmar takes unit u, real s returns nothing
    local integer i = 0
    local integer k = R2I(s / 0.03)
    loop
        exitwhen i >= Dsa_N
        if Dsa_U[i] == u then
            if Dsa_K[i] < k then
                set Dsa_K[i] = k
            endif
            return
        endif
        set i = i + 1
    endloop
    if Dsa_N >= 128 or IsUnitType(u, UNIT_TYPE_STRUCTURE) or GetUnitAbilityLevel(u, 'Abun') > 0 then
        return
    endif
    if not UnitAddAbility(u, 'Abun') then
        return
    endif
    set Dsa_U[Dsa_N] = u
    set Dsa_K[Dsa_N] = k
    set Dsa_E[Dsa_N] = AddSpecialEffectTarget("Abilities\\Spells\\Other\\Silence\\SilenceTarget.mdl", u, "overhead")
    set Dsa_N = Dsa_N + 1
endfunction
function Ink_DsaTick takes nothing returns nothing
    local integer i = Dsa_N - 1
    loop
        exitwhen i < 0
        set Dsa_K[i] = Dsa_K[i] - 1
        if GetUnitTypeId(Dsa_U[i]) == 0 or Dsa_K[i] <= 0 then
            if GetUnitTypeId(Dsa_U[i]) != 0 then
                call UnitRemoveAbility(Dsa_U[i], 'Abun')
            endif
            call DestroyEffect(Dsa_E[i])
            set Dsa_N = Dsa_N - 1
            set Dsa_U[i] = Dsa_U[Dsa_N]
            set Dsa_K[i] = Dsa_K[Dsa_N]
            set Dsa_E[i] = Dsa_E[Dsa_N]
            set Dsa_U[Dsa_N] = null
            set Dsa_E[Dsa_N] = null
        endif
        set i = i - 1
    endloop
endfunction
// Rayo corto (k pasos de 0,03 s).
function Ink_Rayo takes real x1, real y1, real z1, real x2, real y2, real z2, integer k returns nothing
    if Ilr_N >= 64 then
        return
    endif
    set Ilr_L[Ilr_N] = AddLightningEx("CLPB", true, x1, y1, z1, x2, y2, z2)
    set Ilr_K[Ilr_N] = k
    set Ilr_N = Ilr_N + 1
endfunction
function Ink_RayoTick takes nothing returns nothing
    local integer i = Ilr_N - 1
    loop
        exitwhen i < 0
        set Ilr_K[i] = Ilr_K[i] - 1
        if Ilr_K[i] <= 0 then
            call DestroyLightning(Ilr_L[i])
            set Ilr_N = Ilr_N - 1
            set Ilr_L[i] = Ilr_L[Ilr_N]
            set Ilr_K[i] = Ilr_K[Ilr_N]
            set Ilr_L[Ilr_N] = null
        endif
        set i = i - 1
    endloop
endfunction
// Pieza nueva (o -1 si la lista está llena). Guarda el factor de daño y de área de ese momento.
function Ink_Nueva takes integer t, integer p, real x, real y returns integer
    local integer i = Ink_N
    local integer j = 0
    if i >= 128 then
        return -1
    endif
    set Ink_N = i + 1
    set Ink_T[i] = t
    set Ink_P[i] = p
    set Ink_K[i] = 0
    set Ink_Fase[i] = 0
    set Ink_X[i] = x
    set Ink_Y[i] = y
    set Ink_X2[i] = x
    set Ink_Y2[i] = y
    set Ink_A[i] = 0.
    set Ink_D[i] = 0.
    set Ink_S[i] = 1.
    set Ink_Fac[i] = Cop_Fac
    set Ink_AFac[i] = Cop_AFac
    set Ink_U[i] = null
    set Ink_E[i] = null
    set Ink_G[i] = null
    loop
        exitwhen j >= 16
        set Ink_SU[i * 16 + j] = null
        set Ink_SE[i * 16 + j] = null
        set j = j + 1
    endloop
    return i
endfunction
// Quita la pieza i: efectos fuera (con su animación de muerte), piezas a la lista de Ivan y la última a su lugar.
function Ink_Quitar takes integer i returns nothing
    local integer n = Ink_N - 1
    local integer j = 0
    if Ink_E[i] != null then
        call DestroyEffect(Ink_E[i])
    endif
    if Ink_U[i] != null then
        call Fnx_Soltar(Ink_U[i], 20)
    endif
    if Ink_G[i] != null then
        call DestroyGroup(Ink_G[i])
    endif
    loop
        exitwhen j >= 16
        if Ink_SE[i * 16 + j] != null then
            call DestroyEffect(Ink_SE[i * 16 + j])
        endif
        if Ink_SU[i * 16 + j] != null then
            call Fnx_Soltar(Ink_SU[i * 16 + j], 10)
        endif
        set Ink_SU[i * 16 + j] = Ink_SU[n * 16 + j]
        set Ink_SE[i * 16 + j] = Ink_SE[n * 16 + j]
        set Ink_SU[n * 16 + j] = null
        set Ink_SE[n * 16 + j] = null
        set j = j + 1
    endloop
    set Ink_T[i] = Ink_T[n]
    set Ink_P[i] = Ink_P[n]
    set Ink_K[i] = Ink_K[n]
    set Ink_Fase[i] = Ink_Fase[n]
    set Ink_X[i] = Ink_X[n]
    set Ink_Y[i] = Ink_Y[n]
    set Ink_X2[i] = Ink_X2[n]
    set Ink_Y2[i] = Ink_Y2[n]
    set Ink_A[i] = Ink_A[n]
    set Ink_D[i] = Ink_D[n]
    set Ink_S[i] = Ink_S[n]
    set Ink_Fac[i] = Ink_Fac[n]
    set Ink_AFac[i] = Ink_AFac[n]
    set Ink_U[i] = Ink_U[n]
    set Ink_E[i] = Ink_E[n]
    set Ink_G[i] = Ink_G[n]
    set Ink_U[n] = null
    set Ink_E[n] = null
    set Ink_G[n] = null
    set Ink_N = n
endfunction
// Área con el factor de la pieza i (opciones de Cop limpias salvo las que se den después).
function Ink_Area takes integer i, real x, real y, real r, real dano returns integer
    set Cop_Fac = Ink_Fac[i]
    set Cop_AFac = Ink_AFac[i]
    return Cop_Area(Ink_P[i], null, Ink_A[i], x, y, r, dano)
endfunction

// --- creadores (Cop_Fac y Cop_AFac ya puestos por quien llama) ---
// Chaos Meteor: tamaño s (área y efectos); el daño extra va en Cop_Fac.
function Ink_Meteoro takes integer p, real x, real y, real a, real s returns nothing
    local integer i = Ink_Nueva(1, p, x, y)
    if i < 0 then
        return
    endif
    set Ink_A[i] = a
    set Ink_S[i] = s
    set Ink_D[i] = 1550.
    call Fnx_Efe("Units\\Demon\\Infernal\\InfernalBirth.mdl", x, y, 0., 1.5 * s, 35)
endfunction
function Ink_Emp takes integer p, real x, real y, real s returns nothing
    local integer i = Ink_Nueva(2, p, x, y)
    if i < 0 then
        return
    endif
    set Ink_S[i] = s
    set Ink_U[i] = Fnx_Dumi(x, y, 80., s)
    set Ink_E[i] = AddSpecialEffectTarget("Abilities\\Weapons\\FarseerMissile\\FarseerMissile.mdl", Ink_U[i], "origin")
    call Son_3D("Abilities\\Spells\\Orc\\Purge\\PurgeTarget1.wav", x, y, 110, "SpellsEAX", Player(p))
endfunction
function Ink_Tornado takes integer p, real x, real y, real a, real dist returns nothing
    local integer i = Ink_Nueva(3, p, x, y)
    if i < 0 then
        return
    endif
    set Ink_A[i] = a
    set Ink_D[i] = dist
    set Ink_G[i] = CreateGroup()
    set Ink_U[i] = Fnx_Dumi(x, y, 0., 1.)
    call SetUnitFacing(Ink_U[i], a * bj_RADTODEG)
    set Ink_E[i] = AddSpecialEffectTarget("Abilities\\Spells\\Other\\Tornado\\TornadoElemental.mdl", Ink_U[i], "origin")
    call Son_3D("Abilities\\Spells\\NightElf\\Cyclone\\CycloneBirth1.wav", x, y, 110, "SpellsEAX", Player(p))
endfunction
// Muro de hielo: 15 bloques a 80 en la recta de ángulo a centrada en (x, y).
function Ink_Muro takes integer p, real x, real y, real a returns nothing
    local integer i = Ink_Nueva(4, p, x - 560. * Cos(a), y - 560. * Sin(a))
    local integer j = 0
    if i < 0 then
        return
    endif
    set Ink_A[i] = a
    set Ink_X2[i] = x + 560. * Cos(a)
    set Ink_Y2[i] = y + 560. * Sin(a)
    loop
        exitwhen j >= 15
        set Ink_SE[i * 16 + j] = AddSpecialEffect("Abilities\\Spells\\Undead\\FreezingBreath\\FreezingBreathTargetArt.mdl", Ink_X[i] + 80. * j * Cos(a), Ink_Y[i] + 80. * j * Sin(a))
        set j = j + 1
    endloop
    call Son_3D("Abilities\\Spells\\Undead\\FrostNova\\FrostNovaTarget1.wav", x, y, 110, "SpellsEAX", Player(p))
endfunction
// Sun Strike: marca y, a 1,7 s, el rayo de sol (área 800 × s).
function Ink_Sol takes integer p, real x, real y, real s returns nothing
    local integer i = Ink_Nueva(5, p, x, y)
    if i < 0 then
        return
    endif
    set Ink_S[i] = s
    call Fnx_Efe("Abilities\\Spells\\Items\\VampiricPotion\\VampPotionCaster.mdl", x, y, 0., 4. * s, 20)
endfunction

// --- pasos (true: la pieza termina) ---
function Ink_PasoMeteoro takes integer i returns boolean
    local real s = Ink_S[i]
    local real x
    local real y
    if Ink_Fase[i] == 0 then
        if Ink_K[i] < 25 then
            return false
        endif
        // Cae: quema 500 a 300 y empieza a rodar.
        call Cop_Opc()
        call Ink_Area(i, Ink_X[i], Ink_Y[i], 300. * s, 500.)
        call Fnx_Efe("Objects\\Spawnmodels\\Other\\NeutralBuildingExplosion\\NeutralBuildingExplosion.mdl", Ink_X[i], Ink_Y[i], 0., s, 30)
        call Son_3D("Abilities\\Spells\\Demon\\RainOfFire\\RainOfFireTarget2.wav", Ink_X[i], Ink_Y[i], 120, "SpellsEAX", Player(Ink_P[i]))
        set Ink_U[i] = Fnx_Dumi(Ink_X[i], Ink_Y[i], 40. * s, 3. * s)
        set Ink_E[i] = AddSpecialEffectTarget("Abilities\\Weapons\\DemonHunterMissile\\DemonHunterMissile.mdl", Ink_U[i], "origin")
        set Ink_Fase[i] = 1
        set Ink_K[i] = 0
        return false
    endif
    // Rueda a 300/s hasta 1550; cada 0,5 s 200 a 300.
    set x = Ink_X[i] + 9. * Cos(Ink_A[i])
    set y = Ink_Y[i] + 9. * Sin(Ink_A[i])
    if not Cop_Dentro(x, y) then
        return true
    endif
    set Ink_X[i] = x
    set Ink_Y[i] = y
    call SetUnitX(Ink_U[i], x)
    call SetUnitY(Ink_U[i], y)
    if ModuloInteger(Ink_K[i], 17) == 0 then
        call Cop_Opc()
        call Ink_Area(i, x, y, 300. * s, 200.)
        call Fnx_Efe("Objects\\Spawnmodels\\Other\\NeutralBuildingExplosion\\NeutralBuildingExplosion.mdl", x, y, 0., 0.5 * s, 30)
    endif
    if ModuloInteger(Ink_K[i], 34) == 0 then
        call Son_3D("Sound\\Buildings\\Fire\\OrcHumanLargeBuildingFire1.wav", x, y, 90, "SpellsEAX", Player(Ink_P[i]))
    endif
    set Ink_D[i] = Ink_D[i] - 9.
    return Ink_D[i] <= 0.
endfunction
function Ink_PasoEmp takes integer i returns boolean
    local real s = Ink_S[i]
    local real a
    local real r
    // Carga 2,9 s: crece de ×1 a ×4 con rayos cortos desde el suelo.
    if Ink_K[i] < 97 then
        set r = s * (1. + 3. * I2R(Ink_K[i]) / 97.)
        call SetUnitScale(Ink_U[i], r, r, r)
        if ModuloInteger(Ink_K[i], 5) == 0 then
            set a = GetRandomReal(0., 2. * bj_PI)
            set r = GetRandomReal(150., 350.) * s
            call Ink_Rayo(Ink_X[i] + r * Cos(a), Ink_Y[i] + r * Sin(a), Cop_Z(Ink_X[i] + r * Cos(a), Ink_Y[i] + r * Sin(a)), Ink_X[i], Ink_Y[i], Cop_Z(Ink_X[i], Ink_Y[i]) + 80., 5)
        endif
        return false
    endif
    call Cop_Opc()
    call Ink_Area(i, Ink_X[i], Ink_Y[i], 700. * s, 1800.)
    call Fnx_Efe("Abilities\\Spells\\Human\\Thunderclap\\ThunderClapCaster.mdl", Ink_X[i], Ink_Y[i], 0., 3. * s, 20)
    call Son_3D("Abilities\\Spells\\Human\\ThunderClap\\ThunderClapCaster.wav", Ink_X[i], Ink_Y[i], 120, "SpellsEAX", Player(Ink_P[i]))
    return true
endfunction
function Ink_PasoTornado takes integer i returns boolean
    local integer p = Ink_P[i]
    local real x = Ink_X[i] + 30. * Cos(Ink_A[i])
    local real y = Ink_Y[i] + 30. * Sin(Ink_A[i])
    local unit u
    if not Cop_Dentro(x, y) then
        return true
    endif
    set Ink_X[i] = x
    set Ink_Y[i] = y
    call SetUnitX(Ink_U[i], x)
    call SetUnitY(Ink_U[i], y)
    if ModuloInteger(Ink_K[i], 2) == 0 then
        call Ink_Tocan(p, x, y, 225. * Ink_AFac[i])
        loop
            set u = FirstOfGroup(Ink_Grupo)
            exitwhen u == null
            call GroupRemoveUnit(Ink_Grupo, u)
            if not IsUnitInGroup(u, Ink_G[i]) then
                call GroupAddUnit(Ink_G[i], u)
                call Ink_Dano(p, u, 200. * Ink_Fac[i])
                if GetWidgetLife(u) > 0.405 then
                    call Ink_Levantar(p, u, 500. * Ink_Fac[i])
                endif
            endif
        endloop
    endif
    set Ink_D[i] = Ink_D[i] - 30.
    return Ink_D[i] <= 0.
endfunction
function Ink_PasoMuro takes integer i returns boolean
    if ModuloInteger(Ink_K[i], 17) == 1 then
        call Cop_Opc()
        set Cop_oSeg = true
        set Cop_oX2 = Ink_X2[i]
        set Cop_oY2 = Ink_Y2[i]
        set Cop_oFre = 1.
        call Ink_Area(i, Ink_X[i], Ink_Y[i], 105., 80.)
        call Cop_Opc()
    endif
    return Ink_K[i] >= 200
endfunction
function Ink_PasoSol takes integer i returns boolean
    local real s = Ink_S[i]
    if Ink_K[i] < 57 then
        return false
    endif
    call Fnx_Efe("Abilities\\Spells\\Other\\Doom\\DoomDeath.mdl", Ink_X[i], Ink_Y[i], 0., 4. * s, 30)
    call Son_3D("Abilities\\Spells\\Human\\FlameStrike\\FlameStrikeTargetWaveNonLoop1.wav", Ink_X[i], Ink_Y[i], 120, "SpellsEAX", Player(Ink_P[i]))
    call Cop_Opc()
    call Ink_Area(i, Ink_X[i], Ink_Y[i], 800. * s, 800.)
    return true
endfunction
// Lluvia de la R alrededor de (Ink_X2, Ink_Y2).
function Ink_Lluvia takes integer i returns nothing
    local integer p = Ink_P[i]
    local real a = GetRandomReal(0., 2. * bj_PI)
    local real r = GetRandomReal(0., 1200.) * Ink_AFac[i]
    local real x = Ink_X2[i] + r * Cos(a)
    local real y = Ink_Y2[i] + r * Sin(a)
    local integer k = GetRandomInt(1, 100)
    if not Cop_Dentro(x, y) then
        return
    endif
    set Cop_AFac = Ink_AFac[i]
    set Cop_Fac = Ink_Fac[i]
    if k <= 35 then
        call Ink_Sol(p, x, y, 1.)
    elseif k <= 60 then
        set Cop_Fac = Ink_Fac[i] * 2.5
        call Ink_Meteoro(p, x, y, a, 2.5)
    elseif k <= 80 then
        set Cop_Fac = Ink_Fac[i] * 2.5
        call Ink_Emp(p, x, y, 2.5)
    else
        call Ink_Tornado(p, x, y, GetRandomReal(0., 2. * bj_PI), 1600.)
    endif
    call Ink_Rayo(GetUnitX(Ink_U[i]), GetUnitY(Ink_U[i]), Fnx_ZU(Ink_U[i]), x, y, Cop_Z(x, y), 8)
endfunction
// R: copia que sube (0-50), Deafening Blast en anillo (50-80) y 8 s de lluvia (80-347).
function Ink_PasoR takes integer i returns boolean
    local integer p = Ink_P[i]
    local integer k = Ink_K[i]
    local integer j
    local real f
    local real x
    local real y
    local real r
    local real a
    local unit c = Ink_U[i]
    local unit u
    if c == null or GetUnitTypeId(c) == 0 then
        set c = null
        return true
    endif
    if ModuloInteger(k, 66) == 1 then
        call SetUnitAnimationByIndex(c, 8)
    endif
    // Rayos que la golpean desde el cielo.
    if ModuloInteger(k, 3) == 0 and ( k <= 50 or ModuloInteger(k, 9) == 0 ) then
        set a = GetRandomReal(0., 2. * bj_PI)
        set r = GetRandomReal(100., 400.)
        call Ink_Rayo(GetUnitX(c) + r * Cos(a), GetUnitY(c) + r * Sin(a), Fnx_ZU(c) + 900., GetUnitX(c), GetUnitY(c), Fnx_ZU(c), 6)
        if ModuloInteger(k, 15) == 0 then
            call Son_3D("Abilities\\Spells\\Other\\Monsoon\\MonsoonLightningHit.wav", GetUnitX(c), GetUnitY(c), 100, "SpellsEAX", Player(p))
        endif
    endif
    if k <= 50 then
        set f = I2R(k) / 50.
        call SetUnitX(c, Ink_X[i] + (Ink_X2[i] - Ink_X[i]) * f)
        call SetUnitY(c, Ink_Y[i] + (Ink_Y2[i] - Ink_Y[i]) * f)
        call SetUnitFlyHeight(c, 500. * f, 0.)
        if k == 50 then
            // Deafening Blast: 12 ondas hacia fuera.
            set Ink_G[i] = CreateGroup()
            set j = 0
            loop
                exitwhen j >= 12
                set Ink_SU[i * 16 + j] = Fnx_Dumi(Ink_X2[i], Ink_Y2[i], 60., 2.)
                call SetUnitFacing(Ink_SU[i * 16 + j], 30. * j)
                set Ink_SE[i * 16 + j] = AddSpecialEffectTarget("Abilities\\Spells\\Items\\WandOfNeutralization\\NeutralizationMissile.mdl", Ink_SU[i * 16 + j], "origin")
                set j = j + 1
            endloop
            call Fnx_Efe("Abilities\\Spells\\Human\\Thunderclap\\ThunderClapCaster.mdl", Ink_X2[i], Ink_Y2[i], 0., 3., 20)
            call Son_3D("Abilities\\Spells\\Orc\\Shockwave\\Shockwave.wav", Ink_X2[i], Ink_Y2[i], 127, "SpellsEAX", Player(p))
        endif
    elseif k <= 80 then
        set r = 33.3 * I2R(k - 50) * Ink_AFac[i]
        set j = 0
        loop
            exitwhen j >= 12
            if Ink_SU[i * 16 + j] != null then
                call SetUnitX(Ink_SU[i * 16 + j], Ink_X2[i] + r * Cos(j * bj_PI / 6.))
                call SetUnitY(Ink_SU[i * 16 + j], Ink_Y2[i] + r * Sin(j * bj_PI / 6.))
            endif
            set j = j + 1
        endloop
        call Ink_Tocan(p, Ink_X2[i], Ink_Y2[i], r)
        loop
            set u = FirstOfGroup(Ink_Grupo)
            exitwhen u == null
            call GroupRemoveUnit(Ink_Grupo, u)
            if not IsUnitInGroup(u, Ink_G[i]) then
                call GroupAddUnit(Ink_G[i], u)
                call Ink_Dano(p, u, 600. * Ink_Fac[i])
                if GetWidgetLife(u) > 0.405 then
                    call Ink_Empujar(u, Atan2(GetUnitY(u) - Ink_Y2[i], GetUnitX(u) - Ink_X2[i]), 500.)
                    call Ink_Desarmar(u, 4.)
                endif
            endif
        endloop
        if k == 80 then
            set j = 0
            loop
                exitwhen j >= 12
                if Ink_SE[i * 16 + j] != null then
                    call DestroyEffect(Ink_SE[i * 16 + j])
                    set Ink_SE[i * 16 + j] = null
                endif
                if Ink_SU[i * 16 + j] != null then
                    call Fnx_Soltar(Ink_SU[i * 16 + j], 10)
                    set Ink_SU[i * 16 + j] = null
                endif
                set j = j + 1
            endloop
        endif
    elseif k < 347 then
        if ModuloInteger(k - 80, 20) == 0 then
            call Ink_Lluvia(i)
        endif
    else
        // Se desvanece (Dissipate) y la lista de Ivan la quita a los 2 s.
        call SetUnitAnimationByIndex(c, 10)
        set c = null
        return true
    endif
    set c = null
    set u = null
    return false
endfunction
function Ink_Tick takes nothing returns nothing
    local integer i = Ink_N - 1
    local integer t
    local boolean fin
    loop
        exitwhen i < 0
        set Ink_K[i] = Ink_K[i] + 1
        set t = Ink_T[i]
        if t == 1 then
            set fin = Ink_PasoMeteoro(i)
        elseif t == 2 then
            set fin = Ink_PasoEmp(i)
        elseif t == 3 then
            set fin = Ink_PasoTornado(i)
        elseif t == 4 then
            set fin = Ink_PasoMuro(i)
        elseif t == 5 then
            set fin = Ink_PasoSol(i)
        else
            set fin = Ink_PasoR(i)
        endif
        if fin then
            call Ink_Quitar(i)
        endif
        set i = i - 1
    endloop
    call Ink_LevTick()
    call Ink_KbTick()
    call Ink_DsaTick()
    call Ink_RayoTick()
    set Cop_Fac = 1.
    set Cop_AFac = 1.
    if Ink_N == 0 and Lev_N == 0 and Kb_N == 0 and Dsa_N == 0 and Ilr_N == 0 then
        set Ink_On = false
        call PauseTimer(Ink_Reloj)
    endif
endfunction
function Ink_Arrancar takes nothing returns nothing
    if Ink_Reloj == null then
        set Ink_Reloj = CreateTimer()
    endif
    if not Ink_On and Ink_N > 0 then
        set Ink_On = true
        call TimerStart(Ink_Reloj, 0.03, true, function Ink_Tick)
    endif
    set Cop_Fac = 1.
    set Cop_AFac = 1.
endfunction

// --- botones ---
// Q Chaos Meteor: al punto (150-1200), rueda alejándose del héroe.
function Ink_BotQ takes nothing returns nothing
    local integer p = Cop_Inicio()
    if p < 0 then
        return
    endif
    call Cop_Punto(150., 1200.)
    call Ink_Meteoro(p, Cop_PX, Cop_PY, Cop_LA, 1.)
    call Ink_Arrancar()
endfunction
// W EMP: al punto (150-1200).
function Ink_BotW takes nothing returns nothing
    local integer p = Cop_Inicio()
    if p < 0 then
        return
    endif
    call Cop_Punto(150., 1200.)
    call Ink_Emp(p, Cop_PX, Cop_PY, 1.)
    call Ink_Arrancar()
endfunction
// E Tornado: 3200 desde el héroe hacia el punto.
function Ink_BotE takes nothing returns nothing
    local integer p = Cop_Inicio()
    if p < 0 then
        return
    endif
    call Ink_Tornado(p, Cop_HX, Cop_HY, Cop_LA, 3200.)
    call Ink_Arrancar()
endfunction
// R Cataclismo: al punto (300-1500).
function Ink_BotR takes nothing returns nothing
    local integer p = Cop_Inicio()
    local integer i
    local unit c
    if p < 0 then
        return
    endif
    call Cop_Punto(300., 1500.)
    set i = Ink_Nueva(6, p, Cop_HX, Cop_HY)
    if i >= 0 then
        set Ink_X2[i] = Cop_PX
        set Ink_Y2[i] = Cop_PY
        set c = CreateUnit(Player(p), 'hCpV', Cop_HX, Cop_HY, Cop_LA * bj_RADTODEG)
        call SetUnitPathing(c, false)
        if UnitAddAbility(c, 'Amrf') then
            call UnitRemoveAbility(c, 'Amrf')
        endif
        call SetUnitAnimationByIndex(c, 8)
        set Ink_U[i] = c
        call Son_3D("Abilities\\Spells\\Human\\MassTeleport\\MassTeleportTarget.wav", Cop_HX, Cop_HY, 120, "SpellsEAX", Player(p))
    endif
    set c = null
    call Ink_Arrancar()
endfunction
// Pasivas (sólo disparos): Muro de hielo sobre el blanco y Sun Strike en un enemigo al azar a 1500, cada una con su
// tirada (4-25 % según el arma, como las otras pasivas) y su recarga.
function Ink_Pasivas takes integer p, unit b returns nothing
    local real ahora = TimerGetElapsed(s__RapidPair_clock)
    local unit h = Game_Hero[p]
    local real c = RMaxBJ(0.04, RMinBJ(0.25, 0.25 * Arm_Int[Arm_W(p)]))
    local unit e
    if Tec_Niv[p * 200 + 99] > 0 and ahora >= Ink_IceCd[p] and GetRandomReal(0., 1.) < c then
        set Ink_IceCd[p] = ahora + 5.
        set Cop_Fac = Tec_FacAb(p, 'AVqH')
        call Ink_Muro(p, GetUnitX(b), GetUnitY(b), Atan2(GetUnitY(b) - GetUnitY(h), GetUnitX(b) - GetUnitX(h)) + bj_PI / 2.)
    endif
    if Tec_Niv[p * 200 + 100] > 0 and ahora >= Ink_SunCd[p] and GetRandomReal(0., 1.) < c then
        set e = Fnx_Azar(p, GetUnitX(h), GetUnitY(h), 1500.)
        if e != null then
            set Ink_SunCd[p] = ahora + 3.
            set Cop_Fac = Tec_FacAb(p, 'AVqS')
            call Ink_Sol(p, GetUnitX(e), GetUnitY(e), 1.)
        endif
    endif
    call Ink_Arrancar()
    set h = null
    set e = null
endfunction
''')

assert src.count("v28s") >= 15, src.count("v28s")
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v28s: Invoker añadido')
