"""v32z (06/12/2026, Leon: «de momento vamos a testear con jugadores, desactivemos modo selección; cada uno empieza
con un personaje al azar sin repetir y al empezar va directo al mapa con el diálogo»).

Uso: v32z.py J_ENTRADA J_SALIDA

- Inicio_Arranque ya no lanza la intro ni la selección: reparte (Ent_Azar) a cada jugador humano en partida una celda
  con personaje al azar que nadie más tenga (Ent_Libre, igual en todos los clientes: GetRandomInt sincronizado), la
  fija (Hero_Locked) y abre la entrada directa (Inicio_Entrar → Title_Exit → Title_Partida → diálogo de llegada).
- Intro, título y selección siguen en el código sin usarse.
"""
import sys
from pathlib import Path

J_IN, J_OUT = sys.argv[1:3]
src = Path(J_IN).read_text(encoding='latin-1')
VIEJO = '''function Inicio_Arranque takes nothing returns nothing
    call DestroyTimer(GetExpiredTimer())
'''
NUEVO = '''// v32z: sin intro ni selección (pruebas con jugadores): personaje al azar sin repetir y directo al mapa.
function Ent_Azar takes nothing returns nothing
    local integer p = 0
    loop
        exitwhen p > 11
        set Hero_Choice[p] = -1
        set Hero_Locked[p] = false
        set p = p + 1
    endloop
    set p = 0
    loop
        exitwhen p > 7
        if GetPlayerController(Player(p)) == MAP_CONTROL_USER and GetPlayerSlotState(Player(p)) == PLAYER_SLOT_STATE_PLAYING then
            set Hero_Choice[p] = Ent_Libre(p)
            set Hero_Locked[p] = Hero_Choice[p] >= 0
        endif
        set p = p + 1
    endloop
endfunction

function Inicio_Arranque takes nothing returns nothing
    call DestroyTimer(GetExpiredTimer())
    if not Title_Exited then
        call Ent_Azar()
        call TimerStart(CreateTimer(), 0., false, function Inicio_Entrar)
        return
    endif
'''
assert src.count(VIEJO) == 1
src = src.replace(VIEJO, NUEVO)
assert src.index('function Ent_Libre takes') < src.index('function Ent_Azar takes')
assert src.index('function Inicio_Entrar takes') < src.index('function Inicio_Arranque takes')
Path(J_OUT).write_text(src, encoding='latin-1')
print('v32z ok: sin intro ni selección, personaje al azar sin repetir')
