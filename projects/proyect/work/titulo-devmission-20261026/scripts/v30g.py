#!/usr/bin/env python3
"""v30g (03/12/2026), sobre v30f: diálogos de llegada con todos los personajes (dialogo_v30g/guion_v30g.py).

- Los tres juegos de páginas (DialogueData, DialogueData2, DialogueData3) se regeneran con story.mjs desde los guiones
  nuevos y se insertan como en v26m.py (plano, corrige, textos, funciones: el código se toma de v26m.py tal cual).
- Cada página lleva el nombre de quien habla (DialogueSpeaker) y el color de su texto.
- Retratos por página: 9 por lado (Dlg_RetL/Dlg_RetR, creados al montar el panel y quitados en Dlg_Fin); Dlg_Retratos
  cambia el de cada lado al empezar la página (Dlg_PI/Dlg_PD, que rellena Dlg_CelN al cargar cada juego).
- Animación por celda: habla con la secuencia de habla de su retrato (Tauren 4, Cairne/Ivan/Fénix/Invoker 1); los que no
  tienen (Soldado, Lob, Yetix, Shinigami) se quedan quietos en su secuencia 0.
- Voz: la de quien habla en su primera frase de cada conversación y en la última frase (Dlg_VozF por página).
Uso: v30g.py ENTRADA_V30F.j SALIDA.j DIR_DIALOGO_V30G DIALOGUEDATA_V25X.j V26M.py
"""
import json
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v30f:' in src and 'Dlg_Retratos' not in src
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
DLG = Path(sys.argv[3])
gen = {k: (DLG / f'DialogueData-{k}.j').read_text('utf-8') for k in (1, 2, 3)}
meta = json.loads((DLG / 'v30g-paginas.json').read_text('utf-8'))
genA = Path(sys.argv[4]).read_text('utf-8')
U = lambda s: s.encode('utf-8').decode('latin-1')

# plano, corrige, textos y funciones: las mismas de v26m.py (se ejecuta sólo ese trozo de su código).
v26m = Path(sys.argv[5]).read_text('utf-8')
trozo = v26m[v26m.index('def sub1(t, a, b):'):v26m.index('globA, funcsA = plano(genA, 70)')]
trozo += v26m[v26m.index("a0 = genA.index('globals\\n')"):v26m.index('tK, t2, t3 = textos(genK, 56)')]
ns = {'genA': genA, 'U': U, 're': re}
exec(trozo, ns)
plano, corrige, textos, funciones = ns['plano'], ns['corrige'], ns['textos'], ns['funciones']


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


COLOR = [(231, 134, 145), (129, 200, 226), (240, 200, 110), (255, 160, 70), (200, 150, 255), (160, 215, 120),
         (255, 120, 120), (180, 240, 255), (205, 205, 220)]


def personajes(funcs, k):
    """Nombre y color de quien habla en cada página del juego k."""
    m = meta[str(k)]

    def nom(x):
        pg = int(x.group(1))
        return f'set DialogueSpeaker[{pg}] = "{m[pg]["nombre"]}"'

    funcs, n = re.subn(r'set DialogueSpeaker\[(\d+)\] = "(?:TAUREN|CAIRNE)"', nom, funcs)
    assert n == len(m), (n, len(m))
    for i, ch in enumerate('RGB'):
        def col(x):
            pg = int(x.group(1))
            return f'set Dialogue{ch}[{pg}] = {COLOR[m[pg]["celda"]][i]}'
        funcs, n = re.subn(r'set Dialogue' + ch + r'\[(\d+)\] = \d+', col, funcs)
        assert n == len(m), (ch, n)
    return funcs


def celdas(k):
    m = meta[str(k)]
    t = f'// v30g: retratos y voz por página del juego {k} (guion_v30g.py).\nfunction Dlg_Cel{k} takes nothing returns nothing\n'
    for pg, d in enumerate(m):
        voz = d['voz'].replace('\\', '\\\\')
        t += f'    set Dlg_PI[{pg}] = {d["izq"]}\n    set Dlg_PD[{pg}] = {d["der"]}\n    set Dlg_VozF[{pg}] = "{voz}"\n'
    return t + 'endfunction\n'


# ---------- 1. Primer juego ----------
glob1, funcs1 = plano(gen[1], 70)
globA, _ = plano(genA, 70)
assert glob1 == globA
funcs1 = U(personajes(corrige(funcs1.encode('latin-1').decode('utf-8')), 1))
funcs1 = funcs1.replace(' call ExecuteFunc("DialogueData___Load0")\n',
                        ' call ExecuteFunc("Dlg_Cel1")\n call ExecuteFunc("DialogueData___Load0")\n', 1)
a = src.index('function DialogueText takes')
b = src.index('function DialogueData___Init takes nothing returns nothing\n')
b = src.index('endfunction\n', b) + len('endfunction\n')
src = src[:a] + funcs1 + src[b:]


# ---------- 2. Segundo y tercer juego ----------
def bloque(pre, nuevo):
    global src
    a = src.index(f'function {pre}Load0 takes nothing returns nothing\n')
    b = src.index(f'function {pre}Init takes nothing returns nothing\n')
    b = src.index('endfunction\n', b) + len('endfunction\n')
    src = src[:a] + nuevo + src[b:]


t2, t3 = textos(gen[2], 56), textos(gen[3], 42)
dos = personajes(funciones(t2, 'v30g', 'base militar, campo de Yetix, sin uso y Costa del Caribe, con todos'), 2)
tres = personajes(funciones(t3, 'v30g', 'selva, templo y epílogo final, con todos', 'DialogueData3___', 'tercer'), 3)
dos = dos.replace('function DialogueData2___Init takes nothing returns nothing\n',
                  'function DialogueData2___Init takes nothing returns nothing\n call ExecuteFunc("Dlg_Cel2")\n')
tres = tres.replace('function DialogueData3___Init takes nothing returns nothing\n',
                    'function DialogueData3___Init takes nothing returns nothing\n call ExecuteFunc("Dlg_Cel3")\n')
bloque('DialogueData2___', U(dos))
bloque('DialogueData3___', U(tres))
src = src.replace(U('function DialogueData3___Init takes nothing returns nothing\n'),
                  U(celdas(1) + celdas(2) + celdas(3) + 'function DialogueData3___Init takes nothing returns nothing\n'), 1)

# ---------- 3. Globales ----------
cambia('boolean Dlg_Tres= false\n', '''boolean Dlg_Tres= false
// v30g: retratos por página (celda a la izquierda y a la derecha), voz por página y los 9 retratos de cada lado.
integer array Dlg_PI
integer array Dlg_PD
string array Dlg_VozF
unit array Dlg_RetL
unit array Dlg_RetR
integer Dlg_CelI= 1
integer Dlg_CelD= 0
''')

# ---------- 4. Retratos y animaciones por celda ----------
cambia('function ConversationUI___PortraitState takes boolean speaking,boolean visible returns nothing\n', '''// v30g: retrato de cada celda (los de la selección y de la pantalla de listos).
function Dlg_RetId takes integer c returns integer
    if c == 1 then
        return 'dca0'
    elseif c == 2 then
        return 'dpi2'
    elseif c == 3 then
        return 'dpf3'
    elseif c == 4 then
        return 'dpv4'
    elseif c == 5 then
        return 'dps5'
    elseif c == 6 then
        return 'dpl6'
    elseif c == 7 then
        return 'dpy7'
    elseif c == 8 then
        return 'dpk8'
    endif
    return 'dta0'
endfunction

// v30g: secuencia de habla y de reposo de cada retrato; sin habla (5-8) se quedan quietos en la 0.
function Dlg_Talk takes integer c returns integer
    if c == 0 then
        return DIALOGUE_RIGHT_TALK
    elseif c <= 4 then
        return 1
    endif
    return 0
endfunction

function Dlg_Idle takes integer c returns integer
    if c == 0 then
        return DIALOGUE_RIGHT_IDLE
    endif
    return 0
endfunction

function Dlg_RetNuevo takes integer c returns unit
    set bj_lastCreatedUnit = CreateUnit(CAMERA_DUMMY_PLAYER, Dlg_RetId(c), 0, 0, 270)
    call UnitAddAbility(bj_lastCreatedUnit, s__Interface_DESTROYER_FORM_ID)
    call UnitRemoveAbility(bj_lastCreatedUnit, s__Interface_DESTROYER_FORM_ID)
    call SetUnitAnimationByIndex(bj_lastCreatedUnit, Dlg_Idle(c))
    call ShowUnit(bj_lastCreatedUnit, false)
    return bj_lastCreatedUnit
endfunction

// v30g: al empezar cada página, el retrato de cada lado pasa a la celda de esa página.
function Dlg_Retratos takes nothing returns nothing
    local integer l = Dlg_PI[ConversationUI___Page]
    local integer r = Dlg_PD[ConversationUI___Page]
    if l != Dlg_CelI and l >= 0 and l <= 8 and Dlg_RetL[l] != null then
        call ShowUnit(ConversationUI___LeftPortrait, false)
        set ConversationUI___LeftPortrait = Dlg_RetL[l]
        set Dlg_CelI = l
        call ConversationUI___ProjectPortrait(ConversationUI___LeftPortrait , - 49. + DIALOGUE_LEFT_X , 11.051890 + DIALOGUE_LEFT_Y , DIALOGUE_LEFT_SCALE)
        call ShowUnit(ConversationUI___LeftPortrait, ConversationUI___PortraitVisible)
        call SetUnitAnimationByIndex(ConversationUI___LeftPortrait, Dlg_Idle(l))
        set ConversationUI___LeftTalking = false
        set ConversationUI___LeftIdleSlot = 0
        set ConversationUI___LeftIdleUntil = 0
    endif
    if r != Dlg_CelD and r >= 0 and r <= 8 and Dlg_RetR[r] != null then
        call ShowUnit(ConversationUI___RightPortrait, false)
        set ConversationUI___RightPortrait = Dlg_RetR[r]
        set Dlg_CelD = r
        call ConversationUI___ProjectPortrait(ConversationUI___RightPortrait , 49.42 + DIALOGUE_RIGHT_X , 11.051890 + DIALOGUE_RIGHT_Y , DIALOGUE_RIGHT_SCALE)
        call ShowUnit(ConversationUI___RightPortrait, ConversationUI___PortraitVisible)
        call SetUnitAnimationByIndex(ConversationUI___RightPortrait, Dlg_Idle(r))
        set ConversationUI___RightTalking = false
        set ConversationUI___RightIdleSlot = 0
        set ConversationUI___RightIdleUntil = 0
    endif
endfunction

function ConversationUI___PortraitState takes boolean speaking,boolean visible returns nothing
''')
cambia('            set ConversationUI___LeftSequence=DIALOGUE_LEFT_TALK\n',
       '            set ConversationUI___LeftSequence=Dlg_Talk(Dlg_CelI)\n')
cambia('            set ConversationUI___RightSequence=DIALOGUE_RIGHT_TALK\n',
       '            set ConversationUI___RightSequence=Dlg_Talk(Dlg_CelD)\n')
cambia('''        set ConversationUI___LeftSequence=DialogueLeftIdle[ConversationUI___LeftIdleSlot]
        call SetUnitAnimationByIndex(ConversationUI___LeftPortrait, ConversationUI___LeftSequence)
        set ConversationUI___LeftIdleUntil=ConversationUI___PortraitTime + DialogueLeftIdleDuration[ConversationUI___LeftIdleSlot]
''', '''        // v30g: reposo del retrato de la celda (12 s; se repite).
        set ConversationUI___LeftSequence=Dlg_Idle(Dlg_CelI)
        call SetUnitAnimationByIndex(ConversationUI___LeftPortrait, ConversationUI___LeftSequence)
        set ConversationUI___LeftIdleUntil=ConversationUI___PortraitTime + 12.
''')
cambia('''        set ConversationUI___RightSequence=DialogueRightIdle[ConversationUI___RightIdleSlot]
        call SetUnitAnimationByIndex(ConversationUI___RightPortrait, ConversationUI___RightSequence)
        set ConversationUI___RightIdleUntil=ConversationUI___PortraitTime + DialogueRightIdleDuration[ConversationUI___RightIdleSlot]
''', '''        set ConversationUI___RightSequence=Dlg_Idle(Dlg_CelD)
        call SetUnitAnimationByIndex(ConversationUI___RightPortrait, ConversationUI___RightSequence)
        set ConversationUI___RightIdleUntil=ConversationUI___PortraitTime + 12.
''')
cambia('''function ConversationUI___BeginPage takes nothing returns nothing
    local integer i= 0
''', '''function ConversationUI___BeginPage takes nothing returns nothing
    local integer i= 0
    call Dlg_Retratos()
''')
# Voz por página (sin desplazamiento: Dlg_VozF es del juego cargado).
a = src.index('function Dlg_VozArchivo takes integer pg returns string\n')
b = src.index('endfunction\n', a) + len('endfunction\n')
src = src[:a] + U('''// v30g: voz de quien habla en su primera frase de cada conversación y en la última (Dlg_CelN).
function Dlg_VozArchivo takes integer pg returns string
    return Dlg_VozF[pg]
endfunction
''') + src[b:]
# Montar: los 9 retratos de cada lado (los dos de siempre son el 1 a la izquierda y el 0 a la derecha).
cambia('''    call ShowUnit(ConversationUI___LeftPortrait, false)
    call ShowUnit(ConversationUI___RightPortrait, false)
    set ConversationUI___Name=s__UIText_create(- 0.60 , - 0.33 , 1)
''', '''    call ShowUnit(ConversationUI___LeftPortrait, false)
    call ShowUnit(ConversationUI___RightPortrait, false)
    // v30g: los 9 retratos de cada lado, ocultos; Dlg_Retratos elige el de cada página.
    set i = 0
    loop
        exitwhen i > 8
        if i == 1 then
            set Dlg_RetL[i] = ConversationUI___LeftPortrait
        else
            set Dlg_RetL[i] = Dlg_RetNuevo(i)
        endif
        if i == 0 then
            set Dlg_RetR[i] = ConversationUI___RightPortrait
        else
            set Dlg_RetR[i] = Dlg_RetNuevo(i)
        endif
        set i = i + 1
    endloop
    set Dlg_CelI = 1
    set Dlg_CelD = 0
    set ConversationUI___Name=s__UIText_create(- 0.60 , - 0.33 , 1)
''')
cambia('''    call RemoveUnit(ConversationUI___Frame)
    call RemoveUnit(ConversationUI___LeftPortrait)
    call RemoveUnit(ConversationUI___RightPortrait)
''', '''    call RemoveUnit(ConversationUI___Frame)
    // v30g: los 9 retratos de cada lado (entre ellos los dos en uso).
    set i = 0
    loop
        exitwhen i > 8
        call RemoveUnit(Dlg_RetL[i])
        call RemoveUnit(Dlg_RetR[i])
        set Dlg_RetL[i] = null
        set Dlg_RetR[i] = null
        set i = i + 1
    endloop
''')
assert len(re.findall(r'^function Dlg_Cel\d takes', src, re.M)) == 3
out = src.replace('\n', '\r\n') if crlf else src
Path(sys.argv[2]).write_bytes(out.encode('latin-1'))
print('v30g listo')
