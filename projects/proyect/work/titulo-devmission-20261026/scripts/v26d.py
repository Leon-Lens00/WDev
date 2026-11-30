#!/usr/bin/env python3
"""v26d (27/11/2026), sobre v26c: tiles originales de Toys y Village Protectors con SetTerrainType al cargar.

Leon: "podemos aplicarlo con la funcion vjass de cambiar tile en punto de terreno?". El w3e ya tiene los 16 tiles que
caben; al pegar, los tiles de Toys (todos) y cuatro de VP se cambiaron por parecidos. Aquí, en main tras Esc_Datos,
cada vértice pegado cuyo tile original no está en el w3e y que sigue con su sustituto (no lo tocó Leon) recibe su
tile original con SetTerrainType(x, y, tile, -1, 1, 1) (variación al azar, un vértice). El w3e no cambia.
Experimento: no se sabe si 1.27b acepta más de 16 tipos en tiempo de juego. Cada vértice se comprueba con
GetTerrainType y se cuentan los fallos por tile (Til_Pedidos/Til_Malos); la -prueba los registra. El minimapa no cambia.
Uso: v26d.py ENTRADA.j SALIDA.j MAPA.w3e TOYS.w3e VP.w3e
"""
import struct
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')


def lee(p):
    b = Path(p).read_bytes()
    o = 13
    n = struct.unpack_from('<i', b, o)[0]
    t = [b[o + 4 + 4 * i:o + 8 + 4 * i].decode() for i in range(n)]
    o += 4 + 4 * n
    n = struct.unpack_from('<i', b, o)[0]
    o += 4 + 4 * n
    w, h, ox, oy = struct.unpack_from('<iiff', b, o)
    o += 16
    return t, w, h, ox, oy, lambda x, y: t[b[o + 7 * (y * w + x) + 4] & 15]


tM, w, h, ox, oy, tile = lee(sys.argv[3])
tT, wT, hT, oxT, oyT, tileT = lee(sys.argv[4])
tV, wV, hV, oxV, oyV, tileV = lee(sys.argv[5])
assert (w, h, ox, oy) == (353, 449, -15360., -31744.)
assert (oxT, oyT) == (-6144., -6144.) and (oxV, oyV) == (-10240., -10752.)
# Zonas pegadas: (origen en la malla, recorte del original en vértices, sustitutos usados al pegar).
ZONAS = [
    ('Toys', tileT, (218, 186), (41, 0, 158, 96),
     {'Adrt': 'Zdrt', 'Adrd': 'Ydrt', 'Agrs': 'Zgrs', 'Adrg': 'Zgrs', 'Arck': 'Vdrr', 'Agrd': 'Vgrt', 'Vgrs': 'Vgrt',
      'Alvd': 'Zvin', 'Avin': 'Zvin'}),
    ('VP', tileV, (104, 14), (8, 4, 152, 156),
     {'Vgrs': 'Vgrt', 'Vdrt': 'Zdrt', 'Vrck': 'Vdrr', 'Ddkr': 'Vdrr', 'Drds': 'Vdrr', 'Vcbp': 'Yrtl'}),
]
nuevos = []
filas = []           # (tile, y, x0, x1)
cuenta = {}
for nombre, orig, (mx, my), (x0, y0, x1, y1), sust in ZONAS:
    tocados = 0
    for y in range(y0, y1 + 1):
        run = None
        for x in range(x0, x1 + 2):
            t = None
            if x <= x1:
                o = orig(x, y)
                if o not in tM:
                    assert o in sust, (nombre, o)
                    if tile(mx + x - x0, my + y - y0) == sust[o]:
                        t = o
                    else:
                        tocados += 1
            if run and (t != run[0]):
                filas.append((run[0], my + y - y0, run[1], mx + x - 1 - x0))
                run = None
            if t and not run:
                run = [t, mx + x - x0]
            if t and t not in nuevos:
                nuevos.append(t)
            if t:
                cuenta[t] = cuenta.get(t, 0) + 1
    print(nombre, 'vértices ya cambiados (se respetan):', tocados)
assert len(nuevos) <= 16
total = sum(cuenta.values())
print('tiles nuevos', len(nuevos), {t: cuenta[t] for t in nuevos}, 'vértices', total, 'tramos', len(filas))

# Código: un trozo por ExecuteFunc (hilo nuevo) con ≤ 1500 vértices, para no pasar del límite de operaciones.
cod = '''// v26d: tiles originales de Toys y VP sobre sus sustitutos (más de 16 tipos: experimento).
function Til_Fila takes integer k, integer y, integer x0, integer x1 returns nothing
    local integer t = Til_Tipo[k]
    local real ry = ''' + f'{oy:.1f}' + ''' + 128.0 * y
    local real rx
    loop
        exitwhen x0 > x1
        set rx = ''' + f'{ox:.1f}' + ''' + 128.0 * x0
        call SetTerrainType(rx, ry, t, -1, 1, 1)
        set Til_Pedidos[k] = Til_Pedidos[k] + 1
        if GetTerrainType(rx, ry) != t then
            set Til_Malos[k] = Til_Malos[k] + 1
        endif
        set x0 = x0 + 1
    endloop
endfunction

'''
trozos, act, n = [], [], 0
for f in filas:
    v = f[3] - f[2] + 1
    if act and n + v > 1500:
        trozos.append(act)
        act, n = [], 0
    act.append(f)
    n += v
trozos.append(act)
for i, tr in enumerate(trozos):
    cod += f'function Til_Trozo{i} takes nothing returns nothing\n' + ''.join(
        f'    call Til_Fila({nuevos.index(t)}, {y}, {a}, {b})\n' for t, y, a, b in tr) + 'endfunction\n\n'
cod += 'function Til_Originales takes nothing returns nothing\n' + ''.join(
    f"    set Til_Tipo[{k}] = '{t}'\n" for k, t in enumerate(nuevos)) + f'    set Til_N = {len(nuevos)}\n' + ''.join(
    f'    call ExecuteFunc("Til_Trozo{i}")\n' for i in range(len(trozos))) + 'endfunction\n\n'


U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


cambia('boolean Dlg_Datos2= false\n', '''boolean Dlg_Datos2= false
// v26d: tiles originales de Toys y VP puestos con SetTerrainType (tipo, pedidos y los que no quedaron).
integer array Til_Tipo
integer array Til_Pedidos
integer array Til_Malos
integer Til_N= 0
''')
i = src.index('function main takes nothing returns nothing\n')
src = src[:i] + U(cod) + src[i:]
cambia('''    call Esc_Datos()
    call DevWave_Marcadores()
''', '''    call Esc_Datos()
    call ExecuteFunc("Til_Originales")
    call DevWave_Marcadores()
''')
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v26d:', len(trozos), 'trozos')
