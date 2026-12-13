#!/usr/bin/env python3
"""v34n (08/12/2026), sobre v34m (y v34m-8). Leon: «al inicio como musica predeterminada colocaras la musica de la
primera expansion del warcraft 3, antes del the frozen throne, la que sale en el menu, a buen volumen, esa sonara junto
a la seleccion y seleccion de mapa».
Tema del menú de Reign of Chaos (war3.mpq: Sound\\Music\\mp3Music\\Mainscreen.mp3, 69 s; no se importa) en bucle,
volumen 127 (máximo: es ~3,6 dB más bajo que los temas de oleada a 91). Empieza al abrir la selección de personaje
(Sel_Abrir), sigue en el menú de escenarios y se apaga con fundido al entrar al mapa (negro de Men_Entrar / Men_Negro;
Men_Fin por seguridad). Vuelve a sonar al volver al menú entre mapas (Men_Volver).
Uso: v34n.py ENTRADA_V34M.j SALIDA.j [--prueba8]
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v34m:' in src and 'v34n:' not in src
prueba8 = sys.argv[3:] == ['--prueba8']
assert sys.argv[3:] in ([], ['--prueba8'])
assert ('v34h-8 (prueba)' in src) == prueba8
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


cambia('''integer Mus_Esc = -1
''', '''integer Mus_Esc = -1
sound Mnu_Musica = null
''')
cambia('''function Men_Anfitrion takes nothing returns integer''', '''// v34n: tema del menú de Reign of Chaos (del juego, war3.mpq) en la selección y el menú de escenarios.
function Mnu_MusicaEmpezar takes nothing returns nothing
    if Mnu_Musica != null then
        return
    endif
    set Mnu_Musica = CreateSound("Sound\\\\Music\\\\mp3Music\\\\Mainscreen.mp3", true, false, false, 12700, 12700, "")
    call SetSoundChannel(Mnu_Musica, 0)
    call SetSoundVolume(Mnu_Musica, 127)
    call StartSound(Mnu_Musica)
endfunction

function Mnu_MusicaParar takes nothing returns nothing
    if Mnu_Musica != null then
        call StopSound(Mnu_Musica, true, true)
        set Mnu_Musica = null
    endif
endfunction

function Men_Anfitrion takes nothing returns integer''')
cambia('''    if Men_ET == 22 then
        if Men_Primera then''', '''    if Men_ET == 22 then
        call Mnu_MusicaParar()
        if Men_Primera then''')
cambia('''function Men_Negro takes nothing returns nothing
    call DestroyTimer(GetExpiredTimer())''', '''function Men_Negro takes nothing returns nothing
    call DestroyTimer(GetExpiredTimer())
    call Mnu_MusicaParar()''')
cambia('''function Men_Fin takes nothing returns nothing
    local integer i = 0
    call DestroyTimer(GetExpiredTimer())''', '''function Men_Fin takes nothing returns nothing
    local integer i = 0
    call DestroyTimer(GetExpiredTimer())
    call Mnu_MusicaParar()''')
cambia('''    set Sel_HT = InitHashtable()''', '''    set Sel_HT = InitHashtable()
    // v34n: el tema del menú suena desde la selección de personaje.
    call Mnu_MusicaEmpezar()''')
cambia('''    call Men_Mostrar()
    call Pres_Black(255, 0, 0.6)''', '''    call Men_Mostrar()
    // v34n: vuelve el tema del menú al volver entre mapas.
    call Mnu_MusicaEmpezar()
    call Pres_Black(255, 0, 0.6)''')
cambia('''// v34m: portal ya abierto al volver al menú entre mapas.''', '''// v34n: tema del menú de Reign of Chaos en selección y menú de escenarios.
// v34m: portal ya abierto al volver al menú entre mapas.''')
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v34n: parche aplicado')
