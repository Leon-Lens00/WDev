#!/usr/bin/env python3
"""v29t (01/12/2026), sobre v29s. Leon jugó v29s ("esta mucho mejor"):
- Nubes de sangre: rayo cada 0,25 s, 8 s (desatada 10) y se posan sobre su blanco (también las gigantes de la Luna).
- Lobos de la estampida de la Luna ×2,5, mordida a 300 y explosión ×2,6.
- Aullido nativo del anochecer (Sound\\Time\\DuskWolf.wav) fuerte al salir la Luna.
- Estallido final de la Luna: 4000 (antes Tec_Base[51], 5800).
Sólo -prueba: registro lat\\v29t-1.txt (además: aullido).
Uso: v29t.py ENTRADA_V29S.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')
assert 'v29s' in src and 'v29t' not in src and 'Lob_PasoNube' in src
PRUEBA = 'function Reg takes string s returns nothing' in src


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:200])
    src = src.replace(viejo, nuevo)


def funcion(nombre):
    m = re.search(r'^( *)function ' + re.escape(nombre) + r' takes[^\n]*\n', src, re.M)
    assert m, nombre
    fin = src.index('\n' + m.group(1) + 'endfunction\n', m.end() - 1) + len(m.group(1)) + len('endfunction\n') + 1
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


def pon(nombre, nuevo):
    global src
    f = funcion(nombre)
    assert src.count(f) == 1 and nuevo.startswith('function ' + nombre + ' takes') and nuevo.endswith('endfunction\n')
    src = src.replace(f, U(nuevo))


def quita(nombre, comentario):
    """Quita la función y su comentario de cabecera (texto exacto)."""
    global src
    f = funcion(nombre)
    bloque = U(comentario) + f + '\n'
    assert src.count(bloque) == 1, nombre
    src = src.replace(bloque, '')



REG = (lambda s: '    call Reg(' + s + ')\n') if PRUEBA else (lambda s: '')

# 1) Nubes: rayo cada 0,25 s, 8 s (desatada 10), se posan sobre su blanco.
f = funcion('Lob_PasoNube')
i0 = src.index(f)
com = src.rindex('// v29s Nube de sangre (tipo 48', 0, i0)
src = src[:com] + src[i0:]
pon('Lob_PasoNube', r'''function Lob_PasoNube takes integer i returns boolean
    local integer p = Ink_P[i]
    local integer k = Ink_K[i]
    local real x = Ink_X[i]
    local real y = Ink_Y[i]
    local real r = 750. * Ink_AFac[i]
    local real z = 230.
    local real v = 14. * Ink_AFac[i]
    local real tx
    local real ty
    local real e
    local unit u
    if Ink_Fase[i] == 1 then
        set r = 1200. * Ink_AFac[i]
        set z = 480.
        set v = 10. * Ink_AFac[i]
    endif
    if k >= R2I(Ink_D[i]) then
        if Ink_U[i] != null then
            call SetUnitAnimationByIndex(Ink_U[i], 2)
        endif
        return true
    endif
    set u = FirstOfGroup(Ink_G[i])
    if u != null then
        if not UnitAlive(u) or ( GetUnitX(u) - x ) * ( GetUnitX(u) - x ) + ( GetUnitY(u) - y ) * ( GetUnitY(u) - y ) > r * r then
            set u = null
        endif
    endif
    if u == null and ModuloInteger(k, 8) == 0 then
        call GroupClear(Ink_G[i])
        set u = Lob_Objetivo(p, x, y, r)
        if u != null then
            call GroupAddUnit(Ink_G[i], u)
        endif
    endif
    if u == null then
        return false
    endif
    // Se posa sobre su blanco.
    set tx = GetUnitX(u)
    set ty = GetUnitY(u)
    set u = null
    set e = SquareRoot(( tx - x ) * ( tx - x ) + ( ty - y ) * ( ty - y ))
    if e > v then
        set x = Lob_CX(x + ( tx - x ) * v / e)
        set y = Lob_CY(y + ( ty - y ) * v / e)
    else
        set x = tx
        set y = ty
    endif
    set Ink_X[i] = x
    set Ink_Y[i] = y
    if Ink_U[i] != null then
        call SetUnitX(Ink_U[i], x)
        call SetUnitY(Ink_U[i], y)
    endif
    if k < 15 or k + 10 >= R2I(Ink_D[i]) or ModuloInteger(k, R2I(Ink_S[i])) != 0 then
        return false
    endif
    call Lob_Rayo(x, y, z, tx, ty, 50.)
    if Ink_U[i] != null then
        call SetUnitAnimationByIndex(Ink_U[i], 3)
        call QueueUnitAnimation(Ink_U[i], "stand")
    endif
    if Ink_Fase[i] == 1 then
        call Lob_Pieza('hLk7', tx, ty, 2. * Ink_AFac[i], 23)
        call Lob_Golpe(p, Ink_Fac[i], Ink_AFac[i], tx, ty, 350., 600., 2)
    else
        call Lob_Pieza('hLk7', tx, ty, 0.8 * Ink_AFac[i], 23)
        call Lob_Golpe(p, Ink_Fac[i], Ink_AFac[i], tx, ty, 150., 260., 1)
    endif
    return false
endfunction
''')
antes_funcion('Lob_PasoNube', '''// v29s Nube de sangre (tipo 48, BloodCloud de Tirlititi) durante Ink_D pasos; cada Ink_S pasos lanza un rayo de sangre
// a su blanco (en Ink_G; lo sigue hasta que muere o sale de alcance, luego busca otro, mejor si sangra) que estalla:
// normal 260 a 150 y 1 marca; gigante de la Luna (Fase 1) 600 a 350 y 2 marcas. v29t: rayo cada 0,25 s (8 pasos) y
// la nube se posa sobre su blanco (14 por paso; la gigante 10).''')
cambia_en('Lob_Nube', '    set Ink_S[i] = 17.\n', '    set Ink_S[i] = 8.\n')
cambia_en('Lob_Nube', '        set Ink_S[i] = 15.\n', '')
cambia_en('Lob_Nube', '    set Ink_K[i] = -GetRandomInt(0, 12)\n', '    set Ink_K[i] = -GetRandomInt(0, 7)\n')
cambia_en('Lob_BotE', '''    local integer d = 167
''', '''    local integer d = 267
''')
cambia_en('Lob_BotE', '''        set d = 233
''', '''        set d = 333
''')
cambia_en('Lob_BotE', '    // v29s Nubes de sangre (antes Estallido de sangre): 5 nubes 5 s alrededor de Lob; desatada 7 nubes 7 s.\n',
          '    // v29s Nubes de sangre (antes Estallido de sangre): 5 nubes alrededor de Lob (v29t: 8 s; desatada 7 nubes 10 s).\n')

# 2) Lobos de la Luna ×2,5 con más área (mordida a 300, explosión ×2,6).
cambia_en('Lob_Estampida', "0.9 * afac, 1.8, 255, 30, 30, 0)", "2.25 * afac, 1.8, 255, 30, 30, 0)")
cambia_en('Lob_PasoEstampida', 'call Ink_Tocan(p, x, y, 130. * Ink_AFac[i])', 'call Ink_Tocan(p, x, y, 300. * Ink_AFac[i])')
cambia_en('Lob_PasoEstampida', "call Lob_Pieza('hLk7', GetUnitX(u), GetUnitY(u), 1.6 * Ink_AFac[i], 23)",
          "call Lob_Pieza('hLk7', GetUnitX(u), GetUnitY(u), 2.6 * Ink_AFac[i], 23)")
cambia('// a 35 por paso; cada 2 pasos muerden a los que tocan a 130 (una vez por estampida, Ink_G): 2 marcas y 350, con\n'
       '// explosión de sangre grande (Blood Explosion de DeadEnd123).\n',
       '// a 35 por paso; cada 2 pasos muerden a los que tocan a 130 (una vez por estampida, Ink_G): 2 marcas y 350, con\n'
       '// explosión de sangre grande (Blood Explosion de DeadEnd123). v29t: lobos ×2,5 que muerden a 300, explosión ×2,6.\n')

# 3) Aullido nativo del anochecer con la luna; 4) estallido final de 4000.
antes_funcion('Lob_BotR', r'''// v29t: aullido del anochecer (Sound\Time\DuskWolf.wav) fuerte al salir la Luna: 3D a plena voz hasta 3000.
function Lob_Aullido takes real x, real y returns nothing
    local sound s = SonP_Toma("Sound\\Time\\DuskWolf.wav", 17, true, "SpellsEAX", 2)
    if s == null then
        return
    endif
    call StopSound(s, false, false)
    call SetSoundDistances(s, 3000., 10000.)
    call SetSoundDistanceCutoff(s, 6000.)
    call SetSoundVolume(s, 127)
    call SetSoundPosition(s, x, y, 0.)
    call StartSound(s)
    set s = null
endfunction
''')
cambia_en('Lob_BotR', '''    call Son_3D("Units\\\\Critters\\\\Wolf\\\\Wolf2.wav", Cop_HX, Cop_HY, 120, "SpellsEAX", Player(p))
''', '''    call Son_3D("Units\\\\Critters\\\\Wolf\\\\Wolf2.wav", Cop_HX, Cop_HY, 120, "SpellsEAX", Player(p))
    call Lob_Aullido(Cop_PX, Cop_PY)
''')
cambia_en('Lob_PasoLuna', '        call Lob_Golpe(p, Ink_Fac[i], 1., cx, cy, r, Tec_Base[51], 3)\n',
          '        // v29t: estallido final de 4000 (antes Tec_Base[51], 5800).\n'
          '        call Lob_Golpe(p, Ink_Fac[i], 1., cx, cy, r, 4000., 3)\n')
cambia('// final, zarpazo enorme en todo el área (Tec_Base[51], 3 marcas). Desatada: Fase 1.\n',
       '// final, zarpazo enorme en todo el área (v29t: 4000, 3 marcas) y aullido del anochecer al salir. Desatada: Fase 1.\n')

# Textos.
R = '|cffff4040'
HAB = {
    50: ['5 nubes de sangre 8 s se posan sobre', 'enemigos: cada 0,25 s un rayo de', 'sangre estalla en su blanco (260 a 150)',
         'y lo hace sangrar; al matarlo buscan', 'otro.', R + 'Desatada: 7 nubes durante 10 s.|r', ''],
    51: ['Luna de sangre 10 s en 1750: estampida', 'de lobos gigantes cada 3 s (350 a 300),',
         'misiles de sangre (400 a 300), 3 nubes', 'gigantes (600 a 350), copia que caza y',
         '4 lobos. Al final, estallido de 4000.', R + 'Desatada: 14 s, 16 lobos por estampida|r', R + 'y 4 nubes gigantes.|r'],
}
for x, lineas in HAB.items():
    assert len(lineas) == 7
    for l, t in enumerate(lineas):
        visible = re.sub(r'\|c[0-9a-f]{8}|\|r', '', t)
        assert len(visible) <= 39, (x, t)
        n = x * 8 + l
        m = re.findall(r'^    set Hab_L\[' + str(n) + r'\] = "[^"\n]*"\n', src, re.M)
        assert len(m) == 1, n
        src = src.replace(m[0], U(f'    set Hab_L[{n}] = "{t}"\n'))
if PRUEBA:
    cambia_en('Lob_BotR', '    call Lob_Aullido(Cop_PX, Cop_PY)\n', '    call Lob_Aullido(Cop_PX, Cop_PY)\n' + REG('"lob aullido"'))

if PRUEBA:
    cambia('call PreloadGenEnd("lat\\\\v29s-1.txt")', 'call PreloadGenEnd("lat\\\\v29t-1.txt")')
    cambia('call Reg("inicio v29s-prueba")', 'call Reg("inicio v29t-prueba")')

src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v29t listo', 'prueba' if PRUEBA else 'normal')
