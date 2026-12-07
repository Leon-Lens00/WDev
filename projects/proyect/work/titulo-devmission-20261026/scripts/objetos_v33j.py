"""v33j (07/12/2026): 'upjE', copia de 'dumi' (dummy.mdl, Amrf/Aloc/Avul) con inclinación máxima 0 (umxp, umxr) para
el efecto de la presentación de jefes: 'dumi' es un soldado de a pie y se inclinaba con el terreno.
Uso: objetos_v33j.py W3U_ENTRADA W3U_SALIDA"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import parse, encode

b = Path(sys.argv[1]).read_bytes()
v, t = parse(b)
assert encode(v, t) == b
fila = [r for r in t[1] if r[1] == b'dumi']
assert len(fila) == 1 and not [r for r in t[1] if r[1] == b'upjE']
base, _, mods = fila[0]
fin = mods[0][3]
F0 = struct.pack('<f', 0.)
nuevos = [m for m in mods if m[0] not in (b'umxp', b'umxr', b'unam')]
nuevos += [(b'umxp', 1, F0, fin), (b'umxr', 1, F0, fin), (b'unam', 3, b'Jefe presentacion (v33j)', fin)]
t[1].append((base, b'upjE', nuevos))
o = encode(v, t)
assert encode(*parse(o)) == o
Path(sys.argv[2]).write_bytes(o)
print('w3u: +upjE (dumi sin inclinación)')
