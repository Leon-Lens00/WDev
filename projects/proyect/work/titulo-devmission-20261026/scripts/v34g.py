#!/usr/bin/env python3
r"""v34g (08/12/2026), sobre v34f (Leon): en lugar de subir portal y cámara, la selección ya está en alto. Los
personajes vuelan a 760 (Fénix 890), el suelo, los aros y las placas de clic están 760 más arriba (seleccion_v34g.py) y
el ojo de la selección a 877. El portal está a 760 desde el principio, como en el menú. Al entrar todos sólo hay
alejamiento: la cámara va de 700 a 1280 y de 877 a 1117 (el centro del portal en el menú) mientras el portal crece de
1,45 a 1,70; ya no hay vuelo. Los efectos de la antigua selección de jefes (sonido, rayo, llamarada y chispas) salen
al posar el puntero sobre un escenario (preselección), no al elegir. Rayo, llamarada y chispas están girados para
la cámara horizontal ('usB1-3', objetos_v34g.py).
Uso: v34g.py ENTRADA_V34F.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v34f:' in src and 'v34g:' not in src
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


# Globales.
cambia('''    real Men_G = 0.
''', '''    real Men_G = 0.
    // v34g: la altura de la cámara al empezar el alejamiento y el reloj de las chispas.
    real Men_Z0 = 0.
    timer Men_ChispaT = null
''')
# Selección en alto.
cambia('''    set Sel_EZ = Sel_GZ + 117.
    set Sel_CamD = 800.
    set Sel_CamZ = 117.
''', '''    // v34g: la selección 760 más arriba (el ojo a 877; el suelo, los aros y las placas también).
    set Sel_EZ = Sel_GZ + 877.
    set Sel_CamD = 800.
    set Sel_CamZ = 877.
''')
cambia('''    set Sel_Portal = Sel_Modelo('usG0', 1650.)
    call SetUnitFlyHeight(Sel_Portal, 0., 0.)
''', '''    set Sel_Portal = Sel_Modelo('usG0', 1650.)
    // v34g: a 760, sobre el suelo en alto (la altura del menú).
    call SetUnitFlyHeight(Sel_Portal, 760., 0.)
''')
cambia('''    // v33x: el Fénix (modelo de volador) en el aire.
    if k == 3 then
        call UnitAddAbility(Sel_Heroe[p], 'Amrf')
        call UnitRemoveAbility(Sel_Heroe[p], 'Amrf')
        call SetUnitFlyHeight(Sel_Heroe[p], 130., 0.)
    endif
''', '''    // v33x: el Fénix (modelo de volador) en el aire. v34g: todos sobre el suelo en alto (760; el Fénix 890).
    call UnitAddAbility(Sel_Heroe[p], 'Amrf')
    call UnitRemoveAbility(Sel_Heroe[p], 'Amrf')
    if k == 3 then
        call SetUnitFlyHeight(Sel_Heroe[p], 890., 0.)
    else
        call SetUnitFlyHeight(Sel_Heroe[p], 760., 0.)
    endif
''')
# Alejamiento sin vuelo.
a = src.index('function Men_Anim takes nothing returns nothing\n')
e = src.index('endfunction\n', src.index('function Men_Subir takes nothing returns nothing\n')) + len('endfunction\n')
src = src[:a] + U('''// v34g: sólo el alejamiento (25 ticks): distancia a 1280, cámara al centro del portal en el menú (1117), portal de
// 1,45 a 1,70 (a 760 desde la selección). Antes subían el portal y la cámara 766 (v33z-v34f).
function Men_Anim takes nothing returns nothing
    local real f
    local real g
    local real z
    set Men_T = Men_T + 1
    if Men_T <= 0 then
        return
    endif
    set f = Men_T / 25.
    set g = f * f * (3. - 2. * f)
    set Sel_CamD = Men_D0 + (1280. - Men_D0) * g
    set z = Men_Z0 + (1117. - Men_Z0) * g
    call Esc_Pon(Sel_Portal, 1.45 + 0.25 * g, 1.45 + 0.25 * g, 1.45 + 0.25 * g)
    call SetUnitFlyHeight(Sel_Fondo, z, RAbsBJ(z - Sel_CamZ) / 0.03)
    set Sel_CamZ = z
    if Men_T >= 25 then
        call PauseTimer(Men_AnimT)
        set Men_Fase = 0
        call Men_Mostrar()
    endif
endfunction

function Men_Subir takes nothing returns nothing
    set Men_Fase = 2
    set Men_T = -10
    set Men_D0 = Sel_CamD
    set Men_Z0 = Sel_CamZ
    if Men_AnimT == null then
        set Men_AnimT = CreateTimer()
    endif
    call TimerStart(Men_AnimT, 0.03, true, function Men_Anim)
endfunction
''') + src[e:]
# Efectos al preseleccionar, girados.
cambia('''function Men_Fx takes integer id, real f, real v returns unit
    local real s = 390. * (0.544 / 718.18930543) * 2000. / (2. * 78.54)
    local unit u = Sel_Modelo(id, 2000.)
''', '''function Men_Fx takes integer id, real f, real v returns unit
    local real s = 390. * (0.544 / 718.18930543) * 2000. / (2. * 78.54)
    local unit u
    // v34g: modelos girados +90° sobre X: miran a la cámara con orientación 0.
    set Sel_ModF = 0.
    set u = Sel_Modelo(id, 2000.)
    set Sel_ModF = 270.
''')
cambia('''    if Men_Esfera != null and Men_Chispa == null then
        set Men_Chispa = Men_Fx('ubs3', 5. / 5.5, 1.5)
    endif
endfunction
''', '''    if Men_Esfera != null and Men_Chispa == null then
        set Men_Chispa = Men_Fx('usB3', 5. / 5.5, 1.5)
    endif
endfunction

// v34g: al posar el puntero sobre un escenario (Men_Encima), lo de la antigua selección de jefes: sonido, esfera que
// nace, rayo y llamarada; chispas a 0,6 s (un solo reloj: se reinicia con cada escenario).
function Men_Efecto takes nothing returns nothing
    if Men_Snd == null then
        set Men_Snd = CreateSound("war3mapImported\\\\SecodIntoEfect.mp3", false, false, false, 10, 10, "DefaultEAXON")
        call SetSoundDuration(Men_Snd, 2808)
        call SetSoundChannel(Men_Snd, 0)
        call SetSoundVolume(Men_Snd, 41)
    endif
    call StopSound(Men_Snd, false, false)
    call StartSound(Men_Snd)
    call SetUnitAnimation(Men_Esfera, "birth")
    call QueueUnitAnimation(Men_Esfera, "stand")
    call RemoveUnit(Men_Rayo)
    call RemoveUnit(Men_Llama)
    call RemoveUnit(Men_Chispa)
    set Men_Chispa = null
    set Men_Rayo = Men_Fx('usB1', 5. / 5.5, 2.)
    set Men_Llama = Men_Fx('usB2', 2. / 5.5, 0.85)
    if Men_ChispaT == null then
        set Men_ChispaT = CreateTimer()
    endif
    call TimerStart(Men_ChispaT, 0.6, false, function Men_Chispas)
endfunction
''')
cambia('''// v34e: las chispas, 0,6 s después (Boss_Tick de la antigua selección).
function Men_Chispas takes nothing returns nothing
    call DestroyTimer(GetExpiredTimer())
''', '''// v34e: las chispas, 0,6 s después (Boss_Tick de la antigua selección). v34g: reloj fijo (Men_ChispaT).
function Men_Chispas takes nothing returns nothing
''')
cambia('''    // v34e: lo de la antigua selección de jefes (Boss_Pick, Boss_Efectos): sonido, rayo y llamarada; chispas a 0,6 s.
    if Men_Snd == null then
        set Men_Snd = CreateSound("war3mapImported\\\\SecodIntoEfect.mp3", false, false, false, 10, 10, "DefaultEAXON")
        call SetSoundDuration(Men_Snd, 2808)
        call SetSoundChannel(Men_Snd, 0)
        call SetSoundVolume(Men_Snd, 41)
    endif
    call StopSound(Men_Snd, false, false)
    call StartSound(Men_Snd)
    call RemoveUnit(Men_Rayo)
    call RemoveUnit(Men_Llama)
    call RemoveUnit(Men_Chispa)
    set Men_Chispa = null
    set Men_Rayo = Men_Fx('ubs1', 5. / 5.5, 2.)
    set Men_Llama = Men_Fx('ubs2', 2. / 5.5, 0.85)
    call TimerStart(CreateTimer(), 0.6, false, function Men_Chispas)
    // v34e: 1,4 s (antes 1,0) para que se vean.
    call TimerStart(CreateTimer(), 1.4, false, function Men_Negro)
''', '''    // v34g: los efectos salen al preseleccionar (Men_Efecto); al elegir, sólo la esfera y el fundido a 1,0 s.
    call TimerStart(CreateTimer(), 1.0, false, function Men_Negro)
''')
cambia('''    call Men_Nombre(c)
endfunction

function Men_Clic takes nothing returns nothing
''', '''    call Men_Nombre(c)
    // v34g: los efectos de la antigua selección de jefes al preseleccionar (la Torre, sólo con los 12 hechos).
    if c < 12 or Men_Hechos >= 12 then
        call Men_Efecto()
    endif
endfunction

function Men_Clic takes nothing returns nothing
''')
# Las chispas no deben salir tras cerrar el menú.
cambia('''    call RemoveUnit(Men_Chispa)
    set Men_Rayo = null
''', '''    call RemoveUnit(Men_Chispa)
    if Men_ChispaT != null then
        call PauseTimer(Men_ChispaT)
    endif
    set Men_Rayo = null
''')

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v34g: selección en alto, sólo alejamiento, efectos al preseleccionar y girados')
