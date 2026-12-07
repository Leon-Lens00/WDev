#!/usr/bin/env python3
"""v32u (06/12/2026), sobre v32t. Plan: Proyect/docs/planes/devmission-viaje-v32u.md.

Paso 0, pantalla en negro entre mapas (informe errores/2026-12-06-183418-devmission-pantalla-listos-negro.md):
`Lst_Abrir` montaba en un solo hilo las piezas de la pantalla de listos y «Tus mejoras» de cada jugador, y sólo al final
quitaba el negro y arrancaba el reloj que lleva al mapa siguiente. Con 3 jugadores y tres mapas de mejoras (v32l en red,
05/12, al acabar Gold Port) es probable que pasara el límite de operaciones: el hilo moría y todo quedaba en negro.
- El reloj y el fundido de entrada van primero; las piezas comunes y cada jugador se montan en su propio hilo
  (ExecuteFunc): si uno se corta, el viaje sigue.
- Dentro de cada jugador, la cámara primero y «Tus mejoras» (Info_Ir) en otro hilo más.
- `Info_Lineas` (recorre la cadena letra a letra) sólo para las 20 entradas que se muestran (antes hasta 60).
Paso 2, arenas viejas en el terreno de Leon (guardado de las 18:00): coordenadas desplazadas con el OFF de cada arena;
rect de visión y cámara dentro de los límites nuevos; área jugable del w3i nuevo.
Pasos 3-7, cinco escenarios nuevos y la Costa rehecha con los puntos de puntos_v32u.py: 9 Bosque del Anciano (ESD),
10 Santuario Pandaren (2 tramos), 11 Overcraft, 12 Altar de Terrallende, 13 Torre AAA (3 tramos hasta v32w); Grom con los marcadores nuevos de Leon. Ruta de
13; tramos de VP generalizados; razas provisionales; misiones, música, charla y diálogo por escenario.
Uso: v32u.py ENTRADA.j SALIDA.j PUNTOS.json
"""
import sys

src = open(sys.argv[1], encoding='latin-1').read()
assert '\r\n' not in src


def u(t):
    """Texto nuevo en UTF-8 (como las cadenas que se ven en el juego) dentro del j leído byte a byte en latin-1."""
    return t.encode('utf-8').decode('latin-1')


def rep(t, viejo, nuevo):
    viejo, nuevo = u(viejo), u(nuevo)
    assert t.count(viejo) == 1, viejo[:80]
    return t.replace(viejo, nuevo)


# --- Paso 0 ---------------------------------------------------------------------------------------------------------
src = rep(src, """        set Info_E[Info_N] = s
        set Info_EL[Info_N] = Info_Lineas(s)
""", """        set Info_E[Info_N] = s
        // v32u: sólo se muestran 20; contar líneas recorre la cadena letra a letra.
        set Info_EL[Info_N] = 1
        if Info_N < 20 then
            set Info_EL[Info_N] = Info_Lineas(s)
        endif
""")

VIEJO = """// En negro: cada jugador en la tienda, directo a "Tus mejoras"; fundido de entrada y 45 s.
function Lst_Abrir takes nothing returns nothing
    local integer p = 0
    call DestroyTimer(GetExpiredTimer())
    call Lst_Piezas()
    set Lst_Fase = 0
    set Lst_T = 45
    set Ronda_Resta = 45
    loop
        exitwhen p > 11
        set Lst_Listo[p] = false
        set Lst_Visto[p] = false
        if Lst_Hay(p) then
"""
NUEVO = """// v32u: "Tus mejoras" de un jugador en su propio hilo (lo más caro: llena y pinta todas sus mejoras).
function Lst_InfoUno takes nothing returns nothing
    call Info_Ir(Lst_AbrirP)
endfunction

// v32u: un jugador en la tienda, directo a "Tus mejoras" (en su propio hilo, desde Lst_Abrir por nombre).
function Lst_AbrirUno takes nothing returns nothing
    local integer p = Lst_AbrirP
        if Lst_Hay(p) then
"""
src = rep(src, VIEJO, NUEVO)
# v32u: la cámara antes que las mejoras, y las mejoras en su hilo: si se cortan, el jugador igual ve la tienda.
src = rep(src, """            set Cua_Open[p] = true
            set Info_Visto[p] = false
            call Info_Ir(p)
            call Shop_Camara(p)
            if GetLocalPlayer() == Player(p) then
                call ClearSelection()
            endif
            call Cua_Mostrar(p, true)
        endif
        set p = p + 1
""", """            set Cua_Open[p] = true
            set Info_Visto[p] = false
            call Shop_Camara(p)
            if GetLocalPlayer() == Player(p) then
                call ClearSelection()
            endif
            call ExecuteFunc("Lst_InfoUno")
            call Cua_Mostrar(p, true)
        endif
        set p = p + 1
""")
VIEJO = """            call Cua_Mostrar(p, true)
        endif
        set p = p + 1
    endloop
    call Pres_Black(255, 0, 0.6)
    if Lst_Reloj == null then
        set Lst_Reloj = CreateTimer()
    endif
    call TimerStart(Lst_Reloj, 1., true, function Lst_Tic)
endfunction
"""
NUEVO = """            call Cua_Mostrar(p, true)
        endif
endfunction

// En negro: fundido de entrada y 45 s; cada jugador en la tienda, directo a "Tus mejoras".
// v32u: el reloj y el fundido primero, y las piezas y cada jugador en su propio hilo (límite de operaciones: con 3
// jugadores tras Gold Port el hilo se cortaba antes del fundido y todo quedaba en negro).
function Lst_Abrir takes nothing returns nothing
    local integer p = 0
    call DestroyTimer(GetExpiredTimer())
    set Lst_Fase = 0
    set Lst_T = 45
    set Ronda_Resta = 45
    loop
        exitwhen p > 11
        set Lst_Listo[p] = false
        set Lst_Visto[p] = false
        set p = p + 1
    endloop
    if Lst_Reloj == null then
        set Lst_Reloj = CreateTimer()
    endif
    call TimerStart(Lst_Reloj, 1., true, function Lst_Tic)
    call Pres_Black(255, 0, 0.6)
    call ExecuteFunc("Lst_Piezas")
    set p = 0
    loop
        exitwhen p > 11
        set Lst_AbrirP = p
        call ExecuteFunc("Lst_AbrirUno")
        set p = p + 1
    endloop
endfunction
"""
src = rep(src, VIEJO, NUEVO)
src = rep(src, "integer Info_N = 0\n", "integer Info_N = 0\n// v32u: jugador de Lst_AbrirUno.\ninteger Lst_AbrirP = 0\n")

# --- Paso 2: arenas viejas en su sitio nuevo ------------------------------------------------------------------------
# Desplazamiento en casillas (x, y) de cada arena de v32s al terreno de Leon (OFF de rehacer_ajuste_v32u.py); el j trae
# las coordenadas de v32r/v32s (mismo mundo). Zona militar y el campo de Yetix comparten terreno. La Costa (6) se
# desplaza también en Esc_*, pero sus puntos de oleada/tienda/munición se rehacen con los que puso Leon (paso 3).
# El Templo Zandalari (8) no tiene terreno ni está en la ruta: no se toca.
import re
OFF = {0: (182, -36), 1: (-34, -342), 2: (13, 10), 3: (22, -31), 4: (14, 77), 5: (14, 77), 6: (21, 35), 7: (246, -23)}
NUM = r'(-?\d+(?:\.\d*)?)'
movidos = {}


def fmt(v):
    return f'{v:.1f}'


def mover_linea(l, e, eje):
    dx, dy = OFF[e]
    m = re.search(r'=\s*' + NUM + r'\s*$', l)
    assert m, l
    v = float(m.group(1)) + (dx if eje == 'x' else dy) * 128
    movidos[e] = movidos.get(e, 0) + 1
    return l[:m.start(1)] + fmt(v) + l[m.end(1):]


def cuerpo(nombre):
    i = src.index(nombre + ' takes nothing returns nothing\n')
    i = src.rindex('\n', 0, i) + 1
    return i, src.index('endfunction\n', i)


def mover_funcion(nombre, e, reglas):
    global src
    i, j = cuerpo(nombre)
    out = []
    for l in src[i:j].split('\n'):
        for patron, eje in reglas:
            if re.match(patron, l):
                l = mover_linea(l, e, eje(l) if callable(eje) else eje)
                break
        out.append(l)
    src = src[:i] + '\n'.join(out) + src[j:]


PUNTOS = [(r'\s*set (DevWave_MarcaX|DevTienda_X|Recarga_X)\[', 'x'), (r'\s*set (DevWave_MarcaY|DevTienda_Y|Recarga_Y)\[', 'y')]
for e in (0, 1, 2, 3, 4, 5, 7):
    mover_funcion(f'function DevWave_Marcadores{e}', e, PUNTOS)
    mover_funcion(f'function DevTienda_Datos{e}', e, PUNTOS)

# Esc_Datos: índices e (centro), e*8+p (salidas), e*4+k (visión y cámara: k par x, impar y); Tramo_* de VP (3).
i, j = cuerpo('function Esc_Datos')
out = []
for l in src[i:j].split('\n'):
    m = re.match(r'\s*set (Esc_CX|Esc_CY|Esc_SX|Esc_SY|Esc_Vis|Esc_Cam|Tramo_CX|Tramo_CY|Tramo_SX|Tramo_SY|Tramo_Vis)\[(\d+)\]', l)
    if m:
        a, k = m.group(1), int(m.group(2))
        if a.startswith('Tramo'):
            e = 3
        else:
            e = k if a in ('Esc_CX', 'Esc_CY') else k // 8 if a in ('Esc_SX', 'Esc_SY') else k // 4
        eje = 'x' if a.endswith('X') else 'y' if a.endswith('Y') else ('x' if k % 2 == 0 else 'y')
        if e in OFF:
            l = mover_linea(l, e, eje)
    out.append(l)
src = src[:i] + '\n'.join(out) + src[j:]

# Rect de visión y cámara dentro de los límites de cámara del w3i nuevo: se corren hacia dentro sin cambiar el tamaño
# (la cámara apaisada no deforma el minimapa); sólo se recortan si no caben.
LIM = (-27136.0, -31488.0, 29184.0, 25344.0)


def encajar(r):
    r = list(r)
    for a, b2 in ((0, 2), (1, 3)):
        lo, hi = LIM[a], LIM[b2]
        if r[b2] - r[a] > hi - lo:
            r[a], r[b2] = lo, hi
        elif r[a] < lo:
            r[b2] += lo - r[a]
            r[a] = lo
        elif r[b2] > hi:
            r[a] -= r[b2] - hi
            r[b2] = hi
    return r


encajados = []
for a in ('Esc_Vis', 'Esc_Cam'):
    for e in OFF:
        pat = [re.compile(r'(\n\s*set %s\[%d\] = )%s\n' % (a, e * 4 + k, NUM)) for k in range(4)]
        ms = [p.search(src) for p in pat]
        r = [float(m.group(2)) for m in ms]
        n = encajar(r)
        if n != r:
            encajados.append((a, e))
            for p, v in zip(pat, n):
                src, k = p.subn(lambda m: m.group(1) + fmt(v) + '\n', src)
                assert k == 1
# Visión de los tramos de VP, igual.
for t in range(3):
    pat = [re.compile(r'(\n\s*set Tramo_Vis\[%d\] = )%s\n' % (t * 4 + k, NUM)) for k in range(4)]
    r = [float(p.search(src).group(2)) for p in pat]
    n = encajar(r)
    if n != r:
        encajados.append(('Tramo_Vis', t))
        for p, v in zip(pat, n):
            src, k = p.subn(lambda m: m.group(1) + fmt(v) + '\n', src)
            assert k == 1
print('paso 2: rect corridos dentro del mapa', encajados, file=sys.stderr)

# Puntos de oleada, tienda y munición que quedan en el borde sin juego (Grom llega a Y -31504): dentro de los límites
# con 64 de margen.
dentro = 0
for e in (0, 1, 2, 3, 4, 5, 7):
    for nombre in (f'function DevWave_Marcadores{e}', f'function DevTienda_Datos{e}'):
        i, j = cuerpo(nombre)
        trozo = src[i:j]

        def acota(m):
            global dentro
            eje = 0 if m.group(2) == 'X' else 1
            v = float(m.group(4))
            w = min(max(v, LIM[eje] + 64), LIM[eje + 2] - 64)
            if w != v:
                dentro += 1
            return m.group(1) + m.group(2) + m.group(3) + fmt(w)
        trozo = re.sub(r'(set (?:DevWave_Marca|DevTienda_|Recarga_))([XY])(\[\d+\] ?= ?)' + NUM, acota, trozo)
        src = src[:i] + trozo + src[j:]
print('paso 2: puntos llevados dentro de los límites', dentro, file=sys.stderr)

# Pozo del Sol de VP; puntos de inicio (Gold Port, mapa 2: el primer escenario en jugarse tras la intro está en
# Esc_*; los start locations sólo deben quedar dentro del mapa).
dx, dy = OFF[3]
src = rep(src, "'nPzS', 7428.3, -22717.4, 270.)", f"'nPzS', {7428.3 + dx * 128:.1f}, {-22717.4 + dy * 128:.1f}, 270.)")
dx, dy = OFF[2]
for p, (x, y) in enumerate([(21547, 18548), (21428, 18667), (21260, 18667), (21141, 18548), (21141, 18380),
                            (21260, 18261), (21428, 18261), (21547, 18380)]):
    src = rep(src, f'call DefineStartLocation({p}, {x}.0, {y}.0)', f'call DefineStartLocation({p}, {x + dx * 128}.0, {y + dy * 128}.0)')
# Área jugable real del w3i nuevo (448 x 448, límites de cámara del guardado de Leon, sin márgenes).
src = rep(src, 'set bj_mapInitialPlayableArea = Rect(-13440.0, -29824.0, 28416.0, 24320.0)',
          'set bj_mapInitialPlayableArea = Rect(-27136.0, -31488.0, 29184.0, 25344.0)')
print('paso 2: coordenadas movidas por escenario', dict(sorted(movidos.items())), file=sys.stderr)


# --- Pasos 3-7: escenarios 9-13 y la Costa rehecha ------------------------------------------------------------------
import json
PT = {int(k): v for k, v in json.load(open(sys.argv[3])).items()}
NOMBRES = {9: 'Bosque del Anciano', 10: 'Santuario Pandaren', 11: 'Overcraft', 12: 'Altar de Terrallende', 13: 'Torre AAA'}
TRAMO_BASE = {3: 0, 10: 3, 13: 5}       # índice del tramo 0 de cada escenario con tramos en Tramo_* (VP ocupa 0..2)


def grad(i, n):
    t = 1 - abs(2 * i / (n - 1) - 1)
    a, b = (0x96, 0xcd, 0xff), (0xfa, 0xfd, 0xff)
    return ''.join('%02x' % round(x + (y - x) * t) for x, y in zip(a, b))


def color(nombre):
    letras = nombre.replace(' ', '')
    out, k = '', 0
    for c in nombre:
        if c == ' ':
            out += ' '
        else:
            out += f'|cff{grad(k, len(letras))}{c}|r'
            k += 1
    return out


def cuerpo_puntos(t, sang):
    out = ''.join(f'{sang}set DevWave_MarcaX[{i}] = {fmt(x)}\n{sang}set DevWave_MarcaY[{i}] = {fmt(y)}\n'
                  for i, (x, y) in enumerate(t['oleada']))
    return out + f'{sang}set DevWave_Marcas = {len(t["oleada"])}\n'


def cuerpo_tienda(e, t, sang, con_n):
    out = ''.join(f'{sang}set DevTienda_X[{i}]={fmt(x)}\n{sang}set DevTienda_Y[{i}]={fmt(y)}\n{sang}set DevTienda_F[{i}]={fmt(f)}\n'
                  for i, (x, y, f) in enumerate(t['tienda']))
    out += ''.join(f'{sang}set Recarga_X[{i}]={fmt(x)}\n{sang}set Recarga_Y[{i}]={fmt(y)}\n'
                   for i, (x, y) in enumerate(t['municion']))
    if con_n:
        out += f'{sang}set Esc_TiendaN[{e}]={len(t["tienda"])}\n{sang}set Esc_RecN[{e}]={len(t["municion"])}\n'
    return out


def por_tramo(ts, f, sang):
    if len(ts) == 1:
        return f(ts[0], sang)
    out = ''
    for k, t in enumerate(ts):
        cab = 'if' if k == 0 else 'elseif'
        out += (f'{sang[:-4]}{cab} Tramo == {k} then\n' if k < len(ts) - 1 else f'{sang[:-4]}else\n') + f(t, sang)
    return out + f'{sang[:-4]}endif\n'


wave_fn, tienda_fn = '', ''
for e in (9, 10, 11, 12, 13):
    ts = PT[e]['tramos']
    zonas = ', '.join(t['zona'] for t in ts)
    sang = '            ' if len(ts) > 1 else '        '
    wave_fn += (f'    // v32u: {NOMBRES[e]} ({zonas}; puntos de Leon, puntos_v32u.py).\n'
                f'    function DevWave_Marcadores{e} takes nothing returns nothing\n'
                + por_tramo(ts, cuerpo_puntos, sang) + '    endfunction\n')
    sang = '        ' if len(ts) > 1 else '    '
    tienda_fn += (f'// v32u: {NOMBRES[e]} (puntos de Leon, puntos_v32u.py; facing del hpea más cercano).\n'
                  f'function DevTienda_Datos{e} takes nothing returns nothing\n'
                  + por_tramo(ts, lambda t, sg: cuerpo_tienda(e, t, sg, len(ts) > 1), sang) + 'endfunction\n\n')
# La Costa (6) rehecha y Grom (7) con los marcadores nuevos de Leon: se sustituyen los cuerpos de sus dos funciones.
for nombre, nuevo in tuple(x for e in (6, 7) for x in (
        (f'    function DevWave_Marcadores{e} takes nothing returns nothing\n',
         f'    function DevWave_Marcadores{e} takes nothing returns nothing\n' + cuerpo_puntos(PT[e]['tramos'][0], '        ')),
        (f'function DevTienda_Datos{e} takes nothing returns nothing\n',
         f'function DevTienda_Datos{e} takes nothing returns nothing\n' + cuerpo_tienda(e, PT[e]['tramos'][0], '    ', False)))):
    assert src.count(nombre) == 1
    i = src.index(nombre)
    fin = '    endfunction\n' if nombre.startswith('    ') else '\nendfunction\n'
    j = src.index(fin, i) + (0 if nombre.startswith('    ') else 1)
    src = src[:i] + u(nuevo) + src[j:]
src = rep(src, '    // v24c: los del escenario elegido (main con Gold Port; Title_Partida otra vez con el elegido).\n',
          wave_fn + '    // v24c: los del escenario elegido (main con Gold Port; Title_Partida otra vez con el elegido).\n')
src = rep(src, '// v24c: los del escenario elegido.\nfunction DevTienda_Datos takes nothing returns nothing\n',
          tienda_fn + '// v24c: los del escenario elegido.\nfunction DevTienda_Datos takes nothing returns nothing\n')
ram_w = ''.join(f'        elseif Esc_Elegido == {e} then\n            call DevWave_Marcadores{e}()\n' for e in (9, 10, 11, 12, 13))
src = rep(src, '        elseif Esc_Elegido == 8 then\n            call DevWave_Marcadores8()\n        else\n',
          '        elseif Esc_Elegido == 8 then\n            call DevWave_Marcadores8()\n' + ram_w + '        else\n')
ram_t = ''.join(f'    elseif Esc_Elegido == {e} then\n        call DevTienda_Datos{e}()\n' for e in (9, 10, 11, 12, 13))
src = rep(src, '    elseif Esc_Elegido == 8 then\n        call DevTienda_Datos8()\n    else\n',
          '    elseif Esc_Elegido == 8 then\n        call DevTienda_Datos8()\n' + ram_t + '    else\n')

# Esc_* de los escenarios nuevos y de la Costa, en su propio hilo al final de Esc_Datos.
d = '// v32u: escenarios 9-13, la Costa rehecha y Grom (puntos_v32u.py); por nombre al final de Esc_Datos.\n'
d += 'function Esc_DatosV32u takes nothing returns nothing\n'
for e in (6, 7, 9, 10, 11, 12, 13):
    ts = PT[e]['tramos']
    t0 = ts[0]
    d += f'    // {NOMBRES.get(e, {6: "Costa del Caribe", 7: "Arena de Grom"}.get(e))}\n'
    d += f'    set Esc_CX[{e}] = {fmt(t0["centro"][0])}\n    set Esc_CY[{e}] = {fmt(t0["centro"][1])}\n'
    for p, (x, y) in enumerate(t0['inicio']):
        d += f'    set Esc_SX[{e * 8 + p}] = {fmt(x)}\n    set Esc_SY[{e * 8 + p}] = {fmt(y)}\n'
    if len(ts) == 1:
        d += f'    set Esc_TiendaN[{e}] = {len(t0["tienda"])}\n    set Esc_RecN[{e}] = {len(t0["municion"])}\n'
    for k in range(4):
        d += f'    set Esc_Vis[{e * 4 + k}] = {fmt(t0["vision"][k])}\n    set Esc_Cam[{e * 4 + k}] = {fmt(PT[e]["camara"][k])}\n'
    if e in NOMBRES:
        d += f'    set Esc_Nom[{e}] = "{color(NOMBRES[e])}"\n    set Esc_NomW[{e}] = {fmt(round(31.3 * len(NOMBRES[e]), 1))}\n'
    if len(ts) > 1:
        for k, t in enumerate(ts):
            b = TRAMO_BASE[e] + k
            d += f'    set Tramo_CX[{b}] = {fmt(t["centro"][0])}\n    set Tramo_CY[{b}] = {fmt(t["centro"][1])}\n'
            for p, (x, y) in enumerate(t['inicio']):
                d += f'    set Tramo_SX[{b * 8 + p}] = {fmt(x)}\n    set Tramo_SY[{b * 8 + p}] = {fmt(y)}\n'
            for q in range(4):
                d += f'    set Tramo_Vis[{b * 4 + q}] = {fmt(t["vision"][q])}\n'
d += 'endfunction\n\n'
src = rep(src, 'function Esc_Datos takes nothing returns nothing\n', d + 'function Esc_Datos takes nothing returns nothing\n')
src = rep(src, '\nendfunction\n\n// v24c: Swamped Temple (v22w).',
          '\n    call ExecuteFunc("Esc_DatosV32u")\nendfunction\n\n// v24c: Swamped Temple (v22w).')

# Razas provisionales (hasta v32v) y funciones del viaje, tras Raza_DeEsc (antes de todos sus usos).
src = rep(src, '''    elseif e == 8 then
        // v26m: Templo Zandalari, Elfos sanguinarios.
        return 4
    endif
    return 0
endfunction
''', '''    elseif e == 8 then
        // v26m: Templo Zandalari, Elfos sanguinarios.
        return 4
    elseif e == 9 then
        // v32u: provisionales hasta v32v. Bosque del Anciano (ESD): nagas de Swamped.
        return 5
    elseif e == 10 then
        // Santuario Pandaren: demonios de VP (Sanctuary trae demonios y no-muertos).
        return 7
    elseif e == 12 then
        // Altar de Terrallende: elfos de sangre, como el templo.
        return 4
    elseif e == 13 then
        // Torre AAA: peruanos de la Ciudad.
        return 6
    endif
    // Overcraft (11): humanos de Gold Port hasta v32v.
    return 0
endfunction

// v32u: viaje de 13: 0 1 2 3 9 6 7 10 11 12 4 5 13 (Leon, 06/12). El 8 (Templo Zandalari) queda fuera.
function Esc_Sig takes integer e returns integer
    if e == 3 then
        return 9
    elseif e == 9 then
        return 6
    elseif e == 6 then
        return 7
    elseif e == 7 then
        return 10
    elseif e == 10 then
        return 11
    elseif e == 11 then
        return 12
    elseif e == 12 then
        return 4
    elseif e == 4 then
        return 5
    elseif e == 5 then
        return 13
    elseif e < 3 then
        return e + 1
    endif
    return 13
endfunction

// v32u: posición del escenario en el viaje (0..12).
function Esc_Pos takes integer e returns integer
    local integer k = 0
    local integer x = 0
    loop
        exitwhen x == e or k >= 12
        set x = Esc_Sig(x)
        set k = k + 1
    endloop
    return k
endfunction

// v32u: escenario cuyo diálogo y charla usa e. El Altar (12) toma los del Templo Zandalari (8, misma raza y fuera de
// la ruta); ESD, Pandaren, Overcraft y la Torre aún no tienen diálogo ni charla (- 1).
function Esc_DlgEsc takes integer e returns integer
    if e == 12 then
        return 8
    elseif e >= 9 then
        return - 1
    endif
    return e
endfunction

// v32u: misiones (Mis_Plan): el Altar usa las del Templo.
function Esc_MisEsc takes integer e returns integer
    if e == 12 then
        return 8
    endif
    return e
endfunction

// v32u: escenarios con tramos (VP 3, Santuario Pandaren 2, Torre 3 hasta v32w).
function Tramo_Hay takes nothing returns boolean
    return Esc_Elegido == 3 or Esc_Elegido == 10 or Esc_Elegido == 13
endfunction

function Tramo_Base takes nothing returns integer
    if Esc_Elegido == 10 then
        return 3
    elseif Esc_Elegido == 13 then
        return 5
    endif
    return 0
endfunction

function Tramo_Max takes nothing returns integer
    if Esc_Elegido == 10 then
        return 1
    endif
    return 2
endfunction

// v32u: toca cambiar de tramo con r (JefePres_Ronda): a para salir del 0, b para salir del 1. Pandaren: Panda Wars la
// wave 1 y Sanctuary las waves 2 y 3.
function Tramo_Toca takes integer r, integer a, integer b returns boolean
    if Esc_Elegido == 3 or Esc_Elegido == 13 then
        return ( Tramo == 0 and r >= a ) or ( Tramo == 1 and r >= b )
    elseif Esc_Elegido == 10 then
        return Tramo == 0 and r >= a
    endif
    return false
endfunction
''')

# Ruta.
src = rep(src, '''    if Esc_Elegido == 3 then
        set Esc_Elegido = 6
    elseif Esc_Elegido == 6 then
        set Esc_Elegido = 7
    elseif Esc_Elegido == 7 then
        set Esc_Elegido = 4
    else
        set Esc_Elegido = IMinBJ(5, Esc_Elegido + 1)
    endif
    set e = Esc_Elegido
    set Esc_Final = e == 5
    if e >= 7 then
        call Dlg_DatosTres()
    elseif e >= 4 then
        call Dlg_Datos(true)
    endif
''', '''    // v32u: viaje de 13 (Esc_Sig); el final es la Torre AAA (13).
    set Esc_Elegido = Esc_Sig(Esc_Elegido)
    set e = Esc_Elegido
    set Esc_Final = e == 13
    if Esc_DlgEsc(e) >= 7 then
        call Dlg_DatosTres()
    elseif Esc_DlgEsc(e) >= 4 then
        call Dlg_Datos(true)
    endif
''')

# Tramos generalizados.
src = rep(src, '    elseif Esc_Elegido == 3 and ( ( Tramo == 0 and JefePres_Ronda >= 3 ) or ( Tramo == 1 and JefePres_Ronda >= 5 ) ) then',
          '    elseif Tramo_Toca(JefePres_Ronda, 3, 5) then')
src = rep(src, '    if Esc_Elegido == 3 and ( ( Tramo == 0 and JefePres_Ronda + 2 >= 3 ) or ( Tramo == 1 and JefePres_Ronda + 2 >= 5 ) ) then',
          '    if Tramo_Toca(JefePres_Ronda + 2, 3, 5) then')
src = rep(src, '            if Esc_Elegido == 3 and Jefe_Pend > 0 and ( ( Tramo == 0 and JefePres_Ronda >= 4 ) or ( Tramo == 1 and JefePres_Ronda >= 7 ) ) then',
          '            if Jefe_Pend > 0 and Tramo_Toca(JefePres_Ronda, 4, 7) then')
src = rep(src, '''    if Esc_Elegido != 3 then
        set n = IMaxBJ(1, (Esc_RecN[Esc_Elegido] * Ola_W() + 2) / 3)''', '''    // v32u: igual en todo escenario con tramos.
    if not Tramo_Hay() then
        set n = IMaxBJ(1, (Esc_RecN[Esc_Elegido] * Ola_W() + 2) / 3)''')
src = rep(src, '        exitwhen z >= Esc_RecN[3]\n        set Recarga_On[z] = false',
          '        exitwhen z >= Esc_RecN[Esc_Elegido]\n        set Recarga_On[z] = false')
src = rep(src, '''    set Tramo = IMinBJ(2, Tramo + 1)
    set t = Tramo
''', '''    // v32u: el tramo t de este escenario en Tramo_* (Tramo_Base).
    set Tramo = IMinBJ(Tramo_Max(), Tramo + 1)
    set t = Tramo_Base() + Tramo
''')
src = rep(src, '''    if Tramo == 2 then
        set s = "|cffffcc00Centro de la aldea: protege el Pozo del Sol.|r"
    endif
''', '''    if Esc_Elegido == 3 and Tramo == 2 then
        set s = "|cffffcc00Centro de la aldea: protege el Pozo del Sol.|r"
    elseif Esc_Elegido == 10 then
        set s = "|cffffcc00Santuario: los no-muertos y los demonios toman el templo pandaren.|r"
    elseif Esc_Elegido == 13 and Tramo == 1 then
        set s = "|cffffcc00Torre: el Bosque.|r"
    elseif Esc_Elegido == 13 then
        set s = "|cffffcc00Torre: el Hielo.|r"
    endif
''')

# Misiones: el Altar usa las del Templo (8); los demás, las suyas (Mis_Plan 27-35 y 39-41).
src = rep(src, '    local integer i = Esc_Elegido * 3 + IMinBJ(3, IMaxBJ(1, Mis_Ola)) - 1\n',
          '    local integer i = Esc_MisEsc(Esc_Elegido) * 3 + IMinBJ(3, IMaxBJ(1, Mis_Ola)) - 1\n')
src = rep(src, '    set Mis_Tipo = Mis_Plan[Esc_Elegido * 3 + IMinBJ(3, Mis_Ola) - 1]\n',
          '    set Mis_Tipo = Mis_Plan[Esc_MisEsc(Esc_Elegido) * 3 + IMinBJ(3, Mis_Ola) - 1]\n')
PLAN = {9: [(5, 'Pozos de luna'), (1, 'Centinelas heridas'), (7, 'Druida de EVO')],
        10: [(4, 'Barriles de cerveza'), (2, ''), (1, 'Monjes del santuario')],
        11: [(1, 'Mineros atrapados'), (5, 'Balizas de Overcraft'), (8, 'Jefes de Overcraft')],
        13: [(4, 'Cajas de natilla de la Torre'), (1, 'Peruanos sanos'), (8, 'Minijefes de la Torre')]}
mis = ''.join(f'    set Mis_Plan[{e * 3 + k}] = {t}\n    set Mis_Sabor[{e * 3 + k}] = "{n}"\n'
              for e, l in PLAN.items() for k, (t, n) in enumerate(l))
src = rep(src, '''    set Mis_Sabor[26] = "Kael'thas"
endfunction
''', '''    set Mis_Sabor[26] = "Kael'thas"
    // v32u: escenarios nuevos (el Altar, 12, usa los del Templo: Esc_MisEsc).
''' + mis + 'endfunction\n')
src = rep(src, "    if Esc_Elegido == 7 or Esc_Elegido == 8 then\n        set id = 'nDB1'",
          "    if Esc_Elegido == 7 or Esc_Elegido == 8 or Esc_Elegido == 12 then\n        set id = 'nDB1'")
src = rep(src, "    elseif Esc_Elegido == 8 then\n        set id = 'nDP2'", "    elseif Esc_Elegido == 8 or Esc_Elegido == 12 then\n        set id = 'nDP2'")

# Charla tras los jefes y diálogo de llegada.
src = rep(src, '''    call Chr_Parar()
    call Chr_Guion(IMinBJ(8, IMaxBJ(0, Esc_Elegido)) * 3 + Ola_W() - 1)
''', '''    call Chr_Parar()
    // v32u: sin charla propia todavía en ESD, Pandaren, Overcraft y la Torre; el Altar usa la del Templo.
    if Esc_DlgEsc(Esc_Elegido) < 0 then
        return
    endif
    call Chr_Guion(IMinBJ(8, IMaxBJ(0, Esc_DlgEsc(Esc_Elegido))) * 3 + Ola_W() - 1)
''')
i = src.index('function Dlg_Abrir takes nothing returns nothing\n')
j = src.index('\nendfunction\n', i)
cuerpo = src[i:j]
assert cuerpo.count('Esc_Elegido') == 6, cuerpo.count('Esc_Elegido')
cuerpo = cuerpo.replace('Esc_Elegido', 'Esc_DlgEsc(Esc_Elegido)')
viejo = u('    // v26m: la selva (7), el templo (8) y el epílogo, que ahora va tras el templo, en el tercer juego.\n')
assert cuerpo.count(viejo) == 1
cuerpo = cuerpo.replace(viejo, u('''    // v32u: los escenarios nuevos sin diálogo propio pasan directos a READY.
    if not Dlg_Epi and Esc_DlgEsc(Esc_Elegido) < 0 then
        call Dlg_Fin()
        return
    endif
''') + viejo)
src = src[:i] + cuerpo + src[j:]

# Música: sólo quedan OleadaTema1..10 (v32n); dos temas por mapa según su posición en el viaje, de 5 en 5.
i = src.index('function Ronda_TemaIndice takes nothing returns integer\n')
j = src.index('\nendfunction\n', i)
src = src[:i] + u('''function Ronda_TemaIndice takes nothing returns integer
    // v32u: sólo quedan los temas 1..10 (v32n quitó 11..17 y el script los seguía pidiendo: Swamped y Yetix sin
    // música). Por posición en el viaje: mapas 1, 6 y 11 con 1/2; 2, 7 y 12 con 3/4; y así de dos en dos.
    local integer b = 0
    if Rush_TemaB then
        set b = 1
    endif
    return 2 * ModuloInteger(Esc_Pos(Esc_Elegido), 5) + 1 + b''') + src[j:]

open(sys.argv[2], 'w', encoding='latin-1', newline='\n').write(src)
