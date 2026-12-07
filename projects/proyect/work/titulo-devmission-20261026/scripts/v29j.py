#!/usr/bin/env python3
"""v29j (01/12/2026), sobre v29i: ajustes de Leon.
- Cubo de la Escarcha (Q, bolas de la E, sus instancias y la pasiva): el doble de área de golpe (500; el cubo, igual).
- W: rayo principal al 20 % de velocidad (13,3 por paso, antes 66,7) y el doble de recorrido (2000): estalla a los
  4,5 s. Los 5 rayos que cargan, a 15° (antes 5°), crecen hasta entonces y salen al estallar.
- R: el pingüino grande final hace 4000 (antes 1500), lo que suma de media una R completa a cada enemigo.
- Voces de Yetix 20 % más bajas (127 -> 102). Temas de música +15 % (73 -> 84).
Sólo -prueba: registro lat\\v29j-1.txt.
Uso: v29j.py ENTRADA_V29I.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')
assert 'v29i' in src and 'v29j' not in src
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


# ---------------------------------------------------------------- Q: doble área de golpe
cambia_en('Ytx_PasoCubo', '''    elseif k == 32 then
        call SetUnitFlyHeight(Ink_U[i], 0., 0.)''', '''    elseif k == 32 then
        // v29j: el doble de área de golpe (el cubo conserva su tamaño).
        set r = 2. * r
        call SetUnitFlyHeight(Ink_U[i], 0., 0.)''')
cambia_en('Ytx_PasoCubo', '''Ink_X[i], Ink_Y[i], Ink_S[i], 350., 0., null)''', '''Ink_X[i], Ink_Y[i], 2. * Ink_S[i], 350., 0., null)''')

# ---------------------------------------------------------------- W: principal lento y largo
cambia_en('Ytx_PasoRayo', '''    local real d = 1000. * Ink_AFac[i] * RMinBJ(1., I2R(k) / 15.)''',
          '''    // v29j: 2000 en 150 pasos (20 % de la velocidad de antes, el doble de recorrido).
    local real d = 2000. * Ink_AFac[i] * RMinBJ(1., I2R(k) / 150.)''')
cambia_en('Ytx_PasoRayo', '''    if k > 15 then
        return k >= 75
    endif''', '''    if k > 150 then
        return k >= 210
    endif''')
cambia_en('Ytx_PasoRayo', '''    if ModuloInteger(k, 2) == 0 then
        if Cop_Dentro(x, y) then''', '''    // v29j: un pico cada 6 pasos (80 de recorrido) y camino de hielo cada 9.
    if ModuloInteger(k, 9) == 0 then
        call Ytx_Senda(i, x, y)
    endif
    if ModuloInteger(k, 6) == 0 then
        if Cop_Dentro(x, y) then''')
cambia_en('Ytx_PasoRayo', '''            call SetUnitAnimationByIndex(Ink_Ult, 0)
        endif
        call Ytx_Senda(i, x, y)
    endif
    if k == 15 then''', '''            call SetUnitAnimationByIndex(Ink_Ult, 0)
        endif
    endif
    if k == 150 then''')
cambia_en('Ytx_PasoRayoB', '''    if k <= 15 then
        set s = 0.4 + 1.4 * I2R(k) / 15.
        set d = 100.
    elseif k <= 22 then
        set d = 100. - 140. * SquareRoot(I2R(k - 15) / 7.)
    else
        set d = -40. + 130. * Ink_AFac[i] * I2R(k - 22)
    endif''', '''    // v29j: cargan hasta que estalla el principal (paso 150).
    if k <= 150 then
        set s = 0.4 + 1.4 * I2R(k) / 150.
        set d = 100.
    elseif k <= 157 then
        set d = 100. - 140. * SquareRoot(I2R(k - 150) / 7.)
    else
        set d = -40. + 130. * Ink_AFac[i] * I2R(k - 157)
    endif''')
cambia_en('Ytx_PasoRayoB', '''    if k == 23 then''', '''    if k == 158 then''')
cambia_en('Ytx_PasoRayoB', '''    if k > 22 then''', '''    if k > 157 then''')
cambia_en('Ytx_BotW', '''            set Ink_A[i] = Cop_LA + I2R(n) * 5. * bj_DEGTORAD''', '''            // v29j: 15° entre ellos (antes 5°).
            set Ink_A[i] = Cop_LA + I2R(n) * 15. * bj_DEGTORAD''')

# ---------------------------------------------------------------- R: pingüino final
cambia_en('Ytx_EraImpacto', '''x, y, 600., 1500., 3., null)''', '''x, y, 600., 4000., 3., null)''')
cambia('// v29g: el pingüino grande de la Era de hielo cae en (x, y): 1500 a 600, congela 3 s; YetixGemi y temblor.',
       '// v29g: el pingüino grande de la Era de hielo cae en (x, y): 1500 a 600 (v29j: 4000), congela 3 s; YetixGemi y temblor.')

# ---------------------------------------------------------------- volúmenes
cambia_en('Ytx_Voz', '''    call SetSoundVolume(s, 127)''', '''    // v29j: 20 % más baja (antes 127).
    call SetSoundVolume(s, 102)''')
cambia_en('Ronda_TemaCrear', '''    call SetSoundVolume(Ronda_TemaNuevo, 73)''', '''    // v29j: 73 -> 84 (+15 %, Leon).
    call SetSoundVolume(Ronda_TemaNuevo, 84)''')

# ---------------------------------------------------------------- textos
CL = '|cff808080'
JF = '|cff80c0ffEn jefes, congelar o aturdir: la mitad.|r'
TEXTOS = {
    55: ['3 bolas de escarcha en cono (10° entre', 'ellas, hasta 1100). Cada una levanta un',
         'cubo de hielo que crece, sube alto', 'tomando impulso y cae con fuerza: 350', 'a 500 y aturde 1,2 s.', '', JF,
         CL + 'Recarga 13,16 s, sin maná.|r'],
    56: ['Rayo lento de 2000 (500 y congela 2 s)', 'con muro de picos y 5 fragmentos al',
         'final. Mientras, 5 rayos en abanico', 'crecen donde lo lanzaste; al estallar,',
         'salen con impulso el doble de rápidos:', '800 a cada enemigo y congelan 2 s.', JF, CL + 'Recarga 19,74 s, sin maná.|r'],
    58: ['Pingüino gigante girando: 8 s de', 'ventisca en 900 que te cura, pingüinos',
         'que se deslizan y 3 Yetix voladores (900', 'a 350, crecen con tus bajas); 3 anillos',
         'de picos (1000, congela 3 s) y el', 'pingüino forrado de hielo: 4000 a 600.', JF,
         CL + 'Recarga 36,45 s, sin maná.|r'],
}
for x, lineas in TEXTOS.items():
    limpio = lambda l: re.sub(r'\|c[0-9a-f]{8}|\|r', '', l)
    assert len(lineas) == 8 and all(len(limpio(l)) <= 42 for l in lineas), (x, [l for l in lineas if len(limpio(l)) > 42])
    for l, s in enumerate(lineas):
        src, n = re.subn(r'(    set Hab_L\[%d\] = )"[^"\n]*"' % (x * 8 + l), lambda m: m.group(1) + '"' + U(s) + '"', src)
        assert n == 1, (x, l)

if PRUEBA:
    cambia('call PreloadGenEnd("lat\\\\v29i-1.txt")', 'call PreloadGenEnd("lat\\\\v29j-1.txt")')
    cambia('call Reg("inicio v29i-prueba")', 'call Reg("inicio v29j-prueba")')

src = src.replace('\n', '\r\n')
assert src.count('v29j') >= 6
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v29j listo', 'prueba' if PRUEBA else 'normal')
