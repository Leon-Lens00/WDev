#!/usr/bin/env python3
"""v24w (26/11/2026), sobre el j de v24v: aviso en un renglón, barra de batería visible y luz del jefe en una pieza.

Pedido de Leon del 26/11, tras jugar v24v:
- "PERDIENDO ILUMINACIÓN" en un solo renglón: a 0,040 el texttag mide ~520 px y el motor lo envuelve (hacia ~508 px,
  referencia texttags-dialogos-127b), así que son dos texttags contiguos: "PERDIENDO" y "ILUMINACIÓN" (Aviso_UI3).
- Barra de batería bajo la vida también sin Pacto. Ilimitada: llena, "Batería ilimitada"; con el jefe: % de sus
  30 s, en rojo desde los 10 s. El Pacto (Bat_Limitada) sigue igual (% de 100 s).
- El jefe no se iluminaba: el efecto BatLuz iba pegado al jefe, que está escalado (élite-jefe × 4) y la luz (pivote
  a 400 de alto, alcance 825-1500) subía por encima de su alcance. Ahora va en una pieza 'dumi' a escala 1 y sin
  altura (Luz_JefeU) que sigue al jefe cada 0,03 s (DevJefe_Mirar) y cada 0,1 s (Luz_JefePaso).
Uso: v24w.py ENTRADA.j SALIDA.j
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


def tramo_cambia(ini, fin, nuevo):
    """Sustituye desde ini (incluido) hasta fin (excluido)."""
    global src
    ini, fin = U(ini), U(fin)
    assert src.count(ini) == 1, ini[:80]
    i = src.index(ini)
    j = src.index(fin, i)
    src = src[:i] + U(nuevo) + src[j:]


# --- Globales ---
cambia('integer array Aviso_UI2\n', '''integer array Aviso_UI2
// v24w: segunda mitad del título del aviso y pieza de la luz del jefe.
integer array Aviso_UI3
unit Luz_JefeU = null
''')

# --- Luz del jefe en una pieza ---
cambia(r'''            set Luz_JefeFx = AddSpecialEffectTarget("war3mapImported\\BatLuz" + I2S(n) + ".mdx", DevJefe, "origin")''',
       r'''            // v24w: en una pieza a escala 1 (el jefe escalado subía la luz por encima de su alcance).
            if Luz_JefeU == null then
                set s__UnitDex_Enabled = false
                set Luz_JefeU = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'dumi', GetUnitX(DevJefe), GetUnitY(DevJefe), 0.)
                set s__UnitDex_Enabled = true
                call PauseUnit(Luz_JefeU, true)
                call SetUnitFlyHeight(Luz_JefeU, 0., 0.)
            endif
            call SetUnitX(Luz_JefeU, GetUnitX(DevJefe))
            call SetUnitY(Luz_JefeU, GetUnitY(DevJefe))
            set Luz_JefeFx = AddSpecialEffectTarget("war3mapImported\\BatLuz" + I2S(n) + ".mdx", Luz_JefeU, "origin")''')
cambia('''    if m < 0 then
        set n = 5
    elseif m < 5 then
        set n = 4 - m
    endif''', '''    if Luz_JefeU != null then
        call SetUnitX(Luz_JefeU, GetUnitX(DevJefe))
        call SetUnitY(Luz_JefeU, GetUnitY(DevJefe))
    endif
    if m < 0 then
        set n = 5
    elseif m < 5 then
        set n = 4 - m
    endif''')
cambia('''function DevJefe_Mirar takes nothing returns nothing
''', '''function DevJefe_Mirar takes nothing returns nothing
    // v24w: la pieza de la luz sigue al jefe.
    if Luz_JefeU != null and Luz_JefeFx != null and DevJefe_Vivo() then
        call SetUnitX(Luz_JefeU, GetUnitX(DevJefe))
        call SetUnitY(Luz_JefeU, GetUnitY(DevJefe))
    endif
''')

# --- Aviso en un renglón ---
cambia('''            call JefeTx_Texto(Aviso_UI[p], s__UIText_text[Aviso_UI[p]], "PERDIENDO ILUMINACIÓN", 0.040)
            call JefeTx_Color(Aviso_UI[p], s__UIText_text[Aviso_UI[p]], 255, 40, 40)
''', '''            call JefeTx_Texto(Aviso_UI[p], s__UIText_text[Aviso_UI[p]], "PERDIENDO", 0.040)
            call JefeTx_Color(Aviso_UI[p], s__UIText_text[Aviso_UI[p]], 255, 40, 40)
            set Aviso_UI3[p] = s__UIText_createEx(Player(p), 0., 0., 1.)
            call SetTextTagPermanent(s__UIText_text[Aviso_UI3[p]], true)
            call JefeTx_Texto(Aviso_UI3[p], s__UIText_text[Aviso_UI3[p]], "ILUMINACIÓN", 0.040)
            call JefeTx_Color(Aviso_UI3[p], s__UIText_text[Aviso_UI3[p]], 255, 40, 40)
''')
cambia('''    call s__UIText_show(Aviso_UI[p], v and ModuloInteger(R2I(Aviso_T[p] * 4.), 2) == 0, cam)
    call s__UIText_show(Aviso_UI2[p], v, cam)
    if v then
        call Punt_Pos(Aviso_UI[p], 960. - 22. * 0.040 * 250., 330., 0.040)
''', '''    call s__UIText_show(Aviso_UI[p], v and ModuloInteger(R2I(Aviso_T[p] * 4.), 2) == 0, cam)
    call s__UIText_show(Aviso_UI3[p], v and ModuloInteger(R2I(Aviso_T[p] * 4.), 2) == 0, cam)
    call s__UIText_show(Aviso_UI2[p], v, cam)
    if v then
        // v24w: un renglón de ~520 px centrado: "PERDIENDO" (~227 px en la captura) y "ILUMINACIÓN" a continuación.
        call Punt_Pos(Aviso_UI[p], 700., 330., 0.040)
        call Punt_Pos(Aviso_UI3[p], 943., 330., 0.040)
''')

# --- Barra de batería ---
tramo_cambia('function Bat_Hud takes integer p, integer cam returns nothing', '// v19w: dash por cargas (código común).', '''// v24w: % de la barra: Pacto sobre 100 s; con el jefe sobre sus 30 s; ilimitada llena.
function Bat_Pct takes integer p returns integer
    if Bat_Limitada[p] then
        return IMinBJ(100, R2I(Bat_T[p] + 0.999))
    elseif Luz_Jefe then
        return IMinBJ(100, R2I(Bat_T[p] * 100. / 30. + 0.999))
    endif
    return 100
endfunction

function Bat_Hud takes integer p, integer cam returns nothing
    local integer pct = Bat_Pct(p)
    local integer modo = 0
    local integer clave
    local integer a = 0
    local integer g = 210
    local integer b = 80
    local boolean rojo = pct <= 10
    local string s
    if not Bat_Limitada[p] then
        set modo = 2
        set rojo = false
        if Luz_Jefe then
            set modo = 1
            set rojo = Bat_T[p] <= 10.
        endif
    endif
    set clave = modo * 1000000 + pct * 1000 + Bat_Cargas[p]
    if rojo then
        set clave = - clave - 1
    endif
    if clave != Bat_Visto[p] then
        set Bat_Visto[p] = clave
        if rojo then
            set g = 60
            set b = 40
        endif
        if GetLocalPlayer() == Player(p) then
            set a = 255
        endif
        call SetUnitVertexColor(Bat_Barra[p], 255, g, b, a)
        call Bat_Ancho(Bat_Barra[p], RMaxBJ(1., 1.566 * pct), 21.2)
        call JefeTx_Color(Bat_UI[p], s__UIText_text[Bat_UI[p]], 255, IMinBJ(255, g + 40), b + 40)
        set s = "Batería " + I2S(pct) + "%"
        if modo == 2 then
            set s = "Batería ilimitada"
        endif
        call Arm_Texto(Bat_UI[p], s, 0.015, 158.)
    endif
    if pct > 0 then
        call HealthBars__Place(Bat_Barra[p], cam, 151.7 + 0.783 * pct, 124., 385.)
    endif
endfunction

''')
cambia('''    call Hud_Ver(Bat_Barra[p], shown and Bat_Limitada[p] and Bat_T[p] > 0.)
    call s__UIText_show(Bat_UI[p], shown and Bat_Limitada[p], cam)''', '''    // v24w: también sin Pacto (ilimitada o con el jefe).
    call Hud_Ver(Bat_Barra[p], shown and Bat_Pct(p) > 0)
    call s__UIText_show(Bat_UI[p], shown, cam)''')

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v24w: aviso en un renglón, barra de batería, luz del jefe en pieza')
