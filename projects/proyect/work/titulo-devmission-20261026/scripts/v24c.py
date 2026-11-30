#!/usr/bin/env python3
"""v24c (25/11/2026), sobre v24b: mutaciones rebajadas y selección de escenario en lugar de la de jefe.

Leon: "seleccion de boss hace falta rremplazar por selecciona de escenario y elegir las disponiblkes, en la mejoras de
enemigos hace falta de nerfear la curacion a los enemigos, sube mucho, todas las demas mejoras reducir al 50%, las
mejoras en unidades normales que quede en un 50 % mas, elite y boss como dije 50 % menos". Respuestas: comunes ×0,5,
élites y jefe ×0,25; curación a un cuarto; los tres escenarios jugables; iconos provisionales sin capturas.

Mutaciones (Mut_Aparece): lo sumado de vida, daño, carrera, armadura y ataque ×0,5 en comunes y ×0,25 en élites y
jefe; la regeneración ×0,25 en todos. Corona del jefe (mejoras y daño) y pasivas de Élite feroz ×0,25 (al menos una);
Espinas devuelve 2 % en lugar de 8 % por nivel. Las que cambian el número de unidades no se tocan. Textos al nivel 3.

Escenarios: Esc_Elegido (0 Swamped Temple, 1 la ciudad, 2 Gold Port; 2 por defecto, como v24b). Los datos de
Swamped salen de v22w y los de la ciudad de v23h (puntos de oleada, tienda, munición, inicio); Gold Port, los de
v24b. Visión, límites de cámara e inicio por escenario. La ruleta de jefes pasa a ser de escenarios (3 celdas, iconos
DX00-DX02 de objetos_v24c.py, nombre en el centro, sin las esferas); la votación es la misma y su resultado fija
Esc_Elegido. El tablero de estrategia y la presentación siguen con Nereus.
Uso: v24c.py ENTRADA.j SALIDA.j
"""
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
src = Path(sys.argv[1]).read_bytes().decode('latin-1')
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:120])
    src = src.replace(viejo, nuevo)


def leer(v):
    return (RAIZ / v / 'war3map.j').read_bytes().decode('latin-1').replace('\r\n', '\n')


def cuerpo(s, pat):
    b = re.findall(pat, s, re.S)
    assert len(b) == 1, pat
    # Texto real (U lo vuelve a pasar a los bytes del j).
    return b[0].encode('latin-1').decode('utf-8')


TIENDA = r'\nfunction DevTienda_Datos takes nothing returns nothing\n(.*?\n)endfunction\n'
MARCAS = r'\n    function DevWave_Marcadores takes nothing returns nothing\n(.*?\n)    endfunction\n'


def inicios(s):
    r = re.findall(r'call DefineStartLocation\((\d), (-?[\d.]+), (-?[\d.]+)\)', s)
    assert [int(p) for p, _, _ in r] == list(range(8)), r
    return [(float(x), float(y)) for _, x, y in r]


def degradado(t):
    a, b = (0x96, 0xcd, 0xff), (0xfa, 0xfd, 0xff)
    n = len(t)
    out = ''
    for i, c in enumerate(t):
        if c == ' ':
            out += ' '
            continue
        f = 1 - abs(2 * i / (n - 1) - 1)
        out += '|cff' + ''.join(f'{round(a[k] + (b[k] - a[k]) * f):02x}' for k in range(3)) + c + '|r'
    return out


v22w, v23h = leer('v22w'), leer('v23h')
# Escenario: nombre, fuente, puntos de tienda, zonas de munición, visión (Game_Enter), límites de cámara.
ESC = [('Swamped Temple', v22w, 10, 20, (-7296, -7296, 5888, 5632), (-13440, -7296, 12032, 9728)),
       ('La Ciudad', v23h, 10, 26, (-4864, 12544, 4864, 22784), (-8192, 12288, 7936, 23040)),
       ('Gold Port', src, 20, 15, (14336, 12672, 28416, 24320), (13504, 13312, 29248, 23808))]
# Comprobaciones contra las fuentes: visión y límites de cada versión, cuántos puntos tiene cada una.
assert 'Rect(-7296.0, -7296.0, 5888.0, 5632.0), true, true))' in v22w
assert 'set bj_mapInitialCameraBounds = Rect(-13440.0 + GetCameraMargin(CAMERA_MARGIN_LEFT), -7296.0 + GetCameraMargin(CAMERA_MARGIN_BOTTOM), 12032.0 - GetCameraMargin(CAMERA_MARGIN_RIGHT), 9728.0 - GetCameraMargin(CAMERA_MARGIN_TOP))' in v22w
assert 'Rect(-4864.0, 12544.0, 4864.0, 22784.0), true, true))' in v23h
assert 'set Arena_Camara = Rect(-8192.0 + GetCameraMargin(CAMERA_MARGIN_LEFT), 12288.0 + GetCameraMargin(CAMERA_MARGIN_BOTTOM), 7936.0 - GetCameraMargin(CAMERA_MARGIN_RIGHT), 23040.0 - GetCameraMargin(CAMERA_MARGIN_TOP))' in v23h
assert 'set Arena_Camara = Rect(13504.0 + GetCameraMargin(CAMERA_MARGIN_LEFT), 13312.0 + GetCameraMargin(CAMERA_MARGIN_BOTTOM), 29248.0 - GetCameraMargin(CAMERA_MARGIN_RIGHT), 23808.0 - GetCameraMargin(CAMERA_MARGIN_TOP))' in src
tiendas, marcas, ini = [], [], []
for nom, s, nt, nr, _, _ in ESC:
    t, m = cuerpo(s, TIENDA), cuerpo(s, MARCAS)
    assert t.count('set DevTienda_X[') == nt and t.count('set Recarga_X[') == nr, nom
    assert re.search(r'set DevWave_Marcas = \d+\n', m), nom
    tiendas.append(t)
    marcas.append(m)
    ini.append(inicios(s))
assert ESC[2][1] is src and 'GetRandomInt(0, 19)' in cuerpo(src, r'\nfunction DevTienda_Mudar takes nothing returns nothing\n(.*?\n)endfunction\n')

# ---------------------------------------------------------------- mutaciones
cambia('''    // v23h: los comunes, el doble de vida. v23l:''', '''    // v24c: lo sumado, ×0,5 en comunes y ×0,25 en élites y jefe; la curación, a un cuarto en todos (Leon).
    if g == 2 then
        set fac = 0.5
    else
        set fac = 0.25
    endif
    set f = f * fac
    set d = d * fac
    set v = 1. + (v - 1.) * fac
    set arm = R2I(arm * fac + 0.5)
    set ata = R2I(ata * fac + 0.5)
    set reg = reg * 0.25
    // v23h: los comunes, el doble de vida. v23l:''')
cambia('''                exitwhen j >= 2 * n
                call UnitAddAbility(u, Sup_PaId[Sup_PaAzar()])
                set j = j + 1
            endloop
            call BM_Add(u, 1, Sup_Valor(0, Ronda_Numero) * n)
''', '''                // v24c: un cuarto de las mejoras y del daño (al menos una).
                exitwhen j >= IMaxBJ(1, R2I(2 * n * 0.25 + 0.5))
                call UnitAddAbility(u, Sup_PaId[Sup_PaAzar()])
                set j = j + 1
            endloop
            call BM_Add(u, 1, R2I(Sup_Valor(0, Ronda_Numero) * n * 0.25 + 0.5))
''')
cambia('''        set n = Cua_Activa[6]
''', '''        set n = Cua_Activa[6]
        // v24c: un cuarto de las pasivas (al menos una).
        if n > 0 then
            set n = IMaxBJ(1, R2I(n * 0.25 + 0.5))
        endif
''')
cambia('set r = RMinBJ(0.08 * Cua_Activa[13] * d, 0.02 * m)', 'set r = RMinBJ(0.02 * Cua_Activa[13] * d, 0.02 * m)')
DES = {
    0: ('El jefe tiene|n+90 % de vida.', 'El jefe tiene|n+22,5 % de vida.'),
    3: ('El jefe gana 6 mejoras|nde súper élite.', 'El jefe gana 2 mejoras|nde súper élite.'),
    6: ('Élites y jefe ganan 3|npasivas de súper élite.', 'Élites y jefe ganan 1|npasiva de súper élite.'),
    8: ('Comunes, élites y jefe|ntienen +75 % de vida.', 'Comunes, élites y jefe|ntienen +37,5 % de vida.'),
    9: ('Comunes, élites y jefe|ncorren un 60 % más.', 'Comunes, élites y jefe|ncorren un 30 % más.'),
    10: ('Los 3 tipos más viejos:|n+180 % vida, +150 % daño.', 'Los 3 tipos más viejos:|n+90 % vida, +75 % daño.'),
    12: ('Un cuarto de unidades,|ncon ×4 de vida y daño.', 'Un cuarto de unidades,|ncon ×2,5 de vida y daño.'),
    13: ('Élites y jefe devuelven 24 %;|nrondas 3, 9 y 10 +9 arm.', 'Élites y jefe devuelven 6 %;|nrondas 3, 9 y 10 +5 arm.'),
    14: ('Los de distancia atacan|nun 75 % más rápido.', 'Los de distancia atacan|nun 38 % más rápido.'),
    15: ('" atacan y|ncorren un 90 % más."', '" atacan y|ncorren un 45 % más."'),
    16: ('La oleada sale antes y|nlos primeros corren +90 %.', 'La oleada sale antes y|nlos primeros corren +45 %.'),
    17: ('Todos recuperan|n3 % de vida por segundo.', 'Todos recuperan|n0,75 % de vida por segundo.'),
    130: ('El jefe tiene|n+15 de armadura.', 'El jefe tiene|n+4 de armadura.'),
    131: ('El jefe recupera|n1,5 % de vida por segundo.', 'El jefe recupera|n0,375 % de vida por segundo.'),
    132: ('El jefe ataca un 60 %|ny corre un 45 % más.', 'El jefe ataca un 15 %|ny corre un 11 % más.'),
    133: ('Élites y jefe tienen|n+120 % de vida.', 'Élites y jefe tienen|n+30 % de vida.'),
    134: ('Élites y jefe hacen|nun 90 % más de daño.', 'Élites y jefe hacen|nun 22,5 % más de daño.'),
    135: ('Élites y jefe corren y|natacan un 60 % más.', 'Élites y jefe corren y|natacan un 15 % más.'),
    136: ('Todos tienen|n+6 de armadura.', 'Todos tienen|n+3 de armadura.'),
    137: ('Todos hacen|nun 60 % más de daño.', 'Todos hacen|nun 30 % más de daño.'),
    138: ('Todos atacan|nun 45 % más rápido.', 'Todos atacan|nun 23 % más rápido.'),
    139: ('Cuerpo a cuerpo: +105 %|nde vida y +30 % carrera.', 'Cuerpo a cuerpo: +52,5 %|nde vida y +15 % carrera.'),
    140: ('Pasados 30 s, los que salen|ntienen +90 % vida y +60 % daño.', 'Pasados 30 s, los que salen|ntienen +45 % vida y +30 % daño.'),
    142: ('El jefe hace|nun 60 % más de daño.', 'El jefe hace|nun 15 % más de daño.'),
    143: ('El jefe: +9 de armadura|ny +30 % de vida.', 'El jefe: +2 de armadura|ny +7,5 % de vida.'),
    144: ('El jefe ataca|nun 45 % más rápido.', 'El jefe ataca|nun 11 % más rápido.'),
    145: ('El jefe corre|nun 30 % más.', 'El jefe corre|nun 7,5 % más.'),
    146: ('El jefe: +45 % de vida|ny +30 % de daño.', 'El jefe: +11 % de vida|ny +7,5 % de daño.'),
    147: ('El jefe: +20 % de vida, daño,|ncarrera y ataque.', 'El jefe: +5 % de vida, daño,|ncarrera y ataque.'),
    148: ('Élites y jefe tienen|n+6 de armadura.', 'Élites y jefe tienen|n+2 de armadura.'),
    149: ('Élites y jefe recuperan|n1,5 % de vida por segundo.', 'Élites y jefe recuperan|n0,375 % de vida por segundo.'),
}
for i, (a, b) in DES.items():
    if i == 15:
        cambia(f'    set Cua_Des[15] = Raza_Plural4() + {a}\n', f'    set Cua_Des[15] = Raza_Plural4() + {b}\n')
    else:
        cambia(f'    set Cua_Des[{i}] = "{a}"\n', f'    set Cua_Des[{i}] = "{b}"\n')

# ---------------------------------------------------------------- datos por escenario
cambia('''    rect Arena_Camara = null
''', '''    rect Arena_Camara = null
// v24c: escenario de la partida (0 Swamped Temple, 1 la ciudad, 2 Gold Port) y sus datos (Esc_Datos).
integer Esc_Elegido = 2
real array Esc_CX
real array Esc_CY
real array Esc_SX
real array Esc_SY
integer array Esc_TiendaN
integer array Esc_RecN
real array Esc_Vis
real array Esc_Cam
string array Esc_Nom
real array Esc_NomW
''')
datos = []
for e, (nom, s, nt, nr, vis, cam) in enumerate(ESC):
    xs, ys = [x for x, _ in ini[e]], [y for _, y in ini[e]]
    datos.append(f'    // {nom}\n')
    datos.append(f'    set Esc_CX[{e}] = {sum(xs) / 8:.1f}\n    set Esc_CY[{e}] = {sum(ys) / 8:.1f}\n')
    for p, (x, y) in enumerate(ini[e]):
        datos.append(f'    set Esc_SX[{e * 8 + p}] = {x:.1f}\n    set Esc_SY[{e * 8 + p}] = {y:.1f}\n')
    datos.append(f'    set Esc_TiendaN[{e}] = {nt}\n    set Esc_RecN[{e}] = {nr}\n')
    for k in range(4):
        datos.append(f'    set Esc_Vis[{e * 4 + k}] = {vis[k]:.1f}\n    set Esc_Cam[{e * 4 + k}] = {cam[k]:.1f}\n')
    datos.append(f'    set Esc_Nom[{e}] = "{degradado(nom)}"\n    set Esc_NomW[{e}] = {187.7 / 6 * len(nom):.1f}\n')
# Las tres versiones de los datos de tienda/munición; DevTienda_Datos elige según Esc_Elegido.
cambia('''function DevTienda_Datos takes nothing returns nothing
''', '''// v24c: datos de cada escenario (inicio de los 8 jugadores, puntos de tienda y munición, visión, límites de cámara,
// nombre en la pantalla de escenario). Swamped de v22w, la ciudad de v23h, Gold Port de v24b.
function Esc_Datos takes nothing returns nothing
''' + ''.join(datos) + '''endfunction

// v24c: Swamped Temple (v22w).
function DevTienda_Datos0 takes nothing returns nothing
''' + tiendas[0] + '''endfunction

// v24c: la ciudad (v23h).
function DevTienda_Datos1 takes nothing returns nothing
''' + tiendas[1] + '''endfunction

// v24c: Gold Port (v24b).
function DevTienda_Datos2 takes nothing returns nothing
''')
cambia('''// Oculta arriba, sobre un punto distinto del anterior.''', '''// v24c: los del escenario elegido.
function DevTienda_Datos takes nothing returns nothing
    if Esc_Elegido == 0 then
        call DevTienda_Datos0()
    elseif Esc_Elegido == 1 then
        call DevTienda_Datos1()
    else
        call DevTienda_Datos2()
    endif
endfunction

// Oculta arriba, sobre un punto distinto del anterior.''')
cambia('''        set k=GetRandomInt(0, 19)
''', '''        set k=GetRandomInt(0, Esc_TiendaN[Esc_Elegido] - 1)
''')
cambia('''        set k=GetRandomInt(0, 18)
''', '''        set k=GetRandomInt(0, Esc_TiendaN[Esc_Elegido] - 2)
''')
cambia('''        exitwhen z > 14
''', '''        exitwhen z >= Esc_RecN[Esc_Elegido]
''', 3)
cambia('''    function DevWave_Marcadores takes nothing returns nothing
''', '''    // v24c: Swamped Temple (v22w).
    function DevWave_Marcadores0 takes nothing returns nothing
''' + marcas[0] + '''    endfunction
    // v24c: la ciudad (v23h).
    function DevWave_Marcadores1 takes nothing returns nothing
''' + marcas[1] + '''    endfunction
    function DevWave_Marcadores2 takes nothing returns nothing
''')
cambia('''    function DevWave_Puntos takes integer w returns nothing
''', '''    // v24c: los del escenario elegido (main con Gold Port; Title_Partida otra vez con el elegido).
    function DevWave_Marcadores takes nothing returns nothing
        if Esc_Elegido == 0 then
            call DevWave_Marcadores0()
        elseif Esc_Elegido == 1 then
            call DevWave_Marcadores1()
        else
            call DevWave_Marcadores2()
        endif
    endfunction
    function DevWave_Puntos takes integer w returns nothing
''')
cambia('''    local location start= GetStartLocationLoc(GetPlayerStartLocation(Player(p)))
''', '''    // v24c: el inicio del escenario elegido.
    local location start= Location(Esc_SX[Esc_Elegido * 8 + p], Esc_SY[Esc_Elegido * 8 + p])
''')
cambia('''    call FogModifierStart(CreateFogModifierRect(Player(p), FOG_OF_WAR_VISIBLE, Rect(14336.0, 12672.0, 28416.0, 24320.0), true, true))
''', '''    call FogModifierStart(CreateFogModifierRect(Player(p), FOG_OF_WAR_VISIBLE, Rect(Esc_Vis[Esc_Elegido * 4], Esc_Vis[Esc_Elegido * 4 + 1], Esc_Vis[Esc_Elegido * 4 + 2], Esc_Vis[Esc_Elegido * 4 + 3]), true, true))
''')
cambia('''function Title_Partida takes nothing returns nothing
    local integer s
    local integer k = 0
    call ExecuteFunc("Shop_Construir")
    // v22z: la unidad de la cámara del héroe dentro de los límites de la ciudad.
    loop
        exitwhen k > 11
        if Camera_DummyUnit[k] != null then
            call SetUnitX(Camera_DummyUnit[k], 21344.)
            call SetUnitY(Camera_DummyUnit[k], 18464.)
        endif
        set k = k + 1
    endloop
    call SetCameraBoundsToRect(Arena_Camara)
    call ResetToGameCamera(0)
    set s = GetPlayerStartLocation(GetLocalPlayer())
    call SetCameraPosition(GetStartLocationX(s), GetStartLocationY(s))
''', '''function Title_Partida takes nothing returns nothing
    local integer s
    local integer k = 0
    local integer e = Esc_Elegido
    // v24c: puntos de oleada, tienda, munición, límites e inicio del escenario elegido.
    call DevWave_Marcadores()
    call ExecuteFunc("Shop_Construir")
    // v22z: la unidad de la cámara del héroe dentro de los límites del escenario.
    loop
        exitwhen k > 11
        if Camera_DummyUnit[k] != null then
            call SetUnitX(Camera_DummyUnit[k], Esc_CX[e])
            call SetUnitY(Camera_DummyUnit[k], Esc_CY[e])
        endif
        set k = k + 1
    endloop
    call RemoveRect(Arena_Camara)
    set Arena_Camara = Rect(Esc_Cam[e * 4] + GetCameraMargin(CAMERA_MARGIN_LEFT), Esc_Cam[e * 4 + 1] + GetCameraMargin(CAMERA_MARGIN_BOTTOM), Esc_Cam[e * 4 + 2] - GetCameraMargin(CAMERA_MARGIN_RIGHT), Esc_Cam[e * 4 + 3] - GetCameraMargin(CAMERA_MARGIN_TOP))
    call SetCameraBoundsToRect(Arena_Camara)
    call ResetToGameCamera(0)
    set s = GetPlayerId(GetLocalPlayer())
    if s > 7 then
        set s = 0
    endif
    call SetCameraPosition(Esc_SX[e * 8 + s], Esc_SY[e * 8 + s])
''')
cambia('''    // Dev Mission title: HudMask_Apply runs from Title_Exit.
    call DevWave_Marcadores()
''', '''    // Dev Mission title: HudMask_Apply runs from Title_Exit.
    call Esc_Datos()
    call DevWave_Marcadores()
''')

# ---------------------------------------------------------------- pantalla de escenario (la de jefes)
cambia('''    set Boss_Icon[0] = 'DT31'
''', '''    // v24c: escenarios (iconos provisionales, objetos_v24c.py).
    set Boss_Icon[0] = 'DX00'
    set Boss_Icon[1] = 'DX01'
    set Boss_Icon[2] = 'DX02'
''')
cambia('''            set Boss_CellIcon[i] = Title_Pic('uidb', Boss_CellX(i), Boss_CellY(i), 64, 64, 402, 'DT32')
''', '''            set Boss_CellIcon[i] = Title_Pic('uidb', Boss_CellX(i), Boss_CellY(i), 64, 64, 402, Boss_Icon[i])
''')
viejo = re.search(r'    call Tx_Bind\(Boss_Bg\[0\], "[^"]*", 0\.04, 337\.4, 186\.5, -8\.0\)\n', src).group(0)
assert re.sub(r'\|cff[0-9a-f]{6}|\|r', '', viejo).count(U('Selección de boss')) == 1
src = src.replace(viejo, U(f'    call Tx_Bind(Boss_Bg[0], "{degradado("Selección de escenario")}", 0.04, {337.4 / 17 * 22:.1f}, 186.5, -8.0)\n'))
cambia('''// The centre shows boss cell b:''', '''// v24c: el nombre del escenario b en el centro (el texto ligado a Boss_Name).
function Esc_PonNombre takes integer b returns nothing
    local integer i = LoadInteger(Title_HT, GetHandleId(Boss_Name), 7) - 1
    if i >= 0 then
        set Tx_S[i] = Esc_Nom[b]
        set Tx_W[i] = Esc_NomW[b]
    endif
endfunction

// The centre shows boss cell b:''')
cambia('''    call Title_Skin(Boss_Card, Boss_Icon[b])
    call Title_Show(Boss_Card, true)
    call Title_Show(Boss_Name, true)
    if Boss_Shield == null then
        set Boss_Shield = Boss_Fx('ubs0', 560, 5.5 * k, 1)
    endif
    call SetUnitAnimation(Boss_Shield, "birth")
    call QueueUnitAnimation(Boss_Shield, "stand")
    call Boss_Remove(Boss_Beam)
    call Boss_Remove(Boss_Flame)
    call Boss_Remove(Boss_Spark)
    set Boss_Spark = null
    set Boss_Beam = Boss_Fx('ubs1', 560, 5 * k, 2)
    set Boss_Flame = Boss_Fx('ubs2', 560, 2 * k, 0.85)
    set Boss_SparkDone = false
    set Boss_FxTime = 0
''', '''    call Title_Skin(Boss_Card, Boss_Icon[b])
    // v24c: escenario: su nombre, sin la esfera ni sus efectos.
    call Esc_PonNombre(b)
    call Title_Show(Boss_Card, true)
    call Title_Show(Boss_Name, true)
''')
cambia('''    set Boss_Final = tied[GetRandomInt(0, n - 1)]
''', '''    set Boss_Final = tied[GetRandomInt(0, n - 1)]
    // v24c: la votación elige el escenario.
    set Esc_Elegido = Boss_Final
''')
cambia('''        call Title_Skin(Strat_Card[i], Boss_Icon[Boss_Final])
''', '''        // v24c: el jefe sigue siendo Nereus.
        call Title_Skin(Strat_Card[i], 'DT31')
''')
cambia('''    set Boss_SlotIcon[p] = Title_Pic('uidb', Hero_SlotX(p), 138.5, 53, 53, 402, 'DT32')
''', '''    set Boss_SlotIcon[p] = Title_Pic('uidb', Hero_SlotX(p), 138.5, 53, 53, 402, Boss_Icon[b])
''')
assert "'DX0" not in src.replace("set Boss_Icon[0] = 'DX00'", '').replace("set Boss_Icon[1] = 'DX01'", '').replace("set Boss_Icon[2] = 'DX02'", '')

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v24c', len(DES), 'textos;', ', '.join(f'{e[0]} {len(re.findall("DevWave_MarcaX", m))} oleada' for e, m in zip(ESC, marcas)))
