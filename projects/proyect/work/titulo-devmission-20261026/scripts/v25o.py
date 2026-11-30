#!/usr/bin/env python3
"""v25o (26/11/2026), sobre el j de v25n: Refuerzo de mejoras en otro sitio, 45 s, aviso abajo y salida anticipada.

Leon (26/11): "la tienda tambien debe cambiar de ubicacion cada vez que dara un nuevo refuerzo, reducir el tiempo
tambien a 45 y el texto mostra en la zona baja que parpadea avisando ... si todos los jugadores ya pikearon esc el
golem ya vuela automticamente sin esperar al tiempo".
- Sitio: si al empezar un Refuerzo el golem sigue abajo (bajando o en el suelo, p. ej. del Refuerzo anterior), sube,
  se muda a otro punto (DevTienda_Mudar, distinto del anterior) y baja allí (DevTienda_Pendiente).
- Duración: 45 s (antes 75).
- Aviso: título azul parpadeando y cuenta atrás en la parte baja de la pantalla, encima de la consola (y 715/765).
- Panel del Refuerzo y del premio del jefe: nombre 0,021 y descripción 0,016 (antes 0,016/0,0125), centrados.
- Si todos los jugadores en partida ya cogieron sus mejoras con ESC, el Refuerzo acaba y el golem sube al momento.
Uso: v25o.py ENTRADA.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


# --- Aviso abajo ---
cambia('''        call Punt_Pos(Ref_UI[p], 960. - 19. * 0.036 * 310., 230., 0.036)
        call Punt_Pos(Ref_UI2[p], 960. - 27. * 0.026 * 235., 282., 0.026)''',
'''        // v25o: abajo, encima de la consola.
        call Punt_Pos(Ref_UI[p], 960. - 19. * 0.036 * 310., 715., 0.036)
        call Punt_Pos(Ref_UI2[p], 960. - 27. * 0.026 * 235., 765., 0.026)''')

# --- 45 s y otro sitio ---
cambia('''    set Ref_On = true
    set Ref_Resta = 75''', '''    set Ref_On = true
    // v25o: 45 s.
    set Ref_Resta = 45''')
cambia('''    call DevTienda_Bajar()
    if Ref_Reloj == null then''', '''    // v25o: si el golem sigue abajo, sube, se muda a otro punto y baja allí.
    if DevTienda_Estado == 1 or DevTienda_Estado == 2 then
        call DevTienda_Subir()
    endif
    call DevTienda_Bajar()
    if Ref_Reloj == null then''')

# --- Todos con ESC: acaba ya ---
cambia('''// v25m: ESC junto al golem durante el Refuerzo.
function Ref_Dar takes integer p returns nothing
    set Ref_Dado[p] = true
    call Son_Ui(p, Son_TiendaSnd, 127)
    set Premio_P = p
    call ExecuteFunc("RefP_Jug")
endfunction''', '''// v25o: todos los jugadores en partida ya cogieron sus mejoras.
function Ref_Todos takes nothing returns boolean
    local integer q = 0
    loop
        exitwhen q > 11
        if Game_On[q] and GetPlayerSlotState(Player(q)) == PLAYER_SLOT_STATE_PLAYING and not Ref_Dado[q] then
            return false
        endif
        set q = q + 1
    endloop
    return true
endfunction

// v25m: ESC junto al golem durante el Refuerzo.
function Ref_Dar takes integer p returns nothing
    set Ref_Dado[p] = true
    call Son_Ui(p, Son_TiendaSnd, 127)
    set Premio_P = p
    call ExecuteFunc("RefP_Jug")
    // v25o: si ya lo cogieron todos, el golem se va sin esperar.
    if Ref_Todos() then
        call Ref_Cortar()
        if not Ronda_Descanso then
            call DevTienda_Subir()
        endif
    endif
endfunction''')

# --- Panel de premio/Refuerzo: textos más grandes y centrados en su cuadro ---
cambia('''integer array Premio_Ln
''', '''integer array Premio_Ln
// v25o: renglón más largo (caracteres visibles) de cada descripción del premio.
integer array Premio_W
''')
cambia('''// v25d: premio i (0-1 Armas, 2-3 técnicas)''', '''// v25o: caracteres visibles del renglón más largo (sin |cffxxxxxx ni |r).
function Premio_Ancho takes string s returns integer
    local integer i = 0
    local integer l = StringLength(s)
    local integer n = 0
    local integer m = 0
    local string c
    loop
        exitwhen i >= l
        set c = SubString(s, i, i + 2)
        if c == "|n" then
            set n = 0
            set i = i + 2
        elseif c == "|c" or c == "|C" then
            set i = i + 10
        elseif c == "|r" or c == "|R" then
            set i = i + 2
        else
            set n = n + 1
            if n > m then
                set m = n
            endif
            set i = i + 1
        endif
    endloop
    return m
endfunction

// v25d: premio i (0-1 Armas, 2-3 técnicas)''')
cambia('''    set Premio_Ln[s] = Premio_Lineas(Premio_Des[s])
''', '''    set Premio_Ln[s] = Premio_Lineas(Premio_Des[s])
    set Premio_W[s] = Premio_Ancho(Premio_Des[s])
''')
cambia('''Premio_Nom[s], 0.016)
            call JefeTx_Color''', '''Premio_Nom[s], 0.021)
            call JefeTx_Color''')
cambia('''Premio_Des[s], 0.0125)
            call JefeTx_Color''', '''Premio_Des[s], 0.016)
            call JefeTx_Color''')
cambia('''            call Punt_Pos(Premio_TT[p * 9 + 1 + k], cx - StringLength(Premio_Nom[s]) * 0.016 * 235., 700. + dy, 0.016)
            // El texttag crece hacia arriba desde su último renglón (13 px a 0,0125).
            call Punt_Pos(Premio_TT[p * 9 + 5 + k], cx - 112., 730. + 13. * (Premio_Ln[s] - 1) + dy, 0.0125)''',
'''            // v25o: nombre 0,021 y descripción 0,016, centrados en el cuadro (renglón de 17 px).
            call Punt_Pos(Premio_TT[p * 9 + 1 + k], cx - StringLength(Premio_Nom[s]) * 0.021 * 235., 702. + dy, 0.021)
            call Punt_Pos(Premio_TT[p * 9 + 5 + k], cx - Premio_W[s] * 0.016 * 235., 742. + 17. * (Premio_Ln[s] - 1) + dy, 0.016)''')

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v25o: Refuerzo en otro sitio, 45 s, aviso abajo y salida si todos cogieron')
