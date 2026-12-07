#!/usr/bin/env python3
"""v32k (05/12/2026): HUD arriba y piezas sin ShowUnit. Sobre v32j.
Leon: «Rifle mas su barra, Dash, y Luz, moveremos en un solo textag junto al nombre del jugador ... la animacion de los
cuadros de armas ya lo mandarian arriba a la ezquina izquierda ... la misiones y madiciones deberian ir arriba a la
ezquina derecha, donde esta el texto de wave, y a su izquierda ya iria el texto de wave ... no hay que ocultar los
dummys con hide, ya que se les habilita su circulo de seleccion».
- Arma (con su barra), dash y luz van en el texttag del nombre sobre el héroe (un solo texto, 4 renglones); fuera
  los 3 textos de la esquina.
- Cuadros (MisCuadro/ArmCuadro de cuadros_v32k.py): armas en columna arriba a la izquierda (y 64 + 44k), misiones
  arriba a la derecha (y 75 / 147), maldiciones debajo (y 215 + 62k); textos a la par. Texto de la wave y de los
  jefes alineado a la derecha en x 1575 (a la izquierda de las misiones).
- Hud_Ver ya no usa ShowUnit (una unidad Locust que se oculta y vuelve a mostrar queda seleccionable): oculta con
  escala 0 y al mostrar vuelve a la escala guardada en Esc_HT (o 1). Marca propia en UI_HT (clave 1 / 2);
  HealthBars__Place, indicadores, bolsas y muestras la usan en lugar de IsUnitHidden. Esc_Si/Esc_Pon guardan la
  escala de una pieza oculta sin aplicarla. Las piezas que se creaban con ShowUnit(false) (Sup_HudCrear) y el
  interruptor U pasan por Hud_Ver.
Uso: v32k.py ENTRADA.j SALIDA.j
"""
import re, sys
src = open(sys.argv[1], encoding='latin-1').read()


def u(t):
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
    // v32k: arma, dash y luz en el texto del nombre del héroe.
    string array Arm_Lin
    string array Dash_Lin
    string array Bat_Lin
    integer array Hud_LinV
    integer array Barras_HTv
endglobals
''')

# ---- piezas: escala 0 en lugar de ShowUnit
cambia('\nfunction HealthBars__Place takes unit u,integer cam,real px,real py,real range returns nothing\n', '''
// v32k: pieza oculta por Hud_Ver (escala 0, sin ShowUnit: con ShowUnit la unidad Locust vuelve a ser seleccionable).
function Hud_Oculto takes unit u returns boolean
    local integer h = GetHandleId(u)
    return LoadBoolean(UI_HT, 1, h) and LoadUnitHandle(UI_HT, 2, h) == u
endfunction

function HealthBars__Place takes unit u,integer cam,real px,real py,real range returns nothing
''')
F = 'HealthBars__Place'
cambia_en(F, 'IsUnitHidden(u)', 'Hud_Oculto(u)', 2)
F = 'Hud_Ver'
cambia_en(F, '''    local integer i
    if u == null or IsUnitHidden(u) != b then
        return
    endif
''', '''    local integer i
    local integer h
    if u == null or Hud_Oculto(u) != b then
        return
    endif
    set h = GetHandleId(u)
''')
cambia_en(F, '''        call ShowUnit(u, true)
''', '''        call SaveBoolean(UI_HT, 1, h, false)
        if LoadUnitHandle(Esc_HT, h, 0) == u then
            call SetUnitScale(u, LoadReal(Esc_HT, h, 1), LoadReal(Esc_HT, h, 2), LoadReal(Esc_HT, h, 3))
        else
            call SetUnitScale(u, 1., 1., 1.)
        endif
''')
cambia_en(F, '''        call ShowUnit(u, false)
''', '''        call SaveUnitHandle(UI_HT, 2, h, u)
        call SaveBoolean(UI_HT, 1, h, true)
        call SetUnitScale(u, 0., 0., 0.)
''')
# Esc_Si / Esc_Pon van antes que UI_HT/Hud_Oculto: comprueban la marca a mano.
cambia_en('Esc_Si', '''    call SaveReal(Esc_HT, h, 3, z)
    call SetUnitScale(u, x, y, z)
''', '''    call SaveReal(Esc_HT, h, 3, z)
    // v32k: oculta (escala 0): sólo se guarda.
    if LoadBoolean(UI_HT, 1, h) and LoadUnitHandle(UI_HT, 2, h) == u then
        return
    endif
    call SetUnitScale(u, x, y, z)
''')
cambia_en('Esc_Pon', '''    local integer h = GetHandleId(u)
    if HaveSavedHandle(Esc_HT, h, 0) then
''', '''    local integer h = GetHandleId(u)
    // v32k: pieza oculta: se guarda y no se aplica.
    if LoadBoolean(UI_HT, 1, h) and LoadUnitHandle(UI_HT, 2, h) == u then
        call SaveUnitHandle(Esc_HT, h, 0, u)
        call SaveReal(Esc_HT, h, 1, x)
        call SaveReal(Esc_HT, h, 2, y)
        call SaveReal(Esc_HT, h, 3, z)
        return
    endif
    if HaveSavedHandle(Esc_HT, h, 0) then
''')
for fn, n in (('DevJefe_Poner', None), ('DevJefeB_Poner', None), ('Bolsa_Poner', None), ('Ico_Skin', None),
              ('Res_Poner', None), ('Mst_Poner', None)):
    m = cuerpo(fn)
    t = m.group(0)
    c = t.count('IsUnitHidden(')
    assert c > 0, fn
    src = src[:m.start()] + t.replace('IsUnitHidden(', 'Hud_Oculto(') + src[m.end():]
cambia_en('Sup_HudCrear', '        call ShowUnit(u, false)\n', '        call Hud_Ver(u, false)\n', 2)
reemplaza('HealthBarsSetVisible', '''function HealthBarsSetVisible takes boolean flag returns nothing
    local integer p= 0
    set HealthBars__Visible=flag
    loop
        exitwhen p > 11
        if HealthBars__Bound[p] then
            // v32k: piezas sin ShowUnit (el panel de vida ya no se usa; la barra del objetivo la lleva HB_Jugador).
            call Hud_Ver(HealthBars__HeroBars[p], false)
            call Hud_Ver(HealthBars__Icons[p], false)
            call s__UIText_show(HealthBars__HeroValues[p],flag , HealthBars__Cams[p])
            if HealthBars__EnemyBars[p] != null and not flag then
                call Hud_Ver(HealthBars__EnemyBars[p], false)
            endif
            call s__UIText_show(HealthBars__EnemyValues[p],flag and HealthBars__Target != null , HealthBars__Cams[p])
        endif
        set p=p + 1
    endloop
endfunction
''')

# ---- arma, dash y luz en el texto del nombre
cambia_en('Arm_Hud', '''    call s__UIText_show(Bat_UI[p], shown, cam)
    call s__UIText_show(Arm_NombreUI[p], shown, cam)
    call s__UIText_show(Dash_CargaUI[p], shown, cam)
''', '''    // v32k: arma, dash y luz van en el texto del nombre del héroe (Barras_Heroes).
    call s__UIText_show(Bat_UI[p], false, cam)
    call s__UIText_show(Arm_NombreUI[p], false, cam)
    call s__UIText_show(Dash_CargaUI[p], false, cam)
''')
cambia_en('Arm_Hud', '''    call Arm_TextoX(Arm_NombreUI[p], s, 0.015, 40., 58.)
''', '''    if s != Arm_Lin[p] then
        set Arm_Lin[p] = s
        set Hud_LinV[p] = Hud_LinV[p] + 1
    endif
''')
cambia_en('Dash_Hud', '''    call Arm_TextoX(Dash_CargaUI[p], s, 0.012, 40., 86.)
''', '''    if s != Dash_Lin[p] then
        set Dash_Lin[p] = s
        set Hud_LinV[p] = Hud_LinV[p] + 1
    endif
''')
cambia_en('Bat_Hud', '''    call Arm_TextoX(Bat_UI[p], s, 0.012, 40., 110.)
''', '''    if s != Bat_Lin[p] then
        set Bat_Lin[p] = s
        set Hud_LinV[p] = Hud_LinV[p] + 1
    endif
''')
F = 'Barras_Heroes'
cambia_en(F, '''                set Barras_HeroeEstado[p] = -1
            endif''', '''                set Barras_HeroeEstado[p] = -1
                set Barras_HTv[p] = -1
            endif''')
cambia_en(F, '''                call JefeTx_Texto(7000 + p, Barras_Heroe[p], Barras_Nombre(p), 0.018)
''', '')
cambia_en(F, '''            // v24l: más alta (antes 175) para no tapar la unidad.
            call SetTextTagPos(Barras_Heroe[p], GetUnitX(u) - 42., GetUnitY(u), 305. + GetUnitFlyHeight(u))''',
'''            // v32k: nombre, arma, dash y luz en un texto (crece hacia arriba desde su último renglón).
            if Hud_LinV[p] != Barras_HTv[p] then
                set Barras_HTv[p] = Hud_LinV[p]
                call JefeTx_Texto(7000 + p, Barras_Heroe[p], Barras_Nombre(p) + "|n" + Arm_Lin[p] + "|n" + Dash_Lin[p] + "|n" + Bat_Lin[p], 0.014)
            endif
            call SetTextTagPos(Barras_Heroe[p], GetUnitX(u) - 62., GetUnitY(u), 290. + GetUnitFlyHeight(u))''')

# ---- posiciones: cuadros arriba, wave a su izquierda
cambia_en('Mis_Hud', '''            set sy = 316. + 72. * k''', '''            set sy = 75. + 72. * k''')
cambia_en('Mis_Hud', '''        set cy = 480. + ( 150. + 44. * k - 480. ) * e''', '''        set cy = 480. + ( 64. + 44. * k - 480. ) * e''')
cambia_en('MalC_Hud', '''            set y = 460. + 62. * k''', '''            set y = 215. + 62. * k''')
cambia_en('Ronda_Hud', '''    local real xr = 1890.''', '''    local real xr = 1575.''')
cambia_en('JefeBarra_Poner', '''(1890. - I2R(StringLength(label) - 10) * 0.015 * 470. - 960.) / 728.''',
          '''(1575. - I2R(StringLength(label) - 10) * 0.015 * 470. - 960.) / 728.''')


# ---- habilidades (Leon: «reduscamos sus tick ... el danio debera ser igual ... quitar efectos inecesarios»)
F = 'Ivn_OcasoPaso__0'
cambia_en(F, '''    if ModuloInteger(k, 5) == 0 then
        call Cop_FrenarArea(p, x, y, r, 0.3)
    endif''', '''    // v32k: frenado cada 10 pasos (1 s, antes cada 0,5 s), dura 1,1 s.
    if ModuloInteger(k, 10) == 0 then
        call Cop_FrenarArea(p, x, y, r, 1.1)
    endif''')
cambia_en(F, '''        call Cop_Anillo(x, y, r, 12)
''', '''        // v32k: sin el anillo de 12 polvos cada 0,5 s (el sigilo ya marca el borde).
''')
cambia_en(F, '''    if k >= 20 and k < 59 and ModuloInteger(k - 20, 3) == 0 then
        set n = (k - 20) / 3
        call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Human\\\\ReviveHuman\\\\ReviveHuman.mdl", x + GetRandomReal(-e, e), y + GetRandomReal(-e, e)))
        call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Other\\\\Monsoon\\\\MonsoonBoltTarget.mdl", x + GetRandomReal(-e, e), y + GetRandomReal(-e, e)))
        call DestroyEffect(AddSpecialEffect("Objects\\\\Spawnmodels\\\\Undead\\\\UCancelDeath\\\\UCancelDeath.mdl", x + GetRandomReal(-e, e), y + GetRandomReal(-e, e)))
''', '''    // v32k: cada 0,6 s (antes 0,3) y 2 efectos sueltos en lugar de 4.
    if k >= 20 and k < 59 and ModuloInteger(k - 20, 6) == 0 then
        set n = (k - 20) / 3
        call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Human\\\\ReviveHuman\\\\ReviveHuman.mdl", x + GetRandomReal(-e, e), y + GetRandomReal(-e, e)))
''')
cambia_en(F, '''    if k >= 65 and k <= 83 and ModuloInteger(k - 65, 2) == 0 then''', '''    if k >= 65 and k <= 83 and ModuloInteger(k - 65, 4) == 0 then''')
F = 'Fnx_PasoRayos__0'
cambia_en(F, '''    if ModuloInteger(Fnx_K[i], 2) == 0 then
        call Fnx_Choque(i, Fnx_U[i])''', '''    // v32k: choque una vez por vuelta de 33 pasos (cada enemigo ya sólo podía recibirlo una vez en ella).
    if ModuloInteger(Fnx_K[i], 33) == 0 then
        call Fnx_Choque(i, Fnx_U[i])''')
cambia_en(F, '''    if ModuloInteger(Fnx_K[i], 5) == 0 then
        call Fnx_Fuego(p, x1, y1)''', '''    if ModuloInteger(Fnx_K[i], 10) == 0 then
        call Fnx_Fuego(p, x1, y1)''')
cambia_en(F, '''    if ModuloInteger(Fnx_K[i], 8) == 0 then
        call Fnx_QuemaR(p, x1, y1, bx, by, 400., 50., 15.)
        call Fnx_QuemaR(p, x2, y2, bx, by, 400., 0., 15.)''', '''    // v32k: rayo cada 32 pasos (~1 s, antes cada 8) con el daño ×4: mismo total.
    if ModuloInteger(Fnx_K[i], 32) == 0 then
        call Fnx_QuemaR(p, x1, y1, bx, by, 400., 200., 60.)
        call Fnx_QuemaR(p, x2, y2, bx, by, 400., 0., 60.)''')
cambia_en(F, '''    if ModuloInteger(Fnx_K[i], 7) == 0 then''', '''    if ModuloInteger(Fnx_K[i], 14) == 0 then''')

# ---- v32k: resto de las R (Leon: «verifica tambien las demas R»)
F = 'Cop_T24__0'
cambia_en(F, '''        call Cop_Anillo(cx, cy, r * 0.33, 10)
        call Cop_Anillo(cx, cy, r * 0.66, 16)
        call Cop_Anillo(cx, cy, r * 0.95, 22)''', '''        // v32k: un anillo de 16 al borde (antes 3 anillos, 48 efectos de golpe).
        call Cop_Anillo(cx, cy, r * 0.95, 16)''')
cambia_en(F, '''ModuloInteger(Cop_K[i], 9) == 0 and Cop_N < 185 then''', '''ModuloInteger(Cop_K[i], 18) == 0 and Cop_N < 185 then''')
cambia_en(F, '''                set Cop_D[j] = 250.''', '''                // v32k: la mitad de rocas (cada 18 pasos) con el doble de daño.
                set Cop_D[j] = 500.''')
F = 'Cop_T26__0'
cambia_en(F, '''        call Cop_Anillo(cx, cy, r * 0.5, 12)
        call Cop_Anillo(cx, cy, r * 0.95, 20)''', '''        // v32k: un anillo de 16 (antes 2, 32 efectos).
        call Cop_Anillo(cx, cy, r * 0.95, 16)''')
cambia_en(F, '''ModuloInteger(Cop_K[i], 6) == 0 then
        set a = GetRandomReal(0., 2. * bj_PI)''', '''ModuloInteger(Cop_K[i], 18) == 0 then
        // v32k: rayo de la tormenta cada 18 pasos (antes 6) con el triple de daño.
        set a = GetRandomReal(0., 2. * bj_PI)''')
cambia_en(F, '''Cop_Area(p, null, 0., x, y, 180., 200.))''', '''Cop_Area(p, null, 0., x, y, 180., 600.))''')
F = 'Cop_T27__0'
cambia_en(F, '''    if ModuloInteger(Cop_K[i], 2) == 0 then''', '''    // v32k: el kodo busca cada 4 pasos (avanza 132, menos que su diámetro de 300); cada enemigo sigue una vez por kodo.
    if ModuloInteger(Cop_K[i], 4) == 0 then''')
cambia_en(F, '''    if ModuloInteger(Cop_K[i], 6) == 0 then''', '''    if ModuloInteger(Cop_K[i], 12) == 0 then''')
F = 'Shi_PasoInfierno'
cambia_en(F, '''ModuloInteger(k, 4) == 0 then
        call Cop_Atraer(p, x, y, r, 16., 450.)''', '''ModuloInteger(k, 8) == 0 then
        // v32k: cada 8 pasos con el doble de tirón (antes cada 4).
        call Cop_Atraer(p, x, y, r, 32., 450.)''')
cambia_en(F, '''    if k >= 30 and k < 333 and ModuloInteger(k, 10) == 0 then
        call Shi_Golpe(p, Ink_Fac[i], Ink_AFac[i], x, y, 1500., 90., 0., null)''', '''    // v32k: cada 30 pasos (~1 s, antes cada 10) con el triple de daño.
    if k >= 30 and k < 333 and ModuloInteger(k, 30) == 0 then
        call Shi_Golpe(p, Ink_Fac[i], Ink_AFac[i], x, y, 1500., 270., 0., null)''')
cambia_en('Lob_PasoEstampida', '''        if c < 3 then''', '''        // v32k: una explosión de sangre por paso (antes 3).
        if c < 1 then''')
for v in ('DevJefeB_Icono[p]', 'DevJefeB_Esfera[p]', 'DevJefe_Icono[p]', 'DevJefe_Esfera[p]'):
    cambia_en('DevJefe_Aparece', 'call ShowUnit(%s, false)' % v, 'call Hud_Ver(%s, false)' % v)
cuerpo_g = src.split('\nendglobals\n', 1)[1]
open(sys.argv[2], 'w', encoding='latin-1', newline='').write(src)
print('v32k ok')
