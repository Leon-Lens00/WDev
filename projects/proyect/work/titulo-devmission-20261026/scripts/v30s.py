#!/usr/bin/env python3
"""v30s (04/12/2026), sobre v30r. Auditoría de Q, W, E y pasivas.
- Invoker, anillo de Deafening Blast (E, el círculo de la 102 y los 5 anillos de la R): busca en su círculo, hasta
  1000, cada 2 pasos (antes cada paso). Es un disco: no se salta a nadie, sólo golpea 0,03 s después.
- Lob, sangrado: la salpicadura de cada segundo sale en la mitad de los que sangran cada vez (cada uno cada 2 s); el
  daño sigue cada segundo y el efecto de hemorragia sigue fijo.
Uso: v30s.py ENTRADA_V30R.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'TT_Vivo' in src and 'v30s:' not in src and 'Lan_Reg' not in src
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


def funcion(nombre):
    m = re.search(r'^ *function ' + nombre + r' takes.*?^ *endfunction\n', src, re.S | re.M)
    assert m, nombre
    return m.group(0)


def cambia_en(nombre, viejo, nuevo, veces=1):
    global src
    f = funcion(nombre)
    viejo, nuevo = U(viejo), U(nuevo)
    assert f.count(viejo) == veces, (nombre, f.count(viejo), viejo[:160])
    src = src.replace(f, f.replace(viejo, nuevo))


def reemplaza(nombre, nuevo):
    global src
    f = funcion(nombre)
    src = src.replace(f, U(nuevo.lstrip('\n')))


def antes_de(nombre, codigo):
    global src
    f = funcion(nombre)
    src = src.replace(f, U(codigo.lstrip('\n')) + '\n' + f)


def despues_de(nombre, codigo):
    global src
    f = funcion(nombre)
    src = src.replace(f, f + '\n' + U(codigo.lstrip('\n')))


# ---------------------------------------------------------------- Invoker
cambia_en('Ink_PasoAnillo', '''    call Ink_Tocan(Ink_P[i], Ink_X[i], Ink_Y[i], r)
''', '''    // v30s: cada 2 pasos y en el último (antes cada paso; el círculo llega a 1000).
    if ModuloInteger(Ink_K[i], 2) == 0 or Ink_K[i] >= 30 then
        call Ink_Tocan(Ink_P[i], Ink_X[i], Ink_Y[i], r)
    else
        call GroupClear(Ink_Grupo)
    endif
''')

# ---------------------------------------------------------------- Lob
cambia_en('Lob_Tick', '''    set Lsg_K = Lsg_K + 1
    if Lsg_K >= 33 then
        set Lsg_K = 0
''', '''    set Lsg_K = Lsg_K + 1
    if Lsg_K >= 33 then
        set Lsg_K = 0
        // v30s: salpicadura a la mitad de los que sangran en cada segundo (antes a todos).
        set Lsg_Par = 1 - Lsg_Par
''')
cambia_en('Lob_Tick', '''                    call DestroyEffect(AddSpecialEffectTarget("Objects\\\\Spawnmodels\\\\Human\\\\HumanBlood\\\\HumanBloodFootman.mdl", u, "chest"))
''', '''                    if ModuloInteger(m, 2) == Lsg_Par then
                        call DestroyEffect(AddSpecialEffectTarget("Objects\\\\Spawnmodels\\\\Human\\\\HumanBlood\\\\HumanBloodFootman.mdl", u, "chest"))
                    endif
''')
cambia('integer Chat_LimpN = 0\n', 'integer Chat_LimpN = 0\n// v30s: mitad de los que sangran que salpica en este segundo.\ninteger Lsg_Par = 0\n')

out = src.replace('\n', '\r\n') if crlf else src
Path(sys.argv[2]).write_bytes(out.encode('latin-1'))
print('v30s listo')
