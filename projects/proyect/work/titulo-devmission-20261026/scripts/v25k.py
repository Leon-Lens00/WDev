#!/usr/bin/env python3
"""v25k (26/11/2026), sobre el j de v25j: más daño de técnicas al jefe, recargas más cortas y munición al matar al jefe.

Leon (26/11): "aumenta el daño que hacen los poderes al jefe, actualmente solo hace un 25 %, ahora será 65 %, rebajemos
un 25 % los CD de las habilidades QWER etc también, y un 40 a la R"; "adicional, las armas se renovarán sus balas al
derrotar al jefe".
- Jefe: recibe el 65 % del daño que no es de armas (se le devuelve el 35 %; antes el 75 %).
- Recargas de personaje (Q W E R X T A S) × 0,75; la R × 0,6. Aquí los 50 textos del libro V (Hab_L "Recarga N s");
  los puentes (acdn y su texto) en objetos_v25k.py. La pasiva Afterimage (4 s) no cambia.
- Al morir cada jefe, munición llena en todas las armas de todos (ArmC_Municion, como al salir el jefe).
Uso: v25k.py ENTRADA.j SALIDA.j
"""
import re
import struct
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


# --- Jefe: 65 % del daño de técnicas ---
cambia('''// v24l: el jefe recibe el 25 % del daño que no es de armas: se le devuelve el 75 % antes del golpe; si no cabe en
''', '''// v24l: el jefe recibe el 25 % del daño que no es de armas: se le devuelve el 75 % antes del golpe; si no cabe en
// (v25k: recibe el 65 %, se le devuelve el 35 %.)
''')
cambia('''                call Jefe_Resiste(GetTriggerUnit(), 0.75 * GetEventDamage())''',
       '''                call Jefe_Resiste(GetTriggerUnit(), 0.35 * GetEventDamage())''')

# --- Munición llena al morir el jefe ---
cambia('''        call ExecuteFunc("Premio_Dar")
        call DevJefe_Limpiar()
''', '''        call ExecuteFunc("Premio_Dar")
        // v25k: munición llena en todas las armas al derrotar al jefe.
        call ExecuteFunc("ArmC_Municion")
        call DevJefe_Limpiar()
''')

# --- Recargas en el libro V ---
nom = {int(a): b for a, b in re.findall(r'set Hab_Nom\[(\d+)\] = "([^"]*)"', src)}


def _cd(m):
    i = int(m.group(2))
    x = i // 8
    assert i % 8 == 7, i
    tecla = re.search(r'\|cffffcc00(.)\|r', nom[x]).group(1)
    # Como en objetos_v25k.py (acdn en float de 4 bytes, round a 2 decimales), para que el libro diga lo mismo.
    v = struct.unpack('<f', struct.pack('<f', float(m.group(3).replace(',', '.'))))[0]
    v = round(v * (0.6 if tecla == 'R' else 0.75), 2)
    t = ('%.2f' % v).rstrip('0').rstrip('.').replace('.', ',')
    _cd.n += 1
    return m.group(1) + t + m.group(4)


_cd.n = 0
src = re.sub(r'(set Hab_L\[(\d+)\] = "[^"]*Recarga )([0-9]+(?:,[0-9]+)?)( s)', _cd, src)
assert _cd.n == 50, _cd.n

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v25k: jefe 65 %, recargas ×0,75 (R ×0,6), munición al matar al jefe')
