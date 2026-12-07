#!/usr/bin/env python3
"""v29n (01/12/2026), sobre v29m. Shinigami, a pedido de Leon:
"el area de la W reducir a la mitad, ahora tanto para W y R la cadena que jalara sera desde arriba que lo jalara al
centro, ahora la Q pasa a ser de la R, en aleatoria saldran instancias de Q a recorrer el area haciendo danio, tambien
limitar la escala de las unidades de Q y E [...] el impale, reducir la altura de levantamiento un 35% del total, la
nueva Q sera que aplicara a las unidades en area el impale y maldicira, si la unida muere con la Q, sale una cadena
recorriendo del shinigami hacia la unidad que esta levantada y lo jalara hacia el shinigami rapidamente y contara como
alma azul [...] al estar maldecidos, si mueres lo levanta el impale al morir y salen cadenas del shinigami [...] ahora
sera 5 pero solo amentaran 50 de area al siguiente hechizo, ajustar danio tambien, la R al terminar [...] debe aplicar
un danio completo de R". Y luego: "almas verdes amplifican danio y azules el area, la E ahora mantendra su escala [...]
solo aumentara el danio con las almas casteadas con el spell ya no los intervalos".

- Almas verdes (antes moradas, AvengerMissile): con 3 o más, la técnica siguiente gana +15 % de daño por alma (ya no
  escala ni ritmo). Las que recogen las copias suben su daño un 10 % (hasta ×2), sin agrandarlas.
- Almas azules hasta 5, +50 de área cada una (antes 3 y 150).
- Q nueva, Cadena maldita: empala a todos los enemigos a 350 del punto (900 arriba, modo 3) y los maldice 10 s.
  Si muere un empalado o un maldito, una cadena del Shinigami trae el cadáver: alma azul (46; los malditos que mueren
  fuera de una cadena se levantan antes con un empalamiento).
- Empalamientos a 0,65 de alto (escalas 1,7 y 2,1 en vez de 2,6 y 3,2).
- W de 750 (cadenas 500, estallido 800); W y R: la cadena baja desde arriba del centro (700 y 1400) y arrastra.
- R: guadañas (la antigua Q) cruzan la prisión al azar cada 0,45 s; el golpe final hace el daño completo de la R
  (Tec_Base[163] por su factor, 5800 en T6).
- E y guadañas con escala fija; las almas sólo suben su daño y los ritmos ya no dependen de ellas.
Sólo -prueba: registro lat\\v29n-1.txt.
Uso: v29n.py ENTRADA_V29M.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')
assert 'v29m' in src and 'v29n' not in src and 'Shi_Jalon' in src
PRUEBA = 'function Reg takes string s returns nothing' in src


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:200])
    src = src.replace(viejo, nuevo)


def funcion(nombre):
    m = re.search(r'^( *)function ' + re.escape(nombre) + r' takes[^\n]*\n', src, re.M)
    assert m, nombre
    fin = src.index('\n' + m.group(1) + 'endfunction\n', m.end() - 1) + len(m.group(1)) + len('endfunction\n') + 1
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


def pon(nombre, nuevo):
    global src
    f = funcion(nombre)
    assert src.count(f) == 1 and nuevo.startswith('function ' + nombre + ' takes') and nuevo.endswith('endfunction\n')
    src = src.replace(f, U(nuevo))


VERDE = r'Abilities\\Weapons\\AvengerMissile\\AvengerMissile.mdl'
MORADA = r'Abilities\\Spells\\Undead\\Possession\\PossessionMissile.mdl'

# ---------------------------------------------------------------- globales, reloj, precarga
cambia('''boolean array Shi_JOn
endglobals
''', '''boolean array Shi_JOn
// v29n: almas azules en camino y malditos de la Q.
integer array Shi_AzulVuelo
unit array Shi_MalU
integer array Shi_MalP
real array Shi_MalT
effect array Shi_MalE
integer Shi_MalN = 0
endglobals
''')
cambia_en('Ink_Tick', '''    if Shi_Orb > 0 then
        call Shi_AlmaTick()''', '''    // v29n: también los malditos.
    if Shi_Orb > 0 or Shi_MalN > 0 then
        call Shi_AlmaTick()''')
cambia(r'''    call Preload("Abilities\\Weapons\\SpiritOfVengeanceMissile\\SpiritOfVengeanceMissile.mdx")
''', r'''    call Preload("Abilities\\Weapons\\SpiritOfVengeanceMissile\\SpiritOfVengeanceMissile.mdx")
    // v29n: almas verdes y maldición.
    call Preload("Abilities\\Weapons\\AvengerMissile\\AvengerMissile.mdx")
    call Preload("Abilities\\Spells\\Undead\\Curse\\CurseTarget.mdx")
''')

# ---------------------------------------------------------------- nombres y textos
cambia('    set Cua_Nom[160] = "Guadaña errante"\n', '    set Cua_Nom[160] = "Cadena maldita"\n')
cambia('    set Hab_Nom[160] = "Guadaña errante (|cffffcc00Q|r)"\n', '    set Hab_Nom[160] = "Cadena maldita (|cffffcc00Q|r)"\n')
cambia('    set Cua_Des[165] = "Pasiva: las almas orbitan y|nsuben tu daño."\n',
       '    set Cua_Des[165] = "Pasiva: las almas verdes|nsuben tu daño."\n')
CL = '|cff808080'
JF = '|cffc080ffEn jefes, arrastre y aturdir: la mitad.|r'
TEXTOS = {
    160: ['Cadenas empalan a todos los enemigos a', '350 del punto (900 arriba) y los',
          'maldicen 10 s. Si mueren en el aire, una', 'cadena tuya trae el cadáver: alma azul.',
          'Todo maldito que muera da también una', '(hasta 5): +50 de área a tu técnica',
          'siguiente por cada una.', CL + 'Recarga 13,16 s, sin maná.|r'],
    161: ['Abre una puerta de 750 en el punto.', 'Durante 5 s cadenas desde arriba',
          'arrastran enemigos de 2 en 2 al centro', '(500 al llegar). Al cerrarse estalla:',
          '800 a 750 y aturde 1 s.', '', JF, CL + 'Recarga 19,74 s, sin maná.|r'],
    162: ['Salen 2 Segadores en el punto: flotan', '6 s, van hacia los enemigos y siegan',
          '(220 a 350) cada 0,6 s, 0,06 s menos', 'por arma que tengas. Al final, guadaña',
          'y mano demoníaca: 440 y 440 a 450. Las', 'almas suben su daño, no su tamaño.', JF,
          CL + 'Recarga 19,74 s, sin maná.|r'],
    163: ['Prisión de 1500 durante 10 s (90 cada', '0,3 s). Cadenas desde arriba empalan de',
          '2 en 2 y arrastran al centro (700);', 'guadañas la cruzan al azar (350). Una',
          'mano gigante golpea 3 veces (1000) y 2', 'Segadores vigilan. Al cerrar, el daño',
          'completo de la R a todo el círculo.', CL + 'Recarga 36,45 s, sin maná.|r'],
    164: ['Tus disparos marcan 8 s y a veces una', 'cadena empala al blanco y cae (300). Si',
          'muere, una cadena tuya trae su alma', 'azul (hasta 5): +50 de área a tu',
          'técnica siguiente por cada una.', 'Toda baja tuya suelta un alma verde',
          '(cura 1 %); las de los marcados buscan', 'antes a otro enemigo a 600 (250).'],
    165: ['Tus almas verdes (hasta 6) orbitan a tu', 'alrededor y cada una sube tu daño un',
          '2,5 % (7 % en T7) mientras las llevas.', 'Con 3 o más, tu técnica siguiente las',
          'gasta: +15 % de daño por alma.', 'Sin almas nuevas en 20 s se van una a',
          'una.', ''],
}
f = funcion('Hab_Datos')
g = f
for x, lineas in TEXTOS.items():
    limpio = lambda l: re.sub(r'\|c[0-9a-f]{8}|\|r', '', l)
    assert len(lineas) == 8 and all(len(limpio(l)) <= 42 for l in lineas), (x, [l for l in lineas if len(limpio(l)) > 42])
    for l, s in enumerate(lineas):
        pat = re.compile(r'    set Hab_L\[%d\] = "[^"\n]*"\n' % (x * 8 + l))
        assert len(pat.findall(g)) == 1, (x, l)
        g = pat.sub(lambda m: U('    set Hab_L[%d] = "%s"\n' % (x * 8 + l, s)), g)
assert src.count(f) == 1
src = src.replace(f, g)

# ---------------------------------------------------------------- almas verdes y azules (hasta 5, +50)
cambia_en('Shi_Cosecha', MORADA, VERDE)
cambia('// ---------------------------------------------------------------- almas moradas (orbitan) y azules\n',
       '// ---------------------------------------------------------------- almas verdes (orbitan; v29n, antes moradas) y azules\n')
cambia_en('Shi_AzulQuitar', 'p * 3 + j', 'p * 5 + j', 4)
cambia_en('Shi_AzulSuma', 'p * 3 + j', 'p * 5 + j', 3)
cambia_en('Shi_AzulSuma', '    if j >= 3 or h == null then\n', '    if j >= 5 or h == null then\n')
cambia_en('Shi_AlmaTick', 'Shi_AzulU[p * 3 + j]', 'Shi_AzulU[p * 5 + j]', 2)
cambia_en('Shi_AlmaTick', '    set Shi_Giro = Shi_Giro + 0.07\n', '    call Shi_MalTick()\n    set Shi_Giro = Shi_Giro + 0.07\n')

MAL = r'''// ---------------------------------------------------------------- v29n: malditos de la Q (10 s)
function Shi_MalQuitar takes integer m returns nothing
    if Shi_MalE[m] != null then
        call DestroyEffect(Shi_MalE[m])
    endif
    set Shi_MalN = Shi_MalN - 1
    set Shi_MalU[m] = Shi_MalU[Shi_MalN]
    set Shi_MalP[m] = Shi_MalP[Shi_MalN]
    set Shi_MalT[m] = Shi_MalT[Shi_MalN]
    set Shi_MalE[m] = Shi_MalE[Shi_MalN]
    set Shi_MalU[Shi_MalN] = null
    set Shi_MalE[Shi_MalN] = null
endfunction

function Shi_Maldecir takes integer p, unit u returns nothing
    local integer m = 0
    loop
        exitwhen m >= Shi_MalN
        if Shi_MalU[m] == u then
            set Shi_MalP[m] = p
            set Shi_MalT[m] = TimerGetElapsed(s__RapidPair_clock) + 10.
            return
        endif
        set m = m + 1
    endloop
    if Shi_MalN >= 64 then
        return
    endif
    set Shi_MalU[m] = u
    set Shi_MalP[m] = p
    set Shi_MalT[m] = TimerGetElapsed(s__RapidPair_clock) + 10.
    set Shi_MalE[m] = AddSpecialEffectTarget("Abilities\\Spells\\Undead\\Curse\\CurseTarget.mdl", u, "overhead")
    set Shi_MalN = m + 1
endfunction

// Jugador que maldijo a u (y quita la maldición), o -1.
function Shi_Maldito takes unit u returns integer
    local integer m = 0
    local integer p
    loop
        exitwhen m >= Shi_MalN
        if Shi_MalU[m] == u then
            set p = Shi_MalP[m]
            call Shi_MalQuitar(m)
            return p
        endif
        set m = m + 1
    endloop
    return -1
endfunction

// Quita las vencidas y las de unidades que ya no existen; las de los muertos esperan a Shi_Muerte o a su cadena.
function Shi_MalTick takes nothing returns nothing
    local real ahora = TimerGetElapsed(s__RapidPair_clock)
    local integer m = Shi_MalN - 1
    loop
        exitwhen m < 0
        if ahora >= Shi_MalT[m] or GetUnitTypeId(Shi_MalU[m]) == 0 then
            call Shi_MalQuitar(m)
        endif
        set m = m - 1
    endloop
endfunction
'''
antes_funcion('Shi_AlmaTick', MAL)

cambia('''// La técnica que empieza gasta las almas: con 3 o más moradas, Shi_GS = 1 + 0,15 por alma (daño, escala y ritmo);
// cada azul suma 150 al radio principal de la técnica (base), es decir, Cop_AFac × (base + 150 b) / base.
''', '''// La técnica que empieza gasta las almas: con 3 o más verdes, Shi_GS = 1 + 0,15 por alma (v29n: sólo daño); cada
// azul (v29n: hasta 5) suma 50 al radio principal de la técnica (base): Cop_AFac × (base + 50 b) / base.
''')
cambia_en('Shi_Gastar', '( base + 150. * I2R(b) )', '( base + 50. * I2R(b) )')
cambia_en('Shi_Gastar', '"gasta moradas "', '"gasta verdes "')

cambia('''// Llega un alma: a una copia (j >= 0) la agranda un 15 % (hasta ×2,5) y la lleva consigo (v29m: al acabar va al
// Shinigami); al Shinigami le cura un 1 % y se queda en órbita (v29m: siempre; la Cosecha da la amplificación).
''', '''// Llega un alma: a una copia (j >= 0) le sube el daño un 10 % (hasta ×2; v29n: sin agrandarla) y la lleva consigo
// (al acabar va al Shinigami); al Shinigami le cura un 1 % y se queda en órbita.
''')
pon('Shi_Llega', r'''function Shi_Llega takes integer p, integer j returns nothing
    local integer c = 0
    if j >= 0 then
        set Ink_S[j] = RMinBJ(2., Ink_S[j] + 0.1)
        loop
            exitwhen c >= 16
            if Ink_SE[j * 16 + c] == null then
                set Ink_SE[j * 16 + c] = AddSpecialEffectTarget("Abilities\\Weapons\\AvengerMissile\\AvengerMissile.mdl", Ink_U[j], "origin")
                return
            endif
            set c = c + 1
        endloop
    endif
    if Game_Hero[p] == null or not UnitAlive(Game_Hero[p]) then
        return
    endif
    call Ytx_Curar(p, 0.01)
    call Shi_Cosecha(p)
endfunction
''')
cambia_en('Shi_Alma', MORADA, VERDE)
cambia_en('Shi_Alma', '            set Shi_Vuelo[q] = 0\n', '            set Shi_Vuelo[q] = 0\n            set Shi_AzulVuelo[q] = 0\n')

# Shi_Punta y la cadena azul pasan antes de Shi_Muerte (la usa para los malditos).
PUNTA_C = '''// Altura de la punta del empalamiento (Chain Impale de Judash137, escala 1) en el tick k de su Birth, medida cada
// 0,03 s: sale en el tick 7, arriba (434) del 12 al 25, baja hasta el 33.
'''
punta = funcion('Shi_Punta')
cambia(PUNTA_C, '')
src = src.replace(punta, '', 1)
assert 'function Shi_Punta' not in src
azul_viejo = funcion('Shi_AzulCadena')
cambia('// ---------------------------------------------------------------- 46: alma azul que trae una cadena del Shinigami\n', '')
src = src.replace(azul_viejo, '', 1)
assert 'function Shi_AzulCadena' not in src

AZUL = r'''// ---------------------------------------------------------------- 46: alma azul que trae una cadena del Shinigami
// v29n: desde (x, y) a z de alto, con el cadáver u si lo hay; con alzar, antes lo levanta un empalamiento. Como mucho
// 5 azules entre las que lleva y las que vienen. Devuelve false si no hay alma (el cadáver sigue donde está).
function Shi_AzulCadena takes integer p, real x, real y, real z, unit u, boolean alzar returns boolean
    local integer i = -1
    if Game_Hero[p] == null or not UnitAlive(Game_Hero[p]) or GetUnitTypeId(Game_Hero[p]) != 'hShi' then
        return false
    endif
    if Ink_N == 0 then
        set Shi_AzulVuelo[p] = 0
    endif
    if Shi_Azul[p] + Shi_AzulVuelo[p] >= 5 then
        return false
    endif
    if Ink_N < 120 then
        set i = Ink_Nueva(46, p, x, y)
    endif
    if i < 0 then
        call Shi_AzulSuma(p)
        return false
    endif
    set Shi_AzulVuelo[p] = Shi_AzulVuelo[p] + 1
    set Ink_U[i] = Fnx_Dumi(x, y, z + 60., 1.1)
    set Ink_E[i] = AddSpecialEffectTarget("Abilities\\Weapons\\SpiritOfVengeanceMissile\\SpiritOfVengeanceMissile.mdl", Ink_U[i], "origin")
    set Ink_X2[i] = I2R(Shi_JSlot())
    set Ink_Y2[i] = z
    set Ink_Fase[i] = 1
    if u != null and GetUnitTypeId(u) != 0 then
        set Ink_G[i] = CreateGroup()
        call GroupAddUnit(Ink_G[i], u)
        if UnitAddAbility(u, 'Amrf') then
            call UnitRemoveAbility(u, 'Amrf')
        endif
    endif
    if alzar then
        set Ink_Fase[i] = 0
        call Ink_Pieza('hKk6', x, y, 0., GetRandomReal(0., 360.), 1.7, 1., 255, 255, 255, 11)
        call SetUnitAnimationByIndex(Ink_Ult, 0)
    endif
    call Shi_Anotar("cadena azul " + I2S(Shi_Azul[p] + Shi_AzulVuelo[p]))
    return true
endfunction
'''
antes_funcion('Shi_Muerte', PUNTA_C + punta + '\n' + AZUL)

cambia('''// Muere un enemigo: suelta un alma para cada Shinigami que lo marcó y (v29m) para el Shinigami que lo mató.
''', '''// Muere un enemigo: suelta un alma verde para cada Shinigami que lo marcó y para el Shinigami que lo mató. v29n: si
// estaba maldito y no lo lleva una cadena (de ésas se ocupa Shi_PasoJalon), un empalamiento lo levanta y una cadena
// del Shinigami trae su alma azul.
''')
cambia_en('Shi_Muerte', '''    local boolean dado = false
''', '''    local boolean dado = false
    local integer m
''')
cambia_en('Shi_Muerte', '''        call Shi_Alma(k, GetUnitX(d), GetUnitY(d))
    endif
''', '''        call Shi_Alma(k, GetUnitX(d), GetUnitY(d))
    endif
    if Shi_MalN > 0 and ( Shi_JG == null or not IsUnitInGroup(d, Shi_JG) ) then
        set m = Shi_Maldito(d)
        if m >= 0 then
            call Shi_AzulCadena(m, GetUnitX(d), GetUnitY(d), 0., d, true)
        endif
    endif
''')

cambia('// La cadena sale del Shinigami (5 ticks) y trae el alma a 55 por tick.\n',
       '''// v29n: fase 0, el empalamiento levanta el cadáver (13 ticks); fase 1, la cadena sale del Shinigami (5 ticks) y trae
// el alma y el cadáver a 60 por tick, bajando a la vez.
''')
pon('Shi_PasoAzul', r'''function Shi_PasoAzul takes integer i returns boolean
    local integer p = Ink_P[i]
    local integer k = Ink_K[i]
    local unit h = Game_Hero[p]
    local unit u = null
    local real hx
    local real hy
    local real dx
    local real dy
    local real d
    local real z
    local real e
    if Ink_G[i] != null then
        set u = FirstOfGroup(Ink_G[i])
        if GetUnitTypeId(u) == 0 then
            set u = null
        endif
    endif
    if h == null or not UnitAlive(h) or k > 200 then
        call Shi_JLibre(R2I(Ink_X2[i]))
        if u != null then
            call SetUnitFlyHeight(u, GetUnitDefaultFlyHeight(u), 2500.)
        endif
        set h = null
        set u = null
        return true
    endif
    if Ink_Fase[i] == 0 then
        set z = RMaxBJ(0., 1.7 * Shi_Punta(k) - 30.)
        set Ink_Y2[i] = z
        call SetUnitFlyHeight(Ink_U[i], z + 60., 0.)
        if u != null then
            call SetUnitFlyHeight(u, GetUnitDefaultFlyHeight(u) + z, 0.)
        endif
        if k >= 13 then
            set Ink_Fase[i] = 1
            set Ink_A[i] = I2R(k)
        endif
        set h = null
        set u = null
        return false
    endif
    set hx = GetUnitX(h)
    set hy = GetUnitY(h)
    set e = RMinBJ(1., I2R(k - R2I(Ink_A[i]) + 1) / 5.)
    set dx = hx - Ink_X[i]
    set dy = hy - Ink_Y[i]
    set d = SquareRoot(dx * dx + dy * dy)
    if Ink_D[i] <= 0. then
        set Ink_D[i] = RMaxBJ(1., d)
    endif
    if e >= 1. then
        if d <= 70. then
            call Shi_JLibre(R2I(Ink_X2[i]))
            call Shi_AzulSuma(p)
            if u != null then
                call SetUnitFlyHeight(u, GetUnitDefaultFlyHeight(u), 2500.)
            endif
            set h = null
            set u = null
            return true
        endif
        set Ink_X[i] = Ink_X[i] + dx / d * RMinBJ(60., d)
        set Ink_Y[i] = Ink_Y[i] + dy / d * RMinBJ(60., d)
        set d = RMaxBJ(0., d - 60.)
    endif
    set z = Ink_Y2[i] * RMinBJ(1., d / Ink_D[i])
    call SetUnitX(Ink_U[i], Ink_X[i])
    call SetUnitY(Ink_U[i], Ink_Y[i])
    call SetUnitFlyHeight(Ink_U[i], z + 60., 0.)
    if u != null then
        call SetUnitX(u, Ink_X[i])
        call SetUnitY(u, Ink_Y[i])
        call SetUnitFlyHeight(u, GetUnitDefaultFlyHeight(u) + z, 0.)
    endif
    call Shi_JRayo(R2I(Ink_X2[i]), hx, hy, Cop_Z(hx, hy) + 80., hx + (Ink_X[i] - hx) * e, hy + (Ink_Y[i] - hy) * e, Cop_Z(Ink_X[i], Ink_Y[i]) + z + 60.)
    set h = null
    set u = null
    return false
endfunction
''')

# ---------------------------------------------------------------- 45: empalamientos más bajos, cadenas desde arriba, modo 3 (Q)
cambia('''// modo 0: cadena del centro (x, y) que arrastra por el suelo (W). 1: empala muy alto (escala 3,2) y la cadena del
// centro arrastra por el aire (R). 2: sólo empala (2,6) y deja caer (disparos). Al llegar o caer, d por fac. Los jefes
// no se levantan y se arrastran a la mitad.
''', '''// modo 0: cadena desde arriba del centro (x, y) que arrastra por el suelo (W). 1: empala (escala 2,1) y la cadena desde
// arriba arrastra por el aire (R). 2: sólo empala (1,7) y deja caer (disparos; d al caer). 3: empala (1,7), d arriba
// y deja caer (Q). v29n: empalamientos a 0,65 del alto de v29m. Los jefes no se levantan y se arrastran a la mitad.
''')
cambia_en('Shi_Jalon', '    local real s = 2.6\n', '    local real s = 1.7\n')
cambia_en('Shi_Jalon', '            set s = 3.2\n', '            set s = 2.1\n')
cambia_en('Shi_Jalon', '    set Ink_AFac[i] = 1.\n', '    set Ink_AFac[i] = 0.\n')
cambia_en('Shi_Jalon', '''    if modo != 2 then
        set Ink_X2[i] = I2R(Shi_JSlot())''', '''    if modo <= 1 then
        set Ink_X2[i] = I2R(Shi_JSlot())''')

pon('Shi_PasoJalon', r'''function Shi_PasoJalon takes integer i returns boolean
    local integer p = Ink_P[i]
    local integer k = Ink_K[i]
    local integer modo = Ink_Fase[i]
    local integer l = R2I(Ink_X2[i])
    local unit u = FirstOfGroup(Ink_G[i])
    local boolean vivo = GetUnitTypeId(u) != 0 and UnitAlive(u)
    local boolean llega = false
    local boolean fin = ( not vivo ) or k > 150
    local real cz = Cop_Z(Ink_X[i], Ink_Y[i])
    local real z = 0.
    local real arriba = 700.
    local real ux
    local real uy
    local real dx
    local real dy
    local real d
    local real e
    local real paso = 70.
    local integer k0 = 0
    local integer m = -1
    if Ink_U[i] != null and k >= 34 then
        // El Birth del empalamiento acaba bajo tierra; sin Stand volvería a empezar.
        call Fnx_Soltar(Ink_U[i], 1)
        set Ink_U[i] = null
    endif
    if not fin then
        set ux = GetUnitX(u)
        set uy = GetUnitY(u)
        if Ink_D[i] > 0. then
            set z = RMaxBJ(0., Ink_S[i] * Shi_Punta(k) - 30.)
            if modo == 1 and k >= 13 then
                set z = Ink_S[i] * 434. - 30.
            endif
        endif
        // Alto al que va (si muere aquí, su alma azul sale de ahí).
        set Ink_AFac[i] = z
        if modo >= 2 then
            if modo == 3 and k == 13 then
                call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\Impale\\ImpaleHitTarget.mdl", u, "origin"))
                call Shi_Marcar(p, u)
                call Ink_Dano(p, u, Ink_A[i] * Ink_Fac[i])
            endif
            set fin = k >= 34
            set llega = fin and modo == 2
        else
            if modo == 1 then
                set k0 = 13
                set paso = 90.
                set arriba = 1400.
            endif
            if u == DevJefe or u == DevJefeB then
                set paso = paso * 0.5
            endif
            if k >= k0 then
                // v29n: la cadena baja desde arriba del centro en 4 ticks y luego arrastra.
                set e = RMinBJ(1., I2R(k - k0 + 1) / 4.)
                if e >= 1. then
                    set dx = Ink_X[i] - ux
                    set dy = Ink_Y[i] - uy
                    set d = SquareRoot(dx * dx + dy * dy)
                    if d <= paso + 30. then
                        set ux = Ink_X[i]
                        set uy = Ink_Y[i]
                        set fin = true
                        set llega = true
                    else
                        set ux = ux + dx / d * paso
                        set uy = uy + dy / d * paso
                    endif
                    call SetUnitX(u, ux)
                    call SetUnitY(u, uy)
                endif
                call Shi_JRayo(l, Ink_X[i], Ink_Y[i], cz + arriba, Ink_X[i] + ( ux - Ink_X[i] ) * e, Ink_Y[i] + ( uy - Ink_Y[i] ) * e, cz + arriba + ( Cop_Z(ux, uy) + z + 60. - cz - arriba ) * e)
            endif
        endif
        if Ink_D[i] > 0. and UnitAlive(u) then
            call SetUnitFlyHeight(u, GetUnitDefaultFlyHeight(u) + z, 0.)
        endif
    endif
    if not fin then
        set u = null
        return false
    endif
    call Shi_JLibre(l)
    if Ink_U[i] != null then
        call Fnx_Soltar(Ink_U[i], IMaxBJ(1, ( 34 - k ) / 3))
        set Ink_U[i] = null
    endif
    if u != null and GetUnitTypeId(u) != 0 then
        if llega and UnitAlive(u) then
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\Impale\\ImpaleHitTarget.mdl", u, "origin"))
            call Shi_Marcar(p, u)
            call Ink_Dano(p, u, Ink_A[i] * Ink_Fac[i])
        endif
        // v29n: si muere maldito o empalado (Q o disparo), una cadena del Shinigami trae su alma azul y el cadáver.
        if GetWidgetLife(u) <= 0.405 then
            set m = Shi_Maldito(u)
            if modo >= 2 then
                set m = p
            endif
        endif
        if m < 0 or not Shi_AzulCadena(m, GetUnitX(u), GetUnitY(u), Ink_AFac[i], u, false) then
            if Ink_D[i] > 0. then
                call SetUnitFlyHeight(u, GetUnitDefaultFlyHeight(u), 2500.)
            endif
        endif
        if Ink_Y2[i] > 0. then
            call PauseUnit(u, false)
        endif
    endif
    if u != null then
        call GroupRemoveUnit(Shi_JG, u)
    endif
    set u = null
    return true
endfunction
''')

# ---------------------------------------------------------------- 40: guadañas sólo en la R
cambia('// ---------------------------------------------------------------- 40: Guadaña errante (Q), 3 en abanico\n',
       '''// ---------------------------------------------------------------- 40: guadaña errante (v29n: la antigua Q, en la R)
// Cruza la prisión en línea recta a 30 por tick (350 a 200, una vez por enemigo); las almas que recoge le suben el
// daño y van al Shinigami al acabar. Escala fija.
''')
pon('Shi_PasoGuadana', r'''function Shi_PasoGuadana takes integer i returns boolean
    local integer p = Ink_P[i]
    local integer k = Ink_K[i]
    local integer c = 0
    if ModuloInteger(k, 13) == 0 then
        call SetUnitAnimationByIndex(Ink_U[i], 6)
    endif
    set Ink_X[i] = Ink_X[i] + 30. * Cos(Ink_A[i])
    set Ink_Y[i] = Ink_Y[i] + 30. * Sin(Ink_A[i])
    if not Cop_Dentro(Ink_X[i], Ink_Y[i]) or 30. * I2R(k) >= Ink_D[i] then
        loop
            exitwhen c >= 16
            if Ink_SE[i * 16 + c] != null then
                call Shi_Llega(p, -1)
            endif
            set c = c + 1
        endloop
        return true
    endif
    call SetUnitX(Ink_U[i], Ink_X[i])
    call SetUnitY(Ink_U[i], Ink_Y[i])
    if ModuloInteger(k, 4) == 0 then
        call Shi_Garra(Ink_X[i], Ink_Y[i], 0.8)
    endif
    call Shi_Golpe(p, Ink_Fac[i] * Ink_S[i], 1., Ink_X[i], Ink_Y[i], 200., 350., 0., Ink_G[i])
    return false
endfunction

// Una guadaña desde el borde (0,9 r) hacia el lado opuesto, con algo de desvío.
function Shi_Guadana takes integer p, real x, real y, real r, real fac returns nothing
    local real a = GetRandomReal(0., 6.2832)
    local real b = a + 3.1416 + GetRandomReal(-0.6, 0.6)
    local real sx = x + 0.9 * r * Cos(a)
    local real sy = y + 0.9 * r * Sin(a)
    local integer i
    if Ink_N >= 100 then
        return
    endif
    if not Cop_Dentro(sx, sy) then
        set sx = x
        set sy = y
        set b = a
    endif
    set Cop_Fac = fac
    set Cop_AFac = 1.
    set i = Ink_Nueva(40, p, sx, sy)
    set Cop_Fac = 1.
    if i < 0 then
        return
    endif
    set Ink_A[i] = b
    set Ink_D[i] = 1.8 * r
    set Ink_G[i] = CreateGroup()
    set Ink_U[i] = Ink_Pieza('hKk1', sx, sy, 40., b * bj_RADTODEG, 0.8, 1.5, 200, 220, 255, 0)
    call SetUnitVertexColor(Ink_U[i], 200, 220, 255, 210)
    call SetUnitAnimationByIndex(Ink_U[i], 6)
endfunction
''')

# ---------------------------------------------------------------- 41: W de 750
cambia('''// ---------------------------------------------------------------- 41: Cadenas del inframundo (W), 1500 de área
// Puerta de 5 s: cadenas del centro de 2 en 2 (cada 15 / Shi_GS ticks) que arrastran por el suelo (450 al llegar);
// al cerrarse estalla en todo el círculo (600, aturde 1 s).
''', '''// ---------------------------------------------------------------- 41: Cadenas del inframundo (W), 750 de área (v29n)
// Puerta de 5 s: cadenas desde arriba del centro, de 2 en 2 cada 15 ticks, que arrastran por el suelo (500 al
// llegar); al cerrarse estalla en todo el círculo (800, aturde 1 s).
''')
cambia_en('Shi_PasoCadenas', '    local real r = 1500. * Ink_AFac[i]\n', '    local real r = 750. * Ink_AFac[i]\n')
cambia_en('Shi_PasoCadenas', '    local integer iv = IMaxBJ(5, R2I(15. / Ink_S[i]))\n', '    local integer iv = 15\n')
cambia_en('Shi_PasoCadenas', 'x, y, 1500., 600., 1., null)', 'x, y, 750., 800., 1., null)')
cambia_en('Shi_PasoCadenas', 'x, y, 0, 450., Ink_Fac[i])', 'x, y, 0, 500., Ink_Fac[i])', 2)

# ---------------------------------------------------------------- 42: Segador con escala fija
cambia('// Ticks entre siegas: 20 (0,6 s) menos 2 por arma con tier, como poco 8 (0,24 s); luego se divide por su escala.\n',
       '// Ticks entre siegas: 20 (0,6 s) menos 2 por arma con tier, como poco 8 (0,24 s). v29n: las almas no lo cambian.\n')
cambia_en('Shi_Segador', '    set Ink_S[i] = Shi_GS\n', '    set Ink_S[i] = 1.\n')
cambia_en('Shi_Segador', "60., f, Ink_AFac[i] * Ink_S[i], 1.,", "60., f, 1., 1.,")
cambia_en('Shi_Segador', 'x, y, 0., Ink_AFac[i], 20)', 'x, y, 0., RMinBJ(1.3, Ink_AFac[i]), 20)')
cambia_en('Shi_PasoSegador', '    local integer iv = IMaxBJ(6, R2I(Ink_A[i] / s))\n', '    local integer iv = IMaxBJ(6, R2I(Ink_A[i]))\n')
cambia_en('Shi_PasoSegador', 'Ink_Fac[i] * s, Ink_AFac[i] * s, Ink_X[i], Ink_Y[i], 350.', 'Ink_Fac[i] * s, Ink_AFac[i], Ink_X[i], Ink_Y[i], 350.')
cambia_en('Shi_PasoSegador', 'call Shi_Garra(Ink_X[i], Ink_Y[i], 1.2 * Ink_AFac[i] * s)', 'call Shi_Garra(Ink_X[i], Ink_Y[i], 1.2)')
cambia_en('Shi_PasoSegador', 'Ink_Fac[i] * s, Ink_AFac[i] * s, Ink_X[i], Ink_Y[i], 450.', 'Ink_Fac[i] * s, Ink_AFac[i], Ink_X[i], Ink_Y[i], 450.')
cambia_en('Shi_PasoSegador', 'Ink_Y[i], 450. * Ink_AFac[i] * s / 128., 1.4, 450. * Ink_AFac[i] * s, 440., 1.)',
          'Ink_Y[i], RMinBJ(4.5, 450. * Ink_AFac[i] / 128.), 1.4, 450. * Ink_AFac[i], 440., 1.)')

# ---------------------------------------------------------------- 43: R con guadañas y golpe final completo
cambia_en('Shi_PasoInfierno', '    local integer iv = IMaxBJ(5, R2I(12. / Ink_S[i]))\n', '    local integer iv = 12\n')
cambia_en('Shi_PasoInfierno', '''    // 3. Cadenas del centro: empalan de 2 en 2 y arrastran por el aire (700 al llegar).
''', '''    // 3. Cadenas desde arriba del centro: empalan de 2 en 2 y arrastran por el aire (700 al llegar).
''')
cambia_en('Shi_PasoInfierno', '''    // 4. Atadura''', '''    // v29n: la antigua Q, guadañas que cruzan la prisión al azar.
    if k >= 20 and k <= 300 and ModuloInteger(k - 20, 15) == 0 then
        call Shi_Guadana(p, x, y, r, Ink_Fac[i])
    endif
    // 4. Atadura''')
cambia_en('Shi_PasoInfierno', '''    // 6. Se cierra: golpe final.
''', '''    // 6. Se cierra: golpe final con el daño completo de la R (v29n: Tec_Base, 5800 en la carta por su factor).
''')
cambia_en('Shi_PasoInfierno', 'x, y, 1500., 600., 0., null)', 'x, y, 1500., Tec_Base[163], 0., null)')

cambia_en('Shi_Paso', '''    elseif t == 46 then
        return Shi_PasoAzul(i)
''', '''    elseif t == 46 then
        set fin = Shi_PasoAzul(i)
        if fin then
            set Shi_AzulVuelo[Ink_P[i]] = IMaxBJ(0, Shi_AzulVuelo[Ink_P[i]] - 1)
        endif
        return fin
''')

# ---------------------------------------------------------------- botones
pon('Shi_BotQ', r'''function Shi_BotQ takes nothing returns nothing
    local integer p = Cop_Inicio()
    local unit u
    local integer n = 0
    local real r
    if p < 0 then
        return
    endif
    // v29n: Cadena maldita. Empala a todos los enemigos a 350 del punto (900 arriba) y los maldice 10 s.
    call Cop_Punto(0., 900.)
    call Shi_Gastar(p, 350.)
    set Cop_Fac = Cop_Fac * Shi_GS
    set Shi_GS = 1.
    set r = 350. * Cop_AFac
    call Ink_Tocan(p, Cop_PX, Cop_PY, r)
    loop
        set u = FirstOfGroup(Ink_Grupo)
        exitwhen u == null
        call GroupRemoveUnit(Ink_Grupo, u)
        if not IsUnitType(u, UNIT_TYPE_STRUCTURE) then
            set n = n + 1
            call Shi_Maldecir(p, u)
            call Shi_Jalon(p, u, GetUnitX(u), GetUnitY(u), 3, 900., Cop_Fac)
        endif
    endloop
    call Fnx_Efe("Abilities\\Spells\\Undead\\AnimateDead\\AnimateDeadTarget.mdl", Cop_PX, Cop_PY, 0., r / 300., 20)
    call Shi_Son2D("Sound\\Interface\\BattleNetWooshStereo1.wav", Cop_PX, Cop_PY, 100)
    call Shi_Anotar("Q fac " + R2S(Cop_Fac) + " area " + R2S(Cop_AFac) + " malditos " + I2S(n))
    call Ink_Arrancar()
endfunction
''')
cambia_en('Shi_BotW', '    call Shi_Gastar(p, 1500.)\n', '    call Shi_Gastar(p, 750.)\n')
cambia_en('Shi_BotW', '1500. * Cop_AFac / 165.', '750. * Cop_AFac / 165.')
cambia_en('Shi_BotE', '    call Shi_Gastar(p, 350.)\n', '    call Shi_Gastar(p, 350.)\n    set Cop_Fac = Cop_Fac * Shi_GS\n')
cambia('// ======================================================================== v29l: Shinigami, botones y pasivas (v29m)\n',
       '// ======================================================================== v29l: Shinigami, botones y pasivas (v29m, v29n)\n')

if PRUEBA:
    cambia('call PreloadGenEnd("lat\\\\v29m-1.txt")', 'call PreloadGenEnd("lat\\\\v29n-1.txt")')
    cambia('call Reg("inicio v29m-prueba")', 'call Reg("inicio v29n-prueba")')

src = src.replace('\n', '\r\n')
assert src.count('v29n') >= 10
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v29n listo', 'prueba' if PRUEBA else 'normal')
