#!/usr/bin/env python3
"""v29l (01/12/2026), sobre v29k. Leon: "shinigami entra como nuevo pj, luego trabajaremos las habilidades de lob / tus
recomendaciones esta bien aplicalas, solo a la R, aplicaremos un area mas grande a la del video 1500 probemos, asi que
con esa area adaptaremos la escala de efectos" y "en cosecha a cambio de las recargas que sea amplificacion de danio".

Shinigami: celda 8, técnicas 160-166, puentes AKq1-AKq4 (modelo de DevMission v0.96; Grim Reaper y Hell Bound de
Judash137; garras azules de DevMission v0.96; mano de la Gema de almas del juego). Piezas en la lista Ink, tipos 40-44:
- Núcleo: lo que tocan sus técnicas queda marcado 8 s (lista Mrk_*, clase 2). Si un marcado muere suelta un alma (44)
  que vuelve a su Segador más cercano (lo agranda) o a él (le cura un 1 %).
- 40 Guadaña errante (Q): copia del Segador girando, 900 de ida dejando garras azules y vuelta hasta él.
- 41 Cadenas del inframundo (W): puerta en el punto y 5 cadenas (rayo SHCH con Chains.blp) que arrastran; si su
  enemigo muere, la cadena salta al más cercano. Al cerrarse, golpe y aturdimiento.
- 42 Segador (E): flota 6 s, siega y va hacia los enemigos; al final golpe de guadaña (Spell Slam) y mano de almas.
- 43 Infierno encadenado (R), 1500 de área: caen cadenas, se abre la prisión (Hell Bound aplastada, escala r/165),
  arrastra y ata con daño continuo, la mano gigante golpea 3 veces, 2 Segadores en el borde, cierre con golpe final.
  Sin deformación de terreno: Missile y GroundCollision usan GetLocationZ para el juego y un cráter podría cambiar
  esa altura; el hundimiento es el anillo de la prisión en el suelo.
- Pasivas (sólo por disparo, regla de Leon): Marca de la muerte (164: los disparos marcan y las almas buscan antes a
  otro enemigo), Cosecha (165: almas en órbita, hasta 6, que suben el daño; amplificación en Her_Dano, Shi_Amp, porque
  1.27b no tiene recarga parcial) y Mano del alma (166).
- Sonidos estéreo del juego (puertas, nacimiento, muerte, ráfaga, terremoto) no pueden ir en 3D: Shi_Son2D los toca en
  2D sólo donde la cámara local está cerca (decisión local que sólo afecta al audio; el sonido se toma fuera de ella).
Sólo -prueba: registro lat\\v29l-1.txt con las técnicas y las almas.
Uso: v29l.py ENTRADA_V29K.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')
assert 'v29k' in src and 'v29l' not in src and 'Shi_' not in src and 'hShi' not in src
PRUEBA = 'function Reg takes string s returns nothing' in src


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
    a, b = (0xb0, 0x80, 0xff), (0xf4, 0xe8, 0xff)
    n = len(nombre)
    out = []
    for k, ch in enumerate(nombre):
        t = 1 - abs((k - (n - 1) / 2) / ((n - 1) / 2)) if n > 1 else 1
        c = ''.join('%02x' % round(a[j] + (b[j] - a[j]) * t) for j in range(3))
        out.append('|cff%s%s|r' % (c, ch))
    return ''.join(out)


# ---------------------------------------------------------------- globales
cambia('\nendglobals\n', r'''
// v29l: Shinigami (golpes, almas en órbita de la Cosecha, cadenas de la W y de la R).
group Shi_G = null
real array Shi_Amp
integer array Shi_Almas
real array Shi_AlmaT
unit array Shi_AlmaU
effect array Shi_AlmaE
integer Shi_Orb = 0
real Shi_Giro = 0.
real array Shi_ManoCd
boolean array Shi_SlotOn
unit array Shi_CadU
lightning array Shi_CadL
lightning array Shi_RL
endglobals
''')

# ---------------------------------------------------------------- Cosecha: amplificación del daño
cambia('''        set d=d * ( 1. + Her_Filo[p] + RMinBJ(0.4, Her_Mutante[p] * Cua_ActN) )
''', '''        // v29l: Cosecha del Shinigami (almas en órbita), Shi_Amp.
        set d=d * ( 1. + Her_Filo[p] + RMinBJ(0.4, Her_Mutante[p] * Cua_ActN) + Shi_Amp[p] )
''')

# ---------------------------------------------------------------- personaje, técnicas, factor
cambia('''    call Pj_Fijar('hYtx', 7, 0, 'hMfY', 1., 'DT7Y', 'hbiY', "Yetix", 55, 8)
''', '''    call Pj_Fijar('hYtx', 7, 0, 'hMfY', 1., 'DT7Y', 'hbiY', "Yetix", 55, 8)
    // v29l: Shinigami (celda 8, técnicas 160-166).
    call Pj_Fijar('hShi', 8, 0, 'hMfK', 1., 'DT8K', 'hbiK', "Shinigami", 160, 7)
''')
cambia_en('Tec_FacAb', '''        // v27k: hasta 110 (Fénix).
        exitwhen x > 110''', '''        // v29l: Shinigami 160-166.
        if x == 111 then
            set x = 160
        endif
        // v27k: hasta 110 (Fénix).
        exitwhen x > 166''')
cambia_en('Tec_FacAb', ''' or ( x >= 55 and x <= 58 ) then''', ''' or ( x >= 55 and x <= 58 ) or ( x >= 160 and x <= 163 ) then
                // v29l: también Q W E R del Shinigami.''')
cambia_en('Tec_EsTec', '''    return (x >= 40 and x < 78) or (x >= 89 and x < 105)''',
          '''    // v29l: también el Shinigami (160-166).
    return (x >= 40 and x < 78) or (x >= 89 and x < 105) or (x >= 160 and x <= 166)''')
cambia_en('Tec_Aplicar', ''' or x == 61 or x == 62 then''', ''' or x == 61 or x == 62 or x == 164 or x == 165 or x == 166 then
            // v29l: también las pasivas del Shinigami (164-166).''')
cambia_en('Hab_Mostrar', '''        exitwhen i > 110''', '''        // v29l: hasta 166 (Shinigami).
        exitwhen i > 166''')

TEC = [(160, 'AKq1', 2900., 'Q', 1, 'Guadaña errante', 'Técnica.', 'DK60'),
       (161, 'AKq2', 2000., 'W', 0, 'Cadenas del inframundo', 'Técnica.', 'DK61'),
       (162, 'AKq3', 2100., 'E', 0, 'Segador', 'Técnica.', 'DK62'),
       (163, 'AKq4', 5800., 'R', 0, 'Infierno encadenado', 'Técnica.', 'DK63'),
       (164, 'AKqM', 2900., '', 1, 'Marca de la muerte', 'Pasiva: tus disparos marcan;|nsus almas buscan enemigos.', 'DK64'),
       (165, 'AKqC', 2900., '', 0, 'Cosecha', 'Pasiva: las almas orbitan y|nsuben tu daño.', 'DK65'),
       (166, 'AKqA', 2900., '', 0, 'Mano del alma', 'Pasiva: a veces una mano|naplasta al blanco.', 'DK66')]
filas = ['    // v29l: técnicas del Shinigami (T6 = base; los puentes de las pasivas sólo identifican el factor).\n']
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
cambia('''    set Cua_Tex[62] = 'DY62'
''', '''    set Cua_Tex[62] = 'DY62'
''' + ''.join(filas))

# ---------------------------------------------------------------- cuerpo, botones, impactos
cambia('''    if Hero_Choice[p] == 7 then
        set id='hYtx'
    endif
''', '''    if Hero_Choice[p] == 7 then
        set id='hYtx'
    endif
    // v29l: celda 8 Shinigami.
    if Hero_Choice[p] == 8 then
        set id='hShi'
    endif
''')
cambia_en('Don_Botones', '''    elseif id == 'hYtx' then
''', '''    elseif id == 'hShi' then
        // v29l: Shinigami (Q Guadaña errante, W Cadenas del inframundo, E Segador, R Infierno encadenado).
        call UnitAddAbility(Game_Ctrl[p], 'AKq1')
        call UnitAddAbility(Game_Ctrl[p], 'AKq2')
        call UnitAddAbility(Game_Ctrl[p], 'AKq3')
        call UnitAddAbility(Game_Ctrl[p], 'AKq4')
    elseif id == 'hYtx' then
''')
cambia('''        call s__UnitHitShape_register('hYtx' , 1.6 , 48.) // v29e: Yetix, como Ivan
''', '''        call s__UnitHitShape_register('hYtx' , 1.6 , 48.) // v29e: Yetix, como Ivan
        call s__UnitHitShape_register('hShi' , 1.6 , 48.) // v29l: Shinigami, como Ivan
''')
cambia(''' or GetUnitTypeId(Game_Hero[Prc_P]) == 'hYtx' ) then''',
       ''' or GetUnitTypeId(Game_Hero[Prc_P]) == 'hYtx' or GetUnitTypeId(Game_Hero[Prc_P]) == 'hShi' ) then''')
cambia('''    call RegisterSpellEffectEvent('AYq4', function Ytx_BotR)
''', '''    call RegisterSpellEffectEvent('AYq4', function Ytx_BotR)
    // v29l: Shinigami.
    call RegisterSpellEffectEvent('AKq1', function Shi_BotQ)
    call RegisterSpellEffectEvent('AKq2', function Shi_BotW)
    call RegisterSpellEffectEvent('AKq3', function Shi_BotE)
    call RegisterSpellEffectEvent('AKq4', function Shi_BotR)
''')
cambia(r'''    call Preload("war3mapImported\\RetratoYetix.mdx")
''', r'''    call Preload("war3mapImported\\RetratoYetix.mdx")
    // v29l: Shinigami.
    call Preload("war3mapImported\\ShiShinigami.mdx")
    call Preload("war3mapImported\\ShiSegador.mdx")
    call Preload("war3mapImported\\ShiGarra.mdx")
    call Preload("war3mapImported\\ShiPrision.mdx")
    call Preload("war3mapImported\\RetratoShinigami.mdx")
    call Preload("Abilities\\Spells\\Items\\AIso\\AIsoTarget.mdx")
    call Preload("Abilities\\Spells\\Undead\\Possession\\PossessionMissile.mdx")
''')
cambia_en('Pj_Cambiar', '''k < 0 or k > 7 or (k == 0 and n != "0") then''', '''k < 0 or k > 8 or (k == 0 and n != "0") then''')
cambia_en('Pj_Cambiar', '''6 Lob, 7 Yetix"''', '''6 Lob, 7 Yetix, 8 Shinigami"''')

# ---------------------------------------------------------------- selección: icono, retrato, voces
cambia('''    set Hero_Icon[7] = 'DT7Y'
''', '''    set Hero_Icon[7] = 'DT7Y'
    // v29l: celda 8 Shinigami.
    set Hero_Icon[8] = 'DT8K'
''')
cambia('''    call Ret_Crear(7, 'dpy7')
''', '''    call Ret_Crear(7, 'dpy7')
    // v29l: Shinigami (su Stand, cámara a la cabeza; retrato_v29l.cjs).
    call Ret_Crear(8, 'dpk8')
''')
cambia_en('Hero_Idle', '''    call SetUnitAnimationByIndex(Hero_Ret[7], 0)
''', '''    call SetUnitAnimationByIndex(Hero_Ret[7], 0)
    call SetUnitAnimationByIndex(Hero_Ret[8], 0)
''')
cambia_en('Hero_StopVoices', '''        exitwhen i > 23''', '''        exitwhen i > 26''')
cambia(r'''    call Hero_NewVoice(23, "war3mapImported\\YetixGemi.mp3", 511)
''', r'''    call Hero_NewVoice(23, "war3mapImported\\YetixGemi.mp3", 511)
    // v29l: Shinigami, voces de la Banshee del juego (duración medida).
    call Hero_NewVoice(24, "Units\\Undead\\Banshee\\BansheeWhat1.wav", 2516)
    call Hero_NewVoice(25, "Units\\Undead\\Banshee\\BansheeYes2.wav", 2135)
    call Hero_NewVoice(26, "Units\\Undead\\Banshee\\BansheeYesAttack1.wav", 1986)
''')

# ---------------------------------------------------------------- panel de habilidades
CL = '|cff808080'
JF = '|cffc080ffEn jefes, arrastre y aturdir: la mitad.|r'
TEXTOS = {
    160: ('Guadaña errante (|cffffcc00Q|r)', ['Una copia del Segador gira en línea',
                                             'hasta 900 dejando garras azules y vuelve',
                                             'a ti: 450 a 200 a la ida y a la vuelta.',
                                             'Cada alma que recoge la agranda un 15 %', '(hasta el doble).', '', '',
                                             CL + 'Recarga 13,16 s, sin maná.|r']),
    161: ('Cadenas del inframundo (|cffffcc00W|r)', ['Abre una puerta en el punto y 5 cadenas',
                                                    'atrapan a los enemigos a 700 y los',
                                                    'arrastran (80 cada 0,3 s). Si uno muere,',
                                                    'su cadena salta al más cercano. Al',
                                                    'cerrarse: 600 a 300 y aturde 1 s.', '', JF,
                                                    CL + 'Recarga 19,74 s, sin maná.|r']),
    162: ('Segador (|cffffcc00E|r)', ['Un Segador flota 6 s en el punto, va',
                                     'hacia los enemigos y siega cada 0,6 s:',
                                     '220 a 350. Cada alma que absorbe lo',
                                     'agranda un 15 % (hasta el doble). Al',
                                     'final, guadaña y mano: 880 a 450.', '', JF,
                                     CL + 'Recarga 19,74 s, sin maná.|r']),
    163: ('Infierno encadenado (|cffffcc00R|r)', ['Caen cadenas y se abre una prisión de',
                                                 '1500: arrastra al centro y ata (90 cada',
                                                 '0,3 s durante 6 s). Una mano gigante',
                                                 'golpea 3 veces (1000 a 750) y 2',
                                                 'Segadores vigilan el borde. Al cerrar,',
                                                 '600 a todo el círculo.', JF,
                                                 CL + 'Recarga 36,45 s, sin maná.|r']),
    164: ('Marca de la muerte (pasiva)', ['Tus disparos marcan al blanco 8 s',
                                         '(las técnicas marcan siempre). Las',
                                         'almas de los marcados buscan antes a',
                                         'otro enemigo a 600 y le hacen 250.', '',
                                         'Cada alma que te llega te cura un 1 %',
                                         'de tu vida máxima.', '']),
    165: ('Cosecha (pasiva)', ['Las almas que te llegan orbitan a tu',
                              'alrededor (hasta 6) y cada una sube tu',
                              'daño un 2,5 % (7 % en T7).', '',
                              'Sin almas nuevas en 12 s se van una a', 'una.', '', '']),
    166: ('Mano del alma (pasiva)', ['Al acertar con el arma, a veces una mano',
                                    'de almas aplasta al blanco: 400 a 150 y',
                                    'aturde 1,2 s.', '', '', '', '', CL + 'Como mucho una cada 3 s.|r']),
}
datos = ['    // v29l: Shinigami (celda 8).\n    set Hab_N[8] = 7\n']
for k, x in enumerate(range(160, 167)):
    datos.append('    set Hab_Orden[%d] = %d\n' % (64 + k, x))
for x, (nom, lineas) in TEXTOS.items():
    limpio = lambda l: re.sub(r'\|c[0-9a-f]{8}|\|r', '', l)
    assert len(lineas) == 8 and all(len(limpio(l)) <= 42 for l in lineas), (x, [l for l in lineas if len(limpio(l)) > 42])
    datos.append('    set Hab_Nom[%d] = "%s"\n' % (x, nom))
    for l, s in enumerate(lineas):
        datos.append('    set Hab_L[%d] = "%s"\n' % (x * 8 + l, s))
datos.append('    set Hab_NomTxt[8] = "%s"\n    set Hab_NomW[8] = %.1f\n' % (grad('Shinigami'), len('Shinigami') * 0.03 * 580))
cambia_en('Hab_Datos', '''    set Hab_NomW[7] = 87.0
''', '''    set Hab_NomW[7] = 87.0
''' + ''.join(datos))
iconos = ['    // v29l: Shinigami.\n']
for k, x in enumerate(range(160, 167)):
    iconos.append("    set Hab_Ico[%d] = Title_Pic('uidb', %.1f, 528, 38, 38, 402, 'DK%d')\n"
                  "    call SetUnitScale(Hab_Ico[%d], 0, 0, 0)\n" % (x, 1487 + 42 * (k - 3), x - 100, x))
cambia_en('Hab_Build', '''    call SetUnitScale(Hab_Ico[62], 0, 0, 0)
''', '''    call SetUnitScale(Hab_Ico[62], 0, 0, 0)
''' + ''.join(iconos))

# ---------------------------------------------------------------- pasivas por disparo
cambia_en('Prc_Golpe', '''    if t == 'hYtx' then
''', '''    // v29l: Shinigami (Marca de la muerte, Mano del alma; la Cosecha va por las almas).
    if t == 'hShi' then
        if Prc_T != null and UnitAlive(h) then
            call Shi_Pasivas(p, Prc_T)
        endif
        set h = null
        return
    endif
    if t == 'hYtx' then
''')

# ---------------------------------------------------------------- muertes, reloj de Ink
cambia('''            call Ytx_Muerte(k, GetTriggerUnit())
''', '''            call Ytx_Muerte(k, GetTriggerUnit())
            // v29l: almas de los marcados por el Shinigami.
            call Shi_Muerte(k, GetTriggerUnit())
''')
cambia_en('Ink_Tick', '''        elseif t >= 30 and t <= 39 then''', '''        elseif t >= 40 and t <= 44 then
            // v29l: piezas del Shinigami.
            set fin = Shi_Paso(i)
        elseif t >= 30 and t <= 39 then''')
cambia_en('Ink_Tick', '''    call Frz_Tick()
''', '''    call Frz_Tick()
    // v29l: almas en órbita (Cosecha).
    if Shi_Orb > 0 then
        call Shi_AlmaTick()
    endif
''')
cambia_en('Ink_Tick', ''' and Ilr_N == 0 and Frz_N == 0 then''', ''' and Ilr_N == 0 and Frz_N == 0 and Shi_Orb == 0 then''')
cambia_en('Ink_Arrancar', '''    if not Ink_On and ( Ink_N > 0 or Frz_N > 0 ) then''',
          '''    // v29l: también con almas en órbita.
    if not Ink_On and ( Ink_N > 0 or Frz_N > 0 or Shi_Orb > 0 ) then''')

ANOTAR = '    call Reg("shi " + s)\n' if PRUEBA else ''
PUERTA = r'Sound\\Interface\\BattleNetDoorsStereo2.wav'
NACE = r'Sound\\Interface\\BattlenetBirth1.wav'
MUERE = r'Sound\\Interface\\BattlenetDeath1.wav'
RAFAGA = r'Sound\\Interface\\BattleNetWooshStereo1.wav'
TIERRA = r'Sound\\Interface\\GlueScreenEarthQuake1.wav'
GEMA = r'Abilities\\Spells\\Items\\AIso\\SoulGem.wav'
ALMA = r'Abilities\\Spells\\Undead\\Possession\\PossessionMissile.mdl'
CODIGO = r'''// ======================================================================== v29l: Shinigami
// Registro de la -prueba (vacío en la normal).
function Shi_Anotar takes string s returns nothing
''' + ANOTAR + r'''endfunction

// Sonidos estéreo del juego: en 2D, sólo donde la cámara local está a menos de 3500 (el sonido se toma fuera de la
// rama local; dentro sólo se toca, que no cambia el estado de la partida).
function Shi_Son2D takes string f, real x, real y, integer vol returns nothing
    local sound s = SonP_Toma(f, 18, false, "DefaultEAXON", 4)
    local real dx
    local real dy
    local real d
    if s == null then
        return
    endif
    set dx = GetCameraTargetPositionX() - x
    set dy = GetCameraTargetPositionY() - y
    set d = SquareRoot(dx * dx + dy * dy)
    if d < 3500. then
        call StopSound(s, false, false)
        call SetSoundVolume(s, R2I(I2R(vol) * RMinBJ(1., 1.4 - d / 2500.)))
        call StartSound(s)
    endif
    set s = null
endfunction

// Marca de 8 s (lista Mrk_*, clase 2, sin espera entre marcas). Devuelve cuántas lleva.
function Shi_Marcar takes integer p, unit u returns integer
    local real ahora = TimerGetElapsed(s__RapidPair_clock)
    local integer i = 0
    local integer libre = -1
    loop
        exitwhen i >= Mrk_Cnt
        if Mrk_U[i] == u and Mrk_P[i] == p and Mrk_C[i] == 2 then
            if ahora - Mrk_T[i] > 8. then
                set Mrk_N[i] = 0
            endif
            set Mrk_N[i] = Mrk_N[i] + 1
            set Mrk_T[i] = ahora
            return Mrk_N[i]
        endif
        if libre < 0 and ( GetUnitTypeId(Mrk_U[i]) == 0 or GetWidgetLife(Mrk_U[i]) <= 0.405 or ahora - Mrk_T[i] > 8. ) then
            set libre = i
        endif
        set i = i + 1
    endloop
    if libre < 0 then
        if Mrk_Cnt >= 128 then
            return 0
        endif
        set libre = Mrk_Cnt
        set Mrk_Cnt = Mrk_Cnt + 1
    endif
    set Mrk_U[libre] = u
    set Mrk_P[libre] = p
    set Mrk_C[libre] = 2
    set Mrk_N[libre] = 1
    set Mrk_T[libre] = ahora
    return 1
endfunction

// Golpe en círculo que marca: r y daño por el factor de área y de daño; atu > 0 aturde (la mitad en jefes). Con g,
// cada enemigo sólo una vez. Las muertes que provoca pueden crear almas (Shi_Muerte), que no usan Shi_G.
function Shi_Golpe takes integer p, real fac, real afac, real x, real y, real r, real d, real atu, group g returns integer
    local unit u
    local integer n = 0
    if Shi_G == null then
        set Shi_G = CreateGroup()
    endif
    call GroupClear(Shi_G)
    call Ink_Tocan(p, x, y, r * afac)
    loop
        set u = FirstOfGroup(Ink_Grupo)
        exitwhen u == null
        call GroupRemoveUnit(Ink_Grupo, u)
        if g == null or not IsUnitInGroup(u, g) then
            call GroupAddUnit(Shi_G, u)
            if g != null then
                call GroupAddUnit(g, u)
            endif
        endif
    endloop
    loop
        set u = FirstOfGroup(Shi_G)
        exitwhen u == null
        call GroupRemoveUnit(Shi_G, u)
        set n = n + 1
        call Shi_Marcar(p, u)
        call Ink_Dano(p, u, d * fac)
        if atu > 0. and GetWidgetLife(u) > 0.405 then
            if u == DevJefe or u == DevJefeB then
                call Cop_Aturdir(u, atu * 0.5)
            else
                call Cop_Aturdir(u, atu)
            endif
            call Cop_Arrancar()
        endif
    endloop
    return n
endfunction

function Shi_Garra takes real x, real y, real s returns nothing
    call Ink_Pieza('hKk2', x, y, 0., GetRandomReal(0., 360.), s, 1., 255, 255, 255, 12)
    call SetUnitAnimationByIndex(Ink_Ult, 0)
endfunction

function Shi_Mano takes real x, real y, real s, real ts returns nothing
    call Ink_Pieza('hKk4', x, y, 0., 270., s, ts, 255, 255, 255, R2I(16. * 2.2 / ts) + 2)
    call SetUnitAnimationByIndex(Ink_Ult, 0)
endfunction

// ---------------------------------------------------------------- Cosecha (almas en órbita)
function Shi_AmpCalc takes integer p returns nothing
    set Shi_Amp[p] = I2R(Shi_Almas[p]) * (0.025 + 0.0075 * I2R(IMinBJ(7, IMaxBJ(1, Tec_Niv[p * 200 + 165])) - 1))
endfunction

function Shi_AlmaQuitar takes integer p returns nothing
    local integer j = Shi_Almas[p] - 1
    if j < 0 then
        return
    endif
    call DestroyEffect(Shi_AlmaE[p * 6 + j])
    call Fnx_Soltar(Shi_AlmaU[p * 6 + j], 5)
    set Shi_AlmaE[p * 6 + j] = null
    set Shi_AlmaU[p * 6 + j] = null
    set Shi_Almas[p] = j
    set Shi_Orb = Shi_Orb - 1
    call Shi_AmpCalc(p)
endfunction

function Shi_Cosecha takes integer p returns nothing
    local integer j = Shi_Almas[p]
    local unit h = Game_Hero[p]
    set Shi_AlmaT[p] = TimerGetElapsed(s__RapidPair_clock) + 12.
    if j >= 6 or h == null then
        set h = null
        return
    endif
    set Shi_AlmaU[p * 6 + j] = Fnx_Dumi(GetUnitX(h), GetUnitY(h), 100., 0.8)
    set Shi_AlmaE[p * 6 + j] = AddSpecialEffectTarget("''' + ALMA + r'''", Shi_AlmaU[p * 6 + j], "origin")
    set Shi_Almas[p] = j + 1
    set Shi_Orb = Shi_Orb + 1
    call Shi_AmpCalc(p)
    call Shi_Anotar("cosecha " + I2S(Shi_Almas[p]) + " amp " + R2S(Shi_Amp[p]))
    set h = null
endfunction

function Shi_AlmaTick takes nothing returns nothing
    local real ahora = TimerGetElapsed(s__RapidPair_clock)
    local integer p = 0
    local integer j
    local integer n
    local unit h
    local real a
    set Shi_Giro = Shi_Giro + 0.07
    loop
        exitwhen p > 7
        set n = Shi_Almas[p]
        if n > 0 then
            set h = Game_Hero[p]
            if h == null or not UnitAlive(h) or GetUnitTypeId(h) != 'hShi' then
                loop
                    exitwhen Shi_Almas[p] == 0
                    call Shi_AlmaQuitar(p)
                endloop
            else
                if ahora >= Shi_AlmaT[p] then
                    call Shi_AlmaQuitar(p)
                    set Shi_AlmaT[p] = ahora + 1.5
                endif
                set n = Shi_Almas[p]
                set j = 0
                loop
                    exitwhen j >= n
                    set a = Shi_Giro + 6.2832 * I2R(j) / I2R(n)
                    call SetUnitX(Shi_AlmaU[p * 6 + j], GetUnitX(h) + 110. * Cos(a))
                    call SetUnitY(Shi_AlmaU[p * 6 + j], GetUnitY(h) + 110. * Sin(a))
                    set j = j + 1
                endloop
            endif
        endif
        set p = p + 1
    endloop
    set h = null
endfunction

// ---------------------------------------------------------------- almas
// Copia viva (Guadaña o Segador) del jugador más cercana a (x, y) dentro de 1200, o -1.
function Shi_Destino takes integer p, real x, real y returns integer
    local integer j = 0
    local integer m = -1
    local real bd = 1200. * 1200.
    local real d
    loop
        exitwhen j >= Ink_N
        if Ink_P[j] == p and ( Ink_T[j] == 40 or ( Ink_T[j] == 42 and Ink_Fase[j] == 0 ) ) then
            set d = (Ink_X[j] - x) * (Ink_X[j] - x) + (Ink_Y[j] - y) * (Ink_Y[j] - y)
            if d < bd then
                set bd = d
                set m = j
            endif
        endif
        set j = j + 1
    endloop
    return m
endfunction

// Llega un alma: a una copia (j >= 0) la agranda un 15 % (hasta el doble); al Shinigami le cura un 1 % y, con la
// Cosecha, se queda en órbita.
function Shi_Llega takes integer p, integer j returns nothing
    local real b = 1.
    if j >= 0 then
        set Ink_S[j] = RMinBJ(2., Ink_S[j] + 0.15)
        if Ink_T[j] == 40 then
            set b = 0.8
        endif
        call SetUnitScale(Ink_U[j], b * Ink_AFac[j] * Ink_S[j], b * Ink_AFac[j] * Ink_S[j], b * Ink_AFac[j] * Ink_S[j])
        return
    endif
    call Ytx_Curar(p, 0.01)
    if Tec_Niv[p * 200 + 165] > 0 then
        call Shi_Cosecha(p)
    endif
endfunction

function Shi_Alma takes integer p, real x, real y returns nothing
    local real f0 = Cop_Fac
    local real a0 = Cop_AFac
    local integer i
    if Ink_N >= 100 then
        call Shi_Llega(p, -1)
        return
    endif
    set Cop_Fac = Tec_FacAb(p, 'AKqM')
    set i = Ink_Nueva(44, p, x, y)
    set Cop_Fac = f0
    set Cop_AFac = a0
    if i < 0 then
        call Shi_Llega(p, -1)
        return
    endif
    set Ink_U[i] = Fnx_Dumi(x, y, 40., 1.)
    set Ink_E[i] = AddSpecialEffectTarget("''' + ALMA + r'''", Ink_U[i], "origin")
    // Ink_Arrancar va después de Ink_Tick: lo llaman Oro_Muerte y los botones.
endfunction

// Un marcado (por cualquier jugador) muere: suelta un alma para quien lo marcó.
function Shi_Muerte takes integer k, unit d returns nothing
    local real ahora = TimerGetElapsed(s__RapidPair_clock)
    local integer i = 0
    loop
        exitwhen i >= Mrk_Cnt
        if Mrk_U[i] == d and Mrk_C[i] == 2 and ahora - Mrk_T[i] <= 8. then
            set Mrk_U[i] = null
            call Shi_Alma(Mrk_P[i], GetUnitX(d), GetUnitY(d))
        endif
        set i = i + 1
    endloop
endfunction

// 44: sube, con la Marca busca antes a un enemigo a 600 (250) y luego vuelve a una copia o al Shinigami.
function Shi_PasoAlma takes integer i returns boolean
    local integer p = Ink_P[i]
    local integer k = Ink_K[i]
    local integer j = -1
    local unit u = null
    local real tx
    local real ty
    local real dx
    local real dy
    local real d
    if k > 260 or Game_Hero[p] == null then
        return true
    endif
    if Ink_Fase[i] == 0 then
        call SetUnitFlyHeight(Ink_U[i], 40. + 8. * I2R(k), 0.)
        if k < 8 then
            return false
        endif
        set Ink_Fase[i] = 2
        if Tec_Niv[p * 200 + 164] > 0 then
            call GroupClear(Fnx_GX)
            set u = Fnx_Cerca(p, Ink_X[i], Ink_Y[i], 600.)
            if u != null then
                set Ink_G[i] = CreateGroup()
                call GroupAddUnit(Ink_G[i], u)
                set Ink_Fase[i] = 1
                set Ink_D[i] = I2R(k)
            endif
        endif
        set u = null
        return false
    endif
    if Ink_Fase[i] == 1 then
        set u = FirstOfGroup(Ink_G[i])
        if u == null or not UnitAlive(u) or I2R(k) - Ink_D[i] > 60. then
            set Ink_Fase[i] = 2
            set u = null
            return false
        endif
        set tx = GetUnitX(u)
        set ty = GetUnitY(u)
    else
        set j = Shi_Destino(p, Ink_X[i], Ink_Y[i])
        if j >= 0 then
            set tx = Ink_X[j]
            set ty = Ink_Y[j]
        else
            set tx = GetUnitX(Game_Hero[p])
            set ty = GetUnitY(Game_Hero[p])
        endif
    endif
    set dx = tx - Ink_X[i]
    set dy = ty - Ink_Y[i]
    set d = SquareRoot(dx * dx + dy * dy)
    if d > 45. then
        set Ink_X[i] = Ink_X[i] + 45. * dx / d
        set Ink_Y[i] = Ink_Y[i] + 45. * dy / d
        call SetUnitX(Ink_U[i], Ink_X[i])
        call SetUnitY(Ink_U[i], Ink_Y[i])
        call SetUnitFacing(Ink_U[i], Atan2(dy, dx) * bj_RADTODEG)
        set u = null
        return false
    endif
    if Ink_Fase[i] == 1 then
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\DeathCoil\\DeathCoilSpecialArt.mdl", u, "origin"))
        call Shi_Marcar(p, u)
        set Ink_Fase[i] = 2
        call Ink_Dano(p, u, 250. * Ink_Fac[i])
        set u = null
        return false
    endif
    call Shi_Llega(p, j)
    return true
endfunction

// ---------------------------------------------------------------- 40: Guadaña errante (Q)
function Shi_PasoGuadana takes integer i returns boolean
    local integer p = Ink_P[i]
    local integer k = Ink_K[i]
    local real s = Ink_S[i]
    local unit h = Game_Hero[p]
    local real tx
    local real ty
    local real dx
    local real dy
    local real d
    if ModuloInteger(k, 13) == 0 then
        call SetUnitAnimationByIndex(Ink_U[i], 6)
    endif
    if Ink_Fase[i] == 0 then
        set Ink_X[i] = Ink_X[i] + 30. * Cos(Ink_A[i])
        set Ink_Y[i] = Ink_Y[i] + 30. * Sin(Ink_A[i])
        if not Cop_Dentro(Ink_X[i], Ink_Y[i]) or 30. * I2R(k) >= Ink_D[i] then
            set Ink_Fase[i] = 1
            call GroupClear(Ink_G[i])
        endif
    else
        if h != null and UnitAlive(h) then
            set Ink_X2[i] = GetUnitX(h)
            set Ink_Y2[i] = GetUnitY(h)
        endif
        set dx = Ink_X2[i] - Ink_X[i]
        set dy = Ink_Y2[i] - Ink_Y[i]
        set d = SquareRoot(dx * dx + dy * dy)
        if d <= 60. or k > 150 then
            set h = null
            return true
        endif
        set Ink_X[i] = Ink_X[i] + RMinBJ(36., d) * dx / d
        set Ink_Y[i] = Ink_Y[i] + RMinBJ(36., d) * dy / d
    endif
    call SetUnitX(Ink_U[i], Ink_X[i])
    call SetUnitY(Ink_U[i], Ink_Y[i])
    if ModuloInteger(k, 4) == 0 then
        call Shi_Garra(Ink_X[i], Ink_Y[i], 0.8 * Ink_AFac[i] * s)
    endif
    call Shi_Golpe(p, Ink_Fac[i] * s, Ink_AFac[i] * s, Ink_X[i], Ink_Y[i], 200., 450., 0., Ink_G[i])
    set h = null
    return false
endfunction

// ---------------------------------------------------------------- 41: Cadenas del inframundo (W)
function Shi_Slot takes nothing returns integer
    local integer s = 0
    loop
        exitwhen s >= 16
        if not Shi_SlotOn[s] then
            set Shi_SlotOn[s] = true
            return s
        endif
        set s = s + 1
    endloop
    return -1
endfunction

function Shi_CadGrupo takes integer s returns nothing
    local integer j = 0
    call GroupClear(Fnx_GX)
    loop
        exitwhen j >= 5
        if Shi_CadU[s * 5 + j] != null then
            call GroupAddUnit(Fnx_GX, Shi_CadU[s * 5 + j])
        endif
        set j = j + 1
    endloop
endfunction

function Shi_PasoCadenas takes integer i returns boolean
    local integer s = R2I(Ink_D[i])
    local integer p = Ink_P[i]
    local integer k = Ink_K[i]
    local integer j = 0
    local real x = Ink_X[i]
    local real y = Ink_Y[i]
    local real z = Cop_Z(x, y)
    local unit u
    local real ux
    local real uy
    local real dx
    local real dy
    local real d
    local real paso
    if k == 37 then
        call SetUnitAnimationByIndex(Ink_U[i], 1)
    endif
    if k >= 60 then
        loop
            exitwhen j >= 5
            if Shi_CadL[s * 5 + j] != null then
                call DestroyLightning(Shi_CadL[s * 5 + j])
                set Shi_CadL[s * 5 + j] = null
            endif
            set Shi_CadU[s * 5 + j] = null
            set j = j + 1
        endloop
        set Shi_SlotOn[s] = false
        call SetUnitAnimationByIndex(Ink_U[i], 2)
        call Shi_Golpe(p, Ink_Fac[i], Ink_AFac[i], x, y, 300., 600., 1., null)
        call Fnx_Efe("Abilities\\Spells\\Undead\\AnimateDead\\AnimateDeadTarget.mdl", x, y, 0., Ink_AFac[i], 20)
        call Shi_Son2D("''' + PUERTA + r'''", x, y, 90)
        return true
    endif
    loop
        exitwhen j >= 5
        set u = Shi_CadU[s * 5 + j]
        if u != null and ( GetUnitTypeId(u) == 0 or not UnitAlive(u) ) then
            // Su enemigo murió: la cadena salta al más cercano a 600 de donde estaba.
            set ux = x
            set uy = y
            if GetUnitTypeId(u) != 0 then
                set ux = GetUnitX(u)
                set uy = GetUnitY(u)
            endif
            set Shi_CadU[s * 5 + j] = null
            call Shi_CadGrupo(s)
            set u = Fnx_Cerca(p, ux, uy, 600.)
            set Shi_CadU[s * 5 + j] = u
        elseif u == null and ModuloInteger(k, 10) == 0 then
            call Shi_CadGrupo(s)
            set u = Fnx_Cerca(p, x, y, 700. * Ink_AFac[i])
            set Shi_CadU[s * 5 + j] = u
        endif
        if u != null then
            set ux = GetUnitX(u)
            set uy = GetUnitY(u)
            set dx = x - ux
            set dy = y - uy
            set d = SquareRoot(dx * dx + dy * dy)
            set paso = 14.
            if u == DevJefe or u == DevJefeB then
                set paso = 7.
            endif
            if d > 90. and not IsUnitType(u, UNIT_TYPE_STRUCTURE) then
                set ux = ux + dx / d * RMinBJ(paso, d - 90.)
                set uy = uy + dy / d * RMinBJ(paso, d - 90.)
                if IsUnitType(u, UNIT_TYPE_FLYING) or IsTerrainWalkable(ux, uy) then
                    call SetUnitX(u, ux)
                    call SetUnitY(u, uy)
                else
                    set ux = GetUnitX(u)
                    set uy = GetUnitY(u)
                endif
            endif
            if Shi_CadL[s * 5 + j] == null then
                set Shi_CadL[s * 5 + j] = AddLightningEx("SHCH", true, x, y, z + 60., ux, uy, Cop_Z(ux, uy) + 50.)
            else
                call MoveLightningEx(Shi_CadL[s * 5 + j], true, x, y, z + 60., ux, uy, Cop_Z(ux, uy) + 50.)
            endif
            if ModuloInteger(k, 10) == 5 then
                call Shi_Marcar(p, u)
                call Ink_Dano(p, u, 80. * Ink_Fac[i])
            endif
        elseif Shi_CadL[s * 5 + j] != null then
            call DestroyLightning(Shi_CadL[s * 5 + j])
            set Shi_CadL[s * 5 + j] = null
        endif
        set j = j + 1
    endloop
    set u = null
    return false
endfunction

// ---------------------------------------------------------------- 42: Segador (E y los de la R)
function Shi_Segador takes integer p, real x, real y, real f returns integer
    local integer i = Ink_Nueva(42, p, x, y)
    if i < 0 then
        return -1
    endif
    set Ink_U[i] = Ink_Pieza('hKk1', x, y, 60., f, Ink_AFac[i], 1., 255, 255, 255, 0)
    call SetUnitVertexColor(Ink_U[i], 255, 255, 255, 230)
    call SetUnitAnimationByIndex(Ink_U[i], 0)
    call Fnx_Efe("Abilities\\Spells\\Undead\\DarkRitual\\DarkRitualTarget.mdl", x, y, 0., Ink_AFac[i], 20)
    call Shi_Son2D("''' + NACE + r'''", x, y, 90)
    return i
endfunction

function Shi_PasoSegador takes integer i returns boolean
    local integer p = Ink_P[i]
    local integer k = Ink_K[i]
    local real s = Ink_S[i]
    local unit u
    local real dx
    local real dy
    local real d
    if Ink_Fase[i] == 0 then
        if k >= 200 then
            set Ink_Fase[i] = 1
            set Ink_D[i] = I2R(k)
            call SetUnitAnimationByIndex(Ink_U[i], 5)
            return false
        endif
        if ModuloInteger(k, 20) == 10 then
            call SetUnitAnimationByIndex(Ink_U[i], 2 + ModuloInteger(k / 20, 2))
            call Shi_Golpe(p, Ink_Fac[i] * s, Ink_AFac[i] * s, Ink_X[i], Ink_Y[i], 350., 220., 0., null)
            call Shi_Garra(Ink_X[i], Ink_Y[i], 1.2 * Ink_AFac[i] * s)
        endif
        if ModuloInteger(k, 10) == 1 then
            call GroupClear(Fnx_GX)
            set u = Fnx_Cerca(p, Ink_X[i], Ink_Y[i], 900. * Ink_AFac[i])
            if u != null then
                set Ink_X2[i] = GetUnitX(u)
                set Ink_Y2[i] = GetUnitY(u)
            else
                set Ink_X2[i] = Ink_X[i]
                set Ink_Y2[i] = Ink_Y[i]
            endif
            set u = null
        endif
        set dx = Ink_X2[i] - Ink_X[i]
        set dy = Ink_Y2[i] - Ink_Y[i]
        set d = SquareRoot(dx * dx + dy * dy)
        if d > 150. and Cop_Dentro(Ink_X[i] + 7. * dx / d, Ink_Y[i] + 7. * dy / d) then
            set Ink_X[i] = Ink_X[i] + 7. * dx / d
            set Ink_Y[i] = Ink_Y[i] + 7. * dy / d
            call SetUnitX(Ink_U[i], Ink_X[i])
            call SetUnitY(Ink_U[i], Ink_Y[i])
            call SetUnitFacing(Ink_U[i], Atan2(dy, dx) * bj_RADTODEG)
        endif
        return false
    endif
    // Golpe de guadaña (Spell Slam) y mano de almas; luego Death.
    set k = k - R2I(Ink_D[i])
    if k == 18 then
        call Shi_Golpe(p, Ink_Fac[i] * s, Ink_AFac[i] * s, Ink_X[i], Ink_Y[i], 450., 880., 1., null)
        call Shi_Mano(Ink_X[i], Ink_Y[i], 0.6 * Ink_AFac[i] * s, 2.5)
        call Shi_Son2D("''' + MUERE + r'''", Ink_X[i], Ink_Y[i], 90)
        call Ytx_Temblor(Ink_X[i], Ink_Y[i], 1200., 4., 0.4)
    endif
    if k == 37 then
        call SetUnitAnimationByIndex(Ink_U[i], 7)
    endif
    return k >= 40
endfunction

// ---------------------------------------------------------------- 43: Infierno encadenado (R), 1500 de área
function Shi_PasoInfierno takes integer i returns boolean
    local integer p = Ink_P[i]
    local integer k = Ink_K[i]
    local integer s = R2I(Ink_D[i])
    local real x = Ink_X[i]
    local real y = Ink_Y[i]
    local real r = 1500. * Ink_AFac[i]
    local integer j
    local real a
    local real jx
    local real jy
    local real jz
    // 1. Caen 12 cadenas del cielo en dos anillos (0,35 r y 0,75 r).
    if s >= 0 and k <= 30 then
        set j = 0
        loop
            exitwhen j >= 12
            set a = 0.5236 * I2R(j) + Ink_A[i]
            set jx = x + r * (0.35 + 0.4 * I2R(ModuloInteger(j, 2))) * Cos(a)
            set jy = y + r * (0.35 + 0.4 * I2R(ModuloInteger(j, 2))) * Sin(a)
            set jz = Cop_Z(jx, jy)
            if Shi_RL[s * 12 + j] == null then
            elseif k < 30 then
                call MoveLightningEx(Shi_RL[s * 12 + j], true, jx, jy, jz + 1400., jx, jy, jz + 1400. * (1. - RMinBJ(1., I2R(k) / 10.)))
            else
                call DestroyLightning(Shi_RL[s * 12 + j])
                set Shi_RL[s * 12 + j] = null
            endif
            if k == 10 then
                call Fnx_Efe("Abilities\\Spells\\Undead\\AnimateDead\\AnimateDeadTarget.mdl", jx, jy, 0., 1.2, 20)
            endif
            set j = j + 1
        endloop
        if k == 30 then
            set Shi_SlotOn[s] = false
            set Ink_D[i] = -1.
        endif
    endif
    // 2. Se abre la prisión (Hell Bound aplastada; su anillo es el hundimiento) y arrastra.
    if k == 12 then
        set Ink_U[i] = Ink_Pieza('hKk3', x, y, 0., 0., r / 165., 1., 255, 255, 255, 0)
        call SetUnitAnimationByIndex(Ink_U[i], 0)
        call Fnx_Efe("Abilities\\Spells\\Undead\\AnimateDead\\AnimateDeadTarget.mdl", x, y, 0., r / 400., 20)
        call Shi_Son2D("''' + PUERTA + r'''", x, y, 110)
        call Ytx_Temblor(x, y, r * 1.5, 4., 1.5)
    endif
    if k == 49 then
        call SetUnitAnimationByIndex(Ink_U[i], 1)
    endif
    if k >= 12 and k <= 90 then
        call Cop_Atraer(p, x, y, r, 14., 300.)
    elseif k > 90 and k < 240 then
        call Cop_Atraer(p, x, y, r, 5., 450.)
    endif
    // 3. Atadura: daño continuo a todo el círculo (marca).
    if k >= 30 and k < 240 and ModuloInteger(k, 10) == 0 then
        call Shi_Golpe(p, Ink_Fac[i], Ink_AFac[i], x, y, 1500., 90., 0., null)
    endif
    // 4. La mano gigante golpea 3 veces (se cierra 1,08 s después de aparecer, a escala 2,2).
    if k == 70 or k == 130 or k == 190 then
        call Shi_Mano(x, y, r / 300., 2.2)
        call Son_3D("''' + GEMA + r'''", x, y, 115, "SpellsEAX", Player(p))
    endif
    if k == 106 or k == 166 or k == 226 then
        call Shi_Golpe(p, Ink_Fac[i], Ink_AFac[i], x, y, 750., 1000., 1., null)
        call Ytx_Temblor(x, y, r * 1.5, 5., 0.6)
        call Shi_Son2D("''' + MUERE + r'''", x, y, 100)
    endif
    // 2 Segadores vigilan el borde.
    if k == 40 then
        set Cop_Fac = Ink_Fac[i]
        set Cop_AFac = Ink_AFac[i]
        call Shi_Segador(p, x + 0.7 * r * Cos(Ink_A[i] + 1.5708), y + 0.7 * r * Sin(Ink_A[i] + 1.5708), Ink_A[i] * bj_RADTODEG - 90.)
        call Shi_Segador(p, x + 0.7 * r * Cos(Ink_A[i] - 1.5708), y + 0.7 * r * Sin(Ink_A[i] - 1.5708), Ink_A[i] * bj_RADTODEG + 90.)
        set Cop_Fac = 1.
        set Cop_AFac = 1.
    endif
    // 5. Se cierra: golpe final; los que mueren dentro sueltan sus almas (están marcados).
    if k >= 240 then
        call SetUnitAnimationByIndex(Ink_U[i], 2)
        call Shi_Golpe(p, Ink_Fac[i], Ink_AFac[i], x, y, 1500., 600., 0., null)
        call Shi_Son2D("''' + PUERTA + r'''", x, y, 110)
        return true
    endif
    return false
endfunction

function Shi_Paso takes integer i returns boolean
    local integer t = Ink_T[i]
    if t == 40 then
        return Shi_PasoGuadana(i)
    elseif t == 41 then
        return Shi_PasoCadenas(i)
    elseif t == 42 then
        return Shi_PasoSegador(i)
    elseif t == 43 then
        return Shi_PasoInfierno(i)
    endif
    return Shi_PasoAlma(i)
endfunction
'''

BOTONES = r'''// ======================================================================== v29l: Shinigami, botones y pasivas
function Shi_BotQ takes nothing returns nothing
    local integer p = Cop_Inicio()
    local integer i
    if p < 0 then
        return
    endif
    set i = Ink_Nueva(40, p, Cop_HX, Cop_HY)
    if i >= 0 then
        set Ink_A[i] = Cop_LA
        set Ink_D[i] = 900. * Cop_AFac
        set Ink_X2[i] = Cop_HX
        set Ink_Y2[i] = Cop_HY
        set Ink_G[i] = CreateGroup()
        set Ink_U[i] = Ink_Pieza('hKk1', Cop_HX, Cop_HY, 40., Cop_LA * bj_RADTODEG, 0.8 * Cop_AFac, 1.5, 200, 220, 255, 0)
        call SetUnitVertexColor(Ink_U[i], 200, 220, 255, 210)
        call SetUnitAnimationByIndex(Ink_U[i], 6)
    endif
    call Shi_Son2D("''' + RAFAGA + r'''", Cop_HX, Cop_HY, 100)
    call Shi_Anotar("Q fac " + R2S(Cop_Fac) + " area " + R2S(Cop_AFac))
    call Ink_Arrancar()
endfunction
function Shi_BotW takes nothing returns nothing
    local integer p = Cop_Inicio()
    local integer s
    local integer i
    if p < 0 then
        return
    endif
    call Cop_Punto(150., 900.)
    set s = Shi_Slot()
    if s < 0 then
        return
    endif
    set i = Ink_Nueva(41, p, Cop_PX, Cop_PY)
    if i < 0 then
        set Shi_SlotOn[s] = false
        return
    endif
    set Ink_D[i] = I2R(s)
    set Ink_U[i] = Ink_Pieza('hKk3', Cop_PX, Cop_PY, 0., 0., 0.7 * Cop_AFac, 1., 255, 255, 255, 0)
    call SetUnitAnimationByIndex(Ink_U[i], 0)
    call Shi_Son2D("''' + PUERTA + r'''", Cop_PX, Cop_PY, 100)
    call Shi_Anotar("W fac " + R2S(Cop_Fac) + " area " + R2S(Cop_AFac))
    call Ink_Arrancar()
endfunction
function Shi_BotE takes nothing returns nothing
    local integer p = Cop_Inicio()
    if p < 0 then
        return
    endif
    call Cop_Punto(150., 900.)
    call Shi_Segador(p, Cop_PX, Cop_PY, Cop_LA * bj_RADTODEG)
    call Shi_Anotar("E fac " + R2S(Cop_Fac) + " area " + R2S(Cop_AFac))
    call Ink_Arrancar()
endfunction
function Shi_BotR takes nothing returns nothing
    local integer p = Cop_Inicio()
    local integer s
    local integer i
    local integer j = 0
    local real r
    local real jx
    local real jy
    if p < 0 then
        return
    endif
    call Cop_Punto(0., 900.)
    set i = Ink_Nueva(43, p, Cop_PX, Cop_PY)
    if i < 0 then
        return
    endif
    set Ink_A[i] = Cop_LA
    set r = 1500. * Cop_AFac
    set s = Shi_Slot()
    set Ink_D[i] = I2R(s)
    if s >= 0 then
        loop
            exitwhen j >= 12
            set jx = Cop_PX + r * (0.35 + 0.4 * I2R(ModuloInteger(j, 2))) * Cos(0.5236 * I2R(j) + Cop_LA)
            set jy = Cop_PY + r * (0.35 + 0.4 * I2R(ModuloInteger(j, 2))) * Sin(0.5236 * I2R(j) + Cop_LA)
            set Shi_RL[s * 12 + j] = AddLightningEx("SHCH", true, jx, jy, Cop_Z(jx, jy) + 1400., jx, jy, Cop_Z(jx, jy) + 1400.)
            set j = j + 1
        endloop
    endif
    call Shi_Son2D("''' + TIERRA + r'''", Cop_PX, Cop_PY, 110)
    call Ytx_Temblor(Cop_PX, Cop_PY, r * 1.5, 3., 1.)
    call Shi_Anotar("R fac " + R2S(Cop_Fac) + " area " + R2S(Cop_AFac) + " r " + R2S(r))
    call Ink_Arrancar()
endfunction

// Pasivas (sólo por disparo): Marca de la muerte (marca el blanco) y Mano del alma (400 a 150, aturde 1,2 s, cada 3 s).
function Shi_Pasivas takes integer p, unit b returns nothing
    local real ahora = TimerGetElapsed(s__RapidPair_clock)
    local real c = RMaxBJ(0.04, RMinBJ(0.25, 0.25 * Arm_Int[Arm_W(p)]))
    local real x = GetUnitX(b)
    local real y = GetUnitY(b)
    if Tec_Niv[p * 200 + 164] > 0 then
        if Shi_Marcar(p, b) == 1 then
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\DeathCoil\\DeathCoilSpecialArt.mdl", b, "overhead"))
        endif
    endif
    if Tec_Niv[p * 200 + 166] > 0 and ahora >= Shi_ManoCd[p] and GetRandomReal(0., 1.) < c / 3. then
        set Shi_ManoCd[p] = ahora + 3.
        set Cop_Fac = Tec_FacAb(p, 'AKqA')
        call Shi_Mano(x, y, 0.6 * Cop_AFac, 2.5)
        call Shi_Golpe(p, Cop_Fac, Cop_AFac, x, y, 150., 400., 1.2, null)
        call Son_3D("''' + GEMA + r'''", x, y, 80, "SpellsEAX", Player(p))
        set Cop_Fac = 1.
        set Cop_AFac = 1.
    endif
    call Ink_Arrancar()
endfunction
'''
antes_funcion('Ink_Tick', CODIGO)
antes_funcion('Prc_Golpe', BOTONES)

if PRUEBA:
    cambia('call PreloadGenEnd("lat\\\\v29k-1.txt")', 'call PreloadGenEnd("lat\\\\v29l-1.txt")')
    cambia('call Reg("inicio v29k-prueba")', 'call Reg("inicio v29l-prueba")')

src = src.replace('\n', '\r\n')
assert src.count('v29l') >= 10
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v29l listo', 'prueba' if PRUEBA else 'normal')
