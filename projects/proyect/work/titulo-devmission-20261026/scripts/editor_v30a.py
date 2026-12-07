#!/usr/bin/env python3
"""v30a-editor (02/12/2026): copia para leer el código en el editor.

Leon: "se puede agregar ahi rapidamente en una w3x?". Añade al wtg/wct una carpeta con el war3map.j entero partido en
detonadores de texto personalizado, todos desactivados (no se compilan). No cambia el j real.
No guardar esta copia desde el editor: regeneraría el j desde los detonadores viejos.
Uso: editor_v30a.py war3map.wtg war3map.wct war3map.j SALIDA.wtg SALIDA.wct
"""
import re
import struct
import sys
from pathlib import Path

wtg, wct, j = (Path(a).read_bytes() for a in sys.argv[1:4])
TROZO = 200_000


def cstr(b, i):
    k = b.index(b'\0', i)
    return b[i:k], k + 1


# wtg v7: categorías y variables se recorren; la cuenta de detonadores va justo después; los nuevos al final.
assert wtg[:4] == b'WTG!' and struct.unpack_from('<I', wtg, 4)[0] == 7
nc = struct.unpack_from('<I', wtg, 8)[0]
i, ids = 12, []
for _ in range(nc):
    cid = struct.unpack_from('<I', wtg, i)[0]; _, i = cstr(wtg, i + 4); i += 4; ids.append(cid)
fin_cats = i
i += 4                                    # entero sin uso
nv = struct.unpack_from('<I', wtg, i)[0]; i += 4
for _ in range(nv):
    _, i = cstr(wtg, i); _, i = cstr(wtg, i); i += 16; _, i = cstr(wtg, i)
pos_nt = i
nt = struct.unpack_from('<I', wtg, pos_nt)[0]

# wct v1: cabecera y un texto por detonador (0 si no es de texto).
assert struct.unpack_from('<I', wct, 0)[0] == 1
_, k = cstr(wct, 4)
hl = struct.unpack_from('<I', wct, k)[0]; k += 4 + hl
pos_wnt = k
assert struct.unpack_from('<I', wct, pos_wnt)[0] == nt, 'wtg y wct con distinta cuenta'
k += 4
for _ in range(nt):
    k += 4 + struct.unpack_from('<I', wct, k)[0]
assert k == len(wct), 'wct con datos de más'

# Trozos del j cortados antes de una línea "function"/"globals" (o donde haya salto de línea).
texto = j.decode('latin-1').replace('\r\n', '\n')
trozos, a = [], 0
while a < len(texto):
    b = min(a + TROZO, len(texto))
    if b < len(texto):
        m = texto.rfind('\nfunction ', a + TROZO // 2, b)
        b = m + 1 if m > 0 else texto.rfind('\n', a, b) + 1
    trozos.append(texto[a:b]); a = b
assert ''.join(trozos) == texto

cat = max(ids) + 1
wtg2 = (wtg[:8] + struct.pack('<I', nc + 1) + wtg[12:fin_cats]
        + struct.pack('<I', cat) + 'Código Dev Mission v30a (sólo lectura)'.encode('utf-8') + b'\0' + struct.pack('<I', 0)
        + wtg[fin_cats:pos_nt] + struct.pack('<I', nt + len(trozos)) + wtg[pos_nt + 4:])
wct2 = wct[:pos_wnt] + struct.pack('<I', nt + len(trozos)) + wct[pos_wnt + 4:]
for n, t in enumerate(trozos, 1):
    f = re.search(r'^function (\w+)', t, re.M)
    nombre = f'Código {n:02d} ({f.group(1) if f else "globales"})'
    desc = 'war3map.j de v30a, sólo para leer. Desactivado: no se compila.'
    wtg2 += (nombre.encode('utf-8') + b'\0' + desc.encode('utf-8') + b'\0'
             + struct.pack('<7I', 0, 0, 1, 0, 0, cat, 0))     # comentario, activado, texto, apagado, al inicio, categoría, ECA
    cuerpo = t.replace('\n', '\r\n').encode('latin-1') + b'\0'
    wct2 += struct.pack('<I', len(cuerpo)) + cuerpo
Path(sys.argv[4]).write_bytes(wtg2)
Path(sys.argv[5]).write_bytes(wct2)
print(f'{len(trozos)} detonadores en la categoría {cat}; wtg {len(wtg)} -> {len(wtg2)}, wct {len(wct)} -> {len(wct2)}')
