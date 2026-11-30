#!/usr/bin/env python3
"""v27i (29/11/2026), sobre v27h. Twilight's Eve de Ivan con la animación completa en 10 s.

Leon: "hace falta completar mayor parte de la animacion, podrias subirlo a 10 segundo, asegurate de que cumpla la
animacion completa y efectos en ese tiempo pero sin camara y planeta, dentro del area se casteara la Q y W de ivan en
intervalos durante la carga hasta el momento de explotar".

La secuencia de Ivan_Eve (v16t, unos 21 s) cabe en 100 décimas, sin cámara, planeta, fundidos ni noche (la noche
cambia la hora de todo el mapa):
-  0.0 copia hCpI con orbes en las manos y canalizando     2.0 sello (hIv0) a 0,4 y lluvia LRma, vuelve a canalizar
-  0.3 FlameStrike   0.6 ThunderClap   0.9 Monsoon          2.0-5.9 trece pasos: Revive, Monsoon, UCancelDeath,
-  1.2 Great Lightning   1.5 copia en «spell» a 0,4               relámpago hIv1 y Starfall; cada cuarto paso
-  6.0 sello casi quieto (0,05) y láser hIv2 a 0,7                Great Lightning, ThunderClap y WarStomp al centro
-  6.5-8.3 diez NewMassiveEX (hIv3) al azar          8.5 Nuclear (hIv5) a 0,4 y se apagan los orbes
-  9.0 Doom (hIv6) a 0,6   9.4 ExplosionBIG (hIv7) a 0,4   9.7 Nuclear      10.0 estallido a 1300 (como v27h)
Atracción en 10 s: radio 400 -> 1300 y fuerza 40 -> 400 por segundo.
Q y W dentro del área durante la carga, con el tier de cada una y el 60 % de su daño: Q (rayo encadenado desde un punto
del área al enemigo más cercano y saltos) a 1,5 / 3,9 / 6,3 / 8,7 s; W (nova de hielo con frenado y congelado en el
centro) a 2,7 / 5,1 / 7,5 / 9,9 s, en un punto al azar de la mitad interior del área.
Ivn_Pieza admite 64 piezas (antes 32): la secuencia completa tiene hasta ~30 a la vez.
Uso: v27i.py ENTRADA_V27H.j SALIDA.j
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
    global src
    f = funcion(nombre)
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(f) == 1 and f.count(viejo) == 1, (f.count(viejo), viejo[:120])
    src = src.replace(f, f.replace(viejo, nuevo))


assert 'Ivo_C' not in src and 'Ivo_Sig' not in src and 'Ivi_' not in src
# Ivn_OcasoTick y Ivn_Ocaso van seguidas al final del bloque de Ivan: se cambian juntas.
bloque = funcion('Ivn_OcasoTick')
i0 = src.index(bloque)
resto = src[i0 + len(bloque):]
cab = '// R Twilight\'s Eve (v27h)'
assert resto.startswith(U(cab))
fin_ocaso = funcion('Ivn_Ocaso')
assert resto.index(fin_ocaso) < 300
viejo = src[i0:i0 + len(bloque) + resto.index(fin_ocaso) + len(fin_ocaso)]

cambia('\nboolean array Ivo_On\n', '''
boolean array Ivo_On
// v27i: copia, sello y lluvia de la carga de 10 s.
unit array Ivo_C
unit array Ivo_Sig
rect array Ivo_Rect
weathereffect array Ivo_We
''')
cambia_en('Ivn_Pieza', '    if Ivn_N >= 32 then\n', '    // v27i: 64 (la carga completa de la R tiene hasta ~30 a la vez).\n    if Ivn_N >= 64 then\n')

# Fin: quitar sello y lluvia.
cambia_en('Ivn_OcasoFin', '''    if Ivo_Fx[p] != null then
        call DestroyEffect(Ivo_Fx[p])
        set Ivo_Fx[p] = null
    endif
''', '''    if Ivo_Fx[p] != null then
        call DestroyEffect(Ivo_Fx[p])
        set Ivo_Fx[p] = null
    endif
    // v27i: sello y lluvia de la carga.
    if Ivo_Sig[p] != null then
        call RemoveUnit(Ivo_Sig[p])
        set Ivo_Sig[p] = null
    endif
    if Ivo_We[p] != null then
        call RemoveWeatherEffect(Ivo_We[p])
        set Ivo_We[p] = null
    endif
    if Ivo_Rect[p] != null then
        call RemoveRect(Ivo_Rect[p])
        set Ivo_Rect[p] = null
    endif
    set Ivo_C[p] = null
''')

nuevo = r'''// v27i: Q de Ivan dentro del área de la R: rayo desde (x, y) al enemigo más cercano a menos de r y saltos con el tier
// de la Q, al 60 % de su daño.
function Ivn_OcasoQ takes integer p, real x, real y, real r returns nothing
    local unit src = Cop_Fuente(p)
    local player o = Player(p)
    local unit u
    local unit mejor = null
    local real bd = 100000000.
    local real dx
    local real dy
    local real d
    set Cop_Fac = Tec_FacAb(p, 'AIq1') * 0.6
    if Cop_Enum == null then
        set Cop_Enum = CreateGroup()
    endif
    if Ivn_G == null then
        set Ivn_G = CreateGroup()
    endif
    call GroupEnumUnitsInRange(Cop_Enum, x, y, r, null)
    loop
        set u = FirstOfGroup(Cop_Enum)
        exitwhen u == null
        call GroupRemoveUnit(Cop_Enum, u)
        if s__GroundCollision_isTarget(u, src, o) then
            set dx = GetUnitX(u) - x
            set dy = GetUnitY(u) - y
            set d = dx * dx + dy * dy
            if d < bd then
                set bd = d
                set mejor = u
            endif
        endif
    endloop
    if mejor != null then
        set dx = GetUnitX(mejor)
        set dy = GetUnitY(mejor)
        call Cop_Rayo(x, y, mejor)
        call GroupAddUnit(Ivn_G, mejor)
        call DestroyEffect(AddSpecialEffect("Abilities\\Weapons\\Bolt\\BoltImpact.mdl", dx, dy))
        call Cop_Opc()
        call Cop_Area(p, null, 0., dx, dy, 150., 250.)
        call Ivn_Saltos(p, dx, dy, 2 + Ivn_Tier(p, 107), 500., 250., 150.)
        call GroupClear(Ivn_G)
    endif
    set Cop_Fac = 1.
    set Cop_AFac = 1.
    set src = null
    set o = null
    set mejor = null
endfunction
// v27i: W de Ivan dentro del área de la R: nova en (x, y) con el radio y el tier de la W, al 60 % de su daño.
function Ivn_OcasoW takes integer p, real x, real y returns nothing
    local real r = 450. + 50. * (Ivn_Tier(p, 108) - 1)
    local real a
    local integer i = 0
    set Cop_Fac = Tec_FacAb(p, 'AIq2') * 0.6
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Undead\\FrostNova\\FrostNovaTarget.mdl", x, y))
    loop
        exitwhen i >= 10
        set a = i * bj_PI / 5.
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Undead\\FrostNova\\FrostNovaTarget.mdl", x + 0.75 * r * Cop_AFac * Cos(a), y + 0.75 * r * Cop_AFac * Sin(a)))
        set i = i + 1
    endloop
    call Ivn_Pieza('hIv8', x, y, 1., 20)
    call Cop_Opc()
    set Cop_oFre = 3.
    call Cop_Area(p, null, 0., x, y, r, 600.)
    call Cop_Opc()
    set Cop_oAtu = 1.
    call Cop_Area(p, null, 0., x, y, r * 0.4, 0.)
    call Cop_Opc()
    set Cop_Fac = 1.
    set Cop_AFac = 1.
endfunction
// v27i: un paso de la carga (k = 1..100 décimas).
function Ivn_OcasoPaso takes integer p, integer k returns nothing
    local real x = Ivo_X[p]
    local real y = Ivo_Y[p]
    local real r = (400. + 9. * I2R(k)) * Ivo_AFac[p]
    local real a
    local real d
    local integer n
    local unit c = Ivo_C[p]
    // Atracción: radio 400 -> 1300, fuerza 4 -> 40 por décima.
    call Cop_Atraer(p, x, y, r, 4. + 0.36 * I2R(k), 80.)
    if ModuloInteger(k, 5) == 0 then
        call Cop_Anillo(x, y, r, 12)
    endif
    if k == 3 then
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\FlameStrike\\FlameStrikeTarget.mdl", x, y))
    elseif k == 6 then
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\Thunderclap\\ThunderClapCaster.mdl", x, y))
    elseif k == 9 then
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Other\\Monsoon\\MonsoonBoltTarget.mdl", x, y))
    elseif k == 12 then
        call DestroyEffect(AddSpecialEffect("war3mapImported\\Great Lightning.mdx", x, y))
    elseif k == 15 then
        if c != null then
            call SetUnitTimeScale(c, 0.4)
            call SetUnitAnimation(c, "spell")
        endif
    elseif k == 20 then
        set Ivo_Sig[p] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'hIv0', x, y, 270.)
        call SetUnitTimeScale(Ivo_Sig[p], 0.4)
        set Ivo_Rect[p] = Rect(x - 900., y - 900., x + 900., y + 900.)
        set Ivo_We[p] = AddWeatherEffect(Ivo_Rect[p], 'LRma')
        call EnableWeatherEffect(Ivo_We[p], true)
        if c != null then
            call SetUnitTimeScale(c, 1.)
            call SetUnitAnimation(c, "spell channel")
        endif
    elseif k == 60 then
        if Ivo_Sig[p] != null then
            call SetUnitTimeScale(Ivo_Sig[p], 0.05)
        endif
        call Ivn_Pieza('hIv2', x, y, 0.7, 30)
    elseif k == 85 then
        call Ivn_Pieza('hIv5', x, y, 0.4, 30)
        if Ivo_Fx[p] != null then
            call DestroyEffect(Ivo_Fx[p])
            set Ivo_Fx[p] = null
        endif
    elseif k == 90 then
        call Ivn_Pieza('hIv6', x, y, 0.6, 15)
    elseif k == 94 then
        call Ivn_Pieza('hIv7', x, y, 0.4, 30)
    elseif k == 97 then
        call Ivn_Pieza('hIv5', x, y, 1., 30)
    endif
    // Trece pasos de 0,3 s entre 2,0 y 5,9 s.
    if k >= 20 and k < 59 and ModuloInteger(k - 20, 3) == 0 then
        set n = (k - 20) / 3
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\ReviveHuman\\ReviveHuman.mdl", x + GetRandomReal(-400., 400.), y + GetRandomReal(-400., 400.)))
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Other\\Monsoon\\MonsoonBoltTarget.mdl", x + GetRandomReal(-400., 400.), y + GetRandomReal(-400., 400.)))
        call DestroyEffect(AddSpecialEffect("Objects\\Spawnmodels\\Undead\\UCancelDeath\\UCancelDeath.mdl", x + GetRandomReal(-400., 400.), y + GetRandomReal(-400., 400.)))
        call Ivn_Pieza('hIv1', x + GetRandomReal(-400., 400.), y + GetRandomReal(-400., 400.), 1., 10)
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\NightElf\\Starfall\\StarfallCaster.mdl", x + GetRandomReal(-400., 400.), y + GetRandomReal(-400., 400.)))
        if n == 4 or n == 8 or n == 12 then
            call DestroyEffect(AddSpecialEffect("war3mapImported\\Great Lightning.mdx", x, y))
            call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\Thunderclap\\ThunderClapCaster.mdl", x, y))
            call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Orc\\WarStomp\\WarStompCaster.mdl", x, y))
        endif
    endif
    // Diez NewMassiveEX entre 6,5 y 8,3 s.
    if k >= 65 and k <= 83 and ModuloInteger(k - 65, 2) == 0 then
        call Ivn_Pieza('hIv3', x + GetRandomReal(-400., 400.), y + GetRandomReal(-400., 400.), 1., 20)
    endif
    // Q y W dentro del área.
    if k == 15 or k == 39 or k == 63 or k == 87 then
        set a = GetRandomReal(0., 2. * bj_PI)
        set d = GetRandomReal(0., 0.5) * r
        call Ivn_OcasoQ(p, x + d * Cos(a), y + d * Sin(a), r)
    elseif k == 27 or k == 51 or k == 75 or k == 99 then
        set a = GetRandomReal(0., 2. * bj_PI)
        set d = GetRandomReal(0., 0.5) * r
        call Ivn_OcasoW(p, x + d * Cos(a), y + d * Sin(a))
    endif
    set c = null
endfunction
function Ivn_OcasoTick takes nothing returns nothing
    local integer p = 0
    local integer k
    loop
        exitwhen p > 7
        if Ivo_On[p] then
            set k = Ivo_K[p] + 1
            set Ivo_K[p] = k
            call Ivn_OcasoPaso(p, k)
            if k >= 100 then
                set Ivo_On[p] = false
                set Ivo_Act = Ivo_Act - 1
                call Ivn_OcasoFin(p)
            endif
        endif
        set p = p + 1
    endloop
    call Cop_Arrancar()
    if Ivo_Act <= 0 then
        set Ivo_Act = 0
        call PauseTimer(Ivo_Reloj)
    endif
endfunction
// R Twilight's Eve (v27i): una copia de Ivan la carga 10 s con la animación de v16t (sin cámara ni planeta); el punto
// atrae cada vez más fuerte y más lejos, la Q y la W saltan dentro del área y al final estalla a 1300. Héroe libre.
function Ivn_Ocaso takes nothing returns nothing
    local integer p = Cop_Inicio()
    local integer i
    local real x
    local real y
    if p < 0 or Ivo_On[p] then
        set Cop_Fac = 1.
        return
    endif
    set x = Cop_PX
    set y = Cop_PY
    if not Cop_Dentro(x, y) then
        set x = Cop_HX
        set y = Cop_HY
    endif
    set Ivo_X[p] = x
    set Ivo_Y[p] = y
    set Ivo_K[p] = 0
    set Ivo_Fac[p] = Cop_Fac
    set Ivo_AFac[p] = Cop_AFac
    set Ivo_On[p] = true
    set Ivo_Act = Ivo_Act + 1
    set Ivo_C[p] = null
    // La copia: 10 s (334 pasos de 0,03 s) y después se desvanece como las de Cairne.
    set i = Cop_Nuevo(p, 8)
    if i >= 0 then
        call Cop_Unidad(i, 'hCpI', Cop_HX, Cop_HY, Atan2(y - Cop_HY, x - Cop_HX))
        call SetUnitAnimation(Cop_U[i], "spell channel")
        set Cop_NT[i] = 334
        set Ivo_C[p] = Cop_U[i]
        set Cop_E[i] = AddSpecialEffectTarget("Abilities\\Weapons\\DragonHawkMissile\\DragonHawkMissile.mdl", Cop_U[i], "right hand")
        if Ivo_Fx[p] != null then
            call DestroyEffect(Ivo_Fx[p])
        endif
        set Ivo_Fx[p] = AddSpecialEffectTarget("Abilities\\Weapons\\DragonHawkMissile\\DragonHawkMissile.mdl", Cop_U[i], "left hand")
    endif
    if Ivo_Reloj == null then
        set Ivo_Reloj = CreateTimer()
    endif
    if Ivo_Act == 1 then
        call TimerStart(Ivo_Reloj, 0.1, true, function Ivn_OcasoTick)
    endif
    set Cop_Fac = 1.
    set Cop_AFac = 1.
    call Cop_Arrancar()
endfunction
'''
assert src.count(viejo) == 1
src = src.replace(viejo, U(nuevo))
# Ivn_OcasoQ/W van detrás de Ivn_Saltos, Ivn_Tier, Ivn_Pieza y Ivn_OcasoFin.
for a in ('function Ivn_Saltos takes', 'function Ivn_Tier takes', 'function Ivn_Pieza takes', 'function Ivn_OcasoFin takes'):
    assert src.index(a) < src.index('function Ivn_OcasoQ takes'), a

cambia('''    set Hab_L[840] = "Una copia de Ivan la carga 3 s: el"
    set Hab_L[841] = "punto atrae a los enemigos cada vez"
    set Hab_L[842] = "más fuerte y desde más lejos. Luego"
    set Hab_L[843] = "estalla en área doble: mucho daño (más"
    set Hab_L[844] = "el 4 % de la vida máxima) y frena 3 s."
''', '''    set Hab_L[840] = "Una copia de Ivan la carga 10 s: el"
    set Hab_L[841] = "punto atrae a los enemigos cada vez"
    set Hab_L[842] = "más fuerte y lejos, y la Q y la W saltan"
    set Hab_L[843] = "dentro. Luego estalla en área doble:"
    set Hab_L[844] = "mucho daño (más el 4 % de la vida"
    set Hab_L[845] = "máxima) y frena 3 s."
''')
cambia('    call Preload("war3mapImported\\\\Lightnings.mdx")\n',
       '    call Preload("war3mapImported\\\\Lightnings.mdx")\n    call Preload("war3mapImported\\\\Great Lightning.mdx")\n')

var = ''
mm = re.search(r'call Reg\("inicio v27h-([a-z0-9-]+)"\)', src)
if mm:
    var = mm.group(1)
    cambia('call Reg("inicio v27h-%s")' % var, 'call Reg("inicio v27i-%s")' % var)
for x, y in (('call PreloadGenEnd("lat\\\\v27h-1.txt")', 'call PreloadGenEnd("lat\\\\v27i-1.txt")'),
             ('"lat\\\\v27h-lan-j"', '"lat\\\\v27i-lan-j"'),
             ('"lat\\\\v27h-registro-j"', '"lat\\\\v27i-registro-j"')):
    assert src.count(x) <= 1, x
    src = src.replace(x, y)
assert 'v27h-' not in re.sub(r'//[^\n]*', '', src), 'quedan nombres v27h'
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v27i: R de Ivan con la animación completa en 10 s, Q y W dentro', var and '(registro %s)' % var)
