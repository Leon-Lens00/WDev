#!/usr/bin/env python3
"""v24a (25/11/2026): intro nueva y vuelta de los menús (fase A de docs/planes/devmission-intro-v24.md).

Leon: "pantalla negra desde el inicio, en negro aparecerá en fade out el logo, y luego fade in se ocultará, luego de
eso cargará o aparecerá junto a un fade out el apartado de selección"; "conservaremos la original" (variante aparte);
Start y Modos se quedan.

- Desde v17c Tut_Begin entraba directo a la partida y la intro, el título y los menús no se usaban. Ahora la primera
  vez (desde Title_Init) arranca la intro; tras el título (Title_Exited) sigue entrando a la partida como antes.
- Intro nueva: 1 s de negro; el logo del título (DT0C) aparece con fundido (1,5 s), se queda 2 s y se va con fundido
  (1,5 s) sobre el plano negro, con IntroCancion; después el título (Start) aparece desde negro (Title_Reveal).
- Variante 'original': la intro de siempre (modelo Intro_W_Nebula, 12,5 s) con la misma vuelta de los menús.
Uso: v24a.py ENTRADA.j SALIDA.j [original]
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
original = len(sys.argv) > 3 and sys.argv[3] == 'original'
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:120])
    src = src.replace(viejo, nuevo)


cambia('unit Intro_U= null\n', f'''unit Intro_U= null
// v24a: intro nueva (logo con fundidos) o la original (variante -intro-original).
boolean Intro_Original= {"true" if original else "false"}
unit Intro_Logo= null
integer Intro_Paso= 0
''')

cambia('''// v12y: sin intro ni menús; todo humano presente entra con el Tauren.
function Entrada_Directa takes nothing returns nothing''', '''// v24a: fundido del logo, un paso cada 0,03 s: 50 de entrada (1,5 s), 67 quieto (2 s) y 50 de salida (1,5 s).
function Intro2_Tick takes nothing returns nothing
    local integer a = 255
    set Intro_Paso = Intro_Paso + 1
    if Title_Exited or Intro_Paso > 167 then
        call RemoveUnit(Intro_Logo)
        set Intro_Logo = null
        if Title_Exited then
            call DestroyTimer(GetExpiredTimer())
            return
        endif
        call Title_Black(255, 255, 0)
        call TimerStart(GetExpiredTimer(), 0.4, false, function Title_Begin)
        return
    endif
    if Intro_Paso <= 50 then
        set a = 255 * Intro_Paso / 50
    elseif Intro_Paso > 117 then
        set a = 255 * (167 - Intro_Paso) / 50
    endif
    call Title_Camera()
    call SetUnitVertexColor(Intro_Logo, 255, 255, 255, a)
endfunction

function Intro2_Show takes nothing returns nothing
    call Title_Camera()
    call DisplayCineFilter(false)
    call TimerStart(CreateTimer(), 0., false, function Intro_Music)
    call TimerStart(GetExpiredTimer(), 0.03, true, function Intro2_Tick)
endfunction

// v24a: negro (el filtro de main), el logo invisible en el centro y, al segundo, empieza el fundido.
function Intro2_Begin takes nothing returns nothing
    call SetCameraBoundsToRect(bj_mapInitialCameraBounds)
    call Title_Camera()
    set Intro_Logo = Title_Pic('uidb', 960, 540, 568, 289, 400, 'DT0C')
    call SetUnitVertexColor(Intro_Logo, 255, 255, 255, 0)
    set Intro_Paso = 0
    call TimerStart(GetExpiredTimer(), 1., false, function Intro2_Show)
endfunction

// v12y: sin intro ni menús; todo humano presente entra con el Tauren.
function Entrada_Directa takes nothing returns nothing''')

cambia('''    call Panel_ArmCreate()
    call TimerStart(GetExpiredTimer(), 2.9, false, function Intro_Show)
endfunction
''', '''    call Panel_ArmCreate()
    call TimerStart(GetExpiredTimer(), 2.9, false, function Intro_Show)
endfunction

// v24a: desde Tut_Begin (por nombre): la intro nueva o la original.
function Intro_Arrancar takes nothing returns nothing
    if Intro_Original then
        call TimerStart(CreateTimer(), 0., false, function Intro_Begin)
    else
        call Panel_ArmCreate()
        call TimerStart(CreateTimer(), 0., false, function Intro2_Begin)
    endif
endfunction
''')

cambia('''        set zona = null
        call TimerStart(CreateTimer(), 0., false, function Tut_Entrar)
        return
''', '''        set zona = null
        // v24a: la primera vez (desde Title_Init), intro, título y menús; al salir del título, la partida.
        if Title_Exited then
            call TimerStart(CreateTimer(), 0., false, function Tut_Entrar)
        else
            call ExecuteFunc("Intro_Arrancar")
        endif
        return
''')

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v24a', 'original' if original else 'nueva')
