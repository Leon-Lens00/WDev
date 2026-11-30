#!/usr/bin/env python3
"""v25l (26/11/2026), sobre el j de v25k: vida por tanda y mapa más suave, y técnicas al jefe al 50 %.

Leon (26/11): "ajustemos la exponenciación de vida, está algo brusca ... boss, jefe y normales"; aplicar la propuesta
guardada y bajar el daño de técnicas al jefe a un número que no lo deje "mantequilla".
- Comunes: base por tipo 120, 110, 120, 180, 170, 210, 300, 200, 380, 480 (antes 120, 100, 100, 210, 160, 200, 380,
  150, 620, 1200): el último ×4 el primero (antes ×10). Se aplica como razón sobre la vida ya ajustada (Bono_Base es
  la del w3u), así las mutaciones siguen en proporción.
- Élites: 2 × el común más duro de su tanda sin mutaciones (6 × la base mayor): 720 … 2880 (antes 0,2 (400 + 1200 t)).
- Jefes (desde la tanda 2): 2000 + 400 (t − 2) antes del −30 % de Rush (antes 400 + 1200 t: 2800 … 12400); el de la
  tanda 1 (élite-jefe) sigue en 800.
- Por mapa pasado: +65 % para todos (antes comunes +100 %, élites +50 %, jefes +35 %).
- Técnicas al jefe: recibe el 50 % (v25k 65 %). Con la partida de v25k (jefes 1-8 del mapa 1: v25j 55/s y v25k 109/s
  de daño eficaz) las armas daban ~21/s y las técnicas ~135/s en bruto; al 50 %, ~88/s: jefes de unos 15 s (tanda 2)
  a 41 s (tanda 10) en el mapa 1.
Uso: v25l.py ENTRADA.j SALIDA.j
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


BASES = [120, 110, 120, 180, 170, 210, 300, 200, 380, 480]
ramas = ''.join('    %s k == %d then\n        return %d.\n' % ('if' if i == 0 else 'elseif', i, b)
                for i, b in enumerate(BASES[:-1]))

# --- Funciones de vida ---
cambia('function Mut_Vida takes unit u, real f returns nothing\n', '''// v25l: vida base nueva de los comunes por tipo (0..9); el último ×4 el primero.
function Vida_Comun takes integer k returns real
%s    endif
    return %d.
endfunction

// v25l: vida de élite de la tanda t: 2 × el común más duro (base mayor de los tipos 0..t-1, × 3 sin mutaciones).
function Vida_Elite takes integer t returns real
    local integer k = 0
    local real m = 0.
    loop
        exitwhen k >= IMinBJ(t, 10)
        set m = RMaxBJ(m, Vida_Comun(k))
        set k = k + 1
    endloop
    return 6. * m
endfunction

function Mut_Vida takes unit u, real f returns nothing
''' % (ramas, BASES[-1]))

# --- Élites ---
cambia('''        set n=R2I(( 0.20 * ( 400. + 1200. * Rush_Tanda() ) - 320. ) / 10. + 0.5)''',
       '''        set n=R2I(( 0.20 * ( 400. + 1200. * Rush_Tanda() ) - 320. ) / 10. + 0.5)
        // v25l: 2 × el común más duro de la tanda.
        set n=IMaxBJ(0, R2I(( Vida_Elite(Rush_Tanda()) - 320. ) / 10. + 0.5))''')

# --- Comunes y jefes: razón sobre la vida ya ajustada; +65 % por mapa ---
cambia('''    call Mut_Vida(u, f)
    // v24q: por mapa pasado, comunes +100 %, élites +50 % y jefes +35 % de su vida ya ajustada.
    if Etapa_Hechas > 0 then
        if g == 2 then
            set fac = 1.
        elseif g == 1 then
            set fac = 0.5
        else
            set fac = 0.35
        endif
''', '''    call Mut_Vida(u, f)
    // v25l: comunes con su base nueva y jefes (tanda 2+) a 2000 + 400 (t - 2), en proporción a lo ya ajustado.
    if g == 2 and k >= 0 and Bono_Base(u) > 0. then
        call BM_VidaMax(u, R2I(GetUnitState(u, UNIT_STATE_MAX_LIFE) * (Vida_Comun(k) / Bono_Base(u) - 1.) + 0.5))
        call SetWidgetLife(u, GetUnitState(u, UNIT_STATE_MAX_LIFE))
    elseif g == 0 and RazaJ_K(id) >= 0 and Rush_Tanda() >= 2 then
        call BM_VidaMax(u, R2I(GetUnitState(u, UNIT_STATE_MAX_LIFE) * ((2000. + 400. * (Rush_Tanda() - 2)) / (400. + 1200. * Rush_Tanda()) - 1.) + 0.5))
        call SetWidgetLife(u, GetUnitState(u, UNIT_STATE_MAX_LIFE))
    endif
    // v24q: por mapa pasado, comunes +100 %, élites +50 % y jefes +35 % de su vida ya ajustada. v25l: +65 % todos.
    if Etapa_Hechas > 0 then
        set fac = 0.65
''')

# --- Técnicas al jefe: 50 % ---
cambia('''// (v25k: recibe el 65 %, se le devuelve el 35 %.)
''', '''// (v25k: recibe el 65 %, se le devuelve el 35 %. v25l: el 50 %.)
''')
cambia('''                call Jefe_Resiste(GetTriggerUnit(), 0.35 * GetEventDamage())''',
       '''                call Jefe_Resiste(GetTriggerUnit(), 0.5 * GetEventDamage())''')

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v25l: vida por tanda/mapa suavizada, técnicas al jefe 50 %')
