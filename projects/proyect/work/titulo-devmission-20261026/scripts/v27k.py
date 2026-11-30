#!/usr/bin/env python3
"""v27k (29/11/2026), sobre v27j. Ivan: E nueva, Fénix (técnica 110).

Leon: "va bien, ahora la 3ra sera que varios fenix vuelan al punto y se elevan mirando hacia arriba rapidamente para
luego caer pico abajo con fuerza y generar danio en area grande".

- 110 E Fénix (AIq5, de objetos_v27k.py; recarga 14,62 como la E de Cairne): una copia de Ivan hace el gesto y salen
  3 fénix en T1 (uno más cada 2 tiers, 6 en T7), uno cada 0,06 s, hacia un anillo de 220 alrededor del punto (150-1000).
  Cada fénix es un dumi (dummy de misiles, inclinación con SetUnitAnimationByIndex(inclinación + 90)) con phoenix.mdl:
  vuela 0,54 s subiendo a 300, sube a 1000 en 0,36 s mirando arriba (80°), gira en 0,18 s y cae en picado (−85°) en
  0,24 s acelerando. Al tocar el suelo: explosión de fuego y onda, 700 / n de base a 450 y empuja 150 (en el centro
  caen todos: 700 de base, 2333 en T6). T6 2000 / base 600 como la E de Cairne.
- El Energy Shield sigue pasivo (109) y pasa al último icono del panel; Ivan tiene ahora 6 técnicas (105-110).
Uso: v27k.py ENTRADA_V27J.j SALIDA.j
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


def antes_funcion(nombre, texto):
    global src
    f = funcion(nombre)
    assert src.count(f) == 1
    src = src.replace(f, U(texto) + f)


for n in ('Ivf_', 'Ivn_Fenix', "'AIq5'", 'Tec_Puente[110]', "'DL0K'"):
    assert n not in src, n

cambia('\ninteger Ivl_Cnt = 0\n', '''
integer Ivl_Cnt = 0
// v27k: fénix de la E.
unit array Ivf_U
effect array Ivf_E
integer array Ivf_P
integer array Ivf_K
integer array Ivf_Fase
real array Ivf_SX
real array Ivf_SY
real array Ivf_TX
real array Ivf_TY
real array Ivf_Fac
real array Ivf_AFac
real array Ivf_D
integer Ivf_Cnt = 0
timer Ivf_Reloj = null
''')

# --- tabla de técnicas: 110 detrás de 109, rango de Ivan 105-110 ---
cambia("    set Cua_Tex[109] = 'DL0J'\n", '''    set Cua_Tex[109] = 'DL0J'
    // v27k: E Fénix de Ivan.
    set Tec_Puente[110] = 'AIq5'
    set Tec_Real[110] = 0
    set Tec_Max[110] = 6
    set Tec_T6[110] = 2000.0
    set Tec_Base[110] = 600.0
    set Tec_Tecla[110] = "E"
    set Tec_Ini[110] = 0
    set Cua_Nom[110] = "Fénix"
    set Cua_Des[110] = "Técnica."
    set Cua_Tex[110] = 'DL0K'
''')
cambia('''    call Pj_Fijar('hIvb', 2, 0, 'hMfI', 1., 'DT4I', 'hbiI', "Ivan", 105, 5)''',
       '''    // v27k: 6 técnicas (105-110).
    call Pj_Fijar('hIvb', 2, 0, 'hMfI', 1., 'DT4I', 'hbiI', "Ivan", 105, 6)''')
cambia_en('Tec_FacAb', '        exitwhen x > 109\n', '        // v27k: hasta 110 (Fénix).\n        exitwhen x > 110\n')
cambia_en('Hab_Mostrar', 'exitwhen i > 109', 'exitwhen i > 110')
cambia('''        call UnitAddAbility(Game_Ctrl[p], 'AIq2')
        call UnitAddAbility(Game_Ctrl[p], 'AIq4')
''', '''        call UnitAddAbility(Game_Ctrl[p], 'AIq2')
        // v27k: E Fénix.
        call UnitAddAbility(Game_Ctrl[p], 'AIq5')
        call UnitAddAbility(Game_Ctrl[p], 'AIq4')
''')
cambia("    call RegisterSpellEffectEvent('AIq2', function Ivn_WLanzar)\n",
       "    call RegisterSpellEffectEvent('AIq2', function Ivn_WLanzar)\n    // v27k: E Fénix.\n    call RegisterSpellEffectEvent('AIq5', function Ivn_Fenix)\n")

# --- los fénix ---
antes_funcion('Ivn_OcasoFin', r'''// v27k: E Fénix. Cada fénix es un dumi con phoenix.mdl; la inclinación va en el índice de animación (+90).
function Ivn_FenixQuitar takes integer i returns nothing
    local integer j
    if Ivf_E[i] != null then
        call DestroyEffect(Ivf_E[i])
    endif
    if Ivf_U[i] != null then
        call RemoveUnit(Ivf_U[i])
    endif
    set Ivf_Cnt = Ivf_Cnt - 1
    set j = Ivf_Cnt
    set Ivf_U[i] = Ivf_U[j]
    set Ivf_E[i] = Ivf_E[j]
    set Ivf_P[i] = Ivf_P[j]
    set Ivf_K[i] = Ivf_K[j]
    set Ivf_Fase[i] = Ivf_Fase[j]
    set Ivf_SX[i] = Ivf_SX[j]
    set Ivf_SY[i] = Ivf_SY[j]
    set Ivf_TX[i] = Ivf_TX[j]
    set Ivf_TY[i] = Ivf_TY[j]
    set Ivf_Fac[i] = Ivf_Fac[j]
    set Ivf_AFac[i] = Ivf_AFac[j]
    set Ivf_D[i] = Ivf_D[j]
    set Ivf_U[j] = null
    set Ivf_E[j] = null
endfunction
function Ivn_FenixTick takes nothing returns nothing
    local integer i = Ivf_Cnt - 1
    local integer k
    local integer f
    local real q
    local real z
    local real g
    local unit u
    loop
        exitwhen i < 0
        set u = Ivf_U[i]
        set k = Ivf_K[i] + 1
        set Ivf_K[i] = k
        set f = Ivf_Fase[i]
        if f == 0 then
            // Vuelo al punto (18 pasos), subiendo de 100 a 300; espera su turno con k <= 0.
            if k > 0 then
                set q = I2R(k) / 18.
                call SetUnitX(u, Ivf_SX[i] + (Ivf_TX[i] - Ivf_SX[i]) * q)
                call SetUnitY(u, Ivf_SY[i] + (Ivf_TY[i] - Ivf_SY[i]) * q)
                call SetUnitFlyHeight(u, 100. + 200. * q, 0.)
                call SetUnitAnimationByIndex(u, 100)
                if k >= 18 then
                    set Ivf_Fase[i] = 1
                    set Ivf_K[i] = 0
                endif
            endif
        elseif f == 1 then
            // Sube rápido a 1000 mirando arriba (12 pasos).
            set q = I2R(k) / 12.
            call SetUnitFlyHeight(u, 300. + 700. * q, 0.)
            call SetUnitAnimationByIndex(u, 170)
            if k >= 12 then
                set Ivf_Fase[i] = 2
                set Ivf_K[i] = 0
            endif
        elseif f == 2 then
            // Gira de 80° a -85° (6 pasos).
            set g = 80. - 165. * I2R(k) / 6.
            call SetUnitAnimationByIndex(u, R2I(g + 90.5))
            if k >= 6 then
                set Ivf_Fase[i] = 3
                set Ivf_K[i] = 0
            endif
        elseif f == 3 then
            // Picado acelerando (8 pasos).
            set q = I2R(k) / 8.
            set z = 1000. * (1. - q * q)
            call SetUnitFlyHeight(u, RMaxBJ(0., z), 0.)
            call SetUnitAnimationByIndex(u, 5)
            if k >= 8 then
                set Ivf_Fase[i] = 4
                set Ivf_K[i] = 0
                if Ivf_E[i] != null then
                    call DestroyEffect(Ivf_E[i])
                    set Ivf_E[i] = null
                endif
                call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Other\\Incinerate\\FireLordDeathExplode.mdl", Ivf_TX[i], Ivf_TY[i]))
                call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Orc\\WarStomp\\WarStompCaster.mdl", Ivf_TX[i], Ivf_TY[i]))
                call DestroyEffect(AddSpecialEffect("Abilities\\Weapons\\PhoenixMissile\\Phoenix_Missile.mdl", Ivf_TX[i], Ivf_TY[i]))
                set Cop_Fac = Ivf_Fac[i]
                set Cop_AFac = Ivf_AFac[i]
                call Cop_Anillo(Ivf_TX[i], Ivf_TY[i], 450. * Cop_AFac, 10)
                call Cop_Opc()
                set Cop_oEmp = 150.
                call Cop_Area(Ivf_P[i], null, 0., Ivf_TX[i], Ivf_TY[i], 450., Ivf_D[i])
                call Cop_Opc()
                set Cop_Fac = 1.
                set Cop_AFac = 1.
            endif
        elseif k >= 25 then
            call Ivn_FenixQuitar(i)
        endif
        set i = i - 1
    endloop
    set u = null
    call Cop_Arrancar()
    if Ivf_Cnt <= 0 then
        set Ivf_Cnt = 0
        call PauseTimer(Ivf_Reloj)
    endif
endfunction
function Ivn_Fenix takes nothing returns nothing
    local integer p = Cop_Inicio()
    local integer n
    local integer j = 0
    local integer i
    local real a
    local real tx
    local real ty
    local unit u
    if p < 0 then
        return
    endif
    call Cop_Punto(150., 1000.)
    set n = 3 + (Ivn_Tier(p, 110) - 1) / 2
    call Cop_Gesto(p, 'hCpI', "spell", 30)
    loop
        exitwhen j >= n or Ivf_Cnt >= 48
        set a = Cop_LA + 2. * bj_PI * I2R(j) / I2R(n)
        set tx = Cop_PX + 220. * Cos(a)
        set ty = Cop_PY + 220. * Sin(a)
        if not Cop_Dentro(tx, ty) then
            set tx = Cop_PX
            set ty = Cop_PY
        endif
        set i = Ivf_Cnt
        set u = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'dumi', Cop_HX, Cop_HY, Atan2(ty - Cop_HY, tx - Cop_HX) * bj_RADTODEG)
        call SetUnitFlyHeight(u, 100., 0.)
        call SetUnitScale(u, 0.7, 0.7, 0.7)
        call SetUnitAnimationByIndex(u, 100)
        set Ivf_U[i] = u
        set Ivf_E[i] = AddSpecialEffectTarget("units\\human\\phoenix\\phoenix.mdl", u, "origin")
        set Ivf_P[i] = p
        set Ivf_K[i] = -2 * j
        set Ivf_Fase[i] = 0
        set Ivf_SX[i] = Cop_HX
        set Ivf_SY[i] = Cop_HY
        set Ivf_TX[i] = tx
        set Ivf_TY[i] = ty
        set Ivf_Fac[i] = Cop_Fac
        set Ivf_AFac[i] = Cop_AFac
        set Ivf_D[i] = 700. / I2R(n)
        set Ivf_Cnt = i + 1
        set j = j + 1
    endloop
    set u = null
    if Ivf_Reloj == null then
        set Ivf_Reloj = CreateTimer()
    endif
    if Ivf_Cnt > 0 then
        call TimerStart(Ivf_Reloj, 0.03, true, function Ivn_FenixTick)
    endif
    set Cop_Fac = 1.
    set Cop_AFac = 1.
    call Cop_Arrancar()
endfunction
''')
for x in ('function Cop_Gesto takes', 'function Cop_Punto takes', 'function Tec_FacAb takes', 'function Ivn_Tier takes',
          'function Cop_Anillo takes', 'function Cop_Area takes', 'function Cop_Arrancar takes'):
    assert src.index(x) < src.index('function Ivn_Fenix takes'), x

# --- panel: E Fénix en el tercer icono, el escudo pasivo al final ---
cambia("    set Hab_Ico[109] = Title_Pic('uidb', 1487.0, 528, 38, 38, 402, 'DL0J')\n",
       "    // v27k: el escudo pasivo va al final; la E es Fénix.\n"
       "    set Hab_Ico[109] = Title_Pic('uidb', 1613.0, 528, 38, 38, 402, 'DL0J')\n")
cambia("    set Hab_Ico[106] = Title_Pic('uidb', 1571.0, 528, 38, 38, 402, 'DL0G')\n    call SetUnitScale(Hab_Ico[106], 0, 0, 0)\n",
       "    set Hab_Ico[106] = Title_Pic('uidb', 1571.0, 528, 38, 38, 402, 'DL0G')\n    call SetUnitScale(Hab_Ico[106], 0, 0, 0)\n"
       "    set Hab_Ico[110] = Title_Pic('uidb', 1487.0, 528, 38, 38, 402, 'DL0K')\n    call SetUnitScale(Hab_Ico[110], 0, 0, 0)\n")
t = '    // v27k: Ivan con 6 técnicas (Q W E R y dos pasivas).\n    set Hab_N[2] = 6\n'
for k, x in enumerate((107, 108, 110, 105, 106, 109)):
    t += f'    set Hab_Orden[{16 + k}] = {x}\n'
lin = ['Varios fénix vuelan al punto, se elevan', 'mirando arriba y caen en picado: cada',
       'uno estalla en un área grande y empuja.', '3 fénix en T1 y uno más cada 2 tiers', '(6 en T7).']
assert all(len(l) <= 40 for l in lin)
t += '    set Hab_Nom[110] = "Fénix (|cffffcc00E|r)"\n'
t += ''.join(f'    set Hab_L[{110 * 8 + k}] = "{lin[k] if k < len(lin) else ""}"\n' for k in range(7))
t += '    set Hab_L[887] = "|cff808080Recarga 14,62 s, sin maná.|r"\n'
f = funcion('Hab_Datos')
assert f.endswith('endfunction\n') and src.count(f) == 1
src = src.replace(f, f[:-len('endfunction\n')] + U(t) + 'endfunction\n')
cambia('    call Preload("war3mapImported\\\\Great Lightning.mdx")\n',
       '    call Preload("war3mapImported\\\\Great Lightning.mdx")\n    call Preload("units\\\\human\\\\phoenix\\\\phoenix.mdx")\n')

var = ''
mm = re.search(r'call Reg\("inicio v27j-([a-z0-9-]+)"\)', src)
if mm:
    var = mm.group(1)
    cambia('call Reg("inicio v27j-%s")' % var, 'call Reg("inicio v27k-%s")' % var)
for x, y in (('call PreloadGenEnd("lat\\\\v27j-1.txt")', 'call PreloadGenEnd("lat\\\\v27k-1.txt")'),
             ('"lat\\\\v27j-lan-j"', '"lat\\\\v27k-lan-j"'),
             ('"lat\\\\v27j-registro-j"', '"lat\\\\v27k-registro-j"')):
    assert src.count(x) <= 1, x
    src = src.replace(x, y)
assert 'v27j-' not in re.sub(r'//[^\n]*', '', src), 'quedan nombres v27j'
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v27k: E Fénix de Ivan', var and '(registro %s)' % var)
