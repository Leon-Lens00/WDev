#!/usr/bin/env python3
r"""v34i (08/12/2026), sobre v34h (o v34h-8). Leon: la velocidad de los personajes era demasiada.
- El paso vuelve al de v34g: 10,5 por tick, Walk a 1 y acercamiento en 80 ticks. Para que crucen el portal, la meta
  pasa 150 detrás de él (Sel_HY + 1000, antes + 850) y el tope sube a 200 ticks (antes 130).
- Al elegir escenario se oculta la interfaz del menú (hexágonos, marcos, textos) y la cámara entra en el portal: el
  ancla avanza 850 y la distancia baja de 1280 a 100 en 40 ticks (aceleración cúbica). El fundido a negro empieza en
  el tick 22 (0,5 s), acaba en el punto máximo, y en el 45 Men_Fin.
- Esfera de 480 px (antes 390), con sus efectos en proporción.
Uso: v34i.py ENTRADA_V34H.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v34h:' in src and 'v34i:' not in src
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


# Paso como antes; meta detrás del portal y más tiempo.
cambia('''    // v34h: más rápido (Leon): acercamiento en 45 ticks, paso 19 (630/s), Walk a 1,8, tope 75 ticks.
    set f = RMinBJ(1., Sel_SalN / 45.)
''', '''    // v34i: el paso de antes (v34h era demasiado rápido): acercamiento en 80 ticks, paso 10,5; la meta 150 detrás del
    // portal (cruzan) y tope de 200 ticks.
    set f = RMinBJ(1., Sel_SalN / 80.)
''')
cambia('''            set dy = Sel_HY + 850. - y
''', '''            set dy = Sel_HY + 1000. - y
''')
cambia('''            if d <= 19. or Sel_SalN >= 75 then
''', '''            if d <= 10.5 or Sel_SalN >= 200 then
''')
cambia('''                call SetUnitX(Sel_Heroe[p], x + dx * 19. / d)
                call SetUnitY(Sel_Heroe[p], y + dy * 19. / d)
                set k = Sel_Tipo(Sel_Heroe[p])
                if ModuloInteger(Sel_SalN, R2I(Sel_WalkN[k] / 1.8 + 0.5)) == 0 then
''', '''                call SetUnitX(Sel_Heroe[p], x + dx * 10.5 / d)
                call SetUnitY(Sel_Heroe[p], y + dy * 10.5 / d)
                set k = Sel_Tipo(Sel_Heroe[p])
                if ModuloInteger(Sel_SalN, Sel_WalkN[k]) == 0 then
''')
cambia('''            call SetUnitFacing(Sel_Heroe[p], bj_RADTODEG * Atan2(Sel_HY + 850. - GetUnitY(Sel_Heroe[p]), Sel_CX - GetUnitX(Sel_Heroe[p])))
''', '''            call SetUnitFacing(Sel_Heroe[p], bj_RADTODEG * Atan2(Sel_HY + 1000. - GetUnitY(Sel_Heroe[p]), Sel_CX - GetUnitX(Sel_Heroe[p])))
''')
cambia('''            // v34h: al ritmo del paso (1,8 veces más rápido).
            call SetUnitTimeScale(Sel_Heroe[p], 1.8)
''', '')
# Esfera más grande.
cambia('''    // v34b: 390 px (v34a 300).
    set s = 390. * (0.544 / 718.18930543) * 2000. / (2. * 78.54)
''', '''    // v34b: 390 px (v34a 300). v34i: 480 px.
    set s = 480. * (0.544 / 718.18930543) * 2000. / (2. * 78.54)
''')
cambia('''    local real s = 390. * (0.544 / 718.18930543) * 2000. / (2. * 78.54)
    local unit u
''', '''    local real s = 480. * (0.544 / 718.18930543) * 2000. / (2. * 78.54)
    local unit u
''')
# Entrada en el portal al elegir.
cambia('''    unit Men_Esfera = null
''', '''    unit Men_Esfera = null
    // v34i: los ticks de la entrada en el portal.
    integer Men_ET = 0
''')
cambia('''function Men_Elegir takes integer e returns nothing
''', '''// v34i: la cámara entra en el portal (40 ticks, aceleración cúbica): el ancla avanza 850 y la distancia baja de 1280
// a 100 (el ojo acaba 100 antes del portal). Fundido a negro desde el tick 22 (0,5 s); en el 45, Men_Fin.
function Men_Entrar takes nothing returns nothing
    local real f
    local real g
    set Men_ET = Men_ET + 1
    set f = RMinBJ(1., Men_ET / 40.)
    set g = f * f * f
    set Sel_CamD = 1280. - 1180. * g
    call SetUnitY(Sel_Ancla, Sel_HY + 850. * g)
    if Men_ET == 22 then
        if Men_Primera then
            call Title_Black(0, 255, 0.5)
        else
            call Pres_Black(0, 255, 0.5)
        endif
    endif
    if Men_ET >= 45 then
        call PauseTimer(GetExpiredTimer())
        call DestroyTimer(GetExpiredTimer())
        call TimerStart(CreateTimer(), 0., false, function Men_Fin)
    endif
endfunction

function Men_Elegir takes integer e returns nothing
    local integer i = 0
''')
cambia('''    // v34g: los efectos salen al preseleccionar (Men_Efecto); al elegir, sólo la esfera y el fundido a 1,0 s.
    call TimerStart(CreateTimer(), 1.0, false, function Men_Negro)
''', '''    // v34i: fuera la interfaz del menú y la cámara entra en el portal (Men_Entrar), con el fundido al final.
    loop
        exitwhen i > 11
        call Title_Show(Men_Hex[i], false)
        set i = i + 1
    endloop
    call Title_Show(Men_Hov, false)
    call Title_Show(Men_HovC, false)
    set i = 0
    loop
        exitwhen i > 5
        call SetTextTagVisibility(Sel_Tx[i], false)
        set i = i + 1
    endloop
    set Men_ET = 0
    call TimerStart(CreateTimer(), 0.03, true, function Men_Entrar)
''')

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v34i: paso de antes con más tiempo, entrada en el portal, esfera 480')
