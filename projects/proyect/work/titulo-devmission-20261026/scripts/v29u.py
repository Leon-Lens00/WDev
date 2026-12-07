#!/usr/bin/env python3
"""v29u (01/12/2026), sobre v29t. Nubes de sangre de Lob: con un solo enemigo van todas a él, con más se reparten
(cada una prefiere un blanco libre); más rápidas (40 por paso, gigantes 30); nubes de la E ×2 (2,4) a ras de suelo y
rayo desde el cuerpo del modelo (BloodCloud lo tiene a 400 × escala).
Sólo -prueba: registro lat\\v29u-1.txt.
Uso: v29u.py ENTRADA_V29T.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')
assert 'v29t' in src and 'v29u' not in src and 'Lob_PasoNube' in src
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

# Reparto: cada nube prefiere un enemigo que no tenga otra nube; con un solo enemigo van todas a él.
cambia('// v29s Nube de sangre (tipo 48', r'''// v29u: cuántas otras nubes del jugador tienen a u de blanco.
function Lob_NubeOcupa takes integer i, unit u returns integer
    local integer j = 0
    local integer n = 0
    loop
        exitwhen j >= Ink_N
        if j != i and Ink_T[j] == 48 and Ink_P[j] == Ink_P[i] and Ink_G[j] != null then
            if FirstOfGroup(Ink_G[j]) == u then
                set n = n + 1
            endif
        endif
        set j = j + 1
    endloop
    return n
endfunction
// v29u: blanco de la nube i a r: cerca, mejor si sangra, y sobre todo libre de otras nubes (se reparten).
function Lob_NubeBlanco takes integer i, real r returns unit
    local integer p = Ink_P[i]
    local real x = Ink_X[i]
    local real y = Ink_Y[i]
    local unit u
    local real d
    local real m = 999999999.
    set Lob_Ult = null
    call Ink_Tocan(p, x, y, r)
    loop
        set u = FirstOfGroup(Ink_Grupo)
        exitwhen u == null
        call GroupRemoveUnit(Ink_Grupo, u)
        set d = ( GetUnitX(u) - x ) * ( GetUnitX(u) - x ) + ( GetUnitY(u) - y ) * ( GetUnitY(u) - y ) + 10000.
        if Lob_Sangra(p, u) > 0 then
            set d = d * 0.5
        endif
        set d = d * ( 1. + 8. * I2R(Lob_NubeOcupa(i, u)) )
        if d < m then
            set m = d
            set Lob_Ult = u
        endif
    endloop
    return Lob_Ult
endfunction
// v29s Nube de sangre (tipo 48''')
cambia_en('Lob_PasoNube', '''    if u == null and ModuloInteger(k, 8) == 0 then
        call GroupClear(Ink_G[i])
        set u = Lob_Objetivo(p, x, y, r)
''', '''    if ModuloInteger(k, 8) == 0 and ( u == null or Lob_NubeOcupa(i, u) > 0 ) then
        call GroupClear(Ink_G[i])
        set u = Lob_NubeBlanco(i, r)
''')
# Rápidas: 40 por paso (la gigante 30).
cambia_en('Lob_PasoNube', '    local real v = 14. * Ink_AFac[i]\n', '    local real v = 40. * Ink_AFac[i]\n')
cambia_en('Lob_PasoNube', '        set v = 10. * Ink_AFac[i]\n', '        set v = 30. * Ink_AFac[i]\n')
# El rayo sale de la nube: en BloodCloud el cuerpo está a 400 por escala; la pieza ya va a ras (altura 0).
cambia_en('Lob_PasoNube', '    local real z = 230.\n', '    local real z = 912. * Ink_AFac[i]\n')
cambia_en('Lob_PasoNube', '        set z = 480.\n', '        set z = 1520. * Ink_AFac[i]\n')
# Nubes normales ×2 (1,2 → 2,4); altura de vuelo 0 para que el modelo no suba más.
cambia_en('Lob_Nube', '    local real s = 1.2 * afac\n', '    local real s = 2.4 * afac\n')
cambia_en('Lob_Nube', '    local real z = 230.\n', '    local real z = 0.\n')
cambia_en('Lob_Nube', '        set z = 480.\n', '        set z = 0.\n')
cambia('// la nube se posa sobre su blanco (14 por paso; la gigante 10).',
       '// la nube se posa sobre su blanco (14 por paso; la gigante 10). v29u: se reparten (Lob_NubeBlanco), van a 40 por\n'
       '// paso (gigante 30), nube ×2 (2,4) a ras y rayo desde el cuerpo del modelo (400 × escala × 0,95).')
if PRUEBA:
    cambia_en('Lob_BotE', '    call Ink_Arrancar()\n', REG('"lob nubes escala=2.4"') + '    call Ink_Arrancar()\n')

if PRUEBA:
    cambia('call PreloadGenEnd("lat\\\\v29t-1.txt")', 'call PreloadGenEnd("lat\\\\v29u-1.txt")')
    cambia('call Reg("inicio v29t-prueba")', 'call Reg("inicio v29u-prueba")')

src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v29u listo', 'prueba' if PRUEBA else 'normal')
