#!/usr/bin/env python3
"""v26a (27/11/2026), sobre v25z: zona militar (Toys) con no-muertos y los pingüinos de Yetix (plan
Proyect/docs/planes/devmission-zona-militar.md).

Leon: "como contiene dos apartados vamos hacer dos waves ahi con dialogo, en la primera muertos vivientes y la segundo
agregaremos a los pinguinos". Tras Village Protectors siguen dos escenarios del flujo de siempre (Etapa_Montar):
- 4, el campo de Toys: no-muertos (raza 2, ya existe). 5, la base amurallada: pingüinos (raza 8, nueva). Cada uno con
  su diálogo de 14 mensajes, READY, oleada Rush, tienda y descanso. El 5 es ahora el último (Esc_Final, epílogo).
- El Pozo del Sol se dora al acabar VP (antes al acabar la partida); la victoria sigue tras el epílogo.
- Raza 8 como v25r.py con la 7: rangos, nombre, máscaras (élites y jefes con las suyas), barras, círculo de impacto,
  IA y medidas de la presentación. La precarga de tipos y presentaciones cubre los seis escenarios (antes 0-2).
- Puntos de los escenarios 4 y 5 generados por puntos_toys_v26a.py (Leon no los ha marcado).
- Diálogo: los 98 mensajes superan los 8190 prefijos de un juego de datos. El primero (v25x, páginas 0-69) queda; el
  segundo (campo 0-13, base 14-27 y epílogo nuevo 28-41) se carga encima al llegar a la zona militar (Dlg_Datos). Las
  voces de ese juego van en las páginas 70-111 de Dlg_VozArchivo.
Uso: v26a.py ENTRADA.j SALIDA.j MEDIDAS_JSON RAZAS_JSON PUNTOS_JSON DIALOGUEDATA_V26A.j DIALOGUEDATA_V25X.j
"""
import json
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
medidas = json.loads(Path(sys.argv[3]).read_text())
razas = json.loads(Path(sys.argv[4]).read_text())
puntos = json.loads(Path(sys.argv[5]).read_text())
genB = Path(sys.argv[6]).read_text('utf-8')
genA = Path(sys.argv[7]).read_text('utf-8')
U = lambda s: s.encode('utf-8').decode('latin-1')
r8 = razas['razas']['8']
f1 = lambda v: f'{float(v):.1f}'


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


# ---------- 1. Raza 8, los pingüinos (como v25r.py) ----------
cambia('d >= 0 and d < 8 * 256 and', 'd >= 0 and d < 9 * 256 and', 3)
cambia('''    elseif Raza == 7 then
        return "Demonios"
    endif
''', f'''    elseif Raza == 7 then
        return "Demonios"
    elseif Raza == 8 then
        return "{r8['nombre']}"
    endif
''')
cambia('''    elseif Raza == 7 then
        return "Las Banshees"
    endif
''', f'''    elseif Raza == 7 then
        return "Las Banshees"
    elseif Raza == 8 then
        return "{r8['plural4']}"
    endif
''')
cambia('''    elseif Raza == 7 then
        set m = 986
    endif
''', f'''    elseif Raza == 7 then
        set m = 986
    elseif Raza == 8 then
        set m = {r8['mascara']}
    endif
''')
for suf, m7, m8 in (('E', 74, r8['mascaraE']), ('J', 116, r8['mascaraJ'])):
    cambia(f'''function Raza_Distancia{suf} takes integer k returns boolean
    local integer m = {m7}
    local integer i = 0
    if Raza != 7 then
        return Raza_Distancia(k)
    endif
''', f'''function Raza_Distancia{suf} takes integer k returns boolean
    local integer m = {m7}
    local integer i = 0
    // v26a: y los pingüinos (8), con la suya.
    if Raza == 8 then
        set m = {m8}
    elseif Raza != 7 then
        return Raza_Distancia(k)
    endif
''')
i = src.index('function Raza_Barras takes nothing returns nothing\n')
f = src.index('endfunction\n', i)
assert len(razas['barras']) == 29 and all(rid[2] == '8' for rid in razas['barras'])
src = src[:f] + U('    // v26a: los pingüinos (8).\n' + ''.join(
    f"    call SaveReal(Barras_HT, 1, '{rid}', {float(v)})\n" for rid, v in razas['barras'].items())) + src[f:]
reg = dict((a, (b, c)) for a, b, c in re.findall(
    r"call s__UnitHitShape_register\('(\w{4})' , ([\d.]+) , ([\d.]+)\)", src))
ult = "        call s__UnitHitShape_register('zj79' , "
assert src.count(ult) == 1 and not any(k[2] == '8' and k[:2] in ('zc', 'ze', 'zj') for k in reg)
i = src.index(ult)
f = src.index('\n', i) + 1
assert len(razas['golpe']) == 29
src = src[:f] + '        // v26a: los pinguinos.\n' + ''.join(
    f"        call s__UnitHitShape_register('{rid}' , {sel} , {reg[slot][1]})\n"
    for rid, (sel, slot) in razas['golpe'].items()) + src[f:]
cambia('''    // v24j: y las nagas (5) y los peruanos (6). v25r: y los demonios (7).
    set k = 0
    loop
        exitwhen k > 79
''', '''    // v24j: y las nagas (5) y los peruanos (6). v25r: y los demonios (7). v26a: y los pingüinos (8).
    set k = 0
    loop
        exitwhen k > 89
''')
txt = '    elseif JefePres_Raza == 8 then\n'
for n in range(1, 11):
    m = medidas[f'8{n - 1}']
    txt += (f"        set JefePres_Escala[{n}] = {m['escala']:.4f}\n        set JefePres_OX[{n}] = {m['ox']:.1f}\n"
            f"        set JefePres_OY[{n}] = {m['oy']:.1f}\n")
i = src.index('function JefePres_Medidas takes nothing returns nothing\n')
f = src.index('endfunction\n', i)
cuerpo = src[i:f]
assert cuerpo.count('    elseif JefePres_Raza == 7 then\n') == 1 and cuerpo.endswith('    endif\n')
src = src[:f - len('    endif\n')] + txt + src[f - len('    endif\n'):]

# ---------- 2. Escenarios 4 (campo, no-muertos) y 5 (base de Yetix, pingüinos) ----------
cambia('''    elseif e == 3 then
        return 7
    endif
    return 0
''', '''    elseif e == 3 then
        return 7
    elseif e == 4 then
        return 2
    elseif e == 5 then
        return 8
    endif
    return 0
''')
cambia('''    // Tipos de las oleadas: normales, élites y jefes. v24j: de las tres razas de los escenarios.
    loop
        exitwhen e > 2
''', '''    // Tipos de las oleadas: normales, élites y jefes. v24j: de las tres razas de los escenarios. v26a: de los seis.
    loop
        exitwhen e > 5
''')
cambia('''    // v23j: los de la raza de la partida. v24j: de las tres razas, también la élite-jefe (0).
    set e = 0
    loop
        exitwhen e > 2
''', '''    // v23j: los de la raza de la partida. v24j: de las tres razas, también la élite-jefe (0). v26a: de los seis.
    set e = 0
    loop
        exitwhen e > 5
''')


def grad(i, n):
    t = 1 - abs(2 * i / (n - 1) - 1)
    a, b = (0x96, 0xcd, 0xff), (0xfa, 0xfd, 0xff)
    return ''.join('%02x' % round(x + (y - x) * t) for x, y in zip(a, b))


NOMBRES = {4: 'Zona Militar', 5: 'Base de Yetix'}
esc = []
for e in (4, 5):
    d = puntos[str(e)]
    nombre = NOMBRES[e]
    letras = nombre.replace(' ', '')
    nom, k = '', 0
    for c in nombre:
        if c == ' ':
            nom += ' '
        else:
            nom += f'|cff{grad(k, len(letras))}{c}|r'
            k += 1
    esc += [f'    // v26a: {nombre} (Toys, puntos de puntos_toys_v26a.py).',
            f'    set Esc_CX[{e}] = {f1(d["centro"][0])}', f'    set Esc_CY[{e}] = {f1(d["centro"][1])}']
    for p, (x, y) in enumerate(d['inicio']):
        esc += [f'    set Esc_SX[{e * 8 + p}] = {f1(x)}', f'    set Esc_SY[{e * 8 + p}] = {f1(y)}']
    esc += [f'    set Esc_TiendaN[{e}] = {len(d["tienda"])}', f'    set Esc_RecN[{e}] = {len(d["municion"])}']
    for i in range(4):
        esc += [f'    set Esc_Vis[{e * 4 + i}] = {f1(d["vision"][i])}', f'    set Esc_Cam[{e * 4 + i}] = {f1(d["camara"][i])}']
    esc += [f'    set Esc_Nom[{e}] = "{nom}"', f'    set Esc_NomW[{e}] = {f1(round(31.3 * len(nombre), 1))}']
cambia('''    set Esc_NomW[3] = 563.4
''', '''    set Esc_NomW[3] = 563.4
''' + '\n'.join(esc) + '\n')
tienda = ''
for e in (4, 5):
    d = puntos[str(e)]
    tienda += f'// v26a: {NOMBRES[e]}.\nfunction DevTienda_Datos{e} takes nothing returns nothing\n'
    for i, (x, y, fa) in enumerate(d['tienda']):
        tienda += f'    set DevTienda_X[{i}]={f1(x)}\n    set DevTienda_Y[{i}]={f1(y)}\n    set DevTienda_F[{i}]={f1(fa)}\n'
    for i, (x, y) in enumerate(d['municion']):
        tienda += f'    set Recarga_X[{i}]={f1(x)}\n    set Recarga_Y[{i}]={f1(y)}\n'
    tienda += 'endfunction\n\n'
cambia('''// v24c: los del escenario elegido.
function DevTienda_Datos takes nothing returns nothing
''', tienda + '''// v24c: los del escenario elegido.
function DevTienda_Datos takes nothing returns nothing
''')
cambia('''    else
        call DevTienda_Datos3()
    endif
''', '''    elseif Esc_Elegido == 3 then
        call DevTienda_Datos3()
    elseif Esc_Elegido == 4 then
        call DevTienda_Datos4()
    else
        call DevTienda_Datos5()
    endif
''')
marcas = ''
for e in (4, 5):
    d = puntos[str(e)]
    marcas += f'    // v26a: {NOMBRES[e]}.\n    function DevWave_Marcadores{e} takes nothing returns nothing\n'
    for i, (x, y) in enumerate(d['oleada']):
        marcas += f'        set DevWave_MarcaX[{i}] = {f1(x)}\n        set DevWave_MarcaY[{i}] = {f1(y)}\n'
    marcas += f'        set DevWave_Marcas = {len(d["oleada"])}\n    endfunction\n'
cambia('''    // v24c: los del escenario elegido (main con Gold Port; Title_Partida otra vez con el elegido).
    function DevWave_Marcadores takes nothing returns nothing
''', marcas + '''    // v24c: los del escenario elegido (main con Gold Port; Title_Partida otra vez con el elegido).
    function DevWave_Marcadores takes nothing returns nothing
''')
cambia('''        else
            call DevWave_Marcadores3()
        endif
''', '''        elseif Esc_Elegido == 3 then
            call DevWave_Marcadores3()
        elseif Esc_Elegido == 4 then
            call DevWave_Marcadores4()
        else
            call DevWave_Marcadores5()
        endif
''')
cambia('''    set Esc_Elegido = IMinBJ(3, Esc_Elegido + 1)
    set e = Esc_Elegido
    set Esc_Final = e >= 3
''', '''    // v26a: seis escenarios; el último, la base de Yetix. La zona militar usa el segundo juego de diálogo.
    set Esc_Elegido = IMinBJ(5, Esc_Elegido + 1)
    set e = Esc_Elegido
    set Esc_Final = e >= 5
    if e >= 4 then
        call Dlg_Datos(true)
    endif
''')
# Pozo del Sol: dorado al acabar VP (antes al acabar el último escenario).
cambia('''        if Ronda_Numero >= Ronda_TOTAL and not Esc_Final then
            set Etapa_Hechas = Etapa_Hechas + 1
''', '''        if Ronda_Numero >= Ronda_TOTAL and not Esc_Final then
            set Etapa_Hechas = Etapa_Hechas + 1
            // v26a: VP ya no es el último; su pozo se dora al acabarlo.
            if Esc_Elegido == 3 then
                call Pozo_Dorar()
            endif
''')
cambia('''        if Ronda_Numero >= Ronda_TOTAL and Esc_Final then
            // v25s: el Pozo del Sol vuelve a su color; la victoria espera 6 s (antes 2) para verlo.
            call Pozo_Dorar()
            // v25x:''', '''        if Ronda_Numero >= Ronda_TOTAL and Esc_Final then
            // v25s: el Pozo del Sol vuelve a su color (v26a: al acabar VP, en el bloque de arriba).
            // v25x:''')

# ---------- 3. Segundo juego de diálogo ----------
a = genB.index('globals\n')
b = genB.index('endglobals\n', a)
a0 = genA.index('globals\n')
b0 = genA.index('endglobals\n', a0)
gA = genA[a0:b0].replace(' constant integer DIALOGUE_COUNT = 70\n', '')
gB = genB[a:b].replace(' constant integer DIALOGUE_COUNT = 42\n', '')
assert gA == gB and gA.count('DIALOGUE_COUNT') == 0
assert genB[genB.index('function DialogueText takes'):genB.index('private function Load0 takes')] == \
    genA[genA.index('function DialogueText takes'):genA.index('private function Load0 takes')]
cargasA = dict(re.findall(r'^private function (Load\d+) takes nothing returns nothing\n(.*?)^endfunction\n', genA, re.M | re.S))
cargasB = re.findall(r'^private function (Load\d+) takes nothing returns nothing\n(.*?)^endfunction\n', genB, re.M | re.S)
assert [c for c, _ in cargasB] == ['Load%d' % i for i in range(len(cargasB))]
comunes = set(cargasA.values())
texto = [(c, cuerpo) for c, cuerpo in cargasB if cuerpo not in comunes]
# Las cargas comunes (métricas de glifos y reposo de los retratos) van al final y ya están en el j.
assert [c for c, _ in texto] == ['Load%d' % i for i in range(len(texto))] and len(cargasB) - len(texto) == 2
for _, cuerpo in texto:
    for nom in re.findall(r'^ set (\w+?)\[', cuerpo, re.M):
        assert re.fullmatch(r'Dialogue(Body\d+|Pause|X\d+|Y\d+|Start|Speaker|Left|Font|FrameWidth|FrameY|FrameX|'
                            r'FrameScale|NameX|NameY|HintX|HintY|R|G|B|End)', nom), nom
assert max(int(x) for x in re.findall(r'set DialogueBody0\[(\d+)\]', ''.join(c for _, c in texto))) < 8191


def corrige(t):
    """Palabras pegadas, como v25x.py (v24l.py): los trozos siguientes del mismo renglón tras uno que acaba en espacio se
    corren 0,0104 de pantalla (acumulado)."""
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


funcs = ''.join(f'function DialogueData2___{c} takes nothing returns nothing\n{cuerpo}endfunction\n' for c, cuerpo in texto)
funcs = corrige(funcs)
funcs += '// v26a: el segundo juego de diálogo (zona militar y epílogo) sobre los mismos arrays.\n'
funcs += 'function DialogueData2___Init takes nothing returns nothing\n' + ''.join(
    f' call ExecuteFunc("DialogueData2___{c}")\n' for c, _ in texto) + 'endfunction\n'
a = src.index('function DialogueData___Init takes nothing returns nothing\n')
b = src.index('endfunction\n', a) + len('endfunction\n')
src = src[:b] + U(funcs) + src[b:]
cambia('''integer Dlg_Hasta= 70
boolean Dlg_Epi= false
''', '''integer Dlg_Hasta= 70
boolean Dlg_Epi= false
// v26a: true con el segundo juego de diálogo cargado (zona militar 0-27 y epílogo 28-41).
boolean Dlg_Datos2= false
''')
cambia('''function Dlg_Abrir takes nothing returns nothing
    call DestroyTimer(GetExpiredTimer())
    // v24j: el del escenario elegido.
    set Dlg_Desde = IMinBJ(3, IMaxBJ(0, Esc_Elegido)) * 14
    if Dlg_Epi then
        set Dlg_Desde = 56
    endif
    set Dlg_Hasta = Dlg_Desde + 14
''', '''// v26a: carga el juego de diálogo pedido si no es el que está (los dos usan los mismos arrays).
function Dlg_Datos takes boolean dos returns nothing
    if dos == Dlg_Datos2 then
        return
    endif
    set Dlg_Datos2 = dos
    if dos then
        call ExecuteFunc("DialogueData2___Init")
    else
        call ExecuteFunc("DialogueData___Init")
    endif
endfunction

function Dlg_Abrir takes nothing returns nothing
    call DestroyTimer(GetExpiredTimer())
    // v24j: el del escenario elegido. v26a: la zona militar (4 y 5) y el epílogo, en el segundo juego.
    if Dlg_Epi or Esc_Elegido >= 4 then
        call Dlg_Datos(true)
        set Dlg_Desde = 28
        if not Dlg_Epi then
            set Dlg_Desde = IMinBJ(1, Esc_Elegido - 4) * 14
        endif
    else
        call Dlg_Datos(false)
        set Dlg_Desde = IMinBJ(3, IMaxBJ(0, Esc_Elegido)) * 14
    endif
    set Dlg_Hasta = Dlg_Desde + 14
''')
# Voces: el segundo juego en las páginas 70-111 (campo 70-83, base 84-97, epílogo 98-111). Tauren par, Cairne impar.
VOCES = {70: 'Tauren\\\\TaurenWhat2', 73: 'Cairne\\\\CairneWhat4', 76: 'Tauren\\\\TaurenPissed3', 78: 'Tauren\\\\TaurenWhat1',
         80: 'Tauren\\\\TaurenYes2', 83: 'Cairne\\\\CairneWarcry1',
         84: 'Tauren\\\\TaurenPissed4', 86: 'Tauren\\\\TaurenWhat3', 89: 'Cairne\\\\CairneWhat2', 92: 'Tauren\\\\TaurenYes1',
         95: 'Cairne\\\\CairneYes1', 97: 'Cairne\\\\CairneWarcry1',
         98: 'Tauren\\\\TaurenYes2', 101: 'Cairne\\\\CairneWhat3', 104: 'Tauren\\\\TaurenWhat2', 106: 'Tauren\\\\TaurenPissed2',
         111: 'Cairne\\\\CairneYes1'}
assert all((pg % 2 == 0) == v.startswith('Tauren') for pg, v in VOCES.items())
cambia('''function Dlg_VozArchivo takes integer pg returns string
    if pg == 0 then
''', '''function Dlg_VozArchivo takes integer pg returns string
    // v26a: las del segundo juego de diálogo, a partir de la 70.
    if Dlg_Datos2 then
        set pg = pg + 70
    endif
    if pg == 0 then
''')
cambia('''    elseif pg == 69 then
        return "Units\\\\Orc\\\\Cairne\\\\CairneYes1.wav"
    endif
    return ""
''', '''    elseif pg == 69 then
        return "Units\\\\Orc\\\\Cairne\\\\CairneYes1.wav"
''' + ''.join(f'''    elseif pg == {pg} then
        return "Units\\\\Orc\\\\{v}.wav"
''' for pg, v in VOCES.items()) + '''    endif
    return ""
''')
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v26a: raza 8; máscaras', r8['mascara'], r8['mascaraE'], r8['mascaraJ'], '; diálogo 2:', len(texto), 'cargas')
