#!/usr/bin/env python3
"""v28m (30/11/2026), sobre v28l. Fénix al nivel de Cairne, el Tauren e Ivan, y la R de Ivan sin atracción.

Leon: "ajustemos los danios ahora a como estan con cairne tauren e ivan ya que fenix esta algo muy altos me parece,
otros el efecto especial de splash u onda espansiva que sale en la Q al terminar el fenix su viaje hay que ajustar
segun las area, crece mucho en otros y sobre demasiado respecto al area, otro la W, al iompactar que genere solo un
rayo grande en el centro en lugar de acomapniado de otros rodeandolo, el maximo de espiritus sera de 5. [...] la ulti
de ivan ya no atraera o jalara unidades, a cambio va relentiza a quienes entran al area, los efecto tambien creceran y
se expandiran de acuerdo al area que afectara la R".
- Daños del Fénix (referencia: Ivan 250-600 por técnica y 1500 al estallar su R; Cairne y Tauren 100-500 por golpe):
  Q 2900 → 600; fénix del huevo 2900 → 600 (con su ×1,5); Icarus en espejo de la R 1000 → 400; espíritu de W 2900 → 500
  y el grande 5800 → 1000; rayo del cielo 30/80 → 15/40 por pulso; bola menor 900 → 300; choque de la E 1000 → 300;
  quema de la E y de los rayos del huevo 220/60 → 50/15 por pulso. El estallido del huevo sigue en 1500.
- Onda expansiva (FireNova2, ~350 de radio a escala 1: anillo a 500 de velocidad durante 0,7 s) a la medida del área de
  daño, con la Amplitud: fin de la Q y del fénix del huevo (225), bola menor (300), espíritus de W (750/1000, con un
  anillo interior que no pasa del borde) y estallido del huevo (1100). Antes salía sin escalar o a ×2-×4 (hasta 1550).
- W: al estallar, un solo rayo del cielo en el centro (SRAX, ancho 180; el grande SRAZ, ancho 300, fila nueva del slk).
- Espíritus que giran: como mucho 5 (antes 10).
- R de Ivan: en lugar de atraer, cada décima frena al 50 % (Cop_Frenar, 0,3 s) a los enemigos dentro del área, que
  crece de 400 a 1300. Los efectos crecen con ella: salen repartidos hasta el 70 % del radio (antes ±400 fijo), los del
  centro se escalan con el radio (r/400), las piezas crecen con la raíz del radio, el sigilo (327 × su animación) se ajusta cada 5 pasos hasta el borde y la
  lluvia se rehace a la medida del área (pasos 20, 50 y 80). El estallido final reparte sus piezas a 0,6 del área.
Uso: v28m.py ENTRADA_V28L.j SALIDA.j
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


assert 'Fnx_CieloRayos' in src and 'Cop_FrenarArea' not in src

# --- daños del Fénix ---
cambia_en('Fnx_Q', '1400., 1., 67, 2900., 225.)', '1400., 1., 67, 600., 225.)')
cambia_en('Fnx_R', '67, 1000., 200.)', '67, 400., 200.)', 2)
cambia_en('Fnx_PasoHuevo', '50, 2900., 225.)', '50, 600., 225.)')
cambia_en('Fnx_PasoHuevo', 'call Fnx_Quema(p, x, y, b, 220., 60.)', 'call Fnx_Quema(p, x, y, b, 50., 15.)')
cambia_en('Fnx_PasoRayos', 'bx, by, 400., 220., 60.)', 'bx, by, 400., 50., 15.)')
cambia_en('Fnx_PasoRayos', 'bx, by, 400., 0., 60.)', 'bx, by, 400., 0., 15.)')
cambia_en('Fnx_Choque', 'GetUnitY(u), 200., 1000.)', 'GetUnitY(u), 200., 300.)')
cambia_en('Fnx_PasoBola', 'x, y, 500., 80.)', 'x, y, 500., 40.)')
cambia_en('Fnx_PasoBola', 'x, y, 375., 30.)', 'x, y, 375., 15.)')

# --- onda expansiva a la medida del área ---
cambia_en('Fnx_PasoIcaro', '''            call DestroyEffect(AddSpecialEffect("war3mapImported\\\\FireNova2.mdx", GetUnitX(u), GetUnitY(u)))
''', '''            // v28m: onda a la medida del área (FireNova2 mide ~350 a escala 1); antes sin escalar.
            call Fnx_Efe("war3mapImported\\\\FireNova2.mdx", GetUnitX(u), GetUnitY(u), 0., Fnx_Rad[i] * Fnx_AFac[i] / 350., 15)
''')
cambia_en('Fnx_PasoBola', '''            call DestroyEffect(AddSpecialEffect("war3mapImported\\\\FireNova2.mdx", x, y))
            call Cop_Area(Fnx_P[i], null, 0., x, y, 300., 900.)
''', '''            // v28m: onda a la medida del área y 300 (antes 900).
            call Fnx_Efe("war3mapImported\\\\FireNova2.mdx", x, y, 0., 300. * Fnx_AFac[i] / 350., 15)
            call Cop_Area(Fnx_P[i], null, 0., x, y, 300., 300.)
''')
cambia_en('Fnx_PasoBola', '''            call Fnx_Efe("war3mapImported\\\\FireNova2.mdx", x, y, 0., 4., 20)
            call Fnx_Efe("Abilities\\\\Spells\\\\Human\\\\Thunderclap\\\\ThunderClapCaster.mdl", x, y, 0., 4., 20)
            set j = 0
            loop
                exitwhen j >= 6
                call Fnx_Efe("war3mapImported\\\\FireNova2.mdx", x + 550. * Cos(I2R(j) * bj_PI / 3.), y + 550. * Sin(I2R(j) * bj_PI / 3.), 0., 2.5, 15)
                set j = j + 1
            endloop
''', '''            // v28m: ondas dentro del área (1000): la del centro llega al borde y el anillo interior no lo pasa.
            call Fnx_Efe("war3mapImported\\\\FireNova2.mdx", x, y, 0., 1000. * Fnx_AFac[i] / 350., 20)
            call Fnx_Efe("Abilities\\\\Spells\\\\Human\\\\Thunderclap\\\\ThunderClapCaster.mdl", x, y, 0., 700. * Fnx_AFac[i] / 350., 20)
            set j = 0
            loop
                exitwhen j >= 6
                call Fnx_Efe("war3mapImported\\\\FireNova2.mdx", x + 500. * Fnx_AFac[i] * Cos(I2R(j) * bj_PI / 3.), y + 500. * Fnx_AFac[i] * Sin(I2R(j) * bj_PI / 3.), 0., 400. * Fnx_AFac[i] / 350., 15)
                set j = j + 1
            endloop
''')
cambia_en('Fnx_PasoBola', '''            call Cop_Area(Fnx_P[i], null, 0., x, y, 1000., 5800.)
''', '''            // v28m: 1000 (antes 5800).
            call Cop_Area(Fnx_P[i], null, 0., x, y, 1000., 1000.)
''')
cambia_en('Fnx_PasoBola', '''            call Fnx_Efe("war3mapImported\\\\FireNova2.mdx", x, y, 0., 3., 15)
            set j = 0
            loop
                exitwhen j >= 3
                call Fnx_Efe("war3mapImported\\\\FireNova2.mdx", x + 400. * Cos(I2R(j) * 2. * bj_PI / 3.), y + 400. * Sin(I2R(j) * 2. * bj_PI / 3.), 0., 2., 15)
                set j = j + 1
            endloop
            call Cop_Area(Fnx_P[i], null, 0., x, y, 750., 2900.)
''', '''            // v28m: ondas dentro del área (750) y 500 de daño (antes 2900).
            call Fnx_Efe("war3mapImported\\\\FireNova2.mdx", x, y, 0., 750. * Fnx_AFac[i] / 350., 15)
            set j = 0
            loop
                exitwhen j >= 3
                call Fnx_Efe("war3mapImported\\\\FireNova2.mdx", x + 375. * Fnx_AFac[i] * Cos(I2R(j) * 2. * bj_PI / 3.), y + 375. * Fnx_AFac[i] * Sin(I2R(j) * 2. * bj_PI / 3.), 0., 300. * Fnx_AFac[i] / 350., 15)
                set j = j + 1
            endloop
            call Cop_Area(Fnx_P[i], null, 0., x, y, 750., 500.)
''')
cambia_en('Fnx_Explota', '''    call Fnx_Efe("war3mapImported\\\\FireNova2.mdx", x, y, 0., 4., 20)
    call Fnx_Efe("Abilities\\\\Spells\\\\Human\\\\Thunderclap\\\\ThunderClapCaster.mdl", x, y, 0., 3., 20)
''', '''    // v28m: ondas dentro del área del estallido (1100); antes ×4 en el centro y anillos hasta 1550.
    call Fnx_Efe("war3mapImported\\\\FireNova2.mdx", x, y, 0., 1100. * Cop_AFac / 350., 20)
    call Fnx_Efe("Abilities\\\\Spells\\\\Human\\\\Thunderclap\\\\ThunderClapCaster.mdl", x, y, 0., 770. * Cop_AFac / 350., 20)
''')
cambia_en('Fnx_Explota', '''            call Fnx_Efe("war3mapImported\\\\FireNova2.mdx", x + 450. * Cos(a), y + 450. * Sin(a), 0., 2., 20)
''', '''            call Fnx_Efe("war3mapImported\\\\FireNova2.mdx", x + 450. * Cop_AFac * Cos(a), y + 450. * Cop_AFac * Sin(a), 0., 450. * Cop_AFac / 350., 20)
''')
cambia_en('Fnx_Explota', '''            call Fnx_Efe("war3mapImported\\\\FireNova2.mdx", x + 850. * Cos(a), y + 850. * Sin(a), 0., 2., 20)
''', '''            call Fnx_Efe("war3mapImported\\\\FireNova2.mdx", x + 850. * Cop_AFac * Cos(a), y + 850. * Cop_AFac * Sin(a), 0., 230. * Cop_AFac / 350., 20)
''')

# --- W: un solo rayo del cielo en el centro ---
f = funcion('Fnx_CieloRayos')
src = src.replace(f, U('''function Fnx_CieloRayos takes integer i, real x, real y, real z returns nothing
    // v28m: un solo rayo grande en el centro (antes el centro y un anillo de 5); el del espíritu grande, SRAZ (ancho 300).
    local string c = "SRAX"
    if Fnx_M[i] == 2 then
        set c = "SRAZ"
    endif
    set Fnx_L[i] = AddLightningEx(c, true, x, y, Cop_Z(x, y) + 2400., x, y, Cop_Z(x, y))
endfunction
'''))

# --- como mucho 5 espíritus ---
cambia_en('Fnx_Muerte', 'Fnx_Esp[p] >= 10 or', 'Fnx_Esp[p] >= 5 or')

# --- R de Ivan: frena en lugar de atraer; efectos a la medida del área ---
antes_funcion('Cop_Atraer', '''// v28m: frena al 50 % (s segundos, se renueva mientras siga dentro) a los enemigos en el radio r.
function Cop_FrenarArea takes integer p, real x, real y, real r, real s returns nothing
    local unit src = Cop_Fuente(p)
    local player o = Player(p)
    local unit u
    if Cop_Enum == null then
        set Cop_Enum = CreateGroup()
    endif
    call GroupEnumUnitsInRange(Cop_Enum, x, y, r, null)
    loop
        set u = FirstOfGroup(Cop_Enum)
        exitwhen u == null
        call GroupRemoveUnit(Cop_Enum, u)
        if s__GroundCollision_isTarget(u, src, o) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetWidgetLife(u) > 0.405 then
            call Cop_Frenar(u, s)
        endif
    endloop
    set src = null
    set o = null
endfunction
''')
antes_funcion('Ivn_OcasoFin', '''// v28m: pieza de la R escalada (s es la escala final; la del objeto se pisa).
function Ivn_PiezaE takes integer id, real x, real y, real ts, integer k, real s returns nothing
    local integer n = Ivn_N
    call Ivn_Pieza(id, x, y, ts, k)
    if Ivn_N > n then
        call SetUnitScale(Ivn_U[n], s, s, s)
    endif
endfunction
// v28m: efecto escalado (pegado a una dumi) que se quita a los k/10 s.
function Ivn_Efe takes string f, real x, real y, real s, integer k returns nothing
    local unit u
    if Ivn_N >= 128 then
        call DestroyEffect(AddSpecialEffect(f, x, y))
        return
    endif
    set u = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'dumi', x, y, 270.)
    call SetUnitX(u, x)
    call SetUnitY(u, y)
    call SetUnitAnimationByIndex(u, 90)
    call SetUnitScale(u, s, s, s)
    call DestroyEffect(AddSpecialEffectTarget(f, u, "origin"))
    set Ivn_U[Ivn_N] = u
    set Ivn_K[Ivn_N] = k
    set Ivn_N = Ivn_N + 1
    if Ivn_Reloj == null then
        set Ivn_Reloj = CreateTimer()
    endif
    if Ivn_N == 1 then
        call TimerStart(Ivn_Reloj, 0.1, true, function Ivn_Paso)
    endif
    set u = null
endfunction
// v28m: lluvia de la R a la medida del área.
function Ivn_OcasoLluvia takes integer s, real r returns nothing
    if Ivo_We[s] != null then
        call RemoveWeatherEffect(Ivo_We[s])
    endif
    if Ivo_Rect[s] != null then
        call RemoveRect(Ivo_Rect[s])
    endif
    set Ivo_Rect[s] = Rect(Ivo_X[s] - r, Ivo_Y[s] - r, Ivo_X[s] + r, Ivo_Y[s] + r)
    set Ivo_We[s] = AddWeatherEffect(Ivo_Rect[s], 'LRma')
    call EnableWeatherEffect(Ivo_We[s], true)
endfunction
''')
# Estallido final: piezas a 0,6 del área (1300) y ondas del centro a su medida.
cambia_en('Ivn_OcasoFin', '''    call Ivn_Pieza('hIv5', x, y, 1., 40)
    call Ivn_Pieza('hIv7', x, y, 1., 40)
    call Ivn_Pieza('hIv3', x + 450., y, 1., 30)
    call Ivn_Pieza('hIv3', x - 350., y + 350., 1., 30)
    call Ivn_Pieza('hIv3', x - 200., y - 450., 1., 30)
    call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Human\\\\Thunderclap\\\\ThunderClapCaster.mdl", x, y))
    call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Orc\\\\WarStomp\\\\WarStompCaster.mdl", x, y))
''', '''    local real e = 780. * Ivo_AFac[s]
    local real g = SquareRoot(1300. * Ivo_AFac[s] / 580.)
    // v28m: piezas repartidas a 0,6 del área y crecidas con ella; ondas del centro a la medida del área.
    call Ivn_PiezaE('hIv5', x, y, 1., 40, 0.6 * g)
    call Ivn_PiezaE('hIv7', x, y, 1., 40, 3.3 * g)
    call Ivn_PiezaE('hIv3', x + e, y, 1., 30, 2.3 * g)
    call Ivn_PiezaE('hIv3', x - 0.7 * e, y + 0.7 * e, 1., 30, 2.3 * g)
    call Ivn_PiezaE('hIv3', x - 0.45 * e, y - e, 1., 30, 2.3 * g)
    call Ivn_PiezaE('hIv3', x + 0.6 * e, y - 0.8 * e, 1., 30, 2.3 * g)
    call Ivn_PiezaE('hIv3', x + 0.3 * e, y + e, 1., 30, 2.3 * g)
    call Ivn_Efe("Abilities\\\\Spells\\\\Human\\\\Thunderclap\\\\ThunderClapCaster.mdl", x, y, 1300. * Ivo_AFac[s] / 400., 30)
    call Ivn_Efe("Abilities\\\\Spells\\\\Orc\\\\WarStomp\\\\WarStompCaster.mdl", x, y, 1300. * Ivo_AFac[s] / 400., 30)
''')
f = funcion('Ivn_OcasoPaso')
assert f.count('GetRandomReal(-400., 400.)') == 12, f.count('GetRandomReal(-400., 400.)')
cambia_en('Ivn_OcasoPaso', 'GetRandomReal(-400., 400.)', 'GetRandomReal(-e, e)', 12)
cambia_en('Ivn_OcasoPaso', '''    local unit c = Ivo_C[s]
''', '''    local unit c = Ivo_C[s]
    // v28m: los efectos salen hasta el 70 % del radio y crecen con él (centro r/400, piezas raíz de r/580).
    local real e = 0.7 * r
    local real f = r / 400.
    local real g = SquareRoot(r / 580.)
''')
cambia_en('Ivn_OcasoPaso', '''    // Atracción: radio 400 -> 1300, fuerza 4 -> 30 por décima (v27j; antes hasta 40).
    call Cop_Atraer(p, x, y, r, 4. + 0.26 * I2R(k), 80.)
    if ModuloInteger(k, 5) == 0 then
        call Cop_Anillo(x, y, r, 12)
    endif
''', '''    // v28m: ya no atrae; frena al 50 % a los que están dentro del área (400 -> 1300), mientras sigan dentro.
    call Cop_FrenarArea(p, x, y, r, 0.3)
    if ModuloInteger(k, 5) == 0 then
        call Cop_Anillo(x, y, r, 12)
        // el sigilo (EmpyreanSigil: 327 de radio, que su animación lleva a ~×1) acaba en el borde del área.
        if Ivo_Sig[s] != null then
            call SetUnitScale(Ivo_Sig[s], r / 320., r / 320., r / 320.)
        endif
    endif
    if k == 50 or k == 80 then
        call Ivn_OcasoLluvia(s, r)
    endif
''')
for viejo, nuevo in [
    ('''        call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Human\\\\FlameStrike\\\\FlameStrikeTarget.mdl", x, y))
    elseif k == 6''', '''        call Ivn_Efe("Abilities\\\\Spells\\\\Human\\\\FlameStrike\\\\FlameStrikeTarget.mdl", x, y, f, 20)
    elseif k == 6'''),
    ('''        call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Human\\\\Thunderclap\\\\ThunderClapCaster.mdl", x, y))
    elseif k == 9''', '''        call Ivn_Efe("Abilities\\\\Spells\\\\Human\\\\Thunderclap\\\\ThunderClapCaster.mdl", x, y, f, 20)
    elseif k == 9'''),
    ('''        call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Other\\\\Monsoon\\\\MonsoonBoltTarget.mdl", x, y))
    elseif k == 12''', '''        call Ivn_Efe("Abilities\\\\Spells\\\\Other\\\\Monsoon\\\\MonsoonBoltTarget.mdl", x, y, f, 20)
    elseif k == 12'''),
    ('''        call DestroyEffect(AddSpecialEffect("war3mapImported\\\\Great Lightning.mdx", x, y))
    elseif k == 15''', '''        call Ivn_Efe("war3mapImported\\\\Great Lightning.mdx", x, y, g, 20)
    elseif k == 15'''),
    ('''        set Ivo_Rect[s] = Rect(x - 900., y - 900., x + 900., y + 900.)
        set Ivo_We[s] = AddWeatherEffect(Ivo_Rect[s], 'LRma')
        call EnableWeatherEffect(Ivo_We[s], true)
''', '''        call SetUnitScale(Ivo_Sig[s], r / 320., r / 320., r / 320.)
        call Ivn_OcasoLluvia(s, r)
'''),
    ("        call Ivn_Pieza('hIv2', x, y, 0.7, 30)\n", "        call Ivn_PiezaE('hIv2', x, y, 0.7, 30, 1.6 * g)\n"),
    ("        call Ivn_Pieza('hIv5', x, y, 0.4, 30)\n", "        call Ivn_PiezaE('hIv5', x, y, 0.4, 30, 0.6 * g)\n"),
    ("        call Ivn_Pieza('hIv6', x, y, 0.6, 15)\n", "        call Ivn_PiezaE('hIv6', x, y, 0.6, 15, 1.65 * g)\n"),
    ("        call Ivn_Pieza('hIv7', x, y, 0.4, 30)\n", "        call Ivn_PiezaE('hIv7', x, y, 0.4, 30, 3.3 * g)\n"),
    ("        call Ivn_Pieza('hIv5', x, y, 1., 30)\n", "        call Ivn_PiezaE('hIv5', x, y, 1., 30, 0.6 * g)\n"),
    ("        call Ivn_Pieza('hIv1', x + GetRandomReal(-e, e), y + GetRandomReal(-e, e), 1., 10)\n",
     "        call Ivn_PiezaE('hIv1', x + GetRandomReal(-e, e), y + GetRandomReal(-e, e), 1., 10, 1.6 * g)\n"),
    ('''            call DestroyEffect(AddSpecialEffect("war3mapImported\\\\Great Lightning.mdx", x, y))
            call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Human\\\\Thunderclap\\\\ThunderClapCaster.mdl", x, y))
            call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Orc\\\\WarStomp\\\\WarStompCaster.mdl", x, y))
''', '''            call Ivn_Efe("war3mapImported\\\\Great Lightning.mdx", x, y, g, 20)
            call Ivn_Efe("Abilities\\\\Spells\\\\Human\\\\Thunderclap\\\\ThunderClapCaster.mdl", x, y, f, 20)
            call Ivn_Efe("Abilities\\\\Spells\\\\Orc\\\\WarStomp\\\\WarStompCaster.mdl", x, y, f, 20)
'''),
    ("        call Ivn_Pieza('hIv3', x + GetRandomReal(-e, e), y + GetRandomReal(-e, e), 1., 20)\n",
     "        call Ivn_PiezaE('hIv3', x + GetRandomReal(-e, e), y + GetRandomReal(-e, e), 1., 20, 2.3 * g)\n"),
]:
    cambia_en('Ivn_OcasoPaso', viejo, nuevo)
assert 'Cop_Atraer(p, x, y, r' not in src and "Ivn_Pieza('" not in funcion('Ivn_OcasoPaso')
assert src.index(U('function Ivn_Paso takes')) < src.index(U('function Ivn_Efe takes'))
assert src.index(U('function Cop_Frenar takes')) < src.index(U('function Cop_FrenarArea takes'))
assert src.index(U('function Fnx_Efe takes')) < src.index(U('function Fnx_PasoIcaro takes'))
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v28m: j listo')
