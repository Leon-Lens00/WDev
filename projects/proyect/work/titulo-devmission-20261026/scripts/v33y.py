#!/usr/bin/env python3
r"""v33y (07/12/2026), sobre v33x (Leon): escenario de la selección con suelo negro (modelos: seleccion_v33y.py), la
nebulosa de la tienda girada como fondo ('usN0' a 1550, escala 1,3; telón negro 'usF0' detrás, a 1950) y un portal
grande ('usG0', BlueShimmeringPortal, a 1250 sobre el suelo, escala 0,9) que nace al abrir la selección. Al cerrar,
la interfaz se quita y los personajes caminan hasta el portal (350/s) y desaparecen al llegar; luego fundido a negro
(0,6 s) y la partida (Sel_Fin, lo que antes hacía el final de Sel_Cerrar). La cámara se sigue fijando mientras salen.
Uso: v33y.py ENTRADA_V33X.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v33x:' in src and 'v33y:' not in src
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


cambia('''    unit Sel_Fondo = null
''', '''    unit Sel_Fondo = null
    // v33y: fondo de nebulosa, portal y salida de los personajes hacia el portal.
    unit Sel_Nebula = null
    unit Sel_Portal = null
    timer Sel_SalT = null
    integer Sel_SalN = 0
    boolean Sel_Saliendo = false
''')

# Cámara: también mientras salen.
cambia('''function Sel_Camara takes nothing returns nothing
    if not Sel_On then''', '''function Sel_Camara takes nothing returns nothing
    if not Sel_On and not Sel_Saliendo then''')

# Escenario.
cambia('''    set Sel_Fondo = Sel_Modelo('usF0', 1600.)
''', '''    // v33y: telón negro detrás (tapa cielo y terreno), la nebulosa de la tienda girada y el portal naciendo.
    set Sel_Fondo = Sel_Modelo('usF0', 1950.)
    set Sel_Nebula = Sel_Modelo('usN0', 1550.)
    call Esc_Pon(Sel_Nebula, 1.3, 1.3, 1.3)
    set Sel_Portal = Sel_Modelo('usG0', 1250.)
    call SetUnitFlyHeight(Sel_Portal, 0., 0.)
    call Esc_Pon(Sel_Portal, 0.9, 0.9, 0.9)
    call SetUnitAnimation(Sel_Portal, "birth")
    call QueueUnitAnimation(Sel_Portal, "stand")
''')
cambia('''    set Sel_Suelo = AddSpecialEffect("war3mapImported\\\\SelSuelo.mdx", Sel_CX, Sel_HY + 100.)''',
       '''    // v33y: suelo negro de 3400 × 2000, centrado 300 detrás del ancla (llega detrás del telón).
    set Sel_Suelo = AddSpecialEffect("war3mapImported\\\\SelSuelo.mdx", Sel_CX, Sel_HY + 300.)''')

# Sel_Cerrar: la cámara sigue; fuera la interfaz y a caminar.
cambia('''    call PauseTimer(Sel_RelojT)
    call PauseTimer(Sel_CamT)
    // Lo elegido sin fijar''', '''    call PauseTimer(Sel_RelojT)
    // Lo elegido sin fijar''')

VIEJO_FIN = '''    set p = 0
    loop
        exitwhen p > 11
        if Sel_Heroe[p] != null then
            call DestroyEffect(Sel_Luz[p])
            set Sel_Luz[p] = null
            call RemoveUnit(Sel_Heroe[p])
            set Sel_Heroe[p] = null
        endif
        call Sel_Quitar(Sel_RetU[p])
        set Sel_RetU[p] = null
        if Sel_Mar[p] != null then
            call Sel_Quitar(Sel_Hov[p])
            call Sel_Quitar(Sel_HovL[p])
            call Sel_Quitar(Sel_Mar[p])
            set Sel_Ret[p] = null
            set Sel_Hov[p] = null
            set Sel_HovL[p] = null
            set Sel_Mar[p] = null
        endif
        if Sel_Ped[p] != null then
            call DestroyEffect(Sel_Ped[p])
            set Sel_Ped[p] = null
        endif
        if Sel_Vis[p] != null then
            call DestroyFogModifier(Sel_Vis[p])
            set Sel_Vis[p] = null
        endif
        set p = p + 1
    endloop
    set p = 0
    loop
        exitwhen p > 15
        call DestroyTextTag(Sel_Tx[p])
        set Sel_Tx[p] = null
        set p = p + 1
    endloop
    call RemoveUnit(Sel_Pant)
    call RemoveUnit(Sel_Fondo)
    call RemoveUnit(Sel_Marco)
    set Sel_Marco = null
    call RemoveUnit(Sel_Ancla)
    call DestroyEffect(Sel_Suelo)
    set Sel_Pant = null
    set Sel_Fondo = null
    set Sel_Ancla = null
    set Sel_Suelo = null
    call Hero_StopVoices()
    call SetFloatGameState(GAME_STATE_TIME_OF_DAY, Sel_Hora)
    call SuspendTimeOfDay(false)
    // v33s: a la partida desde negro, como entraba v32z.
    call Title_Black(255, 255, 0)
    call TimerStart(CreateTimer(), 0., false, function Inicio_Entrar)
endfunction'''
cambia(VIEJO_FIN, '''    // v33y: fuera la interfaz; los personajes miran al portal y caminan hasta él (Sel_Salir, luego Sel_Fin).
    call Hero_StopVoices()
    set p = 0
    loop
        exitwhen p > 11
        call Sel_Quitar(Sel_RetU[p])
        set Sel_RetU[p] = null
        if Sel_Mar[p] != null then
            call Sel_Quitar(Sel_Hov[p])
            call Sel_Quitar(Sel_HovL[p])
            call Sel_Quitar(Sel_Mar[p])
            set Sel_Ret[p] = null
            set Sel_Hov[p] = null
            set Sel_HovL[p] = null
            set Sel_Mar[p] = null
        endif
        if Sel_Heroe[p] != null then
            call SetUnitFacing(Sel_Heroe[p], bj_RADTODEG * Atan2(Sel_EY + 1250. - GetUnitY(Sel_Heroe[p]), Sel_CX - GetUnitX(Sel_Heroe[p])))
            call SetUnitAnimation(Sel_Heroe[p], "walk")
        endif
        set p = p + 1
    endloop
    set p = 0
    loop
        exitwhen p > 15
        call DestroyTextTag(Sel_Tx[p])
        set Sel_Tx[p] = null
        set p = p + 1
    endloop
    call RemoveUnit(Sel_Pant)
    call RemoveUnit(Sel_Marco)
    set Sel_Pant = null
    set Sel_Marco = null
    set Sel_Saliendo = true
    set Sel_SalN = 0
    set Sel_SalT = CreateTimer()
    call TimerStart(Sel_SalT, 0.03, true, function Sel_Salir)
endfunction''')

# Sel_Salir y Sel_Fin, antes de Sel_Cerrar.
cambia('''function Sel_Cerrar takes nothing returns nothing
''', '''// v33y: lo que quedaba del final de Sel_Cerrar, tras el fundido a negro.
function Sel_Fin takes nothing returns nothing
    local integer p = 0
    call DestroyTimer(GetExpiredTimer())
    set Sel_Saliendo = false
    call PauseTimer(Sel_CamT)
    loop
        exitwhen p > 11
        if Sel_Heroe[p] != null then
            call DestroyEffect(Sel_Luz[p])
            set Sel_Luz[p] = null
            call RemoveUnit(Sel_Heroe[p])
            set Sel_Heroe[p] = null
        endif
        if Sel_Ped[p] != null then
            call DestroyEffect(Sel_Ped[p])
            set Sel_Ped[p] = null
        endif
        if Sel_Vis[p] != null then
            call DestroyFogModifier(Sel_Vis[p])
            set Sel_Vis[p] = null
        endif
        set p = p + 1
    endloop
    call RemoveUnit(Sel_Fondo)
    call RemoveUnit(Sel_Nebula)
    call RemoveUnit(Sel_Portal)
    call RemoveUnit(Sel_Ancla)
    call DestroyEffect(Sel_Suelo)
    set Sel_Fondo = null
    set Sel_Nebula = null
    set Sel_Portal = null
    set Sel_Ancla = null
    set Sel_Suelo = null
    call SetFloatGameState(GAME_STATE_TIME_OF_DAY, Sel_Hora)
    call SuspendTimeOfDay(false)
    // v33s: a la partida desde negro, como entraba v32z.
    call Title_Black(255, 255, 0)
    call TimerStart(CreateTimer(), 0., false, function Inicio_Entrar)
endfunction

// v33y: cada 0,03 s, los personajes que quedan avanzan 10,5 (350/s) hacia el centro del portal; al llegar se ocultan.
// Con todos dentro (o a los 3,9 s), fundido a negro de 0,6 s y Sel_Fin.
function Sel_Salir takes nothing returns nothing
    local integer p = 0
    local integer n = 0
    local real x
    local real y
    local real dx
    local real dy
    local real d
    set Sel_SalN = Sel_SalN + 1
    loop
        exitwhen p > 11
        if Sel_Heroe[p] != null and not IsUnitHidden(Sel_Heroe[p]) then
            set x = GetUnitX(Sel_Heroe[p])
            set y = GetUnitY(Sel_Heroe[p])
            set dx = Sel_CX - x
            set dy = Sel_EY + 1250. - y
            set d = SquareRoot(dx * dx + dy * dy)
            if d <= 10.5 then
                call SetUnitX(Sel_Heroe[p], Sel_CX)
                call SetUnitY(Sel_Heroe[p], Sel_EY + 1250.)
                call DestroyEffect(Sel_Luz[p])
                set Sel_Luz[p] = null
                call ShowUnit(Sel_Heroe[p], false)
            else
                call SetUnitX(Sel_Heroe[p], x + dx * 10.5 / d)
                call SetUnitY(Sel_Heroe[p], y + dy * 10.5 / d)
                set n = n + 1
            endif
        endif
        set p = p + 1
    endloop
    if n == 0 or Sel_SalN >= 130 then
        call PauseTimer(Sel_SalT)
        call DestroyTimer(Sel_SalT)
        set Sel_SalT = null
        call Title_Black(0, 255, 0.6)
        call TimerStart(CreateTimer(), 0.7, false, function Sel_Fin)
    endif
endfunction

function Sel_Cerrar takes nothing returns nothing
''')

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v33y: suelo negro, nebulosa, portal y salida por el portal')
