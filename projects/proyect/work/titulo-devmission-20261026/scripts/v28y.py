#!/usr/bin/env python3
"""v28y (01/12/2026), sobre v28x. Leon: "apoyo por radio nos la quedame, agregaremos 2 mas, fusionaremos ambas
granadas" / "Mortero del Machinegunner ira unido a la pasiva de granadas, asi que habra posibilidad de lanzar humo,
fragment o machinegunner, la otra apoyo de radio" / "a la R la mejoraremos, ahora pasaran 4 aereos, 2 en cruz y tras
un tiempo otros 2 en X".

Soldado (celda 5) con 8 técnicas (40-47):
- Granadas (46, pasiva por disparo, 4-25 % según arma, cada 3 s): al azar una de tres, hacia el blanco:
  fragmentación (granada en arco que estalla: 450 a 280), humo (nube 5 s: 60 cada 0,5 s a 300 y frena) o la ráfaga
  de morteros del Machinegunner de Toy Soldiers (5 cohetes con estela blanca, uno cada 0,21 s, en arco con ±10°:
  250 a 250 cada uno y frenan 1 s). Tipos Ink 19 granada, 20 humo, 21 lanzador de morteros, 22 cohete de mortero.
- Apoyo por radio (47, al lanzar Q, W o E; 30 %): la técnica sale doble (Q otros 6 obuses al mismo punto, W otra
  torreta a 200 de lado, E otro círculo de bombardeo a 350 de lado), con el factor de la pasiva.
- R: 4 aviones; 2 en cruz (dirección del lanzamiento y perpendicular) y a los 1,5 s otros 2 en X (a 45°).
Uso: v28y.py ENTRADA_V28X.j SALIDA.j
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


def cambia_en(nombre, viejo, nuevo, veces=1):
    global src
    f = funcion(nombre)
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(f) == 1 and f.count(viejo) == veces, (nombre, f.count(viejo), viejo[:120])
    src = src.replace(f, f.replace(viejo, nuevo))


def antes_funcion(nombre, texto):
    global src
    f = funcion(nombre)
    assert src.count(f) == 1
    src = src.replace(f, U(texto) + '\n' + f)


def grad(nombre):
    a, b = (0x96, 0xcd, 0xff), (0xfa, 0xfd, 0xff)
    n = len(nombre)
    out = []
    for k, ch in enumerate(nombre):
        t = 1 - abs((k - (n - 1) / 2) / ((n - 1) / 2)) if n > 1 else 1
        c = ''.join('%02x' % round(a[j] + (b[j] - a[j]) * t) for j in range(3))
        out.append('|cff%s%s|r' % (c, ch))
    return ''.join(out)


assert 'v28x' in src and 'v28y' not in src and 'Sld_Granada' not in src

# ---------------------------------------------------------------- globales
cambia('''unit Sld_Ult = null
endglobals
''', '''unit Sld_Ult = null
// v28y: recarga de Granadas.
real array Sld_GraCd
endglobals
''')

# ---------------------------------------------------------------- 8 técnicas
cambia('''    call Pj_Fijar('hSld', 5, 0, 'hMfS', 1.5, 'DT5S', 'hbiS', "Soldado", 40, 6)
''', '''    // v28y: 8 técnicas (40-47): Granadas y Apoyo por radio.
    call Pj_Fijar('hSld', 5, 0, 'hMfS', 1.5, 'DT5S', 'hbiS', "Soldado", 40, 8)
''')
cambia_en('Tec_FacAb', '''        // v28x: el Soldado usa 40-45; de 46 se salta a 63.
        if x == 46 then''', '''        // v28x: el Soldado usa 40-45; de 46 se salta a 63.
        // v28y: el Soldado usa 40-47; de 48 se salta a 63.
        if x == 48 then''')
cambia_en('Tec_Aplicar', ''' or x == 44 or x == 45 then
            // v28x: también Balas de fósforo y Analgésico (Soldado).''', ''' or x == 44 or x == 45 or x == 46 or x == 47 then
            // v28y: también Granadas y Apoyo por radio (Soldado).
            // v28x: también Balas de fósforo y Analgésico (Soldado).''')
filas = ['    // v28y: Granadas y Apoyo por radio (ASqG y ASqR sólo identifican el factor de las pasivas).\n']
for x, pu, nom, des, cua in [(46, 'ASqG', 'Granadas', 'Pasiva: tus disparos a veces lanzan|nhumo, fragmentación o morteros.', 'DS46'),
                             (47, 'ASqR', 'Apoyo por radio', 'Pasiva: tu Q, W o E a veces|nsale doble.', 'DS47')]:
    filas.append(f'''    set Tec_Puente[{x}] = '{pu}'
    set Tec_Real[{x}] = 0
    set Tec_Max[{x}] = 6
    set Tec_T6[{x}] = 2900.0
    set Tec_Base[{x}] = 2900.0
    set Tec_Tecla[{x}] = ""
    set Tec_Ini[{x}] = 0
    set Cua_Nom[{x}] = "{nom}"
    set Cua_Des[{x}] = "{des}"
    set Cua_Tex[{x}] = '{cua}'
''')
cambia('''    set Cua_Tex[45] = 'DS45'
''', '''    set Cua_Tex[45] = 'DS45'
''' + ''.join(filas))
cambia(r'''    call Preload("war3mapImported\\SldFogonazo.mdx")
''', r'''    call Preload("war3mapImported\\SldFogonazo.mdx")
    // v28y: mortero del Machinegunner (cohete y estela) y humo de Toy Soldiers.
    call Preload("war3mapImported\\SldMortero.mdx")
    call Preload("war3mapImported\\SldEstela.mdx")
    call Preload("war3mapImported\\SldHumo.mdx")
''')

# ---------------------------------------------------------------- panel
TEXTOS = {
    43: ('Ataque aéreo (|cffffcc00R|r)', ['Pasan 4 aviones por el punto: 2 en', 'cruz y, 1,5 s después, otros 2 en X.',
                                          'Cada uno suelta 16 bombas en línea:', 'daño fuerte a 320 cada una.', '', '', '',
                                          '|cff808080Recarga 27 s, sin maná.|r']),
    46: ('Granadas (pasiva)', ['Al acertar con el arma, a veces lanzas', 'al blanco una de tres, al azar:',
                               '- fragmentación: estalla fuerte;', '- humo 5 s: daña poco y frena;',
                               '- 5 morteros con estela blanca.', '', '', '|cff808080Como mucho una cada 3 s.|r']),
    47: ('Apoyo por radio (pasiva)', ['Al lanzar Q, W o E, 30 % de que salga', 'doble: otros 6 obuses, otra torreta',
                                      'u otro círculo de bombardeo al lado.', '', '', '', '', '']),
}
datos = ['    // v28y: Soldado con 8 técnicas.\n    set Hab_N[5] = 8\n    set Hab_Orden[46] = 46\n    set Hab_Orden[47] = 47\n']
for x, (nom, lineas) in TEXTOS.items():
    assert len(lineas) == 8 and all(len(l.replace('|cff808080', '').replace('|r', '')) <= 42 for l in lineas), x
    if x != 43:
        datos.append('    set Hab_Nom[%d] = "%s"\n' % (x, nom))
    for l, s in enumerate(lineas):
        datos.append('    set Hab_L[%d] = "%s"\n' % (x * 8 + l, s))
f = funcion('Hab_Datos')
k = f.index(U('    set Hab_NomTxt[5] ='))
src = src.replace(f, f[:k] + U(''.join(datos)) + f[k:])
viejo, nuevo = [], ['    // v28y: 8 iconos.\n']
for k, x in enumerate(range(40, 46)):
    viejo.append("    set Hab_Ico[%d] = Title_Pic('uidb', %.1f, 528, 38, 38, 402, 'DS%d')\n"
                 "    call SetUnitScale(Hab_Ico[%d], 0, 0, 0)\n" % (x, 1487 + 42 * (k - 2.5), x, x))
for k, x in enumerate(range(40, 48)):
    nuevo.append("    set Hab_Ico[%d] = Title_Pic('uidb', %.1f, 528, 38, 38, 402, 'DS%d')\n"
                 "    call SetUnitScale(Hab_Ico[%d], 0, 0, 0)\n" % (x, 1487 + 42 * (k - 3.5), x, x))
cambia_en('Hab_Build', ''.join(viejo), ''.join(nuevo))

# ---------------------------------------------------------------- piezas nuevas 19-22
cambia_en('Ink_Tick', '''        elseif t >= 11 and t <= 18 then''', '''        elseif t >= 11 and t <= 22 then
            // v28y: hasta 22 (granadas, humo y morteros).''')
cambia_en('Sld_Paso', '''    elseif t == 17 then
        return Sld_PasoRacimo(i)
    endif''', '''    elseif t == 17 then
        return Sld_PasoRacimo(i)
    elseif t == 19 then
        return Sld_PasoGranada(i)
    elseif t == 20 then
        return Sld_PasoHumo(i)
    elseif t == 21 then
        return Sld_PasoMorteros(i)
    elseif t == 22 then
        return Sld_PasoCohete(i)
    endif''')
antes_funcion('Sld_Paso', r'''// v28y: Granadas. Tipos 19 granada en arco (Fase 0 fragmentación, 1 humo), 20 nube de humo, 21 lanzador de los 5
// morteros (desde donde esté el héroe hacia Ink_X/Ink_Y) y 22 cohete de mortero (rocket.mdl y la estela blanca
// bluerocket.mdl del Machinegunner de Toy Soldiers).
function Sld_PasoGranada takes integer i returns boolean
    local real q = I2R(Ink_K[i]) / Ink_D[i]
    local real s = Ink_AFac[i]
    local real x = Ink_X[i]
    local real y = Ink_Y[i]
    local integer j
    if q < 1. then
        call SetUnitX(Ink_U[i], Ink_X2[i] + (x - Ink_X2[i]) * q)
        call SetUnitY(Ink_U[i], Ink_Y2[i] + (y - Ink_Y2[i]) * q)
        call SetUnitFlyHeight(Ink_U[i], 70. * (1. - q) + 20. * q + 4. * Ink_S[i] * q * (1. - q), 0.)
        return false
    endif
    call SetUnitVertexColor(Ink_U[i], 255, 255, 255, 0)
    if Ink_Fase[i] == 0 then
        call Cop_Opc()
        call Ink_Area(i, x, y, 280., 450.)
        call Sld_Boom('hSk7', x, y, 12., 2. * s)
        call Fnx_Efe("war3mapImported\\SldDestello.mdl", x, y, 40., 2. * s, 20)
        call Son_3D("war3mapImported\\SldExplota.wav", x, y, 110, "SpellsEAX", Player(Ink_P[i]))
        return true
    endif
    set Cop_Fac = Ink_Fac[i]
    set Cop_AFac = s
    set j = Ink_Nueva(20, Ink_P[i], x, y)
    if j >= 0 then
        set Ink_U[j] = Fnx_Dumi(x, y, 0., 3. * s)
        set Ink_E[j] = AddSpecialEffectTarget("war3mapImported\\SldHumo.mdl", Ink_U[j], "origin")
        call Son_3D("war3mapImported\\SldHumo.wav", x, y, 100, "SpellsEAX", Player(Ink_P[i]))
    endif
    return true
endfunction

// Nube de humo: 5 s; cada 0,5 s 60 a 300 y frena 1 s.
function Sld_PasoHumo takes integer i returns boolean
    if Ink_K[i] >= 167 then
        return true
    endif
    if ModuloInteger(Ink_K[i], 17) != 1 then
        return false
    endif
    call Cop_Opc()
    call Ink_Area(i, Ink_X[i], Ink_Y[i], 300., 60.)
    call Cop_FrenarArea(Ink_P[i], Ink_X[i], Ink_Y[i], 300. * Ink_AFac[i], 1.)
    return false
endfunction

// Lanzador: un cohete cada 0,21 s, 5 en total, desde el héroe hacia el punto con ±10° y ±100 de largo.
function Sld_PasoMorteros takes integer i returns boolean
    local integer p = Ink_P[i]
    local unit h = Game_Hero[p]
    local integer j
    local real hx
    local real hy
    local real a
    local real l
    local real x
    local real y
    if ModuloInteger(Ink_K[i], 7) != 1 then
        set h = null
        return false
    endif
    if not UnitAlive(h) then
        set h = null
        return true
    endif
    set hx = GetUnitX(h)
    set hy = GetUnitY(h)
    set a = Atan2(Ink_Y[i] - hy, Ink_X[i] - hx) + GetRandomReal(-10., 10.) * bj_DEGTORAD
    set l = RMaxBJ(250., SquareRoot((Ink_X[i] - hx) * (Ink_X[i] - hx) + (Ink_Y[i] - hy) * (Ink_Y[i] - hy)) + GetRandomReal(-100., 100.))
    set x = hx + l * Cos(a)
    set y = hy + l * Sin(a)
    if Cop_Dentro(x, y) then
        set Cop_Fac = Ink_Fac[i]
        set Cop_AFac = Ink_AFac[i]
        set j = Ink_Nueva(22, p, x, y)
        if j >= 0 then
            set Ink_X2[j] = hx
            set Ink_Y2[j] = hy
            set Ink_A[j] = l
            set Ink_D[j] = RMaxBJ(20., l / 30.)
            set Ink_S[j] = 200. + 0.3 * l
            set Ink_U[j] = Fnx_Dumi(hx, hy, 70., 1.5)
            call SetUnitFacing(Ink_U[j], a * bj_RADTODEG)
            set Ink_E[j] = AddSpecialEffectTarget("war3mapImported\\SldMortero.mdl", Ink_U[j], "origin")
            set Ink_SE[j * 16] = AddSpecialEffectTarget("war3mapImported\\SldEstela.mdl", Ink_U[j], "origin")
        endif
        call Son_3D("Abilities\\Spells\\Human\\FlakCannons\\FlakCannon.wav", hx, hy, 90, "SpellsEAX", Player(p))
    endif
    set Ink_Fase[i] = Ink_Fase[i] + 1
    set h = null
    return Ink_Fase[i] >= 5
endfunction

// Cohete de mortero en arco; el morro sigue la trayectoria (índice de animación de la dumi = 90 + grados). Al caer
// su Death es la explosión de Toy Soldiers: 250 a 250 y frena 1 s.
function Sld_PasoCohete takes integer i returns boolean
    local real q = I2R(Ink_K[i]) / Ink_D[i]
    local real s = Ink_AFac[i]
    local real x = Ink_X[i]
    local real y = Ink_Y[i]
    local real g
    if q < 1. then
        call SetUnitX(Ink_U[i], Ink_X2[i] + (x - Ink_X2[i]) * q)
        call SetUnitY(Ink_U[i], Ink_Y2[i] + (y - Ink_Y2[i]) * q)
        call SetUnitFlyHeight(Ink_U[i], 70. * (1. - q) + 20. * q + 4. * Ink_S[i] * q * (1. - q), 0.)
        set g = Atan2(-50. + 4. * Ink_S[i] * (1. - 2. * q), Ink_A[i]) * bj_RADTODEG
        call SetUnitAnimationByIndex(Ink_U[i], IMinBJ(180, IMaxBJ(0, R2I(g + 90.5))))
        return false
    endif
    call SetUnitX(Ink_U[i], x)
    call SetUnitY(Ink_U[i], y)
    call SetUnitFlyHeight(Ink_U[i], 12., 0.)
    call SetUnitAnimationByIndex(Ink_U[i], 90)
    call SetUnitScale(Ink_U[i], 1.5 * s, 1.5 * s, 1.5 * s)
    call DestroyEffect(Ink_E[i])
    set Ink_E[i] = null
    call Fnx_Soltar(Ink_U[i], 32)
    set Ink_U[i] = null
    call Cop_Opc()
    call Ink_Area(i, x, y, 250., 250.)
    call Cop_FrenarArea(Ink_P[i], x, y, 250. * s, 1.)
    call Fnx_Efe("war3mapImported\\SldDestello.mdl", x, y, 40., 2.5 * s, 20)
    call Son_3D("war3mapImported\\SldMortero.wav", x, y, 100, "SpellsEAX", Player(Ink_P[i]))
    return true
endfunction

// Granadas: k 0 fragmentación, 1 humo, 2 morteros, hacia (x, y) desde el héroe (Cop_Fac/Cop_AFac ya puestos).
function Sld_Granada takes integer p, integer k, real x, real y returns nothing
    local unit h = Game_Hero[p]
    local real hx = GetUnitX(h)
    local real hy = GetUnitY(h)
    local real l
    local integer j
    set h = null
    if k == 2 then
        call Ink_Nueva(21, p, x, y)
        return
    endif
    set x = x + GetRandomReal(-60., 60.)
    set y = y + GetRandomReal(-60., 60.)
    if not Cop_Dentro(x, y) then
        return
    endif
    set j = Ink_Nueva(19, p, x, y)
    if j < 0 then
        return
    endif
    set l = SquareRoot((x - hx) * (x - hx) + (y - hy) * (y - hy))
    set Ink_Fase[j] = k
    set Ink_X2[j] = hx
    set Ink_Y2[j] = hy
    set Ink_D[j] = RMaxBJ(15., l / 25.)
    set Ink_S[j] = 150. + 0.25 * l
    set Ink_U[j] = Ink_Pieza('hSk1', hx, hy, 70., Atan2(y - hy, x - hx) * bj_RADTODEG, 1.5, 1., 255, 255, 255, 0)
    if k == 1 then
        // Humo: la granada de Toy Soldiers va tintada de cian.
        call SetUnitVertexColor(Ink_U[j], 0, 255, 255, 255)
    endif
    call SetUnitAnimationByIndex(Ink_U[j], 1)
    call Son_3D("Units\\Human\\MortarTeam\\MortarTeamAttack1.wav", hx, hy, 70, "SpellsEAX", Player(p))
endfunction
''')

# ---------------------------------------------------------------- R: 4 aviones
cambia_en('Sld_PasoAereo', '''    local integer n
    call SetUnitX''', '''    local integer n
    // v28y: los aviones en X esperan 1,5 s (Ink_K empieza en -50) y aparecen al llegar a 0.
    if Ink_K[i] < 0 then
        return false
    endif
    if Ink_K[i] == 0 then
        call SetUnitScale(Ink_U[i], 2.5, 2.5, 2.5)
        call Son_3D("war3mapImported\\\\SldAvion.wav", Ink_X[i], Ink_Y[i], 127, "SpellsEAX", Player(Ink_P[i]))
    endif
    call SetUnitX''')
cambia_en('Sld_BotR', '''    local integer i
    if p < 0 then
        return
    endif
    call Cop_Punto(150., 1500.)
    set i = Ink_Nueva(14, p, Cop_PX, Cop_PY)
    if i >= 0 then
        set Ink_A[i] = Cop_LA
        set Ink_U[i] = Fnx_Dumi(Cop_PX - 1687.5 * Cos(Cop_LA), Cop_PY - 1687.5 * Sin(Cop_LA), 700., 2.5)
        call SetUnitFacing(Ink_U[i], Cop_LA * bj_RADTODEG)
        set Ink_E[i] = AddSpecialEffectTarget("Units\\\\Human\\\\Gyrocopter\\\\Gyrocopter.mdl", Ink_U[i], "origin")
        call Son_3D("war3mapImported\\\\SldAvion.wav", Cop_PX, Cop_PY, 127, "SpellsEAX", Player(p))
    endif
    call Ink_Arrancar()''', '''    local integer i
    local integer k = 0
    local real a
    if p < 0 then
        return
    endif
    call Cop_Punto(150., 1500.)
    // v28y: 4 aviones; 2 en cruz (0° y 90° del lanzamiento) y a los 1,5 s 2 en X (45° y 135°).
    loop
        exitwhen k > 3
        set a = Cop_LA + I2R(k) * bj_PI / 2.
        if k >= 2 then
            set a = Cop_LA + bj_PI / 4. + I2R(k - 2) * bj_PI / 2.
        endif
        set i = Ink_Nueva(14, p, Cop_PX, Cop_PY)
        if i >= 0 then
            set Ink_A[i] = a
            set Ink_U[i] = Fnx_Dumi(Cop_PX - 1687.5 * Cos(a), Cop_PY - 1687.5 * Sin(a), 700., 2.5)
            call SetUnitFacing(Ink_U[i], a * bj_RADTODEG)
            set Ink_E[i] = AddSpecialEffectTarget("Units\\\\Human\\\\Gyrocopter\\\\Gyrocopter.mdl", Ink_U[i], "origin")
            if k < 2 then
                call Son_3D("war3mapImported\\\\SldAvion.wav", Cop_PX, Cop_PY, 127, "SpellsEAX", Player(p))
            else
                set Ink_K[i] = -50
                call SetUnitScale(Ink_U[i], 0., 0., 0.)
            endif
        endif
        set k = k + 1
    endloop
    call Ink_Arrancar()''')

# ---------------------------------------------------------------- Apoyo por radio
antes_funcion('Sld_BotQ', r'''// v28y: Apoyo por radio. Al lanzar Q (t 1), W (t 2) o E (t 3), 30 % de que la técnica salga doble con el factor de la
// pasiva: Q otro lanzador de 6 obuses al mismo punto, W otra torreta a 200 de lado, E otro círculo a 350 de lado.
// Usa Cop_PX, Cop_PY y Cop_LA del lanzamiento.
function Sld_Radio takes integer p, integer t returns nothing
    local integer i
    local real x
    local real y
    if Tec_Niv[p * 200 + 47] <= 0 or GetRandomReal(0., 1.) >= 0.3 then
        return
    endif
    set Cop_Fac = Tec_FacAb(p, 'ASqR')
    call Son_3D("Sound\\Interface\\Hint.wav", GetUnitX(Game_Hero[p]), GetUnitY(Game_Hero[p]), 110, "SpellsEAX", Player(p))
    if t == 1 then
        call Ink_Nueva(18, p, Cop_PX, Cop_PY)
        return
    endif
    set x = Cop_PX + 200. * Cos(Cop_LA + bj_PI / 2.)
    set y = Cop_PY + 200. * Sin(Cop_LA + bj_PI / 2.)
    if t == 3 then
        set x = Cop_PX + 350. * Cos(Cop_LA + bj_PI / 2.)
        set y = Cop_PY + 350. * Sin(Cop_LA + bj_PI / 2.)
    endif
    if not Cop_Dentro(x, y) then
        return
    endif
    if t == 2 then
        set i = Ink_Nueva(12, p, x, y)
        if i >= 0 then
            set Ink_U[i] = Ink_Pieza('hSk5', x, y, 0., Cop_LA * bj_RADTODEG, 1.15, 1., 255, 255, 255, 0)
            call SetUnitAnimationByIndex(Ink_U[i], 0)
            call Son_3D("war3mapImported\\SldTorreta.wav", x, y, 110, "SpellsEAX", Player(p))
        endif
    else
        set i = Ink_Nueva(13, p, x, y)
        if i >= 0 then
            set Ink_U[i] = Ink_Pieza('hSk4', x, y, 0., 0., 6.25 * Cop_AFac, 1., 255, 60, 255, 0)
            call SetUnitAnimationByIndex(Ink_U[i], 0)
            call Son_3D("war3mapImported\\SldSilbido.wav", x, y, 110, "SpellsEAX", Player(p))
        endif
    endif
endfunction
''')
cambia_en('Sld_BotQ', '''    call Ink_Nueva(18, p, Cop_PX, Cop_PY)
    call Ink_Arrancar()''', '''    call Ink_Nueva(18, p, Cop_PX, Cop_PY)
    call Sld_Radio(p, 1)
    call Ink_Arrancar()''')
cambia_en('Sld_BotW', '''    endif
    call Ink_Arrancar()''', '''    endif
    call Sld_Radio(p, 2)
    call Ink_Arrancar()''')
cambia_en('Sld_BotE', '''    endif
    call Ink_Arrancar()''', '''    endif
    call Sld_Radio(p, 3)
    call Ink_Arrancar()''')

# ---------------------------------------------------------------- Granadas por disparo
cambia_en('Sld_Pasivas', '''    set Cop_Fac = 1.
    set Cop_AFac = 1.
    set h = null''', '''    // v28y: Granadas al blanco: fragmentación, humo o morteros al azar, como mucho cada 3 s.
    if Tec_Niv[p * 200 + 46] > 0 and ahora >= Sld_GraCd[p] and GetRandomReal(0., 1.) < c then
        set Sld_GraCd[p] = ahora + 3.
        set Cop_Fac = Tec_FacAb(p, 'ASqG')
        call Sld_Granada(p, GetRandomInt(0, 2), x, y)
        call Ink_Arrancar()
    endif
    set Cop_Fac = 1.
    set Cop_AFac = 1.
    set h = null''')

src = src.replace('\n', '\r\n')
assert src.count('v28y') >= 14, src.count('v28y')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v28y listo')
