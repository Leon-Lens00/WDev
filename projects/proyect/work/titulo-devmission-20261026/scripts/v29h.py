#!/usr/bin/env python3
"""v29h (01/12/2026), sobre v29g: Yetix volador (E) e instancias de la Era de hielo con más daño, y el daño crece con
el área: cada baja que las alimenta (+50 de área) sube el daño en la misma proporción (daño = base × área / área de
salida). E: 900 -> 1300 a 450; instancias de la R: 600 -> 900 a 350. Tope de área 1500, como antes.
Sólo -prueba: registro lat\\v29h-1.txt y el daño en las líneas «E cae».
Uso: v29h.py ENTRADA_V29G.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')
assert 'v29g' in src and 'v29h' not in src
PRUEBA = 'function Reg takes string s returns nothing' in src


def funcion(nombre):
    m = re.search(r'^( *)function ' + re.escape(nombre) + r' takes[^\n]*\n', src, re.M)
    assert m, nombre
    fin = src.index('\n' + m.group(1) + 'endfunction\n', m.end()) + len(m.group(1)) + len('endfunction\n') + 1
    return m.start(), fin


def cambia_en(nombre, viejo, nuevo, veces=1):
    global src
    a, b = funcion(nombre)
    f = src[a:b]
    viejo, nuevo = U(viejo), U(nuevo)
    assert f.count(viejo) == veces, (nombre, f.count(viejo), viejo[:120])
    src = src[:a] + f.replace(viejo, nuevo) + src[b:]


def cambia(viejo, nuevo):
    global src
    assert src.count(U(viejo)) == 1, viejo
    src = src.replace(U(viejo), U(nuevo))


cambia_en('Ytx_Alimentar', '''function Ytx_Alimentar takes integer j returns nothing
    set Ink_S[j] = RMinBJ(1500., Ink_S[j] + 50.)
''', '''function Ytx_Alimentar takes integer j returns nothing
    local real s0 = Ink_S[j]
    set Ink_S[j] = RMinBJ(1500., Ink_S[j] + 50.)
    // v29h: el daño crece en la misma proporción que el área.
    set Ink_A[j] = Ink_A[j] * Ink_S[j] / RMaxBJ(1., s0)
''')
cambia_en('Ytx_BotE', '''    call Ytx_Volador(p, Cop_HX, Cop_HY, Cop_PX, Cop_PY, 0, 450., 900., 167.)''',
          '''    // v29h: 1300 de daño (antes 900).
    call Ytx_Volador(p, Cop_HX, Cop_HY, Cop_PX, Cop_PY, 0, 450., 1300., 167.)''')
cambia_en('Ytx_BotR', '''                call Ytx_Volador(p, Cop_PX, Cop_PY, x, y, 1, 350., 600., 250.)''',
          '''                // v29h: 900 de daño (antes 600).
                call Ytx_Volador(p, Cop_PX, Cop_PY, x, y, 1, 350., 900., 250.)''')
if PRUEBA:
    cambia_en('Ytx_VolImpacto', '''" golpea " + I2S(j))''', '''" golpea " + I2S(j) + " dano " + I2S(R2I(Ink_A[i])))''')
    cambia('call PreloadGenEnd("lat\\\\v29g-1.txt")', 'call PreloadGenEnd("lat\\\\v29h-1.txt")')
    cambia('call Reg("inicio v29g-prueba")', 'call Reg("inicio v29h-prueba")')

CL = '|cff808080'
JF = '|cff80c0ffEn jefes, congelar o aturdir: la mitad.|r'
TEXTOS = {
    57: ('Yetix volador (|cffffcc00E|r)', ['Una copia de Yetix vuela y gira 5 s con', 'un cubo de hielo; en cada vuelta lanza',
                                           'una bola de la Escarcha. Cada baja tuya', 'suma 50 de área y el daño crece igual.',
                                           'Luego cae sobre el enemigo más cercano:', '1300 a 450 o más y congela 2,5 s.', JF,
                                           CL + 'Recarga 19,74 s, sin maná.|r']),
    58: ('Era de hielo (|cffffcc00R|r)', ['Pingüino gigante girando: 8 s de', 'ventisca en 900 que te cura, pingüinos',
                                          'que se deslizan y 3 Yetix voladores (900', 'a 350, crecen con tus bajas); 3 anillos',
                                          'de picos (1000, congela 3 s) y el', 'pingüino forrado de hielo: 1500 a 600.', JF,
                                          CL + 'Recarga 36,45 s, sin maná.|r']),
}
for x, (nom, lineas) in TEXTOS.items():
    limpio = lambda l: re.sub(r'\|c[0-9a-f]{8}|\|r', '', l)
    assert len(lineas) == 8 and all(len(limpio(l)) <= 42 for l in lineas), (x, [l for l in lineas if len(limpio(l)) > 42])
    for l, s in enumerate(lineas):
        src, n = re.subn(r'(    set Hab_L\[%d\] = )"[^"\n]*"' % (x * 8 + l), lambda m: m.group(1) + '"' + U(s) + '"', src)
        assert n == 1, (x, l)

src = src.replace('\n', '\r\n')
assert src.count('v29h') >= 3
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v29h listo', 'prueba' if PRUEBA else 'normal')
