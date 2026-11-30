#!/usr/bin/env python3
"""v26b (27/11/2026), sobre v26a: la zona militar al revés.

Leon: "inviertelo, la derecha sera primero, al completar la tanda de 10 pasamos a la otra que obviamente empezara con
su dialogo". Las razas siguen en su orden; cambian los sitios:
- Escenario 4, Base Militar: la base amurallada de la derecha (antes el 5), con los no-muertos (raza 2).
- Escenario 5, Campo de Yetix: el campo de la izquierda (antes el 4), con los pingüinos (raza 8); sigue siendo el último.
- Puntos, tienda, munición, visión, cámara y marcadores de oleada se cambian de escenario (mismo puntos-v26a.json).
- El segundo juego de diálogo se sustituye por el de dialogo_v26b (base 0-13, campo 14-27, epílogo de v26a 28-41).
Sólo cambia el j. Se reconstruye cada bloque de v26a con los mismos datos, se comprueba que está tal cual y se cambia.
Uso: v26b.py ENTRADA_V26A.j SALIDA.j PUNTOS_V26A_JSON DIALOGUEDATA_V26A.j DIALOGUEDATA_V26B.j DIALOGUEDATA_V25X.j
"""
import json
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
puntos = json.loads(Path(sys.argv[3]).read_text())
genB26a = Path(sys.argv[4]).read_text('utf-8')
genB26b = Path(sys.argv[5]).read_text('utf-8')
genA = Path(sys.argv[6]).read_text('utf-8')
U = lambda s: s.encode('utf-8').decode('latin-1')
f1 = lambda v: f'{float(v):.1f}'


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


def grad(i, n):
    t = 1 - abs(2 * i / (n - 1) - 1)
    a, b = (0x96, 0xcd, 0xff), (0xfa, 0xfd, 0xff)
    return ''.join('%02x' % round(x + (y - x) * t) for x, y in zip(a, b))


def nombre_color(nombre):
    letras = nombre.replace(' ', '')
    nom, k = '', 0
    for c in nombre:
        if c == ' ':
            nom += ' '
        else:
            nom += f'|cff{grad(k, len(letras))}{c}|r'
            k += 1
    return nom


def bloques(ver, nombres, zona, comentario):
    """Los tres bloques de escenario como los escribe v26a.py; zona[e] es la clave de puntos para el escenario e."""
    esc = []
    for e in (4, 5):
        d = puntos[zona[e]]
        nombre = nombres[e]
        esc += [f'    // {ver}: {nombre} ({comentario[e]}).',
                f'    set Esc_CX[{e}] = {f1(d["centro"][0])}', f'    set Esc_CY[{e}] = {f1(d["centro"][1])}']
        for p, (x, y) in enumerate(d['inicio']):
            esc += [f'    set Esc_SX[{e * 8 + p}] = {f1(x)}', f'    set Esc_SY[{e * 8 + p}] = {f1(y)}']
        esc += [f'    set Esc_TiendaN[{e}] = {len(d["tienda"])}', f'    set Esc_RecN[{e}] = {len(d["municion"])}']
        for i in range(4):
            esc += [f'    set Esc_Vis[{e * 4 + i}] = {f1(d["vision"][i])}', f'    set Esc_Cam[{e * 4 + i}] = {f1(d["camara"][i])}']
        esc += [f'    set Esc_Nom[{e}] = "{nombre_color(nombre)}"', f'    set Esc_NomW[{e}] = {f1(round(31.3 * len(nombre), 1))}']
    tienda = ''
    for e in (4, 5):
        d = puntos[zona[e]]
        tienda += f'// {ver}: {nombres[e]}.\nfunction DevTienda_Datos{e} takes nothing returns nothing\n'
        for i, (x, y, fa) in enumerate(d['tienda']):
            tienda += f'    set DevTienda_X[{i}]={f1(x)}\n    set DevTienda_Y[{i}]={f1(y)}\n    set DevTienda_F[{i}]={f1(fa)}\n'
        for i, (x, y) in enumerate(d['municion']):
            tienda += f'    set Recarga_X[{i}]={f1(x)}\n    set Recarga_Y[{i}]={f1(y)}\n'
        tienda += 'endfunction\n\n'
    marcas = ''
    for e in (4, 5):
        d = puntos[zona[e]]
        marcas += f'    // {ver}: {nombres[e]}.\n    function DevWave_Marcadores{e} takes nothing returns nothing\n'
        for i, (x, y) in enumerate(d['oleada']):
            marcas += f'        set DevWave_MarcaX[{i}] = {f1(x)}\n        set DevWave_MarcaY[{i}] = {f1(y)}\n'
        marcas += f'        set DevWave_Marcas = {len(d["oleada"])}\n    endfunction\n'
    return '\n'.join(esc) + '\n', tienda, marcas


# ---------- 1. Escenarios 4 y 5 cambiados de sitio ----------
viejos = bloques('v26a', {4: 'Zona Militar', 5: 'Base de Yetix'}, {4: '4', 5: '5'},
                 {4: 'Toys, puntos de puntos_toys_v26a.py', 5: 'Toys, puntos de puntos_toys_v26a.py'})
nuevos = bloques('v26b', {4: 'Base Militar', 5: 'Campo de Yetix'}, {4: '5', 5: '4'},
                 {4: 'Toys, la base de la derecha; antes el 5', 5: 'Toys, el campo de la izquierda; antes el 4'})
assert puntos['5']['centro'][0] > puntos['4']['centro'][0]  # la base (zona 5 del generador) es la de la derecha
for v, n in zip(viejos, nuevos):
    cambia(v, n)
cambia('''    // v26a: seis escenarios; el último, la base de Yetix. La zona militar usa el segundo juego de diálogo.
''', '''    // v26a: seis escenarios; la zona militar usa el segundo juego de diálogo. v26b: el último, el campo de Yetix.
''')

# ---------- 2. Segundo juego de diálogo: el de v26b en lugar del de v26a ----------
a0 = genA.index('globals\n')
gA = genA[a0:genA.index('endglobals\n', a0)].replace(' constant integer DIALOGUE_COUNT = 70\n', '')
cabA = genA[genA.index('function DialogueText takes'):genA.index('private function Load0 takes')]
comunes = set(cuerpo for _, cuerpo in re.findall(
    r'^private function (Load\d+) takes nothing returns nothing\n(.*?)^endfunction\n', genA, re.M | re.S))


def textos(gen):
    a = gen.index('globals\n')
    assert gen[a:gen.index('endglobals\n', a)].replace(' constant integer DIALOGUE_COUNT = 42\n', '') == gA
    assert gen[gen.index('function DialogueText takes'):gen.index('private function Load0 takes')] == cabA
    cargas = re.findall(r'^private function (Load\d+) takes nothing returns nothing\n(.*?)^endfunction\n', gen, re.M | re.S)
    assert [c for c, _ in cargas] == ['Load%d' % i for i in range(len(cargas))]
    texto = [(c, cuerpo) for c, cuerpo in cargas if cuerpo not in comunes]
    assert [c for c, _ in texto] == ['Load%d' % i for i in range(len(texto))] and len(cargas) - len(texto) == 2
    for _, cuerpo in texto:
        for nom in re.findall(r'^ set (\w+?)\[', cuerpo, re.M):
            assert re.fullmatch(r'Dialogue(Body\d+|Pause|X\d+|Y\d+|Start|Speaker|Left|Font|FrameWidth|FrameY|FrameX|'
                                r'FrameScale|NameX|NameY|HintX|HintY|R|G|B|End)', nom), nom
    assert max(int(x) for x in re.findall(r'set DialogueBody0\[(\d+)\]', ''.join(c for _, c in texto))) < 8191
    return texto


def corrige(t):
    """Palabras pegadas, como v26a.py: trozos siguientes del mismo renglón tras uno que acaba en espacio, +0,0104."""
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


def funciones(texto, ver, que):
    funcs = ''.join(f'function DialogueData2___{c} takes nothing returns nothing\n{cuerpo}endfunction\n' for c, cuerpo in texto)
    funcs = corrige(funcs)
    funcs += f'// {ver}: el segundo juego de diálogo ({que}) sobre los mismos arrays.\n'
    return funcs + 'function DialogueData2___Init takes nothing returns nothing\n' + ''.join(
        f' call ExecuteFunc("DialogueData2___{c}")\n' for c, _ in texto) + 'endfunction\n'


t26a, t26b = textos(genB26a), textos(genB26b)
assert len(t26a) == len(t26b)
cambia(funciones(t26a, 'v26a', 'zona militar y epílogo'),
       funciones(t26b, 'v26b', 'base militar, campo de Yetix y epílogo'))
cambia('''// v26a: true con el segundo juego de diálogo cargado (zona militar 0-27 y epílogo 28-41).
''', '''// v26a: true con el segundo juego de diálogo cargado (zona militar 0-27 y epílogo 28-41). v26b: base 0-13, campo 14-27.
''')
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v26b: escenarios 4 (base, no-muertos) y 5 (campo, pingüinos) cambiados de sitio; diálogo 2:', len(t26b), 'cargas')
