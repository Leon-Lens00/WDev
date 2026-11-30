#!/usr/bin/env python3
"""v27f (28/11/2026), sobre v27e. Peticiones de Leon tras ver v27e:

1. Los enemigos que salen de los portales se lanzan como los refuerzos del jefe (Lanz_Empezar a DevWave_Destino).
2. Pasiva del Tauren al nivel de la de Cairne: en lugar de la roca, uno de los espíritus de su R (Tauren grande, pieza
   19) salta sobre el enemigo con más vida cerca del golpeado (como la marca de Cairne), con el triple de área que la
   onda de la pasiva (900 + 75 por tier) y más daño (400 + 1200 × curva del tier). Una vez cada 3 s como mucho.
   La onda de cada golpe (Enc_Onda) sigue igual.
3. W del Tauren: el tótem, más grande (×2,2, como los de la R de Cairne).
4. Barras de los dos jefes más pequeñas (×0,6, pegadas al borde derecho) y sus nombres a 0,6; el texto del % a 0,013.
Uso: v27f.py ENTRADA_V27E.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:200])
    src = src.replace(viejo, nuevo)


def funcion(nombre):
    m = re.search(r'^( *)function ' + re.escape(nombre) + r' takes[^\n]*\n', src, re.M)
    assert m, nombre
    fin = src.index('\n' + m.group(1) + 'endfunction\n', m.end()) + len(m.group(1)) + len('endfunction\n') + 1
    return src[m.start():fin]


def cambia_en(nombre, viejo, nuevo):
    """Como cambia, sólo dentro de la función nombre."""
    global src
    f = funcion(nombre)
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(f) == 1 and f.count(viejo) == 1, (f.count(viejo), viejo[:120])
    src = src.replace(f, f.replace(viejo, nuevo))


def antes_funcion(nombre, texto):
    global src
    f = funcion(nombre)
    assert src.count(f) == 1
    src = src.replace(f, U(texto) + '\n' + f)


# 1. Portales: lanzados como los refuerzos del jefe.
cambia('''            set Por_Creando = true
            set Por_K = k
            call WaveRegisterExternalUnit(j, u, false)
            set Por_Creando = false''', '''            set Por_Creando = true
            set Por_K = k
            call WaveRegisterExternalUnit(j, u, false)
            set Por_Creando = false
            // v27f: sale lanzado desde el portal, como los refuerzos del jefe.
            call DevWave_Destino(Por_X[i], Por_Y[i])
            set Lanz_Choca = DevWave_LzC
            call Lanz_Empezar(u, DevWave_LzX, DevWave_LzY)
            set Lanz_Choca = false''')

# 2. Pasiva del Tauren: espíritu de la R sobre el enemigo con más vida.
antes_funcion('Prc_Golpe', '''// v27f: pasiva del Tauren (Leon: al nivel de la de Cairne). Elige, a 400 del golpeado, al enemigo con más vida máxima
// (como Cop_MarcaHacer) y un espíritu de la R (pieza 19) salta sobre él: área 900 + 75 por tier (el triple de la onda),
// 400 + 1200 × curva de daño, aturde 1 s.
function Cop_EspirituPasiva takes integer p, unit blanco returns nothing
    local unit src = Cop_Fuente(p)
    local player o = Player(p)
    local unit u
    local unit mejor = null
    local integer i
    local integer t = IMinBJ(7, IMaxBJ(1, Rush_TNiv[p * 200 + 69]))
    local real a = GetRandomReal(0., 2. * bj_PI)
    local real x
    local real y
    if Cop_Enum == null then
        set Cop_Enum = CreateGroup()
    endif
    call GroupEnumUnitsInRange(Cop_Enum, GetUnitX(blanco), GetUnitY(blanco), 400., null)
    loop
        set u = FirstOfGroup(Cop_Enum)
        exitwhen u == null
        call GroupRemoveUnit(Cop_Enum, u)
        if s__GroundCollision_isTarget(u, src, o) then
            if mejor == null or GetUnitState(u, UNIT_STATE_MAX_LIFE) > GetUnitState(mejor, UNIT_STATE_MAX_LIFE) then
                set mejor = u
            endif
        endif
    endloop
    if mejor == null then
        set mejor = blanco
    endif
    set x = GetUnitX(mejor) + 600. * Cos(a)
    set y = GetUnitY(mejor) + 600. * Sin(a)
    if not Cop_Dentro(x, y) then
        set x = GetUnitX(mejor) + 250. * Cos(a)
        set y = GetUnitY(mejor) + 250. * Sin(a)
    endif
    set i = Cop_Nuevo(p, 19)
    if i >= 0 then
        call Cop_Unidad(i, 'hCp0', x, y, a + bj_PI)
        call SetUnitScale(Cop_U[i], 2.2, 2.2, 2.2)
        call Cop_Volador(Cop_U[i])
        call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Orc\\\\AncestralSpirit\\\\AncestralSpiritCaster.mdl", x, y))
        set Cop_SX[i] = x
        set Cop_SY[i] = y
        set Cop_TX[i] = GetUnitX(mejor)
        set Cop_TY[i] = GetUnitY(mejor)
        set Cop_NT[i] = 22
        set Cop_H[i] = 450.
        set Cop_Gen[i] = 0
        set Cop_D[i] = 400. + 1200. * Tec_Curva[t]
        set Cop_V[i] = 900. + 75. * I2R(t - 1)
    endif
    call Cop_Arrancar()
    set src = null
    set o = null
    set mejor = null
endfunction
''')
cambia('''        // v22q: un 25 % de las veces (como mucho una cada 4 s) lanza además una roca de la E hacia el blanco.
        if ahora >= Prc_Roca[p] and Cop_N < 190 and GetRandomReal(0., 1.) < 0.25 then
            set Prc_Roca[p] = ahora + 4.
            set Cop_HX = GetUnitX(h)
            set Cop_HY = GetUnitY(h)
            set Cop_PX = GetUnitX(Prc_T)
            set Cop_PY = GetUnitY(Prc_T)
            set Cop_LA = Atan2(Cop_PY - Cop_HY, Cop_PX - Cop_HX)
            set Cop_LD = SquareRoot((Cop_PX - Cop_HX) * (Cop_PX - Cop_HX) + (Cop_PY - Cop_HY) * (Cop_PY - Cop_HY))
            set Cop_Fac = Tec_FacAb(p, 'ATb3')
            call Cop_RocaHacer(p)
            set Cop_Fac = 1.
            set Cop_AFac = 1.
        endif''', '''        // v27f: en lugar de la roca, un espíritu de la R sobre el enemigo con más vida (como mucho uno cada 3 s).
        if ahora >= Prc_Roca[p] and Cop_N < 190 then
            set Prc_Roca[p] = ahora + 3.
            set Cop_Fac = Tec_FacAb(p, 'ATb3')
            call Cop_EspirituPasiva(p, Prc_T)
            set Cop_Fac = 1.
            set Cop_AFac = 1.
        endif''')

# 3. W del Tauren: tótem más grande.
cambia('''        call Cop_Lanzar(i, "units\\\\orc\\\\StasisTotem\\\\StasisTotem.mdl", 17, 250.)
        set Cop_G[i] = CreateGroup()''', '''        call Cop_Lanzar(i, "units\\\\orc\\\\StasisTotem\\\\StasisTotem.mdl", 17, 250.)
        // v27f: más grande (Leon).
        call SetUnitScale(Cop_U[i], 2.2, 2.2, 2.2)
        set Cop_G[i] = CreateGroup()''')

# 4. Barras de los jefes a 0,6, pegadas al borde derecho (el marco mide ~532 px de ancho y ~97 de alto a 400).
cambia('''function JefeBarra_Quitar takes nothing returns nothing''', '''// v27f: escala de las barras de los jefes y su borde izquierdo (el derecho queda en 1890,4 como antes).
constant function JefeBarra_S takes nothing returns real
    return 0.6
endfunction

function JefeBarra_X takes nothing returns real
    return 1890.4 - 532. * JefeBarra_S()
endfunction

function JefeBarra_Quitar takes nothing returns nothing''')
cambia('''            set JefeBarra_Pieza[p] = HealthBars__Dummy(id, p)
            call ShowUnit(JefeBarra_Pieza[p], false)''', '''            set JefeBarra_Pieza[p] = HealthBars__Dummy(id, p)
            call SetUnitScale(JefeBarra_Pieza[p], JefeBarra_S(), JefeBarra_S(), JefeBarra_S())
            call ShowUnit(JefeBarra_Pieza[p], false)''')
cambia('''            set JefeBarra_Nombre[p] = JefePres_Dummy('uidb', nombre, 384., 48., 390., 270.)''',
       '''            set JefeBarra_Nombre[p] = JefePres_Dummy('uidb', nombre, 384. * JefeBarra_S(), 48. * JefeBarra_S(), 390., 270.)''')
cambia('''                set JefeBarra_PiezaB[p] = HealthBars__Dummy(id + 1, p)
                call ShowUnit(JefeBarra_PiezaB[p], false)
                set JefeBarra_NombreB[p] = JefePres_Dummy('uidb', nombre + 1, 384., 48., 390., 270.)''', '''                set JefeBarra_PiezaB[p] = HealthBars__Dummy(id + 1, p)
                call SetUnitScale(JefeBarra_PiezaB[p], JefeBarra_S(), JefeBarra_S(), JefeBarra_S())
                call ShowUnit(JefeBarra_PiezaB[p], false)
                set JefeBarra_NombreB[p] = JefePres_Dummy('uidb', nombre + 1, 384. * JefeBarra_S(), 48. * JefeBarra_S(), 390., 270.)''')
cambia('''    call HealthBars__Place(u, cam, 1358.4 + dx, 48.6, 400.)
    call Hud_Ver(u, vis)
    if JefeBarra_Nombre[p] != null then
        // v23g: más cerca de la barra (antes 192).
        call HealthBars__Place(JefeBarra_Nombre[p], cam, 1563. + dx, 170., 390.)''', '''    // v27f: a escala JefeBarra_S desde el borde derecho; nombre y % con las mismas distancias a escala.
    call HealthBars__Place(u, cam, JefeBarra_X() + dx, 48.6, 400.)
    call Hud_Ver(u, vis)
    if JefeBarra_Nombre[p] != null then
        // v23g: más cerca de la barra (antes 192).
        call HealthBars__Place(JefeBarra_Nombre[p], cam, JefeBarra_X() + 204.6 * JefeBarra_S() + dx, 48.6 + 121.4 * JefeBarra_S(), 390.)''')
cambia_en('JefeBarra_Poner', '''            call JefeTx_Texto(HealthBars__EnemyValues[p], s__UIText_text[HealthBars__EnemyValues[p]], label, 0.017)''',
       '''            call JefeTx_Texto(HealthBars__EnemyValues[p], s__UIText_text[HealthBars__EnemyValues[p]], label, 0.013)''')
cambia('''        call s__UIText_setPosition(HealthBars__EnemyValues[p], (1870.8 + dx - I2R(StringLength(label)) * 4.5 - 960.) / 728., (420. - 159.) / 390.)''',
       '''        call s__UIText_setPosition(HealthBars__EnemyValues[p], (JefeBarra_X() + 512.4 * JefeBarra_S() + dx - I2R(StringLength(label)) * 3.5 - 960.) / 728., (420. - 48.6 - 110.4 * JefeBarra_S()) / 390.)''')
cambia('''    // v27e: barra del jefe B, 180 más abajo.''', '''    // v27e: barra del jefe B, 180 más abajo (v27f: 180 × JefeBarra_S).''')
cambia('''        call HealthBars__Place(u, cam, 1358.4 + dx, 228.6, 400.)
        call Hud_Ver(u, vis)
        call HealthBars__Place(JefeBarra_NombreB[p], cam, 1563. + dx, 350., 390.)''', '''        call HealthBars__Place(u, cam, JefeBarra_X() + dx, 48.6 + 180. * JefeBarra_S(), 400.)
        call Hud_Ver(u, vis)
        call HealthBars__Place(JefeBarra_NombreB[p], cam, JefeBarra_X() + 204.6 * JefeBarra_S() + dx, 48.6 + 301.4 * JefeBarra_S(), 390.)''')
cambia('''            call JefeTx_Texto(JefeBarra_TxB[p], s__UIText_text[JefeBarra_TxB[p]], I2S(pct) + "%", 0.017)''',
       '''            call JefeTx_Texto(JefeBarra_TxB[p], s__UIText_text[JefeBarra_TxB[p]], I2S(pct) + "%", 0.013)''')
cambia('''        call s__UIText_setPosition(JefeBarra_TxB[p], (1870.8 + dx - I2R(StringLength(I2S(pct) + "%")) * 4.5 - 960.) / 728., (420. - 339.) / 390.)''',
       '''        call s__UIText_setPosition(JefeBarra_TxB[p], (JefeBarra_X() + 512.4 * JefeBarra_S() + dx - I2R(StringLength(I2S(pct) + "%")) * 3.5 - 960.) / 728., (420. - 48.6 - 290.4 * JefeBarra_S()) / 390.)''')

# Nombres de registros v27e -> v27f.
var = ''
mm = re.search(r'call Reg\("inicio v27e-([a-z0-9-]+)"\)', src)
if mm:
    var = mm.group(1)
    cambia('call Reg("inicio v27e-%s")' % var, 'call Reg("inicio v27f-%s")' % var)
for x, y in (('call PreloadGenEnd("lat\\\\v27e-1.txt")', 'call PreloadGenEnd("lat\\\\v27f-1.txt")'),
             ('"lat\\\\v27e-lan-j"', '"lat\\\\v27f-lan-j"'),
             ('"lat\\\\v27e-registro-j"', '"lat\\\\v27f-registro-j"')):
    assert src.count(x) <= 1, x
    src = src.replace(x, y)
assert 'v27e-' not in re.sub(r'//[^\n]*', '', src), 'quedan nombres v27e'
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v27f: portales lanzados, pasiva del Tauren con espíritu, tótem grande, barras de jefe a 0,6', var and '(registro %s)' % var)
