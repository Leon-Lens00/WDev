#!/usr/bin/env python3
"""v30r (04/12/2026), sobre v30q. Auditoría de Leon: R más ligeras y presupuesto de texttags.
- Yetix (Era de hielo): pingüinos deslizantes con camino de hielo cada 8 pasos (antes 4) y golpe cada 2 pasos;
  impacto final con 4 caminos (antes 8). Congelar: el efecto de hielo sólo en congelaciones de 1 s o más (las de la
  lluvia, 0,5 s, congelan igual sin efecto).
- Lob (estampida de la Luna de sangre y de la E): como mucho 3 explosiones de sangre por paso (antes una por mordido).
- Shinigami (Infierno encadenado) y Tótem del trueno: la atracción mueve el doble cada 4 pasos (antes cada 2): misma
  velocidad, la mitad de búsquedas y comprobaciones de suelo.
- Ivan (Ocaso): frena a los del área cada 5 pasos (antes cada paso, búsqueda en 1300).
- Texttags: barras de enemigos 16 (antes 24); los 10 textos de la selección se borran al salir del título; avisos de
  luz y de Refuerzo, Mutación Evo antigua y súper élite crean su texttag sólo mientras se ven (TT_Vivo).
Uso: v30r.py ENTRADA_V30Q.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'Mis_FinT' in src and 'v30r:' not in src and 'Lan_Reg' not in src
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


def funcion(nombre):
    m = re.search(r'^ *function ' + nombre + r' takes.*?^ *endfunction\n', src, re.S | re.M)
    assert m, nombre
    return m.group(0)


def cambia_en(nombre, viejo, nuevo, veces=1):
    global src
    f = funcion(nombre)
    viejo, nuevo = U(viejo), U(nuevo)
    assert f.count(viejo) == veces, (nombre, f.count(viejo), viejo[:160])
    src = src.replace(f, f.replace(viejo, nuevo))


def reemplaza(nombre, nuevo):
    global src
    f = funcion(nombre)
    src = src.replace(f, U(nuevo.lstrip('\n')))


def antes_de(nombre, codigo):
    global src
    f = funcion(nombre)
    src = src.replace(f, U(codigo.lstrip('\n')) + '\n' + f)


def despues_de(nombre, codigo):
    global src
    f = funcion(nombre)
    src = src.replace(f, f + '\n' + U(codigo.lstrip('\n')))


# ---------------------------------------------------------------- Yetix
cambia_en('Ytx_PasoDesliza', '''        call Lyx_Golpe(Ink_P[i], Ink_Fac[i], Ink_AFac[i], Ink_X[i], Ink_Y[i], 110., 250., 1., Ink_G[i])
        if ModuloInteger(Ink_K[i], 4) == 0 then''', '''        // v30r: golpe cada 2 pasos (avanza 40 entre golpes con 110 de radio: no se salta a nadie) y camino cada 8 (antes 4).
        if ModuloInteger(Ink_K[i], 2) == 0 then
            call Lyx_Golpe(Ink_P[i], Ink_Fac[i], Ink_AFac[i], Ink_X[i], Ink_Y[i], 110., 250., 1., Ink_G[i])
        endif
        if ModuloInteger(Ink_K[i], 8) == 0 then''')
cambia_en('Ytx_EraImpacto', '''        exitwhen j >= 8
        call Ytx_Senda(i, x + 0.5 * r * Cos(j * bj_PI / 4.), y + 0.5 * r * Sin(j * bj_PI / 4.))''', '''        // v30r: 4 caminos (antes 8).
        exitwhen j >= 4
        call Ytx_Senda(i, x + 0.5 * r * Cos(j * bj_PI / 2.), y + 0.5 * r * Sin(j * bj_PI / 2.))''')
cambia_en('Ytx_Congelar', '''    set Frz_E[Frz_N] = AddSpecialEffectTarget("Abilities\\\\Spells\\\\Undead\\\\FreezingBreath\\\\FreezingBreathTargetArt.mdl", u, "origin")''', '''    // v30r: el efecto de hielo sólo si dura 1 s o más (la lluvia de la R congela 0,5 s a decenas a la vez).
    if s >= 1. then
        set Frz_E[Frz_N] = AddSpecialEffectTarget("Abilities\\\\Spells\\\\Undead\\\\FreezingBreath\\\\FreezingBreathTargetArt.mdl", u, "origin")
    else
        set Frz_E[Frz_N] = null
    endif''')

# ---------------------------------------------------------------- Lob
cambia_en('Lob_PasoEstampida', '    local unit u\n', '    local unit u\n    local integer c = 0\n')
cambia_en('Lob_PasoEstampida', '''        call Lob_Pieza('hLk7', GetUnitX(u), GetUnitY(u), 2.6 * Ink_AFac[i], 23)
''', '''        // v30r: como mucho 3 explosiones de sangre por paso.
        if c < 3 then
            call Lob_Pieza('hLk7', GetUnitX(u), GetUnitY(u), 2.6 * Ink_AFac[i], 23)
        endif
        set c = c + 1
''')

# ---------------------------------------------------------------- atracciones
cambia_en('Shi_PasoInfierno', '''    if k >= 12 and k < 333 and ModuloInteger(k, 2) == 0 then
        call Cop_Atraer(p, x, y, r, 8., 450.)''', '''    // v30r: el doble cada 4 pasos (antes 8 cada 2).
    if k >= 12 and k < 333 and ModuloInteger(k, 4) == 0 then
        call Cop_Atraer(p, x, y, r, 16., 450.)''')
cambia_en('Cop_T13', '''        if ModuloInteger(Cop_K[i], 2) == 0 then
            call Cop_Atraer(Cop_P[i], Cop_X[i], Cop_Y[i], 600., 6., 150.)''', '''        if ModuloInteger(Cop_K[i], 4) == 0 then
            // v30r: el doble cada 4 pasos (antes 6 cada 2).
            call Cop_Atraer(Cop_P[i], Cop_X[i], Cop_Y[i], 600., 12., 150.)''')

# ---------------------------------------------------------------- barras de enemigos
cambia('constant function Barras_ENEMIGOS takes nothing returns integer\n    return 24\n', 'constant function Barras_ENEMIGOS takes nothing returns integer\n    // v30r: 16 (antes 24): son texttags en todos los clientes.\n    return 16\n')

# ---------------------------------------------------------------- Ivan
cambia_en('Ivn_OcasoPaso', '''    call Cop_FrenarArea(p, x, y, r, 0.3)
''', '''    // v30r: cada 5 pasos (antes cada paso, 1300 de radio); el frenado dura 0,3 s y se renueva antes de acabar.
    if ModuloInteger(k, 5) == 0 then
        call Cop_FrenarArea(p, x, y, r, 0.3)
    endif
''')

# ---------------------------------------------------------------- texttags bajo demanda
antes_de('Racha_TTCrear', '''
// v30r: el texttag de ui existe sólo mientras on (uno oculto también ocupa uno de los 100 de cada cliente). Al volver
// recupera texto, tamaño y color guardados por JefeTx y su visibilidad.
function TT_Vivo takes integer p, integer ui, boolean on returns nothing
    local texttag t
    if ui == 0 or GetLocalPlayer() != Player(p) then
        return
    endif
    if on then
        if s__UIText_text[ui] == null then
            set t = CreateTextTag()
            set s__UIText_text[ui] = t
            call SetTextTagPermanent(t, true)
            call SetTextTagVisibility(t, false)
            call SetTextTagPosUnit(t, s__UIText_dummy[ui], 0)
            if JefeTx_En[ui] then
                call JefeTx_Alta(ui, t)
                call SetTextTagColor(t, JefeTx_Mezcla(JefeTx_R[ui], 11), JefeTx_Mezcla(JefeTx_G[ui], 16), JefeTx_Mezcla(JefeTx_B[ui], 34), 255)
            endif
            if JefeTx_ConTexto[ui] then
                call SetTextTagText(t, JefeTx_Tinte(JefeTx_S[ui]), JefeTx_Z[ui])
            endif
            if s__UIText_displayed[ui] then
                call SetTextTagVisibility(t, true)
            endif
            set t = null
        endif
    elseif s__UIText_text[ui] != null then
        call DestroyTextTag(s__UIText_text[ui])
        set s__UIText_text[ui] = null
    endif
endfunction
''')
cambia_en('Ref_Hud', '''    set v = Ref_On and not Ref_Dado[p] and HealthBars__Visible and Game_On[p] and not Shop_Open[p]
''', '''    set v = Ref_On and not Ref_Dado[p] and HealthBars__Visible and Game_On[p] and not Shop_Open[p]
    call TT_Vivo(p, Ref_UI[p], v)
    call TT_Vivo(p, Ref_UI2[p], v)
''')
cambia_en('Aviso_Hud', '''    set v = Aviso_T[p] > 0. and HealthBars__Visible and Game_On[p] and not Shop_Open[p]
''', '''    set v = Aviso_T[p] > 0. and HealthBars__Visible and Game_On[p] and not Shop_Open[p]
    call TT_Vivo(p, Aviso_UI[p], v)
    call TT_Vivo(p, Aviso_UI2[p], v)
    call TT_Vivo(p, Aviso_UI3[p], v)
''')
cambia_en('Mut_Hud', '''    set shown = Mut_T >= 0. and HealthBars__Visible and Game_On[p] and not Shop_Open[p]
''', '''    set shown = Mut_T >= 0. and HealthBars__Visible and Game_On[p] and not Shop_Open[p]
    // v30r: textos sólo mientras se ve.
    call TT_Vivo(p, Mut_TT[p * 4], shown)
    call TT_Vivo(p, Mut_TT[p * 4 + 1], shown)
    call TT_Vivo(p, Mut_TT[p * 4 + 2], shown)
    call TT_Vivo(p, Mut_TT[p * 4 + 3], shown)
''')
cambia_en('Sup_Hud', '''    set shown = Sup_Fase[p] != 0 and i >= 0 and HealthBars__Visible and Game_On[p] and not Shop_Open[p]
''', '''    set shown = Sup_Fase[p] != 0 and i >= 0 and HealthBars__Visible and Game_On[p] and not Shop_Open[p]
    // v30r: textos sólo mientras se ve.
    call TT_Vivo(p, Sup_TT[p * 5], shown)
    call TT_Vivo(p, Sup_TT[p * 5 + 1], shown)
    call TT_Vivo(p, Sup_TT[p * 5 + 2], shown)
    call TT_Vivo(p, Sup_TT[p * 5 + 3], shown)
    call TT_Vivo(p, Sup_TT[p * 5 + 4], shown)
''')

# ---------------------------------------------------------------- textos de la selección
cambia_en('Title_Cleanup', '''    call DisableTrigger(Title_HitTrig)
''', '''    call DisableTrigger(Title_HitTrig)
    // v30r: los 10 textos de técnicas y el nombre de la selección ya no hacen falta (ocupaban 11 texttags en todos).
    loop
        exitwhen i > 9
        if Hab_Tag[i] != null then
            call DestroyTextTag(Hab_Tag[i])
            set Hab_Tag[i] = null
        endif
        set i = i + 1
    endloop
    set i = 0
    if Hab_NomTag != null then
        call DestroyTextTag(Hab_NomTag)
        set Hab_NomTag = null
    endif
''')

out = src.replace('\n', '\r\n') if crlf else src
Path(sys.argv[2]).write_bytes(out.encode('latin-1'))
print('v30r listo')
