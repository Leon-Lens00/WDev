#!/usr/bin/env python3
"""v26k (27/11/2026), sobre v26j: la Costa del Caribe entra en el orden normal, tras VP.

Leon: "despues de VP y ajusta todos los lores tambien con eso, y menciones de Evo por si uno no recibio actualizacion
con nuestra investigacion del lore".
- Orden de escenarios: Swamped 0, Ciudadela 1, Gold Port 2, VP 3, Caribe 6, base militar 4, campo de Yetix 5 (final).
  Etapa_Montar: 3 -> 6 -> 4; Esc_Final sólo en 5.
- Precarga de tipos por raza: también la del escenario 6 (elfos de la noche).
- Segundo juego de diálogo de dialogo_v26k: Caribe con la llegada en barco y los Militares, base militar con su
  transporte, epílogo con los elfos.
- En la -prueba (entra directa al Caribe): Esc_Final falso para seguir a la base, registro de cada escenario.
Sólo cambia el j.
Uso: v26k.py ENTRADA_V26J.j SALIDA.j DIALOGUEDATA_V26G.j DIALOGUEDATA_V26K.j DIALOGUEDATA_V25X.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src
src = src.replace('\r\n', '\n')
genG = Path(sys.argv[3]).read_text('utf-8')
genK = Path(sys.argv[4]).read_text('utf-8')
genA = Path(sys.argv[5]).read_text('utf-8')
U = lambda s: s.encode('utf-8').decode('latin-1')
prueba = 'function Reg takes string s returns nothing' in src


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


# ---------- 1. Segundo juego de diálogo (como v26b.py) ----------
a0 = genA.index('globals\n')
gA = genA[a0:genA.index('endglobals\n', a0)].replace(' constant integer DIALOGUE_COUNT = 70\n', '')
cabA = genA[genA.index('function DialogueText takes'):genA.index('private function Load0 takes')]
comunes = set(cuerpo for _, cuerpo in re.findall(
    r'^private function (Load\d+) takes nothing returns nothing\n(.*?)^endfunction\n', genA, re.M | re.S))


def textos(gen, n):
    a = gen.index('globals\n')
    assert gen[a:gen.index('endglobals\n', a)].replace(f' constant integer DIALOGUE_COUNT = {n}\n', '') == gA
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


# ---------- 1. Segundo juego de diálogo ----------
tG, tK = textos(genG, 56), textos(genK, 56)
cambia(funciones(tG, 'v26g', 'base militar, campo de Yetix, epílogo y Costa del Caribe'),
       funciones(tK, 'v26k', 'base militar, campo de Yetix, epílogo y Costa del Caribe tras VP'))
assert len(re.findall(r'^function DialogueData2___Load\d+ takes', src, re.M)) == len(tK)

# ---------- 2. Orden: 0 1 2 3 6 4 5 ----------
reg = ('\n    call Reg("etapa " + I2S(e) + " final " + Reg_B(Esc_Final) + " hechas " + I2S(Etapa_Hechas))' if prueba else '')
cambia('''    set Esc_Elegido = IMinBJ(5, Esc_Elegido + 1)
    set e = Esc_Elegido
    set Esc_Final = e >= 5
''', '''    // v26k: la Costa del Caribe (6) va tras VP (3) y antes de la zona militar (4, 5): 0 1 2 3 6 4 5.
    if Esc_Elegido == 3 then
        set Esc_Elegido = 6
    elseif Esc_Elegido == 6 then
        set Esc_Elegido = 4
    else
        set Esc_Elegido = IMinBJ(5, Esc_Elegido + 1)
    endif
    set e = Esc_Elegido
    set Esc_Final = e == 5''' + reg + '\n')
cambia('        exitwhen e > 5\n        set Raza = Raza_DeEsc(e)\n',
       '        // v26k: también los elfos del escenario 6.\n        exitwhen e > 6\n        set Raza = Raza_DeEsc(e)\n', 2)

# ---------- 3. -prueba ----------
if prueba:
    cambia('    set Esc_Elegido = 6\n    set Esc_Final = true\n',
           '    set Esc_Elegido = 6\n    // v26k-prueba: el Caribe ya no es el final; sigue a la base militar.\n    set Esc_Final = false\n')
    cambia('call PreloadGenEnd("lat\\\\v26j-1.txt")', 'call PreloadGenEnd("lat\\\\v26k-1.txt")')
    cambia('call Reg("inicio v26j-prueba")', 'call Reg("inicio v26k-prueba")')
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v26k: Caribe tras VP, precarga de 7 razas, diálogo 2 de v26k', '(prueba)' if prueba else '')
