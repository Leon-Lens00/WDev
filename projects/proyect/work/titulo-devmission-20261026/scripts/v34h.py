#!/usr/bin/env python3
r"""v34h (08/12/2026), sobre v34g (Leon: «quedó bien»). El suelo negro vuelve abajo: se usa otra vez el SelSuelo.mdx
de v34c, en el terreno (hacer-v34h.sh). Fuera el aro rosa (SelPedestal) bajo cada personaje. Los personajes cruzan el
portal 1,8 veces más rápido: 19 por tick (630/s), su Walk a 1,8 y repetida a su duración / 1,8; tope 75 ticks (antes
130) y acercamiento de la cámara en 45 ticks (antes 80).
Con --prueba8 (variante v34h-8, sólo para ver la selección con 8): los huecos 0-7 vacíos también tienen personaje, el
de su número (Tauren, Cairne, Ivan, Fénix, Invoker, Soldado, Lob, Yetix), ya LISTO; no juegan, no reciben héroe y no
cuentan para «todos listos».
Uso: v34h.py ENTRADA_V34G.j SALIDA.j [--prueba8]
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v34g:' in src and 'v34h:' not in src
prueba8 = sys.argv[3:] == ['--prueba8']
assert sys.argv[3:] in ([], ['--prueba8'])
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


cambia('''            set Sel_Ped[p] = AddSpecialEffect("war3mapImported\\\\SelPedestal.mdx", Sel_PX(Sel_SlotPX(Sel_Slot[p]), 950.), Sel_EY + 950.)
''', '''            // v34h: sin el aro rosa bajo el personaje (Leon).
''')
cambia('''    set f = RMinBJ(1., Sel_SalN / 80.)
''', '''    // v34h: más rápido (Leon): acercamiento en 45 ticks, paso 19 (630/s), Walk a 1,8, tope 75 ticks.
    set f = RMinBJ(1., Sel_SalN / 45.)
''')
cambia('''            if d <= 10.5 or Sel_SalN >= 130 then
''', '''            if d <= 19. or Sel_SalN >= 75 then
''')
cambia('''                call SetUnitX(Sel_Heroe[p], x + dx * 10.5 / d)
                call SetUnitY(Sel_Heroe[p], y + dy * 10.5 / d)
                set k = Sel_Tipo(Sel_Heroe[p])
                if ModuloInteger(Sel_SalN, Sel_WalkN[k]) == 0 then
''', '''                call SetUnitX(Sel_Heroe[p], x + dx * 19. / d)
                call SetUnitY(Sel_Heroe[p], y + dy * 19. / d)
                set k = Sel_Tipo(Sel_Heroe[p])
                if ModuloInteger(Sel_SalN, R2I(Sel_WalkN[k] / 1.8 + 0.5)) == 0 then
''')
cambia('''            call SetUnitAnimationByIndex(Sel_Heroe[p], Sel_WalkI[Sel_Tipo(Sel_Heroe[p])])
        endif
''', '''            call SetUnitAnimationByIndex(Sel_Heroe[p], Sel_WalkI[Sel_Tipo(Sel_Heroe[p])])
            // v34h: al ritmo del paso (1,8 veces más rápido).
            call SetUnitTimeScale(Sel_Heroe[p], 1.8)
        endif
''')
if prueba8:
    cambia('''        if p < 8 and GetPlayerController(Player(p)) == MAP_CONTROL_USER and GetPlayerSlotState(Player(p)) == PLAYER_SLOT_STATE_PLAYING then
            set Sel_Jug[p] = true
''', '''        // v34h-8 (prueba): los 8 huecos en la selección.
        if p < 8 then
            set Sel_Jug[p] = true
''')
    cambia('''    set Sel_On = true
    call Sel_Fijos()
''', '''    // v34h-8 (prueba): los huecos vacíos con el personaje de su número, ya LISTO (no juegan: sin héroe).
    set p = 0
    loop
        exitwhen p > 7
        if Sel_Jug[p] and not (GetPlayerController(Player(p)) == MAP_CONTROL_USER and GetPlayerSlotState(Player(p)) == PLAYER_SLOT_STATE_PLAYING) then
            set Sel_Pick[p] = p
            set Sel_Listo[p] = true
            call Sel_PonHeroe(p)
        endif
        set p = p + 1
    endloop
    set Sel_On = true
    call Sel_Fijos()
''')

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v34h' + ('-8 (prueba de 8 huecos)' if prueba8 else '') + ': suelo abajo, sin aro, paso más rápido')
