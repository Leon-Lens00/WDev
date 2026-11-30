#!/usr/bin/env python3
"""v23c (23/11/2026): enemigos de pattack130 por ronda; parte del j.

Los objetos los cambia enemigos_v23c.py (mismos ids); aquí van los datos del script que dependen del modelo:
- UnitHitShape: el área de impacto de nuestras armas es 36 × selección; cada tipo pasa a su selección nueva.
- Sup_Barra: altura de la barra de vida sobre el modelo, de tamanos.json (élites, jefes y ahora también los comunes,
  porque el gigante y la Sidosa son altos).
- Textos de mutaciones que nombraban criaturas viejas: Espinas ("tortugas" = tipos de las rondas 3, 9 y 10) y Red de
  pesca ("tramperos" = el tipo de la ronda 5, ahora Negromancer).
Uso: v23c.py ENTRADA.j SALIDA.j TAMANOS.json [prueba]
"""
import json
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
tam = json.loads(Path(sys.argv[3]).read_text())
prueba = len(sys.argv) > 4 and sys.argv[4] == 'prueba'
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:120])
    src = src.replace(viejo, nuevo)


COMUNES = ['nmcf', 'nlpr', 'ntrh', 'nmtw', 'nmsn', 'nlds', 'nmmu', 'nnsw', 'ntrg', 'ntrd']
assert len(tam) == 29 and all(c in tam for c in COMUNES)

# 1) Áreas de impacto.
n = 0
for rid, d in tam.items():
    pat = re.compile(r"(        call s__UnitHitShape_register\('" + rid + r"' , )[\d.]+( , [\d.]+\))")
    assert len(pat.findall(src)) == 1, rid
    src = pat.sub(lambda m: m.group(1) + f"{d['ussc']}" + m.group(2), src)
    n += 1
assert n == 29

# 2) Alturas de barra.
i = src.index('function Sup_Barra takes integer id returns real\n')
fin = src.index('\nendfunction\n', i) + len('\nendfunction\n')
viejo = src[i:fin]
assert viejo.count('elseif') == 18 and "'nj0A'" in viejo
ids = COMUNES + [f'ne0{k}' for k in range(10)] + [r for r in tam if r.startswith('nj')]
cuerpo = 'function Sup_Barra takes integer id returns real\n'
for k, rid in enumerate(ids):
    cuerpo += f"    {'if' if k == 0 else 'elseif'} id == '{rid}' then\n        return {float(tam[rid]['barra']):.1f}\n"
cuerpo += '    endif\n    return 80.\nendfunction\n'
src = src[:i] + cuerpo + src[fin:]
cambia("""        call SaveReal(Barras_HT, 1, 'ne00' + k, Sup_Barra('ne00' + k))
""", """        call SaveReal(Barras_HT, 1, 'ne00' + k, Sup_Barra('ne00' + k))
        // v23c: también los comunes (modelos de pattack más altos).
        call SaveReal(Barras_HT, 1, DevWave_TipoN(k), Sup_Barra(DevWave_TipoN(k)))
""")
assert src.index('function DevWave_TipoN') < src.index('function DevWave_IA')

# 3) Textos de mutaciones.
cambia('    set Cua_Des[13] = "Las élites devuelven 8 %|ndel daño; tortugas +3 arm."\n',
       '    set Cua_Des[13] = "Élites devuelven 8 % daño;|nrondas 3, 9 y 10 +3 arm."\n')
cambia('    set Cua_Des[15] = "Los tramperos atacan y|ncorren un 30 % más."\n',
       '    set Cua_Des[15] = "Los Negromancer atacan y|ncorren un 30 % más."\n')
cambia('// 2, 8 y 9 tortugas; 4 el trampero.\n',
       '// 2, 8 y 9 tortugas; 4 el trampero. v23c: ahora Warlock, Maxmaso, Peruano de la Montaña y Negromancer.\n')

if prueba:
    n = src.count('lat\\\\v23b-')
    assert n > 0
    cambia('lat\\\\v23b-', 'lat\\\\v23c-', n)
    cambia('v23b-don.txt', 'v23c-don.txt', src.count('v23b-don.txt'))
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v23c', 'prueba' if prueba else 'normal')
