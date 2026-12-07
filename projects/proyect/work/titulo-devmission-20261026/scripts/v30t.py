#!/usr/bin/env python3
"""v30t (04/12/2026), sobre v30s. Balance de Q, W, E y R por alcance (Leon: las de área se aprovechan mejor que las que
recorren mucho). Presupuesto por enemigo en T6: Q 2900, W/E 2000, R 5800, por alcance x1,3 (un blanco), x1 (área media),
x0,7 (área grande o recorrido largo), x0,6 (casi toda la pantalla). Se cambia Tec_Base (la escala T6/Base): sube o baja
la técnica entera sin tocar cómo funciona.
- Suben: Invoker Q x1,67, W x2,8, E x2,33; Fénix Q x3,33; Yetix Q x3; Lob Q x1,67; Shinigami Q x3,2.
- Bajan: Invoker R x0,3; Fénix R x0,36; Yetix R x0,47; Lob R x0,32; Shinigami E x0,4 y R x0,35; Ivan Q x0,45.
- Torreta del Soldado: 40 por ráfaga (antes 110): ~3300 en 20 s a un blanco.
- Pasivas del Invoker: Sun Strike y EMP con la mitad del área (400 y 350).
- Shinigami R: el estallido final usaba Tec_Base[163] como daño; ahora 5800 fijo, escalado como el resto.
- Libro: cifras de esas técnicas a su nuevo valor en T6.
Uso: v30t.py ENTRADA_V30S.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'Lsg_Par' in src and 'v30t:' not in src and 'Lan_Reg' not in src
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


# ---------------------------------------------------------------- escalas
BASES = {48: ('2900.0', '1740.'), 51: ('5800.0', '18100.'), 55: ('2900.0', '970.'), 58: ('5800.0', '12300.'),
         89: ('2900.0', '870.'), 92: ('5800.0', '16100.'), 95: ('2900.0', '1740.'), 97: ('2100.0', '750.'),
         98: ('5800.0', '19300.'), 101: ('2100.0', '900.'), 107: ('250.0', '556.'), 160: ('2900.0', '900.'),
         162: ('2100.0', '5250.'), 163: ('5800.0', '16600.')}
for x, (viejo, nuevo) in BASES.items():
    cambia(f'    set Tec_Base[{x}] = {viejo}\n', f'    // v30t: balance por alcance (antes {viejo}).\n    set Tec_Base[{x}] = {nuevo}\n')
cambia('call Shi_Golpe(p, Ink_Fac[i], Ink_AFac[i], x, y, 1500., Tec_Base[163], 0., null)',
       'call Shi_Golpe(p, Ink_Fac[i], Ink_AFac[i], x, y, 1500., 5800., 0., null)')
cambia('    call Ink_Area(i, ex, ey, 90., 110.)\n', '    // v30t: 40 por ráfaga (antes 110).\n    call Ink_Area(i, ex, ey, 90., 40.)\n')
cambia('''            set Cop_Fac = Tec_FacAb(p, 'AVqS')
            call Ink_Sol(p, GetUnitX(e), GetUnitY(e), 1.)''', '''            set Cop_Fac = Tec_FacAb(p, 'AVqS')
            // v30t: mitad del área (400).
            call Ink_Sol(p, GetUnitX(e), GetUnitY(e), 0.5)''')
cambia('''        set Cop_Fac = Tec_FacAb(p, 'AVqE')
        call Ink_Emp(p, GetUnitX(b), GetUnitY(b), 1.)''', '''        set Cop_Fac = Tec_FacAb(p, 'AVqE')
        // v30t: mitad del área (350).
        call Ink_Emp(p, GetUnitX(b), GetUnitY(b), 0.5)''')

# ---------------------------------------------------------------- libro
for viejo, nuevo in [
        ('"cae una gota de sangre (200 a 150)."', '"cae una gota de sangre (330 a 150)."'),
        ('"|cffff4040(1200 a 400).|r"', '"|cffff4040(2000 a 400).|r"'),
        ('"de lobos gigantes cada 3 s (350 a 300),"', '"de lobos gigantes cada 3 s (110 a 300),"'),
        ('"misiles de sangre (400 a 300), 3 nubes"', '"misiles de sangre (130 a 300), 3 nubes"'),
        ('"gigantes (180 a 350), copia que caza y"', '"gigantes (60 a 350), copia que caza y"'),
        ('"4 lobos. Al final, estallido de 4000."', '"4 lobos. Al final, estallido de 1300."'),
        ('"tomando impulso y cae con fuerza: 350"', '"tomando impulso y cae con fuerza: 1050"'),
        ('"que se deslizan y 3 Yetix voladores (900"', '"que se deslizan y 3 Yetix voladores (420"'),
        ('"de picos (1000, congela 3 s) y el"', '"de picos (470, congela 3 s) y el"'),
        ('hielo: 4000 a 600."', 'hielo: 1900 a 600."'),
        ('daño fuerte a 700 y"', 'daño fuerte a 350 y"'),
        ('daño a 800 (4 veces"', 'daño a 400 (2 veces"'),
        ('"(220 a 350) cada 0,6 s, 0,06 s menos"', '"(90 a 350) cada 0,6 s, 0,06 s menos"'),
        ('mano demoníaca: 440 y 440 a 450. Las"', 'mano demoníaca: 180 y 180 a 450. Las"'),
        ('n de 1500 durante 10 s (90 cada"', 'n de 1500 durante 10 s (30 cada"'),
        ('"2 en 2 y arrastran al centro (700);"', '"2 en 2 y arrastran al centro (250);"'),
        ('la cruzan al azar (350). Una"', 'la cruzan al azar (120). Una"'),
        ('"mano gigante golpea 3 veces (1000) y 2"', '"mano gigante golpea 3 veces (350) y 2"')]:
    cambia(viejo, nuevo)

out = src.replace('\n', '\r\n') if crlf else src
Path(sys.argv[2]).write_bytes(out.encode('latin-1'))
print('v30t listo')
