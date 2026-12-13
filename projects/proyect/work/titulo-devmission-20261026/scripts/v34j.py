#!/usr/bin/env python3
"""v34j (08/12/2026), sobre v34i (y v34i-8), pedidos de Leon:
- Bajo cada personaje ya no va el nombre del jugador: sólo «LISTO», en gris hasta fijarlo y luego del color del jugador.
- Entrada de la selección: todo negro; a los 0,45 s nace el portal (Birth completa, 9,3 s) con el sonido del juego
  (ShimmeringPortalBirth.wav); al quedar en Stand entra la interfaz en 0,6 s: el cuadro del retrato desde la
  izquierda, la barra de personajes (y los LISTO) desde abajo, el reloj y el logo desde arriba. El reloj de la
  selección empieza entonces. Al cerrar, la interfaz sale igual al revés (0,54 s) antes de caminar al portal.
  El panel va en tres modelos (SelPantI, SelPantA, SelPantR: unidades 'usP1'-'usP3'); las piezas y los textos
  guardan su sitio (Sel_MoverD, Sel_TxRe) y Sel_Desliz los recoloca con el desplazamiento de su grupo.
- Nebulosa del menú más pequeña: capas más juntas en profundidad (SelNebula.mdx, scripts/nebula_v34j.py) y escala
  2,23 (antes 2,8): la capa de delante ocupa 1,09 pantallas (antes 1,37) y la del fondo sigue cubriéndola.
- Aparición del menú como el vídeo de Leon (recording_2026-12-08_00.31.53): los 12 huecos oscuros ('XMva'); cada
  0,0825 s uno al azar se pone blanco ('XMbl') con el sonido del vídeo (MenAparece.wav) y a los 0,11 s muestra su
  icono; tras el último, destello blanco, la esfera con su efecto (Men_Efecto) y los textos; sólo entonces se elige.
Con --prueba8 se aplica sobre el j de v34i-8 (los personajes de prueba se ocultan hasta que entra la interfaz).
Uso: v34j.py ENTRADA_V34I.j SALIDA.j [--prueba8]
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v34i:' in src and 'v34j:' not in src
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


# --- globales ---
cambia('''    unit Sel_Marco = null
''', '''    unit Sel_Marco = null
    // v34j: entrada con el portal y la interfaz deslizándose; aparición del menú.
    unit Sel_PantI = null
    unit Sel_PantA = null
    unit Sel_PantR = null
    boolean Sel_Intro = false
    integer Sel_IntroN = 0
    timer Sel_IntroT = null
    real Sel_DesI = 0.
    real Sel_DesA = 0.
    real Sel_DesR = 0.
    real array Sel_TxX
    real array Sel_TxY
    real array Sel_TxS
    integer array Sel_TxN
    integer Men_ApN = 0
    integer array Men_ApOrd
    integer array Men_ApT
    integer array Men_ApK
    timer Men_ApTim = null
    sound Men_ApSnd = null
''')

# --- piezas y textos con su sitio guardado ---
cambia('''function Sel_Pieza takes integer kind, real px, real py, real w, real h, real r, integer tex, integer p returns unit
    local unit u = Title_Pic(kind, px, py, w, h, r, tex)
    call SaveInteger(UI_HT, 4, GetHandleId(u), p + 1)
    call Sel_Mover(u, px, py, r)
''', '''// v34j: pieza de la interfaz de la selección: guarda su sitio y aplica el desplazamiento de su grupo (izquierda:
// retrato, px <= 420; abajo: barra, py >= 600; arriba: reloj, py <= 200).
function Sel_MoverD takes unit u, real px, real py, real r returns nothing
    local integer h = GetHandleId(u)
    call SaveReal(Sel_HT, h, 20, px)
    call SaveReal(Sel_HT, h, 21, py)
    call SaveReal(Sel_HT, h, 22, r)
    if px <= 420. then
        set px = px + Sel_DesI
    elseif py >= 600. then
        set py = py + Sel_DesA
    elseif py <= 200. then
        set py = py + Sel_DesR
    endif
    call Sel_Mover(u, px, py, r)
endfunction

function Sel_ReMover takes unit u returns nothing
    local integer h = GetHandleId(u)
    if u != null and HaveSavedReal(Sel_HT, h, 22) then
        call Sel_MoverD(u, LoadReal(Sel_HT, h, 20), LoadReal(Sel_HT, h, 21), LoadReal(Sel_HT, h, 22))
    endif
endfunction

function Sel_Pieza takes integer kind, real px, real py, real w, real h, real r, integer tex, integer p returns unit
    local unit u = Title_Pic(kind, px, py, w, h, r, tex)
    call SaveInteger(UI_HT, 4, GetHandleId(u), p + 1)
    call Sel_MoverD(u, px, py, r)
''')
cambia('''function Sel_TxPon takes integer i, string s, real size, real px, real py, integer n returns nothing
    local real w = n * 0.43 * size * 1080.
    call SetTextTagText(Sel_Tx[i], s, size * Sel_TxF)
    call SetTextTagPos(Sel_Tx[i], Sel_PX(px - w / 2. + 150. * size, 150.), Sel_EY + 150., Sel_PZ(py + 0.75 * 1080. * size, 150.) - Sel_GZ)
endfunction
''', '''// v34j: el texto i en su sitio guardado, con el desplazamiento de su grupo (como Sel_MoverD; fuera de la
// selección los desplazamientos son 0).
function Sel_TxRe takes integer i returns nothing
    local real size = Sel_TxS[i]
    local real px = Sel_TxX[i]
    local real py = Sel_TxY[i]
    local real w = Sel_TxN[i] * 0.43 * size * 1080.
    if px <= 420. then
        set px = px + Sel_DesI
    elseif py >= 600. then
        set py = py + Sel_DesA
    elseif py <= 200. then
        set py = py + Sel_DesR
    endif
    call SetTextTagPos(Sel_Tx[i], Sel_PX(px - w / 2. + 150. * size, 150.), Sel_EY + 150., Sel_PZ(py + 0.75 * 1080. * size, 150.) - Sel_GZ)
endfunction

function Sel_TxPon takes integer i, string s, real size, real px, real py, integer n returns nothing
    set Sel_TxX[i] = px
    set Sel_TxY[i] = py
    set Sel_TxS[i] = size
    set Sel_TxN[i] = n
    call SetTextTagText(Sel_Tx[i], s, size * Sel_TxF)
    call Sel_TxRe(i)
endfunction
''')
cambia('''    call Sel_Mover(Sel_RetU[p], 215., 320., 140.)
''', '''    call Sel_MoverD(Sel_RetU[p], 215., 320., 140.)
''')
cambia('''    call Sel_Mover(Sel_Mar[p], Sel_CeldaPX(k), 755., 125.)
''', '''    call Sel_MoverD(Sel_Mar[p], Sel_CeldaPX(k), 755., 125.)
''')
cambia('''        call Sel_Mover(Sel_Hov[p], Sel_CeldaPX(c), 755., 120.)
''', '''        call Sel_MoverD(Sel_Hov[p], Sel_CeldaPX(c), 755., 120.)
''')

# --- LISTO en gris o del color del jugador ---
cambia('''function Sel_NomPon takes integer p returns nothing
    local string s = Sel_Color(p) + GetPlayerName(Player(p)) + "|r"
    local integer n = StringLength(GetPlayerName(Player(p)))
    if Sel_Listo[p] then
        set s = s + " |cff40ff60LISTO|r"
        set n = n + 6
    endif
    call Sel_TxPon(8 + Sel_Slot[p], s, 0.018, Sel_SlotPX(Sel_Slot[p]), 615., n)
endfunction
''', '''function Sel_NomPon takes integer p returns nothing
    // v34j: sin el nombre del jugador (Leon): «LISTO» en gris hasta fijarlo, luego de su color.
    local string s = "|cff8a8a8aLISTO|r"
    if Sel_Listo[p] then
        set s = Sel_Color(p) + "LISTO|r"
    endif
    call Sel_TxPon(8 + Sel_Slot[p], s, 0.018, Sel_SlotPX(Sel_Slot[p]), 615., 5)
endfunction
''')

# --- sin clics ni señalar durante la entrada ---
cambia('''    if not Sel_On or Sel_Cerrado then
        return
    endif
    if Sel_Listo[p] then
''', '''    if not Sel_On or Sel_Intro or Sel_Cerrado then
        return
    endif
    if Sel_Listo[p] then
''')
cambia('''    if not Sel_On or Sel_Enc[p] == c + 1 then
''', '''    if not Sel_On or Sel_Intro or Sel_Enc[p] == c + 1 then
''')

# --- Sel_Cerrar: la interfaz sale antes de quitarla ---
a = src.index('function Sel_Cerrar takes nothing returns nothing\n')
e = src.index('endfunction\n', a) + len('endfunction\n')
cerrar = src[a:e]
corte = '    // v33y: fuera la interfaz; los personajes miran al portal y caminan hasta él (Sel_Salir, luego Sel_Fin).\n    call Hero_StopVoices()\n'
assert cerrar.count(U(corte)) == 1
cabeza, cola = cerrar.split(U(corte))
q = '''    call RemoveUnit(Sel_Pant)
    call RemoveUnit(Sel_Marco)
    set Sel_Pant = null
'''
assert cola.count(q) == 1
cola = cola.replace(q, U('''    call RemoveUnit(Sel_Pant)
    call RemoveUnit(Sel_Marco)
    call RemoveUnit(Sel_PantI)
    call RemoveUnit(Sel_PantA)
    call RemoveUnit(Sel_PantR)
    set Sel_PantI = null
    set Sel_PantA = null
    set Sel_PantR = null
    set Sel_Pant = null
'''))
nuevo = U('''// v34j: recoloca la interfaz de la selección con los desplazamientos de cada grupo (entrada y salida).
function Sel_Desliz takes nothing returns nothing
    local integer p = 0
    call Sel_Mover(Sel_PantI, 961. + Sel_DesI, 432.323669, 150.)
    call Sel_Mover(Sel_PantA, 961., 432.323669 + Sel_DesA, 150.)
    call Sel_Mover(Sel_PantR, 961., 432.323669 + Sel_DesR, 150.)
    if Sel_Marco != null then
        call Sel_Mover(Sel_Marco, 961. + Sel_DesI, 432.323669, Sel_MarcoD)
    endif
    loop
        exitwhen p > 15
        if p < 12 then
            call Sel_ReMover(Sel_RetU[p])
            call Sel_ReMover(Sel_Mar[p])
            call Sel_ReMover(Sel_Hov[p])
            call Sel_ReMover(Sel_HovL[p])
        endif
        if Sel_TxN[p] > 0 and Sel_Tx[p] != null then
            call Sel_TxRe(p)
        endif
        set p = p + 1
    endloop
endfunction

// v34j: lo que antes hacía Sel_Cerrar tras elegir por los que faltaban (ya con la interfaz fuera de la pantalla).
function Sel_Cerrar2 takes nothing returns nothing
    local integer p = 0
''') + cola + U('''
// v34j: la interfaz sale al revés de como entró (18 ticks, acelerando) y luego Sel_Cerrar2.
function Sel_SaleTic takes nothing returns nothing
    local real f
    set Sel_IntroN = Sel_IntroN + 1
    set f = RMinBJ(1., Sel_IntroN / 18.)
    set f = f * f * f
    set Sel_DesI = -620. * f
    set Sel_DesA = 520. * f
    set Sel_DesR = -300. * f
    call Sel_Desliz()
    if Sel_IntroN >= 18 then
        call PauseTimer(Sel_IntroT)
        call DestroyTimer(Sel_IntroT)
        set Sel_IntroT = null
        set Sel_DesI = 0.
        set Sel_DesA = 0.
        set Sel_DesR = 0.
        call Sel_Cerrar2()
    endif
endfunction

''') + cabeza + U('''    call Hero_StopVoices()
    // v34j: sin señalar; la interfaz sale (Sel_SaleTic) y después se quita y caminan al portal (Sel_Cerrar2).
    set p = 0
    loop
        exitwhen p > 7
        if Sel_Hov[p] != null then
            call Title_Show(Sel_Hov[p], false)
            call Title_Show(Sel_HovL[p], false)
        endif
        set p = p + 1
    endloop
    set Sel_IntroN = 0
    if Sel_IntroT != null then
        call DestroyTimer(Sel_IntroT)
    endif
    set Sel_Intro = false
    set Sel_IntroT = CreateTimer()
    call TimerStart(Sel_IntroT, 0.03, true, function Sel_SaleTic)
endfunction
''')
src = src[:a] + nuevo + src[e:]

# --- entrada: el portal nace en lo negro, luego entra la interfaz ---
cambia('''function Sel_Abrir takes nothing returns nothing
''', '''// v34j: entrada de la selección (ticks de 0,03 s): a los 15 nace el portal con su sonido; la Birth dura 9,3 s
// (310 ticks); de 326 a 345 entra la interfaz (desacelerando); entonces se puede elegir y corre el reloj.
function Sel_IntroTic takes nothing returns nothing
    local real f
    local integer p = 0
    local sound snd
    set Sel_IntroN = Sel_IntroN + 1
    if Sel_IntroN == 15 then
        call DisplayCineFilter(false)
        set Sel_Portal = Sel_Modelo('usG0', 1650.)
        // v34g: a 760, sobre el suelo en alto (la altura del menú). v34a: 1,45 (arco a ~45 px del borde de arriba).
        call SetUnitFlyHeight(Sel_Portal, 760., 0.)
        call Esc_Pon(Sel_Portal, 1.45, 1.45, 1.45)
        call SetUnitAnimation(Sel_Portal, "birth")
        call QueueUnitAnimation(Sel_Portal, "stand")
        set snd = CreateSound("Sound\\\\Ambient\\\\DoodadEffects\\\\ShimmeringPortalBirth.wav", false, false, false, 10, 10, "DefaultEAXON")
        call SetSoundDuration(snd, 8529)
        call SetSoundChannel(snd, 0)
        call SetSoundVolume(snd, 127)
        call StartSound(snd)
        call KillSoundWhenDone(snd)
        set snd = null
    elseif Sel_IntroN > 325 then
        if Sel_IntroN == 326 then
            loop
                exitwhen p > 11
                if Sel_Heroe[p] != null then
                    call ShowUnit(Sel_Heroe[p], true)
                endif
                set p = p + 1
            endloop
        endif
        set f = 1. - RMinBJ(1., (Sel_IntroN - 325) / 20.)
        set f = f * f * f
        set Sel_DesI = -620. * f
        set Sel_DesA = 520. * f
        set Sel_DesR = -300. * f
        call Sel_Desliz()
        if Sel_IntroN >= 345 then
            call PauseTimer(Sel_IntroT)
            call DestroyTimer(Sel_IntroT)
            set Sel_IntroT = null
            set Sel_Intro = false
            call TimerStart(Sel_RelojT, 1., true, function Sel_Tic)
        endif
    endif
endfunction

function Sel_Abrir takes nothing returns nothing
''')
cambia('''    set Sel_HT = InitHashtable()
    set Sel_Id[0] = 'h005'
''', '''    set Sel_HT = InitHashtable()
    // v34j: la interfaz empieza fuera de la pantalla (entra al abrirse el portal: Sel_IntroTic).
    set Sel_Intro = true
    set Sel_DesI = -620.
    set Sel_DesA = 520.
    set Sel_DesR = -300.
    set Sel_Id[0] = 'h005'
''')
cambia('''    // v33s: fuera el negro con el que arranca el mapa (Title_Black en main).
    call DisplayCineFilter(false)
''', '''    // v33s: fuera el negro con el que arranca el mapa (Title_Black en main). v34j: sigue negro hasta el portal
    // (Sel_IntroTic).
''')
cambia('''    set Sel_Pant = Sel_Modelo('usP0', 150.)
''', '''    // v34j: el panel en tres piezas para deslizarlas (cuadro del retrato, barra de abajo, reloj y logo).
    set Sel_PantI = Sel_Modelo('usP1', 150.)
    set Sel_PantA = Sel_Modelo('usP2', 150.)
    set Sel_PantR = Sel_Modelo('usP3', 150.)
''')
cambia('''    set Sel_Portal = Sel_Modelo('usG0', 1650.)
    // v34g: a 760, sobre el suelo en alto (la altura del menú).
    call SetUnitFlyHeight(Sel_Portal, 760., 0.)
    // v34a: 1,45 (arco a ~45 px del borde de arriba).
    call Esc_Pon(Sel_Portal, 1.45, 1.45, 1.45)
    call SetUnitAnimation(Sel_Portal, "birth")
    call QueueUnitAnimation(Sel_Portal, "stand")
    // v33v: marco doble''', '''    // v34j: el portal nace después, en lo negro (Sel_IntroTic).
    // v33v: marco doble''')
cambia('''    set Sel_On = true
    call Sel_Fijos()
''', '''    set Sel_On = true
    call Sel_Fijos()
    call Sel_Desliz()
    // v34j: los personajes ya puestos (prueba de 8) no se ven hasta que entra la interfaz.
    set p = 0
    loop
        exitwhen p > 11
        if Sel_Heroe[p] != null then
            call ShowUnit(Sel_Heroe[p], false)
        endif
        set p = p + 1
    endloop
    // v34j: el sonido de las apariciones del menú, creado antes para que suene la primera vez.
    if Men_ApSnd == null then
        set Men_ApSnd = CreateSound("war3mapImported\\\\MenAparece.wav", false, false, false, 10, 10, "DefaultEAXON")
        call SetSoundDuration(Men_ApSnd, 84)
        call SetSoundChannel(Men_ApSnd, 0)
        call SetSoundVolume(Men_ApSnd, 110)
    endif
''')
cambia('''    set Sel_RelojT = CreateTimer()
    call TimerStart(Sel_RelojT, 1., true, function Sel_Tic)
    set Sel_FinT = CreateTimer()
''', '''    // v34j: el reloj corre cuando entra la interfaz (Sel_IntroTic).
    set Sel_RelojT = CreateTimer()
    set Sel_IntroN = 0
    set Sel_IntroT = CreateTimer()
    call TimerStart(Sel_IntroT, 0.03, true, function Sel_IntroTic)
    set Sel_FinT = CreateTimer()
''')

# --- menú: nebulosa y aparición ---
cambia('''        call Esc_Pon(Sel_Nebula, 2.8, 2.8, 2.8)
''', '''        // v34j: capas más juntas (SelNebula.mdx) y 2,23: la de delante ocupa 1,09 pantallas (con 2,8, 1,37).
        call Esc_Pon(Sel_Nebula, 2.23, 2.23, 2.23)
''')
cambia('''function Men_Mostrar takes nothing returns nothing
    local integer i = 0
    local integer k
    local real s
''', '''// v34j: tras el último escenario: destello blanco, la esfera con su efecto y los textos; desde aquí se elige.
function Men_ApFin takes nothing returns nothing
    local real s
    call SetCineFilterTexture("ReplaceableTextures\\\\CameraMasks\\\\White_mask.blp")
    call SetCineFilterBlendMode(BLEND_MODE_BLEND)
    call SetCineFilterTexMapFlags(TEXMAP_FLAG_NONE)
    call SetCineFilterStartUV(0, 0, 1, 1)
    call SetCineFilterEndUV(0, 0, 1, 1)
    call SetCineFilterStartColor(255, 255, 255, 210)
    call SetCineFilterEndColor(255, 255, 255, 0)
    call SetCineFilterDuration(0.5)
    call DisplayCineFilter(true)
    // La esfera de la antigua selección de jefes (Boss_Efectos) sobre el portal. v34b: 390 px; v34i: 480 px.
    set Men_Esfera = Sel_Modelo('ubs0', 2000.)
    set s = 480. * (0.544 / 718.18930543) * 2000. / (2. * 78.54)
    call Esc_Pon(Men_Esfera, s, s, s)
    call Men_Efecto()
    call Men_Pistas()
    call Men_Textos()
    call Men_Nombre(-1)
    set Men_On = true
    call TimerStart(Men_RelojT, 1., true, function Men_Tic)
endfunction

// v34j: aparición de los escenarios como el vídeo de Leon: cada 3 ticks (0,0825 s) uno al azar se pone blanco con
// el sonido; 4 ticks después, su icono. Tras el último (tick 33, icono en 37), Men_ApFin en el 42.
function Men_ApTic takes nothing returns nothing
    local integer n
    local integer i
    set Men_ApN = Men_ApN + 1
    set n = Men_ApN
    if n >= 0 and n < 36 and ModuloInteger(n, 3) == 0 then
        set i = Men_ApOrd[n / 3]
        call Title_Skin(Men_Hex[i], 'XMbl')
        set Men_ApT[i] = n + 4
        call StopSound(Men_ApSnd, false, false)
        call StartSound(Men_ApSnd)
    endif
    set i = 0
    loop
        exitwhen i > 11
        if Men_ApT[i] == n then
            call Title_Skin(Men_Hex[i], Men_ApK[i])
        endif
        set i = i + 1
    endloop
    if n >= 42 then
        call PauseTimer(Men_ApTim)
        call Men_ApFin()
    endif
endfunction

function Men_Mostrar takes nothing returns nothing
    local integer i = 0
    local integer k
    local integer j
    local real s
''')
cambia('''        set Men_Hex[i] = Title_Pic('uidb', Men_PX[i], Men_PY[i], 170., 170., 400., k)
        call Sel_Mover(Men_Hex[i], Men_PX[i], Men_PY[i], 400.)
        set i = i + 1
    endloop
''', '''        // v34j: empiezan como huecos oscuros; Men_ApTic les pone el blanco y luego su icono (Men_ApK).
        set Men_ApK[i] = k
        set Men_ApT[i] = -100
        set Men_ApOrd[i] = i
        set Men_Hex[i] = Title_Pic('uidb', Men_PX[i], Men_PY[i], 170., 170., 400., 'XMva')
        call Sel_Mover(Men_Hex[i], Men_PX[i], Men_PY[i], 400.)
        set i = i + 1
    endloop
    // v34j: orden al azar (todos los clientes igual: código sincronizado).
    set i = 11
    loop
        exitwhen i < 1
        set k = GetRandomInt(0, i)
        set j = Men_ApOrd[i]
        set Men_ApOrd[i] = Men_ApOrd[k]
        set Men_ApOrd[k] = j
        set i = i - 1
    endloop
''')
cambia('''    set Men_Esfera = Sel_Modelo('ubs0', 2000.)
    // v34b: 390 px (v34a 300). v34i: 480 px.
    set s = 480. * (0.544 / 718.18930543) * 2000. / (2. * 78.54)
    call Esc_Pon(Men_Esfera, s, s, s)
    call SetUnitAnimation(Men_Esfera, "birth")
    call QueueUnitAnimation(Men_Esfera, "stand")
    set i = 0
''', '''    // v34j: la esfera sale tras la aparición de los escenarios (Men_ApFin).
    set i = 0
''')
cambia('''        call SetTextTagVisibility(Sel_Tx[i], true)
        set i = i + 1
    endloop
    call Men_Pistas()
    call Men_Textos()
    call Men_Nombre(-1)
    set Men_On = true
    call TimerStart(Men_RelojT, 1., true, function Men_Tic)
endfunction
''', '''        call SetTextTagVisibility(Sel_Tx[i], true)
        set i = i + 1
    endloop
    // v34j: textos, esfera y elegir tras la aparición (Men_ApTic, Men_ApFin); entre mapas, tras el fundido de negro.
    if Men_ApSnd == null then
        set Men_ApSnd = CreateSound("war3mapImported\\\\MenAparece.wav", false, false, false, 10, 10, "DefaultEAXON")
        call SetSoundDuration(Men_ApSnd, 84)
        call SetSoundChannel(Men_ApSnd, 0)
        call SetSoundVolume(Men_ApSnd, 110)
    endif
    set Men_ApN = -5
    if not Men_Primera then
        set Men_ApN = -25
    endif
    if Men_ApTim == null then
        set Men_ApTim = CreateTimer()
    endif
    call TimerStart(Men_ApTim, 0.0275, true, function Men_ApTic)
endfunction
''')

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v34j%s: hecho' % ('-8' if prueba8 else ''))
