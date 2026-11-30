#!/usr/bin/env python3
"""v25n (26/11/2026), sobre el j de v25m: cadencias fijas, caja de élite ×3, dos temas por oleada, castigo sin luz y
pantallas de mejoras con cuadros.

Leon (26/11): "escopeta franco y cohete que sean un 50% mas rapido en el intervalo, la municion de los elites ahora
solo sera hasta un x3 ... el intervalo del subfusil ahora siempre sera 8, y rifle 10 ... la cancion cambiara a la
mitad de cada wave, cancion 1 de la tanda 1 al 5, cancion 2 del 6 al 10 ... el area de iluminacion y advertencia sube
de 1750 a 2500, y estar fuera de ese area y tener la bateria al 0 tendra de consecuencia no poder disparar o lanzar
poderes ademas de disminuir su vida 5 en 5 cada 0.5 segundos ... reviza el apartado de muestra de la tienda ya que
... se seguia viendo oscuro"; y luego: "debe mostrar sus iconos en cuadros y descripcion ... aprovechar el espacio".
- Cadencia: subfusil (armas 7-13) 0,125 s (8 por segundo) y rifle (14-20) 0,1 s (10) en todos los tiers; escopeta
  (28-34), franco (21-27) y cohete (0-6) con el intervalo ÷ 1,5. Las cartas de cadencia siguen sumando encima.
- Caja de élite: el cargador sube hasta 3 cargadores (antes 10).
- Música (Rush): oleada n (Ola_N, una por mapa) con el tema 2n − 1 en las tandas 1-5 y el 2n desde la 6
  (Fase_Siguiente). Fuera de Rush, como antes.
- Luz: aviso a más de 2500 del jefe (antes 1750). Más allá de 2500 con la batería a 0 (Luz_Castigo, común, cada
  0,1 s): no dispara (Arm_Puede), las técnicas se paran al canalizar (antes de coste y enfriamiento; quedan libres el
  disparo, el dash, F/G, los botones de arma y la recarga de batería) y pierde 5 de vida cada 0,5 s.
- Pantallas de mejoras (Rush_Info): el fondo negro era la placa ShopPlano (z 1000 sobre el suelo), entre las piezas
  (~1430) y la nebulosa de rayos (~100): fuera de Cua_Mostrar, se ve la nebulosa como en la pantalla de inicio.
  Cada mejora en un cuadro ('DS04') con su icono enmarcado ('DS03') y nombre y descripción al lado: 3 columnas hasta
  9 mejoras, 4 hasta 20, filas centradas entre la cabecera y Entendido. Piezas por jugador (p*20+i) creadas en
  código común (Info_Piezas, al abrir y al pasar de pantalla); el cliente de p sólo cambia alfa y textos. Textos:
  Cua_TN/Cua_TD (10) y Pan_TT 0-9 prestados; sin texttags nuevos.
Uso: v25n.py ENTRADA.j SALIDA.j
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
cambia('real array Aviso_T\n', '''real array Aviso_T
// v25n: castigo sin luz, segundo tema de la oleada y cuadros de las pantallas de mejoras.
boolean array Luz_Castigo
real array Luz_CastT
trigger Luz_CastigoTrg = null
boolean Rush_TemaB = false
integer array Info_ET
integer array Info_PN
real array Info_Sz
string array Info_PS
integer array Info_PL
real array Info_PX
real array Info_PY
unit array Info_Box
unit array Info_Cel
unit array Info_Ico
''')

# --- Cadencias ---
cambia('function Arm_Datos takes nothing returns nothing\n', '''function Arm_Datos takes nothing returns nothing
    local integer i = 0
''')
cambia('''    set Arm_Int[6] = Arm_Int[6] * 0.5
endfunction''', '''    set Arm_Int[6] = Arm_Int[6] * 0.5
    // v25n: subfusil 8 y rifle 10 disparos por segundo en todos los tiers; escopeta, franco y cohete ×1,5 más rápidos.
    set i = 0
    loop
        exitwhen i > 6
        set Arm_Int[7 + i] = 0.125
        set Arm_Int[14 + i] = 0.1
        set Arm_Int[i] = Arm_Int[i] / 1.5
        set Arm_Int[21 + i] = Arm_Int[21 + i] / 1.5
        set Arm_Int[28 + i] = Arm_Int[28 + i] / 1.5
        set i = i + 1
    endloop
endfunction''')

# --- Caja de élite ---
cambia('''                if Arm_Clip[a] < 10 * Arm_MagJ(p, w) or Arm_Rva[a] < Arm_ResJ(p, w) then''',
       '''                // v25n: hasta 3 cargadores (antes 10).
                if Arm_Clip[a] < 3 * Arm_MagJ(p, w) or Arm_Rva[a] < Arm_ResJ(p, w) then''')
cambia('''                set Arm_Clip[a] = IMinBJ(Arm_Clip[a] + Arm_MagJ(p, w), 10 * Arm_MagJ(p, w))''',
       '''                set Arm_Clip[a] = IMinBJ(Arm_Clip[a] + Arm_MagJ(p, w), 3 * Arm_MagJ(p, w))''')

# --- Música ---
cambia('''function Ronda_TemaEmpezar takes nothing returns nothing
    // v24q: tema por oleada total (1..6).
    set Ronda_TemaActual = Ronda_Tema[Ola_N]
''', '''function Ronda_TemaEmpezar takes nothing returns nothing
    // v24q: tema por oleada total (1..6).
    set Ronda_TemaActual = Ronda_Tema[Ola_N]
    // v25n Rush: la oleada n (una por mapa) con el tema 2n - 1 y, desde la tanda 6, el 2n.
    if Rush_Modo then
        set Ronda_TemaActual = Ronda_Tema[IMaxBJ(1, IMinBJ(10, 2 * Ola_N - 1 + IntegerTertiaryOp(Rush_TemaB, 1, 0)))]
    endif
''')
cambia('''    set DevWave_NTipos = m
    set DevWave_EliteE = m - 1
''', '''    set DevWave_NTipos = m
    set DevWave_EliteE = m - 1
    // v25n Rush: segundo tema de la oleada desde la tanda 6.
    if Rush_Modo and m >= 6 and not Rush_TemaB then
        set Rush_TemaB = true
        call Ronda_TemaParar()
        call Ronda_TemaEmpezar()
    endif
''')
cambia('''    set Ola_N = Ola_N + 1
''', '''    set Ola_N = Ola_N + 1
    set Rush_TemaB = false
''', 2)

# --- Luz a 2500 y castigo ---
cambia('''    local boolean lejos
    local boolean vivo = Luz_Jefe''', '''    local boolean lejos
    local boolean cast
    local boolean vivo = Luz_Jefe''')
cambia('set lejos = dx * dx + dy * dy > 1750. * 1750.', 'set lejos = dx * dx + dy * dy > 2500. * 2500.')
cambia('''        // Aviso_T cuenta el tiempo mostrado (para el parpadeo); 0 = oculto.
''', '''        // v25n: más allá de 2500 sin batería: sin disparar ni técnicas y -5 de vida cada 0,5 s (Leon).
        set cast = lejos and Bat_T[p] <= 0. and UnitAlive(Game_Hero[p])
        if cast != Luz_Castigo[p] then
            set Luz_Castigo[p] = cast
            set Luz_CastT[p] = 0.
            // v25n: cambio de castigo.
        endif
        if cast then
            set Luz_CastT[p] = Luz_CastT[p] + 0.1
            if Luz_CastT[p] >= 0.499 then
                set Luz_CastT[p] = 0.
                call SetWidgetLife(Game_Hero[p], GetWidgetLife(Game_Hero[p]) - 5.)
            endif
        endif
        // Aviso_T cuenta el tiempo mostrado (para el parpadeo); 0 = oculto.
''')
cambia('''// v14zf: 0,1 s de batería cada 0,10 s''', '''// v25n: con el castigo de la luz las técnicas se paran al canalizar (antes de coste y enfriamiento). Quedan libres
// el disparo, el dash, F/G, los botones de arma y la recarga de batería.
function Luz_CastigoHechizo takes nothing returns nothing
    local unit u = GetTriggerUnit()
    local integer p = GetPlayerId(GetOwningPlayer(u))
    local integer a = GetSpellAbilityId()
    if p >= 0 and p < 12 and Luz_Castigo[p] and (u == Game_Ctrl[p] or u == Game_Hero[p]) then
        if a != 'Arpf' and a != 'Arp1' and a != 'Arp3' and a != 'Ard1' and a != 'AwFa' and a != 'AwGa' and a != 'Aw0A' and (a < 'Aw00' or a > 'Aw06') then
            call IssueImmediateOrder(u, "stop")
            call Arm_Error(p)
        endif
    endif
    set u = null
endfunction

// v14zf: 0,1 s de batería cada 0,10 s''')
cambia('''        call RegisterSpellEffectEvent('Aw0A', function Bat_Recargar)
''', '''        call RegisterSpellEffectEvent('Aw0A', function Bat_Recargar)
        set Luz_CastigoTrg = CreateTrigger()
        call TriggerRegisterAnyUnitEventBJ(Luz_CastigoTrg, EVENT_PLAYER_UNIT_SPELL_CHANNEL)
        call TriggerAddAction(Luz_CastigoTrg, function Luz_CastigoHechizo)
''')
cambia('''        return Arm_Cat[p] == 5 or ( Arm_Clip[p * 7 + Arm_Cat[p]] > 0 and ( Arm_Cat[p] != 0 or Calor_Vivos < 24 ) )''',
       '''        // v25n: sin disparar con el castigo de la luz.
        return not Luz_Castigo[p] and ( Arm_Cat[p] == 5 or ( Arm_Clip[p * 7 + Arm_Cat[p]] > 0 and ( Arm_Cat[p] != 0 or Calor_Vivos < 24 ) ) )''')

# --- Pantallas de mejoras: fondo de rayos ---
cambia(r'''function Cua_Mostrar takes integer p, boolean on returns nothing
    local string path = ""
    if GetLocalPlayer() == Player(p) then
        if on then
            set path = "war3mapImported\\ShopPlano.mdx"
            call Cua_Textos()''', r'''function Cua_Mostrar takes integer p, boolean on returns nothing
    local string path = ""
    if GetLocalPlayer() == Player(p) then
        if on then
            // v25n: sin la placa negra (z 1000), que tapaba la nebulosa de rayos de detrás.
            call Cua_Textos()''')

# --- Pantallas de mejoras: entradas con icono ---
cambia('''function Info_Pc takes real f returns string''', '''// v25n: entrada con icono (0 = interrogación).
function Info_Add2 takes integer tex, string s returns nothing
    if Info_N < 60 then
        set Info_ET[Info_N] = tex
    endif
    call Info_Add(s)
endfunction

function Info_Pc takes real f returns string''')
cambia('''                call Info_Add(Mut_TierCol(n) + Cua_Nom[x] + " · Nivel " + I2S(n) + "|r|n" + Mut_DesN(x, n))''',
       '''                call Info_Add2(Pan_Tex(x), Mut_TierCol(n) + Cua_Nom[x] + " · Nivel " + I2S(n) + "|r|n" + Mut_DesN(x, n))''')
cambia('''            call Info_Add("Todavía sin mejoras.")''', '''            call Info_Add2(0, "Todavía sin mejoras.")''')
cambia('''    call Info_Add("|cffffd27fMEJORAS DEL HÉROE|r")
''', '''    // v25n: sin rótulos de sección; cada mejora en su cuadro con su icono.
''')
cambia('''            call Info_Add(Mut_TierCol(q) + Cua_Nom[x] + " · Nivel " + I2S(q) + "|r|n" + s)''',
       '''            call Info_Add2(Pan_Tex(x), Mut_TierCol(q) + Cua_Nom[x] + " · Nivel " + I2S(q) + "|r|n" + s)''')
cambia('''    call Info_Add("|cffff7070ARMAS|r")
''', '')
cambia('''            if Rush_ACart[p * 7 + i] > 0. then
                set s = s + "|n+" + Info_Pc(Rush_ACart[p * 7 + i]) + " % de cargador"
            endif
            call Info_Add(s)''', '''            if Rush_ACart[p * 7 + i] > 0. then
                set s = s + "|n+" + Info_Pc(Rush_ACart[p * 7 + i]) + " % de cargador"
            endif
            call Info_Add2(Cat_Tex[i], s)''')
cambia('''    call Info_Add("|cffb4dcffTÉCNICAS|r")
''', '')
cambia('''                if Rush_TArea[p * 200 + x] > 0. then
                    set s = s + "|n+" + Info_Pc(Rush_TArea[p * 200 + x]) + " % de área"
                endif
                call Info_Add(s)''', '''                if Rush_TArea[p * 200 + x] > 0. then
                    set s = s + "|n+" + Info_Pc(Rush_TArea[p * 200 + x]) + " % de área"
                endif
                call Info_Add2(Pan_Tex(x), "|cffb4dcff" + s + "|r")''')
cambia('''// v25g Rush: entradas de la pantalla k de p (0 jefe, 1 élites, 2 comunes, 3 jugador). Sólo texto (cliente local).''',
       '''// v25g Rush: entradas de la pantalla k de p (0 jefe, 1 élites, 2 comunes, 3 jugador).
// v25n: con icono (Info_ET) y en código común desde Info_Piezas; sólo lee estado sincronizado.''')

# --- Pantallas de mejoras: cuadros (común) ---
cambia('''function Info_Titulo takes integer k returns string''', '''// v25n: quita una pieza de cuadro (como Cua_Pintar).
function Info_Quitar takes unit u returns nothing
    if u != null then
        call FlushChildHashtable(Title_HT, GetHandleId(u))
        call RemoveUnit(u)
    endif
endfunction

// v25n: cuadros de la pantalla informativa de p, en código común (crea piezas): hasta 20, 3 columnas con 9 o menos y
// 4 con más; filas centradas entre la cabecera (py 136) y Entendido (py 795). Cada cuadro: caja 'DS04', icono con
// marco 'DS03' a la izquierda (las fotos de arma 2:1 a media altura) y el texto a su derecha.
function Info_Piezas takes integer p returns nothing
    local integer n
    local integer i = 0
    local integer s
    local integer cols = 3
    local integer rows
    local integer tex
    local real cw
    local real ch
    local real bw
    local real bh
    local real ic
    local real ih
    local real x0
    local real y0
    local real cx
    local real cy
    local real ix
    local real sz = 0.021
    local real ox = Title_CX
    call Info_Llenar(p, Info_Paso[p])
    set n = IMinBJ(Info_N, 20)
    if n > 16 then
        set cols = 4
        set sz = 0.017
    elseif n > 9 then
        set cols = 4
        set sz = 0.019
    endif
    set cols = IMaxBJ(1, IMinBJ(cols, n))
    set rows = IMaxBJ(1, (n + cols - 1) / cols)
    set cw = RMinBJ(600., 1700. / I2R(cols))
    set ch = RMinBJ(190., 600. / I2R(rows))
    set bw = cw - 24.
    set bh = ch - 14.
    set ic = RMinBJ(110., bh - 30.)
    set x0 = 960. - I2R(cols) * cw / 2.
    set y0 = 455. - I2R(rows) * ch / 2.
    set Info_PN[p] = n
    set Info_Sz[p] = sz
    set Title_CX = 4800.
    loop
        exitwhen i >= 20
        set s = p * 20 + i
        call Info_Quitar(Info_Box[s])
        call Info_Quitar(Info_Cel[s])
        call Info_Quitar(Info_Ico[s])
        set Info_Box[s] = null
        set Info_Cel[s] = null
        set Info_Ico[s] = null
        if i < n then
            set cx = x0 + cw * (I2R(ModuloInteger(i, cols)) + 0.5)
            set cy = y0 + ch * (I2R(i / cols) + 0.5)
            set tex = Info_ET[i]
            if tex == 0 then
                set tex = 'DC00'
            endif
            set ih = ic
            if tex >= 'DS11' and tex <= 'DS17' then
                set ih = ic / 2.
            endif
            set ix = cx - bw / 2. + 18. + ic / 2.
            set Info_Box[s] = Cua_Pic(cx, cy, bw, bh, 414, 'DS04')
            set Info_Cel[s] = Cua_Pic(ix, cy, ic + 14., ih + 14., 404, 'DS03')
            set Info_Ico[s] = Cua_Pic(ix, cy, ic, ih, 405, tex)
            set Info_PS[s] = Info_E[i]
            set Info_PL[s] = Info_EL[i]
            set Info_PX[s] = ix + ic / 2. + 22.
            set Info_PY[s] = cy
        endif
        set i = i + 1
    endloop
    set Title_CX = ox
endfunction

function Info_Titulo takes integer k returns string''')

# --- Pantallas de mejoras: lo que ve el cliente de p ---
tramo_cambia('// v25g Rush: pinta la pantalla informativa de p (sólo en su cliente; Cua_Ver ya filtra).',
             'function Cua_Ver takes integer p returns nothing', '''// v25n: texto del cuadro i: Cua_TN 0-4, Cua_TD 0-4 y Pan_TT 0-9 (el panel no se ve en estas pantallas).
function Info_TT takes integer i returns texttag
    if i < 5 then
        return Cua_TN[i]
    elseif i < 10 then
        return Cua_TD[i - 5]
    endif
    return Pan_TT[i - 10]
endfunction

// v25n: cuadros de p apagados (cliente de p, sólo alfa).
function Info_Ocultar takes integer p returns nothing
    local integer i = 0
    loop
        exitwhen i >= 20
        call SetUnitVertexColor(Info_Box[p * 20 + i], 255, 255, 255, 0)
        call SetUnitVertexColor(Info_Cel[p * 20 + i], 255, 255, 255, 0)
        call SetUnitVertexColor(Info_Ico[p * 20 + i], 255, 255, 255, 0)
        set i = i + 1
    endloop
endfunction

// v25g Rush: pinta la pantalla informativa de p (sólo en su cliente; Cua_Ver ya filtra).
// v25n: cuadros con icono (Info_Piezas) y texto a la derecha de cada icono, centrado en su cuadro.
function Info_Ver takes integer p returns nothing
    local integer i = 0
    local integer k
    local integer a
    local integer n = Info_PN[p]
    local real sz = Info_Sz[p]
    local real lh = Info_Sz[p] * 1053.
    local texttag t
    local integer r = 200
    local integer g = 35
    local integer b = 50
    if Info_Paso[p] == 1 then
        set r = 230
        set g = 120
        set b = 40
    elseif Info_Paso[p] == 2 then
        set r = 70
        set g = 205
        set b = 95
    elseif Info_Paso[p] >= 3 then
        set r = 60
        set g = 120
        set b = 215
    endif
    call SetUnitVertexColor(Cua_CabP, 255, 255, 255, 255)
    call Cua_AroVer(Cua_CabA, true, 255, r, g, b)
    call Cua_Centro(p, Cua_TCab, Info_Titulo(Info_Paso[p]), 960, 77, 0.027)
    call SetTextTagColor(Cua_TCab, 250, 246, 238, 255)
    call SetTextTagVisibility(Cua_TCab, true)
    if Cua_TMut != null then
        call SetTextTagVisibility(Cua_TMut, false)
    endif
    loop
        exitwhen i >= 20
        set k = p * 20 + i
        set a = 0
        if i < n then
            set a = 255
        endif
        call SetUnitVertexColor(Info_Box[k], 255, 255, 255, a)
        call SetUnitVertexColor(Info_Cel[k], 255, 255, 255, a)
        call SetUnitVertexColor(Info_Ico[k], 255, 255, 255, a)
        set t = Info_TT(i)
        if t != null then
            if i < n then
                call Cua_Izq(p, t, Info_PS[k], Info_PX[k], Info_PY[k] + lh * I2R(Info_PL[k] - 1) / 2. - 0.75 * lh, sz)
                call SetTextTagColor(t, 235, 240, 245, 255)
                call SetTextTagVisibility(t, true)
            else
                call SetTextTagVisibility(t, false)
            endif
        endif
        set i = i + 1
    endloop
    set t = null
    // Entendido: el botón de compra del medio (Cua_PX(4), y 795, trackable 51).
    call SetUnitVertexColor(Cua_CompBt[1], 255, 255, 255, 255)
    if Cua_TCompra[1] != null then
        call SetTextTagText(Cua_TCompra[1], "Entendido", 0.02)
        call SetTextTagColor(Cua_TCompra[1], 235, 240, 245, 255)
        call Cua_At(Cua_TCompra[1], Cua_PX(4), 774, 0.02, StringLength("Entendido") * 0.02 * 470.)
        call SetTextTagVisibility(Cua_TCompra[1], true)
    endif
endfunction

''')
cambia('''    if GetLocalPlayer() != Player(p) then
        return
    endif
    loop
        exitwhen s > 8
        if Cua_SlotUsa[s] then''', '''    if GetLocalPlayer() != Player(p) then
        return
    endif
    // v25n: cuadros de las pantallas de mejoras, apagados fuera de ellas.
    if not (Cua_Modo[p] == 5 and Cua_Open[p]) then
        call Info_Ocultar(p)
    endif
    loop
        exitwhen s > 8
        if Cua_SlotUsa[s] then''')

# --- Pantallas de mejoras: al abrir y al pasar ---
cambia('''        if Rush_Modo and not Info_Visto[p] then
            set Cua_Modo[p] = 5
        endif''', '''        if Rush_Modo and not Info_Visto[p] then
            set Cua_Modo[p] = 5
            call Info_Piezas(p)
        endif''')
cambia('''function Info_Siguiente takes integer p returns nothing
    call UI_Click(p)''', '''function Info_Siguiente takes integer p returns nothing
    local integer i = 0
    call UI_Click(p)''')
cambia('''    if Info_Paso[p] > 3 then
        set Info_Visto[p] = true
        set Cua_Modo[p] = 0
        call Cua_Pintar(p)
    endif
    call Cua_Ver(p)''', '''    if Info_Paso[p] > 3 then
        set Info_Visto[p] = true
        set Cua_Modo[p] = 0
        call Cua_Pintar(p)
        // v25n: fuera los textos prestados del panel (Pan_Ver pone luego los suyos).
        if GetLocalPlayer() == Player(p) then
            loop
                exitwhen i > 9
                if Pan_TT[i] != null then
                    call SetTextTagVisibility(Pan_TT[i], false)
                endif
                set i = i + 1
            endloop
        endif
    else
        call Info_Piezas(p)
    endif
    call Cua_Ver(p)''')

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v25n: cadencias, caja ×3, dos temas, castigo sin luz, pantallas de mejoras con cuadros')
