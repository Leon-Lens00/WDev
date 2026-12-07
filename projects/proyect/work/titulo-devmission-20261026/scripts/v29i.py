#!/usr/bin/env python3
"""v29i (01/12/2026), sobre v29h:
- W: al lanzarla salen además 5 rayos en abanico (5° entre ellos) desde donde se lanzó, que crecen mientras avanza el
  rayo principal; cuando éste estalla, retroceden tomando impulso y salen el doble de rápidos: 800 a 130 una vez a
  cada enemigo y congelan 2 s (tipo 39 de Ink).
- R: las 3 instancias de Yetix volador al doble de distancia del centro (700-1500, antes 350-750).
- Voz de Yetix otra vez en 3D (en 2D se oía en todo el mapa), pero a plena voz hasta 2500 del oyente y cortada a 5000
  (los 3D normales: 600 y 3000).
Sólo -prueba: registro lat\\v29i-1.txt y líneas «W rayos».
Uso: v29i.py ENTRADA_V29H.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')
assert 'v29h' in src and 'v29i' not in src
PRUEBA = 'function Reg takes string s returns nothing' in src
R = lambda s: s if PRUEBA else re.sub(r'^.*call Ytx_Reg\(.*\n', '', s, flags=re.M)


def funcion(nombre):
    m = re.search(r'^( *)function ' + re.escape(nombre) + r' takes[^\n]*\n', src, re.M)
    assert m, nombre
    fin = src.index('\n' + m.group(1) + 'endfunction\n', m.end()) + len(m.group(1)) + len('endfunction\n') + 1
    return m.start(), fin


def cambia_en(nombre, viejo, nuevo, veces=1):
    global src
    a, b = funcion(nombre)
    f = src[a:b]
    viejo, nuevo = U(viejo), U(R(nuevo))
    assert f.count(viejo) == veces, (nombre, f.count(viejo), viejo[:120])
    src = src[:a] + f.replace(viejo, nuevo) + src[b:]


def cambia(viejo, nuevo, veces=1):
    global src
    assert src.count(U(viejo)) == veces, (src.count(U(viejo)), viejo)
    src = src.replace(U(viejo), U(R(nuevo)))


def antes_de(nombre, nuevo):
    global src
    a, _ = funcion(nombre)
    src = src[:a] + U(R(nuevo)) + src[a:]


# ---------------------------------------------------------------- voz 3D con alcance
a, b = funcion('Ytx_Voz')
src = src[:a] + U(r'''function Ytx_Voz takes string f, real x, real y returns nothing
    // v29i: 3D otra vez (en 2D se oía en todo el mapa), a plena voz hasta 2500 del oyente y cortada a 5000.
    local sound s = SonP_Toma(f, 17, true, "SpellsEAX", 2)
    if s == null then
        return
    endif
    call StopSound(s, false, false)
    call SetSoundDistances(s, 2500., 10000.)
    call SetSoundDistanceCutoff(s, 5000.)
    call SetSoundVolume(s, 127)
    call SetSoundPosition(s, x, y, 0.)
    call StartSound(s)
    set s = null
endfunction
''') + src[b:]
cambia('// v29g: voz de Yetix en 2D a 127 para todos (en 3D, lejos de la cámara, se oía muy bajo).',
       '// v29g: voz de Yetix (v29i: 3D con más alcance que Son_3D).')
cambia('call Ytx_Voz("war3mapImported\\\\YtxGemi.wav")\n', 'call Ytx_Voz("war3mapImported\\\\YtxGemi.wav", x, y)\n', 2)
cambia_en('Ytx_BotE', 'call Ytx_Voz("war3mapImported\\\\YtxKcharte.wav")', 'call Ytx_Voz("war3mapImported\\\\YtxKcharte.wav", Cop_HX, Cop_HY)')
cambia_en('Ytx_BotR', 'call Ytx_Voz("war3mapImported\\\\YtxKcharte.wav")', 'call Ytx_Voz("war3mapImported\\\\YtxKcharte.wav", Cop_PX, Cop_PY)')
assert not re.search(r'Ytx_Voz\("[^"]*"\)', src)

# ---------------------------------------------------------------- R: instancias más lejos
cambia_en('Ytx_BotR', '''            set r = GetRandomReal(350., 750.) * Cop_AFac''', '''            // v29i: al doble de distancia del centro (antes 350-750).
            set r = GetRandomReal(700., 1500.) * Cop_AFac''')

# ---------------------------------------------------------------- W: rayos que cargan
antes_de('Ytx_Paso', r'''// v29i: rayo de la W que carga desde donde se lanzó (X2, Y2) en la dirección A: crece 0,45 s mientras avanza el
// principal; cuando éste estalla retrocede 140 tomando impulso (0,21 s) y sale a 130 por paso (el doble): 800 a 130 una
// vez a cada enemigo y congela 2 s, con camino de hielo, hasta 1300. S cuenta los golpeados (registro).
function Ytx_PasoRayoB takes integer i returns boolean
    local integer k = Ink_K[i]
    local real s = 1.8
    local real d
    local real x
    local real y
    if k <= 15 then
        set s = 0.4 + 1.4 * I2R(k) / 15.
        set d = 100.
    elseif k <= 22 then
        set d = 100. - 140. * SquareRoot(I2R(k - 15) / 7.)
    else
        set d = -40. + 130. * Ink_AFac[i] * I2R(k - 22)
    endif
    set x = Ink_X2[i] + d * Cos(Ink_A[i])
    set y = Ink_Y2[i] + d * Sin(Ink_A[i])
    if d > 1300. * Ink_AFac[i] or not Cop_Dentro(x, y) then
        call Ytx_Nova(Ink_P[i], GetUnitX(Ink_U[i]), GetUnitY(Ink_U[i]), 0.6 * Ink_AFac[i])
        call Ytx_Reg("W rayo cargado j" + I2S(Ink_P[i]) + " golpea " + I2S(R2I(Ink_S[i])))
        return true
    endif
    call SetUnitX(Ink_U[i], x)
    call SetUnitY(Ink_U[i], y)
    call SetUnitScale(Ink_U[i], s, s, s)
    if k == 23 then
        call Son_3D("Abilities\\Spells\\Other\\FrostBolt\\FrostBoltLaunch1.wav", x, y, 90, "SpellsEAX", Player(Ink_P[i]))
    endif
    if k > 22 then
        set Lyx_PzId = 'hYk3'
        set Lyx_PzN = 99
        set Lyx_PzS = 1.
        set Lyx_PzK = 12
        set Ink_S[i] = Ink_S[i] + I2R(Lyx_Golpe(Ink_P[i], Ink_Fac[i], Ink_AFac[i], x, y, 130., 800., 2., Ink_G[i]))
        if ModuloInteger(k, 3) == 0 then
            call Ytx_Senda(i, x, y)
        endif
    endif
    return false
endfunction

''')
cambia_en('Ytx_Paso', '''    elseif t == 38 then
        return Ytx_PasoSenuelo(i)''', '''    elseif t == 38 then
        return Ytx_PasoSenuelo(i)
    elseif t == 39 then
        return Ytx_PasoRayoB(i)''')
cambia_en('Ink_Tick', '''        elseif t >= 30 and t <= 38 then''', '''        elseif t >= 30 and t <= 39 then''')
cambia_en('Ytx_BotW', '''    local integer i
''', '''    local integer i
    local integer n = -2
''')
cambia_en('Ytx_BotW', '''        call Son_3D("Abilities\\\\Spells\\\\Other\\\\FrostBolt\\\\FrostBoltLaunch1.wav", Cop_HX, Cop_HY, 120, "SpellsEAX", Player(p))
    endif
''', '''        call Son_3D("Abilities\\\\Spells\\\\Other\\\\FrostBolt\\\\FrostBoltLaunch1.wav", Cop_HX, Cop_HY, 120, "SpellsEAX", Player(p))
    endif
    // v29i: 5 rayos en abanico (5° entre ellos) que cargan donde se lanzó y salen al estallar el principal.
    loop
        exitwhen n > 2
        set i = Ink_Nueva(39, p, Cop_HX, Cop_HY)
        if i >= 0 then
            set Ink_A[i] = Cop_LA + I2R(n) * 5. * bj_DEGTORAD
            set Ink_S[i] = 0.
            set Ink_G[i] = CreateGroup()
            set Ink_U[i] = Fnx_Dumi(Cop_HX + 100. * Cos(Ink_A[i]), Cop_HY + 100. * Sin(Ink_A[i]), 70., 0.4)
            call SetUnitFacing(Ink_U[i], Ink_A[i] * bj_RADTODEG)
            set Ink_E[i] = AddSpecialEffectTarget("war3mapImported\\\\YtxRayo.mdl", Ink_U[i], "origin")
        endif
        set n = n + 1
    endloop
''')

# ---------------------------------------------------------------- textos
CL = '|cff808080'
JF = '|cff80c0ffEn jefes, congelar o aturdir: la mitad.|r'
TEXTOS = {
    56: ['Rayo de 1000 (500 y congela 2 s) con muro', 'de picos y 5 fragmentos al final.',
         'Mientras, 5 rayos en abanico crecen', 'donde lo lanzaste; al estallar, toman',
         'impulso y salen el doble de rápidos:', '800 a cada enemigo y congelan 2 s.', JF, CL + 'Recarga 19,74 s, sin maná.|r'],
}
for x, lineas in TEXTOS.items():
    limpio = lambda l: re.sub(r'\|c[0-9a-f]{8}|\|r', '', l)
    assert len(lineas) == 8 and all(len(limpio(l)) <= 42 for l in lineas), (x, [l for l in lineas if len(limpio(l)) > 42])
    for l, s in enumerate(lineas):
        src, n = re.subn(r'(    set Hab_L\[%d\] = )"[^"\n]*"' % (x * 8 + l), lambda m: m.group(1) + '"' + U(s) + '"', src)
        assert n == 1, (x, l)

if PRUEBA:
    cambia('call PreloadGenEnd("lat\\\\v29h-1.txt")', 'call PreloadGenEnd("lat\\\\v29i-1.txt")')
    cambia('call Reg("inicio v29h-prueba")', 'call Reg("inicio v29i-prueba")')

src = src.replace('\n', '\r\n')
assert src.count('v29i') >= 5
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v29i listo', 'prueba' if PRUEBA else 'normal')
