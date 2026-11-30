#!/usr/bin/env python3
"""v27f-auto4b (28/11/2026), sobre v27f-jugadores-registro: igual que v27e-auto4b.

v27e-auto4b, sobre v27e-jugadores-registro: como v27d-auto4b; con la sobrecarga de v27e el disparo no
calienta (para que disparen sin parar en la prueba de memoria).

v27d-auto4b (28/11/2026), sobre v27d-jugadores-registro. Sin el detalle de cada jefe en el registro (golpes, puerta
y vida en tres pasos) para que las 3000 líneas lleguen a toda la partida. Por lo demás, como v27c-auto4b:

v27c-auto4b: como v27d-auto4 y además balas infinitas para todos (Leon: "darles balas infinitas para la
prueba, si yo cambio de arma seguira siendo infinita"): el disparo ya no gasta cargador (queda al menos 1), en
cualquier arma y categoría, así que nunca recarga.

v27d-auto4 (28/11/2026), sobre v27d-jugadores-registro: prueba de memoria con 4 en LAN, todos automáticos.

Leon: "todos incluyendo el rojo van a disparar constantemente a la unidad enemiga mas cercana que tienen, adicional se
moveran a la izquierda y derecha ... y lanzaran hechizos frente a ello".
Cada 0,25 s, para cada jugador 1-8 (Player(0)..Player(7)) en partida con héroe vivo, por su unidad de control:
- cada 2 s (vuelta 0 de 8) cambia de sentido y se mueve 350 a la izquierda o a la derecha (orden smart, como el clic);
- en las vueltas impares lanza una de las seis técnicas (blizzard, flamestrike, impale, banish, polymorph, sleep), en
  rueda, a 400 delante del héroe; si está en enfriamiento o no la tiene, no pasa nada;
- en las demás dispara (Arp1, carrionswarm) al enemigo vivo más cercano a menos de 1100; sin enemigo no dispara.
Código común en todos los clientes (sin GetLocalPlayer). Registros de v27d-jugadores-registro (lat\\v27d-registro-j<id>).
Uso: auto4b_v27f.py ENTRADA_V27B_JUGADORES_REGISTRO.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src and 'call Reg("inicio v27f-jugadores-registro")' in src
src = src.replace('\r\n', '\n')


def cambia(viejo, nuevo):
    global src
    assert src.count(viejo) == 1, (src.count(viejo), viejo[:120])
    src = src.replace(viejo, nuevo)


cambia('trigger RapP_T = null\n', '''trigger RapP_T = null
// auto4: vuelta, técnica que toca, sentido de cada jugador y grupo de búsqueda.
integer Auto_T = 0
integer Auto_I = 0
real array Auto_Dir
group Auto_G = CreateGroup()
''')
cambia('function Don_Init takes nothing returns nothing\n', '''// auto4: todos los jugadores disparan al enemigo más cercano, van a izquierda y derecha y lanzan técnicas al frente.
function Auto_Cercano takes integer p, real x, real y returns unit
    local unit u
    local unit m = null
    local real d
    local real md = 1100. * 1100.
    call GroupEnumUnitsInRange(Auto_G, x, y, 1100., null)
    loop
        set u = FirstOfGroup(Auto_G)
        exitwhen u == null
        call GroupRemoveUnit(Auto_G, u)
        if UnitAlive(u) and IsUnitEnemy(u, Player(p)) and GetUnitAbilityLevel(u, 'Aloc') == 0 then
            set d = (GetUnitX(u) - x) * (GetUnitX(u) - x) + (GetUnitY(u) - y) * (GetUnitY(u) - y)
            if d < md then
                set md = d
                set m = u
            endif
        endif
    endloop
    return m
endfunction

function Auto_Tick takes nothing returns nothing
    local integer p = 0
    local integer f
    local real a
    local real x
    local real y
    local unit e
    local string o = "blizzard"
    set Auto_T = Auto_T + 1
    set f = ModuloInteger(Auto_T, 8)
    if ModuloInteger(f, 2) == 1 then
        set Auto_I = ModuloInteger(Auto_I + 1, 6)
        if Auto_I == 1 then
            set o = "flamestrike"
        elseif Auto_I == 2 then
            set o = "impale"
        elseif Auto_I == 3 then
            set o = "banish"
        elseif Auto_I == 4 then
            set o = "polymorph"
        elseif Auto_I == 5 then
            set o = "sleep"
        endif
    endif
    loop
        exitwhen p > 7
        if Game_Ctrl[p] != null and Game_Hero[p] != null and GetPlayerSlotState(Player(p)) == PLAYER_SLOT_STATE_PLAYING then
            if UnitAlive(Game_Hero[p]) then
                set x = GetUnitX(Game_Hero[p])
                set y = GetUnitY(Game_Hero[p])
                if f == 0 then
                    if Auto_Dir[p] >= 0. then
                        set Auto_Dir[p] = -1.
                    else
                        set Auto_Dir[p] = 1.
                    endif
                    call IssuePointOrder(Game_Ctrl[p], "smart", x + 350. * Auto_Dir[p], y)
                elseif ModuloInteger(f, 2) == 1 then
                    set a = GetUnitFacing(Game_Hero[p]) * bj_DEGTORAD
                    call IssuePointOrder(Game_Ctrl[p], o, x + 400. * Cos(a), y + 400. * Sin(a))
                else
                    set e = Auto_Cercano(p, x, y)
                    if e != null then
                        call IssuePointOrder(Game_Ctrl[p], "carrionswarm", GetUnitX(e), GetUnitY(e))
                    endif
                endif
            endif
        endif
        set p = p + 1
    endloop
    set e = null
endfunction

function Don_Init takes nothing returns nothing
''')
cambia("    call RegisterSpellEffectEvent('ACb6', function Cop_Marca)\n",
       "    call RegisterSpellEffectEvent('ACb6', function Cop_Marca)\n"
       "    // auto4: disparo, movimiento y técnicas automáticos de todos los jugadores.\n"
       "    call TimerStart(CreateTimer(), 0.25, true, function Auto_Tick)\n")
cambia('            set Arm_Clip[p * 7 + c]=Arm_Clip[p * 7 + c] - 1\n',
       '            // auto4b: balas infinitas (prueba de memoria).\n            set Arm_Clip[p * 7 + c]=IMaxBJ(Arm_Clip[p * 7 + c], 1)\n')
cambia('            set Sob_Calor[p * 7 + c]=Sob_Calor[p * 7 + c] + Arm_IntJ(p, w)',
       '            // auto4b: sin calentar (prueba de memoria).\n            set Sob_Calor[p * 7 + c]=Sob_Calor[p * 7 + c] + 0. * Arm_IntJ(p, w)')
cambia('call Reg("inicio v27f-jugadores-registro")', 'call Reg("inicio v27f-auto4b")')
import re
antes = len(src)
src, n = re.subn(r'^[ \t]*call Reg\("(?:golpe jefe|puerta jefe|jefe vida) [^\n]*\n', '', src, flags=re.M)
assert n == 5, n
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v27f-auto4b: sin calentar, balas infinitas, disparo, movimiento y técnicas automáticos en los jugadores 1-8')
