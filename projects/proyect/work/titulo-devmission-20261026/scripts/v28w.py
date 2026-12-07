#!/usr/bin/env python3
"""v28w (01/12/2026), sobre v28v. Leon: "hagamos que aplique radial con Q y W, asi habra tornado radial como meteorito
tambien, ira de acuerdo con que habilidad se usa, y uso Q, habra posibilidad que ese cast venga con radial, lo mismo con
W y E".

Pasiva 102 (Lanzamiento en círculo): al lanzar, 30 % de que la misma técnica salga además en las otras 7 direcciones
(cada 45° desde la dirección lanzada), con el factor de la pasiva (AVqR):
- Q: 7 meteoritos más, cada uno a la distancia del lanzado y rodando hacia fuera.
- W: 7 tornados más desde el héroe.
- E: el anillo de Deafening Blast (como en v28v).
Uso: v28w.py ENTRADA_V28V.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:200])
    src = src.replace(viejo, nuevo)


def funcion(nombre):
    m = re.search(r'^( *)function ' + re.escape(nombre) + r' takes[^\n]*\n', src, re.M)
    assert m, nombre
    fin = src.index('\n' + m.group(1) + 'endfunction\n', m.end()) + len(m.group(1)) + len('endfunction\n') + 1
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


assert 'v28v' in src and 'v28w' not in src

viejo = funcion('Ink_Radial')
cambia(viejo, '''// v28w: pasiva Lanzamiento en círculo: al lanzar Q (t 1), W (t 2) o E (t 3), 30 % de que la misma técnica salga además
// en las otras 7 direcciones (cada 45°) con el factor de la pasiva; la E da el anillo de Deafening Blast.
// Usa Cop_HX, Cop_HY, Cop_LA y Cop_LD del lanzamiento.
function Ink_Radial takes integer p, integer t returns nothing
    local integer k = 1
    local real a
    local real x
    local real y
    if Tec_Niv[p * 200 + 102] <= 0 or GetRandomReal(0., 1.) >= 0.3 then
        return
    endif
    if t == 3 then
        set Cop_Fac = Tec_FacAb(p, 'AVqR')
        call Ink_Anillo(p, GetUnitX(Game_Hero[p]), GetUnitY(Game_Hero[p]))
        return
    endif
    loop
        exitwhen k > 7
        set a = Cop_LA + k * bj_PI / 4.
        set Cop_Fac = Tec_FacAb(p, 'AVqR')
        if t == 1 then
            set x = Cop_HX + Cop_LD * Cos(a)
            set y = Cop_HY + Cop_LD * Sin(a)
            if Cop_Dentro(x, y) then
                call Ink_Meteoro(p, x, y, a, 1.)
            endif
        else
            call Ink_Tornado(p, Cop_HX, Cop_HY, a, 3200.)
        endif
        set k = k + 1
    endloop
endfunction
''')
cambia_en('Ink_BotQ', '    call Ink_Radial(p)\n', '    call Ink_Radial(p, 1)\n')
cambia_en('Ink_BotW', '    call Ink_Radial(p)\n', '    call Ink_Radial(p, 2)\n')
cambia_en('Ink_BotE', '    call Ink_Radial(p)\n', '    call Ink_Radial(p, 3)\n')
cambia('''    set Cua_Nom[102] = "Blast en círculo"
    set Cua_Des[102] = "Pasiva: al lanzar Q, W o E, a veces|nun Deafening Blast en círculo."
''', '''    // v28w: la técnica lanzada sale en círculo.
    set Cua_Nom[102] = "Lanzamiento en círculo"
    set Cua_Des[102] = "Pasiva: al lanzar Q, W o E, a veces|nsale también en todas direcciones."
''')
lineas = ['Al lanzar Q, W o E, a veces la técnica', 'sale también en las otras 7 direcciones:',
          'Q 7 meteoritos más, W 7 tornados más y', 'E un Deafening Blast en círculo.', '', '', '',
          '|cff808080Probabilidad del 30 %.|r']
assert all(len(l.replace('|cff808080', '').replace('|r', '')) <= 42 for l in lineas)
bloque = re.search(r'    set Hab_Nom\[102\] = "[^\n]*\n(    set Hab_L\[\d+\] = "[^\n]*\n){8}', src)
assert bloque and src.count(bloque.group(0)) == 1
src = src.replace(bloque.group(0), '    // v28w: Lanzamiento en círculo.\n    set Hab_Nom[102] = "%s"\n' % U('Lanzamiento en círculo (pasiva)') +
                  ''.join('    set Hab_L[%d] = "%s"\n' % (816 + l, U(t)) for l, t in enumerate(lineas)))

assert src.count('v28w') == 3, src.count('v28w')
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v28w: Lanzamiento en círculo según la técnica')
