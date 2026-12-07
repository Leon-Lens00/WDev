#!/usr/bin/env python3
"""v29p (01/12/2026), sobre v29o. Leon: "solo poner que las almas u orbes azules sean 6 en total como maximo".

- Almas azules del Shinigami: hasta 6 (antes 5), contando las que lleva y las que vienen por cadena; +50 de área cada
  una. Su lista por jugador pasa de p * 5 a p * 6.
Sólo -prueba: registro lat\\v29p-1.txt.
Uso: v29p.py ENTRADA_V29O.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')
assert 'v29o' in src and 'v29p' not in src and 'Shi_Maldecir' in src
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


cambia_en('Shi_AzulQuitar', 'p * 5 + j', 'p * 6 + j', 4)
cambia_en('Shi_AzulSuma', 'p * 5 + j', 'p * 6 + j', 3)
cambia_en('Shi_AzulSuma', '    if j >= 5 or h == null then\n', '    if j >= 6 or h == null then\n')
cambia_en('Shi_AlmaTick', 'Shi_AzulU[p * 5 + j]', 'Shi_AzulU[p * 6 + j]', 2)
cambia_en('Shi_AzulCadena', '    if Shi_Azul[p] + Shi_AzulVuelo[p] >= 5 then\n', '    if Shi_Azul[p] + Shi_AzulVuelo[p] >= 6 then\n')
cambia('// azul (v29n: hasta 5) suma 50', '// azul (v29p: hasta 6) suma 50')
cambia('// 5 azules entre las que lleva y las que vienen.', '// 6 azules (v29p) entre las que lleva y las que vienen.')
cambia('    set Hab_L[1285] = "(hasta 5): +50 de área a tu técnica"\n', '    set Hab_L[1285] = "(hasta 6): +50 de área a tu técnica"\n')
cambia('    set Hab_L[1315] = "trae su alma azul (hasta 5): +50 de"\n', '    set Hab_L[1315] = "trae su alma azul (hasta 6): +50 de"\n')
assert 'Shi_AzulU[p * 5' not in src and 'Shi_AzulE[p * 5' not in src

if PRUEBA:
    cambia('call PreloadGenEnd("lat\\\\v29o-1.txt")', 'call PreloadGenEnd("lat\\\\v29p-1.txt")')
    cambia('call Reg("inicio v29o-prueba")', 'call Reg("inicio v29p-prueba")')

src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v29p listo', 'prueba' if PRUEBA else 'normal')
