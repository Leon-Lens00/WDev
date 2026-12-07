#!/usr/bin/env python3
"""v28x (01/12/2026), sobre v28w. Leon: "implementa, toma los efectos usa el mapa ya que se vean bien" (Soldado de
Toy Soldiers 1.56 con Q Mortero pegajoso, W Torreta centinela, E Bombardeo de artillería, R Ataque aéreo y pasivas
por disparo Balas de fósforo y Analgésico).

Soldado en la celda 5 (cuerpo hSld = Marine de Toys ×1,5, técnicas 40-45, puentes ASq1-ASq4 con las recargas del
Invoker); piezas en la lista Ink del Invoker (tipos 11-18):
- Q (40): 6 obuses (uno cada 0,18 s) en arco a puntos al azar a 250 del punto (150-1400); cada uno se pega al enemigo
  más cercano a 140 (o al suelo), parpadea y a los 0,6 s estalla: 350 a 250 y frena 2,5 s; luego 3 explosiones de
  racimo a 100-200 (120 a 150).
- W (41): torreta 20 s en el punto (150-600): ráfagas de 2,4 s cada 3,9 s, un disparo cada 0,15 s al más cercano a 1000
  (110 a 90); fogonazo y sonido cada dos disparos.
- E (42): marca de 500 en el punto (150-1500) 8 s; un cohete cada 0,3 s cae de 1400 en 0,42 s a un punto al azar
  (400 a 250).
- R (43): girocóptero a 700 de altura cruza el punto en la dirección del lanzamiento; 16 bombas cada 0,24 s
  separadas 180 (±72) caen de 700 en 0,6 s (700 a 320, explosión ×3 como en Toys).
- Pasivas sólo por disparo: Balas de fósforo (44, 4-25 % según arma, 250 a 200, cada 1 s) y Analgésico (45: con menos
  del 50 % de vida cura 15 % de la máxima × factor del tier, mínimo 5 %, cada 8 s).
Uso: v28x.py ENTRADA_V28W.j SALIDA.j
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


assert 'Sld_' not in src and 'hSld' not in src and 'v28x' not in src

# ---------------------------------------------------------------- globales
cambia('\nendglobals\n', r'''
// v28x: Soldado (recargas de las pasivas y unidad elegida por Sld_Cerca).
real array Sld_FosCd
real array Sld_PilCd
unit Sld_Ult = null
endglobals
''')

# ---------------------------------------------------------------- técnicas: rangos, factor y botones
cambia(r'''    call Pj_Fijar('hInv', 4, 0, 'hMfV', 1., 'DT4V', 'hbiV', "Invoker", 95, 8)
''', r'''    call Pj_Fijar('hInv', 4, 0, 'hMfV', 1., 'DT4V', 'hbiV', "Invoker", 95, 8)
    // v28x: Soldado de Toy Soldiers, celda 5; técnicas 40-45 (Q W E R y las pasivas Balas de fósforo y Analgésico).
    call Pj_Fijar('hSld', 5, 0, 'hMfS', 1.5, 'DT5S', 'hbiS', "Soldado", 40, 6)
''')
cambia_en('Tec_FacAb', '''    local integer x = 63
''', '''    local integer x = 40
''')
cambia_en('Tec_FacAb', '''        // v27g: también Ivan (105-109).
        if x == 78 then''', '''        // v28x: el Soldado usa 40-45; de 46 se salta a 63.
        if x == 46 then
            set x = 63
        endif
        // v27g: también Ivan (105-109).
        if x == 78 then''')
cambia_en('Tec_FacAb', ''' or ( x >= 95 and x <= 98 ) or x == 101 then''',
          ''' or ( x >= 95 and x <= 98 ) or x == 101 or ( x >= 40 and x <= 43 ) then
                // v28x: también Q W E R del Soldado.''')
cambia_en('Tec_Aplicar', '''        elseif x == 106 or x == 109 or x == 93 or x == 94 or x == 104 or x == 99 or x == 100 or x == 96 or x == 102 then''',
          '''        elseif x == 106 or x == 109 or x == 93 or x == 94 or x == 104 or x == 99 or x == 100 or x == 96 or x == 102 or x == 44 or x == 45 then
            // v28x: también Balas de fósforo y Analgésico (Soldado).''')

TEC = [(40, 'ASq1', 2900., 'Q', 1, 'Mortero pegajoso', 'Técnica.', 'DS40'),
       (41, 'ASq2', 2000., 'W', 0, 'Torreta centinela', 'Técnica.', 'DS41'),
       (42, 'ASq3', 2100., 'E', 0, 'Bombardeo de artillería', 'Técnica.', 'DS42'),
       (43, 'ASq4', 5800., 'R', 0, 'Ataque aéreo', 'Técnica.', 'DS43'),
       (44, 'ASqF', 2900., '', 1, 'Balas de fósforo', 'Pasiva: tus disparos a veces|nestallan en fuego.', 'DS44'),
       (45, 'ASqA', 2900., '', 0, 'Analgésico', 'Pasiva: con poca vida, tus disparos|nte curan.', 'DS45')]
filas = ['    // v28x: técnicas del Soldado (T6 = base; ASqF y ASqA sólo identifican el factor de las pasivas).\n']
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
cambia('''    set Cua_Tex[102] = 'DL0Z'
''', '''    set Cua_Tex[102] = 'DL0Z'
''' + ''.join(filas))

# ---------------------------------------------------------------- cuerpo, botones, impactos
cambia('''    if Hero_Choice[p] == 4 then
        set id='hInv'
    endif
''', '''    if Hero_Choice[p] == 4 then
        set id='hInv'
    endif
    // v28x: celda 5, Soldado.
    if Hero_Choice[p] == 5 then
        set id='hSld'
    endif
''')
cambia_en('Don_Botones', '''    elseif id == 'hInv' then
''', '''    elseif id == 'hSld' then
        // v28x: Soldado (Q Mortero pegajoso, W Torreta centinela, E Bombardeo de artillería, R Ataque aéreo).
        call UnitAddAbility(Game_Ctrl[p], 'ASq1')
        call UnitAddAbility(Game_Ctrl[p], 'ASq2')
        call UnitAddAbility(Game_Ctrl[p], 'ASq3')
        call UnitAddAbility(Game_Ctrl[p], 'ASq4')
    elseif id == 'hInv' then
''')
cambia('''        call s__UnitHitShape_register('hInv' , 1.6 , 48.) // v28s: Invoker, como Ivan
''', '''        call s__UnitHitShape_register('hInv' , 1.6 , 48.) // v28s: Invoker, como Ivan
        call s__UnitHitShape_register('hSld' , 1.6 , 48.) // v28x: Soldado, como Ivan
''')
cambia(''' or GetUnitTypeId(Game_Hero[Prc_P]) == 'hInv' ) then''',
       ''' or GetUnitTypeId(Game_Hero[Prc_P]) == 'hInv' or GetUnitTypeId(Game_Hero[Prc_P]) == 'hSld' ) then''')
cambia('''    call RegisterSpellEffectEvent('AVq4', function Ink_BotR)
''', '''    call RegisterSpellEffectEvent('AVq4', function Ink_BotR)
    // v28x: Soldado.
    call RegisterSpellEffectEvent('ASq1', function Sld_BotQ)
    call RegisterSpellEffectEvent('ASq2', function Sld_BotW)
    call RegisterSpellEffectEvent('ASq3', function Sld_BotE)
    call RegisterSpellEffectEvent('ASq4', function Sld_BotR)
''')
cambia(r'''    call Preload("war3mapImported\\InvokerKael.mdx")
''', r'''    call Preload("war3mapImported\\InvokerKael.mdx")
    // v28x: Soldado y sus efectos de Toy Soldiers.
    call Preload("war3mapImported\\RetratoSoldado.mdx")
    call Preload("war3mapImported\\SldMarine.mdx")
    call Preload("war3mapImported\\SldNade.mdx")
    call Preload("war3mapImported\\SldCohete.mdx")
    call Preload("war3mapImported\\SldMarca.mdx")
    call Preload("war3mapImported\\SldTorreta.mdx")
    call Preload("war3mapImported\\SldBala.mdx")
    call Preload("war3mapImported\\SldExpSuelo.mdx")
    call Preload("war3mapImported\\SldExpSuelo2.mdx")
    call Preload("war3mapImported\\SldExpAire.mdx")
    call Preload("war3mapImported\\SldDestello.mdx")
    call Preload("war3mapImported\\SldFogonazo.mdx")
''')
cambia_en('Pj_Cambiar', '''k < 0 or k > 4 or (k == 0 and n != "0") then''', '''k < 0 or k > 5 or (k == 0 and n != "0") then''')
cambia_en('Pj_Cambiar', '''"Uso: -pj N   0 Tauren, 1 Cairne, 2 Ivan, 3 Fénix, 4 Invoker"''',
          '''"Uso: -pj N   0 Tauren, 1 Cairne, 2 Ivan, 3 Fénix, 4 Invoker, 5 Soldado"''')

# ---------------------------------------------------------------- selección: icono, retrato, voces
cambia('''    set Hero_Icon[4] = 'DT4V'
''', '''    set Hero_Icon[4] = 'DT4V'
    // v28x: la celda 5 es el Soldado.
    set Hero_Icon[5] = 'DT5S'
''')
cambia('''    call Ret_Crear(4, 'dpv4')
''', '''    call Ret_Crear(4, 'dpv4')
    // v28x: Soldado (retrato fijo del Marine de Toy Soldiers).
    call Ret_Crear(5, 'dps5')
''')
cambia_en('Hero_Idle', '''    call SetUnitAnimationByIndex(Hero_Ret[4], 0)
''', '''    call SetUnitAnimationByIndex(Hero_Ret[4], 0)
    call SetUnitAnimationByIndex(Hero_Ret[5], 0)
''')
cambia_en('Hero_Say', '''        elseif Hero_Choice[p] == 2 or Hero_Choice[p] == 3 or Hero_Choice[p] == 4 then''',
          '''        elseif Hero_Choice[p] == 2 or Hero_Choice[p] == 3 or Hero_Choice[p] == 4 or Hero_Choice[p] == 5 then''')
cambia_en('Hero_StopVoices', '''        exitwhen i > 14''', '''        exitwhen i > 17''')
cambia(r'''    call Hero_NewVoice(14, "Units\\Human\\Kael\\KaelYes3.wav", 1255)
''', r'''    call Hero_NewVoice(14, "Units\\Human\\Kael\\KaelYes3.wav", 1255)
    // v28x: Soldado (fusilero del juego; duración medida de los wav de war3.mpq).
    call Hero_NewVoice(15, "Units\\Human\\Rifleman\\RiflemanReady1.wav", 1321)
    call Hero_NewVoice(16, "Units\\Human\\Rifleman\\RiflemanYesAttack1.wav", 794)
    call Hero_NewVoice(17, "Units\\Human\\Rifleman\\RiflemanWhat1.wav", 877)
''')

# ---------------------------------------------------------------- panel de habilidades
TEXTOS = {
    40: ('Mortero pegajoso (|cffffcc00Q|r)', ['Lanza 6 obuses al punto. Cada uno se', 'pega al enemigo que toca (o al suelo),',
                                              'estalla a los 0,6 s, frena mucho y', 'suelta un racimo de 3 explosiones.', '', '', '',
                                              '|cff808080Recarga 9,75 s, sin maná.|r']),
    41: ('Torreta centinela (|cffffcc00W|r)', ['Deja una torreta 20 s en el punto.', 'Dispara ráfagas de 2,4 s al enemigo',
                                               'más cercano a 1000.', '', '', '', '', '|cff808080Recarga 14,62 s, sin maná.|r']),
    42: ('Bombardeo (|cffffcc00E|r)', ['Marca un círculo de 500 en el punto:', 'durante 8 s caen cohetes del cielo al',
                                       'azar dentro de él.', '', '', '', '', '|cff808080Recarga 14,62 s, sin maná.|r']),
    43: ('Ataque aéreo (|cffffcc00R|r)', ['Un avión cruza el punto en la dirección', 'del lanzamiento y suelta 16 bombas en',
                                          'línea: daño fuerte a 320 cada una.', '', '', '', '',
                                          '|cff808080Recarga 27 s, sin maná.|r']),
    44: ('Balas de fósforo (pasiva)', ['Al acertar con el arma, a veces el', 'blanco estalla en fuego: daño a 200.',
                                       '', '', '', '', '', '|cff808080Como mucho una cada 1 s.|r']),
    45: ('Analgésico (pasiva)', ['Al acertar con el arma con menos de la', 'mitad de vida, te curas el 15 % de tu',
                                 'vida máxima (menos en tiers bajos).', '', '', '', '', '|cff808080Como mucho uno cada 8 s.|r']),
}
datos = ['    // v28x: Soldado (celda 5).\n    set Hab_N[5] = 6\n']
for k, x in enumerate(range(40, 46)):
    datos.append('    set Hab_Orden[%d] = %d\n' % (40 + k, x))
for x, (nom, lineas) in TEXTOS.items():
    assert len(lineas) == 8 and all(len(l.replace('|cff808080', '').replace('|r', '')) <= 42 for l in lineas), x
    datos.append('    set Hab_Nom[%d] = "%s"\n' % (x, nom))
    for l, s in enumerate(lineas):
        datos.append('    set Hab_L[%d] = "%s"\n' % (x * 8 + l, s))
datos.append('    set Hab_NomTxt[5] = "%s"\n    set Hab_NomW[5] = %.1f\n' % (grad('Soldado'), len('Soldado') * 0.03 * 580))
cambia_en('Hab_Datos', '''    set Hab_NomW[4] = 121.8
''', '''    set Hab_NomW[4] = 121.8
''' + ''.join(datos))
iconos = []
for k, x in enumerate(range(40, 46)):
    iconos.append("    set Hab_Ico[%d] = Title_Pic('uidb', %.1f, 528, 38, 38, 402, 'DS%d')\n"
                  "    call SetUnitScale(Hab_Ico[%d], 0, 0, 0)\n" % (x, 1487 + 42 * (k - 2.5), x, x))
cambia_en('Hab_Build', '''    call SetUnitScale(Hab_Ico[102], 0, 0, 0)
''', '''    call SetUnitScale(Hab_Ico[102], 0, 0, 0)
    // v28x: Soldado.
''' + ''.join(iconos))

# ---------------------------------------------------------------- pasivas por disparo
cambia_en('Prc_Golpe', '''    if t == 'hInv' then
''', '''    // v28x: el Soldado tira Balas de fósforo y Analgésico, cada una con su recarga.
    if t == 'hSld' then
        if Prc_T != null and UnitAlive(h) then
            call Sld_Pasivas(p, Prc_T)
        endif
        set h = null
        return
    endif
    if t == 'hInv' then
''')

# ---------------------------------------------------------------- piezas: tipos 11-18 en Ink_Tick
cambia_en('Ink_Tick', '''        elseif t == 8 then
            set fin = Ink_PasoBlast(i)
        else''', '''        elseif t == 8 then
            set fin = Ink_PasoBlast(i)
        elseif t >= 11 and t <= 18 then
            // v28x: piezas del Soldado.
            set fin = Sld_Paso(i)
        else''')

# ---------------------------------------------------------------- código del Soldado: pasos (antes de Ink_Tick)
antes_funcion('Ink_Tick', r'''// ======================================================================== v28x: Soldado (Toy Soldiers)
// Piezas en la lista Ink (reloj de 0,03 s). Tipos: 11 obús en vuelo, 12 torreta, 13 bombardeo, 14 ataque aéreo,
// 15 cohete o bomba que cae, 16 obús pegado, 17 explosión del racimo, 18 lanzador de los 6 obuses.
// Modelos de Toy Soldiers 1.56 (SnaKy; Marine de qassamzed, torreta de Lord-T-Rex, explosiones de WILLTHEALMIGHTY).

// El enemigo válido más cercano a (x, y) dentro de r (o null), en Sld_Ult.
function Sld_Cerca takes integer p, real x, real y, real r returns unit
    local unit u
    local real d
    local real m = 999999999.
    set Sld_Ult = null
    call Ink_Tocan(p, x, y, r)
    loop
        set u = FirstOfGroup(Ink_Grupo)
        exitwhen u == null
        call GroupRemoveUnit(Ink_Grupo, u)
        set d = (GetUnitX(u) - x) * (GetUnitX(u) - x) + (GetUnitY(u) - y) * (GetUnitY(u) - y)
        if d < m then
            set m = d
            set Sld_Ult = u
        endif
    endloop
    return Sld_Ult
endfunction

// Explosión de Toy Soldiers como pieza (sólo tienen Birth): se ve unos 4 s y se quita.
function Sld_Boom takes integer id, real x, real y, real z, real s returns nothing
    call Ink_Pieza(id, x, y, z, GetRandomReal(0., 360.), s, 1.5, 255, 255, 255, 40)
    call SetUnitAnimationByIndex(Ink_Ult, 0)
endfunction

// Cohete (tipo 0) o bomba (tipo 1) que cae desde z en n pasos; daño d a r al tocar el suelo.
function Sld_Caida takes integer p, real x, real y, real z, integer n, real d, real r, integer tipo returns nothing
    local integer j
    if not Cop_Dentro(x, y) then
        return
    endif
    set j = Ink_Nueva(15, p, x, y)
    if j < 0 then
        return
    endif
    set Ink_X2[j] = z
    set Ink_Y2[j] = I2R(n)
    set Ink_D[j] = d
    set Ink_S[j] = r
    set Ink_Fase[j] = tipo
    if tipo == 0 then
        set Ink_U[j] = Fnx_Dumi(x, y, z, 1.6)
        set Ink_E[j] = AddSpecialEffectTarget("war3mapImported\\SldCohete.mdl", Ink_U[j], "origin")
    else
        set Ink_U[j] = Fnx_Dumi(x, y, z, 2.2)
        set Ink_E[j] = AddSpecialEffectTarget("Abilities\\Weapons\\GyroCopter\\GyroCopterMissile.mdl", Ink_U[j], "origin")
        call Son_3D("war3mapImported\\SldSilbido.wav", x, y, 90, "SpellsEAX", Player(p))
    endif
    // Morro hacia abajo: en la dumi la inclinación es el índice de animación (+90).
    call SetUnitAnimationByIndex(Ink_U[j], 0)
endfunction

function Sld_PasoCaida takes integer i returns boolean
    local real q = I2R(Ink_K[i]) / Ink_Y2[i]
    local real s = Ink_AFac[i]
    local real x = Ink_X[i]
    local real y = Ink_Y[i]
    if q < 1. then
        call SetUnitFlyHeight(Ink_U[i], Ink_X2[i] * (1. - q), 0.)
        return false
    endif
    call Cop_Opc()
    call Ink_Area(i, x, y, Ink_S[i], Ink_D[i])
    if Ink_Fase[i] == 0 then
        call Sld_Boom('hSk8', x, y, 12., 1.5 * s)
        call Son_3D("war3mapImported\\SldExplota2.wav", x, y, 100, "SpellsEAX", Player(Ink_P[i]))
    else
        call Sld_Boom('hSk7', x, y, 12., 3. * s)
        call Son_3D("war3mapImported\\SldExplota.wav", x, y, 120, "SpellsEAX", Player(Ink_P[i]))
    endif
    call Fnx_Efe("war3mapImported\\SldDestello.mdl", x, y, 40., 1.2 * s, 20)
    return true
endfunction

// Lanzador de la Q: un obús cada 0,18 s, 6 en total, desde donde esté el héroe hacia el punto (±250).
function Sld_PasoLanza takes integer i returns boolean
    local integer p = Ink_P[i]
    local unit h = Game_Hero[p]
    local integer j
    local real a
    local real r
    local real hx
    local real hy
    if ModuloInteger(Ink_K[i], 6) != 1 then
        set h = null
        return false
    endif
    if not UnitAlive(h) then
        set h = null
        return true
    endif
    set hx = GetUnitX(h)
    set hy = GetUnitY(h)
    set a = GetRandomReal(0., 2. * bj_PI)
    set r = GetRandomReal(0., 250.) * Ink_AFac[i]
    set Cop_Fac = Ink_Fac[i]
    set Cop_AFac = Ink_AFac[i]
    set j = Ink_Nueva(11, p, Ink_X[i] + r * Cos(a), Ink_Y[i] + r * Sin(a))
    if j >= 0 then
        set Ink_X2[j] = hx
        set Ink_Y2[j] = hy
        set r = SquareRoot((Ink_X[j] - hx) * (Ink_X[j] - hx) + (Ink_Y[j] - hy) * (Ink_Y[j] - hy))
        set Ink_D[j] = RMinBJ(30., 14. + r / 100.)
        set a = Atan2(Ink_Y[j] - hy, Ink_X[j] - hx)
        set Ink_U[j] = Ink_Pieza('hSk1', hx, hy, 70., a * bj_RADTODEG, 1.8, 1., 255, 255, 255, 0)
        call SetUnitAnimationByIndex(Ink_U[j], 1)
    endif
    call Son_3D("Units\\Human\\MortarTeam\\MortarTeamAttack1.wav", hx, hy, 90, "SpellsEAX", Player(p))
    set Ink_Fase[i] = Ink_Fase[i] + 1
    set h = null
    return Ink_Fase[i] >= 6
endfunction

// Obús en arco (cumbre 400); al caer se pega al enemigo más cercano a 140 o queda en el suelo.
function Sld_PasoObus takes integer i returns boolean
    local real q = I2R(Ink_K[i]) / Ink_D[i]
    if q < 1. then
        call SetUnitX(Ink_U[i], Ink_X2[i] + (Ink_X[i] - Ink_X2[i]) * q)
        call SetUnitY(Ink_U[i], Ink_Y2[i] + (Ink_Y[i] - Ink_Y2[i]) * q)
        call SetUnitFlyHeight(Ink_U[i], 70. * (1. - q) + 25. * q + 1600. * q * (1. - q), 0.)
        return false
    endif
    call SetUnitX(Ink_U[i], Ink_X[i])
    call SetUnitY(Ink_U[i], Ink_Y[i])
    call SetUnitFlyHeight(Ink_U[i], 20., 0.)
    set Ink_T[i] = 16
    set Ink_K[i] = 0
    set Ink_G[i] = CreateGroup()
    if Sld_Cerca(Ink_P[i], Ink_X[i], Ink_Y[i], 140.) != null then
        call GroupAddUnit(Ink_G[i], Sld_Ult)
    endif
    call Son_3D("war3mapImported\\SldPega.wav", Ink_X[i], Ink_Y[i], 100, "SpellsEAX", Player(Ink_P[i]))
    return false
endfunction

// Obús pegado: sigue al enemigo, parpadea en rojo y a los 0,6 s estalla (350 a 250, frena 2,5 s) y suelta el racimo.
function Sld_PasoPegado takes integer i returns boolean
    local unit u = FirstOfGroup(Ink_G[i])
    local integer k = 0
    local integer j
    local real a
    local real r
    if u != null and UnitAlive(u) then
        set Ink_X[i] = GetUnitX(u)
        set Ink_Y[i] = GetUnitY(u)
        call SetUnitX(Ink_U[i], Ink_X[i])
        call SetUnitY(Ink_U[i], Ink_Y[i])
        call SetUnitFlyHeight(Ink_U[i], GetUnitFlyHeight(u) + 45., 0.)
    endif
    set u = null
    if ModuloInteger(Ink_K[i], 4) < 2 then
        call SetUnitVertexColor(Ink_U[i], 255, 60, 60, 255)
    else
        call SetUnitVertexColor(Ink_U[i], 255, 255, 255, 255)
    endif
    if Ink_K[i] < 20 then
        return false
    endif
    call Cop_Opc()
    call Ink_Area(i, Ink_X[i], Ink_Y[i], 250., 350.)
    call Cop_FrenarArea(Ink_P[i], Ink_X[i], Ink_Y[i], 250. * Ink_AFac[i], 2.5)
    call Sld_Boom('hSk8', Ink_X[i], Ink_Y[i], 12., 1.5 * Ink_AFac[i])
    call Fnx_Efe("war3mapImported\\SldDestello.mdl", Ink_X[i], Ink_Y[i], 40., Ink_AFac[i], 20)
    call Son_3D("war3mapImported\\SldExplota.wav", Ink_X[i], Ink_Y[i], 110, "SpellsEAX", Player(Ink_P[i]))
    loop
        exitwhen k >= 3
        set a = GetRandomReal(0., 2. * bj_PI)
        set r = GetRandomReal(100., 200.) * Ink_AFac[i]
        set Cop_Fac = Ink_Fac[i]
        set Cop_AFac = Ink_AFac[i]
        set j = Ink_Nueva(17, Ink_P[i], Ink_X[i] + r * Cos(a), Ink_Y[i] + r * Sin(a))
        if j >= 0 then
            set Ink_D[j] = 5. + 4. * k
        endif
        set k = k + 1
    endloop
    call SetUnitVertexColor(Ink_U[i], 255, 255, 255, 0)
    return true
endfunction

function Sld_PasoRacimo takes integer i returns boolean
    if I2R(Ink_K[i]) < Ink_D[i] then
        return false
    endif
    call Cop_Opc()
    call Ink_Area(i, Ink_X[i], Ink_Y[i], 150., 120.)
    call Sld_Boom('hSk8', Ink_X[i], Ink_Y[i], 12., 0.8 * Ink_AFac[i])
    call Son_3D("war3mapImported\\SldExplota2.wav", Ink_X[i], Ink_Y[i], 85, "SpellsEAX", Player(Ink_P[i]))
    return true
endfunction

// Torreta: 20 s; ciclos de 3,9 s con ráfaga de 2,4 s (un disparo cada 0,15 s: 110 a 90 del blanco más cercano a 1000).
function Sld_PasoTorreta takes integer i returns boolean
    local integer c = ModuloInteger(Ink_K[i], 130)
    local real x = Ink_X[i]
    local real y = Ink_Y[i]
    local real a
    local real ex
    local real ey
    if Ink_K[i] >= 667 then
        call SetUnitAnimationByIndex(Ink_U[i], 2)
        return true
    endif
    if c >= 80 or ModuloInteger(c, 5) != 0 then
        return false
    endif
    if Sld_Cerca(Ink_P[i], x, y, 1000.) == null then
        return false
    endif
    set ex = GetUnitX(Sld_Ult)
    set ey = GetUnitY(Sld_Ult)
    set a = Atan2(ey - y, ex - x)
    call SetUnitFacing(Ink_U[i], a * bj_RADTODEG)
    if ModuloInteger(c, 20) == 0 then
        call SetUnitAnimationByIndex(Ink_U[i], 1)
    endif
    call Cop_Opc()
    call Ink_Area(i, ex, ey, 90., 110.)
    call Fnx_Efe("war3mapImported\\SldBala.mdl", ex, ey, 50., 1., 4)
    if ModuloInteger(c, 10) == 0 then
        call Fnx_Efe("war3mapImported\\SldFogonazo.mdl", x + 115. * Cos(a), y + 115. * Sin(a), 90., 1., 3)
        call Son_3D("war3mapImported\\SldTorreta.wav", x, y, 90, "SpellsEAX", Player(Ink_P[i]))
    endif
    return false
endfunction

// Bombardeo: 8 s; un cohete cada 0,3 s en un punto al azar del círculo de 500 (400 a 250).
function Sld_PasoBombardeo takes integer i returns boolean
    local real a
    local real r
    if Ink_K[i] >= 267 then
        call SetUnitVertexColor(Ink_U[i], 255, 60, 255, 0)
        return true
    endif
    if ModuloInteger(Ink_K[i], 10) != 1 then
        return false
    endif
    set a = GetRandomReal(0., 2. * bj_PI)
    set r = 500. * Ink_AFac[i] * SquareRoot(GetRandomReal(0., 1.))
    set Cop_Fac = Ink_Fac[i]
    set Cop_AFac = Ink_AFac[i]
    call Sld_Caida(Ink_P[i], Ink_X[i] + r * Cos(a), Ink_Y[i] + r * Sin(a), 1400., 14, 400., 250., 0)
    return false
endfunction

// Ataque aéreo: el girocóptero cruza a 750/s y a 700 de altura; 16 bombas cada 0,24 s, separadas 180 (±72 de lado).
function Sld_PasoAereo takes integer i returns boolean
    local real a = Ink_A[i]
    local real o = -1687.5 + 22.5 * Ink_K[i]
    local real l
    local integer n
    call SetUnitX(Ink_U[i], Ink_X[i] + o * Cos(a))
    call SetUnitY(Ink_U[i], Ink_Y[i] + o * Sin(a))
    if Ink_K[i] >= 160 then
        call SetUnitScale(Ink_U[i], 0., 0., 0.)
        return true
    endif
    if Ink_K[i] < 15 or ModuloInteger(Ink_K[i] - 15, 8) != 0 then
        return false
    endif
    set n = (Ink_K[i] - 15) / 8
    if n >= 16 then
        return false
    endif
    set o = -1350. + 180. * n
    set l = GetRandomReal(-72., 72.)
    set Cop_Fac = Ink_Fac[i]
    set Cop_AFac = Ink_AFac[i]
    call Sld_Caida(Ink_P[i], Ink_X[i] + o * Cos(a) - l * Sin(a), Ink_Y[i] + o * Sin(a) + l * Cos(a), 700., 20, 700., 320., 1)
    return false
endfunction

function Sld_Paso takes integer i returns boolean
    local integer t = Ink_T[i]
    if t == 11 then
        return Sld_PasoObus(i)
    elseif t == 12 then
        return Sld_PasoTorreta(i)
    elseif t == 13 then
        return Sld_PasoBombardeo(i)
    elseif t == 14 then
        return Sld_PasoAereo(i)
    elseif t == 15 then
        return Sld_PasoCaida(i)
    elseif t == 16 then
        return Sld_PasoPegado(i)
    elseif t == 17 then
        return Sld_PasoRacimo(i)
    endif
    return Sld_PasoLanza(i)
endfunction
''')

# ---------------------------------------------------------------- botones y pasivas (antes de Prc_Golpe)
antes_funcion('Prc_Golpe', r'''// ======================================================================== v28x: Soldado, botones y pasivas
function Sld_BotQ takes nothing returns nothing
    local integer p = Cop_Inicio()
    if p < 0 then
        return
    endif
    call Cop_Punto(150., 1400.)
    call Ink_Nueva(18, p, Cop_PX, Cop_PY)
    call Ink_Arrancar()
endfunction

function Sld_BotW takes nothing returns nothing
    local integer p = Cop_Inicio()
    local integer i
    if p < 0 then
        return
    endif
    call Cop_Punto(150., 600.)
    set i = Ink_Nueva(12, p, Cop_PX, Cop_PY)
    if i >= 0 then
        set Ink_U[i] = Ink_Pieza('hSk5', Cop_PX, Cop_PY, 0., Cop_LA * bj_RADTODEG, 1.15, 1., 255, 255, 255, 0)
        call SetUnitAnimationByIndex(Ink_U[i], 0)
        call Son_3D("war3mapImported\\SldTorreta.wav", Cop_PX, Cop_PY, 110, "SpellsEAX", Player(p))
    endif
    call Ink_Arrancar()
endfunction

function Sld_BotE takes nothing returns nothing
    local integer p = Cop_Inicio()
    local integer i
    if p < 0 then
        return
    endif
    call Cop_Punto(150., 1500.)
    set i = Ink_Nueva(13, p, Cop_PX, Cop_PY)
    if i >= 0 then
        // Marca de Toy Soldiers (radio 80) tintada de magenta, al tamaño del círculo de 500.
        set Ink_U[i] = Ink_Pieza('hSk4', Cop_PX, Cop_PY, 0., 0., 6.25 * Cop_AFac, 1., 255, 60, 255, 0)
        call SetUnitAnimationByIndex(Ink_U[i], 0)
        call Son_3D("war3mapImported\\SldSilbido.wav", Cop_PX, Cop_PY, 110, "SpellsEAX", Player(p))
    endif
    call Ink_Arrancar()
endfunction

function Sld_BotR takes nothing returns nothing
    local integer p = Cop_Inicio()
    local integer i
    if p < 0 then
        return
    endif
    call Cop_Punto(150., 1500.)
    set i = Ink_Nueva(14, p, Cop_PX, Cop_PY)
    if i >= 0 then
        set Ink_A[i] = Cop_LA
        set Ink_U[i] = Fnx_Dumi(Cop_PX - 1687.5 * Cos(Cop_LA), Cop_PY - 1687.5 * Sin(Cop_LA), 700., 2.5)
        call SetUnitFacing(Ink_U[i], Cop_LA * bj_RADTODEG)
        set Ink_E[i] = AddSpecialEffectTarget("Units\\Human\\Gyrocopter\\Gyrocopter.mdl", Ink_U[i], "origin")
        call Son_3D("war3mapImported\\SldAvion.wav", Cop_PX, Cop_PY, 127, "SpellsEAX", Player(p))
    endif
    call Ink_Arrancar()
endfunction

function Sld_Pasivas takes integer p, unit b returns nothing
    local real ahora = TimerGetElapsed(s__RapidPair_clock)
    local unit h = Game_Hero[p]
    local real c = RMaxBJ(0.04, RMinBJ(0.25, 0.25 * Arm_Int[Arm_W(p)]))
    local real x = GetUnitX(b)
    local real y = GetUnitY(b)
    local real v
    // Balas de fósforo: estallido de fuego en el blanco, 250 a 200, como mucho cada 1 s.
    if Tec_Niv[p * 200 + 44] > 0 and ahora >= Sld_FosCd[p] and GetRandomReal(0., 1.) < c then
        set Sld_FosCd[p] = ahora + 1.
        set Cop_Fac = Tec_FacAb(p, 'ASqF')
        call Cop_Opc()
        call Cop_Area(p, null, 0., x, y, 200., 250.)
        call Sld_Boom('hSk9', x, y, 40., Cop_AFac)
        call Fnx_Efe("war3mapImported\\SldDestello.mdl", x, y, 40., 0.8 * Cop_AFac, 20)
        call Son_3D("war3mapImported\\SldExplota2.wav", x, y, 80, "SpellsEAX", Player(p))
    endif
    // Analgésico: con menos de la mitad de vida, cura el 15 % de la vida máxima (por el factor del tier, mínimo 5 %).
    if Tec_Niv[p * 200 + 45] > 0 and ahora >= Sld_PilCd[p] and GetWidgetLife(h) < 0.5 * GetUnitState(h, UNIT_STATE_MAX_LIFE) then
        set Sld_PilCd[p] = ahora + 8.
        set Cop_Fac = Tec_FacAb(p, 'ASqA')
        set v = RMaxBJ(0.05, 0.15 * Cop_Fac) * GetUnitState(h, UNIT_STATE_MAX_LIFE)
        call SetWidgetLife(h, GetWidgetLife(h) + v)
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Items\\AIhe\\AIheTarget.mdl", h, "origin"))
        call Son_3D("war3mapImported\\SldPastillas.wav", GetUnitX(h), GetUnitY(h), 110, "SpellsEAX", Player(p))
    endif
    set Cop_Fac = 1.
    set Cop_AFac = 1.
    set h = null
endfunction
''')

src = src.replace('\n', '\r\n')
assert src.count('v28x') >= 20, src.count('v28x')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v28x listo')
