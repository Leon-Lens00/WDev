#!/usr/bin/env python3
r"""v34e (07/12/2026), sobre v34d (Leon: la esfera debe hacer su efecto al elegir un mundo, como la antigua selección
de jefes, con sus efectos y sonido). Men_Elegir hace lo de Boss_Efectos/Boss_Pick: sonido SecodIntoEfect (volumen 41,
para todos), nacimiento de la esfera, rayo ('ubs1', velocidad 2) y llamarada ('ubs2', 0,85) al momento y chispas
('ubs3', 1,5) a 0,6 s, en las proporciones de entonces (esfera 5,5 : rayo 5 : llamarada 2 : chispas 5). El fundido a
negro espera 1,4 s (antes 1,0) para que se vean. Las chispas, sus texturas y el sonido vuelven del v32m (hacer-v34e.sh).
Uso: v34e.py ENTRADA_V34D.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v34d:' in src and 'v34e:' not in src
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


cambia('''    unit Men_Esfera = null
''', '''    unit Men_Esfera = null
    // v34e: los efectos de elegir mundo y su sonido.
    unit Men_Rayo = null
    unit Men_Llama = null
    unit Men_Chispa = null
    sound Men_Snd = null
''')
cambia('''    call RemoveUnit(Men_Esfera)
    set Men_Hov = null
''', '''    call RemoveUnit(Men_Esfera)
    // v34e: los efectos de elegir.
    call RemoveUnit(Men_Rayo)
    call RemoveUnit(Men_Llama)
    call RemoveUnit(Men_Chispa)
    set Men_Rayo = null
    set Men_Llama = null
    set Men_Chispa = null
    set Men_Hov = null
''')
cambia('''function Men_Elegir takes integer e returns nothing
''', '''// v34e: un efecto de elegir con la esfera (escala de la esfera s × f, velocidad v).
function Men_Fx takes integer id, real f, real v returns unit
    local real s = 390. * (0.544 / 718.18930543) * 2000. / (2. * 78.54)
    local unit u = Sel_Modelo(id, 2000.)
    call Esc_Pon(u, s * f, s * f, s * f)
    call SetUnitTimeScale(u, v)
    set bj_lastCreatedUnit = u
    set u = null
    return bj_lastCreatedUnit
endfunction

// v34e: las chispas, 0,6 s después (Boss_Tick de la antigua selección).
function Men_Chispas takes nothing returns nothing
    call DestroyTimer(GetExpiredTimer())
    if Men_Esfera != null and Men_Chispa == null then
        set Men_Chispa = Men_Fx('ubs3', 5. / 5.5, 1.5)
    endif
endfunction

function Men_Elegir takes integer e returns nothing
''')
cambia('''    call SetUnitAnimation(Men_Esfera, "birth")
    call QueueUnitAnimation(Men_Esfera, "stand")
    call TimerStart(CreateTimer(), 1.0, false, function Men_Negro)
''', '''    call SetUnitAnimation(Men_Esfera, "birth")
    call QueueUnitAnimation(Men_Esfera, "stand")
    // v34e: lo de la antigua selección de jefes (Boss_Pick, Boss_Efectos): sonido, rayo y llamarada; chispas a 0,6 s.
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
''')

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v34e: efectos y sonido al elegir mundo')
