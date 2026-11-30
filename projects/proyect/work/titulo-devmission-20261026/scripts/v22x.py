#!/usr/bin/env python3
"""v22x (23/11/2026): la partida se juega en la ciudad de pattack130, al norte de Swamped.

Leon: "sera por nuestra intro, de momento useamos ese nuevo terreno como predeterminado". El terreno lo pone
terreno_v22x.py; aquí van los datos de la partida, de los marcadores que Leon colocó en la ciudad
(puntos/guardado-ciudad-1048/war3mapUnits.doo, los de Y > 11264):
- Oleadas: los primeros 100 de sus 101 'nPto' (tope de 100 puntos).
- Tienda: sus 10 'nPtA', con el facing del 'hpea' más cercano.
- Munición: sus 26 'nPtB' (antes 20): Recarga_Usada/Fx pasan de p * 20 a p * 26 y los recorridos a 25.
- Inicio: los 8 DefineStartLocation alrededor de (-128, 17728), libre a 256 en el pathing, con la misma corona.
- Visión de la partida: el rectángulo de la ciudad (X -4864..4864, Y 12544..22784) en lugar del de Swamped.
- Límites de cámara del mapa (config y bj_mapInitialCameraBounds): arriba 24064 en vez de 9728, como el w3i nuevo.
- Enemigos, menús, intro y tienda siguen igual (los menús, en la franja norte de Swamped).
Uso: v22x.py ENTRADA.j SALIDA.j UNITS_DOO [prueba]   (normal de v22w; prueba de v22w-prueba).
"""
import math
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from puntos_editor_v13b import registros

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
prueba = len(sys.argv) > 4 and sys.argv[4] == 'prueba'
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:90])
    src = src.replace(viejo, nuevo)


u = Path(sys.argv[3]).read_bytes()
pts = {}
for a, c in registros(u):
    x, y = struct.unpack_from('<ff', u, a + 8)
    ang = struct.unpack_from('<f', u, a + 20)[0]
    if y > 11264:
        pts.setdefault(u[a:a + 4], []).append((round(x), round(y), ang))
assert [len(pts[k]) for k in (b'nPto', b'nPtA', b'nPtB', b'hpea')] == [101, 10, 26, 10], {k: len(v) for k, v in pts.items()}
r = lambda v: f'{float(v):.1f}'
N = '\n'

# 1) Puntos de oleada.
i = src.index('    function DevWave_Marcadores takes nothing returns nothing\n')
fin = src.index('        set DevWave_Marcas = 100\n', i)
cuerpo = src[i:fin].split('\n', 1)[1]
assert re.fullmatch(r'(        set DevWave_Marca[XY]\[\d+\] = -?[\d.]+\n){200}', cuerpo)
src = src[:i] + '    function DevWave_Marcadores takes nothing returns nothing\n' + ''.join(
    f'        set DevWave_MarcaX[{k}] = {r(x)}{N}        set DevWave_MarcaY[{k}] = {r(y)}{N}'
    for k, (x, y, _) in enumerate(pts[b'nPto'][:100])) + src[fin:]
cambia("    // Wave spawn points: the 'nPto' markers of puntos/Swamped-Puntos.w3x.\n",
       "    // v22x: puntos de oleada de la ciudad (puntos/guardado-ciudad-1048, 100 de los 101 'nPto').\n")

# 2) Tienda y munición.
tienda = []
for x, y, _ in pts[b'nPtA']:
    _, _, ang = min(pts[b'hpea'], key=lambda q: (q[0] - x) ** 2 + (q[1] - y) ** 2)
    tienda.append((x, y, round(math.degrees(ang)) % 360))
cab = 'function DevTienda_Datos takes nothing returns nothing\n'
i = src.index(cab) + len(cab)
fin = src.index('endfunction\n', i)
assert re.fullmatch(r'(    set (DevTienda_[XYF]|Recarga_[XY])\[\d+\]=-?[\d.]+\n){70}', src[i:fin])
src = src[:i] + ''.join(f'    set DevTienda_X[{k}]={r(x)}{N}    set DevTienda_Y[{k}]={r(y)}{N}    set DevTienda_F[{k}]={r(f)}{N}'
                        for k, (x, y, f) in enumerate(tienda)) + ''.join(
    f'    set Recarga_X[{k}]={r(x)}{N}    set Recarga_Y[{k}]={r(y)}{N}' for k, (x, y, _) in enumerate(pts[b'nPtB'])) + src[fin:]
cambia("// v14h (scripts/v14h.py): puntos de la tienda ('nPtA', facing de su campesino) y de las zonas de munición ('nPtB').\n",
       "// v14h (scripts/v14h.py): puntos de la tienda ('nPtA', facing de su campesino) y de las zonas de munición ('nPtB').\n"
       "// v22x: los de la ciudad; 26 zonas de munición.\n")
cambia('p * 20 + z', 'p * 26 + z', 8)
for f in ('function Recarga_Cerca ', 'function Recarga_Ronda '):
    i = src.index(f)
    fin = src.index('\nendfunction', i)
    n = src[i:fin].count('exitwhen z > 19')
    assert n in (1, 2), (f, n)
    src = src[:i] + src[i:fin].replace('exitwhen z > 19', 'exitwhen z > 25') + src[fin:]
assert src.count('exitwhen z > 19') == 0

# 3) Inicio en la ciudad.
CX, CY = -128, 17728
viejos = [(-5173.0, 2772.0), (-5292.0, 2891.0), (-5460.0, 2891.0), (-5579.0, 2772.0),
          (-5579.0, 2604.0), (-5460.0, 2485.0), (-5292.0, 2485.0), (-5173.0, 2604.0)]
for k, (x, y) in enumerate(viejos):
    nx, ny = CX + (x + 5376), CY + (y - 2688)
    cambia(f'    call DefineStartLocation({k}, {x}, {y})\n', f'    call DefineStartLocation({k}, {nx:.1f}, {ny:.1f})\n')

# 4) Visión y límites de cámara.
cambia('Rect(-7296.0, -7296.0, 5888.0, 5632.0)', 'Rect(-4864.0, 12544.0, 4864.0, 22784.0)')
cambia('9728.0 - GetCameraMargin(CAMERA_MARGIN_TOP)', '24064.0 - GetCameraMargin(CAMERA_MARGIN_TOP)', 3)

if prueba:
    assert 'function Cop_Anotar' in src
    cambia('lat\\\\v22w-', 'lat\\\\v22x-', src.count('lat\\\\v22w-'))
    cambia('v22w-don.txt', 'v22x-don.txt', src.count('v22w-don.txt'))
    assert 'lat\\\\v22w-' not in src and 'v22w-don.txt' not in src, 'quedan registros v22w'
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v22x', 'prueba' if prueba else 'normal', len(src.splitlines()), 'líneas; tienda', [f for _, _, f in tienda])
