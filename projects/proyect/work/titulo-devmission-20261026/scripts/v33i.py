"""v33i (07/12/2026), sobre v33h. Todo el mapa sube DY = 2048 (16 casillas) dentro de la malla ampliada por Leon
(481×481): margen sur 2560 desde lo caminable (la interfaz llega a 1583 bajo el héroe). Este parche mueve las
coordenadas Y del script; el terreno lo mueve desplazar_v33i.py.

Se suben (+DY):
- tablas de puntos: DevWave_MarcaY, DevTienda_Y, Recarga_Y, Esc_CY, Esc_SY, Tramo_CY, Tramo_SY;
- rectángulos de 4 (x0, y0, x1, y1): Esc_Cam, Esc_Vis, Tramo_Vis en los índices 1 y 3;
- menús y título en Y 8700 (Title_Y, anclas, fondos, cuadros), visión de menús 7700-9700, Ivan_PY, CHECK_DELTAZ_Y,
  precarga en (-12000, 9000), Pozo del Sol, límites de cámara de main (menús y Arena_Camara) y DefineStartLocation.
bj_mapInitialPlayableArea pasa al área jugable del w3i nuevo (absoluta, no se sube).
Uso: v33i.py J_ENTRADA J_SALIDA
"""
import re
import sys
from pathlib import Path

DY = 2048
J_IN, J_OUT = sys.argv[1:3]
src = Path(J_IN).read_text(encoding='latin-1')
cuenta = {}


def num(v):
    return ('%.1f' % v)


def sube_set(nombres, filtro=None):
    global src
    pat = re.compile(r'(set\s+(%s)\[(\d+)\]\s*=\s*)(-?\d+\.?\d*)(\s*)$' % '|'.join(nombres), re.M)

    def f(m):
        if filtro and not filtro(int(m.group(3))):
            return m.group(0)
        cuenta[m.group(2)] = cuenta.get(m.group(2), 0) + 1
        return m.group(1) + num(float(m.group(4)) + DY) + m.group(5)
    src = pat.sub(f, src)


def cambia(viejo, nuevo, n=1):
    global src
    assert src.count(viejo) == n, (src.count(viejo), viejo[:90])
    src = src.replace(viejo, nuevo)


sube_set(['DevWave_MarcaY', 'DevTienda_Y', 'Recarga_Y', 'Esc_CY', 'Esc_SY', 'Tramo_CY', 'Tramo_SY'])
sube_set(['Esc_Cam', 'Esc_Vis', 'Tramo_Vis'], lambda i: i % 4 in (1, 3))
esperado = {'DevWave_MarcaY': 1103, 'DevTienda_Y': 191, 'Recarga_Y': 433, 'Esc_CY': 16, 'Esc_SY': 128,
            'Tramo_CY': 10, 'Tramo_SY': 80, 'Esc_Cam': 32, 'Esc_Vis': 32, 'Tramo_Vis': 20}
assert cuenta == esperado, cuenta

# Menús y título (Y 8700 -> 10748).
cambia('constant function Title_Y takes nothing returns real\n    return 8700.0', 'constant function Title_Y takes nothing returns real\n    return 10748.0')
cambia("set u = CreateUnit(CAMERA_DUMMY_PLAYER, 'uidn', x, 8700., 90)", "set u = CreateUnit(CAMERA_DUMMY_PLAYER, 'uidn', x, 10748., 90)")
cambia('call SetUnitY(u, 8700.)', 'call SetUnitY(u, 10748.)')
cambia('UserInterface_GetTerrainZ(0., 8700.) - UserInterface_GetTerrainZ(x, 8700.)', 'UserInterface_GetTerrainZ(0., 10748.) - UserInterface_GetTerrainZ(x, 10748.)')
cambia('set Cua_Fondo[p] = AddSpecialEffect(path, 4800., 8700.)', 'set Cua_Fondo[p] = AddSpecialEffect(path, 4800., 10748.)')
cambia("set Menu_Ancla[2] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'dumi', 4800., 8700., 0.)", "set Menu_Ancla[2] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'dumi', 4800., 10748., 0.)")
cambia('call SetUnitY(Menu_Ancla[2], 8700.)', 'call SetUnitY(Menu_Ancla[2], 10748.)')
cambia("set Menu_Ancla[1] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'dumi', 2400., 8700., 0.)", "set Menu_Ancla[1] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'dumi', 2400., 10748., 0.)")
cambia('Rect(800.0, 7700.0, 4000.0, 9700.0)', 'Rect(800.0, 9748.0, 4000.0, 11748.0)')
cambia('Rect(4000.0, 7700.0, 5600.0, 9700.0)', 'Rect(4000.0, 9748.0, 5600.0, 11748.0)')
cambia('constant real Ivan_PY = 9300.', 'constant real Ivan_PY = 11348.')
cambia('constant real CHECK_DELTAZ_Y= 950', 'constant real CHECK_DELTAZ_Y= 2998')
n = src.count('-12000., 9000.')
assert n >= 20, n
src = src.replace('-12000., 9000.', '-12000., 11048.')
cambia("'nPzS', 10244.3, -26685.4, 270.)", "'nPzS', 10244.3, -24637.4, 270.)")
# Límites de cámara de main (menús) y arena por defecto.
cambia('-7296.0 + GetCameraMargin(CAMERA_MARGIN_BOTTOM)', '-5248.0 + GetCameraMargin(CAMERA_MARGIN_BOTTOM)', 3)
cambia('9728.0 - GetCameraMargin(CAMERA_MARGIN_TOP)', '11776.0 - GetCameraMargin(CAMERA_MARGIN_TOP)', 3)
cambia('13312.0 + GetCameraMargin(CAMERA_MARGIN_BOTTOM), 29248.0 - GetCameraMargin(CAMERA_MARGIN_RIGHT), 23808.0 - GetCameraMargin(CAMERA_MARGIN_TOP))',
       '15360.0 + GetCameraMargin(CAMERA_MARGIN_BOTTOM), 29248.0 - GetCameraMargin(CAMERA_MARGIN_RIGHT), 25856.0 - GetCameraMargin(CAMERA_MARGIN_TOP))')
cambia('set bj_mapInitialPlayableArea = Rect(-27136.0, -31488.0, 29184.0, 25344.0)', 'set bj_mapInitialPlayableArea = Rect(-29184.0, -32000.0, 31232.0, 28928.0)')
for a, b in (('19828.0', '21876.0'), ('19947.0', '21995.0'), ('19660.0', '21708.0'), ('19541.0', '21589.0')):
    k = len(re.findall(r'call DefineStartLocation\(\d, [\d.]+, %s\)' % re.escape(a), src))
    assert k == 2, (a, k)
    src = re.sub(r'(call DefineStartLocation\(\d, [\d.]+, )%s\)' % re.escape(a), r'\g<1>%s)' % b, src)
# Comprobación: no queda Y 8700 de menú en código.
for l in src.split('\n'):
    c = l.split('//')[0]
    assert not re.search(r'(?<![\d.])8700\.?0?(?![\d])', c), l
Path(J_OUT).write_text(src, encoding='latin-1')
print('v33i ok: coordenadas Y +%d' % DY, sum(cuenta.values()), 'de tablas')
