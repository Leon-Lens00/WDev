#!/usr/bin/env python3
"""v32i (05/12/2026): presentación del jefe en 3 elementos. Sobre v32h.
Leon: "el warning va junto al fondo oscuro con rafagas, el warning ira arriba al centro, ahora los 2 enemigos tendran
misma escala uno vendra de la izquierda y la otra de la derecha, juntandose al centro, y debajo en textag sus nombres".
- Fondo (JefePresFondo.mdx de jefe_fondo_v32i.py): WARNING arriba al centro y franja quieta a la altura de los nombres.
- Jefe A entra por la derecha y B por la izquierda, los dos con su escala completa (antes B a 0,8); se acercan al
  centro y salen cada uno por su lado. Sin jefe B, A queda en el centro.
- Nombres: 2 texttags locales (nombre de la unidad jefe sin "Jefe: "), sólo mientras se ven los jefes; sin las
  unidades de imagen 'YN' (antes 2 por jugador). Van sin JefeTx para que el oscurecido no los tiña.
Uso: v32i.py ENTRADA.j SALIDA.j
"""
import re, sys
src = open(sys.argv[1], encoding='latin-1').read()


def u(t):
    # El .j es UTF-8 leído como latin-1: los textos del parche pasan por la misma conversión.
    return t.encode('utf-8').decode('latin-1')


def cambia(v, n, veces=1):
    global src
    v, n = u(v), u(n)
    assert src.count(v) == veces, (src.count(v), v[:160])
    src = src.replace(v, n)


def cuerpo(nombre):
    m = re.search(r'^function %s takes.*?^endfunction\n' % nombre, src, re.M | re.S)
    assert m, nombre
    return m


def cambia_en(fun, v, n, veces=1):
    global src
    v, n = u(v), u(n)
    m = cuerpo(fun)
    t = m.group(0)
    assert t.count(v) == veces, (fun, t.count(v), v[:160])
    src = src[:m.start()] + t.replace(v, n) + src[m.end():]


def reemplaza(fun, nuevo):
    global src
    nuevo = u(nuevo)
    m = cuerpo(fun)
    src = src[:m.start()] + nuevo + src[m.end():]


cambia('\nendglobals\n', '''
    // v32i: nombres de los jefes de la presentación en texto (2 por jugador).
    integer array JefePres_UI
    boolean array JefePres_UIOk
    string JefePres_NomA = ""
    string JefePres_NomB = ""
endglobals
''')

cambia('\nfunction JefePres_Iniciar takes nothing returns nothing\n', '''
// v32i: nombre del jefe k de la raza (el de su unidad, sin "Jefe: ").
function JefePres_Nom takes integer k returns string
    local string s = GetObjectName('zj00' + JefePres_Raza * 256 + k)
    if SubString(s, 0, 6) == "Jefe: " then
        set s = SubString(s, 6, StringLength(s))
    endif
    return s
endfunction

// v32i: texttag local del nombre, colgado de la pieza de UIText (sin JefeTx: el oscurecido no lo tiñe).
function JefePres_TxCrear takes integer p, integer ui, string s, integer r, integer g, integer b returns nothing
    call Racha_TTQuitar(ui)
    if GetLocalPlayer() == Player(p) then
        set s__UIText_text[ui] = CreateTextTag()
        call SetTextTagPermanent(s__UIText_text[ui], true)
        call SetTextTagText(s__UIText_text[ui], s, 0.026)
        call SetTextTagColor(s__UIText_text[ui], r, g, b, 255)
        call SetTextTagVisibility(s__UIText_text[ui], false)
        call SetTextTagPosUnit(s__UIText_text[ui], s__UIText_dummy[ui], 0)
    endif
endfunction

function JefePres_Iniciar takes nothing returns nothing
''')

F = 'JefePres_Iniciar'
cambia_en(F, '''    local integer nombre = 'YN00' + JefePres_Raza * 256 + JefePres_N - 1
''', '')
cambia_en(F, '''    call JefePres_Medidas()
''', '''    call JefePres_Medidas()
    set JefePres_NomA = JefePres_Nom(JefePres_N - 1)
    set JefePres_NomB = ""
    if JefePres_HayB() then
        set JefePres_NomB = JefePres_Nom(JefePres_NB - 1)
    endif
''')
cambia_en(F, '''            set JefePres_Pieza[b + 3] = JefePres_Dummy('uidb', nombre, 960., 120., 200., 270.)
''', '')
cambia_en(F, '''            // v27e: nombre y modelo del jefe B.
            if JefePres_HayB() then
                set JefePres_Pieza[b + 5] = JefePres_Dummy('uidb', nombre + JefePres_NB - JefePres_N, 960., 120., 200., 270.)
                set JefePres_Pieza[b + 6] = JefePres_Dummy(id + JefePres_NB - JefePres_N, 0, 0., 0., 0., 0.)
                call Esc_Pon(JefePres_Pieza[b + 6], 0.8 * JefePres_Escala[JefePres_NB], 0.8 * JefePres_Escala[JefePres_NB], 0.8 * JefePres_Escala[JefePres_NB])
            endif
''', '''            // v32i: jefe B con su escala completa, como A.
            if JefePres_HayB() then
                set JefePres_Pieza[b + 6] = JefePres_Dummy(id + JefePres_NB - JefePres_N, 0, 0., 0., 0., 0.)
                call Esc_Pon(JefePres_Pieza[b + 6], JefePres_Escala[JefePres_NB], JefePres_Escala[JefePres_NB], JefePres_Escala[JefePres_NB])
            endif
            if not JefePres_UIOk[p] then
                set JefePres_UI[p * 2] = s__UIText_createEx(Player(p), 0., 0., 1.)
                call Racha_TTQuitar(JefePres_UI[p * 2])
                set JefePres_UI[p * 2 + 1] = s__UIText_createEx(Player(p), 0., 0., 1.)
                call Racha_TTQuitar(JefePres_UI[p * 2 + 1])
                set JefePres_UIOk[p] = true
            endif
            call JefePres_TxCrear(p, JefePres_UI[p * 2], JefePres_NomA, 255, 220, 120)
            if JefePres_NomB != "" then
                call JefePres_TxCrear(p, JefePres_UI[p * 2 + 1], JefePres_NomB, 200, 140, 255)
            endif
''')

F = 'JefePres_Fin'
cambia_en(F, '''    set JefePres_Activa = false
''', '''    set i = 0
    loop
        exitwhen i > 11
        if JefePres_UIOk[i] then
            call s__UIText_show(JefePres_UI[i * 2], false, -1)
            call Racha_TTQuitar(JefePres_UI[i * 2])
            call s__UIText_show(JefePres_UI[i * 2 + 1], false, -1)
            call Racha_TTQuitar(JefePres_UI[i * 2 + 1])
        endif
        set i = i + 1
    endloop
    set JefePres_Activa = false
''')

reemplaza('JefePres_Poner', r'''function JefePres_Poner takes integer p, integer cam returns nothing
    local integer b = p * 48
    local integer a = 0
    local real t
    local real v
    local real xa
    local real xb
    if not JefePres_Activa or JefePres_Pieza[b] == null then
        return
    endif
    set t = TimerGetElapsed(JefePres_Reloj)
    // v26t: el fondo (fondo, ráfagas, franja, WARNING y rayos) se anima solo; aquí sólo sigue a la cámara.
    call HealthBars__Place(JefePres_Pieza[b], cam, 961., 432.323669, 380.)
    call JefePres_Alfa(p, JefePres_Pieza[b], 255, true)
    // v32i: A entra por la derecha y B por la izquierda (0,50 a 0,65 s), se acercan al centro y salen cada uno por su
    // lado (2,98 a 3,28 s).
    if t < 2.98 then
        set v = JefePres_Frena((t - 0.50) / 0.15)
        set xa = 2260. - 1020. * v - 30. * RMaxBJ(0., t - 0.65)
        set xb = -340. + 1020. * v + 30. * RMaxBJ(0., t - 0.65)
    else
        set v = JefePres_Acelera((t - 2.98) / 0.30)
        set xa = 1170.1 + 1089.9 * v
        set xb = 749.9 - 1089.9 * v
    endif
    if t >= 0.50 and t < 3.28 then
        set a = 255
    endif
    if JefePres_Pieza[b + 6] == null then
        // Sin jefe B, A queda en el centro.
        set xa = xa - 280.
    else
        call HealthBars__Place(JefePres_Pieza[b + 6], cam, xb + JefePres_OX[JefePres_NB], JefePres_OY[JefePres_NB], 262.)
        call JefePres_Alfa(p, JefePres_Pieza[b + 6], a, false)
    endif
    call HealthBars__Place(JefePres_Pieza[b + 4], cam, xa + JefePres_OX[JefePres_N], JefePres_OY[JefePres_N], 260.)
    call JefePres_Alfa(p, JefePres_Pieza[b + 4], a, false)
    // v32i: nombres en texto bajo cada jefe, centrados, sobre la franja del fondo.
    call s__UIText_show(JefePres_UI[p * 2], a > 0, cam)
    if a > 0 then
        call Punt_Pos(JefePres_UI[p * 2], xa - StringLength(JefePres_NomA) * 0.026 * 235., 655., 0.026)
    endif
    if JefePres_NomB != "" then
        call s__UIText_show(JefePres_UI[p * 2 + 1], a > 0, cam)
        if a > 0 then
            call Punt_Pos(JefePres_UI[p * 2 + 1], xb - StringLength(JefePres_NomB) * 0.026 * 235., 655., 0.026)
        endif
    endif
endfunction
''')
assert "JefePres_Pieza[b + 3]" not in src and "JefePres_Pieza[b + 5]" not in src
open(sys.argv[2], 'w', encoding='latin-1', newline='').write(src)
print('v32i ok')
