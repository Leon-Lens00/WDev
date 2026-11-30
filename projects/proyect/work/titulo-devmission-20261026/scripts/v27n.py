#!/usr/bin/env python3
"""v27n (29/11/2026), sobre v27m. Música +35 % y al mismo nivel.

Leon: "tambien sube los sonidos de la musica en 35%, adicional las musicas que agregamos ultimo suenan muy bajo
verifiquemos que todos esten a un promedio de sonido para que musicas que por defecto tengan un audio bajo se suban mas
y esten a nivel de las demas".
- Temas de oleada y de diálogo (Ronda_TemaCrear): volumen 84 -> 113 (×1,35).
- Archivos (musica_v27n.py): OleadaTema15-17, IntroCancion y PresTema igualados por energía media.
Uso: v27n.py ENTRADA_V27M.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src
src = src.replace('\r\n', '\n')


def cambia(viejo, nuevo, veces=1):
    global src
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:200])
    src = src.replace(viejo, nuevo)


cambia('''    call SetSoundChannel(Ronda_TemaNuevo, 0)
    call SetSoundVolume(Ronda_TemaNuevo, 84)
''', '''    call SetSoundChannel(Ronda_TemaNuevo, 0)
    // v27n: 84 -> 113 (+35 %, Leon).
    call SetSoundVolume(Ronda_TemaNuevo, 113)
''')
var = ''
mm = re.search(r'call Reg\("inicio v27m-([a-z0-9-]+)"\)', src)
if mm:
    var = mm.group(1)
    cambia('call Reg("inicio v27m-%s")' % var, 'call Reg("inicio v27n-%s")' % var)
for x, y in (('call PreloadGenEnd("lat\\\\v27m-1.txt")', 'call PreloadGenEnd("lat\\\\v27n-1.txt")'),
             ('"lat\\\\v27m-lan-j"', '"lat\\\\v27n-lan-j"'),
             ('"lat\\\\v27m-registro-j"', '"lat\\\\v27n-registro-j"')):
    assert src.count(x) <= 1, x
    src = src.replace(x, y)
assert 'v27m-' not in re.sub(r'//[^\n]*', '', src), 'quedan nombres v27m'
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v27n: música a 113', var and '(registro %s)' % var)
