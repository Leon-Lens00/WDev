#!/usr/bin/env python3
"""v34l (08/12/2026), sobre v34k (y v34k-8). Leon: «vamos a remover los bonus que se da entre wave, vamos acortar ese
tiempo en 1/3, esas mejoras a los enemigos iran a la izquierda para verlas como con las armas, ahora saldra a un inicio
tambien, tambien ya no entraremos al apartado de ver mejoras de la wave no la borres ... tambien ya no saldra el
apartado de empezado mapa en, esa si quitala».
- Entre waves, sin bonus: fuera las 2 mejoras dobles (RefP_Jug) y las cartas malditas (Mal_Cartas) de Ola_PremiarYa;
  sin panel de premio (Premio_Hud y Evo_Hud quedan en el j, sin uso).
- Espera entre waves a un tercio: 5 s de gracia + 17,1 s de panel + 8,5 s de presentación (≈30,6 s) pasan a
  1,5 + 0 + 8,5 (≈10 s). La presentación de 8,5 s (Mis_Previa) queda: en ella salen grandes las cartas enemigas.
- Evo enemiga a la izquierda (EvoK_Hud, modelo EvoCuadro.mdx 'upmE'): como las tarjetas de armas de v30m, grandes en
  fila durante la presentación y luego en columna arriba a la izquierda (donde iban las de armas; desde v33o no salen).
  Ahora también en la wave 1 de cada mapa (Evo_Sortear en Ronda_Lanzar__0).
- Entre mapas, sin «Tus mejoras» (Info_*, se queda en el j para moverlo a otro sitio) ni la pantalla de listos
  «Siguiente mapa en» (borrada: Lst_*, salvo Lst_RetId y Lst_Negro): fundido a negro y al mapa siguiente (Mapa_Pasar).
Uso: v34l.py ENTRADA_V34K.j SALIDA.j [--prueba8]
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v34k:' in src and 'v34l:' not in src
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


# ---------------- globales ----------------
cambia('''integer HT_Lst_Entrar_p= 0
boolean HT_Lst_Entrar_clic= false
''', '')
cambia('''// v32u: jugador de Lst_AbrirUno.
integer Lst_AbrirP = 0
''', '')
cambia('''boolean Lst_On = false
boolean Lst_Negro = false
integer Lst_Fase = 0
integer Lst_T = 0
timer Lst_Reloj = null
boolean array Lst_Listo
boolean array Lst_Visto
unit array Lst_Marco
unit array Lst_Q
unit array Lst_Ret
texttag array Lst_TN
texttag array Lst_TE
texttag Lst_TT = null
''', '''// v34l: sin pantalla de listos; Lst_Negro: el mapa siguiente empieza ya en negro (Mapa_Pasar, Etapa_Empezar).
boolean Lst_Negro = false
''')
cambia('''boolean Ola_Gracia = false
''', '''boolean Ola_Gracia = false
// v34l: tarjetas de la Evo enemiga a la izquierda (EvoK_Hud, 'upmE'); textos p * 5 + k (4 cartas y el título).
unit array EvoM
integer array EvoM_A
real array EvoK_F
boolean array EvoK_Ok
boolean array EvoK_Vis
boolean array EvoK_TV
integer array EvoK_TT
integer array EvoK_Ln
integer array EvoK_Clave
''')

# ---------------- entre waves ----------------
cambia('''    set Ola_Gracia = true
    call TimerStart(CreateTimer(), 5., false, function Ola_PremiarFin)''', '''    set Ola_Gracia = true
    call TimerStart(CreateTimer(), 1.5, false, function Ola_PremiarFin)  // v34l: 5 -> 1,5''')
cambia('''function Ola_PremiarYa takes nothing returns nothing
    local integer p = 0
    // v30i: la misión de la wave decide: mejoras o cartas malditas.
    call Mis_Fin()
    loop
        exitwhen p > 11
        if Game_On[p] then
            if Mal_PremioRojo then
                call Mal_Cartas(p)
            else
                set Premio_P = p
                call ExecuteFunc("RefP_Jug")
            endif
        endif
        set p = p + 1
    endloop
    set p = 0
''', '''function Ola_PremiarYa takes nothing returns nothing
    local integer p = 0
    // v34l: sin bonus entre waves (antes 2 mejoras dobles con RefP_Jug, o cartas malditas con Mal_Cartas) ni panel.
    call Mis_Fin()
''')
cambia('''    if Mal_PremioRojo then
        set Premio_Tit = "Misión fracasada · Maldiciones para la próxima wave"
    elseif Mis_Res[Mis_I()] == 1 then
        set Premio_Tit = "Misión cumplida · Ganaste 2 mejoras dobles"
    else
        set Premio_Tit = "Ganaste 2 mejoras dobles"
    endif
    // v30j: cartas Evo de los enemigos para la wave siguiente, en fila bajo las del héroe.
    call Evo_Sortear()
    set Ola_PremioOn = true
    call TimerStart(CreateTimer(), 17.1, false, function Ola_PremioFin)
''', '''    // v30j: cartas Evo de los enemigos para la wave siguiente. v34l: se ven a la izquierda (EvoK_Hud).
    call Evo_Sortear()
    set Ola_PremioOn = true
    call TimerStart(CreateTimer(), 0.01, false, function Ola_PremioFin)  // v34l: 17,1 -> 0 (sin panel)
''')
cambia('''        set Mis_Ola = 1
        call ExecuteFunc("Mis_Empezar")
        set Mis_PreHecha = true
''', '''        set Mis_Ola = 1
        // v34l: la Evo enemiga también desde la wave 1 (antes sólo tras acabar una wave).
        call Evo_Sortear()
        call ExecuteFunc("Mis_Empezar")
        set Mis_PreHecha = true
''')

# ---------------- entre mapas ----------------
cambia('''        // v33j: prueba de tienda: en vez de la wave 1, el descanso entre mapas («Tus mejoras» y listos).''',
       '''        // v33j: prueba de tienda: en vez de la wave 1, el descanso entre mapas (v34l: directo al mapa siguiente).''')
cambia('''    // v30c Rush: sin compra ni golem: "Tus mejoras" y la pantalla de listos (Lst_Empezar).
        call ExecuteFunc("Lst_Empezar")
''', '''    // v34l: sin "Tus mejoras" ni pantalla de listos: fundido a negro y al mapa siguiente (Mapa_Pasar).
        call ExecuteFunc("Mapa_Pasar")
''')
cambia('''    // v30c: entre mapas no se sale de la tienda.
    if Lst_On then
        call UI_Error(p)
        return
    endif
''', '')
cambia('''    // v33a: entre mapas, Esc hace lo mismo que Entendido (Lst_Entrar va después en el j: por su hilo).
    if Lst_On then
        set HT_Lst_Entrar_p = p
        set HT_Lst_Entrar_clic = true
        set HT_Ini[3] = HT_Ini[3] + 1
        call ExecuteFunc("Lst_Entrar__T")
        return
    endif
''', '')
cambia('''    // v30c: entre mapas, Entendido lleva a la pantalla de listos.
    if Lst_On then
        call Lst_Entrar(p, true)
        return
    endif
''', '')
cambia('''    // v33a: entre mapas, Entendido siempre lleva a la pantalla de listos (antes pedía Cua_Modo 5; Leon: no se podía pulsar).
    if Lst_On then
        // v33j: también los botones vecinos de esa fila. v33l: sin el aviso de depuración (faltaba TitleHit.blp).
        if k >= 50 and k <= 52 then
            call Lst_Entrar(p, true)
        endif
        return
    endif
''', '')
cambia('''    // v30c: en la pantalla de listos no hay botones.
    if Lst_On then
        return
    endif
''', '')

# La pantalla de listos entera (Lst_PX ... Lst_Empezar), salvo Lst_RetId (retratos de la selección y de la charla).
A = U('''// v30c Rush: fin de mapa. "Tus mejoras" en la tienda''')
B = U('''function Lst_Empezar takes nothing returns nothing''')
assert src.count(A) == 1 and src.count(B) == 1
a, b = src.index(A), src.index(B)
b = src.index('endfunction\n', b) + len('endfunction\n')
bloque = src[a:b]
r0 = bloque.index(U('// Retrato de la celda (los de la selección'))
r1 = bloque.index('endfunction\n', r0) + len('endfunction\n')
ret = bloque[r0:r1]
assert 'function Lst_RetId takes integer c returns integer' in ret and ret.count('function ') == 1
NUEVO = U('''// v34l: sin pantalla de listos (Lst_*, v30c-v34k) ni "Tus mejoras" entre mapas: el cuadro de resultados se cierra,
// fundido a negro y en 1,1 s el mapa siguiente (Ronda_Siguiente → Etapa_Empezar, que sigue en negro por Lst_Negro).
''') + ret + U('''
function Mapa_Salir takes nothing returns nothing
    call DestroyTimer(GetExpiredTimer())
    set Lst_Negro = true
    call Shop_CerrarTodos()
    call Cua_MuestraFin()
endfunction

// Desde Ronda_DescansoEmpezar (por nombre), al cerrarse el cuadro de resultados del mapa.
function Mapa_Pasar takes nothing returns nothing
    local integer p = 0
    call ExecuteFunc("Chr_Parar")
    loop
        exitwhen p > 11
        if Game_On[p] and Game_Hero[p] != null then
            if Game_Pair[p] != 0 then
                call s__RapidPair_finish(Game_Pair[p], false)
            endif
            call IssueImmediateOrder(Game_Hero[p], "stop")
            set Arm_Fin[p] = 0.
        endif
        set p = p + 1
    endloop
    call Pres_Black(0, 255, 1.0)
    call TimerStart(CreateTimer(), 1.1, false, function Mapa_Salir)
endfunction
''')
src = src[:a] + NUEVO + src[b:]
assert 'Lst_On' not in src and 'Lst_Entrar' not in src.replace('HT_Nom[3] = "Lst_Entrar"', '')
import re
resto = sorted(set(re.findall(r'Lst_\w*', src)) - {'Lst_RetId', 'Lst_Negro'})
assert resto == ['Lst_', 'Lst_Entrar'], resto  # comentario «Lst_*» y la etiqueta HT_Nom[3]

# ---------------- Evo enemiga a la izquierda ----------------
EVOK = '''
// v34l: las 4 cartas de la Evo enemiga a la izquierda, como las tarjetas de armas de v30m (Mis_Hud): grandes en fila
// durante la presentación de la wave (Mis_Previa, también en la wave 1) y luego en columna arriba a la izquierda, donde
// iban las de armas. Cuadros en EvoCuadro.mdx ('upmE', cuadro_evo_v34l.py, mismo recorrido de 0,6 s); aquí los textos.
function EvoK_Hud takes integer p, integer cam returns nothing
    local boolean vis
    local boolean txt
    local boolean ver
    local boolean chico
    local integer k = 0
    local integer c
    local integer an = 0
    local integer clave
    local real e
    local real bx
    local real cx
    local real cy
    local real f
    local real tam = 0.0135
    local string s
    if not EvoK_Ok[p] then
        if Evo_N == 0 then
            return
        endif
        loop
            exitwhen k > 4
            set EvoK_TT[p * 5 + k] = s__UIText_createEx(Player(p), 0., 0., 1.)
            call Racha_TTQuitar(EvoK_TT[p * 5 + k])
            set EvoK_TV[p * 5 + k] = false
            set k = k + 1
        endloop
        set EvoM[p] = Cua_Pieza(p, 'upmE')
        set EvoM_A[p] = -1
        set EvoK_F[p] = 1.
        set EvoK_Vis[p] = false
        set EvoK_Clave[p] = -1
        set EvoK_Ok[p] = true
    endif
    set vis = HealthBars__Visible and Game_On[p] and not Shop_Open[p] and not Cua_Open[p] and not EvoH_Oculto() and ( Ronda_Activa or Mis_Previa() ) and Evo_On and Evo_N > 0
    // Si aparecen durante la presentación, empiezan grandes (no vuelan desde la columna).
    if vis and not EvoK_Vis[p] and Mis_Previa() then
        set EvoK_F[p] = 0.
    endif
    set EvoK_Vis[p] = vis
    if Mis_Previa() then
        set EvoK_F[p] = RMaxBJ(0., EvoK_F[p] - HB_Dt / 0.6)
    else
        set EvoK_F[p] = RMinBJ(1., EvoK_F[p] + HB_Dt / 0.6)
    endif
    set e = EvoK_F[p] * EvoK_F[p] * ( 3. - 2. * EvoK_F[p] )
    set chico = e > 0.5
    set txt = vis and ( e < 0.02 or e > 0.98 )
    set k = 0
    loop
        exitwhen k > 4
        set ver = txt and ( k == 4 or k < Evo_N )
        if ver != EvoK_TV[p * 5 + k] then
            set EvoK_TV[p * 5 + k] = ver
            call Mis_TxVer(p, EvoK_TT[p * 5 + k], ver, cam)
            set EvoK_Clave[p] = -1
        endif
        set k = k + 1
    endloop
    call Hud_Ver(EvoM[p], vis)
    if not vis then
        set EvoM_A[p] = -1
        return
    endif
    if chico then
        set tam = 0.0105
    endif
    set clave = Evo_Ver * 2
    if chico then
        set clave = clave + 1
    endif
    if EvoK_Clave[p] != clave then
        set EvoK_Clave[p] = clave
        set k = 0
        loop
            exitwhen k > 3 or k >= Evo_N
            set c = Evo_Carta[k]
            set s = "|cffff9a80" + Evo_Nom[c] + "|r|n" + Evo_CCorta[k]
            call Mis_Pon(EvoK_TT[p * 5 + k], s, tam, 240, 236, 230)
            set EvoK_Ln[p * 5 + k] = Evo_Lineas(s)
            set k = k + 1
        endloop
        call Mis_Pon(EvoK_TT[p * 5 + 4], "Evo enemiga  (jefe / élites / comunes)", tam, 255, 110, 90)
    endif
    set f = 1. - 0.3 * e
    set k = 0
    loop
        exitwhen k > 3 or k >= Evo_N
        set bx = 960. + ( k - 1.5 ) * 380.
        set cx = bx + ( 150. - bx ) * e
        set cy = 480. + ( 104. + 44. * k - 480. ) * e
        if EvoK_TV[p * 5 + k] then
            call s__UIText_show(EvoK_TT[p * 5 + k], true, cam)
            call Punt_Pos(EvoK_TT[p * 5 + k], cx - 160. * f, cy + 1060. * tam * ( EvoK_Ln[p * 5 + k] - 1 ) / 2. - 7., tam)
        endif
        set k = k + 1
    endloop
    // Título: centrado sobre la fila; en columna, alineado con los textos de las cartas.
    if EvoK_TV[p * 5 + 4] then
        set bx = 960. - 20. * tam * 470.
        call s__UIText_show(EvoK_TT[p * 5 + 4], true, cam)
        call Punt_Pos(EvoK_TT[p * 5 + 4], bx + ( 38. - bx ) * e, 428. + ( 70. - 428. ) * e, tam)
    endif
    // Secuencia del modelo: 0 fila, 1 fila -> columna, 2 columna -> fila, 3 columna.
    if EvoK_F[p] >= 1. then
        set an = 3
    elseif EvoK_F[p] > 0. then
        if Mis_Previa() then
            set an = 2
        else
            set an = 1
        endif
    endif
    if EvoM_A[p] != an then
        set EvoM_A[p] = an
        call SetUnitAnimationByIndex(EvoM[p], an)
    endif
    call HealthBars__Place(EvoM[p], cam, 961., 432.323669, 412.)
endfunction
'''
cambia('''
// v31e: HUD de un jugador (HB_P) en su propio hilo, con su propio límite de operaciones.''', EVOK + '''
// v31e: HUD de un jugador (HB_P) en su propio hilo, con su propio límite de operaciones.''')
cambia('''            call Evo_Hud(p , cam)
''', '''            call Evo_Hud(p , cam)
            call EvoK_Hud(p , cam)
''')

# Marca de versión (para el assert de la siguiente).
cambia('''// v34k: 4 copias del sonido de aparición''', '''// v34l: sin bonus entre waves, espera a un tercio, Evo enemiga a la izquierda y sin pantalla de listos.
// v34k: 4 copias del sonido de aparición''')
assert 'v34l:' in src
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v34l: parche aplicado')
