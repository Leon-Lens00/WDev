#!/usr/bin/env python3
"""v24b (25/11/2026): fases B y C de docs/planes/devmission-intro-v24.md, logo centrado y sin Start ni Modos.

Leon: "hace falta ajustar el centro, que no salgan el start y seleccion de modo (eso no significa removerlos, si no
saltarlo y que se queden ahi desactivados aun) en los modelos como decia sera agregar los iconos ahi y adicional que en
los personajes nuevos hace falta colocar su portrait, segun como decia el plan".

- Intro nueva: el logo con fundidos sube al centro de la pantalla (py 540 -> 443).
- Tras la intro (la nueva o la original) Title_Directo: el título se arma igual que en Title_Begin pero oculto y sin
  el panel de entrada (brazo, logo, Start y gemas); los humanos quedan inscritos, se elige el modo único (2) y se abre
  la selección de héroe. Start, gemas, Modos, Entry y Panel siguen en el código sin usarse.
- Retratos de D.O.N (celdas 2-8): unidades 'dpg2'...'dpw8' (objetos_v24b.py, copias de 'dta0' con
  Retrato*.mdx de retrato_fijo_v24b.cjs), colocadas y escaladas como 'dta0'/'dca0', sólo visuales (GetLocalPlayer).
- Iconos de las técnicas del personaje elegido debajo del retrato (py 528, 38 px, paso 42) en orden Q W E R, luego
  X T S A y las pasivas. 16 trackables de medio hueco (HeroHitHab.mdx, 21 x 38 px, tipos 150-165) por jugador; el
  clic elige el icono más cercano y muestra en el cuadro de abajo el nombre con su tecla y la descripción del tooltip
  del puente (atp1/aub1 del w3a), en renglones de un texttag cada uno. Iconos, texto y clic: sólo visuales para quien
  hace clic.
Uso: v24b.py ENTRADA.j WAR3MAP.W3A SALIDA.j [original]
"""
import re
import struct
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
w3a = Path(sys.argv[2]).read_bytes()
original = len(sys.argv) > 4 and sys.argv[4] == 'original'
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')
ANCHO = 40
RENGLONES = 7
PISTA = '|cff9a9a9aHaz clic en una habilidad|r'
RETRATOS = {2: 'dpg2', 3: 'dpf3', 4: 'dpt4', 5: 'dpn5', 6: 'dpk6', 7: 'dpv7', 8: 'dpw8'}
ORDEN = {'Q': 0, 'W': 1, 'E': 2, 'R': 3, 'X': 4, 'T': 5, 'S': 6, 'A': 7}


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:120])
    src = src.replace(viejo, nuevo)


# --- Tooltips de los puentes (w3a: objetos con niveles; campo = id, tipo, nivel, dato, valor, fin).
def lee_w3a(b):
    i, out = 4, {}
    for _ in range(2):
        n = struct.unpack_from('<I', b, i)[0]; i += 4
        for _ in range(n):
            new = b[i + 4:i + 8].decode('latin-1'); i += 8
            m = struct.unpack_from('<I', b, i)[0]; i += 4
            campos = {}
            for _ in range(m):
                mid = b[i:i + 4].decode('latin-1')
                ty, lv = struct.unpack_from('<II', b, i + 4); i += 16
                if ty == 3:
                    j = b.index(b'\0', i); v = b[i:j].decode('utf-8'); i = j + 1
                else:
                    v = b[i:i + 4]; i += 4
                i += 4
                if mid not in campos or lv < campos[mid][0]:
                    campos[mid] = (lv, v)
            out[new] = {k: v for k, (lv, v) in campos.items()}
    assert i == len(b), (i, len(b))
    return out


abil = lee_w3a(w3a)
sin_color = lambda s: re.sub(r'\|c[0-9a-fA-F]{8}|\|r', '', s)


def parte(t):
    out, r = [], ''
    for p in t.split():
        if r and len(r) + 1 + len(p) > ANCHO:
            out.append(r)
            r = p
        else:
            r = f'{r} {p}' if r else p
    if r:
        out.append(r)
    return out


def texto(des):
    gris = re.search(r'\|cff808080(.*?)(\|r|$)', des)
    cuerpo = des[:gris.start()] if gris else des
    coste = ''
    if gris:
        coste = re.sub(r'^Battle Stadium D\.O\.N [0-9.]+[a-z]?\.\s*', '', gris.group(1)).strip()
    lin = []
    for par in sin_color(cuerpo).split('|n'):
        lin += parte(par)
    if len(lin) > RENGLONES:
        lin = lin[:RENGLONES]
        lin[-1] = lin[-1][:ANCHO - 1].rstrip() + '…'
    lin += [''] * (RENGLONES - len(lin))
    if coste:
        c = parte(coste)
        coste = c[0] + ('…' if len(c) > 1 else '')
        lin.append('|cff808080' + coste + '|r')
    else:
        lin.append('')
    return lin


j = lambda pat: {int(a): b for a, b in re.findall(pat, src)}
tex = j(r"set Cua_Tex\[(\d+)\] = '(\w{4})'")
tecla = j(r'set Tec_Tecla\[(\d+)\] = "([^"]*)"')
puente = j(r"set Tec_Puente\[(\d+)\] = '(\w{4})'")
celdas = {}
for c, a, n in re.findall(r"call Pj_Fijar\('\w{4}', (\d+), [^\n]*?, (\d+), (\d+)\)\n", src):
    celdas.setdefault(int(c), (int(a), int(n)))
    assert celdas[int(c)] == (int(a), int(n)), c
assert sorted(celdas) == list(range(9)), celdas
datos, orden, n_celda = {}, {}, {}
for c, (a, n) in sorted(celdas.items()):
    xs = list(range(a, a + n))
    assert n <= 8 and all(x in tex and x in tecla for x in xs), (c, xs)
    xs.sort(key=lambda x: (ORDEN.get(tecla[x], 9 if tecla[x] == '' else 8), x))
    orden[c], n_celda[c] = xs, n
    for i, x in enumerate(xs):
        if x in puente and puente[x] in abil:
            f = abil[puente[x]]
            nom, des = f['atp1'], f['aub1']
        else:
            assert x == 104, x  # Afterimage de Vegito: pasiva sin puente
            nom, des = 'Afterimage (pasiva)', 'Pasiva: al recibir un golpe aparece detrás del atacante y lo golpea. Recarga 4 s.'
        lin = texto(des)
        for s in [nom] + lin:
            assert '"' not in s and '\\' not in s and len(U(s)) < 900, (x, s)
        datos[x] = (1487 + (i - (n - 1) / 2) * 42, nom, lin)
assert len(datos) == 54 and min(datos) == 40 and max(datos) == 104, len(datos)

asigna = []
for c in range(9):
    asigna.append(f'    set Hab_N[{c}] = {n_celda[c]}')
    asigna += [f'    set Hab_Orden[{c * 8 + i}] = {x}' for i, x in enumerate(orden[c])]
for x, (px, nom, lin) in sorted(datos.items()):
    asigna.append(f'    set Hab_Nom[{x}] = "{nom}"')
    asigna += [f'    set Hab_L[{x * 8 + l}] = "{s}"' for l, s in enumerate(lin) if s]
iconos = [f"    set Hab_Ico[{x}] = Title_Pic('uidb', {px:.1f}, 528, 38, 38, 402, '{tex[x]}')\n    call SetUnitScale(Hab_Ico[{x}], 0, 0, 0)"
          for x, (px, nom, lin) in sorted(datos.items())]
retratos = '\n'.join(f"    call Ret_Crear({k}, '{r}')" for k, r in RETRATOS.items())

cambia('unit Hero_Cairne= null\n', '''unit Hero_Cairne= null
// v24b: retratos de D.O.N (celdas 2-8) y técnicas bajo el retrato: iconos, orden por celda, texto y 9 texttags.
unit array Hero_Ret
unit array Hab_Ico
integer array Hab_N
integer array Hab_Orden
string array Hab_Nom
string array Hab_L
texttag array Hab_Tag
''')

cambia('function Hero_ShowPortrait takes integer p returns nothing\n', '''// v24b: retratos de D.O.N, como 'dta0'/'dca0' (Hero_Build). Sólo escala: llamar donde sea sólo visual.
function Ret_Crear takes integer k, integer id returns nothing
    local unit u = CreateUnit(CAMERA_DUMMY_PLAYER, id, Title_WX(394, 405), Title_WY(1487, 405), 0)
    call UnitAddAbility(u, s__Interface_DESTROYER_FORM_ID)
    call UnitRemoveAbility(u, s__Interface_DESTROYER_FORM_ID)
    call SetUnitFlyHeight(u, Title_D() + Title_Eye - 405, 0)
    call SetUnitAnimationByIndex(u, 0)
    call SetUnitScale(u, 0, 0, 0)
    set Hero_Ret[k] = u
    set u = null
endfunction
function Ret_Pon takes integer k, real s returns nothing
    local integer i = 2
    loop
        exitwhen i > 8
        if i == k then
            call SetUnitScale(Hero_Ret[i], s, s, s)
        else
            call SetUnitScale(Hero_Ret[i], 0, 0, 0)
        endif
        set i = i + 1
    endloop
endfunction
function Ret_Mover takes real px, real py returns nothing
    local integer i = 2
    loop
        exitwhen i > 8
        call SetUnitX(Hero_Ret[i], Title_WX(py, 405))
        call SetUnitY(Hero_Ret[i], Title_WY(px, 405))
        set i = i + 1
    endloop
endfunction

// v24b: textos de las técnicas (tooltips de los puentes del w3a; generado por scripts/v24b.py).
function Hab_Datos takes nothing returns nothing
''' + '\n'.join(asigna) + '''
endfunction

// v24b: iconos (uno por técnica, ya en su hueco), 9 texttags (nombre + 8 renglones), todo oculto.
function Hab_Build takes nothing returns nothing
    local integer l = 0
    call Hab_Datos()
''' + '\n'.join(iconos) + '''
    loop
        exitwhen l > 8
        set Hab_Tag[l] = CreateTextTag()
        call SetTextTagPermanent(Hab_Tag[l], true)
        call SetTextTagText(Hab_Tag[l], "", 0.0145)
        call SetTextTagVisibility(Hab_Tag[l], false)
        if l == 0 then
            call Tx_At(Hab_Tag[l], 1330, 562, 0.017, 0)
        else
            call Tx_At(Hab_Tag[l], 1330, 584 + 17 * (l - 1), 0.0145, 0)
        endif
        set l = l + 1
    endloop
endfunction

// Sólo visual: el nombre (con su tecla) y la descripción de la técnica x.
function Hab_Texto takes integer x returns nothing
    local integer l = 0
    local string s
    call SetTextTagText(Hab_Tag[0], Hab_Nom[x], 0.017)
    call SetTextTagVisibility(Hab_Tag[0], true)
    loop
        exitwhen l > 7
        set s = Hab_L[x * 8 + l]
        call SetTextTagText(Hab_Tag[l + 1], s, 0.0145)
        call SetTextTagVisibility(Hab_Tag[l + 1], s != "" and s != null)
        set l = l + 1
    endloop
endfunction

// Sólo visual: los iconos de la celda c (c < 0: nada) y la pista en el cuadro.
function Hab_Mostrar takes integer c returns nothing
    local integer i = 40
    local real s
    loop
        exitwhen i > 104
        call SetUnitScale(Hab_Ico[i], 0, 0, 0)
        set i = i + 1
    endloop
    set i = 1
    loop
        exitwhen i > 8
        call SetTextTagVisibility(Hab_Tag[i], false)
        set i = i + 1
    endloop
    if c < 0 or c > 8 then
        call SetTextTagVisibility(Hab_Tag[0], false)
        return
    endif
    set i = 0
    loop
        exitwhen i >= Hab_N[c]
        set s = LoadReal(Title_HT, GetHandleId(Hab_Ico[Hab_Orden[c * 8 + i]]), 1)
        call SetUnitScale(Hab_Ico[Hab_Orden[c * 8 + i]], s, s, s)
        set i = i + 1
    endloop
    call SetTextTagText(Hab_Tag[0], "''' + PISTA + '''", 0.0145)
    call SetTextTagVisibility(Hab_Tag[0], true)
endfunction

// Clic en el medio hueco h (0-15, paso 21 px desde 1487 - 7,5 x 21): el icono más cercano de la celda elegida.
function Hab_Clic takes integer p, integer h returns nothing
    local integer c
    local real f
    local integer i
    if p > 11 then
        return
    endif
    set c = Hero_Choice[p]
    if c < 0 or c > 8 then
        return
    endif
    set f = (h - 7.5) * 0.5 + (Hab_N[c] - 1) * 0.5
    if f < -0.5 then
        return
    endif
    set i = R2I(f + 0.5)
    if i >= Hab_N[c] then
        return
    endif
    call UI_Click(p)
    if GetLocalPlayer() == Player(p) then
        call Hab_Texto(Hab_Orden[c * 8 + i])
    endif
endfunction

function Hero_ShowPortrait takes integer p returns nothing
''')
cambia('''        call SetUnitScale(Hero_Portrait, t, t, t)
        call SetUnitScale(Hero_Cairne, c, c, c)
    endif
endfunction
''', '''        call SetUnitScale(Hero_Portrait, t, t, t)
        call SetUnitScale(Hero_Cairne, c, c, c)
        call Ret_Pon(Hero_Choice[p], Hero_PortraitScale)
        call Hab_Mostrar(Hero_Choice[p])
    endif
endfunction
''')
cambia('''    call SetUnitScale(Hero_Portrait, t, t, t)
    call SetUnitScale(Hero_Cairne, c, c, c)
endfunction
''', '''    call SetUnitScale(Hero_Portrait, t, t, t)
    call SetUnitScale(Hero_Cairne, c, c, c)
    if p < 12 then
        call Ret_Pon(Hero_Choice[p], Strat_PortS * f)
    endif
endfunction
''')
# Donde se ocultan los retratos (fin de Hero_Build, salida de la selección, estrategia x2, ruleta).
cambia('    call SetUnitScale(Hero_Cairne, 0, 0, 0)\n',
       '    call SetUnitScale(Hero_Cairne, 0, 0, 0)\n    call Ret_Pon(-1, 0)\n    call Hab_Mostrar(-1)\n', 5)
cambia('''    call SetUnitAnimationByIndex(Hero_Cairne, 0)
    call SetUnitScale(Hero_Portrait, 0, 0, 0)
''', f'''    call SetUnitAnimationByIndex(Hero_Cairne, 0)
{retratos}
    call Hab_Build()
    call SetUnitScale(Hero_Portrait, 0, 0, 0)
''')
cambia('''    call SetUnitX(Hero_Cairne, Title_WX(311, 405))
    call SetUnitY(Hero_Cairne, Title_WY(968, 405))
''', '''    call SetUnitX(Hero_Cairne, Title_WX(311, 405))
    call SetUnitY(Hero_Cairne, Title_WY(968, 405))
    call Ret_Mover(968, 311)
''')
cambia('''    call SetUnitX(Hero_Cairne, Title_WX(394, 405))
    call SetUnitY(Hero_Cairne, Title_WY(1487, 405))
''', '''    call SetUnitX(Hero_Cairne, Title_WX(394, 405))
    call SetUnitY(Hero_Cairne, Title_WY(1487, 405))
    call Ret_Mover(1487, 394)
''')
cambia('''            call Title_Track(p, "war3mapImported\\\\HeroHitLock.mdx", Title_WX(772, depth), Title_WY(1489, depth), 140)
''', '''            call Title_Track(p, "war3mapImported\\\\HeroHitLock.mdx", Title_WX(772, depth), Title_WY(1489, depth), 140)
            // v24b: medios huecos de los iconos de técnicas.
            set k = 0
            loop
                exitwhen k > 15
                call Title_Track(p, "war3mapImported\\\\HeroHitHab.mdx", Title_WX(528, depth), Title_WY(1487 + (k - 7.5) * 21, depth), 150 + k)
                set k = k + 1
            endloop
''')
cambia('''    local integer k = kind - 100
    if not Hero_Ready or p > 7 or not Title_Registered[p] or Hero_Locked[p] then
''', '''    local integer k = kind - 100
    // v24b: iconos de técnicas (sólo muestran texto; también tras fijar el héroe).
    if kind >= 150 and kind <= 165 then
        call Hab_Clic(p, kind - 150)
        return
    endif
    if not Hero_Ready or p > 7 or not Title_Registered[p] or Hero_Locked[p] then
''')

# --- Logo al centro y salto de Start y Modos.
cambia("    set Intro_Logo = Title_Pic('uidb', 960, 540, 568, 289, 400, 'DT0C')\n",
       "    // v24b: al centro de la pantalla (antes py 540).\n    set Intro_Logo = Title_Pic('uidb', 960, 443, 568, 289, 400, 'DT0C')\n")
cambia('''    call TimerStart(CreateTimer(), 0.02, true, function Hero_ArmTick)
    call Mode_Out()
''', '''    call TimerStart(CreateTimer(), 0.02, true, function Hero_ArmTick)
    // v24b: sin pantalla de modos (Title_Directo) no hay piezas que sacar.
    if Mode_Built then
        call Mode_Out()
    endif
''')
cambia('function Intro_End takes nothing returns nothing\n', '''// v24b: tras la intro, el título armado y oculto (como Title_Begin sin Panel_Begin: ni brazo, ni logo, ni Start, ni
// gemas) y directo a la selección de héroe con los humanos inscritos y el modo único (2). Start, Modos, Entry y Panel
// siguen en el código sin usarse.
function Title_Directo takes nothing returns nothing
    local integer p = 0
    call DestroyTimer(GetExpiredTimer())
    call SetCameraBoundsToRect(bj_mapInitialCameraBounds)
    call Title_Camera()
    call Title_Background()
    set Title_Logo = Title_Pic('uidb', 960, 419, 568, 289, 400, 'DT0C')
    call Title_Show(Title_Logo, false)
    set Title_Start = Title_Pic('uidb', 960, 622.3, 218.6, 80.1, 400, 'DT01')
    call Title_Show(Title_Start, false)
    set Title_StartHover = Title_Pic('uidb', 960, 622.3, 218.6, 80.1, 399.5, 'DT02')
    call Title_Show(Title_StartHover, false)
    loop
        exitwhen p > 7
        set Title_Gem[p] = Title_Pic('uidb', 960 + (p - 3.5) * 87.2, 774.9, 73.6, 99.6, 400, 'DT03')
        call Title_Show(Title_Gem[p], false)
        set p = p + 1
    endloop
    call Title_Tracks()
    set Title_Clock = CreateTextTag()
    call SetTextTagPermanent(Title_Clock, true)
    call SetTextTagVisibility(Title_Clock, false)
    set Entry_Timer = CreateTimer()
    if Panel_Arm != null then
        call RemoveUnit(Panel_Arm)
        set Panel_Arm = null
    endif
    set Title_Active = false
    set p = 0
    loop
        exitwhen p > 11
        if GetPlayerController(Player(p)) == MAP_CONTROL_USER and GetPlayerSlotState(Player(p)) == PLAYER_SLOT_STATE_PLAYING and not Title_Registered[p] then
            set Title_Registered[p] = true
            set Title_Count = Title_Count + 1
        endif
        if Title_Registered[p] then
            set Mode_Choice[p] = 2
        endif
        set p = p + 1
    endloop
    call ExecuteFunc("Bot_Inscribir")
    call TimerStart(Title_Timer, 0.05, true, function Title_Tick)
    call TimerStart(CreateTimer(), 0.15, false, function Title_Reveal)
    call Hero_Begin()
endfunction

function Intro_End takes nothing returns nothing
''')
cambia('    call TimerStart(GetExpiredTimer(), 0., false, function Title_Begin)\n',
       '    call TimerStart(GetExpiredTimer(), 0., false, function Title_Directo)\n')
cambia('        call TimerStart(GetExpiredTimer(), 0.4, false, function Title_Begin)\n',
       '        call TimerStart(GetExpiredTimer(), 0.4, false, function Title_Directo)\n')
if original:
    cambia('boolean Intro_Original= false\n', 'boolean Intro_Original= true\n')
else:
    assert U('boolean Intro_Original= false\n') in src

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[3]).write_bytes(src.encode('latin-1'))
print('v24b', 'intro-original' if original else 'normal', '; técnicas', len(datos), '; renglones',
      sum(1 for d in datos.values() for s in d[2] if s))
