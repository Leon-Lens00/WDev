"""v33a (06/12/2026), sobre v32z. Pedidos de Leon:

1. Vida de los jefes por jugador de más: +25 % (antes +75 %). Va en la mejora 'Rdjv' del w3q (objetos_v33a.py); aquí sólo
   el comentario.
2. Música al azar por mapa: al empezar cada mapa se elige uno de los temas 1..10 que no haya sonado; suena todo el mapa
   (no se reinicia entre waves ni con la segunda presentación). Gastados los 10, se vuelven a sortear todos.
3. Presentación de jefes con la técnica de InventorySys (EquipmentCore, charModel): una unidad 'dumi' (dummy.mdx de
   Vexorian, la animación por índice inclina el «origin» hacia la cámara; índice 140 como en el original) colocada como
   pieza de interfaz y el modelo del jefe como efecto pegado a «origin» (sólo en el cliente del jugador). Al terminar la
   presentación se destruye el efecto y la unidad. El modelo es el de la unidad del jefe ('zj' r k, tabla JefePres_Mdl):
   los PresRaza*.mdx de las piezas 'yp' se quitaron en v32n y la presentación salía sin jefes.
4. Entendido de «Tus mejoras» al terminar un mapa: el clic en su zona (51) siempre pasa a la pantalla de listos, y Esc
   también (antes dependía de Cua_Modo 5 y Cua_Open; Leon: no se podía pulsar).

Uso: v33a.py W3U J_ENTRADA J_SALIDA
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import parse

W3U, J_IN, J_OUT = sys.argv[1:4]
src = Path(J_IN).read_text(encoding='latin-1')


def u8(t):
    # El j se lee en latin-1 y sus comentarios recientes están en UTF-8.
    return t.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, n=1):
    global src
    viejo, nuevo = u8(viejo), u8(nuevo)
    assert src.count(viejo) == n, (src.count(viejo), viejo[:80])
    src = src.replace(viejo, nuevo)


# --- modelos de la presentación: los de las unidades de los jefes ('zj' r k para la pieza 'yp' r k). Los PresRaza*.mdx
# de las piezas 'yp' se quitaron en v32n (desde entonces la presentación salía sin jefes). ---
_, tablas = parse(Path(W3U).read_bytes())
mdl = {}
yp = set()
for base, new, mods in tablas[1]:
    i = new.decode('latin-1')
    if i[:2] == 'yp':
        yp.add(i)
    if i[:2] == 'zj':
        m = [v.decode('latin-1') for mid, ty, v, _ in mods if mid == b'umdl']
        assert len(m) == 1, i
        mdl['yp' + i[2:]] = m[0]
assert len(yp) == 140 and set(mdl) == yp, (len(yp), len(mdl))
filas = ''.join("        call SaveStr(JefePres_MdlHT, '%s', 0, \"%s\")\n" % (i, mdl[i].replace('\\', '\\\\'))
                for i in sorted(mdl))

# --- globales ---
cambia('\nendglobals\n', '''
// v33a
hashtable JefePres_MdlHT = null
effect array JefePres_Efx
integer JefePres_ANIM = 140
integer Mus_Esc = -1
integer Mus_Tema = 1
integer Mus_Quedan = 0
boolean array Mus_Usado
endglobals
''')

# --- 1. comentario de la vida de los jefes ---
cambia('''    // v27s: +35 % de vida de los jefes por jugador de más con la mejora 'Rdjv' (rhpo 0,35 por nivel, 7 niveles) en los''',
       '''    // v33a: +25 % por jugador de más (rhpo 0,25; antes 0,75 desde v30i y 0,35 en v27s; Leon).
    // v27s: +35 % de vida de los jefes por jugador de más con la mejora 'Rdjv' (rhpo 0,35 por nivel, 7 niveles) en los''')

# --- 2. música al azar por mapa ---
viejo_ini = src.index('function Ronda_TemaIndice takes nothing returns integer')
viejo_fin = src.index('endfunction', viejo_ini) + len('endfunction')
src = src[:viejo_ini] + u8('''// v33a: un tema al azar (1..10) por mapa, sin repetir hasta gastar los 10 (Leon). GetRandomInt en código común.
function Mus_Elegir takes nothing returns nothing
    local integer i = 1
    local integer r
    if Mus_Quedan <= 0 then
        loop
            exitwhen i > 10
            set Mus_Usado[i] = false
            set i = i + 1
        endloop
        set Mus_Quedan = 10
        set i = 1
    endif
    set r = GetRandomInt(1, Mus_Quedan)
    loop
        exitwhen i > 10
        if not Mus_Usado[i] then
            set r = r - 1
            if r == 0 then
                set Mus_Usado[i] = true
                set Mus_Quedan = Mus_Quedan - 1
                set Mus_Tema = i
                return
            endif
        endif
        set i = i + 1
    endloop
endfunction

// v33a: el tema del mapa (Esc_Elegido); se sortea la primera vez que se pide en cada mapa.
function Ronda_TemaIndice takes nothing returns integer
    if Mus_Esc != Esc_Elegido then
        set Mus_Esc = Esc_Elegido
        call Mus_Elegir()
    endif
    return Mus_Tema
endfunction''') + src[viejo_fin:]
cambia('''        set i = Ronda_TemaIndice()
    // v26s: se crea al empezar; el que sonara se destruye.
''', '''        set i = Ronda_TemaIndice()
    // v33a: si ya suena el tema del mapa, sigue sonando (no vuelve a empezar en cada wave).
    if Ronda_TemaActual != null and Ronda_TemaN == i then
        return
    endif
    // v26s: se crea al empezar; el que sonara se destruye.
''')

# --- 3. presentación de jefes con efecto ---
cambia('''// Entrada frenando (c''', '''// v33a: modelo del jefe de la pieza de presentación id ('yp' r k): el de su unidad 'zj' r k (w3u).
function JefePres_Mdl takes integer id returns string
    if JefePres_MdlHT == null then
        set JefePres_MdlHT = InitHashtable()
%s    endif
    return LoadStr(JefePres_MdlHT, id, 0)
endfunction

// v33a: como charModel de InventorySys: 'dumi' (dummy.mdx, el índice de animación inclina «origin» hacia la cámara)
// colocado como pieza de interfaz, oculto (escala 0) hasta que entra; el jefe es un efecto pegado a «origin», sólo en
// el cliente de p. El efecto queda en JefePres_Efx[k].
function JefePres_Efecto takes integer p, integer k, integer id, real esc returns unit
    local string s = ""
    set JefePres_U = CreateUnit(CAMERA_DUMMY_PLAYER, 'dumi', 0., 0., 270.)
    call SetUnitInvulnerable(JefePres_U, true)
    call SetUnitBlendTime(JefePres_U, 0.)
    call SetUnitAnimationByIndex(JefePres_U, JefePres_ANIM)
    call Hud_Ver(JefePres_U, false)
    call Esc_Pon(JefePres_U, esc, esc, esc)
    if GetLocalPlayer() == Player(p) then
        set s = JefePres_Mdl(id)
    endif
    set JefePres_Efx[k] = AddSpecialEffectTarget(s, JefePres_U, "origin")
    return JefePres_U
endfunction

// Entrada frenando (c''' % filas)
cambia('''            set JefePres_Pieza[b + 4] = JefePres_Dummy(id, 0, 0., 0., 0., 0.)
            call Esc_Pon(JefePres_Pieza[b + 4], JefePres_Escala[JefePres_N], JefePres_Escala[JefePres_N], JefePres_Escala[JefePres_N])
            // v32i: jefe B con su escala completa, como A.
            if JefePres_HayB() then
                set JefePres_Pieza[b + 6] = JefePres_Dummy(id + JefePres_NB - JefePres_N, 0, 0., 0., 0., 0.)
                call Esc_Pon(JefePres_Pieza[b + 6], JefePres_Escala[JefePres_NB], JefePres_Escala[JefePres_NB], JefePres_Escala[JefePres_NB])
            endif''', '''            // v33a: los jefes como efecto pegado a un 'dumi' (JefePres_Efecto).
            set JefePres_Pieza[b + 4] = JefePres_Efecto(p, p * 2, id, JefePres_Escala[JefePres_N])
            // v32i: jefe B con su escala completa, como A.
            if JefePres_HayB() then
                set JefePres_Pieza[b + 6] = JefePres_Efecto(p, p * 2 + 1, id + JefePres_NB - JefePres_N, JefePres_Escala[JefePres_NB])
            endif''')
cambia('''function JefePres_Fin takes nothing returns nothing
    local integer i = 0
    loop''', '''function JefePres_Fin takes nothing returns nothing
    local integer i = 0
    // v33a: fuera los efectos de los jefes (y luego sus 'dumi').
    loop
        exitwhen i >= 24
        if JefePres_Efx[i] != null then
            call DestroyEffect(JefePres_Efx[i])
            set JefePres_Efx[i] = null
        endif
        set i = i + 1
    endloop
    set i = 0
    loop''')
# El 'dumi' no anima al jefe (su animación es la inclinación): sin "attack".
ini = src.index('    if not JefePres_Anim and t >= 0.50 then')
fin = src.index('    if not JefePres_Trueno and t >= 0.70 then')
src = src[:ini] + u8('''    // v33a: el jefe es un efecto; la animación del 'dumi' es la inclinación (sin "attack").
    if not JefePres_Anim and t >= 0.50 then
        set JefePres_Anim = true
    endif
''') + src[fin:]
cambia('''        call HealthBars__Place(JefePres_Pieza[b + 6], cam, xb + JefePres_OX[JefePres_NB], JefePres_OY[JefePres_NB], 262.)
        call JefePres_Alfa(p, JefePres_Pieza[b + 6], a, false)''', '''        call HealthBars__Place(JefePres_Pieza[b + 6], cam, xb + JefePres_OX[JefePres_NB], JefePres_OY[JefePres_NB], 262.)
        call Hud_Ver(JefePres_Pieza[b + 6], a > 0)''')
cambia('''    call HealthBars__Place(JefePres_Pieza[b + 4], cam, xa + JefePres_OX[JefePres_N], JefePres_OY[JefePres_N], 260.)
    call JefePres_Alfa(p, JefePres_Pieza[b + 4], a, false)''', '''    call HealthBars__Place(JefePres_Pieza[b + 4], cam, xa + JefePres_OX[JefePres_N], JefePres_OY[JefePres_N], 260.)
    call Hud_Ver(JefePres_Pieza[b + 4], a > 0)''')
# Precarga: el modelo del jefe como efecto en un 'dumi' oculto; las barras 'yk' como antes.
cambia('''    if ModuloInteger(JefePres_Paso, 2) == 0 then
        set id = 'yp00' + Raza_Off(JefePres_Raza) + kk
    else
        set id = 'yk00' + Raza_Off(JefePres_Raza) + kk
    endif
    set u = JefePres_Dummy(id, 0, 0., 0., 0., 0.)
    call Hud_Ver(u, false)
    call RemoveUnit(u)''', '''    if ModuloInteger(JefePres_Paso, 2) == 0 then
        set id = 'yp00' + Raza_Off(JefePres_Raza) + kk
        // v33a: el jefe se presenta como efecto: se precarga su modelo así, en un 'dumi' oculto.
        set u = CreateUnit(CAMERA_DUMMY_PLAYER, 'dumi', 0., 0., 270.)
        call Hud_Ver(u, false)
        call DestroyEffect(AddSpecialEffectTarget(JefePres_Mdl(id), u, "origin"))
    else
        set id = 'yk00' + Raza_Off(JefePres_Raza) + kk
        set u = JefePres_Dummy(id, 0, 0., 0., 0., 0.)
        call Hud_Ver(u, false)
    endif
    call RemoveUnit(u)''')

# --- 4. Entendido de «Tus mejoras» entre mapas ---
cambia('''    local integer k = LoadInteger(Shop_HT, h, 1)
    // v25g Rush: en las pantallas informativas sólo cuenta Entendido.''', '''    local integer k = LoadInteger(Shop_HT, h, 1)
    // v33a: entre mapas, Entendido siempre lleva a la pantalla de listos (antes pedía Cua_Modo 5; Leon: no se podía pulsar).
    if Lst_On then
        if k == 51 then
            call Lst_Entrar(p, true)
        endif
        return
    endif
    // v25g Rush: en las pantallas informativas sólo cuenta Entendido.''')
cambia('''    if ConversationUI___Active or Pj_Oculto[p] then
        return
    endif
    if Shop_Open[p] then
        call Shop_Volver(p)''', '''    if ConversationUI___Active or Pj_Oculto[p] then
        return
    endif
    // v33a: entre mapas, Esc hace lo mismo que Entendido (Lst_Entrar va después en el j: por su hilo).
    if Lst_On then
        set HT_Lst_Entrar_p = p
        set HT_Lst_Entrar_clic = true
        set HT_Ini[3] = HT_Ini[3] + 1
        call ExecuteFunc("Lst_Entrar__T")
        return
    endif
    if Shop_Open[p] then
        call Shop_Volver(p)''')
assert src.index('function Lst_Entrar takes') < src.index('function Shop_Clic takes')
assert src.index('function Hud_Ver takes') < src.index('function JefePres_Efecto takes')
Path(J_OUT).write_text(src, encoding='latin-1')
print('v33a ok: modelos de presentación', len(mdl))
