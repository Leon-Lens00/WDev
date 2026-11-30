#!/usr/bin/env python3
"""v26g (27/11/2026), sobre v26f: diálogo de la Costa del Caribe y comando -calibrar.

Leon: "agrega un comando de calibrar camara, si esta bien ahora pero por si a futuro pasa algo y la uso como notificarte
tambien" y "agregale el dialogo o creale".
- Segundo juego de diálogo: el de dialogo_v26g (base 0-13, campo 14-27, epílogo 28-41 como v26b; Caribe 42-55).
  Dlg_Abrir abre 42-55 en el escenario 6 (v26f lo cerraba enseguida); voces de las páginas 112-125.
- "-calibrar": vuelve a medir la altura de la cámara de ese jugador como al empezar la partida
  (s__Camera_calibrateHeightForPlayer 0,10 s después) y le muestra la altura antes y después. No con la tienda abierta
  ni durante la técnica de Ivan (otra cámara). En la -prueba deja una línea en el registro (prueba_v26g.py).
Sólo cambia el j.
Uso: v26g.py ENTRADA_V26F.j SALIDA.j DIALOGUEDATA_V26B.j DIALOGUEDATA_V26G.j DIALOGUEDATA_V25X.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src
src = src.replace('\r\n', '\n')
genB = Path(sys.argv[3]).read_text('utf-8')
genG = Path(sys.argv[4]).read_text('utf-8')
genA = Path(sys.argv[5]).read_text('utf-8')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


# ---------- 1. Segundo juego de diálogo (como v26b.py) ----------
a0 = genA.index('globals\n')
gA = genA[a0:genA.index('endglobals\n', a0)].replace(' constant integer DIALOGUE_COUNT = 70\n', '')
cabA = genA[genA.index('function DialogueText takes'):genA.index('private function Load0 takes')]
comunes = set(cuerpo for _, cuerpo in re.findall(
    r'^private function (Load\d+) takes nothing returns nothing\n(.*?)^endfunction\n', genA, re.M | re.S))


def textos(gen, n):
    a = gen.index('globals\n')
    assert gen[a:gen.index('endglobals\n', a)].replace(f' constant integer DIALOGUE_COUNT = {n}\n', '') == gA
    assert gen[gen.index('function DialogueText takes'):gen.index('private function Load0 takes')] == cabA
    cargas = re.findall(r'^private function (Load\d+) takes nothing returns nothing\n(.*?)^endfunction\n', gen, re.M | re.S)
    assert [c for c, _ in cargas] == ['Load%d' % i for i in range(len(cargas))]
    texto = [(c, cuerpo) for c, cuerpo in cargas if cuerpo not in comunes]
    assert [c for c, _ in texto] == ['Load%d' % i for i in range(len(texto))] and len(cargas) - len(texto) == 2
    for _, cuerpo in texto:
        for nom in re.findall(r'^ set (\w+?)\[', cuerpo, re.M):
            assert re.fullmatch(r'Dialogue(Body\d+|Pause|X\d+|Y\d+|Start|Speaker|Left|Font|FrameWidth|FrameY|FrameX|'
                                r'FrameScale|NameX|NameY|HintX|HintY|R|G|B|End)', nom), nom
    assert max(int(x) for x in re.findall(r'set DialogueBody0\[(\d+)\]', ''.join(c for _, c in texto))) < 8191
    return texto


def corrige(t):
    """Palabras pegadas, como v26a.py: trozos siguientes del mismo renglón tras uno que acaba en espacio, +0,0104."""
    fin = {int(a): int(b) for a, b in re.findall(r'set DialogueEnd\[(\d+)\] = (\d+)', t)}
    cuerpo = {(int(a), int(b)): c for a, b, c in re.findall(r'set DialogueBody(\d+)\[(\d+)\] = "([^"]*)"', t)}
    ye = {(int(a), int(b)): c for a, b, c in re.findall(r'set DialogueY(\d+)\[(\d+)\] = (-?[\d.]+)', t)}
    mover = {}
    for pg, e in fin.items():
        acum = 0.
        for s in range(1, 12):
            if ye.get((s, pg)) != ye.get((s - 1, pg)):
                acum = 0.
                continue
            a, b = cuerpo.get((s - 1, e), ''), cuerpo.get((s, e), '')
            if a and b and a.endswith(' '):
                acum += 0.0104
            if acum:
                mover[(s, pg)] = acum

    def corre(m):
        s, pg, v = int(m.group(1)), int(m.group(2)), m.group(3)
        if (s, pg) not in mover:
            return m.group(0)
        return f'set DialogueX{s}[{pg}] = {float(v) + mover[(s, pg)]:.6f}'

    return re.sub(r'set DialogueX(\d+)\[(\d+)\] = (-?[\d.]+)', corre, t)


def funciones(texto, ver, que):
    funcs = ''.join(f'function DialogueData2___{c} takes nothing returns nothing\n{cuerpo}endfunction\n' for c, cuerpo in texto)
    funcs = corrige(funcs)
    funcs += f'// {ver}: el segundo juego de diálogo ({que}) sobre los mismos arrays.\n'
    return funcs + 'function DialogueData2___Init takes nothing returns nothing\n' + ''.join(
        f' call ExecuteFunc("DialogueData2___{c}")\n' for c, _ in texto) + 'endfunction\n'


tB, tG = textos(genB, 42), textos(genG, 56)
cambia(funciones(tB, 'v26b', 'base militar, campo de Yetix y epílogo'),
       funciones(tG, 'v26g', 'base militar, campo de Yetix, epílogo y Costa del Caribe'))
assert len(re.findall(r'^function DialogueData2___Load\d+ takes', src, re.M)) == len(tG)

cambia('''    // v26f: la Costa del Caribe aún no tiene diálogo: fuera el panel (ya calibrada la cámara) y READY.
    if Esc_Elegido == 6 and not Dlg_Epi then
        call Dlg_Fin()
        return
    endif
''', '')
cambia('''        if not Dlg_Epi then
            set Dlg_Desde = IMinBJ(1, Esc_Elegido - 4) * 14
        endif
''', '''        if not Dlg_Epi then
            set Dlg_Desde = IMinBJ(1, Esc_Elegido - 4) * 14
            // v26g: la Costa del Caribe, páginas 42-55 del segundo juego.
            if Esc_Elegido == 6 then
                set Dlg_Desde = 42
            endif
        endif
''')
voces = {112: r'Units\\Orc\\Tauren\\TaurenWhat1.wav', 114: r'Units\\Orc\\Tauren\\TaurenPissed2.wav',
         117: r'Units\\Orc\\Cairne\\CairneWhat2.wav', 120: r'Units\\Orc\\Tauren\\TaurenYes1.wav',
         122: r'Units\\Orc\\Tauren\\TaurenWhat3.wav', 125: r'Units\\Orc\\Cairne\\CairneWarcry1.wav'}
cambia('''    elseif pg == 111 then
        return "Units\\\\Orc\\\\Cairne\\\\CairneYes1.wav"
    endif
''', '''    elseif pg == 111 then
        return "Units\\\\Orc\\\\Cairne\\\\CairneYes1.wav"
    // v26g: Costa del Caribe (segundo juego, páginas 42-55).
''' + ''.join(f'    elseif pg == {k} then\n        return "{v}"\n' for k, v in voces.items()) + '    endif\n')

# ---------- 2. -calibrar ----------
cambia('boolean array Camera__HeightCalibrated\n', '''boolean array Camera__HeightCalibrated
// v26g: -calibrar (pedido pendiente y altura local antes de medir).
boolean array Calib_Pide
real array Calib_Antes
''')
cambia('''function ConversationUI___CalibrateCamera takes nothing returns nothing
''', '''// v26g: "-calibrar" mide otra vez la altura de la cámara de quien lo escribe, como al empezar la partida, y le avisa
// con la altura antes y después. La medida (Camera__ControllerHeight) es local, como en calibrateHeightForPlayer.
function Calib_Hecho takes nothing returns nothing
    local integer p = 0
    local string s
    call DestroyTimer(GetExpiredTimer())
    loop
        exitwhen p > 11
        if Calib_Pide[p] then
            set Calib_Pide[p] = false
            if Game_On[p] and Game_Cam[p] != 0 then
                call s__Camera_calibrateHeightForPlayer(Game_Cam[p], Player(p))
                if GetLocalPlayer() == Player(p) then
                    set s = "|cff96cdffCámara calibrada|r (altura " + R2SW(Calib_Antes[p], 1, 1) + " -> " + R2SW(Camera__ControllerHeight[p], 1, 1) + "). Si vuelve a fallar, avisa con esta línea."
                    call DisplayTimedTextToPlayer(Player(p), 0., 0., 10., s)
                endif
                // v26g: registro de -calibrar (sólo en la -prueba).
            endif
        endif
        set p = p + 1
    endloop
    call ConversationUI___FollowCamera()
    set s = null
endfunction

function Calib_Comando takes nothing returns nothing
    local player j = GetTriggerPlayer()
    local integer p = GetPlayerId(j)
    if not Game_On[p] or Game_Cam[p] == 0 then
        call DisplayTimedTextToPlayer(j, 0., 0., 6., "-calibrar sólo funciona dentro de la partida.")
    elseif Shop_Open[p] or Ivan_Cine[p] then
        call DisplayTimedTextToPlayer(j, 0., 0., 6., "Cierra la tienda o espera a que acabe la técnica y vuelve a escribir -calibrar.")
    elseif not Calib_Pide[p] then
        if GetLocalPlayer() == j then
            set Calib_Antes[p] = Camera__ControllerHeight[p]
        endif
        set Calib_Pide[p] = true
        call TimerStart(CreateTimer(), 0.10, false, function Calib_Hecho)
    endif
    set j = null
endfunction

function ConversationUI___CalibrateCamera takes nothing returns nothing
''')
cambia('''    call TriggerAddAction(t, function Lig_Comando)
    set t = null
endfunction
''', '''    call TriggerAddAction(t, function Lig_Comando)
    // v26g: -calibrar.
    set t = CreateTrigger()
    set i = 0
    loop
        exitwhen i > 11
        call TriggerRegisterPlayerChatEvent(t, Player(i), "-calibrar", true)
        set i = i + 1
    endloop
    call TriggerAddAction(t, function Calib_Comando)
    set t = null
endfunction
''')
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v26g: diálogo 2 con', len(tG), 'cargas (Caribe 42-55) y -calibrar')
