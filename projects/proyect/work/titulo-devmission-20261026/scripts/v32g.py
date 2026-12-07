#!/usr/bin/env python3
"""v32g (05/12/2026): cuadros de misión (con maldiciones) y de armas MVP en un modelo cada uno. Sobre v32f.
- MisM[p] ('upmM', MisCuadro.mdx): cuadro del mapa con su cristal, cuadro de la wave (amarillo / verde / rojo) con el
  icono de la misión (piel 31, Ico_Skin) y hasta 6 cuadros de maldición debajo de los pequeños.
- ArmM[p] ('upmA', ArmCuadro.mdx): las 2 o 3 tarjetas de armas (MVP, normal, resto), sin iconos de arma.
- Las dos van fijas en el centro de la pantalla (961, 432,323669) a 412; el recorrido grande <-> pequeño lo hace la
  secuencia del modelo (cuadros_v32g.py). Mis_Hud sólo elige la secuencia cuando cambia; los textos siguen igual.
- Fuera: MisC_Bg/MisC_Ico, MalC_Bg/MalC_Ico, ArmK_Bg, Mis_ArmIco (26 unidades por jugador -> 2).
Uso: v32g.py ENTRADA.j SALIDA.j
"""
import re, sys
src = open(sys.argv[1], encoding='latin-1').read()


def cambia(v, n, veces=1):
    global src
    assert src.count(v) == veces, (src.count(v), v[:160])
    src = src.replace(v, n)


def cuerpo(nombre):
    m = re.search(r'^function %s takes.*?^endfunction\n' % nombre, src, re.M | re.S)
    assert m, nombre
    return m


def cambia_en(fun, v, n, veces=1):
    global src
    m = cuerpo(fun)
    t = m.group(0)
    assert t.count(v) == veces, (fun, t.count(v), v[:160])
    src = src[:m.start()] + t.replace(v, n) + src[m.end():]


cambia('\nendglobals\n', '''
    // v32g: cuadros de misión y de armas en un modelo cada uno.
    unit array MisM
    unit array ArmM
    integer array MisM_A
    integer array ArmM_A
    integer array MalC_N
    boolean array MalC_Ok
endglobals
''')

# Pieza de modelo: 1 unidad del modelo = 1 px a 412 de profundidad.
cambia('\nfunction Mis_Hud takes integer p, integer cam returns nothing\n', '''
// v32g: pieza de modelo con su recorrido dentro; va fija en el centro de la pantalla a 412.
function Cua_Pieza takes integer p, integer id returns unit
    local unit u = HealthBars__Dummy(id, p)
    local real s = ( 0.544 / 718.18930543 ) * 412.
    call UnitAddAbility(u, s__Interface_LOCUST_ID)
    call UnitRemoveAbility(u, s__Interface_LOCUST_ID)
    call Esc_Si(u, s, s, s)
    call Hud_Ver(u, false)
    return u
endfunction

function Mis_Hud takes integer p, integer cam returns nothing
''')

F = 'Mis_Hud'
cambia_en(F, '    local integer a8 = 0\n', '    local integer a8 = 0\n    local integer an = 0\n')
cambia_en(F, '''                set Mis_ArmIco[p * 7 + k] = Punt_Pieza(p, 84. * 380. / 400., 42. * 380. / 400., Cat_Tex[k])
''', '')
cambia_en(F, '''            set MisC_Bg[p * 3 + k] = Punt_Pieza(p, 600. * 412. / 400., 130. * 412. / 400., 'DSC0')
''', '')
cambia_en(F, '''            set ArmK_Bg[p * 3 + k] = Punt_Pieza(p, 360. * 412. / 400., 60. * 412. / 400., 'DSC0')
''', '')
cambia_en(F, '''        call SetUnitVertexColor(MisC_Bg[p * 3], 140, 200, 255, a8)
        call SetUnitVertexColor(MisC_Bg[p * 3 + 1], 255, 215, 120, a8)
        call SetUnitVertexColor(MisC_Bg[p * 3 + 2], 255, 90, 90, a8)
        call SetUnitVertexColor(ArmK_Bg[p * 3], 255, 205, 80, a8)
        call SetUnitVertexColor(ArmK_Bg[p * 3 + 1], 230, 230, 230, a8)
        call SetUnitVertexColor(ArmK_Bg[p * 3 + 2], 150, 150, 150, a8)
        set MisC_Ico[p * 3] = Punt_Pieza(p, 64. * 380. / 400., 64. * 380. / 400., 'DMB9')
''', '''        set MisM[p] = Cua_Pieza(p, 'upmM')
        set ArmM[p] = Cua_Pieza(p, 'upmA')
        set MisM_A[p] = -1
        set ArmM_A[p] = -1
''')
cambia_en(F, '''        if MisC_Ico[p * 3 + 1] != null then
            call RemoveUnit(MisC_Ico[p * 3 + 1])
        endif
        set MisC_Ico[p * 3 + 1] = Punt_Pieza(p, 64. * 380. / 400., 64. * 380. / 400., Mis_IcoId(Mis_Tipo))
''', '''        call Ico_Skin(MisM[p], Mis_IcoId(Mis_Tipo))
''')
cambia_en(F, '''        call Hud_Ver(MisC_Bg[p * 3 + k], ver)
        if MisC_Ico[p * 3 + k] != null then
            call Hud_Ver(MisC_Ico[p * 3 + k], ver)
        endif
''', '')
cambia_en(F, '''    if vis then
        if MisC_Clave[p] != clave then''', '''    call Hud_Ver(MisM[p], vis)
    if not vis then
        set MisM_A[p] = -1
    endif
    if vis then
        if MisC_Clave[p] != clave then''')
# El color de la wave lo elige la secuencia (Mis_Estado).
for r, g, b in ((130, 255, 130), (255, 100, 100), (255, 215, 120)):
    cambia_en(F, '                call SetUnitVertexColor(MisC_Bg[p * 3 + 1], %d, %d, %d, a8)\n' % (r, g, b),
              '                set an = 0\n')
cambia_en(F, '''                call EvoH_Esc(MisC_Bg[p * 3 + k], 600. * 412. / 400., 130. * 412. / 400., f)
                call HealthBars__Place(MisC_Bg[p * 3 + k], cam, cx, cy, 412.)
                if MisC_Ico[p * 3 + k] != null then
                    call EvoH_Esc(MisC_Ico[p * 3 + k], 64. * 380. / 400., 64. * 380. / 400., f)
                    call HealthBars__Place(MisC_Ico[p * 3 + k], cam, cx - 255. * f, cy, 380.)
                endif
''', '')
cambia_en(F, '''    // ---- v30m: 3 tarjetas de armas''', '''    // v32g: secuencia del modelo de misiones (grande / achica / agranda / pequeño con maldiciones).
    if vis then
        set c = 0
        if Mis_Estado == 1 then
            set c = 1
        elseif Mis_Estado == 2 then
            set c = 2
        endif
        set n = 0
        if Premio_Vis[p] then
            set n = 1
        endif
        if MisC_F[p] <= 0. then
            set an = n * 3 + c
        elseif MisC_F[p] >= 1. then
            set an = 18 + c * 7 + IMinBJ(6, MalC_N[p])
        elseif big then
            set an = 12 + n * 3 + c
        else
            set an = 6 + n * 3 + c
        endif
        if MisM_A[p] != an then
            set MisM_A[p] = an
            call SetUnitAnimationByIndex(MisM[p], an)
        endif
        call HealthBars__Place(MisM[p], cam, 961., 432.323669, 412.)
    endif
    // ---- v30m: 3 tarjetas de armas''')
cambia_en(F, '''        call Hud_Ver(ArmK_Bg[p * 3 + k], ver)
''', '')
cambia_en(F, '''            call Hud_Ver(Mis_ArmIco[p * 7 + k], ver)
''', '')
cambia_en(F, '''    if not vis then
        return
    endif
    set tam = 0.0135''', '''    call Hud_Ver(ArmM[p], vis)
    if not vis then
        set ArmM_A[p] = -1
        return
    endif
    set tam = 0.0135''')
cambia_en(F, '''        call EvoH_Esc(ArmK_Bg[p * 3 + k], 360. * 412. / 400., 60. * 412. / 400., f)
        call HealthBars__Place(ArmK_Bg[p * 3 + k], cam, cx, cy, 412.)
        if k < n then
            set c = Mvp_Lista[p * 6 + k]
            call EvoH_Esc(Mis_ArmIco[p * 7 + c], 84. * 380. / 400., 42. * 380. / 400., 0.9 * f)
            call HealthBars__Place(Mis_ArmIco[p * 7 + c], cam, cx - 132. * f, cy, 380.)
        endif
''', '')
cambia_en(F, 'call Punt_Pos(ArmK_TT[p * 3 + k], cx - 82. * f,', 'call Punt_Pos(ArmK_TT[p * 3 + k], cx - 160. * f,')
m = cuerpo(F)
t = m.group(0)
assert t.endswith('        set k = k + 1\n    endloop\nendfunction\n')
t = t[:-len('endfunction\n')] + '''    // v32g: secuencia del modelo de armas (fila / apila / desapila / columna; +1 con 3 tarjetas).
    set an = 0
    if n > 2 then
        set an = 1
    endif
    if ArmK_F[p] >= 1. then
        set an = an + 6
    elseif ArmK_F[p] > 0. then
        if Mis_Previa() then
            set an = an + 4
        else
            set an = an + 2
        endif
    endif
    if ArmM_A[p] != an then
        set ArmM_A[p] = an
        call SetUnitAnimationByIndex(ArmM[p], an)
    endif
    call HealthBars__Place(ArmM[p], cam, 961., 432.323669, 412.)
endfunction
'''
src = src[:m.start()] + t + src[m.end():]

# Maldiciones: sólo textos; los cuadros e iconos van en el modelo (cuántos, MalC_N).
F = 'MalC_Hud'
cambia_en(F, 'if not on and MalC_Bg[p * 6] != null then', 'if not on and MalC_Ok[p] then')
cambia_en(F, 'if MalC_Bg[p * 6] == null then', 'if not MalC_Ok[p] then')
cambia_en(F, '''            set MalC_Bg[p * 6 + k] = Punt_Pieza(p, 600. * 412. / 400., 130. * 412. / 400., 'DSC0')
            call SetUnitVertexColor(MalC_Bg[p * 6 + k], 255, 120, 120, a8)
''', '')
cambia_en(F, '''            set MalC_M[p * 6 + k] = -1
            set k = k + 1''', '''            set MalC_M[p * 6 + k] = -1
            set MalC_Ok[p] = true
            set k = k + 1''')
cambia_en(F, '''                if MalC_Ico[p * 6 + k] != null then
                    call RemoveUnit(MalC_Ico[p * 6 + k])
                endif
                set MalC_Ico[p * 6 + k] = Punt_Pieza(p, 40. * 380. / 400., 40. * 380. / 400., Mal_Tex[m])
''', '')
cambia_en(F, '    set n = k\n', '    set n = k\n    set MalC_N[p] = n\n')
cambia_en(F, '''        call Hud_Ver(MalC_Bg[p * 6 + k], on)
        call Hud_Ver(MalC_Ico[p * 6 + k], on)
''', '')
cambia_en(F, '''            call EvoH_Esc(MalC_Bg[p * 6 + k], 600. * 412. / 400., 130. * 412. / 400., 0.45)
            call HealthBars__Place(MalC_Bg[p * 6 + k], cam, 1740., y, 412.)
            call HealthBars__Place(MalC_Ico[p * 6 + k], cam, 1740. - 112., y, 380.)
''', '')
for v in ('MisC_Bg[', 'MisC_Ico[', 'MalC_Bg[', 'MalC_Ico[', 'ArmK_Bg[', 'Mis_ArmIco['):
    assert v not in src.split('\nendglobals\n', 1)[1], v
open(sys.argv[2], 'w', encoding='latin-1', newline='').write(src)
print('v32g ok')
