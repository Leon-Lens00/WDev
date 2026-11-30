#!/usr/bin/env python3
"""v27h (29/11/2026), sobre v27g. Ivan: rayos que se borran y R con carga (Leon, tras jugar v27g).

Leon: "ivan va bien, solo que sus rayos no se borran, adicional su ultimate, volvera a tener animacion pero sera mas
rapida y sin el planeta, en ese tiempo de animacion atraera enemigo a su centro, cada vez los arrastrara con mas fuerza
como aumentar el area de atraccion, el ultimate lo ira cargando un dummy o copia de ivan, al terminar explotara y
aplicara el doble de area".

- Rayos: Cop_Rayo los apunta en Ray_L y Cop_Tick los quita, pero las técnicas de Ivan no arrancaban ese reloj (las de
  Cairne sí, con sus piezas). Sin él tampoco se quitaban el frenado y el aturdimiento de Boreas, el escudo y la R.
  Ahora Ivn_Saltos, Ivn_Chispa, Ivn_Vengador, Ivn_Boreas, Ivn_EscudoFin e Ivn_Ocaso llaman a Cop_Arrancar.
- R Twilight's Eve con carga de 3 s (Ivo_*, un reloj de 0,1 s para todos): una copia translúcida de Ivan (hCpI, de
  objetos_v27h.py) la carga junto al héroe con «Spell Channel» y orbes en las manos; el héroe sigue libre. En el punto:
  sello (hIv0), relámpagos, láser (hIv2) al segundo 1,2 y anillos de polvo en el borde de la atracción. Cada décima la
  atracción crece: radio 400 → 1300 y fuerza 40 → 400 por segundo. Al terminar estalla con el doble de área que v27g
  (1300 en vez de 650): 3000 (5800 en T6) + 4 % de la vida máxima, frena 3 s. Sin planeta ni cámara.
Uso: v27h.py ENTRADA_V27G.j SALIDA.j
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


def reemplaza_funcion(nombre, texto):
    global src
    f = funcion(nombre)
    assert src.count(f) == 1
    src = src.replace(f, U(texto))


def al_final(nombre, texto):
    global src
    f = funcion(nombre)
    assert src.count(f) == 1 and f.endswith('\nendfunction\n')
    src = src.replace(f, f[:-len('endfunction\n')] + U(texto) + 'endfunction\n')


assert 'Ivo_' not in src and 'Ivn_Ocaso' in src
assert src.index('function Cop_Arrancar takes') < src.index('function Ivn_Tier takes')

cambia('\ntrigger Ive_Tr = null\nendglobals\n', '''
trigger Ive_Tr = null
// v27h: carga de la R de Ivan, una por jugador.
boolean array Ivo_On
integer array Ivo_K
real array Ivo_X
real array Ivo_Y
real array Ivo_Fac
real array Ivo_AFac
effect array Ivo_Fx
integer Ivo_Act = 0
timer Ivo_Reloj = null
endglobals
''')

# --- rayos, frenado y aturdimiento: arrancar el reloj de las copias ---
for nombre in ('Ivn_Saltos', 'Ivn_Chispa', 'Ivn_Vengador', 'Ivn_Boreas', 'Ivn_EscudoFin'):
    al_final(nombre, '    // v27h: sin el reloj no se quitaban los rayos ni los estados.\n    call Cop_Arrancar()\n')

# --- R con carga ---
reemplaza_funcion('Ivn_Ocaso', r'''function Ivn_OcasoFin takes integer p returns nothing
    local real x = Ivo_X[p]
    local real y = Ivo_Y[p]
    call Ivn_Pieza('hIv5', x, y, 1., 40)
    call Ivn_Pieza('hIv7', x, y, 1., 40)
    call Ivn_Pieza('hIv3', x + 450., y, 1., 30)
    call Ivn_Pieza('hIv3', x - 350., y + 350., 1., 30)
    call Ivn_Pieza('hIv3', x - 200., y - 450., 1., 30)
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\Thunderclap\\ThunderClapCaster.mdl", x, y))
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Orc\\WarStomp\\WarStompCaster.mdl", x, y))
    if Ivo_Fx[p] != null then
        call DestroyEffect(Ivo_Fx[p])
        set Ivo_Fx[p] = null
    endif
    set Cop_Fac = Ivo_Fac[p]
    set Cop_AFac = Ivo_AFac[p]
    call Cop_Anillo(x, y, 1300. * Cop_AFac, 16)
    call Cop_Opc()
    set Cop_oFre = 3.
    set Cop_oPct = 0.04
    // v27h: el doble de área que v27g (650).
    call Cop_Area(p, null, 0., x, y, 1300., 3000.)
    call Cop_Opc()
    set Cop_Fac = 1.
    set Cop_AFac = 1.
    call Cop_Arrancar()
endfunction
function Ivn_OcasoTick takes nothing returns nothing
    local integer p = 0
    local integer k
    local real x
    local real y
    local real r
    local real a
    loop
        exitwhen p > 7
        if Ivo_On[p] then
            set k = Ivo_K[p] + 1
            set Ivo_K[p] = k
            set x = Ivo_X[p]
            set y = Ivo_Y[p]
            // Radio 400 -> 1300 y fuerza 4 -> 40 por décima (40 -> 400 por segundo).
            set r = (400. + 30. * I2R(k)) * Ivo_AFac[p]
            call Cop_Atraer(p, x, y, r, 4. + 1.2 * I2R(k), 80.)
            if ModuloInteger(k, 3) == 0 then
                set a = GetRandomReal(0., 2. * bj_PI)
                call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Other\\Monsoon\\MonsoonBoltTarget.mdl", x + 0.6 * r * Cos(a), y + 0.6 * r * Sin(a)))
            endif
            if ModuloInteger(k, 5) == 0 then
                call Cop_Anillo(x, y, r, 12)
            endif
            if k == 8 or k == 18 then
                set a = GetRandomReal(0., 2. * bj_PI)
                call Ivn_Pieza('hIv1', x + 200. * Cos(a), y + 200. * Sin(a), 1., 10)
                call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\NightElf\\Starfall\\StarfallCaster.mdl", x, y))
            endif
            if k == 12 then
                call Ivn_Pieza('hIv2', x, y, 1.2, 25)
            endif
            if k >= 30 then
                set Ivo_On[p] = false
                set Ivo_Act = Ivo_Act - 1
                call Ivn_OcasoFin(p)
            endif
        endif
        set p = p + 1
    endloop
    if Ivo_Act <= 0 then
        set Ivo_Act = 0
        call PauseTimer(Ivo_Reloj)
    endif
endfunction
// R Twilight's Eve (v27h): una copia de Ivan la carga 3 s mientras el punto atrae cada vez más fuerte y más lejos;
// luego estalla a 1300. Sin planeta ni cámara; el héroe sigue libre.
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
    // La copia: 3,2 s con Spell Channel (pasos de 0,03 s) y después se desvanece como las de Cairne.
    set i = Cop_Nuevo(p, 8)
    if i >= 0 then
        call Cop_Unidad(i, 'hCpI', Cop_HX, Cop_HY, Atan2(y - Cop_HY, x - Cop_HX))
        call SetUnitAnimation(Cop_U[i], "spell channel")
        set Cop_NT[i] = 107
        set Cop_E[i] = AddSpecialEffectTarget("Abilities\\Weapons\\DragonHawkMissile\\DragonHawkMissile.mdl", Cop_U[i], "right hand")
        if Ivo_Fx[p] != null then
            call DestroyEffect(Ivo_Fx[p])
        endif
        set Ivo_Fx[p] = AddSpecialEffectTarget("Abilities\\Weapons\\DragonHawkMissile\\DragonHawkMissile.mdl", Cop_U[i], "left hand")
    endif
    call Ivn_Pieza('hIv0', x, y, 0.6, 32)
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\FlameStrike\\FlameStrikeTarget.mdl", x, y))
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
''')

# --- textos del panel ---
cambia('''    set Hab_L[840] = "Definitiva rápida, sin cinemática: un"
    set Hab_L[841] = "láser cae sobre el punto y estalla en"
    set Hab_L[842] = "una explosión enorme. Mucho daño en"
    set Hab_L[843] = "área (más el 4 % de la vida máxima) y"
    set Hab_L[844] = "frena 3 s a los que sobreviven."
''', '''    set Hab_L[840] = "Una copia de Ivan la carga 3 s: el"
    set Hab_L[841] = "punto atrae a los enemigos cada vez"
    set Hab_L[842] = "más fuerte y desde más lejos. Luego"
    set Hab_L[843] = "estalla en área doble: mucho daño (más"
    set Hab_L[844] = "el 4 % de la vida máxima) y frena 3 s."
''')

# --- precarga del sello ---
cambia('    // v27g: Ivan.\n    call Preload("war3mapImported\\\\LaserStrike.mdx")\n', '    // v27g: Ivan.\n    call Preload("war3mapImported\\\\LaserStrike.mdx")\n    call Preload("war3mapImported\\\\EmpyreanSigil.mdx")\n    call Preload("war3mapImported\\\\Lightnings.mdx")\n')

# Nombres de registros v27g -> v27h.
var = ''
mm = re.search(r'call Reg\("inicio v27g-([a-z0-9-]+)"\)', src)
if mm:
    var = mm.group(1)
    cambia('call Reg("inicio v27g-%s")' % var, 'call Reg("inicio v27h-%s")' % var)
for x, y in (('call PreloadGenEnd("lat\\\\v27g-1.txt")', 'call PreloadGenEnd("lat\\\\v27h-1.txt")'),
             ('"lat\\\\v27g-lan-j"', '"lat\\\\v27h-lan-j"'),
             ('"lat\\\\v27g-registro-j"', '"lat\\\\v27h-registro-j"')):
    assert src.count(x) <= 1, x
    src = src.replace(x, y)
assert 'v27g-' not in re.sub(r'//[^\n]*', '', src), 'quedan nombres v27g'
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v27h: rayos de Ivan y R con carga', var and '(registro %s)' % var)
