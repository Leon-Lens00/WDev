#!/usr/bin/env python3
"""v34x (09/12/2026), sobre v34w (y v34w-8). Leon (captura de la tienda): «ajustemos profundidad de elementos» y «el
icono en grande no cambiaba segun el elemento seleccionado».
- Iconos de la tienda a 200 (antes 280) y marco del elegido a 196 (antes 278): los iconos de los lados quedaban más
  lejos del ojo que el centro del panel (300) y el panel se dibujaba encima (iconos apagados, marco invisible).
- El icono grande se crea de nuevo al elegir (cambiar la piel de una pieza ya creada no funciona; Cua_Pintar hace
  lo mismo). Oro algo más abajo (192).
Uso: v34x.py ENTRADA_V34W.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v34w:' in src and 'v34x:' not in src and len(sys.argv) == 3
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


def funcion(nombre):
    m = re.search(r'\n( *)function ' + nombre + r' takes [^\n]*\n.*?\n\1endfunction\n', src, re.S)
    assert m and len(re.findall(r'\n *function ' + nombre + ' takes', src)) == 1, nombre
    return m.group(0)[1:]


def ed(nombre, pares):
    global src
    f = funcion(nombre)
    f2 = f
    for viejo, nuevo, *n in pares:
        assert f2.count(U(viejo)) == (n[0] if n else 1), (nombre, f2.count(U(viejo)), viejo[:80])
        f2 = f2.replace(U(viejo), U(nuevo))
    assert src.count(f) == 1
    src = src.replace(f, f2)


ed('Tnd_Icono', [('280.', '200.', 2)])
ed('Tnd_Crear', [("'utM0', 278.", "'utM0', 196.")])
ed('Tnd_Ver', [('* 278.', '* 196.')])
# Icono grande nuevo (después de Tnd_Ver).
f = funcion('Tnd_Ver')
src = src.replace(f, f + U('''
// v34x: icono grande nuevo con la piel de m (una pieza ya creada no cambia de piel).
function Tnd_GrandePon takes integer p, integer m returns nothing
    local integer h
    if Tnd_Grande[p] != null then
        set h = GetHandleId(Tnd_Grande[p])
        call FlushChildHashtable(Title_HT, h)
        call FlushChildHashtable(Esc_HT, h)
        call RemoveSavedInteger(UI_HT, 4, h)
        call RemoveUnit(Tnd_Grande[p])
    endif
    set Tnd_Grande[p] = Tnd_Icono(p, 1370., 300., 140., Tnd_Tex(p, m))
    call Title_Show(Tnd_Grande[p], Tnd_Ab[p])
endfunction
'''), 1)
ed('Tnd_Abrir', [('        call Sel_Mover(Tnd_Marca[p], Tnd_PX[Tnd_Sel[p]], Tnd_PY[Tnd_Sel[p]], 278.)\n        call Title_Skin(Tnd_Grande[p], Tnd_Tex(p, Tnd_Sel[p]))\n',
                  '        call Sel_Mover(Tnd_Marca[p], Tnd_PX[Tnd_Sel[p]], Tnd_PY[Tnd_Sel[p]], 196.)\n'),
                 ('    set Tnd_Ab[p] = on\n    call Tnd_Ver(p, on)\n', '    set Tnd_Ab[p] = on\n    call Tnd_Ver(p, on)\n    if on then\n        call Tnd_GrandePon(p, Tnd_Sel[p])\n    endif\n')])
ed('Tnd_Hit', [('        call Sel_Mover(Tnd_Marca[p], Tnd_PX[k], Tnd_PY[k], 278.)\n        call Title_Skin(Tnd_Grande[p], Tnd_Tex(p, k))\n',
                '        call Sel_Mover(Tnd_Marca[p], Tnd_PX[k], Tnd_PY[k], 196.)\n        call Tnd_GrandePon(p, k)\n')])
ed('Tnd_Pintar', [('0.017, 1370., 186., true)', '0.017, 1370., 192., true)')])
cambia('v34w: tienda en el menú de escenarios; R con 4 niveles.',
       'v34w: tienda en el menú de escenarios; R con 4 niveles. v34x: profundidad de la tienda e icono grande.')
assert 'v34x:' in src
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v34x: cambio de bytes', len(src) - len(Path(sys.argv[1]).read_bytes()))
