#!/usr/bin/env python3
"""v29e (01/12/2026), sobre v29d. Leon: "Aplica esa recomendación y habilidades, el modelo de yetix tómalo y súbelo la
escala en el mismo modelo antes que el juego, así efectos en el yetix no salen con escalas grande".

Lob (celda 6, técnicas 48-54, puentes ALq1-ALq4) y Yetix (celda 7, técnicas 55-62, puentes AYq1-AYq4), de Dev Us
Dimensional v0.76a (propuesta en Proyect/docs/planes/devmission-lob-yetix.md). Piezas en la lista Ink (reloj 0,03 s):
- Lob, tipos 25-28 (zarpazo rojo Reaper's Claws Red = pieza hLk1, copia de Lob = hLk2 translúcida y roja):
  25 Embestida (Q) y Manada (pasiva 54), 26 Abanico de garras (W), 27 Garras a la espalda (E), 28 Cacería (R).
- Yetix, tipos 30-34: 30 Escarcha (Q, bola en arco), 31 Rayo glacial (W), 32 Muñeco Yetix (E) y Señuelo (pasiva 62),
  33 Era de hielo (R), 34 golpe retrasado de la lluvia de escarcha.
- Congelar (Ytx_Congelar): aturde con Cop_Aturdir, detiene la animación (SetUnitTimeScale 0) y pone el aliento de
  escarcha del juego; en DevJefe / DevJefeB dura la mitad. Lista propia Frz_* en el reloj de Ink.
- Marcas por disparo (Desgarro 52, Congelación 59) en la lista Mrk_* (sin SetUnitUserData: es del indexador).
- Corrección: las piezas de Ink que frenan o aturden (también las del Soldado) no arrancaban el reloj de Cop, que es el
  que quita esos estados; Ink_Tick lo arranca cuando hay alguno.
Pasivas sólo por disparo (Prc_Golpe), regla de Leon. Sin la "recarga a la mitad si mata" de la Q: 1.27b no tiene
recarga parcial. Winter Blast SD y Crystal Beartrap SD no se usan: piden texturas de Reforged.
Uso: v29e.py ENTRADA_V29D.j SALIDA.j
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


assert 'Lob_' not in src and 'Ytx_' not in src and 'Lyx_' not in src and 'Frz_' not in src and 'Mrk_' not in src
assert 'hLob' not in src and 'hYtx' not in src and 'v29e' not in src

# ---------------------------------------------------------------- globales
cambia('\nendglobals\n', r'''
// v29e: Lob y Yetix (recargas de pasivas, capas de la E, congelados, marcas por disparo y golpes de hielo).
real array Lob_EcoCd
real array Lob_ManCd
real array Lob_ETiempo
integer array Lob_ECapa
real array Ytx_FrgCd
real array Ytx_VenCd
real array Ytx_SenCd
real array Lyx_MrkCd
unit array Frz_U
integer array Frz_K
effect array Frz_E
integer Frz_N = 0
unit array Mrk_U
integer array Mrk_N
integer array Mrk_C
integer array Mrk_P
real array Mrk_T
integer Mrk_Cnt = 0
integer Mrk_Ult = -1
group Lyx_G = null
integer Lyx_PzId = 0
integer Lyx_PzN = 0
real Lyx_PzS = 1.
integer Lyx_PzK = 10
endglobals
''')

# ---------------------------------------------------------------- personajes, técnicas, factor
cambia(r'''    call Pj_Fijar('hSld', 5, 0, 'hMfS', 1.5, 'DT5S', 'hbiS', "Soldado", 40, 8)
''', r'''    call Pj_Fijar('hSld', 5, 0, 'hMfS', 1.5, 'DT5S', 'hbiS', "Soldado", 40, 8)
    // v29e: Lob (celda 6, técnicas 48-54) y Yetix (celda 7, 55-62; pingüino con la escala horneada en el modelo).
    call Pj_Fijar('hLob', 6, 0, 'hMfL', 1., 'DT6L', 'hbiL', "Lob", 48, 7)
    call Pj_Fijar('hYtx', 7, 0, 'hMfY', 1., 'DT7Y', 'hbiY', "Yetix", 55, 8)
''')
cambia_en('Tec_FacAb', '''        // v28x: el Soldado usa 40-45; de 46 se salta a 63.
        // v28y: el Soldado usa 40-47; de 48 se salta a 63.
        if x == 48 then
            set x = 63
        endif
''', '''        // v29e: 48-62 son de Lob y Yetix (antes se saltaban de 48 a 63).
''')
cambia_en('Tec_FacAb', ''' or ( x >= 40 and x <= 43 ) then
                // v28x: también Q W E R del Soldado.''', ''' or ( x >= 40 and x <= 43 ) or ( x >= 48 and x <= 51 ) or ( x >= 55 and x <= 58 ) then
                // v28x: también Q W E R del Soldado.
                // v29e: también Q W E R de Lob y Yetix.''')
cambia_en('Tec_Aplicar', ''' or x == 44 or x == 45 or x == 46 or x == 47 then''',
          ''' or x == 44 or x == 45 or x == 46 or x == 47 or x == 52 or x == 53 or x == 54 or x == 59 or x == 60 or x == 61 or x == 62 then
            // v29e: también las pasivas de Lob (52-54) y Yetix (59-62).''')
# 58 era la otra cara de 59 (Naruto, ya fuera del mapa): ahora es la R de Yetix y necesita su carta y su línea.
cambia('''            if n > 0 and x != 58 and q < 7 then''', '''            if n > 0 and q < 7 then''')
cambia('''            if Tec_Niv[p * 200 + x] > 0 and x != 58 and x != 64 and''', '''            if Tec_Niv[p * 200 + x] > 0 and x != 64 and''')

TEC = [(48, 'ALq1', 2900., 'Q', 1, 'Embestida', 'Técnica.', 'DW48'),
       (49, 'ALq2', 2000., 'W', 0, 'Abanico de garras', 'Técnica.', 'DW49'),
       (50, 'ALq3', 2100., 'E', 0, 'Garras a la espalda', 'Técnica.', 'DW50'),
       (51, 'ALq4', 5800., 'R', 0, 'Cacería', 'Técnica.', 'DW51'),
       (52, 'ALqD', 2900., '', 1, 'Desgarro', 'Pasiva: a la quinta marca, zarpazo|ngrande que te cura.', 'DW52'),
       (53, 'ALqE', 2900., '', 0, 'Eco de garras', 'Pasiva: a veces un zarpazo|ndetrás del blanco.', 'DW53'),
       (54, 'ALqM', 2900., '', 0, 'Manada', 'Pasiva: a veces carga un lobo|nfantasma.', 'DW54'),
       (55, 'AYq1', 2900., 'Q', 1, 'Escarcha', 'Técnica.', 'DY55'),
       (56, 'AYq2', 2000., 'W', 0, 'Rayo glacial', 'Técnica.', 'DY56'),
       (57, 'AYq3', 2100., 'E', 0, 'Muñeco Yetix', 'Técnica.', 'DY57'),
       (58, 'AYq4', 5800., 'R', 0, 'Era de hielo', 'Técnica.', 'DY58'),
       (59, 'AYqC', 2900., '', 1, 'Congelación', 'Pasiva: a la quinta marca, el|nblanco se congela.', 'DY59'),
       (60, 'AYqF', 2900., '', 0, 'Fragmentos', 'Pasiva: a veces brotan 3|nfragmentos de hielo.', 'DY60'),
       (61, 'AYqV', 2900., '', 0, 'Ventisca', 'Pasiva: a veces una nova|nde hielo en el blanco.', 'DY61'),
       (62, 'AYqS', 2900., '', 0, 'Señuelo', 'Pasiva: a veces un pingüino|nseñuelo que provoca.', 'DY62')]
filas = ['    // v29e: técnicas de Lob y Yetix (T6 = base; los puentes de las pasivas sólo identifican el factor).\n']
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
cambia('''    set Cua_Tex[47] = 'DS47'
''', '''    set Cua_Tex[47] = 'DS47'
''' + ''.join(filas))

# ---------------------------------------------------------------- cuerpo, botones, impactos
cambia('''    if Hero_Choice[p] == 5 then
        set id='hSld'
    endif
''', '''    if Hero_Choice[p] == 5 then
        set id='hSld'
    endif
    // v29e: celdas 6 Lob y 7 Yetix.
    if Hero_Choice[p] == 6 then
        set id='hLob'
    endif
    if Hero_Choice[p] == 7 then
        set id='hYtx'
    endif
''')
cambia_en('Don_Botones', '''    elseif id == 'hSld' then
''', '''    elseif id == 'hLob' then
        // v29e: Lob (Q Embestida, W Abanico de garras, E Garras a la espalda, R Cacería).
        call UnitAddAbility(Game_Ctrl[p], 'ALq1')
        call UnitAddAbility(Game_Ctrl[p], 'ALq2')
        call UnitAddAbility(Game_Ctrl[p], 'ALq3')
        call UnitAddAbility(Game_Ctrl[p], 'ALq4')
    elseif id == 'hYtx' then
        // v29e: Yetix (Q Escarcha, W Rayo glacial, E Muñeco Yetix, R Era de hielo).
        call UnitAddAbility(Game_Ctrl[p], 'AYq1')
        call UnitAddAbility(Game_Ctrl[p], 'AYq2')
        call UnitAddAbility(Game_Ctrl[p], 'AYq3')
        call UnitAddAbility(Game_Ctrl[p], 'AYq4')
    elseif id == 'hSld' then
''')
cambia('''        call s__UnitHitShape_register('hSld' , 1.6 , 48.) // v28x: Soldado, como Ivan
''', '''        call s__UnitHitShape_register('hSld' , 1.6 , 48.) // v28x: Soldado, como Ivan
        call s__UnitHitShape_register('hLob' , 1.6 , 48.) // v29e: Lob, como Ivan
        call s__UnitHitShape_register('hYtx' , 1.6 , 48.) // v29e: Yetix, como Ivan
''')
cambia(''' or GetUnitTypeId(Game_Hero[Prc_P]) == 'hSld' ) then''',
       ''' or GetUnitTypeId(Game_Hero[Prc_P]) == 'hSld' or GetUnitTypeId(Game_Hero[Prc_P]) == 'hLob' or GetUnitTypeId(Game_Hero[Prc_P]) == 'hYtx' ) then''')
cambia('''    call RegisterSpellEffectEvent('ASq4', function Sld_BotR)
''', '''    call RegisterSpellEffectEvent('ASq4', function Sld_BotR)
    // v29e: Lob y Yetix.
    call RegisterSpellEffectEvent('ALq1', function Lob_BotQ)
    call RegisterSpellEffectEvent('ALq2', function Lob_BotW)
    call RegisterSpellEffectEvent('ALq3', function Lob_BotE)
    call RegisterSpellEffectEvent('ALq4', function Lob_BotR)
    call RegisterSpellEffectEvent('AYq1', function Ytx_BotQ)
    call RegisterSpellEffectEvent('AYq2', function Ytx_BotW)
    call RegisterSpellEffectEvent('AYq3', function Ytx_BotE)
    call RegisterSpellEffectEvent('AYq4', function Ytx_BotR)
''')
cambia(r'''    call Preload("war3mapImported\\SldFogonazo.mdx")
''', r'''    call Preload("war3mapImported\\SldFogonazo.mdx")
    // v29e: Lob y Yetix.
    call Preload("war3mapImported\\LobLobo.mdx")
    call Preload("war3mapImported\\LobGarra.mdx")
    call Preload("war3mapImported\\RetratoLob.mdx")
    call Preload("war3mapImported\\YtxPinguino.mdx")
    call Preload("war3mapImported\\YtxHielo.mdx")
    call Preload("war3mapImported\\YtxLluvia.mdx")
    call Preload("war3mapImported\\YtxRayo.mdx")
    call Preload("war3mapImported\\RetratoYetix.mdx")
    call Preload("Abilities\\Spells\\Undead\\FrostNova\\FrostNovaTarget.mdx")
    call Preload("Abilities\\Spells\\Undead\\FreezingBreath\\FreezingBreathMissile.mdx")
    call Preload("Abilities\\Spells\\Undead\\FreezingBreath\\FreezingBreathTargetArt.mdx")
    call Preload("Objects\\Spawnmodels\\Human\\HumanBlood\\BloodElfSpellThiefBlood.mdx")
''')
cambia_en('Pj_Cambiar', '''k < 0 or k > 5 or (k == 0 and n != "0") then''', '''k < 0 or k > 7 or (k == 0 and n != "0") then''')
cambia_en('Pj_Cambiar', '''4 Invoker, 5 Soldado"''', '''4 Invoker, 5 Soldado, 6 Lob, 7 Yetix"''')

# ---------------------------------------------------------------- selección: icono, retrato, voces
cambia('''    set Hero_Icon[5] = 'DT5S'
''', '''    set Hero_Icon[5] = 'DT5S'
    // v29e: celdas 6 Lob y 7 Yetix.
    set Hero_Icon[6] = 'DT6L'
    set Hero_Icon[7] = 'DT7Y'
''')
cambia('''    call Ret_Crear(5, 'dps5')
''', '''    call Ret_Crear(5, 'dps5')
    // v29e: Lob (su Stand) y Yetix (Portrait del pingüino), hechos como el del Soldado.
    call Ret_Crear(6, 'dpl6')
    call Ret_Crear(7, 'dpy7')
''')
cambia_en('Ret_Prof', '''    if k == 5 then''', '''    // v29e: también Lob (6) y Yetix (7), con la pared del retrato como la del Soldado.
    if k >= 5 then''')
cambia_en('Hero_Idle', '''    call SetUnitAnimationByIndex(Hero_Ret[5], 0)
''', '''    call SetUnitAnimationByIndex(Hero_Ret[5], 0)
    call SetUnitAnimationByIndex(Hero_Ret[6], 0)
    call SetUnitAnimationByIndex(Hero_Ret[7], 0)
''')
cambia_en('Hero_StopVoices', '''        exitwhen i > 17''', '''        exitwhen i > 23''')
cambia(r'''    call Hero_NewVoice(17, "Units\\Human\\Rifleman\\RiflemanWhat1.wav", 877)
''', r'''    call Hero_NewVoice(17, "Units\\Human\\Rifleman\\RiflemanWhat1.wav", 877)
    // v29e: voces de Lob y Yetix de Dev Us Dimensional (duración medida de cada mp3).
    call Hero_NewVoice(18, "war3mapImported\\LobSlec.mp3", 4588)
    call Hero_NewVoice(19, "war3mapImported\\LobUp01.mp3", 3731)
    call Hero_NewVoice(20, "war3mapImported\\LobUp02.mp3", 3614)
    call Hero_NewVoice(21, "war3mapImported\\YetixUp01.mp3", 3534)
    call Hero_NewVoice(22, "war3mapImported\\Yetix02Up.mp3", 2575)
    call Hero_NewVoice(23, "war3mapImported\\YetixGemi.mp3", 511)
''')

# ---------------------------------------------------------------- panel de habilidades
CL = '|cff808080'
TEXTOS = {
    48: ('Embestida (|cffffcc00Q|r)', ['Una copia de Lob salta hasta 750 hacia', 'el punto dejando zarpazos rojos (250',
                                       'a 150). Al llegar, zarpazo doble: 600', 'a 250 cada uno.', '', '', '',
                                       CL + 'Recarga 13,16 s, sin maná.|r']),
    49: ('Abanico de garras (|cffffcc00W|r)', ['8 zarpazos en abanico de 100° avanzan', '600: cada uno daña 300 una vez a quien',
                                               'toca y lo frena 2 s.', '', '', '', '', CL + 'Recarga 19,74 s, sin maná.|r']),
    50: ('Garras a la espalda (|cffffcc00E|r)', ['6 zarpazos a la espalda y los lados de', 'Lob (300 a 170). Si la repites antes',
                                                 'de 6 s suma otra capa más lejos', '(hasta 3).', '', '', '',
                                                 CL + 'Recarga 19,74 s, sin maná.|r']),
    51: ('Cacería (|cffffcc00R|r)', ['Una copia de Lob salta de enemigo en', 'enemigo (hasta 8) y deja una cruz de',
                                     'zarpazos en cada uno: 700 a 250. A los', 'jefes, el doble. Luego vuelve.', '', '', '',
                                     CL + 'Recarga 36,45 s, sin maná.|r']),
    52: ('Desgarro (pasiva)', ['Tus disparos marcan al blanco; a la', 'quinta marca estalla un zarpazo grande',
                               '(600 a 250) y te cura un 3 % de tu', 'vida máxima.', '', '', '',
                               CL + 'Como mucho una marca cada 0,25 s.|r']),
    53: ('Eco de garras (pasiva)', ['Al acertar con el arma, a veces sale un', 'zarpazo detrás del blanco: 300 a 200.',
                                    '', '', '', '', '', CL + 'Como mucho uno cada 1 s.|r']),
    54: ('Manada (pasiva)', ['Al acertar con el arma, a veces un lobo', 'fantasma rojo carga hacia el blanco',
                             'dejando zarpazos.', '', '', '', '', CL + 'Como mucho uno cada 6 s.|r']),
    55: ('Escarcha (|cffffcc00Q|r)', ['Lanza una bola de escarcha en arco', '(hasta 1100). Al caer estalla: 600 a',
                                      '400 y congela 1,5 s.', '', '', '', '|cff80c0ffEn jefes, congelar dura la mitad.|r',
                                      CL + 'Recarga 13,16 s, sin maná.|r']),
    56: ('Rayo glacial (|cffffcc00W|r)', ['Rayo recto de 1000 que atraviesa: 500', 'a cada enemigo que cruza, lo congela 2 s',
                                          'y le clava un fragmento de hielo.', '', '', '',
                                          '|cff80c0ffEn jefes, congelar dura la mitad.|r', CL + 'Recarga 19,74 s, sin maná.|r']),
    57: ('Muñeco Yetix (|cffffcc00E|r)', ['Un pingüino gigante en el punto provoca', 'a los enemigos a 750 cada segundo',
                                          'durante 5,5 s. Al acabar estalla: 800', 'a 1000 y congela 2,5 s.', '', '',
                                          '|cff80c0ffEn jefes, congelar dura la mitad.|r', CL + 'Recarga 19,74 s, sin maná.|r']),
    58: ('Era de hielo (|cffffcc00R|r)', ['Una copia de Yetix llama 8 s de lluvia', 'de escarcha en 900 (300 a 200, aturde',
                                          '0,5 s). Al final un anillo de hielo', 'congela 3 s todo el círculo: 1000.', '', '',
                                          '|cff80c0ffEn jefes, congelar dura la mitad.|r', CL + 'Recarga 36,45 s, sin maná.|r']),
    59: ('Congelación (pasiva)', ['Tus disparos suman escarcha al blanco;', 'a la quinta queda congelado 1,5 s.',
                                  '', '', '', '', '', CL + 'Como mucho una marca cada 0,25 s.|r']),
    60: ('Fragmentos (pasiva)', ['Al acertar con el arma, a veces brotan', '3 fragmentos de hielo detrás del',
                                 'blanco: 250 a 150 cada uno.', '', '', '', '', CL + 'Como mucho una vez cada 1 s.|r']),
    61: ('Ventisca (pasiva)', ['Al acertar con el arma, a veces estalla', 'una nova de hielo en el blanco: 400 a',
                               '300 y congela 1 s.', '', '', '', '', CL + 'Como mucho una cada 4 s.|r']),
    62: ('Señuelo (pasiva)', ['Al acertar con el arma, a veces dejas', 'un pingüino señuelo que provoca 3 s a',
                              '600 y luego estalla: 500 a 400 y', 'congela 1,5 s.', '', '', '', CL + 'Como mucho uno cada 10 s.|r']),
}
datos = ['    // v29e: Lob (celda 6) y Yetix (celda 7).\n    set Hab_N[6] = 7\n    set Hab_N[7] = 8\n']
for k, x in enumerate(range(48, 55)):
    datos.append('    set Hab_Orden[%d] = %d\n' % (48 + k, x))
for k, x in enumerate(range(55, 63)):
    datos.append('    set Hab_Orden[%d] = %d\n' % (56 + k, x))
for x, (nom, lineas) in TEXTOS.items():
    limpio = lambda l: re.sub(r'\|c[0-9a-f]{8}|\|r', '', l)
    assert len(lineas) == 8 and all(len(limpio(l)) <= 42 for l in lineas), (x, [l for l in lineas if len(limpio(l)) > 42])
    datos.append('    set Hab_Nom[%d] = "%s"\n' % (x, nom))
    for l, s in enumerate(lineas):
        datos.append('    set Hab_L[%d] = "%s"\n' % (x * 8 + l, s))
for c, nom in [(6, 'Lob'), (7, 'Yetix')]:
    datos.append('    set Hab_NomTxt[%d] = "%s"\n    set Hab_NomW[%d] = %.1f\n' % (c, grad(nom), c, len(nom) * 0.03 * 580))
cambia_en('Hab_Datos', '''    set Hab_NomW[5] = 121.8
''', '''    set Hab_NomW[5] = 121.8
''' + ''.join(datos))
iconos = ['    // v29e: Lob y Yetix.\n']
for rango, n, pre in [(range(48, 55), 7, 'DW'), (range(55, 63), 8, 'DY')]:
    for k, x in enumerate(rango):
        iconos.append("    set Hab_Ico[%d] = Title_Pic('uidb', %.1f, 528, 38, 38, 402, '%s%d')\n"
                      "    call SetUnitScale(Hab_Ico[%d], 0, 0, 0)\n" % (x, 1487 + 42 * (k - (n - 1) / 2), pre, x, x))
cambia_en('Hab_Build', '''    call SetUnitScale(Hab_Ico[47], 0, 0, 0)
''', '''    call SetUnitScale(Hab_Ico[47], 0, 0, 0)
''' + ''.join(iconos))

# ---------------------------------------------------------------- pasivas por disparo
cambia_en('Prc_Golpe', '''    if t == 'hSld' then
''', '''    // v29e: Lob (Desgarro, Eco de garras, Manada) y Yetix (Congelación, Fragmentos, Ventisca, Señuelo).
    if t == 'hLob' then
        if Prc_T != null and UnitAlive(h) then
            call Lob_Pasivas(p, Prc_T)
        endif
        set h = null
        return
    endif
    if t == 'hYtx' then
        if Prc_T != null and UnitAlive(h) then
            call Ytx_Pasivas(p, Prc_T)
        endif
        set h = null
        return
    endif
    if t == 'hSld' then
''')

# ---------------------------------------------------------------- reloj de Ink: tipos nuevos, congelados y Cop
cambia_en('Ink_Tick', '''        elseif t >= 11 and t <= 24 then''', '''        elseif t >= 25 and t <= 29 then
            // v29e: piezas de Lob.
            set fin = Lob_Paso(i)
        elseif t >= 30 and t <= 34 then
            // v29e: piezas de Yetix.
            set fin = Ytx_Paso(i)
        elseif t >= 11 and t <= 24 then''')
cambia_en('Ink_Tick', '''    call Ink_RayoTick()
''', '''    call Ink_RayoTick()
    // v29e: congelados de Yetix.
    call Frz_Tick()
''')
cambia_en('Ink_Tick', '''    if Ink_N == 0 and Lev_N == 0 and Kb_N == 0 and Dsa_N == 0 and Ilr_N == 0 then''',
          '''    // v29e: lo que frenan, aturden o empujan las piezas se quita en el reloj de Cop: que corra (antes las del
    // Soldado podían dejar el frenado puesto si no había otra técnica de Cop en marcha).
    if Emp_N > 0 or Atu_N > 0 or Fre_N > 0 then
        call Cop_Arrancar()
    endif
    if Ink_N == 0 and Lev_N == 0 and Kb_N == 0 and Dsa_N == 0 and Ilr_N == 0 and Frz_N == 0 then''')
cambia_en('Ink_Arrancar', '''    if not Ink_On and Ink_N > 0 then''', '''    // v29e: también con congelados.
    if not Ink_On and ( Ink_N > 0 or Frz_N > 0 ) then''')

# ---------------------------------------------------------------- código de piezas (antes de Ink_Tick)
antes_funcion('Ink_Tick', r'''// ======================================================================== v29e: Lob y Yetix (Dev Us Dimensional)
// Lob: zarpazo rojo (Reaper's Claws Red, pieza hLk1) y copia translúcida (hLk2). Yetix: hielo (pieza hYk3 Ice Shard,
// hYk2 lluvia FrostBoltRainV, efecto YtxRayo FrostBoltV1 y efectos del juego). Modelos de Dev Us Dimensional v0.76a.

// Congelar: aturdido (Cop_Aturdir), animación detenida y aliento de escarcha; en los jefes dura la mitad.
function Ytx_Congelar takes unit u, real s returns nothing
    local integer i = 0
    local integer k
    if u == null or GetWidgetLife(u) <= 0.405 or IsUnitType(u, UNIT_TYPE_STRUCTURE) then
        return
    endif
    if u == DevJefe or u == DevJefeB then
        set s = s * 0.5
    endif
    set k = R2I(s / 0.03)
    call Cop_Aturdir(u, s)
    call Cop_Arrancar()
    loop
        exitwhen i >= Frz_N
        if Frz_U[i] == u then
            if Frz_K[i] < k then
                set Frz_K[i] = k
            endif
            return
        endif
        set i = i + 1
    endloop
    if Frz_N >= 128 then
        return
    endif
    set Frz_U[Frz_N] = u
    set Frz_K[Frz_N] = k
    set Frz_E[Frz_N] = AddSpecialEffectTarget("Abilities\\Spells\\Undead\\FreezingBreath\\FreezingBreathTargetArt.mdl", u, "origin")
    set Frz_N = Frz_N + 1
    call SetUnitTimeScale(u, 0.)
endfunction

function Frz_Tick takes nothing returns nothing
    local integer i = Frz_N - 1
    loop
        exitwhen i < 0
        set Frz_K[i] = Frz_K[i] - 1
        if Frz_K[i] <= 0 or GetUnitTypeId(Frz_U[i]) == 0 or GetWidgetLife(Frz_U[i]) <= 0.405 then
            if GetUnitTypeId(Frz_U[i]) != 0 then
                call SetUnitTimeScale(Frz_U[i], 1.)
            endif
            call DestroyEffect(Frz_E[i])
            set Frz_N = Frz_N - 1
            set Frz_U[i] = Frz_U[Frz_N]
            set Frz_K[i] = Frz_K[Frz_N]
            set Frz_E[i] = Frz_E[Frz_N]
            set Frz_U[Frz_N] = null
            set Frz_E[Frz_N] = null
        endif
        set i = i - 1
    endloop
endfunction

// Marca de disparo c (0 Desgarro, 1 Congelación) de p sobre u; devuelve cuántas lleva (0 si no cabe) y deja el
// índice en Mrk_Ult. Las marcas caducan a los 8 s sin disparo nuevo; como mucho una cada 0,25 s por jugador.
function Lyx_Marca takes integer p, unit u, integer c returns integer
    local real ahora = TimerGetElapsed(s__RapidPair_clock)
    local integer i = 0
    local integer libre = -1
    set Mrk_Ult = -1
    if ahora < Lyx_MrkCd[p * 2 + c] then
        return 0
    endif
    set Lyx_MrkCd[p * 2 + c] = ahora + 0.25
    loop
        exitwhen i >= Mrk_Cnt
        if Mrk_U[i] == u and Mrk_P[i] == p and Mrk_C[i] == c then
            if ahora - Mrk_T[i] > 8. then
                set Mrk_N[i] = 0
            endif
            set Mrk_N[i] = Mrk_N[i] + 1
            set Mrk_T[i] = ahora
            set Mrk_Ult = i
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
    set Mrk_C[libre] = c
    set Mrk_N[libre] = 1
    set Mrk_T[libre] = ahora
    set Mrk_Ult = libre
    return 1
endfunction

// Golpe de área: d (por fac) a los enemigos a r (por afac) de (x, y) que no estén en g (si g no es null, se añaden);
// congela s segundos si s > 0. Si Lyx_PzN > 0, pone la pieza Lyx_PzId sobre ese número de blancos.
function Lyx_Golpe takes integer p, real fac, real afac, real x, real y, real r, real d, real s, group g returns integer
    local unit u
    local integer n = 0
    if Lyx_G == null then
        set Lyx_G = CreateGroup()
    endif
    call GroupClear(Lyx_G)
    call Ink_Tocan(p, x, y, r * afac)
    loop
        set u = FirstOfGroup(Ink_Grupo)
        exitwhen u == null
        call GroupRemoveUnit(Ink_Grupo, u)
        if g == null or not IsUnitInGroup(u, g) then
            call GroupAddUnit(Lyx_G, u)
            if g != null then
                call GroupAddUnit(g, u)
            endif
        endif
    endloop
    loop
        set u = FirstOfGroup(Lyx_G)
        exitwhen u == null
        call GroupRemoveUnit(Lyx_G, u)
        set n = n + 1
        if Lyx_PzN > 0 then
            set Lyx_PzN = Lyx_PzN - 1
            call Ink_Pieza(Lyx_PzId, GetUnitX(u), GetUnitY(u), 0., GetRandomReal(0., 360.), Lyx_PzS, 1., 255, 255, 255, Lyx_PzK)
            call SetUnitAnimationByIndex(Ink_Ult, 0)
        endif
        call Ink_Dano(p, u, d * fac)
        if s > 0. then
            call Ytx_Congelar(u, s)
        endif
    endloop
    set Lyx_PzN = 0
    return n
endfunction

// ------------------------------------------------------------------------ Lob
function Lob_Garra takes real x, real y, real f, real s returns nothing
    call Ink_Pieza('hLk1', x, y, 20., f, s, 1., 255, 255, 255, 10)
    call SetUnitAnimationByIndex(Ink_Ult, 0)
endfunction

function Lob_Sangre takes integer p, real x, real y returns nothing
    call Fnx_Efe("Objects\\Spawnmodels\\Human\\HumanBlood\\BloodElfSpellThiefBlood.mdl", x, y, 40., 1., 10)
    call Son_3D("Sound\\Units\\Combat\\MetalHeavySliceFlesh" + I2S(GetRandomInt(1, 3)) + ".wav", x, y, 90, "SpellsEAX", Player(p))
endfunction

// Embestida (Fase 0) o Manada (Fase 1): la copia va de (X2, Y2) a (X, Y) en D pasos con un zarpazo cada 3 pasos
// (250 a 150; Manada 200 a 150); al llegar, la Embestida da dos zarpazos (600 a 250) separados 0,15 s.
function Lob_PasoEmb takes integer i returns boolean
    local real q = I2R(Ink_K[i]) / Ink_D[i]
    local real f = Ink_A[i] * bj_RADTODEG
    local real x
    local real y
    local integer k
    if q <= 1. then
        set x = Ink_X2[i] + (Ink_X[i] - Ink_X2[i]) * q
        set y = Ink_Y2[i] + (Ink_Y[i] - Ink_Y2[i]) * q
        call SetUnitX(Ink_U[i], x)
        call SetUnitY(Ink_U[i], y)
        if ModuloInteger(Ink_K[i], 3) == 0 then
            call Cop_Opc()
            if Ink_Fase[i] == 1 then
                call Ink_Area(i, x, y, 150., 200.)
            else
                call Ink_Area(i, x, y, 150., 250.)
            endif
            call Lob_Garra(x, y, f, Ink_AFac[i])
        endif
        return false
    endif
    set x = Ink_X[i]
    set y = Ink_Y[i]
    if Ink_Fase[i] == 1 then
        call Cop_Opc()
        call Ink_Area(i, x, y, 200., 300.)
        call Lob_Garra(x, y, f + 90., 1.4 * Ink_AFac[i])
        call Lob_Sangre(Ink_P[i], x, y)
        call SetUnitVertexColor(Ink_U[i], 255, 90, 90, 0)
        return true
    endif
    set k = Ink_K[i] - R2I(Ink_D[i])
    if k == 1 or k == 6 then
        call SetUnitAnimationByIndex(Ink_U[i], 4)
        call Cop_Opc()
        call Ink_Area(i, x, y, 250., 600.)
        call Lob_Garra(x, y, f + 45. + 90. * I2R(k / 6), 2. * Ink_AFac[i])
        call Lob_Sangre(Ink_P[i], x, y)
    endif
    if k >= 12 then
        call SetUnitVertexColor(Ink_U[i], 255, 90, 90, 0)
        return true
    endif
    return false
endfunction

// Abanico: 8 zarpazos de -50° a +50° avanzan 600 en 0,6 s; cada enemigo recibe 300 una sola vez y queda frenado 2 s.
function Lob_PasoAbanico takes integer i returns boolean
    local integer j = 0
    local real d = (30. + 570. * I2R(Ink_K[i]) / 20.) * Ink_AFac[i]
    local real a
    local real x
    local real y
    if Ink_K[i] > 20 then
        loop
            exitwhen j >= 8
            if Ink_SU[i * 16 + j] != null then
                call SetUnitScale(Ink_SU[i * 16 + j], 0., 0., 0.)
            endif
            set j = j + 1
        endloop
        return true
    endif
    loop
        exitwhen j >= 8
        set a = Ink_A[i] + (-50. + 100. * I2R(j) / 7.) * bj_DEGTORAD
        set x = Ink_X[i] + d * Cos(a)
        set y = Ink_Y[i] + d * Sin(a)
        if Ink_SU[i * 16 + j] == null then
            set Ink_SU[i * 16 + j] = Ink_Pieza('hLk1', x, y, 20., a * bj_RADTODEG, Ink_AFac[i], 1., 255, 255, 255, 0)
            call SetUnitAnimationByIndex(Ink_Ult, 0)
        else
            call SetUnitX(Ink_SU[i * 16 + j], x)
            call SetUnitY(Ink_SU[i * 16 + j], y)
        endif
        call Cop_Opc()
        set Cop_oFre = 2.
        set Cop_Fac = Ink_Fac[i]
        set Cop_AFac = Ink_AFac[i]
        call Cop_Area(Ink_P[i], Ink_G[i], a, x, y, 90., 300.)
        set j = j + 1
    endloop
    return false
endfunction

// Garras a la espalda: un zarpazo cada 0,06 s alrededor de Lob, de 90° a 270° respecto de la dirección lanzada,
// a 200 (+150 por capa); 300 a 170.
function Lob_PasoEspalda takes integer i returns boolean
    local unit h = Game_Hero[Ink_P[i]]
    local integer n
    local integer l
    local integer j
    local real a
    local real d
    local real x
    local real y
    if ModuloInteger(Ink_K[i], 2) != 0 then
        set h = null
        return false
    endif
    set n = Ink_K[i] / 2 - 1
    if n >= 6 * Ink_Fase[i] then
        set h = null
        return true
    endif
    if UnitAlive(h) then
        set Ink_X[i] = GetUnitX(h)
        set Ink_Y[i] = GetUnitY(h)
    endif
    set h = null
    set l = n / 6
    set j = n - 6 * l
    set a = Ink_A[i] + (90. + 36. * I2R(j)) * bj_DEGTORAD
    set d = (200. + 150. * I2R(l)) * Ink_AFac[i]
    set x = Ink_X[i] + d * Cos(a)
    set y = Ink_Y[i] + d * Sin(a)
    call Cop_Opc()
    call Ink_Area(i, x, y, 170., 300.)
    call Lob_Garra(x, y, a * bj_RADTODEG + 180., 1.2 * Ink_AFac[i])
    if ModuloInteger(j, 2) == 0 then
        call Son_3D("Sound\\Units\\Combat\\MetalHeavySliceFlesh" + I2S(GetRandomInt(1, 3)) + ".wav", x, y, 80, "SpellsEAX", Player(Ink_P[i]))
    endif
    return false
endfunction

// El enemigo más cercano a (x, y) dentro de r que la Cacería aún no tocó (Ink_G), en Sld_Ult.
function Lob_Presa takes integer i, real x, real y, real r returns unit
    local unit u
    local real d
    local real m = 999999999.
    set Sld_Ult = null
    call Ink_Tocan(Ink_P[i], x, y, r)
    loop
        set u = FirstOfGroup(Ink_Grupo)
        exitwhen u == null
        call GroupRemoveUnit(Ink_Grupo, u)
        if not IsUnitInGroup(u, Ink_G[i]) then
            set d = (GetUnitX(u) - x) * (GetUnitX(u) - x) + (GetUnitY(u) - y) * (GetUnitY(u) - y)
            if d < m then
                set m = d
                set Sld_Ult = u
            endif
        endif
    endloop
    return Sld_Ult
endfunction

// Cacería: ciclos de 0,6 s. Elige la presa más cercana a 900 de la copia, salta en 0,18 s y deja una cruz de 4
// zarpazos (700 a 250; a los jefes otro golpe igual). Tras 8 presas o sin presa, vuelve a Lob en 0,24 s.
function Lob_PasoCaza takes integer i returns boolean
    local unit h = Game_Hero[Ink_P[i]]
    local integer k = Ink_K[i] - R2I(Ink_D[i])
    local integer j = 0
    local real q
    local real x
    local real y
    local real a
    if Ink_S[i] > 0.5 then
        if UnitAlive(h) then
            set Ink_X[i] = GetUnitX(h)
            set Ink_Y[i] = GetUnitY(h)
        endif
        set h = null
        set q = RMinBJ(1., I2R(k) / 8.)
        call SetUnitX(Ink_U[i], Ink_X2[i] + (Ink_X[i] - Ink_X2[i]) * q)
        call SetUnitY(Ink_U[i], Ink_Y2[i] + (Ink_Y[i] - Ink_Y2[i]) * q)
        if k >= 8 then
            call SetUnitVertexColor(Ink_U[i], 255, 90, 90, 0)
            return true
        endif
        return false
    endif
    set h = null
    if k >= 1 and k <= 6 then
        set q = I2R(k) / 6.
        call SetUnitX(Ink_U[i], Ink_X2[i] + (Ink_X[i] - Ink_X2[i]) * q)
        call SetUnitY(Ink_U[i], Ink_Y2[i] + (Ink_Y[i] - Ink_Y2[i]) * q)
        if k == 6 then
            set x = Ink_X[i]
            set y = Ink_Y[i]
            call SetUnitAnimationByIndex(Ink_U[i], 4 + GetRandomInt(0, 1))
            loop
                exitwhen j >= 4
                set a = (45. + 90. * I2R(j)) * bj_DEGTORAD
                call Lob_Garra(x + 60. * Ink_AFac[i] * Cos(a), y + 60. * Ink_AFac[i] * Sin(a), a * bj_RADTODEG + 90., 1.3 * Ink_AFac[i])
                set j = j + 1
            endloop
            call Cop_Opc()
            call Ink_Area(i, x, y, 250., 700.)
            if Ink_Fase[i] < 0 then
                // Jefe: el doble de zarpazos.
                call Cop_Opc()
                call Ink_Area(i, x, y, 250., 700.)
                set Ink_Fase[i] = -Ink_Fase[i]
            endif
            call Lob_Sangre(Ink_P[i], x, y)
            set Ink_X2[i] = x
            set Ink_Y2[i] = y
        endif
        return false
    endif
    if k < 20 then
        return false
    endif
    set Ink_D[i] = I2R(Ink_K[i])
    if IAbsBJ(Ink_Fase[i]) >= 8 or Lob_Presa(i, Ink_X2[i], Ink_Y2[i], 900. * Ink_AFac[i]) == null then
        set Ink_S[i] = 1.
        call SetUnitAnimationByIndex(Ink_U[i], 7)
        return false
    endif
    call GroupAddUnit(Ink_G[i], Sld_Ult)
    set Ink_X[i] = GetUnitX(Sld_Ult)
    set Ink_Y[i] = GetUnitY(Sld_Ult)
    set Ink_Fase[i] = IAbsBJ(Ink_Fase[i]) + 1
    if Sld_Ult == DevJefe or Sld_Ult == DevJefeB then
        set Ink_Fase[i] = -Ink_Fase[i]
    endif
    call SetUnitFacing(Ink_U[i], Atan2(Ink_Y[i] - Ink_Y2[i], Ink_X[i] - Ink_X2[i]) * bj_RADTODEG)
    call SetUnitAnimationByIndex(Ink_U[i], 7)
    call Son_3D("Units\\Critters\\Wolf\\Wolf" + I2S(GetRandomInt(1, 2)) + ".wav", Ink_X2[i], Ink_Y2[i], 90, "SpellsEAX", Player(Ink_P[i]))
    return false
endfunction

function Lob_Paso takes integer i returns boolean
    local integer t = Ink_T[i]
    if t == 25 then
        return Lob_PasoEmb(i)
    elseif t == 26 then
        return Lob_PasoAbanico(i)
    elseif t == 27 then
        return Lob_PasoEspalda(i)
    endif
    return Lob_PasoCaza(i)
endfunction

// ------------------------------------------------------------------------ Yetix
function Ytx_Nova takes integer p, real x, real y, real s returns nothing
    call Fnx_Efe("Abilities\\Spells\\Undead\\FrostNova\\FrostNovaTarget.mdl", x, y, 0., s, 20)
    call Son_3D("Abilities\\Spells\\Undead\\FrostNova\\FrostNovaTarget1.wav", x, y, 110, "SpellsEAX", Player(p))
endfunction

// Escarcha: bola en arco (cumbre 450) de (X2, Y2) a (X, Y) en D pasos; al caer, 600 a 400 y congela 1,5 s.
function Ytx_PasoBola takes integer i returns boolean
    local real q = I2R(Ink_K[i]) / Ink_D[i]
    if q < 1. then
        call SetUnitX(Ink_U[i], Ink_X2[i] + (Ink_X[i] - Ink_X2[i]) * q)
        call SetUnitY(Ink_U[i], Ink_Y2[i] + (Ink_Y[i] - Ink_Y2[i]) * q)
        call SetUnitFlyHeight(Ink_U[i], 70. * (1. - q) + 30. * q + 1800. * q * (1. - q), 0.)
        return false
    endif
    call Ytx_Nova(Ink_P[i], Ink_X[i], Ink_Y[i], 1.4 * Ink_AFac[i])
    call Lyx_Golpe(Ink_P[i], Ink_Fac[i], Ink_AFac[i], Ink_X[i], Ink_Y[i], 400., 600., 1.5, null)
    return true
endfunction

// Rayo glacial: recorre 1000 en 0,45 s; 500 una vez a cada enemigo a 120, congela 2 s y le clava un fragmento.
function Ytx_PasoRayo takes integer i returns boolean
    local real d = 1000. * Ink_AFac[i] * RMinBJ(1., I2R(Ink_K[i]) / 15.)
    local real x = Ink_X2[i] + d * Cos(Ink_A[i])
    local real y = Ink_Y2[i] + d * Sin(Ink_A[i])
    call SetUnitX(Ink_U[i], x)
    call SetUnitY(Ink_U[i], y)
    set Lyx_PzId = 'hYk3'
    set Lyx_PzN = 99
    set Lyx_PzS = 1.
    set Lyx_PzK = 12
    if Lyx_Golpe(Ink_P[i], Ink_Fac[i], Ink_AFac[i], x, y, 120., 500., 2., Ink_G[i]) > 0 then
        call Son_3D("Abilities\\Spells\\Other\\FrostBolt\\FrostBoltHit1.wav", x, y, 90, "SpellsEAX", Player(Ink_P[i]))
    endif
    return Ink_K[i] >= 15
endfunction

// Muñeco (Fase 0) o Señuelo (Fase 1): provoca cada 1 s a S durante D pasos; al acabar estalla y congela.
function Ytx_PasoMuneco takes integer i returns boolean
    local real x = Ink_X[i]
    local real y = Ink_Y[i]
    if I2R(Ink_K[i]) < Ink_D[i] then
        if ModuloInteger(Ink_K[i], 33) == 1 then
            call Cop_Provocar(Ink_P[i], x, y, Ink_S[i] * Ink_AFac[i])
            if Ink_Fase[i] == 0 or Ink_K[i] == 1 then
                call Son_3D("war3mapImported\\YtxKcharte.wav", x, y, 110 - 30 * Ink_Fase[i], "SpellsEAX", Player(Ink_P[i]))
            endif
        endif
        return false
    endif
    call SetUnitAnimationByIndex(Ink_U[i], 5)
    if Ink_Fase[i] == 0 then
        call Ytx_Nova(Ink_P[i], x, y, 3. * Ink_AFac[i])
        set Lyx_PzId = 'hYk2'
        set Lyx_PzN = 12
        set Lyx_PzS = 1.
        set Lyx_PzK = 25
        call Lyx_Golpe(Ink_P[i], Ink_Fac[i], Ink_AFac[i], x, y, 1000., 800., 2.5, null)
    else
        call Ytx_Nova(Ink_P[i], x, y, 1.4 * Ink_AFac[i])
        call Lyx_Golpe(Ink_P[i], Ink_Fac[i], Ink_AFac[i], x, y, 400., 500., 1.5, null)
    endif
    return true
endfunction

// Era de hielo: 8 s; cada 0,21 s cae la lluvia de escarcha en un punto al azar a 900 (golpe a los 0,45 s: 300 a 200
// y aturde 0,5 s). Al final, anillo de 12 fragmentos y 1000 a 900 con 3 s de congelación.
function Ytx_PasoEra takes integer i returns boolean
    local real a
    local real r
    local real x
    local real y
    local integer j
    local integer k = 0
    if Ink_K[i] >= 267 then
        set r = 800. * Ink_AFac[i]
        loop
            exitwhen k >= 12
            set a = I2R(k) * 30. * bj_DEGTORAD
            call Ink_Pieza('hYk3', Ink_X[i] + r * Cos(a), Ink_Y[i] + r * Sin(a), 0., a * bj_RADTODEG, 1.5, 1., 255, 255, 255, 12)
            call SetUnitAnimationByIndex(Ink_Ult, 0)
            set k = k + 1
        endloop
        call Ytx_Nova(Ink_P[i], Ink_X[i], Ink_Y[i], 3. * Ink_AFac[i])
        call Lyx_Golpe(Ink_P[i], Ink_Fac[i], Ink_AFac[i], Ink_X[i], Ink_Y[i], 900., 1000., 3., null)
        call SetUnitVertexColor(Ink_U[i], 150, 200, 255, 0)
        return true
    endif
    if ModuloInteger(Ink_K[i], 7) != 1 then
        return false
    endif
    set a = GetRandomReal(0., 2. * bj_PI)
    set r = 900. * Ink_AFac[i] * SquareRoot(GetRandomReal(0., 1.))
    set x = Ink_X[i] + r * Cos(a)
    set y = Ink_Y[i] + r * Sin(a)
    if not Cop_Dentro(x, y) then
        return false
    endif
    call Ink_Pieza('hYk2', x, y, 0., GetRandomReal(0., 360.), Ink_AFac[i], 1., 255, 255, 255, 25)
    call SetUnitAnimationByIndex(Ink_Ult, 0)
    set Cop_Fac = Ink_Fac[i]
    set Cop_AFac = Ink_AFac[i]
    set j = Ink_Nueva(34, Ink_P[i], x, y)
    if ModuloInteger(Ink_K[i], 21) == 1 then
        call Son_3D("Abilities\\Spells\\Human\\Blizzard\\BlizzardTarget" + I2S(GetRandomInt(1, 3)) + ".wav", x, y, 80, "SpellsEAX", Player(Ink_P[i]))
    endif
    return false
endfunction

function Ytx_Paso takes integer i returns boolean
    local integer t = Ink_T[i]
    if t == 30 then
        return Ytx_PasoBola(i)
    elseif t == 31 then
        return Ytx_PasoRayo(i)
    elseif t == 32 then
        return Ytx_PasoMuneco(i)
    elseif t == 33 then
        return Ytx_PasoEra(i)
    endif
    // 34: golpe de la lluvia de escarcha.
    if Ink_K[i] < 15 then
        return false
    endif
    call Lyx_Golpe(Ink_P[i], Ink_Fac[i], Ink_AFac[i], Ink_X[i], Ink_Y[i], 200., 300., 0.5, null)
    return true
endfunction
''')

# ---------------------------------------------------------------- botones y pasivas (antes de Prc_Golpe)
antes_funcion('Prc_Golpe', r'''// ======================================================================== v29e: Lob y Yetix, botones y pasivas
// Copia de Lob que corre de (hx, hy) a (x, y): Embestida (f 0) o Manada (f 1).
function Lob_Carga takes integer p, real hx, real hy, real x, real y, integer f returns nothing
    local real d = SquareRoot((x - hx) * (x - hx) + (y - hy) * (y - hy))
    local integer i = Ink_Nueva(25, p, x, y)
    if i < 0 then
        return
    endif
    set Ink_X2[i] = hx
    set Ink_Y2[i] = hy
    set Ink_A[i] = Atan2(y - hy, x - hx)
    set Ink_D[i] = RMaxBJ(4., d / 750. * 12.)
    set Ink_Fase[i] = f
    set Ink_U[i] = Ink_Pieza('hLk2', hx, hy, 0., Ink_A[i] * bj_RADTODEG, 1., 1.5, 255, 90, 90, 0)
    call SetUnitVertexColor(Ink_U[i], 255, 90, 90, 170)
    call SetUnitAnimationByIndex(Ink_U[i], 7)
    call Son_3D("Units\\Critters\\Wolf\\Wolf" + I2S(GetRandomInt(1, 2)) + ".wav", hx, hy, 100, "SpellsEAX", Player(p))
endfunction

function Lob_BotQ takes nothing returns nothing
    local integer p = Cop_Inicio()
    if p < 0 then
        return
    endif
    call Cop_Punto(150., 750.)
    call Lob_Carga(p, Cop_HX, Cop_HY, Cop_PX, Cop_PY, 0)
    call Ink_Arrancar()
endfunction

function Lob_BotW takes nothing returns nothing
    local integer p = Cop_Inicio()
    local integer i
    if p < 0 then
        return
    endif
    set i = Ink_Nueva(26, p, Cop_HX, Cop_HY)
    if i >= 0 then
        set Ink_A[i] = Cop_LA
        set Ink_G[i] = CreateGroup()
        call Son_3D("Units\\Critters\\Wolf\\Wolf1.wav", Cop_HX, Cop_HY, 100, "SpellsEAX", Player(p))
    endif
    call Ink_Arrancar()
endfunction

function Lob_BotE takes nothing returns nothing
    local integer p = Cop_Inicio()
    local real ahora = TimerGetElapsed(s__RapidPair_clock)
    local integer i
    if p < 0 then
        return
    endif
    // Capas: cada uso antes de 6 s suma una (hasta 3).
    if ahora - Lob_ETiempo[p] <= 6. and Lob_ECapa[p] > 0 then
        set Lob_ECapa[p] = IMinBJ(3, Lob_ECapa[p] + 1)
    else
        set Lob_ECapa[p] = 1
    endif
    set Lob_ETiempo[p] = ahora
    set i = Ink_Nueva(27, p, Cop_HX, Cop_HY)
    if i >= 0 then
        set Ink_A[i] = Cop_LA
        set Ink_Fase[i] = Lob_ECapa[p]
    endif
    call Ink_Arrancar()
endfunction

function Lob_BotR takes nothing returns nothing
    local integer p = Cop_Inicio()
    local integer i
    if p < 0 then
        return
    endif
    call Cop_Punto(150., 1200.)
    set i = Ink_Nueva(28, p, Cop_PX, Cop_PY)
    if i >= 0 then
        // La copia sale de Lob; la primera presa se busca alrededor del punto (si no, alrededor de Lob).
        set Ink_X2[i] = Cop_HX
        set Ink_Y2[i] = Cop_HY
        set Ink_G[i] = CreateGroup()
        set Ink_U[i] = Ink_Pieza('hLk2', Cop_HX, Cop_HY, 0., Cop_LA * bj_RADTODEG, 1., 1.5, 255, 90, 90, 0)
        call SetUnitVertexColor(Ink_U[i], 255, 90, 90, 190)
        call SetUnitAnimationByIndex(Ink_U[i], 7)
        call Son_3D("Units\\Critters\\Wolf\\Wolf2.wav", Cop_HX, Cop_HY, 120, "SpellsEAX", Player(p))
        if Lob_Presa(i, Cop_PX, Cop_PY, 900. * Ink_AFac[i]) == null then
            call Lob_Presa(i, Cop_HX, Cop_HY, 900. * Ink_AFac[i])
        endif
        if Sld_Ult == null then
            // Sin presa: vuelve enseguida.
            set Ink_S[i] = 1.
        else
            call GroupAddUnit(Ink_G[i], Sld_Ult)
            set Ink_X[i] = GetUnitX(Sld_Ult)
            set Ink_Y[i] = GetUnitY(Sld_Ult)
            set Ink_Fase[i] = 1
            if Sld_Ult == DevJefe or Sld_Ult == DevJefeB then
                set Ink_Fase[i] = -1
            endif
            call SetUnitFacing(Ink_U[i], Atan2(Ink_Y[i] - Cop_HY, Ink_X[i] - Cop_HX) * bj_RADTODEG)
        endif
    endif
    call Ink_Arrancar()
endfunction

function Lob_Pasivas takes integer p, unit b returns nothing
    local real ahora = TimerGetElapsed(s__RapidPair_clock)
    local unit h = Game_Hero[p]
    local real c = RMaxBJ(0.04, RMinBJ(0.25, 0.25 * Arm_Int[Arm_W(p)]))
    local real x = GetUnitX(b)
    local real y = GetUnitY(b)
    local real a = Atan2(y - GetUnitY(h), x - GetUnitX(h))
    // Desgarro: a la quinta marca, zarpazo grande (600 a 250) y cura el 3 % de la vida máxima por el factor.
    if Tec_Niv[p * 200 + 52] > 0 and Lyx_Marca(p, b, 0) >= 5 then
        set Mrk_N[Mrk_Ult] = 0
        set Cop_Fac = Tec_FacAb(p, 'ALqD')
        call Cop_Opc()
        call Cop_Area(p, null, 0., x, y, 250., 600.)
        call Lob_Garra(x, y, a * bj_RADTODEG + 45., 2.2 * Cop_AFac)
        call Lob_Sangre(p, x, y)
        call SetWidgetLife(h, GetWidgetLife(h) + RMaxBJ(0.01, 0.03 * Cop_Fac) * GetUnitState(h, UNIT_STATE_MAX_LIFE))
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\VampiricAura\\VampiricAuraTarget.mdl", h, "origin"))
    endif
    // Eco de garras: zarpazo detrás del blanco (300 a 200), como mucho cada 1 s.
    if Tec_Niv[p * 200 + 53] > 0 and ahora >= Lob_EcoCd[p] and GetRandomReal(0., 1.) < c then
        set Lob_EcoCd[p] = ahora + 1.
        set Cop_Fac = Tec_FacAb(p, 'ALqE')
        set x = x + 100. * Cos(a)
        set y = y + 100. * Sin(a)
        call Cop_Opc()
        call Cop_Area(p, null, a, x, y, 200., 300.)
        call Lob_Garra(x, y, a * bj_RADTODEG + 90., 1.4 * Cop_AFac)
        call Lob_Sangre(p, x, y)
        set x = GetUnitX(b)
        set y = GetUnitY(b)
    endif
    // Manada: lobo fantasma que carga desde Lob hasta 300 más allá del blanco, como mucho cada 6 s.
    if Tec_Niv[p * 200 + 54] > 0 and ahora >= Lob_ManCd[p] and GetRandomReal(0., 1.) < c / 2.5 then
        set Lob_ManCd[p] = ahora + 6.
        set Cop_Fac = Tec_FacAb(p, 'ALqM')
        call Lob_Carga(p, GetUnitX(h), GetUnitY(h), x + 300. * Cos(a), y + 300. * Sin(a), 1)
    endif
    set h = null
    call Ink_Arrancar()
endfunction

function Ytx_BotQ takes nothing returns nothing
    local integer p = Cop_Inicio()
    local integer i
    if p < 0 then
        return
    endif
    call Cop_Punto(150., 1100.)
    set i = Ink_Nueva(30, p, Cop_PX, Cop_PY)
    if i >= 0 then
        set Ink_X2[i] = Cop_HX
        set Ink_Y2[i] = Cop_HY
        set Ink_D[i] = RMinBJ(30., 12. + Cop_LD / 80.)
        set Ink_U[i] = Fnx_Dumi(Cop_HX, Cop_HY, 70., 1.3)
        call SetUnitFacing(Ink_U[i], Cop_LA * bj_RADTODEG)
        set Ink_E[i] = AddSpecialEffectTarget("Abilities\\Spells\\Undead\\FreezingBreath\\FreezingBreathMissile.mdl", Ink_U[i], "origin")
        call Son_3D("Abilities\\Spells\\Other\\FrostBolt\\FrostBoltLaunch1.wav", Cop_HX, Cop_HY, 100, "SpellsEAX", Player(p))
    endif
    call Ink_Arrancar()
endfunction

function Ytx_BotW takes nothing returns nothing
    local integer p = Cop_Inicio()
    local integer i
    if p < 0 then
        return
    endif
    set i = Ink_Nueva(31, p, Cop_HX, Cop_HY)
    if i >= 0 then
        set Ink_A[i] = Cop_LA
        set Ink_G[i] = CreateGroup()
        set Ink_U[i] = Fnx_Dumi(Cop_HX, Cop_HY, 70., 1.6)
        call SetUnitFacing(Ink_U[i], Cop_LA * bj_RADTODEG)
        set Ink_E[i] = AddSpecialEffectTarget("war3mapImported\\YtxRayo.mdl", Ink_U[i], "origin")
        call Son_3D("Abilities\\Spells\\Other\\FrostBolt\\FrostBoltLaunch1.wav", Cop_HX, Cop_HY, 120, "SpellsEAX", Player(p))
    endif
    call Ink_Arrancar()
endfunction

// Muñeco (f 0: pingüino ×4/3, 5,5 s a 750) o Señuelo (f 1: del tamaño de Yetix, 3 s a 600).
function Ytx_Muneco takes integer p, real x, real y, real a, integer f returns nothing
    local integer i = Ink_Nueva(32, p, x, y)
    if i < 0 then
        return
    endif
    set Ink_Fase[i] = f
    if f == 0 then
        set Ink_D[i] = 183.
        set Ink_S[i] = 750.
        set Ink_U[i] = Ink_Pieza('hYk1', x, y, 0., a, 4. / 3., 1., 200, 230, 255, 0)
    else
        set Ink_D[i] = 100.
        set Ink_S[i] = 600.
        set Ink_U[i] = Ink_Pieza('hYk1', x, y, 0., a, 1., 1., 160, 210, 255, 0)
        call SetUnitVertexColor(Ink_U[i], 160, 210, 255, 200)
    endif
    call SetUnitAnimationByIndex(Ink_U[i], 0)
endfunction

function Ytx_BotE takes nothing returns nothing
    local integer p = Cop_Inicio()
    if p < 0 then
        return
    endif
    call Cop_Punto(150., 800.)
    call Ytx_Muneco(p, Cop_PX, Cop_PY, Cop_LA * bj_RADTODEG + 180., 0)
    call Ink_Arrancar()
endfunction

function Ytx_BotR takes nothing returns nothing
    local integer p = Cop_Inicio()
    local integer i
    if p < 0 then
        return
    endif
    call Cop_Punto(150., 1200.)
    set i = Ink_Nueva(33, p, Cop_PX, Cop_PY)
    if i >= 0 then
        set Ink_U[i] = Ink_Pieza('hYk1', Cop_PX, Cop_PY, 0., Cop_LA * bj_RADTODEG + 180., 1., 1., 150, 200, 255, 0)
        call SetUnitVertexColor(Ink_U[i], 150, 200, 255, 190)
        call SetUnitAnimationByIndex(Ink_U[i], 0)
        call Son_3D("war3mapImported\\YtxKcharte.wav", Cop_PX, Cop_PY, 120, "SpellsEAX", Player(p))
    endif
    call Ink_Arrancar()
endfunction

function Ytx_Pasivas takes integer p, unit b returns nothing
    local real ahora = TimerGetElapsed(s__RapidPair_clock)
    local unit h = Game_Hero[p]
    local real c = RMaxBJ(0.04, RMinBJ(0.25, 0.25 * Arm_Int[Arm_W(p)]))
    local real x = GetUnitX(b)
    local real y = GetUnitY(b)
    local real a = Atan2(y - GetUnitY(h), x - GetUnitX(h))
    local integer k = 1
    // Congelación: a la quinta marca, congela 1,5 s.
    if Tec_Niv[p * 200 + 59] > 0 and Lyx_Marca(p, b, 1) >= 5 then
        set Mrk_N[Mrk_Ult] = 0
        call Ytx_Congelar(b, 1.5)
        call Son_3D("Abilities\\Spells\\Undead\\FreezingBreath\\FreezingBreathTarget1.wav", x, y, 90, "SpellsEAX", Player(p))
    endif
    // Fragmentos: 3 fragmentos detrás del blanco a 150, 250 y 350 (250 a 150 cada uno), como mucho cada 1 s.
    if Tec_Niv[p * 200 + 60] > 0 and ahora >= Ytx_FrgCd[p] and GetRandomReal(0., 1.) < c then
        set Ytx_FrgCd[p] = ahora + 1.
        set Cop_Fac = Tec_FacAb(p, 'AYqF')
        loop
            exitwhen k > 3
            call Ink_Pieza('hYk3', x + (50. + 100. * I2R(k)) * Cos(a), y + (50. + 100. * I2R(k)) * Sin(a), 0., a * bj_RADTODEG, Cop_AFac, 1., 255, 255, 255, 12)
            call SetUnitAnimationByIndex(Ink_Ult, 0)
            call Lyx_Golpe(p, Cop_Fac, Cop_AFac, x + (50. + 100. * I2R(k)) * Cos(a), y + (50. + 100. * I2R(k)) * Sin(a), 150., 250., 0., null)
            set k = k + 1
        endloop
        call Son_3D("Abilities\\Spells\\Other\\FrostBolt\\FrostBoltHit1.wav", x, y, 80, "SpellsEAX", Player(p))
    endif
    // Ventisca: nova de hielo en el blanco (400 a 300, congela 1 s), como mucho cada 4 s.
    if Tec_Niv[p * 200 + 61] > 0 and ahora >= Ytx_VenCd[p] and GetRandomReal(0., 1.) < c / 2.5 then
        set Ytx_VenCd[p] = ahora + 4.
        set Cop_Fac = Tec_FacAb(p, 'AYqV')
        call Ytx_Nova(p, x, y, 1.1 * Cop_AFac)
        call Lyx_Golpe(p, Cop_Fac, Cop_AFac, x, y, 300., 400., 1., null)
    endif
    // Señuelo: pingüino junto a Yetix hacia el blanco; provoca 3 s a 600 y estalla (500 a 400, congela 1,5 s).
    if Tec_Niv[p * 200 + 62] > 0 and ahora >= Ytx_SenCd[p] and GetRandomReal(0., 1.) < c / 3. then
        set Ytx_SenCd[p] = ahora + 10.
        set Cop_Fac = Tec_FacAb(p, 'AYqS')
        call Ytx_Muneco(p, GetUnitX(h) + 150. * Cos(a), GetUnitY(h) + 150. * Sin(a), a * bj_RADTODEG, 1)
    endif
    set h = null
    call Ink_Arrancar()
endfunction
''')

src = src.replace('\n', '\r\n')
assert src.count('v29e') >= 20, src.count('v29e')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v29e listo')
