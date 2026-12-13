#!/usr/bin/env python3
"""v34u (09/12/2026), sobre v34t (y v34t-8). Leon: «hace falta mas ajustes a las R basicas, ejemplo invoker dura mucho
y lanza poderes como un ultimate, en esa se le podria reducir el tiempo» y «ajusta las demas R».
- La R normal (y su eco de nivel 4) dura la mitad; la cargada conserva la duración completa. Tec_RC vale 1 mientras se
  lanza una R normal.
- Piezas Ink: salto de pasos (Ink_RcDe/Ink_Rc) que se come la mitad del tramo largo y deja el principio y el final:
  Invoker (lluvia 120→287), Yetix (Era de hielo 1→134, voladores a 117) y Shinigami (prisión 61→228).
- Lob: Luna de sangre 5 s (desatada 7). Cairne: tótems y Estampida 167 pasos. Fénix: huevo 167 pasos. Ivan: Twilight's
  Eve a doble paso (5 s, mismos golpes); también la R al 50 % de su pasiva.
- Tauren (ya ~3 s) y Soldado (~5 s) sin cambios.
Uso: v34u.py ENTRADA_V34T.j SALIDA.j [--prueba8]
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v34t:' in src and 'v34u:' not in src
prueba8 = sys.argv[3:] == ['--prueba8']
assert sys.argv[3:] in ([], ['--prueba8'])
assert ('v34h-8 (prueba)' in src) == prueba8
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
src0 = src
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


def funcion(nombre):
    m = re.search(r'\nfunction ' + nombre + r' takes [^\n]*\n.*?\nendfunction\n', src, re.S)
    assert m and src.count('\nfunction ' + nombre + ' takes') == 1, nombre
    return m.group(0)[1:]


def ed(nombre, pares):
    global src
    f = funcion(nombre)
    f2 = f
    for viejo, nuevo, *n in pares:
        n = n[0] if n else 1
        assert f2.count(U(viejo)) == n, (nombre, f2.count(U(viejo)), viejo[:80])
        f2 = f2.replace(U(viejo), U(nuevo))
    assert src.count(f) == 1
    src = src.replace(f, f2)


# --- globales ---
cambia('real Tec_XFac = 1.\n', '''real Tec_XFac = 1.
// v34u: 1 mientras se lanza una R normal (dura la mitad); salto de pasos de las piezas Ink; R corta de Ivan y Fénix.
integer Tec_RC = 0
integer array Ink_RcDe
integer array Ink_Rc
boolean array Ivo_Rc
integer array Fnx_RcP
''')

# --- marcar la R normal y su eco ---
ed('Tec_Lanzar', [('    call Tec_Uno(p, a, x, y, b, m, r, false, 0., 0.)\n    call Tec_Extra(p, a, xi, hx, hy, x, y, m)\n',
                   '''    // v34u: la R normal dura la mitad (la cargada, entera).
    if k == 3 and not carga then
        set Tec_RC = 1
    endif
    call Tec_Uno(p, a, x, y, b, m, r, false, 0., 0.)
    call Tec_Extra(p, a, xi, hx, hy, x, y, m)
    set Tec_RC = 0
''')])
ed('Tec_Paso', [('                call Tec_Uno(p, Tec_EcA[i], Tec_EcX[i], Tec_EcY[i], null, Tec_EcM[i], Tec_EcR[i], false, 0., 0.)\n',
                 '''                // v34u: los ecos son de la R normal de nivel 4: también cortos.
                set Tec_RC = 1
                call Tec_Uno(p, Tec_EcA[i], Tec_EcX[i], Tec_EcY[i], null, Tec_EcM[i], Tec_EcR[i], false, 0., 0.)
                set Tec_RC = 0
''')])

# --- salto de pasos en las piezas Ink ---
ed('Ink_Nueva', [('    set Ink_D[i] = 0.\n', '    set Ink_D[i] = 0.\n    set Ink_RcDe[i] = 0\n    set Ink_Rc[i] = 0\n')])
ed('Ink_Quitar', [('    set Ink_D[i] = Ink_D[n]\n', '    set Ink_D[i] = Ink_D[n]\n    set Ink_RcDe[i] = Ink_RcDe[n]\n    set Ink_Rc[i] = Ink_Rc[n]\n')])
ed('Ink_Tick', [('        set Ink_K[i] = Ink_K[i] + 1\n', '''        set Ink_K[i] = Ink_K[i] + 1
        // v34u: R normal: salta la mitad del tramo largo.
        if Ink_Rc[i] != 0 and Ink_K[i] == Ink_RcDe[i] then
            set Ink_K[i] = Ink_K[i] + Ink_Rc[i]
        endif
''')])

# Invoker: lluvia de 80 a 347; la normal salta de 120 a 287 (~5,4 s; 5 lanzamientos y 3 anillos).
ed('Ink_BotR', [('        set Ink_U[i] = c\n', '''        set Ink_U[i] = c
        // v34u: la R normal salta de 120 a 287 (5,4 s en lugar de 10,4).
        if Tec_RC > 0 then
            set Ink_RcDe[i] = 120
            set Ink_Rc[i] = 167
        endif
''')])
# Yetix: Era de hielo de 0 a 266 y el final; la normal empieza en 134; los voladores caen a los 117 pasos.
ed('Ytx_BotR', [('        set Ink_G[i] = CreateGroup()\n', '''        set Ink_G[i] = CreateGroup()
        // v34u: la R normal se salta la primera mitad de la ventisca (4 s en lugar de 8).
        if Tec_RC > 0 then
            set Ink_RcDe[i] = 1
            set Ink_Rc[i] = 133
        endif
'''), ('1, 350., 900., 250.)', '1, 350., 900., 250. - 133. * I2R(Tec_RC))')])
# Shinigami: prisión de 0 a 333; la normal salta de 61 a 228 (5 s; manos a los 60 y 240).
ed('Shi_BotR', [('    set Ink_D[i] = I2R(s)\n', '''    set Ink_D[i] = I2R(s)
    // v34u: la R normal salta de 61 a 228 (5 s en lugar de 10).
    if Tec_RC > 0 then
        set Ink_RcDe[i] = 61
        set Ink_Rc[i] = 167
    endif
''')])
# Lob: Luna de sangre.
cambia('''    if x then
        set s = 14.
    endif
    call Cop_Punto(150., 1200.)
''', '''    if x then
        set s = 14.
    endif
    // v34u: la R normal, la mitad (5 s; desatada 7).
    if Tec_RC > 0 then
        set s = s * 0.5
    endif
    call Cop_Punto(150., 1200.)
''')
# Cairne: tótems y Estampida de los ancestros.
ed('Cop_Estampida', [('            set Cop_NT[i] = 333\n', '            set Cop_NT[i] = 333 - 166 * Tec_RC\n'),
                     ('        set Cop_NT[i] = 333\n', '        // v34u: la R normal, 5 s.\n        set Cop_NT[i] = 333 - 166 * Tec_RC\n')])
# Fénix: el huevo sale 1,2 s después; se recuerda por jugador.
ed('Fnx_R', [('    call Cop_Punto(300., 1500.)\n', '    call Cop_Punto(300., 1500.)\n    // v34u: R normal: huevo de 5 s.\n    set Fnx_RcP[p] = Tec_RC\n')])
ed('Fnx_Huevo', [('    set Fnx_NT[i] = 333\n', '''    set Fnx_NT[i] = 333
    if Fnx_RcP[p] > 0 then
        set Fnx_NT[i] = 167
        set Fnx_RcP[p] = 0
    endif
''')])
# Ivan: a doble paso (y la copia, 5 s); también la R al 50 % de su pasiva.
ed('Ivn_OcasoEn', [('    set Ivo_M[s] = m\n', '    set Ivo_M[s] = m\n    // v34u: R normal (o la de la pasiva): a doble paso, 5 s.\n    set Ivo_Rc[s] = Tec_RC > 0 or m < 1.\n'),
                   ('        set Cop_NT[i] = 334\n', '        set Cop_NT[i] = 334\n        if Ivo_Rc[s] then\n            set Cop_NT[i] = 167\n        endif\n')])
ed('Ivn_OcasoTick', [('            call Ivn_OcasoPaso(s, k)\n', '''            call Ivn_OcasoPaso(s, k)
            if Ivo_Rc[s] and k < 100 then
                set k = k + 1
                set Ivo_K[s] = k
                call Ivn_OcasoPaso(s, k)
            endif
''')])

cambia('v34s: Q W E R cargadas aparte. v34t: niveles propios en todos.',
       'v34s: Q W E R cargadas aparte. v34t: niveles propios en todos. v34u: R normal corta.')
assert 'v34u:' in src
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('cambio de bytes', len(src) - len(src0))
