#!/usr/bin/env python3
"""v26m (27/11/2026), sobre v26l: el terreno Zandalari como los dos últimos escenarios del Rush, y lore del templo.

Leon: "ahora importaremos este mapa, yo pondre los puntos, sera de momento el ultimo de nuestro modo rush ... desde el
inicio se hablara de ir a un templo que es ese ... ese terreno al igual que del toy tendra 2 tramos para 2 waves, nos
sobran los orcos y elfos sanguinarios verdad?".
- Escenario 7, Selva Zandalari (orcos, raza 3) y escenario 8, Templo Zandalari (elfos de sangre, raza 4), con el
  terreno de zandalari_v26m.py y los puntos provisionales de puntos-v26m.json (Leon pondrá los suyos).
- Orden: 0 1 2 3 6 4 5 7 8; Esc_Final sólo en el 8. Precarga de tipos de las 9 razas de escenario.
- Diálogo (dialogo_v26m): primer y segundo juego reescritos para hablar del templo desde el pantano; tercer juego
  nuevo (DialogueData3, Dlg_DatosTres): 0-13 selva, 14-27 templo, 28-41 epílogo final (el comienzo); voces 140-181.
- En la -prueba: entrada directa a la selva (7), que sigue al templo (8); registro lat/v26m-1.txt.
Uso: v26m.py ENTRADA_V26L.j SALIDA.j PUNTOS_V26M_JSON DIR_DIALOGO_V26M DIALOGUEDATA_V26K.j DIALOGUEDATA_V25X.j
"""
import json
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src
src = src.replace('\r\n', '\n')
puntos = json.loads(Path(sys.argv[3]).read_text())
DLG = Path(sys.argv[4])
gen = {k: (DLG / f'DialogueData-{k}.j').read_text('utf-8') for k in (1, 2, 3)}
genK = Path(sys.argv[5]).read_text('utf-8')
genA = Path(sys.argv[6]).read_text('utf-8')
U = lambda s: s.encode('utf-8').decode('latin-1')
f1 = lambda v: f'{float(v):.1f}'
prueba = 'function Reg takes string s returns nothing' in src


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


# ---------- 1. Primer juego de diálogo (como v25x.py: plano + corrige) ----------
def sub1(t, a, b):
    assert t.count(a) == 1, a
    return t.replace(a, b)


def plano(g, n):
    g = sub1(g, " constant integer DIALOGUE_LEFT_TYPE = 'dpa0'\n", " constant integer DIALOGUE_LEFT_TYPE = 'dca0'\n")
    g = sub1(g, ' constant integer DIALOGUE_LEFT_TALK = 3\n', ' constant integer DIALOGUE_LEFT_TALK = 1\n')
    g = sub1(g, ' constant integer DIALOGUE_LEFT_IDLE_COUNT = 3\n', ' constant integer DIALOGUE_LEFT_IDLE_COUNT = 1\n')
    g = sub1(g, ''' set DialogueLeftIdle[0] = 0
 set DialogueLeftIdleDuration[0] = 3.333000
 set DialogueLeftIdle[1] = 1
 set DialogueLeftIdleDuration[1] = 10.000000
 set DialogueLeftIdle[2] = 2
 set DialogueLeftIdleDuration[2] = 5.200000
''', ''' set DialogueLeftIdle[0] = 0
 set DialogueLeftIdleDuration[0] = 12.000000
''')
    assert f' constant integer DIALOGUE_COUNT = {n}\n' in g
    a = g.index('globals\n')
    b = g.index('endglobals\n', a)
    glob = '\n'.join(l.strip() for l in g[a + len('globals\n'):b].splitlines()) + '\n'
    a = g.index('function DialogueText takes')
    b = g.index('private function Init takes')
    funcs = g[a:b]
    cargas = re.findall(r'^private function (Load\d+) takes nothing returns nothing$', funcs, re.M)
    assert cargas == ['Load%d' % i for i in range(len(cargas))], cargas
    funcs = re.sub(r'^private function (Load\d+) ', r'function DialogueData___\1 ', funcs, flags=re.M)
    assert 'private' not in funcs
    init = 'function DialogueData___Init takes nothing returns nothing\n' + ''.join(
        ' call ExecuteFunc("DialogueData___%s")\n' % c for c in cargas) + 'endfunction\n'
    assert max(int(x) for x in re.findall(r'set DialogueBody0\[(\d+)\]', funcs)) < 8191
    return U(glob), U(funcs + init)


def corrige(t):
    """Palabras pegadas, como v25x.py: trozos siguientes del mismo renglón tras uno que acaba en espacio, +0,0104."""
    fin = {int(a): int(b) for a, b in re.findall(r'set DialogueEnd\[(\d+)\] = (\d+)', t)}
    cuerpo = {(int(a), int(b)): c for a, b, c in re.findall(r'set DialogueBody(\d+)\[(\d+)\] = "([^"]*)"', t)}
    ye = {(int(a), int(b)): c for a, b, c in re.findall(r'set DialogueY(\d+)\[(\d+)\] = (-?[\d.]+)', t)}
    mover = {}
    for pg, e in fin.items():
        acum = 0.
        for s in range(1, 12):
            if ye.get((s, pg)) != ye.get((s - 1, pg)):
                acum = 0.
                continue
            a, b = cuerpo.get((s - 1, e), ''), cuerpo.get((s, e), '')
            if a and b and a.endswith(' '):
                acum += 0.0104
            if acum:
                mover[(s, pg)] = acum

    def corre(m):
        s, pg, v = int(m.group(1)), int(m.group(2)), m.group(3)
        if (s, pg) not in mover:
            return m.group(0)
        return f'set DialogueX{s}[{pg}] = {float(v) + mover[(s, pg)]:.6f}'

    return re.sub(r'set DialogueX(\d+)\[(\d+)\] = (-?[\d.]+)', corre, t)


globA, funcsA = plano(genA, 70)
glob1, funcs1 = plano(gen[1], 70)
assert glob1 == globA
a = src.index('function DialogueText takes')
b = src.index('function DialogueData___Init takes nothing returns nothing\n')
b = src.index('endfunction\n', b) + len('endfunction\n')
assert src[a:b] == corrige(funcsA)
src = src[:a] + corrige(funcs1) + src[b:]

# ---------- 2. Segundo y tercer juego (como v26k.py) ----------
a0 = genA.index('globals\n')
gA = genA[a0:genA.index('endglobals\n', a0)].replace(' constant integer DIALOGUE_COUNT = 70\n', '')
cabA = genA[genA.index('function DialogueText takes'):genA.index('private function Load0 takes')]
comunes = set(cuerpo for _, cuerpo in re.findall(
    r'^private function (Load\d+) takes nothing returns nothing\n(.*?)^endfunction\n', genA, re.M | re.S))


def textos(g, n):
    a = g.index('globals\n')
    assert g[a:g.index('endglobals\n', a)].replace(f' constant integer DIALOGUE_COUNT = {n}\n', '') == gA
    assert g[g.index('function DialogueText takes'):g.index('private function Load0 takes')] == cabA
    cargas = re.findall(r'^private function (Load\d+) takes nothing returns nothing\n(.*?)^endfunction\n', g, re.M | re.S)
    assert [c for c, _ in cargas] == ['Load%d' % i for i in range(len(cargas))]
    texto = [(c, cuerpo) for c, cuerpo in cargas if cuerpo not in comunes]
    assert [c for c, _ in texto] == ['Load%d' % i for i in range(len(texto))] and len(cargas) - len(texto) == 2
    for _, cuerpo in texto:
        for nom in re.findall(r'^ set (\w+?)\[', cuerpo, re.M):
            assert re.fullmatch(r'Dialogue(Body\d+|Pause|X\d+|Y\d+|Start|Speaker|Left|Font|FrameWidth|FrameY|FrameX|'
                                r'FrameScale|NameX|NameY|HintX|HintY|R|G|B|End)', nom), nom
    assert max(int(x) for x in re.findall(r'set DialogueBody0\[(\d+)\]', ''.join(c for _, c in texto))) < 8191
    return texto


def funciones(texto, ver, que, pre='DialogueData2___', cual='segundo'):
    funcs = ''.join(f'function {pre}{c} takes nothing returns nothing\n{cuerpo}endfunction\n' for c, cuerpo in texto)
    funcs = corrige(funcs)
    funcs += f'// {ver}: el {cual} juego de diálogo ({que}) sobre los mismos arrays.\n'
    return funcs + f'function {pre}Init takes nothing returns nothing\n' + ''.join(
        f' call ExecuteFunc("{pre}{c}")\n' for c, _ in texto) + 'endfunction\n'


tK, t2, t3 = textos(genK, 56), textos(gen[2], 56), textos(gen[3], 42)
viejo2 = funciones(tK, 'v26k', 'base militar, campo de Yetix, epílogo y Costa del Caribe tras VP')
nuevo2 = funciones(t2, 'v26m', 'base militar, campo de Yetix, epílogo sin usar y Costa del Caribe, camino de Zandalar')
tres = funciones(t3, 'v26m', 'selva y templo Zandalari y epílogo final', 'DialogueData3___', 'tercer')
cambia(viejo2, nuevo2 + tres)
assert len(re.findall(r'^function DialogueData3___Load\d+ takes', src, re.M)) == len(t3)

cambia('boolean Dlg_Datos2= false\n', 'boolean Dlg_Datos2= false\n// v26m: tercer juego de diálogo cargado (selva, templo, epílogo final).\nboolean Dlg_Tres= false\n')
cambia('''function Dlg_Datos takes boolean dos returns nothing
    if dos == Dlg_Datos2 then
        return
    endif
    set Dlg_Datos2 = dos
''', '''function Dlg_Datos takes boolean dos returns nothing
    // v26m: también si estaba el tercero.
    if dos == Dlg_Datos2 and not Dlg_Tres then
        return
    endif
    set Dlg_Tres = false
    set Dlg_Datos2 = dos
''')
cambia('''function Dlg_Abrir takes nothing returns nothing
    call DestroyTimer(GetExpiredTimer())
''', '''// v26m: carga el tercer juego de diálogo (selva 0-13, templo 14-27, epílogo final 28-41).
function Dlg_DatosTres takes nothing returns nothing
    if Dlg_Tres then
        return
    endif
    set Dlg_Tres = true
    call ExecuteFunc("DialogueData3___Init")
endfunction

function Dlg_Abrir takes nothing returns nothing
    call DestroyTimer(GetExpiredTimer())
    // v26m: la selva (7), el templo (8) y el epílogo, que ahora va tras el templo, en el tercer juego.
    if Dlg_Epi or Esc_Elegido >= 7 then
        call Dlg_DatosTres()
        set Dlg_Desde = 28
        if not Dlg_Epi then
            set Dlg_Desde = (Esc_Elegido - 7) * 14
        endif
        set Dlg_Hasta = Dlg_Desde + 14
        call ConversationOpen()
        if not ConversationUI___Active then
            call Dlg_Fin()
        endif
        return
    endif
''')
cambia('''    if Dlg_Datos2 then
        set pg = pg + 70
    endif
''', '''    // v26m: las del tercero, a partir de la 140.
    if Dlg_Tres then
        set pg = pg + 140
    elseif Dlg_Datos2 then
        set pg = pg + 70
    endif
''')
VOZ = {0: 'Tauren\\\\TaurenWhat1', 2: 'Tauren\\\\TaurenPissed2', 5: 'Cairne\\\\CairneWhat2', 8: 'Tauren\\\\TaurenYes1',
       10: 'Tauren\\\\TaurenWhat3', 13: 'Cairne\\\\CairneWarcry1'}
voces = {}
for blq in range(3):
    for p, f in VOZ.items():
        voces[140 + blq * 14 + p] = f
voces[140 + 28 + 13] = 'Cairne\\\\CairneYes1'      # el epílogo cierra con calma
cambia('''    elseif pg == 125 then
        return "Units\\\\Orc\\\\Cairne\\\\CairneWarcry1.wav"
    endif
''', '''    elseif pg == 125 then
        return "Units\\\\Orc\\\\Cairne\\\\CairneWarcry1.wav"
    // v26m: tercer juego (selva 140-153, templo 154-167, epílogo 168-181).
''' + ''.join(f'    elseif pg == {k} then\n        return "Units\\\\Orc\\\\{v}.wav"\n' for k, v in sorted(voces.items()))
       + '    endif\n')


# ---------- 3. Escenarios 7 y 8 (como v26f.py) ----------
def grad(i, n):
    t = 1 - abs(2 * i / (n - 1) - 1)
    a, b = (0x96, 0xcd, 0xff), (0xfa, 0xfd, 0xff)
    return ''.join('%02x' % round(x + (y - x) * t) for x, y in zip(a, b))


def color(nombre):
    letras = nombre.replace(' ', '')
    nom, k = '', 0
    for c in nombre:
        if c == ' ':
            nom += ' '
        else:
            nom += f'|cff{grad(k, len(letras))}{c}|r'
            k += 1
    return nom


ESC = {7: ('Selva Zandalari', 3, 'orcos'), 8: ('Templo Zandalari', 4, 'elfos de sangre')}
esc, tiendas, marcas = [], '', ''
for E, (nombre, raza, quien) in ESC.items():
    d = puntos[str(E)]
    assert len(d['starts']) == 8 and len(d['wave']) >= 4 and len(d['shop']) >= 2 and len(d['ammo']) >= 1
    esc += [f'    // v26m: {nombre} (plantilla Zandalari, zandalari_v26m.py; puntos-v26m.json).',
            f'    set Esc_CX[{E}] = {f1(d["center"][0])}', f'    set Esc_CY[{E}] = {f1(d["center"][1])}']
    for p, (x, y) in enumerate(d['starts']):
        esc += [f'    set Esc_SX[{E * 8 + p}] = {f1(x)}', f'    set Esc_SY[{E * 8 + p}] = {f1(y)}']
    esc += [f'    set Esc_TiendaN[{E}] = {len(d["shop"])}', f'    set Esc_RecN[{E}] = {len(d["ammo"])}']
    for i in range(4):
        esc += [f'    set Esc_Vis[{E * 4 + i}] = {f1(d["vis"][i])}', f'    set Esc_Cam[{E * 4 + i}] = {f1(d["cam"][i])}']
    esc += [f'    set Esc_Nom[{E}] = "{color(nombre)}"', f'    set Esc_NomW[{E}] = {f1(round(31.3 * len(nombre), 1))}']
    tiendas += f'// v26m: {nombre}.\nfunction DevTienda_Datos{E} takes nothing returns nothing\n'
    for i, (x, y, fa) in enumerate(d['shop']):
        tiendas += f'    set DevTienda_X[{i}]={f1(x)}\n    set DevTienda_Y[{i}]={f1(y)}\n    set DevTienda_F[{i}]={f1(fa)}\n'
    for i, (x, y) in enumerate(d['ammo']):
        tiendas += f'    set Recarga_X[{i}]={f1(x)}\n    set Recarga_Y[{i}]={f1(y)}\n'
    tiendas += 'endfunction\n\n'
    marcas += f'    // v26m: {nombre}.\n    function DevWave_Marcadores{E} takes nothing returns nothing\n'
    for i, (x, y) in enumerate(d['wave']):
        marcas += f'        set DevWave_MarcaX[{i}] = {f1(x)}\n        set DevWave_MarcaY[{i}] = {f1(y)}\n'
    marcas += f'        set DevWave_Marcas = {len(d["wave"])}\n    endfunction\n'
cambia('    set Esc_NomW[6] = 500.8\n', '    set Esc_NomW[6] = 500.8\n' + '\n'.join(esc) + '\n')
cambia('function DevTienda_Datos5 takes nothing returns nothing\n', tiendas + 'function DevTienda_Datos5 takes nothing returns nothing\n')
cambia('''    elseif Esc_Elegido == 6 then
        call DevTienda_Datos6()
    else
''', '''    elseif Esc_Elegido == 6 then
        call DevTienda_Datos6()
    elseif Esc_Elegido == 7 then
        call DevTienda_Datos7()
    elseif Esc_Elegido == 8 then
        call DevTienda_Datos8()
    else
''')
cambia('    // v26b: Campo de Yetix.\n    function DevWave_Marcadores5 takes nothing returns nothing\n',
       marcas + '    // v26b: Campo de Yetix.\n    function DevWave_Marcadores5 takes nothing returns nothing\n')
cambia('''        elseif Esc_Elegido == 6 then
            call DevWave_Marcadores6()
        else
''', '''        elseif Esc_Elegido == 6 then
            call DevWave_Marcadores6()
        elseif Esc_Elegido == 7 then
            call DevWave_Marcadores7()
        elseif Esc_Elegido == 8 then
            call DevWave_Marcadores8()
        else
''')
cambia('''        // v26f: Costa del Caribe, Elfos de la noche.
        return 1
    endif
''', '''        // v26f: Costa del Caribe, Elfos de la noche.
        return 1
    elseif e == 7 then
        // v26m: Selva Zandalari, Orcos.
        return 3
    elseif e == 8 then
        // v26m: Templo Zandalari, Elfos sanguinarios.
        return 4
    endif
''')

# ---------- 4. Orden 0 1 2 3 6 4 5 7 8, precarga ----------
cambia('''    elseif Esc_Elegido == 6 then
        set Esc_Elegido = 4
    else
        set Esc_Elegido = IMinBJ(5, Esc_Elegido + 1)
    endif
''', '''    elseif Esc_Elegido == 6 then
        set Esc_Elegido = 4
    // v26m: tras el campo de Yetix (5), la selva (7) y el templo Zandalari (8), el final.
    elseif Esc_Elegido == 5 then
        set Esc_Elegido = 7
    else
        set Esc_Elegido = IMinBJ(8, Esc_Elegido + 1)
    endif
''')
cambia('    set Esc_Final = e == 5\n', '    set Esc_Final = e == 8\n')
cambia('''    if e >= 4 then
        call Dlg_Datos(true)
    endif
''', '''    if e >= 7 then
        call Dlg_DatosTres()
    elseif e >= 4 then
        call Dlg_Datos(true)
    endif
''')
cambia('        // v26k: también los elfos del escenario 6.\n        exitwhen e > 6\n',
       '        // v26k: también los elfos del escenario 6. v26m: orcos y elfos de sangre de 7 y 8.\n        exitwhen e > 8\n', 2)

# ---------- 5. -prueba ----------
if prueba:
    cambia('    set Esc_Elegido = 6\n    // v26k-prueba: el Caribe ya no es el final; sigue a la base militar.\n',
           '    set Esc_Elegido = 7\n    // v26m-prueba: directo a la selva Zandalari; sigue al templo (8), el final.\n')
    cambia('call PreloadGenEnd("lat\\\\v26l-1.txt")', 'call PreloadGenEnd("lat\\\\v26m-1.txt")')
    cambia('call Reg("inicio v26l-prueba")', 'call Reg("inicio v26m-prueba")')
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v26m: escenarios 7 y 8 Zandalari, orden 0 1 2 3 6 4 5 7 8, tres juegos de diálogo', '(prueba)' if prueba else '')
