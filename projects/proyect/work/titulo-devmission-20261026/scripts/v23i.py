#!/usr/bin/env python3
"""v23i (24/11/2026): la partida se juega en Gold Port, al este de la ciudad (terreno de goldport_pegar.py).

Leon: "trae ese terreno" (Gold Port predeterminada) y, tras colocar los puntos en puntos/GoldPort-Puntos.w3x: "ya
agregue los puntos". Datos de sus marcadores de Gold Port (puntos/guardado-goldport-1532/war3mapUnits.doo, X > 13312):
- Oleadas: sus 57 'nPto' (DevWave_Marcas 57).
- Tienda: sus 20 'nPtA', con el facing del 'hpea' más cercano; el golem elige entre los 20.
- Munición: sus 15 'nPtB' (recorridos hasta 14; el índice p * 26 + z no cambia).
- Inicio: la corona de 8 DefineStartLocation alrededor de (21344, 18464), libre a 256 en el pathing.
- Cámara de la partida (Arena_Camara): X 13504..29248, Y 13312..23808 (1,5:1, Gold Port centrado); la unidad de la cámara
  del héroe empieza en el inicio. Visión: la zona jugable de Gold Port.
- bj_mapInitialPlayableArea hasta X 28416, Y 24320 (lección del Tauren: las habilidades se cortan fuera de ese rect).
- Enemigos, menús, intro y tienda siguen igual. Las waves por raza van en la siguiente versión.
Uso: v23i.py ENTRADA.j SALIDA.j UNITS_DOO [prueba]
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
    if x > 13312:
        pts.setdefault(u[a:a + 4], []).append((round(x), round(y), ang))
cuenta = {k: len(v) for k, v in pts.items()}
assert [cuenta.get(k) for k in (b'nPto', b'nPtA', b'nPtB', b'hpea')] == [57, 20, 15, 20], cuenta
NO, NA, NB = 57, 20, 15
r = lambda v: f'{float(v):.1f}'
N = '\n'

# 1) Puntos de oleada.
i = src.index('    function DevWave_Marcadores takes nothing returns nothing\n')
fin = src.index('        set DevWave_Marcas = 100\n', i)
cuerpo = src[i:fin].split('\n', 1)[1]
assert re.fullmatch(r'(        // [^\n]*\n)?(        set DevWave_Marca[XY]\[\d+\] = -?[\d.]+\n){200}', cuerpo), cuerpo[:300]
src = src[:i] + '    function DevWave_Marcadores takes nothing returns nothing\n' + \
    "        // v23i: puntos de oleada de Gold Port (puntos/guardado-goldport-1532, 57 'nPto').\n" + ''.join(
    f'        set DevWave_MarcaX[{k}] = {r(x)}{N}        set DevWave_MarcaY[{k}] = {r(y)}{N}'
    for k, (x, y, _) in enumerate(pts[b'nPto'])) + src[fin:]
cambia('        set DevWave_Marcas = 100\n', f'        set DevWave_Marcas = {NO}\n')

# 2) Tienda y munición.
tienda = []
for x, y, _ in pts[b'nPtA']:
    _, _, ang = min(pts[b'hpea'], key=lambda q: (q[0] - x) ** 2 + (q[1] - y) ** 2)
    tienda.append((x, y, round(math.degrees(ang)) % 360))
cab = 'function DevTienda_Datos takes nothing returns nothing\n'
i = src.index(cab) + len(cab)
fin = src.index('endfunction\n', i)
assert re.fullmatch(r'(    set (DevTienda_[XYF]|Recarga_[XY])\[\d+\]=-?[\d.]+\n){82}', src[i:fin])
src = src[:i] + ''.join(f'    set DevTienda_X[{k}]={r(x)}{N}    set DevTienda_Y[{k}]={r(y)}{N}    set DevTienda_F[{k}]={r(f)}{N}'
                        for k, (x, y, f) in enumerate(tienda)) + ''.join(
    f'    set Recarga_X[{k}]={r(x)}{N}    set Recarga_Y[{k}]={r(y)}{N}' for k, (x, y, _) in enumerate(pts[b'nPtB'])) + src[fin:]
cambia('''    if DevTienda_Punto < 0 then
        set k=GetRandomInt(0, 9)
    else
        set k=GetRandomInt(0, 8)
''', f'''    // v23i: {NA} puntos en Gold Port.
    if DevTienda_Punto < 0 then
        set k=GetRandomInt(0, {NA - 1})
    else
        set k=GetRandomInt(0, {NA - 2})
''')
for f in ('function Recarga_Cerca ', 'function Recarga_Ronda '):
    i = src.index(f)
    fin = src.index('\nendfunction', i)
    assert src[i:fin].count('exitwhen z > 25') in (1, 2), f
    src = src[:i] + src[i:fin].replace('exitwhen z > 25', f'exitwhen z > {NB - 1}') + src[fin:]
assert src.count('exitwhen z > 25') == 0

# 3) Inicio en Gold Port (la corona de v22x trasladada).
CX, CY = 21344, 18464
for k, m in enumerate(re.finditer(r'    call DefineStartLocation\((\d), (-?[\d.]+), (-?[\d.]+)\)\n', src)):
    assert int(m.group(1)) == k
viejos = [(float(a), float(b)) for a, b in re.findall(r'    call DefineStartLocation\(\d, (-?[\d.]+), (-?[\d.]+)\)\n', src)]
assert len(viejos) == 8
for k, (x, y) in enumerate(viejos):
    cambia(f'    call DefineStartLocation({k}, {x}, {y})\n',
           f'    call DefineStartLocation({k}, {CX + x + 128:.1f}, {CY + y - 17728:.1f})\n')
cambia('''        // v22z: la unidad de la cámara del héroe dentro de los límites de la ciudad.
''', '''        // v22z: la unidad de la cámara del héroe dentro de los límites de la arena (v23i: Gold Port).
''') if '// v22z: la unidad de la cámara del héroe dentro de los límites de la ciudad.' in src else None
cambia('            call SetUnitX(Camera_DummyUnit[k], -128.)\n            call SetUnitY(Camera_DummyUnit[k], 17728.)\n',
       f'            call SetUnitX(Camera_DummyUnit[k], {CX}.)\n            call SetUnitY(Camera_DummyUnit[k], {CY}.)\n')

# 4) Visión, cámara y área jugable.
cambia('Rect(-4864.0, 12544.0, 4864.0, 22784.0)', 'Rect(14336.0, 12672.0, 28416.0, 24320.0)')
cambia('set Arena_Camara = Rect(-8192.0 + GetCameraMargin(CAMERA_MARGIN_LEFT), 12288.0 + GetCameraMargin(CAMERA_MARGIN_BOTTOM), '
       '7936.0 - GetCameraMargin(CAMERA_MARGIN_RIGHT), 23040.0 - GetCameraMargin(CAMERA_MARGIN_TOP))',
       'set Arena_Camara = Rect(13504.0 + GetCameraMargin(CAMERA_MARGIN_LEFT), 13312.0 + GetCameraMargin(CAMERA_MARGIN_BOTTOM), '
       '29248.0 - GetCameraMargin(CAMERA_MARGIN_RIGHT), 23808.0 - GetCameraMargin(CAMERA_MARGIN_TOP))')
cambia('set bj_mapInitialPlayableArea = Rect(-13440.0, -7296.0, 12032.0, 24064.0)',
       'set bj_mapInitialPlayableArea = Rect(-13440.0, -7296.0, 28416.0, 24320.0)')

if prueba:
    n = src.count('lat\\\\v23h-')
    assert n > 0
    cambia('lat\\\\v23h-', 'lat\\\\v23i-', n)
    if 'v23h-don.txt' in src:
        cambia('v23h-don.txt', 'v23i-don.txt', src.count('v23h-don.txt'))
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v23i', 'prueba' if prueba else 'normal', '; tienda', [f for _, _, f in tienda])
