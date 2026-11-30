#!/usr/bin/env python3
"""v25s (26/11/2026), sobre v25r: Village Protectors como cuarto escenario, en tres tramos (plan
devmission-village-protectors.md).

Leon: "si viste el terreno tiene 3 tramos, izquierda centro y derecha, al empezar la wave apareceremos en la
izquierda, solo funcionara en esos puntos las 3 primeras tandas, al tomar el cofre que ya lleva a la 4ta tanda entrara
un fade rapido y apareceremos en el tramo derecho, ahi sera hasta la 6ta tanda, luego sera los mismo y apareceremos en
el centro ... para cambiar de tramos sera obligatorio eliminar a todos los enemigos"; "el pozo de sol puede salir en su
misma ubicacion pero estara invulnerable o estara tipo decoracion, haciendo de efecto especial su animacion morada que
tiene, al terminar las tandas tomara su color amarillo"; y el diálogo arreglado con todo esto.

- Escenario 3 tras Gold Port (que deja de ser el último): Raza_DeEsc(3) = 7 (demonios), Etapa_Montar hasta 3,
  Esc_Final con 3, diálogo 42-55 (Dlg_Abrir), Esc_Datos con el inicio, visión del tramo 0 y la cámara de toda VP.
- Tramos (vp_tramos_v25s.py, desde los marcadores de Leon): 0 izquierda, 1 derecha, 2 centro. DevWave_Marcadores3 y
  DevTienda_Datos3 dan los puntos de oleada, tienda y munición del tramo activo (Tramo).
- Cambio de tramo: la bolsa del jefe que lleva a la tanda 4 (JefePres_Ronda 4, tramo 0) o a la 7 (tramo 1), cogida o
  pasados sus 60 s, no lanza la tanda siguiente: Jefe_Espera sigue (el jefe siguiente no sale) y Tramo_Tic mira cada
  0,5 s que no quede ninguna unidad de la oleada en el mapa ni por salir (o 12 s sin ninguna en el mapa). Entonces,
  fundido rápido a negro (0,35 s), el tramo siguiente (munición, bolsas sueltas fuera, tienda y Refuerzo, héroes en su
  inicio, cámara, visión y puntos de oleada) y fundido de entrada; allí empiezan la tanda siguiente y, si se cogió la
  bolsa, el Refuerzo de mejoras.
- Pozo del Sol ('nPzS', objetos_v25s.py): al entrar en VP en (7428, -22717), morado en bucle (Spell de PozoSol.mdx);
  al acabar la última tanda, Stand (agua azul y partículas doradas) y un destello; la victoria espera 6 s (antes 2).
- Área jugable de main con el sur de VP (-29824, como el w3i).
- Diálogo: 56 mensajes (dialogo_v25s/guion_v25s.py); voces de la unidad también en los de VP.
Uso: v25s.py ENTRADA.j SALIDA.j TRAMOS_JSON DIALOGUEDATA.j DIALOGUEPROJECTION.j DIALOGUEDATA_V24J.j
"""
import json
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
datos = json.loads(Path(sys.argv[3]).read_text())
gen = Path(sys.argv[4]).read_text('utf-8')
proj = Path(sys.argv[5]).read_text('utf-8')
gen_v24j = Path(sys.argv[6]).read_text('utf-8')
U = lambda s: s.encode('utf-8').decode('latin-1')
POR_ESC = 14
TR = datos['tramos']
CAM = datos['camara']
FX, FY = datos['fuente']
f1 = lambda v: f'{float(v):.1f}'


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:120])
    src = src.replace(viejo, nuevo)


def sub1(t, a, b):
    assert t.count(a) == 1, a
    return t.replace(a, b)


# --- DialogueData generado -> JASS plano, con Cairne a la izquierda (como v24j.py) ---
def plano(g, n):
    g = sub1(g, " constant integer DIALOGUE_LEFT_TYPE = 'dpa0'\n", " constant integer DIALOGUE_LEFT_TYPE = 'dca0'\n")
    g = sub1(g, ' constant integer DIALOGUE_LEFT_TALK = 3\n', ' constant integer DIALOGUE_LEFT_TALK = 1\n')
    g = sub1(g, ' constant integer DIALOGUE_LEFT_IDLE_COUNT = 3\n', ' constant integer DIALOGUE_LEFT_IDLE_COUNT = 1\n')
    g = sub1(g, ''' set DialogueLeftIdle[0] = 0
 set DialogueLeftIdleDuration[0] = 3.333000
 set DialogueLeftIdle[1] = 1
 set DialogueLeftIdleDuration[1] = 10.000000
 set DialogueLeftIdle[2] = 2
 set DialogueLeftIdleDuration[2] = 5.200000
''', ''' set DialogueLeftIdle[0] = 0
 set DialogueLeftIdleDuration[0] = 12.000000
''')
    assert f' constant integer DIALOGUE_COUNT = {n}\n' in g
    a = g.index('globals\n')
    b = g.index('endglobals\n', a)
    glob = g[a + len('globals\n'):b]
    assert 'private' not in glob
    glob = '\n'.join(l.strip() for l in glob.splitlines()) + '\n'
    a = g.index('function DialogueText takes')
    b = g.index('private function Init takes')
    funcs = g[a:b]
    cargas = re.findall(r'^private function (Load\d+) takes nothing returns nothing$', funcs, re.M)
    assert cargas == ['Load%d' % i for i in range(len(cargas))], cargas
    funcs = re.sub(r'^private function (Load\d+) ', r'function DialogueData___\1 ', funcs, flags=re.M)
    assert 'private' not in funcs
    init = 'function DialogueData___Init takes nothing returns nothing\n' + ''.join(
        ' call ExecuteFunc("DialogueData___%s")\n' % c for c in cargas) + 'endfunction\n'
    # Cursor global de todos los mensajes: los arrays JASS llegan a 8191.
    assert max(int(x) for x in re.findall(r'set DialogueBody0\[(\d+)\]', funcs)) < 8191
    return U(glob), U(funcs + init)


pa = proj.index('globals\n')
pb = proj.index('endglobals\n', pa)
for l in proj[pa + 8:pb].strip().splitlines():
    nom, val = l.strip().split(' = ')
    assert U(nom + '= ' + val.replace('-', '- ')) in src, l
def corrige(t):
    """Palabras pegadas, como v24l.py: los trozos siguientes del mismo renglón tras uno que acaba en espacio se corren
    0,0104 de pantalla (acumulado)."""
    fin = {int(a): int(b) for a, b in re.findall(r'set DialogueEnd\[(\d+)\] = (\d+)', t)}
    cuerpo = {(int(a), int(b)): c for a, b, c in re.findall(r'set DialogueBody(\d+)\[(\d+)\] = "([^"]*)"', t)}
    ye = {(int(a), int(b)): c for a, b, c in re.findall(r'set DialogueY(\d+)\[(\d+)\] = (-?[\d.]+)', t)}
    mover = {}
    pares = 0
    for pg, e in fin.items():
        acum = 0.
        for s in range(1, 12):
            if ye.get((s, pg)) != ye.get((s - 1, pg)):
                acum = 0.
                continue
            a, b = cuerpo.get((s - 1, e), ''), cuerpo.get((s, e), '')
            if a and b and a.endswith(' '):
                acum += 0.0104
                pares += 1
            if acum:
                mover[(s, pg)] = acum

    def corre(m):
        s, pg, v = int(m.group(1)), int(m.group(2)), m.group(3)
        if (s, pg) not in mover:
            return m.group(0)
        return f'set DialogueX{s}[{pg}] = {float(v) + mover[(s, pg)]:.6f}'

    return re.sub(r'set DialogueX(\d+)\[(\d+)\] = (-?[\d.]+)', corre, t), pares


glob, funcs = plano(gen, 4 * POR_ESC)
funcs, pares = corrige(funcs)
glob0, funcs0 = plano(gen_v24j, 3 * POR_ESC)
funcs0, pares0 = corrige(funcs0)
assert pares0 == 103, pares0
a = src.index('//globals from DialogueData:\nconstant boolean LIBRARY_DialogueData=true\n')
a = src.index('\n', src.index('\n', a) + 1) + 1
b = src.index('//endglobals from DialogueData\n')
# Lo que hay es exactamente lo que puso v24j.py: nada más lo tocó después.
assert src[a:b] == glob0
src = src[:a] + glob + src[b:]
a = src.index('function DialogueText takes')
b = src.index('function DialogueData___Init takes nothing returns nothing\n')
b = src.index('endfunction\n', b) + len('endfunction\n')
assert src[a:b] == funcs0
src = src[:a] + funcs + src[b:]
assert src.count('function DialogueText takes') == 1

cambia('''// v24j: mensajes del diálogo abierto (14 por escenario: Swamped 0-13, la Ciudadela 14-27, Gold Port 28-41).
integer Dlg_Desde= 0
integer Dlg_Hasta= 42
''', '''// v24j: mensajes del diálogo abierto (14 por escenario: Swamped 0-13, la Ciudadela 14-27, Gold Port 28-41).
// v25s: Village Protectors 42-55.
integer Dlg_Desde= 0
integer Dlg_Hasta= 56
// v25s: Village Protectors (escenario 3) en tres tramos: 0 izquierda, 1 derecha, 2 centro (Tramo_*).
integer Tramo= 0
boolean Tramo_Cogida= false
integer Tramo_Quietos= 0
timer Tramo_Reloj= null
real array Tramo_SX
real array Tramo_SY
real array Tramo_CX
real array Tramo_CY
real array Tramo_Vis
unit Pozo_U= null
timer Pozo_Reloj= null
''')
cambia(f'''    set Dlg_Desde = IMinBJ(2, IMaxBJ(0, Esc_Elegido)) * {POR_ESC}
''', f'''    set Dlg_Desde = IMinBJ(3, IMaxBJ(0, Esc_Elegido)) * {POR_ESC}
''')
# Voces de la unidad que habla en el de VP (las mismas que ya usan los otros tres).
VOCES = {42: 'Tauren\\\\TaurenWhat1', 44: 'Tauren\\\\TaurenPissed3', 47: 'Cairne\\\\CairneWhat2',
         50: 'Tauren\\\\TaurenYes1', 53: 'Cairne\\\\CairneYes1', 55: 'Cairne\\\\CairneWarcry1'}
cambia('''    elseif pg == 41 then
        return "Units\\\\Orc\\\\Cairne\\\\CairneWarcry1.wav"
    endif
''', '''    elseif pg == 41 then
        return "Units\\\\Orc\\\\Cairne\\\\CairneWarcry1.wav"
''' + ''.join(f'''    elseif pg == {k} then
        return "Units\\\\Orc\\\\{v}.wav"
''' for k, v in VOCES.items()) + '''    endif
''')
for v in VOCES.values():
    assert U(f'"Units\\\\Orc\\\\{v}.wav"') in src.split('function Dlg_VozArchivo')[1].split('endfunction')[0]

# --- Raza por escenario (la -prueba de v25r la tenía a 7 en todos) ---
m = re.search(r'function Raza_DeEsc takes integer e returns integer\n.*?\nendfunction\n', src, re.S)
assert m and src.count('function Raza_DeEsc takes') == 1
src = src[:m.start()] + U('''// v24j: raza de cada escenario: Swamped Temple nagas (5), la Ciudadela peruanos (6), Gold Port humanos (0).
// v25s: Village Protectors demonios (7).
function Raza_DeEsc takes integer e returns integer
    if e == 0 then
        return 5
    elseif e == 1 then
        return 6
    elseif e == 3 then
        return 7
    endif
    return 0
endfunction
''') + src[m.end():]
cambia('function Ronda_Lanzar takes nothing returns nothing\n', '''// v25s: Pozo del Sol de VP, decorativo (Aloc, invulnerable): morado en bucle (Spell) mientras dura VP.
function Pozo_Morado takes nothing returns nothing
    if Pozo_U != null then
        call SetUnitAnimationByIndex(Pozo_U, 1)
    endif
endfunction

function Pozo_Crear takes nothing returns nothing
    if Pozo_U != null then
        return
    endif
    set Pozo_U = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'nPzS', ''' + f1(FX) + ', ' + f1(FY) + ''', 270.)
    call SetUnitInvulnerable(Pozo_U, true)
    call Pozo_Morado()
    // Por si el motor lo vuelve a Stand: Spell otra vez cada 3,7 s (su color no cambia en toda la secuencia).
    set Pozo_Reloj = CreateTimer()
    call TimerStart(Pozo_Reloj, 3.7, true, function Pozo_Morado)
endfunction

// Al acabar la última tanda: su color de siempre (Stand: agua azul y partículas doradas).
function Pozo_Dorar takes nothing returns nothing
    if Pozo_U == null then
        return
    endif
    call PauseTimer(Pozo_Reloj)
    call SetUnitAnimationByIndex(Pozo_U, 0)
    call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Human\\\\Resurrect\\\\ResurrectCaster.mdl", GetUnitX(Pozo_U), GetUnitY(Pozo_U)))
    call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Human\\\\HolyBolt\\\\HolyBoltSpecialArt.mdl", GetUnitX(Pozo_U), GetUnitY(Pozo_U)))
endfunction

function Ronda_Lanzar takes nothing returns nothing
''')

# --- Esc_Datos: VP (escenario 3) y los tres tramos ---
NOMBRE = 'Village Protectors'
letras = [c for c in NOMBRE if c != ' ']
def grad(i, n):
    t = 1 - abs(2 * i / (n - 1) - 1)
    a, b = (0x96, 0xcd, 0xff), (0xfa, 0xfd, 0xff)
    return ''.join('%02x' % round(x + (y - x) * t) for x, y in zip(a, b))
nom, k = '', 0
for c in NOMBRE:
    if c == ' ':
        nom += ' '
    else:
        nom += f'|cff{grad(k, len(letras))}{c}|r'
        k += 1
t0 = TR[0]
esc = ['    // v25s: Village Protectors (tramo 0, la izquierda; los otros en Tramo_*).',
       f'    set Esc_CX[3] = {f1(t0["centro"][0])}', f'    set Esc_CY[3] = {f1(t0["centro"][1])}']
for p, (x, y) in enumerate(t0['inicio']):
    esc += [f'    set Esc_SX[{24 + p}] = {f1(x)}', f'    set Esc_SY[{24 + p}] = {f1(y)}']
esc += [f'    set Esc_TiendaN[3] = {len(t0["tienda"])}', f'    set Esc_RecN[3] = {len(t0["municion"])}']
for i in range(4):
    esc += [f'    set Esc_Vis[{12 + i}] = {f1(t0["vision"][i])}', f'    set Esc_Cam[{12 + i}] = {f1(CAM[i])}']
esc += [f'    set Esc_Nom[3] = "{nom}"', f'    set Esc_NomW[3] = {f1(round(31.3 * len(NOMBRE), 1))}']
for t, d in enumerate(TR):
    esc += [f'    set Tramo_CX[{t}] = {f1(d["centro"][0])}', f'    set Tramo_CY[{t}] = {f1(d["centro"][1])}']
    for p, (x, y) in enumerate(d['inicio']):
        esc += [f'    set Tramo_SX[{t * 8 + p}] = {f1(x)}', f'    set Tramo_SY[{t * 8 + p}] = {f1(y)}']
    for i in range(4):
        esc += [f'    set Tramo_Vis[{t * 4 + i}] = {f1(d["vision"][i])}']
cambia('''    set Esc_NomW[2] = 281.5
endfunction
''', '''    set Esc_NomW[2] = 281.5
''' + '\n'.join(esc) + '''
endfunction
''')

# Tienda y munición del tramo activo.
def rama_tienda(d):
    l = []
    for k, (x, y, f) in enumerate(d['tienda']):
        l += [f'        set DevTienda_X[{k}]={f1(x)}', f'        set DevTienda_Y[{k}]={f1(y)}', f'        set DevTienda_F[{k}]={f1(f)}']
    for z, (x, y) in enumerate(d['municion']):
        l += [f'        set Recarga_X[{z}]={f1(x)}', f'        set Recarga_Y[{z}]={f1(y)}']
    l += [f'        set Esc_TiendaN[3]={len(d["tienda"])}', f'        set Esc_RecN[3]={len(d["municion"])}']
    return '\n'.join(l) + '\n'


cambia('''// v24c: los del escenario elegido.
function DevTienda_Datos takes nothing returns nothing
    if Esc_Elegido == 0 then
        call DevTienda_Datos0()
    elseif Esc_Elegido == 1 then
        call DevTienda_Datos1()
    else
        call DevTienda_Datos2()
    endif
endfunction
''', '''// v25s: Village Protectors, los del tramo activo (vp_tramos_v25s.py: 'nPtA' con el facing del 'hpea' más cercano y
// 'nPtB' de cada tramo).
function DevTienda_Datos3 takes nothing returns nothing
    if Tramo == 0 then
''' + rama_tienda(TR[0]) + '''    elseif Tramo == 1 then
''' + rama_tienda(TR[1]) + '''    else
''' + rama_tienda(TR[2]) + '''    endif
endfunction

// v24c: los del escenario elegido.
function DevTienda_Datos takes nothing returns nothing
    if Esc_Elegido == 0 then
        call DevTienda_Datos0()
    elseif Esc_Elegido == 1 then
        call DevTienda_Datos1()
    elseif Esc_Elegido == 2 then
        call DevTienda_Datos2()
    else
        call DevTienda_Datos3()
    endif
endfunction
''')


def rama_marcas(d):
    l = []
    for i, (x, y) in enumerate(d['oleada']):
        l += [f'            set DevWave_MarcaX[{i}] = {f1(x)}', f'            set DevWave_MarcaY[{i}] = {f1(y)}']
    l += [f'            set DevWave_Marcas = {len(d["oleada"])}']
    return '\n'.join(l) + '\n'


cambia('''    // v24c: los del escenario elegido (main con Gold Port; Title_Partida otra vez con el elegido).
    function DevWave_Marcadores takes nothing returns nothing
        if Esc_Elegido == 0 then
            call DevWave_Marcadores0()
        elseif Esc_Elegido == 1 then
            call DevWave_Marcadores1()
        else
            call DevWave_Marcadores2()
        endif
    endfunction
''', '''    // v25s: Village Protectors, los 'nPto' del tramo activo.
    function DevWave_Marcadores3 takes nothing returns nothing
        if Tramo == 0 then
''' + rama_marcas(TR[0]) + '''        elseif Tramo == 1 then
''' + rama_marcas(TR[1]) + '''        else
''' + rama_marcas(TR[2]) + '''        endif
    endfunction
    // v24c: los del escenario elegido (main con Gold Port; Title_Partida otra vez con el elegido).
    function DevWave_Marcadores takes nothing returns nothing
        if Esc_Elegido == 0 then
            call DevWave_Marcadores0()
        elseif Esc_Elegido == 1 then
            call DevWave_Marcadores1()
        elseif Esc_Elegido == 2 then
            call DevWave_Marcadores2()
        else
            call DevWave_Marcadores3()
        endif
    endfunction
''')

# --- Cambio de tramo con la bolsa del jefe ---
cambia('''            // v24v: no el jefe sino la fase siguiente (su jefe a la mitad).
            set Jefe_Espera = false
            set Jefe_Bolsa = null
            // v25m: cofre cogido: Refuerzo de mejoras.
            if cogida then
                call ExecuteFunc("Ref_Empezar")
            endif
            call Fase_Siguiente()
        endif
''', '''            set Jefe_Bolsa = null
            // v25s: en Village Protectors, la que lleva a la tanda 4 (tramo 0) o a la 7 (tramo 1) espera a que no
            // quede nadie y cambia de tramo (Tramo_Esperar); allí empiezan la tanda y el Refuerzo. Jefe_Espera sigue.
            if Esc_Elegido == 3 and Jefe_Pend > 0 and ( ( Tramo == 0 and JefePres_Ronda >= 4 ) or ( Tramo == 1 and JefePres_Ronda >= 7 ) ) then
                set Tramo_Cogida = cogida
                call ExecuteFunc("Tramo_Esperar")
            else
                // v24v: no el jefe sino la fase siguiente (su jefe a la mitad).
                set Jefe_Espera = false
                // v25m: cofre cogido: Refuerzo de mejoras.
                if cogida then
                    call ExecuteFunc("Ref_Empezar")
                endif
                call Fase_Siguiente()
            endif
        endif
''')

a = src.index(U('function Pres_Black takes integer a0, integer a1, real dur returns nothing\n'))
a = src.index('endfunction\n', a) + len('endfunction\n')
src = src[:a] + U('''
// v25s: Village Protectors, fin del cambio de tramo (fundido de entrada; tanda siguiente y Refuerzo).
function Tramo_Entrar takes nothing returns nothing
    local integer p = 0
    local string s = "|cffffcc00Zona este de la aldea.|r"
    call DestroyTimer(GetExpiredTimer())
    call Pres_Black(255, 0, 0.35)
    if Tramo == 2 then
        set s = "|cffffcc00Centro de la aldea: protege el Pozo del Sol.|r"
    endif
    loop
        exitwhen p > 11
        if Game_On[p] and GetPlayerController(Player(p)) == MAP_CONTROL_USER then
            call DisplayTimedTextToPlayer(Player(p), 0., 0., 6., s)
        endif
        set p = p + 1
    endloop
    set Jefe_Espera = false
    if Tramo_Cogida then
        call ExecuteFunc("Ref_Empezar")
    endif
    call Fase_Siguiente()
endfunction

// En negro: munición, bolsas, tienda y Refuerzo, héroes, cámara, visión y puntos de oleada del tramo siguiente.
function Tramo_Mover takes nothing returns nothing
    local integer p
    local integer z = 0
    local integer s
    local integer t
    call DestroyTimer(GetExpiredTimer())
    loop
        exitwhen z >= Esc_RecN[3]
        set Recarga_On[z] = false
        set p = 0
        loop
            exitwhen p > 11
            call Recarga_Pintar(p, z)
            set p = p + 1
        endloop
        set z = z + 1
    endloop
    loop
        exitwhen Bolsa_N <= 0
        call Bolsa_Quitar(0)
    endloop
    if Ref_On then
        call Ref_Cortar()
    endif
    set DevTienda_Pendiente = false
    set Tramo = IMinBJ(2, Tramo + 1)
    set t = Tramo
    call DevWave_Marcadores()
    call DevTienda_Datos()
    set DevTienda_Punto = -1
    call DevTienda_Mudar()
    set p = 0
    loop
        exitwhen p > 11
        if Camera_DummyUnit[p] != null then
            call SetUnitX(Camera_DummyUnit[p], Tramo_CX[t])
            call SetUnitY(Camera_DummyUnit[p], Tramo_CY[t])
        endif
        if Game_On[p] and p < 8 then
            set Vidas_X[p] = Tramo_SX[t * 8 + p]
            set Vidas_Y[p] = Tramo_SY[t * 8 + p]
            if GetUnitTypeId(Game_Hero[p]) != 0 then
                call SetUnitPosition(Game_Hero[p], Vidas_X[p], Vidas_Y[p])
                set s__GroundMotion_hasGoal[s__RapidPair_motion[Game_Pair[p]]] = false
            endif
            call FogModifierStart(CreateFogModifierRect(Player(p), FOG_OF_WAR_VISIBLE, Rect(Tramo_Vis[t * 4], Tramo_Vis[t * 4 + 1], Tramo_Vis[t * 4 + 2], Tramo_Vis[t * 4 + 3]), true, true))
        endif
        set p = p + 1
    endloop
    set s = GetPlayerId(GetLocalPlayer())
    if s > 7 then
        set s = 0
    endif
    call SetCameraPosition(Tramo_SX[t * 8 + s], Tramo_SY[t * 8 + s])
    // Puntos de oleada del tramo nuevo, lejos de los héroes ya movidos.
    if Ronda_Wave != 0 and s__Wave_isOperational(Ronda_Wave) then
        set s__Wave_pointCount[Ronda_Wave] = 0
        call DevWave_Puntos(Ronda_Wave)
    endif
    call Recarga_Ronda()
    call TimerStart(CreateTimer(), 0.3, false, function Tramo_Entrar)
endfunction

// Cada 0,5 s: sin unidades de la oleada en el mapa ni por salir durante 1 s (o 12 s sin ninguna en el mapa).
function Tramo_Tic takes nothing returns nothing
    local integer w = Ronda_Wave
    if w == 0 or not s__Wave_isOperational(w) then
        return
    endif
    if s__Wave_activeOnMap[w] > 0 then
        set Tramo_Quietos = 0
        return
    endif
    set Tramo_Quietos = Tramo_Quietos + 1
    if ( Tramo_Quietos >= 2 and s__Wave_remainingUnits[w] <= 0 ) or Tramo_Quietos >= 24 then
        call PauseTimer(Tramo_Reloj)
        call Pres_Black(0, 255, 0.35)
        call TimerStart(CreateTimer(), 0.45, false, function Tramo_Mover)
    endif
endfunction

// Desde Bolsa_Tick (por nombre): aviso y espera.
function Tramo_Esperar takes nothing returns nothing
    local integer p = 0
    set Tramo_Quietos = 0
    if Tramo_Reloj == null then
        set Tramo_Reloj = CreateTimer()
    endif
    call TimerStart(Tramo_Reloj, 0.5, true, function Tramo_Tic)
    loop
        exitwhen p > 11
        if Game_On[p] and GetPlayerController(Player(p)) == MAP_CONTROL_USER then
            call DisplayTimedTextToPlayer(Player(p), 0., 0., 8., "|cffffcc00Elimina a todos los enemigos para cruzar a la zona siguiente.|r")
        endif
        set p = p + 1
    endloop
endfunction
''') + src[a:]

# --- Escenario siguiente: hasta VP ---
cambia('''    set Esc_Elegido = IMinBJ(2, Esc_Elegido + 1)
    set e = Esc_Elegido
    set Esc_Final = e >= 2
    set Raza = Raza_DeEsc(e)
''', '''    set Esc_Elegido = IMinBJ(3, Esc_Elegido + 1)
    set e = Esc_Elegido
    set Esc_Final = e >= 3
    set Raza = Raza_DeEsc(e)
    // v25s: VP empieza en su tramo 0, con el Pozo del Sol.
    set Tramo = 0
    if e == 3 then
        call Pozo_Crear()
    endif
''')
cambia('''    // v24c: puntos de oleada, tienda, munición, límites e inicio del escenario elegido.
    call DevWave_Marcadores()
    call ExecuteFunc("Shop_Construir")
''', '''    // v24c: puntos de oleada, tienda, munición, límites e inicio del escenario elegido.
    // v25s: VP en su tramo 0, con el Pozo del Sol.
    set Tramo = 0
    if e == 3 then
        call Pozo_Crear()
    endif
    call DevWave_Marcadores()
    call ExecuteFunc("Shop_Construir")
''')
cambia('''        if Ronda_Numero >= Ronda_TOTAL and Esc_Final then
            call TimerStart(CreateTimer(), 2., false, function Ronda_Victoria)
        endif
''', '''        if Ronda_Numero >= Ronda_TOTAL and Esc_Final then
            // v25s: el Pozo del Sol vuelve a su color; la victoria espera 6 s (antes 2) para verlo.
            call Pozo_Dorar()
            call TimerStart(CreateTimer(), 6., false, function Ronda_Victoria)
        endif
''')
# --- Área jugable con VP al sur (w3i: 327 × 423 casillas, márgenes 15/10/15/10) ---
cambia('    set bj_mapInitialPlayableArea = Rect(-13440.0, -7296.0, 28416.0, 24320.0)\n',
       '    set bj_mapInitialPlayableArea = Rect(-13440.0, -29824.0, 28416.0, 24320.0)\n')
assert -29824 < CAM[1] and all(-29824 < d['vision'][1] for d in TR)

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v25s: VP escenario 3 en 3 tramos;', [(d['nombre'], len(d['oleada']), len(d['tienda']), len(d['municion'])) for d in TR],
      'cámara', CAM)
