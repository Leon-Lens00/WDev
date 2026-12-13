#!/usr/bin/env python3
"""v35l (09/12/2026), sobre v35k (y v35k-8, v35k-pistas). Leon aprueba: con varios jugadores, todos votan escenario y
marcan LISTO.
- Cada jugador tiene sus placas de hexágono (antes sólo el anfitrión) y su propio resalte al pasar el ratón; el nombre
  del escenario sale sólo en su pantalla. Los efectos de la esfera siguen al anfitrión.
- Clic en un hexágono = tu voto (se puede cambiar hasta marcar LISTO). Bajo cada hexágono, los números de quienes lo
  votaron con su color (textos Sel_Tx 6-18).
- Botón LISTO a la izquierda de TIENDA (Men_LisB, placa de la tienda tipo 22 en el menú, texto Sel_Tx 19).
  Arriba: «Listos N/M · vota un escenario».
- Todos listos: cuenta atrás de 5 s (si alguien lo quita, vuelve el tiempo que quedaba). Si no, al acabar el reloj.
- Gana el más votado; empate: el voto del anfitrión si está entre los empatados, si no al azar entre ellos. Sin votos:
  al azar como antes. Con los 12 hechos, la Torre.
Uso: v35l.py ENTRADA.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v35k:' in src and 'v35l' not in src and len(sys.argv) == 3


def r(a, b, n=1):
    global src
    if src.count(a) == 0 and src.count(a.encode('utf-8').decode('latin-1')) == n:
        a = a.encode('utf-8').decode('latin-1')
    assert src.count(a) == n, (src.count(a), a[:120])
    src = src.replace(a, b)


def u8(s):
    return s.encode('utf-8').decode('latin-1')


r('    integer Men_TrackDe = -1\n', u8('''    integer Men_TrackDe = -1
    // v35l: votos y LISTO de cada jugador; placas y resalte por jugador.
    integer array Men_Voto
    boolean array Men_Listo
    boolean array Men_TrHecho
    unit array Men_HovP
    unit Men_LisB = null
    integer Men_SegG = 0
    integer Men_LisP = 0
    integer Men_EncP = 0
'''))
# Textos: 20 en lugar de 6 (creación, ocultar al elegir y destruir).
r('''    loop
        exitwhen i > 5
        set Sel_Tx[i] = CreateTextTag()''', '''    loop
        exitwhen i > 19
        set Sel_Tx[i] = CreateTextTag()''')
r('''    loop
        exitwhen i > 5
        call SetTextTagVisibility(Sel_Tx[i], false)''', '''    loop
        exitwhen i > 19
        call SetTextTagVisibility(Sel_Tx[i], false)''')
r('''    loop
        exitwhen i > 5
        call DestroyTextTag(Sel_Tx[i])''', '''    loop
        exitwhen i > 19
        call DestroyTextTag(Sel_Tx[i])''')
# Texto de arriba: listos.
r('''    call Sel_TxPon(1, "|cff9aa8b8Elige|r " + Sel_Color(Men_Host) + s + "|r", 0.018, 300., 108., 6 + StringLength(s))
''', u8('''    // v35l: listos en lugar de «Elige <anfitrión>».
    set s = I2S(Men_ListosN()) + "/" + I2S(Men_JugN())
    call Sel_TxPon(1, "|cff9aa8b8Listos|r |cffd9edff" + s + "|r |cff9aa8b8· vota un escenario|r", 0.018, 300., 108., 26 + StringLength(s))
'''))
# Funciones nuevas antes de Men_Textos.
r('function Men_Textos takes nothing returns nothing\n', u8('''// v35l: jugadores en la partida y cuántos han marcado LISTO.
function Men_Jug takes integer p returns boolean
    return GetPlayerController(Player(p)) == MAP_CONTROL_USER and GetPlayerSlotState(Player(p)) == PLAYER_SLOT_STATE_PLAYING
endfunction

function Men_JugN takes nothing returns integer
    local integer p = 0
    local integer n = 0
    loop
        exitwhen p > 7
        if Men_Jug(p) then
            set n = n + 1
        endif
        set p = p + 1
    endloop
    return n
endfunction

function Men_ListosN takes nothing returns integer
    local integer p = 0
    local integer n = 0
    loop
        exitwhen p > 7
        if Men_Jug(p) and Men_Listo[p] then
            set n = n + 1
        endif
        set p = p + 1
    endloop
    return n
endfunction

// v35l: bajo cada hexágono, los números de quienes lo votaron, con su color.
function Men_VotosPintar takes nothing returns nothing
    local integer c = 0
    local integer p
    local integer n
    local string s
    loop
        exitwhen c > 12
        set s = ""
        set n = 0
        set p = 0
        loop
            exitwhen p > 7
            if Men_Jug(p) and Men_Voto[p] == c then
                set s = s + Sel_Color(p) + I2S(p + 1) + "|r "
                set n = n + 2
            endif
            set p = p + 1
        endloop
        if c == 12 then
            call Sel_TxPon(6 + c, s, 0.018, 961., 505., n)
        else
            call Sel_TxPon(6 + c, s, 0.018, Men_PX[c], Men_PY[c] + 58., n)
        endif
        set c = c + 1
    endloop
endfunction

// v35l: texto del botón LISTO (cada uno ve el suyo).
function Men_LisTx takes nothing returns nothing
    local integer p = GetPlayerId(GetLocalPlayer())
    if Men_Listo[p] then
        call Sel_TxPon(19, "|cff80ff80LISTO|r", 0.02, 1545., 748., 5)
    else
        call Sel_TxPon(19, "|cffffe9a0LISTO|r", 0.02, 1545., 748., 5)
    endif
endfunction

// v35l: todos listos -> 5 s; si alguien deja de estarlo, vuelve el tiempo que quedaba.
function Men_ListosMira takes nothing returns nothing
    if Men_ListosN() >= Men_JugN() then
        if Men_SegG == 0 and Men_Seg > 5 then
            set Men_SegG = Men_Seg
            set Men_Seg = 5
        endif
    elseif Men_SegG > 0 then
        set Men_Seg = IMaxBJ(Men_Seg, Men_SegG - (5 - Men_Seg))
        set Men_SegG = 0
    endif
endfunction

function Men_ListoCambia takes nothing returns nothing
    local integer p = Men_LisP
    if not Men_On then
        return
    endif
    set Men_Listo[p] = not Men_Listo[p]
    call UI_Click(p)
    call Men_ListosMira()
    call Men_LisTx()
    call ExecuteFunc("Men_Textos")
endfunction

function Men_Textos takes nothing returns nothing
'''))
# Placa de LISTO en la tienda (tipo 22, en el menú) y su clic.
r('''            set Tnd_OFF = 0.
            call Tnd_Track(p, "war3mapImported\\\\TndHitB.mdx", 1760., 21)
''', u8('''            set Tnd_OFF = 0.
            call Tnd_Track(p, "war3mapImported\\\\TndHitB.mdx", 1760., 21)
            // v35l: placa del botón LISTO, a la izquierda de TIENDA.
            call Tnd_Track(p, "war3mapImported\\\\TndHitB.mdx", 1510., 22)
'''))
r('''    if k == 21 then
        call UI_Click(p)
        call Tnd_Abrir(p, not Tnd_Ab[p])
        return
    endif
''', u8('''    if k == 21 then
        call UI_Click(p)
        call Tnd_Abrir(p, not Tnd_Ab[p])
        return
    endif
    // v35l: LISTO.
    if k == 22 then
        if not Tnd_Ab[p] then
            set Men_LisP = p
            call ExecuteFunc("Men_ListoCambia")
        endif
        return
    endif
'''))
r('''    set Tnd_Boton = Sel_Modelo('utB0', 300.)
''', u8('''    set Tnd_Boton = Sel_Modelo('utB0', 300.)
    // v35l: botón LISTO, la misma caja 250 px a la izquierda.
    set Men_LisB = Sel_Modelo('utB0', 300.)
    call SetUnitX(Men_LisB, GetUnitX(Men_LisB) - 250. * (0.544 / 718.18930543) * 300.)
'''))
r('''    if Tnd_Boton2 != null then
        call Esc_Pon(Tnd_Boton2, 0., 0., 0.)
    endif
''', '''    if Tnd_Boton2 != null then
        call Esc_Pon(Tnd_Boton2, 0., 0., 0.)
    endif
    if Men_LisB != null then
        call Esc_Pon(Men_LisB, 0., 0., 0.)
    endif
''')
r('''    call Tnd_Quitar(Tnd_Boton2)
    set Tnd_Boton2 = null
''', '''    call Tnd_Quitar(Tnd_Boton2)
    set Tnd_Boton2 = null
    call Tnd_Quitar(Men_LisB)
    set Men_LisB = null
''')
# En el mapa de prueba, Men_Clic llevaba un aviso (v35g-pistas); el de Dbg_Men_HitT (v35h-pistas) sigue.
if 'v35h-pistas:' in src:
    i = src.index('function Men_Clic takes nothing returns nothing\n') + len('function Men_Clic takes nothing returns nothing\n')
    j = src.index('    call Men_ClicK(', i)
    assert src[i:j].count('\n') == 2 and 'v35g-pistas' in src[i:j]
    src = src[:i] + src[j:]
# Hover por jugador.
r('''function Men_EncimaK takes integer c returns nothing
    if not Men_On or Men_Enc == c or Tnd_Ab[Men_Host] then
        return
    endif
    set Men_Enc = c
    call UI_Over(Men_Host)
    if c < 12 then
        call Sel_Mover(Men_Hov, Men_PX[c], Men_PY[c], 395.)
        call Title_Show(Men_Hov, true)
        call Title_Show(Men_HovC, false)
    else
        call Title_Show(Men_Hov, false)
        call Title_Show(Men_HovC, Men_Hechos >= 12)
    endif
    call Men_Nombre(c)
''', u8('''function Men_EncimaK takes integer c returns nothing
    // v35l: cada jugador con su resalte (Men_HovP, sólo él lo ve) y el nombre sólo en su pantalla; los efectos de la
    // esfera, con el anfitrión.
    local integer p = Men_EncP
    if not Men_On or Tnd_Ab[p] or Men_HovP[p] == null then
        return
    endif
    if p == Men_Host and Men_Enc == c then
        return
    endif
    call UI_Over(p)
    if c < 12 then
        call Sel_Mover(Men_HovP[p], Men_PX[c], Men_PY[c], 395.)
        call Title_Show(Men_HovP[p], true)
    else
        call Title_Show(Men_HovP[p], false)
    endif
    if GetLocalPlayer() == Player(p) then
        call Men_Nombre(c)
    endif
    if p != Men_Host then
        return
    endif
    set Men_Enc = c
    call Title_Show(Men_HovC, c == 12 and Men_Hechos >= 12)
'''))
r('''function Men_Encima takes nothing returns nothing
    call Men_EncimaK(LoadInteger(Men_HT, GetHandleId(GetTriggeringTrackable()), 0))
endfunction

function Men_EncimaF takes nothing returns nothing
    call Men_EncimaK(Men_FwdC)
endfunction

function Men_ClicK takes integer c returns nothing
    if not Men_On or Tnd_Ab[Men_Host] then
        return
    endif
    if c == 12 then
        if Men_Hechos >= 12 then
            call Men_Elegir(13)
        else
            call UI_Error(Men_Host)
        endif
    elseif Men_Hechos >= 12 or Men_Jugado[Men_Esc[c]] then
        call UI_Error(Men_Host)
    else
        call Men_Elegir(Men_Esc[c])
    endif
endfunction

function Men_Clic takes nothing returns nothing
    call Men_ClicK(LoadInteger(Men_HT, GetHandleId(GetTriggeringTrackable()), 0))
endfunction

function Men_ClicF takes nothing returns nothing
    call Men_ClicK(Men_FwdC)
endfunction

// Placa de clic (sólo el anfitrión tiene modelo) a 150 delante del ojo del menú.
function Men_Track takes string model, real px, integer kind returns nothing
    local string path = ""
    local trackable t
    if GetLocalPlayer() == Player(Men_Host) then
        set path = model
    endif
    set t = CreateTrackable(path, Sel_PX(px, 150.), Sel_EY + 150., 0.)
    call SaveInteger(Men_HT, GetHandleId(t), 0, kind)
''', u8('''function Men_Encima takes nothing returns nothing
    set Men_EncP = LoadInteger(Men_HT, GetHandleId(GetTriggeringTrackable()), 1)
    call Men_EncimaK(LoadInteger(Men_HT, GetHandleId(GetTriggeringTrackable()), 0))
endfunction

function Men_EncimaF takes nothing returns nothing
    set Men_EncP = Men_Host
    call Men_EncimaK(Men_FwdC)
endfunction

// v35l: el clic es el voto del jugador p (cambia hasta marcar LISTO).
function Men_Votar takes integer p, integer c returns nothing
    if not Men_On or Tnd_Ab[p] then
        return
    endif
    if Men_Listo[p] then
        call UI_Error(p)
        return
    endif
    if c == 12 then
        if Men_Hechos < 12 then
            call UI_Error(p)
            return
        endif
    elseif Men_Hechos >= 12 or Men_Jugado[Men_Esc[c]] then
        call UI_Error(p)
        return
    endif
    set Men_Voto[p] = c
    call UI_Click(p)
    call Men_VotosPintar()
endfunction

function Men_Clic takes nothing returns nothing
    local integer h = GetHandleId(GetTriggeringTrackable())
    call Men_Votar(LoadInteger(Men_HT, h, 1), LoadInteger(Men_HT, h, 0))
endfunction

function Men_ClicF takes nothing returns nothing
    call Men_Votar(Men_Host, Men_FwdC)
endfunction

// Placa de clic a 150 delante del ojo del menú. v35l: una por jugador (sólo él tiene modelo).
function Men_Track takes integer p, string model, real px, integer kind returns nothing
    local string path = ""
    local trackable t
    if GetLocalPlayer() == Player(p) then
        set path = model
    endif
    set t = CreateTrackable(path, Sel_PX(px, 150.), Sel_EY + 150., 0.)
    call SaveInteger(Men_HT, GetHandleId(t), 0, kind)
    call SaveInteger(Men_HT, GetHandleId(t), 1, p)
'''))
r('''function Men_Pistas takes nothing returns nothing
    local integer i = 0
    if Men_TrackDe == Men_Host then
        return
    endif
    set Men_TrackDe = Men_Host
    loop
        exitwhen i > 11
        call Men_Track("war3mapImported\\\\MenHitF" + I2S(Men_Fila[i]) + ".mdx", Men_PX[i], i)
        set i = i + 1
    endloop
    call Men_Track("war3mapImported\\\\MenHitC.mdx", 961., 12)
endfunction
''', u8('''function Men_Pistas takes nothing returns nothing
    local integer i
    local integer p = 0
    // v35l: placas para cada jugador, una vez (los trackables no se pueden quitar).
    loop
        exitwhen p > 7
        if not Men_TrHecho[p] and Men_Jug(p) then
            set Men_TrHecho[p] = true
            set i = 0
            loop
                exitwhen i > 11
                call Men_Track(p, "war3mapImported\\\\MenHitF" + I2S(Men_Fila[i]) + ".mdx", Men_PX[i], i)
                set i = i + 1
            endloop
            call Men_Track(p, "war3mapImported\\\\MenHitC.mdx", 961., 12)
        endif
        set p = p + 1
    endloop
endfunction

// v35l: al acabar el reloj, el más votado; empate: el voto del anfitrión si está entre ellos, si no al azar.
function Men_Resolver takes nothing returns nothing
    local integer array n
    local integer c = 0
    local integer p = 0
    local integer best = 0
    local integer k = 0
    local integer r
    if Men_Hechos >= 12 then
        call Men_Elegir(13)
        return
    endif
    loop
        exitwhen c > 11
        set n[c] = 0
        set c = c + 1
    endloop
    loop
        exitwhen p > 7
        set c = Men_Voto[p]
        if Men_Jug(p) and c >= 0 and c < 12 then
            if not Men_Jugado[Men_Esc[c]] then
                set n[c] = n[c] + 1
                set best = IMaxBJ(best, n[c])
            endif
        endif
        set p = p + 1
    endloop
    if best == 0 then
        call Men_Azar()
        return
    endif
    set c = Men_Voto[Men_Host]
    if c >= 0 and c < 12 then
        if n[c] == best then
            call Men_Elegir(Men_Esc[c])
            return
        endif
    endif
    set c = 0
    loop
        exitwhen c > 11
        if n[c] == best then
            set k = k + 1
        endif
        set c = c + 1
    endloop
    set r = GetRandomInt(1, k)
    set c = 0
    loop
        exitwhen c > 11
        if n[c] == best then
            set r = r - 1
            if r == 0 then
                call Men_Elegir(Men_Esc[c])
                return
            endif
        endif
        set c = c + 1
    endloop
endfunction
'''))
r('''    if Men_Seg <= 0 then
        call Men_Azar()
    endif''', '''    // v35l: si sale un jugador que no estaba listo, puede que ya lo estén todos.
    call Men_ListosMira()
    if Men_Seg <= 0 then
        call Men_Resolver()
    endif''')
# Ocultar el resalte de cada jugador al elegir y quitarlo al final.
r('''    call Title_Show(Men_Hov, false)
    call Title_Show(Men_HovC, false)
    set i = 0
''', '''    call Title_Show(Men_Hov, false)
    call Title_Show(Men_HovC, false)
    set i = 0
    loop
        exitwhen i > 7
        if Men_HovP[i] != null then
            call Title_Show(Men_HovP[i], false)
        endif
        set i = i + 1
    endloop
    set i = 0
''')
r('''    call Men_Quitar(Men_Hov)
    call Men_Quitar(Men_HovC)
    call RemoveUnit(Men_Esfera)
''', '''    call Men_Quitar(Men_Hov)
    call Men_Quitar(Men_HovC)
    set i = 0
    loop
        exitwhen i > 7
        call Men_Quitar(Men_HovP[i])
        set Men_HovP[i] = null
        set i = i + 1
    endloop
    set i = 0
    call RemoveUnit(Men_Esfera)
''')
r('''    set Men_HovC = Title_Pic('uidg', 961., 432.323669, 440., 440., 1900., 'XMbr')
''', '''    set Men_HovC = Title_Pic('uidg', 961., 432.323669, 440., 440., 1900., 'XMbr')
    // v35l: un resalte por jugador, sólo visible para él.
    set j = 0
    loop
        exitwhen j > 7
        set Men_Voto[j] = -1
        set Men_Listo[j] = false
        if Men_Jug(j) then
            set Men_HovP[j] = Title_Pic('uidg', 961., 123., 184., 184., 395., 'XMbr')
            call SaveInteger(UI_HT, 4, GetHandleId(Men_HovP[j]), j + 1)
            call Sel_Mover(Men_HovP[j], 961., 123., 395.)
            call Title_Show(Men_HovP[j], false)
        endif
        set j = j + 1
    endloop
    set Men_SegG = 0
''')
# Al abrir el menú: votos a la vista y texto de LISTO.
r('''    call Men_Pistas()
    call Men_Textos()
    call Men_Nombre(-1)
    set Men_On = true
    // v34w: botón de la tienda.
    call Tnd_MenuIni()
''', '''    call Men_Pistas()
    call Men_Textos()
    call Men_Nombre(-1)
    set Men_On = true
    // v34w: botón de la tienda.
    call Tnd_MenuIni()
    // v35l: votos y LISTO.
    call Men_VotosPintar()
    call Men_LisTx()
''')
a = ' v35k: COMPRAR ya no elige Impulso extra.'
r(a, a + u8(' v35l: votación y LISTO.'))
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v35l: cambio de bytes', len(src.encode('latin-1')) - len(Path(sys.argv[1]).read_bytes()))
