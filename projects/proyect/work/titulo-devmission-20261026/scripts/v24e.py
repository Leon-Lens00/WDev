#!/usr/bin/env python3
"""v24e (25/11/2026), sobre v24d: diálogo Cairne-Tauren al llegar al mapa; la oleada 1 espera a que acabe (fase F).

- Guion en dialogo_v24e/v24e.json (14 mensajes); DialogueData.j generado con tools/story.mjs de dialogue-system
  desde una copia en el scratchpad (el original no se toca). El validador de UI Studio sólo admite los modelos
  paladin/tauren, así que el lado izquierdo se generó con 'paladin' y aquí pasa a Cairne ('dca0', ya en el mapa
  desde v12e): reposo secuencia 0 'Portrait - 2' (12 s), habla secuencia 1 'Portrait Talk - 1'. El texto, el
  encuadre y las 14 etiquetas no dependen del modelo.
- DialogueData pasa a JASS plano: globales nuevas, LoadN como DialogueData___LoadN e Init con ExecuteFunc (un hilo
  por bloque, como el .execute() original). Los envoltorios sa___prototype3_DialogueData___Load0..9 quedan vacíos.
- ConversationUI___Start: sin el reloj de 3 s a DevWave_Arrancar; abre el diálogo a 1,5 s. Al cerrarse (Tick,
  Closing llega a 0) Dlg_Fin destruye sus 14 textos y retratos y arranca las oleadas 3 s después, una sola vez.
- Corrige el bucle de textos de Start: empezaba en i = 8 (venía del bucle de jugadores) y sólo creaba 4 de 12.
- Teclas del diálogo (ESC, flecha derecha) para los jugadores 0-7; Shop_Esc no actúa mientras el diálogo está abierto.
Uso: v24e.py ENTRADA.j SALIDA.j
"""
import re
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent / 'dialogo_v24e'
src = Path(sys.argv[1]).read_bytes().decode('latin-1')
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:120])
    src = src.replace(viejo, nuevo)


def entre(texto, a, b):
    i = texto.index(a)
    j = texto.index(b, i)
    return i, j


# --- DialogueData generado -> JASS plano, con Cairne a la izquierda ---
gen = (AQUI / 'DialogueData.j').read_text('utf-8')
proj = (AQUI / 'DialogueProjection.j').read_text('utf-8')


def sub1(t, a, b):
    assert t.count(a) == 1, a
    return t.replace(a, b)


gen = sub1(gen, " constant integer DIALOGUE_LEFT_TYPE = 'dpa0'\n", " constant integer DIALOGUE_LEFT_TYPE = 'dca0'\n")
gen = sub1(gen, ' constant integer DIALOGUE_LEFT_TALK = 3\n', ' constant integer DIALOGUE_LEFT_TALK = 1\n')
gen = sub1(gen, ' constant integer DIALOGUE_LEFT_IDLE_COUNT = 3\n', ' constant integer DIALOGUE_LEFT_IDLE_COUNT = 1\n')
gen = sub1(gen, ''' set DialogueLeftIdle[0] = 0
 set DialogueLeftIdleDuration[0] = 3.333000
 set DialogueLeftIdle[1] = 1
 set DialogueLeftIdleDuration[1] = 10.000000
 set DialogueLeftIdle[2] = 2
 set DialogueLeftIdleDuration[2] = 5.200000
''', ''' set DialogueLeftIdle[0] = 0
 set DialogueLeftIdleDuration[0] = 12.000000
''')
a, b = entre(gen, 'globals\n', 'endglobals\n')
glob = gen[a + len('globals\n'):b]
assert 'private' not in glob
glob = '\n'.join(l.strip() for l in glob.splitlines()) + '\n'
a = gen.index('function DialogueText takes')
b = gen.index('private function Init takes')
funcs = gen[a:b]
cargas = re.findall(r'^private function (Load\d+) takes nothing returns nothing$', funcs, re.M)
assert cargas == ['Load%d' % i for i in range(len(cargas))], cargas
funcs = re.sub(r'^private function (Load\d+) ', r'function DialogueData___\1 ', funcs, flags=re.M)
assert 'private' not in funcs
init = 'function DialogueData___Init takes nothing returns nothing\n' + ''.join(
    ' call ExecuteFunc("DialogueData___%s")\n' % c for c in cargas) + 'endfunction\n'
# Proyección sin cambios: comprobarlo.
pa, pb = entre(proj, 'globals\n', 'endglobals\n')
for l in proj[pa + 8:pb].strip().splitlines():
    nom, val = l.strip().split(' = ')
    assert U(nom + '= ' + val.replace('-', '- ')) in src, l

a = src.index('//globals from DialogueData:\nconstant boolean LIBRARY_DialogueData=true\n')
a = src.index('\n', src.index('\n', a) + 1) + 1
b = src.index('//endglobals from DialogueData\n')
src = src[:a] + U(glob) + src[b:]
a = src.index('function DialogueText takes integer slot,integer cursor returns string\n')
b = src.index('function DialogueData___Init takes nothing returns nothing\n')
b = src.index('endfunction\n', b) + len('endfunction\n')
src = src[:a] + U(funcs + init) + src[b:]
# Envoltorios del .execute() original: ya no se usan (los triggers siguen registrados, sin efecto).
n = 0
while True:
    m = re.search(r'^function (sa___prototype3_DialogueData___Load\d+) takes nothing returns boolean\n(?!    return true\nendfunction)', src, re.M)
    if not m:
        break
    e = src.index('\nendfunction\n', m.end() - 1) + len('\nendfunction\n')
    src = src[:m.end()] + '    return true\nendfunction\n' + src[e:]
    n += 1
assert n == 10, n

# --- Oleadas tras el diálogo ---
cambia('''boolean ConversationUI___Active= false
''', '''boolean ConversationUI___Active= false
// v24e: el diálogo de llegada retiene la oleada 1.
boolean Dlg_Espera= false
''')
cambia('''    call Storm_Oscuro()
    call TimerStart(CreateTimer(), 3., false, function DevWave_Arrancar)
''', '''    call Storm_Oscuro()
    // v24e: la oleada 1 espera al diálogo (Dlg_Abrir / Dlg_Fin).
''')
cambia('''    set ConversationUI___Name=s__UIText_create(- 0.60 , - 0.33 , 1)
    loop
        exitwhen i == DIALOGUE_BODY_TAGS
''', '''    set ConversationUI___Name=s__UIText_create(- 0.60 , - 0.33 , 1)
    // v24e: i venía en 8 del bucle de jugadores; sólo se creaban 4 de los 12 renglones.
    set i=0
    loop
        exitwhen i == DIALOGUE_BODY_TAGS
''')
cambia('''    call TimerStart(CreateTimer(), 0.10, false, function ConversationUI___CalibrateCamera)
    call DestroyTimer(GetExpiredTimer())
endfunction
''', '''    call TimerStart(CreateTimer(), 0.10, false, function ConversationUI___CalibrateCamera)
    set Dlg_Espera=true
    call TimerStart(CreateTimer(), 1.5, false, function Dlg_Abrir)
    call DestroyTimer(GetExpiredTimer())
endfunction
''')
cambia('''function ConversationUI___Start takes nothing returns nothing
''', '''// v24e: diálogo de llegada. Si no llega a abrirse, las oleadas no se quedan esperando.
function Dlg_Fin takes nothing returns nothing
    local integer i= 0
    if not Dlg_Espera then
        return
    endif
    set Dlg_Espera=false
    // Sus 14 textos y piezas sólo sirven para este diálogo: fuera, para no gastar el presupuesto de texttags.
    call s__UIText_destroy(ConversationUI___Name)
    call s__UIText_destroy(ConversationUI___Hint)
    set ConversationUI___Name=0
    set ConversationUI___Hint=0
    loop
        exitwhen i == DIALOGUE_BODY_TAGS
        call s__UIText_destroy(ConversationUI___Body[i])
        set ConversationUI___Body[i]=0
        set i=i + 1
    endloop
    call RemoveUnit(ConversationUI___Frame)
    call RemoveUnit(ConversationUI___LeftPortrait)
    call RemoveUnit(ConversationUI___RightPortrait)
    set ConversationUI___Frame=null
    set ConversationUI___LeftPortrait=null
    set ConversationUI___RightPortrait=null
    call TimerStart(CreateTimer(), 3., false, function DevWave_Arrancar)
endfunction

function Dlg_Abrir takes nothing returns nothing
    call DestroyTimer(GetExpiredTimer())
    call ConversationOpen()
    if not ConversationUI___Active then
        call Dlg_Fin()
    endif
endfunction

function ConversationUI___Start takes nothing returns nothing
''')
cambia('''        if ConversationUI___Closing == 0 then
            call ShowUnit(ConversationUI___Frame, false)
            set ConversationUI___Active=false
        endif
''', '''        if ConversationUI___Closing == 0 then
            call ShowUnit(ConversationUI___Frame, false)
            set ConversationUI___Active=false
            // v24e: fin del diálogo de llegada -> oleadas.
            if Dlg_Espera then
                call ExecuteFunc("Dlg_Fin")
            endif
        endif
''')
cambia('''    call TriggerRegisterPlayerEvent(key, Player(0), EVENT_PLAYER_ARROW_UP_DOWN)
    call TriggerRegisterPlayerEvent(key, Player(0), EVENT_PLAYER_ARROW_RIGHT_DOWN)
    call TriggerRegisterPlayerEvent(key, Player(0), EVENT_PLAYER_END_CINEMATIC)
''', '''    local integer i= 0
    // v24e: cualquier jugador pasa el diálogo de llegada.
    loop
        exitwhen i > 7
        call TriggerRegisterPlayerEvent(key, Player(i), EVENT_PLAYER_ARROW_RIGHT_DOWN)
        call TriggerRegisterPlayerEvent(key, Player(i), EVENT_PLAYER_END_CINEMATIC)
        set i=i + 1
    endloop
''')
cambia('''function Shop_Esc takes nothing returns nothing
    local integer p= GetPlayerId(GetTriggerPlayer())
    local integer z
''', '''function Shop_Esc takes nothing returns nothing
    local integer p= GetPlayerId(GetTriggerPlayer())
    local integer z
    // v24e: con el diálogo abierto, ESC sólo lo pasa.
    if ConversationUI___Active then
        return
    endif
''')
assert src.count('ExecuteFunc("DialogueData___Load') == len(cargas)
assert 'DialogueBody0[' in src and "DIALOGUE_LEFT_TYPE = 'dca0'" in src

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v24e:', len(cargas), 'bloques de diálogo')
