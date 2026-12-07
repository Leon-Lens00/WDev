#!/usr/bin/env python3
"""v32h (05/12/2026): baraja de fin de wave y cuadros de misión de los resultados en un modelo cada uno. Sobre v32g.
- BarM[p] ('upmB', Baraja.mdx): 2 cartas de recompensa que bajan desde arriba (Armas con StatUp, técnicas con Skillz;
  o 2 maldiciones rojas con BTNCurse) y 4 cartas Evo de los enemigos que suben desde abajo (una por grupo, con el
  símbolo de riesgo biológico). Entran en 0,5 s, se quedan y salen en los últimos 0,5 s de los 17; luego se esconden
  (ya no van a la columna de la izquierda). Premio_Hud y Evo_Hud sólo colocan textos y eligen la secuencia.
- Recompensa: 2 cartas que valen doble (se aplican dos veces); con Codicia castigada, una vez. Maldiciones: 2.
- ResM[p] ('upmR', Resultados.mdx): los 4 cuadros de misión con su escudo, que aparecen cada 0,45 s; el color sale del
  resultado (secuencia e0 + 3 e1 + 9 e2 + 27 (mapa fracasado)).
- Fuera: Premio_Bg/Premio_Ico (4 + 4), Evo_Bg/Evo_Ico (8 + 8), PuntM_Bg/PuntM_Ico (4 + 4) por jugador.
Uso: v32h.py ENTRADA.j SALIDA.j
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
    // v32h: baraja de fin de wave y cuadros de misión de los resultados en un modelo cada uno.
    unit array BarM
    integer array BarM_A
    boolean array BarM_Ev
    unit array ResM
    integer array ResM_A
    boolean Premio_Doble = false
endglobals
''')

# Cua_Pieza (v32g) va delante de Mis_Hud; Premio_Hud y PuntX_Hud están antes: se sube delante del primero.
m = cuerpo('Cua_Pieza')
pieza = m.group(0)
src = src[:m.start()] + src[m.end():]
primero = min(cuerpo(f).start() for f in ('Premio_Hud', 'PuntX_Hud', 'Evo_Hud', 'PuntX_Crear', 'Mis_Hud'))
src = src[:primero] + pieza + '\n' + src[primero:]
cambia('// v32g: pieza de modelo con su recorrido dentro; va fija en el centro de la pantalla a 412.\n', '')
cambia('\nfunction Cua_Pieza takes', '\n// v32g: pieza de modelo con su recorrido dentro; va fija en el centro de la pantalla a 412.\nfunction Cua_Pieza takes')

# ---------------- Premio_Hud ----------------
reemplaza('Premio_Hud', r'''function Premio_Hud takes integer p, integer cam returns nothing
    local boolean shown
    local boolean txt
    local integer k = 0
    local integer s
    local integer an
    local real dy = 0.
    local real a
    local real cx
    local real cy
    if not Premio_On[p] and not Premio_Vis[p] then
        return
    endif
    if not Premio_Ok[p] then
        // v32h: las 2 cartas de recompensa y las 4 de la Evo enemiga en un modelo (Baraja.mdx).
        set BarM[p] = Cua_Pieza(p, 'upmB')
        set BarM_A[p] = -1
        loop
            exitwhen k > 8
            set Premio_TT[p * 9 + k] = s__UIText_createEx(Player(p), 0., 0., 1.)
            call Racha_TTQuitar(Premio_TT[p * 9 + k])
            set k = k + 1
        endloop
        set Premio_Vis[p] = false
        set Premio_Ok[p] = true
    endif
    if Premio_On[p] and Punt_T < 0. then
        set Premio_T[p] = Premio_T[p] + HB_Dt
        if Premio_T[p] >= 17. then
            set Premio_On[p] = false
        endif
    endif
    set shown = Premio_On[p] and Punt_T < 0. and HealthBars__Visible and Game_On[p] and not Shop_Open[p] and not Cua_Open[p]
    if shown != Premio_Vis[p] then
        set Premio_Vis[p] = shown
        set k = 0
        loop
            exitwhen k > 8
            // v32h: título (0), nombres (1, 2) y descripciones (5, 6).
            if k == 0 or ModuloInteger(k - 1, 4) < 2 then
                if shown then
                    call Racha_TTCrear(p, Premio_TT[p * 9 + k])
                else
                    call s__UIText_show(Premio_TT[p * 9 + k], false, cam)
                    call Racha_TTQuitar(Premio_TT[p * 9 + k])
                endif
            endif
            set k = k + 1
        endloop
        set Premio_Visto[p] = -1
    endif
    call Hud_Ver(BarM[p], shown)
    if not shown then
        set BarM_A[p] = -1
        return
    endif
    if Premio_Visto[p] != Premio_Ver[p] then
        set Premio_Visto[p] = Premio_Ver[p]
        call JefeTx_Texto(Premio_TT[p * 9], s__UIText_text[Premio_TT[p * 9]], Premio_Tit, 0.028)
        // v30i: cartas malditas en rojo.
        if Mal_PremioRojo then
            call JefeTx_Color(Premio_TT[p * 9], s__UIText_text[Premio_TT[p * 9]], 255, 80, 80)
        else
            call JefeTx_Color(Premio_TT[p * 9], s__UIText_text[Premio_TT[p * 9]], 255, 204, 0)
        endif
        set k = 0
        loop
            exitwhen k > 1
            set s = p * 4 + k
            call JefeTx_Texto(Premio_TT[p * 9 + 1 + k], s__UIText_text[Premio_TT[p * 9 + 1 + k]], Premio_Nom[s], 0.021)
            call JefeTx_Color(Premio_TT[p * 9 + 1 + k], s__UIText_text[Premio_TT[p * 9 + 1 + k]], Premio_R[s], Premio_G[s], Premio_B[s])
            call JefeTx_Texto(Premio_TT[p * 9 + 5 + k], s__UIText_text[Premio_TT[p * 9 + 5 + k]], Premio_Des[s], 0.016)
            call JefeTx_Color(Premio_TT[p * 9 + 5 + k], s__UIText_text[Premio_TT[p * 9 + 5 + k]], 240, 236, 230)
            set k = k + 1
        endloop
    endif
    // v30c: dy es el desplazamiento hacia arriba (baja en 0,5 s y sube en los últimos 0,5 de 17).
    if Premio_T[p] < 0.5 then
        set a = RMaxBJ(0., 1. - Premio_T[p] / 0.5)
        set dy = 520. * a * a * a
    elseif Premio_T[p] > 16.5 then
        set a = RMinBJ(1., (Premio_T[p] - 16.5) / 0.5)
        set dy = 520. * a * a
    endif
    // v32h: secuencia de la baraja: (maldición * 2 + Evo) * 3 + fase (entra, quieta, sale). La Evo se fija hasta
    // que empieza la salida para que sus cartas bajen con las de recompensa.
    if Premio_T[p] <= 16.5 then
        set BarM_Ev[p] = Rush_Modo and Evo_N > 0 and Evo_Fase[p] == 1
    endif
    set an = 1
    if Premio_T[p] < 0.5 then
        set an = 0
    elseif Premio_T[p] > 16.5 then
        set an = 2
    endif
    if Mal_PremioRojo then
        set an = an + 6
    endif
    if BarM_Ev[p] then
        set an = an + 3
    endif
    if BarM_A[p] != an then
        set BarM_A[p] = an
        call SetUnitAnimationByIndex(BarM[p], an)
    endif
    call HealthBars__Place(BarM[p], cam, 961., 432.323669, 412.)
    set txt = dy < 120.
    set k = 0
    loop
        exitwhen k > 8
        if k == 0 or ModuloInteger(k - 1, 4) < 2 then
            call s__UIText_show(Premio_TT[p * 9 + k], txt, cam)
        endif
        set k = k + 1
    endloop
    if not txt then
        return
    endif
    set k = 0
    loop
        exitwhen k > 1
        set s = p * 4 + k
        // v32h: 2 cartas en X 750 y 1170 (Baraja.mdx), a la altura 330; nombre y descripción junto al icono.
        set cx = 750. + 420. * k
        set cy = 330. - dy
        call Punt_Pos(Premio_TT[p * 9 + 1 + k], cx - 62., cy - 30., 0.021)
        call Punt_Pos(Premio_TT[p * 9 + 5 + k], cx - 62., cy + 8. + 17. * (Premio_Ln[s] - 1), 0.016)
        set k = k + 1
    endloop
    // v30c: el título centrado encima de la fila.
    call Punt_Pos(Premio_TT[p * 9], 960. - StringLength(Premio_Tit) * 0.028 * 235., 330. - dy - 120., 0.028)
endfunction
''')

# ---------------- cartas: 2 que valen doble ----------------
F = 'Premio_Uno__0'
cambia_en(F, '''    if q >= 0 and q <= 6 then
        set Premio_Nom[s] = Premio_Nom[s] + " (T" + I2S(q + 1) + ")"
    endif
''', '''    if q >= 0 and q <= 6 then
        set Premio_Nom[s] = Premio_Nom[s] + " (T" + I2S(q + 1) + ")"
    endif
    // v32h: la carta vale doble (se aplica dos veces).
    if Premio_Doble then
        set Premio_Nom[s] = Premio_Nom[s] + " ×2"
    endif
''')
cambia_en(F, '''    if Premio_Ico[s] != null then
        call RemoveUnit(Premio_Ico[s])
    endif
    set Premio_Ico[s] = Punt_Pieza(p, 72. * 398. / 400., 72. * 398. / 400., IntegerTertiaryOp(i < 2, 'DMF8', 'DMF9'))
''', '')
cambia_en(F, '''    if Premio_Ico2[s] != null then
        call RemoveUnit(Premio_Ico2[s])
        set Premio_Ico2[s] = null
    endif
''', '')
cambia_en(F, '''    if i < 2 then
        call ArmC_Efecto(p, x, e, q)
    else
        set Her_TipoSel = e
        call Her_Aplicar(p, x, q)
        call Pan_Registrar(p, x, q)
    endif
''', '''    // v32h: carta 0 de Armas, carta 1 de técnicas.
    if i == 0 then
        call ArmC_Efecto(p, x, e, q)
        if Premio_Doble then
            call ArmC_Efecto(p, x, e, q)
        endif
    else
        set Her_TipoSel = e
        call Her_Aplicar(p, x, q)
        call Pan_Registrar(p, x, q)
        if Premio_Doble then
            set Her_TipoSel = e
            call Her_Aplicar(p, x, q)
            call Pan_Registrar(p, x, q)
        endif
    endif
''')
F = 'RefP_Jug'
cambia_en(F, '''    call Rush_ArmCartas(p)
    call Premio_Uno(p, 0, 0)
    // v30i: Codicia castigada: sólo 2 cartas.
    if Mal_Codi[p] then
        call Mal_Vacia(p, 1)
    else
        call Premio_Uno(p, 1, 1)
    endif
    call Rush_TecCartas(p, k0)
    call Premio_Uno(p, 2, 0)
    if Mal_Codi[p] then
        call Mal_Vacia(p, 3)
    else
        call Premio_Uno(p, 3, 1)
    endif
''', '''    // v32h: 2 cartas que valen doble (Armas y técnicas); con Codicia castigada valen una vez.
    set Premio_Doble = not Mal_Codi[p]
    call Rush_ArmCartas(p)
    call Premio_Uno(p, 0, 0)
    call Rush_TecCartas(p, k0)
    call Premio_Uno(p, 1, 0)
    set Premio_Doble = false
''')
F = 'Mal_Una'
cambia_en(F, '''    if Premio_Ico[s] != null then
        call RemoveUnit(Premio_Ico[s])
        set Premio_Ico[s] = null
    endif
    if Premio_Ico2[s] != null then
        call RemoveUnit(Premio_Ico2[s])
        set Premio_Ico2[s] = null
    endif
''', '')
cambia_en(F, '''    set Premio_Ico[s] = Punt_Pieza(p, 72. * 398. / 400., 72. * 398. / 400., Mal_Tex[m])
''', '')
cambia_en('Mal_Cartas', '        exitwhen i > 3\n', '        exitwhen i > 1\n')
cambia('                    call Mal_Sortear(p, 4, 1, 0)\n', '                    call Mal_Sortear(p, 2, 1, 0)\n')
cambia('        set Premio_Tit = "Misión cumplida · Ganaste 4 mejoras"\n',
       '        set Premio_Tit = "Misión cumplida · Ganaste 2 mejoras dobles"\n')
cambia('        set Premio_Tit = "Ganaste 4 mejoras"\n', '        set Premio_Tit = "Ganaste 2 mejoras dobles"\n')

# ---------------- Evo_Hud: 4 cartas que suben desde abajo, sin columna ----------------
reemplaza('Evo_Hud', r'''function Evo_Hud takes integer p, integer cam returns nothing
    local boolean dv
    local boolean tic = false
    local integer k = 0
    local integer m
    local integer clave
    local real dy = 0.
    local real a
    local real cx
    local real cy
    local real tam = 0.0125
    local sound snd
    if not Rush_Modo then
        return
    endif
    if not Evo_Ok[p] then
        if Evo_N == 0 then
            return
        endif
        loop
            exitwhen k > 8
            set Evo_TT[p * 12 + k] = s__UIText_createEx(Player(p), 0., 0., 1.)
            call Racha_TTQuitar(Evo_TT[p * 12 + k])
            set k = k + 1
        endloop
        set Evo_Fase[p] = 0
        set Evo_Visto[p] = -1
        set Evo_TxClave[p] = -1
        set Evo_Tiro[p] = 13
        set Evo_TV[p] = false
        set Evo_Ok[p] = true
    endif
    // Fases: 0 nada, 1 baraja (con las cartas del héroe), 3 ya jugada. v32h: sin columna; los cuadros e iconos van en
    // Baraja.mdx (BarM, Premio_Hud) y aquí sólo van los textos.
    if Evo_Visto[p] != Evo_Ver then
        set Evo_Visto[p] = Evo_Ver
        if Evo_N == 0 then
            set Evo_Fase[p] = 0
        elseif not Evo_On then
            set Evo_Fase[p] = 1
            set Evo_Tiro[p] = 0
            set Evo_Rt[p] = 0.
        elseif Evo_Fase[p] <= 1 then
            set Evo_Fase[p] = 3
        endif
    endif
    if Evo_Fase[p] == 1 and ( not Premio_On[p] or Premio_T[p] >= 16.5 ) then
        set Evo_Fase[p] = 3
    endif
    if Evo_Fase[p] != 1 then
        set Evo_Tiro[p] = 13
    endif
    set dv = HealthBars__Visible and Game_On[p] and not Shop_Open[p] and not Cua_Open[p] and Evo_N > 0 and Evo_Fase[p] == 1 and Premio_Vis[p]
    if dv and Evo_Tiro[p] < 13 then
        if Evo_Tiro[p] == 0 then
            set Evo_Tiro[p] = 1
            set Evo_Rt[p] = 0.
            set tic = true
        else
            set Evo_Rt[p] = Evo_Rt[p] + HB_Dt
            if Evo_Rt[p] >= 0.2 * Evo_Tiro[p] - 0.005 then
                set Evo_Tiro[p] = Evo_Tiro[p] + 1
                set tic = true
            endif
        endif
    endif
    if tic then
        set snd = SonP_Toma("war3mapImported\\SupTic.wav", 16, false, "DefaultEAXON", 6)
        call StopSound(snd, false, false)
        call SetSoundDuration(snd, 688)
        call SetSoundChannel(snd, 0)
        call SetSoundVolume(snd, 0)
        if GetLocalPlayer() == Player(p) then
            call SetSoundVolume(snd, 100)
        endif
        call StartSound(snd)
        set snd = null
    endif
    if dv != Evo_TV[p] then
        set Evo_TV[p] = dv
        set k = 0
        loop
            exitwhen k > 7
            call Mis_TxVer(p, Evo_TT[p * 12 + k], dv and k < Evo_N and k < 4, cam)
            set k = k + 1
        endloop
        call Mis_TxVer(p, Evo_TT[p * 12 + 8], dv, cam)
        set Evo_TxClave[p] = -1
    endif
    if not dv then
        return
    endif
    set clave = Evo_Ver * 64 + Evo_Tiro[p] * 4 + 1
    if Evo_TxClave[p] != clave then
        set Evo_TxClave[p] = clave
        set k = 0
        loop
            exitwhen k > 3 or k >= Evo_N
            set m = k
            if Evo_Tiro[p] < 13 then
                set m = ModuloInteger(k + Evo_Tiro[p] * 3, Evo_N)
            endif
            call Mis_Pon(Evo_TT[p * 12 + k], Evo_CDes[m], tam, 240, 236, 230)
            set k = k + 1
        endloop
        call Mis_Pon(Evo_TT[p * 12 + 8], "Evo enemiga de la próxima wave  (|cffffe080común|r / |cffffa040élite|r / |cffff6060jefe|r)", 0.018, 255, 90, 90)
    endif
    // v32h: suben desde abajo a la vez que bajan las de recompensa (mismo recorrido, Premio_T).
    if Premio_T[p] < 0.5 then
        set a = RMaxBJ(0., 1. - Premio_T[p] / 0.5)
        set dy = 520. * a * a * a
    endif
    set k = 0
    loop
        exitwhen k > 3 or k >= Evo_N
        set m = k
        if Evo_Tiro[p] < 13 then
            set m = ModuloInteger(k + Evo_Tiro[p] * 3, Evo_N)
        endif
        set cx = 960. + ( k - 1.5 ) * 390.
        set cy = 560. + dy
        call s__UIText_show(Evo_TT[p * 12 + k], true, cam)
        call Punt_Pos(Evo_TT[p * 12 + k], cx - 116., cy + 1060. * tam * ( Evo_CLn[m] - 1 ) / 2. - 7., tam)
        set k = k + 1
    endloop
    call s__UIText_show(Evo_TT[p * 12 + 8], true, cam)
    call Punt_Pos(Evo_TT[p * 12 + 8], 960. - 60. * 0.018 * 235., 560. - 58. + dy, 0.018)
endfunction
''')

# ---------------- resultados ----------------
F = 'PuntX_Crear'
cambia_en(F, '''                set k = 0
                loop
                    exitwhen k > 3
                    set PuntM_Bg[p * 4 + k] = Punt_Pieza(p, 172. * 412. / 400., 118. * 412. / 400., 'DSC0')
                    set k = k + 1
                endloop
''', '''                // v32h: los 4 cuadros de misión con su escudo en un modelo (Resultados.mdx).
                set ResM[p] = Cua_Pieza(p, 'upmR')
                set ResM_A[p] = -1
''')
cambia_en(F, '''                if PuntM_Ico[p * 4 + k] != null then
                    call RemoveUnit(PuntM_Ico[p * 4 + k])
                endif
                set PuntM_Ico[p * 4 + k] = Punt_Pieza(p, 48. * 380. / 400., 48. * 380. / 400., PuntM_Tex[k])
                if PuntM_Est[k] == 1 then
                    call SetUnitVertexColor(PuntM_Bg[p * 4 + k], 150, 255, 150, a8)
                elseif PuntM_Est[k] == 2 or k == 3 then
                    call SetUnitVertexColor(PuntM_Bg[p * 4 + k], 255, 120, 120, a8)
                else
                    call SetUnitVertexColor(PuntM_Bg[p * 4 + k], 255, 255, 255, a8)
                endif
''', '')
cambia_en(F, '''            if PuntM_Est[3] == 1 then
                call SetUnitVertexColor(PuntM_Bg[p * 4 + 3], 150, 255, 150, a8)
            endif
''', '')
F = 'PuntX_Hud'
cambia_en(F, '''    set shown = shown and Rush_Modo and dy > -380.
    loop''', '''    set shown = shown and Rush_Modo and dy > -380.
    // v32h: el modelo entra con el primer cuadro y saca los otros cada 0,45 s; el color sale del resultado.
    set ver = shown and Punt_T >= PuntM_Ini
    call Hud_Ver(ResM[p], ver)
    if not ver then
        set ResM_A[p] = -1
    else
        set k = PuntM_Est[0] + 3 * PuntM_Est[1] + 9 * PuntM_Est[2]
        if PuntM_Est[3] != 1 then
            set k = k + 27
        endif
        if ResM_A[p] != k then
            set ResM_A[p] = k
            call SetUnitAnimationByIndex(ResM[p], k)
        endif
        call HealthBars__Place(ResM[p], cam, 961., 432.323669 + dy, 412.)
    endif
    set k = 0
    loop''')
cambia_en(F, '''        call Hud_Ver(PuntM_Bg[p * 4 + k], ver)
        call Hud_Ver(PuntM_Ico[p * 4 + k], ver)
''', '')
cambia_en(F, '''            call HealthBars__Place(PuntM_Bg[p * 4 + k], cam, x, y, 412.)
            call HealthBars__Place(PuntM_Ico[p * 4 + k], cam, x - 50., y, 380.)
''', '')
cuerpo_px = cuerpo('PuntX_Hud').group(0)
assert '    local integer k = 0\n' in cuerpo_px, 'PuntX_Hud sin k = 0'
for v in ('Premio_Bg[', 'Premio_Ico[', 'Premio_Ico2[', 'PuntM_Bg[', 'PuntM_Ico[', 'Evo_Bg[', 'Evo_Ico['):
    assert v not in src.split('\nendglobals\n', 1)[1], v
open(sys.argv[2], 'w', encoding='latin-1', newline='').write(src)
print('v32h ok')
