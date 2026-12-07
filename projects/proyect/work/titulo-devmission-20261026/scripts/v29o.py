#!/usr/bin/env python3
"""v29o (01/12/2026), sobre v29n. Leon: "no juntaba almas verdes al matar, fix a ello, y con la pasiva al aplicar
impale a una unidad la maldecira tambien para que al morir tome su alma y genere una azul".

- Las almas verdes vuelven al modelo de v29m (PossessionMissile, que ya es verde): AvengerMissile, puesto en v29n, sólo
  tiene partículas y estela, y un alma casi quieta no se veía (el registro de v29n sí contaba 121 almas).
- El empalamiento de la Marca de la muerte también maldice 10 s: si muere después, se levanta y da un alma azul.
Sólo -prueba: registro lat\\v29o-1.txt.
Uso: v29o.py ENTRADA_V29N.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')
assert 'v29n' in src and 'v29o' not in src and 'Shi_Maldecir' in src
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


VERDE = r'Abilities\\Weapons\\AvengerMissile\\AvengerMissile.mdl'
POSESION = r'Abilities\\Spells\\Undead\\Possession\\PossessionMissile.mdl'
for n in ['Shi_Cosecha', 'Shi_Llega', 'Shi_Alma']:
    cambia_en(n, VERDE, POSESION)
assert src.count(VERDE) == 1  # queda la de los portales (Por_Fx)
cambia(r'''    // v29n: almas verdes y maldición.
    call Preload("Abilities\\Weapons\\AvengerMissile\\AvengerMissile.mdx")
''', r'''    // v29n: maldición (v29o: las almas verdes vuelven a PossessionMissile; AvengerMissile lo usan los portales).
    call Preload("Abilities\\Weapons\\AvengerMissile\\AvengerMissile.mdx")
''')
cambia_en('Shi_Pasivas', '''            set Shi_ImpCd[p] = ahora + 0.8
''', '''            set Shi_ImpCd[p] = ahora + 0.8
            // v29o: también lo maldice; si muere después, se levanta y da un alma azul.
            call Shi_Maldecir(p, b)
''')
cambia('// ---------------------------------------------------------------- almas verdes (orbitan; v29n, antes moradas) y azules\n',
       '// ---------------------------------------------------------------- almas verdes (orbitan; PossessionMissile) y azules\n')
LINEAS = ['Tus disparos marcan 8 s y a veces una', 'cadena empala al blanco, lo maldice 10 s',
          'y cae (300). Si muere, una cadena tuya', 'trae su alma azul (hasta 5): +50 de',
          'área a tu técnica siguiente por cada', 'una. Toda baja tuya suelta un alma',
          'verde (cura 1 %); las de los marcados', 'buscan antes a otro enemigo a 600.']
f = funcion('Hab_Datos')
g = f
assert all(len(l) <= 42 for l in LINEAS)
for l, s in enumerate(LINEAS):
    pat = re.compile(r'    set Hab_L\[%d\] = "[^"\n]*"\n' % (164 * 8 + l))
    assert len(pat.findall(g)) == 1, l
    g = pat.sub(lambda m: U('    set Hab_L[%d] = "%s"\n' % (164 * 8 + l, s)), g)
src = src.replace(f, g)
cambia('    set Cua_Des[164] = "Pasiva: marca y empala;|nsus almas azules dan área."\n',
       '    set Cua_Des[164] = "Pasiva: marca, empala y maldice;|nsus almas azules dan área."\n')

if PRUEBA:
    cambia('call PreloadGenEnd("lat\\\\v29n-1.txt")', 'call PreloadGenEnd("lat\\\\v29o-1.txt")')
    cambia('call Reg("inicio v29n-prueba")', 'call Reg("inicio v29o-prueba")')

src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v29o listo', 'prueba' if PRUEBA else 'normal')
