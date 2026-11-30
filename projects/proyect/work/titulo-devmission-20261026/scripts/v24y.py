#!/usr/bin/env python3
"""v24y (26/11/2026), sobre el j de v24x: la mitad de enemigos comunes, más vida y "Pocos pero fuertes" rehecha.

Leon: "llegan a ser muchas unidades... con un 50 % de reducción", comunes "algo más tanques" y rehacer la mutación
que también reducía unidades para que no choque.
- Tandas (DevWave_Entrada vía Mut_Cantidad) y llamadas del jefe (DevJefe_Aplicar) a la mitad (redondeo, mínimo 1).
  Élites y jefes sin cambio.
- Comunes (también los de las llamadas): ×1,5 de vida sobre la que tenían (doble de base + mutaciones).
- Tope en el mapa: el mismo cálculo con máximo 60 (antes 120); con 1 jugador sigue en 13 y 25.
- "Pocos pero fuertes" ya no reduce unidades: pasa a "Curtidos", comunes +25 % de vida y daño por nivel (0,5 por
  valor antes del ×0,5 de comunes; antes +50 % y la cantidad entre 1 + valor).
Uso: v24y.py ENTRADA.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


def tramo_cambia(ini, fin, nuevo):
    """Sustituye desde ini (incluido) hasta fin (excluido)."""
    global src
    ini, fin = U(ini), U(fin)
    assert src.count(ini) == 1, ini[:80]
    i = src.index(ini)
    j = src.index(fin, i)
    src = src[:i] + U(nuevo) + src[j:]




# --- Cantidad de las tandas a la mitad; Pocos pero fuertes ya no divide ---
cambia('''    // v18x: Horda (+20 % por vez) y Pocos pero fuertes (/ (1 + veces)); al menos 1.
    function Mut_Cantidad takes integer a returns integer
        return IMaxBJ(1, R2I(a * ( 1. + RMinBJ(1., 0.2 * Cua_Activa[11]) ) / ( 1 + Cua_Activa[12] ) + 0.5))''',
'''    // v18x: Horda (+20 % por vez); al menos 1. v24y: la mitad de unidades (Leon) y Curtidos (antes Pocos pero fuertes)
    // ya no divide.
    function Mut_Cantidad takes integer a returns integer
        return IMaxBJ(1, R2I(a * 0.5 * ( 1. + RMinBJ(1., 0.2 * Cua_Activa[11]) ) + 0.5))''')

# --- Tope ---
cambia('''        set DevWave_Limite=IMinBJ(( 5 * n * DevWave_Jug + 1 ) / 2, 120)''',
'''        // v24y: máximo 60 (antes 120).
        set DevWave_Limite=IMinBJ(( 5 * n * DevWave_Jug + 1 ) / 2, 60)''')

# --- Llamadas del jefe a la mitad ---
cambia('''        set e=o
''', '''        // v24y: la mitad (al menos 1).
        set e=IMaxBJ(1, ( o + 1 ) / 2)
''')

# --- Curtidos ---
cambia('''        if Cua_Activa[12] > 0 then
            set Mut_Cuenta[12] = Mut_Cuenta[12] + 1
            set f = f + Cua_Activa[12]
            set d = d + Cua_Activa[12]''', '''        // v24y: Curtidos (antes Pocos pero fuertes): sin cambiar la cantidad, +25 % de vida y daño por nivel.
        if Cua_Activa[12] > 0 then
            set Mut_Cuenta[12] = Mut_Cuenta[12] + 1
            set f = f + 0.5 * Cua_Activa[12]
            set d = d + 0.5 * Cua_Activa[12]''')
cambia('''    set Cua_Nom[12] = "Pocos pero fuertes"
    set Cua_Des[12] = "Un cuarto de unidades,|ncon ×2,5 de vida y daño."''', '''    set Cua_Nom[12] = "Curtidos"
    set Cua_Des[12] = "Comunes: +25 % de vida|ny daño por nivel."''')

# --- Comunes ×1,5 de vida ---
cambia('''        set f = f + 1.
''', '''        // v24y: ×1,5 sobre lo anterior (doble de base + mutaciones): la mitad de unidades, más duras (Leon).
        set f = 1.5 * (f + 2.) - 1.
''')

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v24y: mitad de comunes, vida x1,5, tope 60, Curtidos')
