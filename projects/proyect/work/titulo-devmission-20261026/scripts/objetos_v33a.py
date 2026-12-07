"""v33a (06/12/2026): mejora 'Rdjv' del w3q a +25 % de vida de los jefes por jugador de más (antes +75 %, Leon).
Uso: objetos_v33a.py W3Q_ENTRADA W3Q_SALIDA"""
import struct
import sys
from pathlib import Path

b = Path(sys.argv[1]).read_bytes()
cam = [(b'gba1', struct.pack('<f', 0.75), struct.pack('<f', 0.25)), (b'gmo1', struct.pack('<f', 0.75), struct.pack('<f', 0.25))]
for mid, v0, v1 in cam:
    i = b.index(b'Rdjv')
    j = b.index(mid, i)
    k = j + 4 + 4 + 4 + 4  # id, tipo, nivel, dato
    assert b[k:k + 4] == v0, (mid, b[k:k + 4])
    b = b[:k] + v1 + b[k + 4:]
assert b.count(b'Vida de jefe por jugador (+75 %)') == 1
b = b.replace(b'Vida de jefe por jugador (+75 %)', b'Vida de jefe por jugador (+25 %)')
Path(sys.argv[2]).write_bytes(b)
print('w3q: Rdjv +25 % por nivel')
