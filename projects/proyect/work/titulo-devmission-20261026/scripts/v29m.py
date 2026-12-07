#!/usr/bin/env python3
"""v29m (01/12/2026), sobre v29l. Shinigami rehecho a pedido de Leon:
"con la Q que salgan 3 en abanico, si el jugador ya tiene suficientes almas las usa en su habilidad siguiente
potenciando danio y aumentando su escala e intervalos [...] todas las muertes iran como almas al jugador [...] ampliar
x5 el area de la W, en 2 en 2 ira jalando enemigos durante 5 segundos al centro para luego explotar el danio al ultimo,
segador tambien lanzara 2 en total, el intervalo se mejora con las armas que tenga el jugador, en la R que las cadenas
tengan mas altura [...] saldran cadenas del centro jalando enemigos de 2 en 2 rapidamente hacia el centro, ahora durara
10 segundos, hay que darle mas escala, [...] Chain Impale [...] al levantarlo hacia arriba, saldra la cadena del centro
y lo jalara en el aire, la cadena siempre al jalar al centro hara danio alto, tambien estara en los ataque pero solo
levantara y caera, en caso de morir saldra una cadena del shinagami y tomara esa alma nueva, sera una alma azul, esta
potenciara el area de la siguiente habilidad usara, tendra maximo 3 y subira en 150 cada una [...] las altura debe ser
muy alto de ese impale, ahora las manos [...] Demon Hand [...] la haces grande para que quepa en todo el area de la R".

Sustituye el bloque del Shinigami de v29l (piezas 40-44) por el rehecho (40-47):
- Almas moradas: toda baja del Shinigami (y de sus marcados) suelta una; orbitan (hasta 6, 20 s sin nuevas) aunque
  no tenga la Cosecha, que ahora sólo da la amplificación. Con 3 o más, la técnica siguiente las gasta (Shi_Gastar):
  Shi_GS = 1 + 0,15 por alma de daño, escala y ritmo.
- Almas azules (hasta 3): el empalamiento de los disparos (Marca de la muerte) levanta y deja caer; si el blanco
  muere, una cadena del Shinigami trae su alma azul (46). Cada una suma 150 al área de la técnica siguiente.
- 40 Q: 3 copias en abanico (±20°); las almas que recogen van al Shinigami al volver (efectos en Ink_SE).
- 41 W: puerta de 1500 (antes 300 de golpe), cadenas del centro de 2 en 2 durante 5 s (45, por el suelo), estallido.
- 42 E: 2 Segadores; siega cada 0,6 s − 0,06 s por arma con tier (mín. 0,24 s), dividido por Shi_GS.
- 43 R: 10 s, prisión r/140 con cadenas más altas (ShiPrision a 0,45 de alto), cadenas del cielo desde 2800,
  empalamientos del centro de 2 en 2 que levantan muy alto (escala 3,2) y arrastran por el aire (45), 3 manos
  demoníacas de escala r/128 (cubren el área).
- 45 cadena/empalamiento, 46 alma azul con su cadena, 47 mano demoníaca (golpea al cerrarse, 1,0 s / velocidad).
Sólo -prueba: registro lat\\v29m-1.txt.
Uso: v29m.py ENTRADA_V29L.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')
assert 'v29l' in src and 'v29m' not in src and 'Shi_Jalon' not in src
PRUEBA = 'function Reg takes string s returns nothing' in src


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
    a, b = (0xb0, 0x80, 0xff), (0xf4, 0xe8, 0xff)
    n = len(nombre)
    out = []
    for k, ch in enumerate(nombre):
        t = 1 - abs((k - (n - 1) / 2) / ((n - 1) / 2)) if n > 1 else 1
        c = ''.join('%02x' % round(a[j] + (b[j] - a[j]) * t) for j in range(3))
        out.append('|cff%s%s|r' % (c, ch))
    return ''.join(out)


def bloque(inicio, hasta):
    """Texto entre la marca de inicio (incluida) y la función 'hasta' (excluida)."""
    a = src.index(U(inicio))
    b = src.index('function ' + hasta + ' takes', a)
    assert src.count(U(inicio)) == 1
    return src[a:b]


VIEJO = bloque('// ======================================================================== v29l: Shinigami\n', 'Ink_Tick')
VIEJOB = bloque('// ======================================================================== v29l: Shinigami, botones y pasivas\n',
                'Prc_Golpe')


def vieja(nombre, de=None):
    """Función de v29l tal cual (ya en la codificación del j)."""
    m = re.search(r'^function ' + re.escape(nombre) + r' takes[^\n]*\n', de or VIEJO, re.M)
    assert m, nombre
    t = de or VIEJO
    return t[m.start():t.index('\nendfunction\n', m.end() - 1) + len('\nendfunction\n')]


# ---------------------------------------------------------------- globales
cambia('''lightning array Shi_RL
endglobals
''', '''lightning array Shi_RL
// v29m: almas que gasta la técnica siguiente, almas azules, cadenas que arrastran y empalan.
real Shi_GS = 1.
integer array Shi_Azul
unit array Shi_AzulU
effect array Shi_AzulE
integer array Shi_Vuelo
real array Shi_ImpCd
group Shi_JG = null
lightning array Shi_JL
boolean array Shi_JOn
endglobals
''')

# ---------------------------------------------------------------- reloj, piezas, textos
cambia_en('Ink_Tick', '''        elseif t >= 40 and t <= 44 then
            // v29l: piezas del Shinigami.''', '''        elseif t >= 40 and t <= 47 then
            // v29l: piezas del Shinigami (v29m: hasta 47).''')
cambia(r'''    call Preload("war3mapImported\\RetratoShinigami.mdx")
''', r'''    call Preload("war3mapImported\\RetratoShinigami.mdx")
    // v29m: mano demoníaca y empalamiento de cadena.
    call Preload("war3mapImported\\ShiManoDemonio.mdx")
    call Preload("war3mapImported\\ShiImpale.mdx")
    call Preload("Abilities\\Weapons\\SpiritOfVengeanceMissile\\SpiritOfVengeanceMissile.mdx")
''')
cambia('''    set Cua_Des[164] = "Pasiva: tus disparos marcan;|nsus almas buscan enemigos."''',
       '''    set Cua_Des[164] = "Pasiva: marca y empala;|nsus almas azules dan área."''')

CL = '|cff808080'
JF = '|cffc080ffEn jefes, arrastre y aturdir: la mitad.|r'
TEXTOS = {
    160: ['3 copias del Segador salen en abanico', 'hasta 900 dejando garras y vuelven: 350',
          'a 200 a la ida y a la vuelta. Cada alma', 'que recogen las agranda un 15 % y va',
          'contigo al volver. Con 3 o más almas,', 'tu técnica siguiente las gasta: +15 %',
          'de daño, escala y ritmo por alma.', CL + 'Recarga 13,16 s, sin maná.|r'],
    161: ['Abre una puerta de 1500 en el punto.', 'Durante 5 s salen cadenas de 2 en 2 que',
          'arrastran enemigos al centro (450 a 300', 'al llegar). Al cerrarse estalla: 600 a',
          '1500 y aturde 1 s.', '', JF, CL + 'Recarga 19,74 s, sin maná.|r'],
    162: ['Salen 2 Segadores en el punto: flotan', '6 s, van hacia los enemigos y siegan',
          '(220 a 350) cada 0,6 s, 0,06 s menos', 'por arma que tengas. Al final, guadaña',
          'y mano demoníaca: 440 y 440 a 450. Sus', 'almas van luego al Shinigami.', JF,
          CL + 'Recarga 19,74 s, sin maná.|r'],
    163: ['Prisión de 1500 durante 10 s con daño', 'continuo (90 cada 0,3 s). Cadenas del',
          'centro empalan de 2 en 2 muy alto y', 'arrastran por el aire al centro (700).',
          'Una mano demoníaca gigante golpea 3', 'veces (1000) y 2 Segadores vigilan. Al',
          'cerrar, 600 a todo el círculo.', CL + 'Recarga 36,45 s, sin maná.|r'],
    164: ['Tus disparos marcan 8 s y a veces una', 'cadena empala al blanco muy alto y cae',
          '(300). Si muere, una cadena tuya trae', 'su alma azul (hasta 3): +150 de área a',
          'tu técnica siguiente por cada una.', 'Toda baja tuya suelta un alma (cura 1 %);',
          'las de los marcados buscan antes a', 'otro enemigo a 600 (250).'],
    165: ['Tus almas (hasta 6) orbitan a tu', 'alrededor y cada una sube tu daño un',
          '2,5 % (7 % en T7) mientras las llevas.', '', 'Sin almas nuevas en 20 s se van una a',
          'una; gastarlas en una técnica también', 'las quita.', ''],
    166: ['Al acertar con el arma, a veces una mano', 'demoníaca sale del suelo y aplasta al',
          'blanco: 400 a 150 y aturde 1,2 s.', '', '', '', '', CL + 'Como mucho una cada 3 s.|r'],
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

ANOTAR = '    call Reg("shi " + s)\n' if PRUEBA else ''
PUERTA = r'Sound\\Interface\\BattleNetDoorsStereo2.wav'
NACE = r'Sound\\Interface\\BattlenetBirth1.wav'
MUERE = r'Sound\\Interface\\BattlenetDeath1.wav'
RAFAGA = r'Sound\\Interface\\BattleNetWooshStereo1.wav'
TIERRA = r'Sound\\Interface\\GlueScreenEarthQuake1.wav'
GEMA = r'Abilities\\Spells\\Items\\AIso\\SoulGem.wav'
ALMA = r'Abilities\\Spells\\Undead\\Possession\\PossessionMissile.mdl'
AZUL = r'Abilities\\Weapons\\SpiritOfVengeanceMissile\\SpiritOfVengeanceMissile.mdl'
ANIMA = r'Abilities\\Spells\\Undead\\AnimateDead\\AnimateDeadTarget.mdl'

# ---------------------------------------------------------------- código nuevo (tokens @X@ se sustituyen al final)
NUEVO1 = r'''// ======================================================================== v29l: Shinigami (v29m: rehecho)
'''
# (Shi_Anotar, Shi_Son2D, Shi_Marcar, Shi_Golpe, Shi_Garra: de v29l tal cual)
NUEVO2 = r'''
// ---------------------------------------------------------------- v29m: rayos de cadena (reserva de 64)
function Shi_JSlot takes nothing returns integer
    local integer s = 0
    loop
        exitwhen s >= 64
        if not Shi_JOn[s] then
            set Shi_JOn[s] = true
            return s
        endif
        set s = s + 1
    endloop
    return -1
endfunction

function Shi_JRayo takes integer s, real x1, real y1, real z1, real x2, real y2, real z2 returns nothing
    if s < 0 then
        return
    endif
    if Shi_JL[s] == null then
        set Shi_JL[s] = AddLightningEx("SHCH", true, x1, y1, z1, x2, y2, z2)
    else
        call MoveLightningEx(Shi_JL[s], true, x1, y1, z1, x2, y2, z2)
    endif
endfunction

function Shi_JLibre takes integer s returns nothing
    if s < 0 then
        return
    endif
    if Shi_JL[s] != null then
        call DestroyLightning(Shi_JL[s])
        set Shi_JL[s] = null
    endif
    set Shi_JOn[s] = false
endfunction

// ---------------------------------------------------------------- 47: mano demoníaca (Demon Hand de Judash137)
// Sale del suelo y se cierra a 1,0 s / ts; la palma cae 22 × escala por delante de su origen, sobre (x, y). El golpe
// (radio r, daño d por fac, aturde atu) llega entonces.
function Shi_Mano takes integer p, real fac, real x, real y, real s, real ts, real r, real d, real atu returns nothing
    local real f = GetRandomReal(0., 6.2832)
    local integer i = Ink_Nueva(47, p, x, y)
    call Ink_Pieza('hKk5', x + 22. * s * Cos(f), y + 22. * s * Sin(f), 0., f * bj_RADTODEG, s, ts, 255, 255, 255, R2I(17. / ts))
    call SetUnitAnimationByIndex(Ink_Ult, 0)
    if i < 0 then
        call Shi_Golpe(p, fac, 1., x, y, r, d, atu, null)
        return
    endif
    set Ink_Fac[i] = fac
    set Ink_AFac[i] = 1.
    set Ink_D[i] = d
    set Ink_S[i] = r
    set Ink_A[i] = atu
    set Ink_X2[i] = I2R(R2I(33. / ts))
endfunction

function Shi_PasoMano takes integer i returns boolean
    if Ink_K[i] < R2I(Ink_X2[i]) then
        return false
    endif
    call Shi_Golpe(Ink_P[i], Ink_Fac[i], 1., Ink_X[i], Ink_Y[i], Ink_S[i], Ink_D[i], Ink_A[i], null)
    if Ink_S[i] >= 600. then
        call Ytx_Temblor(Ink_X[i], Ink_Y[i], Ink_S[i] * 1.5, 5., 0.6)
        call Shi_Son2D("@MUERE@", Ink_X[i], Ink_Y[i], 100)
    endif
    return true
endfunction

// ---------------------------------------------------------------- almas moradas (orbitan) y azules
function Shi_AmpCalc takes integer p returns nothing
    // v29m: la amplificación sólo con la Cosecha; las almas orbitan siempre.
    if Tec_Niv[p * 200 + 165] > 0 then
        set Shi_Amp[p] = I2R(Shi_Almas[p]) * (0.025 + 0.0075 * I2R(IMinBJ(7, IMaxBJ(1, Tec_Niv[p * 200 + 165])) - 1))
    else
        set Shi_Amp[p] = 0.
    endif
endfunction
'''
# (Shi_AlmaQuitar de v29l; Shi_Cosecha de v29l con 20 s)
NUEVO3 = r'''
function Shi_AzulQuitar takes integer p returns nothing
    local integer j = Shi_Azul[p] - 1
    if j < 0 then
        return
    endif
    call DestroyEffect(Shi_AzulE[p * 3 + j])
    call Fnx_Soltar(Shi_AzulU[p * 3 + j], 5)
    set Shi_AzulE[p * 3 + j] = null
    set Shi_AzulU[p * 3 + j] = null
    set Shi_Azul[p] = j
    set Shi_Orb = Shi_Orb - 1
endfunction

function Shi_AzulSuma takes integer p returns nothing
    local integer j = Shi_Azul[p]
    local unit h = Game_Hero[p]
    if j >= 3 or h == null then
        set h = null
        return
    endif
    set Shi_AzulU[p * 3 + j] = Fnx_Dumi(GetUnitX(h), GetUnitY(h), 170., 0.9)
    set Shi_AzulE[p * 3 + j] = AddSpecialEffectTarget("@AZUL@", Shi_AzulU[p * 3 + j], "origin")
    set Shi_Azul[p] = j + 1
    set Shi_Orb = Shi_Orb + 1
    call Shi_Anotar("azul " + I2S(Shi_Azul[p]))
    set h = null
endfunction

function Shi_AlmaTick takes nothing returns nothing
    local real ahora = TimerGetElapsed(s__RapidPair_clock)
    local integer p = 0
    local integer j
    local integer n
    local integer b
    local unit h
    local real a
    set Shi_Giro = Shi_Giro + 0.07
    loop
        exitwhen p > 7
        set n = Shi_Almas[p]
        set b = Shi_Azul[p]
        if n + b > 0 then
            set h = Game_Hero[p]
            if h == null or not UnitAlive(h) or GetUnitTypeId(h) != 'hShi' then
                loop
                    exitwhen Shi_Almas[p] == 0
                    call Shi_AlmaQuitar(p)
                endloop
                loop
                    exitwhen Shi_Azul[p] == 0
                    call Shi_AzulQuitar(p)
                endloop
            else
                if n > 0 and ahora >= Shi_AlmaT[p] then
                    call Shi_AlmaQuitar(p)
                    set Shi_AlmaT[p] = ahora + 1.5
                endif
                set n = Shi_Almas[p]
                set j = 0
                loop
                    exitwhen j >= n
                    set a = Shi_Giro + 6.2832 * I2R(j) / I2R(n)
                    call SetUnitX(Shi_AlmaU[p * 6 + j], GetUnitX(h) + 110. * Cos(a))
                    call SetUnitY(Shi_AlmaU[p * 6 + j], GetUnitY(h) + 110. * Sin(a))
                    set j = j + 1
                endloop
                set j = 0
                loop
                    exitwhen j >= b
                    set a = 6.2832 * I2R(j) / I2R(b) - 1.3 * Shi_Giro
                    call SetUnitX(Shi_AzulU[p * 3 + j], GetUnitX(h) + 65. * Cos(a))
                    call SetUnitY(Shi_AzulU[p * 3 + j], GetUnitY(h) + 65. * Sin(a))
                    set j = j + 1
                endloop
            endif
        endif
        set p = p + 1
    endloop
    set h = null
endfunction

// La técnica que empieza gasta las almas: con 3 o más moradas, Shi_GS = 1 + 0,15 por alma (daño, escala y ritmo);
// cada azul suma 150 al radio principal de la técnica (base), es decir, Cop_AFac × (base + 150 b) / base.
function Shi_Gastar takes integer p, real base returns nothing
    local integer n = Shi_Almas[p]
    local integer b = Shi_Azul[p]
    set Shi_GS = 1.
    if n >= 3 then
        set Shi_GS = 1. + 0.15 * I2R(n)
        loop
            exitwhen Shi_Almas[p] == 0
            call Shi_AlmaQuitar(p)
        endloop
    endif
    if b > 0 then
        set Cop_AFac = Cop_AFac * ( base + 150. * I2R(b) ) / base
        loop
            exitwhen Shi_Azul[p] == 0
            call Shi_AzulQuitar(p)
        endloop
    endif
    if ( n >= 3 or b > 0 ) and Game_Hero[p] != null then
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\DarkRitual\\DarkRitualTarget.mdl", Game_Hero[p], "origin"))
    endif
    call Shi_Anotar("gasta moradas " + I2S(n) + " azules " + I2S(b) + " gs " + R2S(Shi_GS) + " area " + R2S(Cop_AFac))
endfunction
'''
# (Shi_Destino de v29l)
NUEVO4 = r'''
// Llega un alma: a una copia (j >= 0) la agranda un 15 % (hasta ×2,5) y la lleva consigo (v29m: al acabar va al
// Shinigami); al Shinigami le cura un 1 % y se queda en órbita (v29m: siempre; la Cosecha da la amplificación).
function Shi_Llega takes integer p, integer j returns nothing
    local real b = 1.
    local integer c = 0
    if j >= 0 then
        set Ink_S[j] = RMinBJ(2.5, Ink_S[j] + 0.15)
        if Ink_T[j] == 40 then
            set b = 0.8
        endif
        call SetUnitScale(Ink_U[j], b * Ink_AFac[j] * Ink_S[j], b * Ink_AFac[j] * Ink_S[j], b * Ink_AFac[j] * Ink_S[j])
        loop
            exitwhen c >= 16
            if Ink_SE[j * 16 + c] == null then
                set Ink_SE[j * 16 + c] = AddSpecialEffectTarget("@ALMA@", Ink_U[j], "origin")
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

function Shi_Alma takes integer p, real x, real y returns nothing
    local real f0 = Cop_Fac
    local real a0 = Cop_AFac
    local integer i
    local integer q = 0
    if Ink_N == 0 then
        loop
            exitwhen q > 7
            set Shi_Vuelo[q] = 0
            set q = q + 1
        endloop
    endif
    // Con la órbita llena y sin copias cerca, sin pieza (sólo cura).
    if Ink_N >= 100 or ( Shi_Almas[p] + Shi_Vuelo[p] >= 6 and Shi_Destino(p, x, y) < 0 ) then
        call Shi_Llega(p, -1)
        return
    endif
    set Cop_Fac = Tec_FacAb(p, 'AKqM')
    set i = Ink_Nueva(44, p, x, y)
    set Cop_Fac = f0
    set Cop_AFac = a0
    if i < 0 then
        call Shi_Llega(p, -1)
        return
    endif
    set Shi_Vuelo[p] = Shi_Vuelo[p] + 1
    set Ink_U[i] = Fnx_Dumi(x, y, 40., 1.)
    set Ink_E[i] = AddSpecialEffectTarget("@ALMA@", Ink_U[i], "origin")
    // Ink_Arrancar va después de Ink_Tick: lo llaman Oro_Muerte y los botones.
endfunction

// Muere un enemigo: suelta un alma para cada Shinigami que lo marcó y (v29m) para el Shinigami que lo mató.
function Shi_Muerte takes integer k, unit d returns nothing
    local real ahora = TimerGetElapsed(s__RapidPair_clock)
    local integer i = 0
    local boolean dado = false
    loop
        exitwhen i >= Mrk_Cnt
        if Mrk_U[i] == d and Mrk_C[i] == 2 and ahora - Mrk_T[i] <= 8. then
            set Mrk_U[i] = null
            if Mrk_P[i] == k then
                set dado = true
            endif
            call Shi_Alma(Mrk_P[i], GetUnitX(d), GetUnitY(d))
        endif
        set i = i + 1
    endloop
    if not dado and GetUnitTypeId(Game_Hero[k]) == 'hShi' then
        call Shi_Alma(k, GetUnitX(d), GetUnitY(d))
    endif
endfunction
'''

# (Shi_PasoAlma de v29l)
NUEVO5 = r'''
// ---------------------------------------------------------------- 46: alma azul que trae una cadena del Shinigami
function Shi_AzulCadena takes integer p, real x, real y returns nothing
    local integer i = -1
    if Game_Hero[p] == null or not UnitAlive(Game_Hero[p]) then
        return
    endif
    if Ink_N < 120 then
        set i = Ink_Nueva(46, p, x, y)
    endif
    if i < 0 then
        call Shi_AzulSuma(p)
        return
    endif
    set Ink_U[i] = Fnx_Dumi(x, y, 60., 1.1)
    set Ink_E[i] = AddSpecialEffectTarget("@AZUL@", Ink_U[i], "origin")
    set Ink_X2[i] = I2R(Shi_JSlot())
    call Shi_Anotar("cadena azul")
endfunction

// La cadena sale del Shinigami (5 ticks) y trae el alma a 55 por tick.
function Shi_PasoAzul takes integer i returns boolean
    local integer p = Ink_P[i]
    local integer k = Ink_K[i]
    local unit h = Game_Hero[p]
    local real hx
    local real hy
    local real dx
    local real dy
    local real d
    local real e = RMinBJ(1., I2R(k) / 5.)
    if h == null or not UnitAlive(h) or k > 200 then
        call Shi_JLibre(R2I(Ink_X2[i]))
        set h = null
        return true
    endif
    set hx = GetUnitX(h)
    set hy = GetUnitY(h)
    if k > 5 then
        set dx = hx - Ink_X[i]
        set dy = hy - Ink_Y[i]
        set d = SquareRoot(dx * dx + dy * dy)
        if d <= 60. then
            call Shi_JLibre(R2I(Ink_X2[i]))
            call Shi_AzulSuma(p)
            set h = null
            return true
        endif
        set Ink_X[i] = Ink_X[i] + dx / d * RMinBJ(55., d)
        set Ink_Y[i] = Ink_Y[i] + dy / d * RMinBJ(55., d)
        call SetUnitX(Ink_U[i], Ink_X[i])
        call SetUnitY(Ink_U[i], Ink_Y[i])
    endif
    call Shi_JRayo(R2I(Ink_X2[i]), hx, hy, Cop_Z(hx, hy) + 80., hx + (Ink_X[i] - hx) * e, hy + (Ink_Y[i] - hy) * e, Cop_Z(Ink_X[i], Ink_Y[i]) + 60.)
    set h = null
    return false
endfunction

// ---------------------------------------------------------------- 45: cadenas que arrastran y empalamientos
// Altura de la punta del empalamiento (Chain Impale de Judash137, escala 1) en el tick k de su Birth, medida cada
// 0,03 s: sale en el tick 7, arriba (434) del 12 al 25, baja hasta el 33.
function Shi_Punta takes integer k returns real
    if k < 7 or k > 33 then
        return 0.
    elseif k <= 12 then
        return RMinBJ(434., 77. * I2R(k - 6))
    elseif k <= 25 then
        return 434.
    endif
    return 434. - 60. * I2R(k - 25)
endfunction

// Enemigo al azar a menos de r de (x, y), a más de 250 del centro y sin otra cadena.
function Shi_Elegir takes integer p, real x, real y, real r returns unit
    local unit u
    local unit m = null
    local integer n = 0
    if Shi_JG == null then
        set Shi_JG = CreateGroup()
    endif
    call Ink_Tocan(p, x, y, r)
    loop
        set u = FirstOfGroup(Ink_Grupo)
        exitwhen u == null
        call GroupRemoveUnit(Ink_Grupo, u)
        if not IsUnitInGroup(u, Shi_JG) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and ( GetUnitX(u) - x ) * ( GetUnitX(u) - x ) + ( GetUnitY(u) - y ) * ( GetUnitY(u) - y ) > 62500. then
            set n = n + 1
            if GetRandomInt(1, n) == 1 then
                set m = u
            endif
        endif
    endloop
    set u = m
    set m = null
    return u
endfunction

// modo 0: cadena del centro (x, y) que arrastra por el suelo (W). 1: empala muy alto (escala 3,2) y la cadena del
// centro arrastra por el aire (R). 2: sólo empala (2,6) y deja caer (disparos). Al llegar o caer, d por fac. Los jefes
// no se levantan y se arrastran a la mitad.
function Shi_Jalon takes integer p, unit u, real x, real y, integer modo, real d, real fac returns nothing
    local integer i
    local real s = 2.6
    if u == null or Ink_N >= 110 or IsUnitType(u, UNIT_TYPE_STRUCTURE) then
        return
    endif
    if Shi_JG == null then
        set Shi_JG = CreateGroup()
    endif
    if IsUnitInGroup(u, Shi_JG) then
        return
    endif
    set i = Ink_Nueva(45, p, x, y)
    if i < 0 then
        return
    endif
    set Ink_Fac[i] = fac
    set Ink_AFac[i] = 1.
    set Ink_Fase[i] = modo
    set Ink_A[i] = d
    set Ink_G[i] = CreateGroup()
    call GroupAddUnit(Ink_G[i], u)
    call GroupAddUnit(Shi_JG, u)
    set Ink_X2[i] = -1.
    set Ink_Y2[i] = 0.
    set Ink_D[i] = 0.
    set Ink_S[i] = 0.
    if modo != 2 then
        set Ink_X2[i] = I2R(Shi_JSlot())
    endif
    if modo != 0 then
        if modo == 1 then
            set s = 3.2
        endif
        set Ink_S[i] = s
        set Ink_U[i] = Ink_Pieza('hKk6', GetUnitX(u), GetUnitY(u), 0., GetRandomReal(0., 360.), s, 1., 255, 255, 255, 0)
        call SetUnitAnimationByIndex(Ink_U[i], 0)
        if u != DevJefe and u != DevJefeB then
            set Ink_D[i] = 1.
            if UnitAddAbility(u, 'Amrf') then
                call UnitRemoveAbility(u, 'Amrf')
            endif
            if not IsUnitPaused(u) then
                call PauseUnit(u, true)
                set Ink_Y2[i] = 1.
            endif
        endif
    endif
endfunction

function Shi_PasoJalon takes integer i returns boolean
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
    local real ux
    local real uy
    local real dx
    local real dy
    local real d
    local real e
    local real paso = 70.
    local integer k0 = 0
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
        if modo == 2 then
            set fin = k >= 34
            set llega = fin
        else
            if modo == 1 then
                set k0 = 13
                set paso = 90.
            endif
            if u == DevJefe or u == DevJefeB then
                set paso = paso * 0.5
            endif
            if k >= k0 then
                // La cadena sale del centro en 4 ticks y luego arrastra.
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
                call Shi_JRayo(l, Ink_X[i], Ink_Y[i], cz + 40., Ink_X[i] + ( ux - Ink_X[i] ) * e, Ink_Y[i] + ( uy - Ink_Y[i] ) * e, cz + 40. + ( Cop_Z(ux, uy) + z + 60. - cz - 40. ) * e)
            endif
        endif
        if Ink_D[i] > 0. then
            call SetUnitFlyHeight(u, GetUnitDefaultFlyHeight(u) + z, 0.)
        endif
    endif
    if not fin then
        set u = null
        return false
    endif
    call Shi_JLibre(l)
    if u != null then
        call GroupRemoveUnit(Shi_JG, u)
        if GetUnitTypeId(u) != 0 then
            if Ink_D[i] > 0. then
                call SetUnitFlyHeight(u, GetUnitDefaultFlyHeight(u), 2500.)
            endif
            if Ink_Y2[i] > 0. then
                call PauseUnit(u, false)
            endif
            if llega and UnitAlive(u) then
                call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\Impale\\ImpaleHitTarget.mdl", u, "origin"))
                call Shi_Marcar(p, u)
                call Ink_Dano(p, u, Ink_A[i] * Ink_Fac[i])
            endif
            // Si el empalado por un disparo muere, una cadena del Shinigami trae su alma azul.
            if modo == 2 and GetWidgetLife(u) <= 0.405 then
                call Shi_AzulCadena(p, GetUnitX(u), GetUnitY(u))
            endif
        endif
    endif
    set u = null
    return true
endfunction
'''

NUEVO6 = r'''
// ---------------------------------------------------------------- 40: Guadaña errante (Q), 3 en abanico
function Shi_PasoGuadana takes integer i returns boolean
    local integer p = Ink_P[i]
    local integer k = Ink_K[i]
    local real s = Ink_S[i]
    local unit h = Game_Hero[p]
    local integer c = 0
    local real dx
    local real dy
    local real d
    if ModuloInteger(k, 13) == 0 then
        call SetUnitAnimationByIndex(Ink_U[i], 6)
    endif
    if Ink_Fase[i] == 0 then
        set Ink_X[i] = Ink_X[i] + 30. * Cos(Ink_A[i])
        set Ink_Y[i] = Ink_Y[i] + 30. * Sin(Ink_A[i])
        if not Cop_Dentro(Ink_X[i], Ink_Y[i]) or 30. * I2R(k) >= Ink_D[i] then
            set Ink_Fase[i] = 1
            call GroupClear(Ink_G[i])
        endif
    else
        if h != null and UnitAlive(h) then
            set Ink_X2[i] = GetUnitX(h)
            set Ink_Y2[i] = GetUnitY(h)
        endif
        set dx = Ink_X2[i] - Ink_X[i]
        set dy = Ink_Y2[i] - Ink_Y[i]
        set d = SquareRoot(dx * dx + dy * dy)
        if d <= 60. or k > 150 then
            // v29m: las almas que recogió van al Shinigami.
            loop
                exitwhen c >= 16
                if Ink_SE[i * 16 + c] != null then
                    call Shi_Llega(p, -1)
                endif
                set c = c + 1
            endloop
            set h = null
            return true
        endif
        set Ink_X[i] = Ink_X[i] + RMinBJ(36., d) * dx / d
        set Ink_Y[i] = Ink_Y[i] + RMinBJ(36., d) * dy / d
    endif
    call SetUnitX(Ink_U[i], Ink_X[i])
    call SetUnitY(Ink_U[i], Ink_Y[i])
    if ModuloInteger(k, IMaxBJ(2, R2I(4. / s))) == 0 then
        call Shi_Garra(Ink_X[i], Ink_Y[i], 0.8 * Ink_AFac[i] * s)
    endif
    call Shi_Golpe(p, Ink_Fac[i] * s, Ink_AFac[i] * s, Ink_X[i], Ink_Y[i], 200., 350., 0., Ink_G[i])
    set h = null
    return false
endfunction

// ---------------------------------------------------------------- 41: Cadenas del inframundo (W), 1500 de área
// Puerta de 5 s: cadenas del centro de 2 en 2 (cada 15 / Shi_GS ticks) que arrastran por el suelo (450 al llegar);
// al cerrarse estalla en todo el círculo (600, aturde 1 s).
function Shi_PasoCadenas takes integer i returns boolean
    local integer p = Ink_P[i]
    local integer k = Ink_K[i]
    local real x = Ink_X[i]
    local real y = Ink_Y[i]
    local real r = 1500. * Ink_AFac[i]
    local integer iv = IMaxBJ(5, R2I(15. / Ink_S[i]))
    if k == 37 then
        call SetUnitAnimationByIndex(Ink_U[i], 1)
    endif
    if k >= 167 then
        call SetUnitAnimationByIndex(Ink_U[i], 2)
        call Shi_Golpe(p, Ink_Fac[i], Ink_AFac[i], x, y, 1500., 600., 1., null)
        call Fnx_Efe("@ANIMA@", x, y, 0., r / 400., 20)
        call Fnx_Efe("Abilities\\Spells\\Undead\\DeathPact\\DeathPactTarget.mdl", x, y, 0., r / 300., 20)
        call Shi_Son2D("@PUERTA@", x, y, 100)
        call Ytx_Temblor(x, y, r * 1.2, 4., 0.6)
        return true
    endif
    if k >= 8 and k <= 150 and ModuloInteger(k - 8, iv) == 0 then
        call Shi_Jalon(p, Shi_Elegir(p, x, y, r), x, y, 0, 450., Ink_Fac[i])
        call Shi_Jalon(p, Shi_Elegir(p, x, y, r), x, y, 0, 450., Ink_Fac[i])
    endif
    return false
endfunction
'''
# (Shi_Slot de v29l)
NUEVO7 = r'''
// ---------------------------------------------------------------- 42: Segador (2 en la E y 2 en la R)
// Ticks entre siegas: 20 (0,6 s) menos 2 por arma con tier, como poco 8 (0,24 s); luego se divide por su escala.
function Shi_ArmasIv takes integer p returns real
    local integer c = 0
    local integer n = 0
    loop
        exitwhen c > 6
        if Arm_Tier[p * 7 + c] > 0 then
            set n = n + 1
        endif
        set c = c + 1
    endloop
    return RMaxBJ(8., 20. - 2. * I2R(n))
endfunction

function Shi_Segador takes integer p, real x, real y, real f returns integer
    local integer i = Ink_Nueva(42, p, x, y)
    if i < 0 then
        return -1
    endif
    set Ink_S[i] = Shi_GS
    set Ink_A[i] = Shi_ArmasIv(p)
    set Ink_U[i] = Ink_Pieza('hKk1', x, y, 60., f, Ink_AFac[i] * Ink_S[i], 1., 255, 255, 255, 0)
    call SetUnitVertexColor(Ink_U[i], 255, 255, 255, 230)
    call SetUnitAnimationByIndex(Ink_U[i], 0)
    call Fnx_Efe("Abilities\\Spells\\Undead\\DarkRitual\\DarkRitualTarget.mdl", x, y, 0., Ink_AFac[i], 20)
    call Shi_Son2D("@NACE@", x, y, 90)
    return i
endfunction

function Shi_PasoSegador takes integer i returns boolean
    local integer p = Ink_P[i]
    local integer k = Ink_K[i]
    local real s = Ink_S[i]
    local integer iv = IMaxBJ(6, R2I(Ink_A[i] / s))
    local integer c = 0
    local unit u
    local real dx
    local real dy
    local real d
    if Ink_Fase[i] == 0 then
        if k >= 200 then
            set Ink_Fase[i] = 1
            set Ink_D[i] = I2R(k)
            call SetUnitAnimationByIndex(Ink_U[i], 5)
            return false
        endif
        if ModuloInteger(k, iv) == iv / 2 then
            call SetUnitAnimationByIndex(Ink_U[i], 2 + ModuloInteger(k / iv, 2))
            call Shi_Golpe(p, Ink_Fac[i] * s, Ink_AFac[i] * s, Ink_X[i], Ink_Y[i], 350., 220., 0., null)
            call Shi_Garra(Ink_X[i], Ink_Y[i], 1.2 * Ink_AFac[i] * s)
        endif
        if ModuloInteger(k, 10) == 1 then
            call GroupClear(Fnx_GX)
            set u = Fnx_Cerca(p, Ink_X[i], Ink_Y[i], 900. * Ink_AFac[i])
            if u != null then
                set Ink_X2[i] = GetUnitX(u)
                set Ink_Y2[i] = GetUnitY(u)
            else
                set Ink_X2[i] = Ink_X[i]
                set Ink_Y2[i] = Ink_Y[i]
            endif
            set u = null
        endif
        set dx = Ink_X2[i] - Ink_X[i]
        set dy = Ink_Y2[i] - Ink_Y[i]
        set d = SquareRoot(dx * dx + dy * dy)
        if d > 150. and Cop_Dentro(Ink_X[i] + 7. * dx / d, Ink_Y[i] + 7. * dy / d) then
            set Ink_X[i] = Ink_X[i] + 7. * dx / d
            set Ink_Y[i] = Ink_Y[i] + 7. * dy / d
            call SetUnitX(Ink_U[i], Ink_X[i])
            call SetUnitY(Ink_U[i], Ink_Y[i])
            call SetUnitFacing(Ink_U[i], Atan2(dy, dx) * bj_RADTODEG)
        endif
        return false
    endif
    // Golpe de guadaña (Spell Slam) y mano demoníaca; luego Death. Las almas que llevaba salen hacia el Shinigami.
    set k = k - R2I(Ink_D[i])
    if k == 18 then
        call Shi_Golpe(p, Ink_Fac[i] * s, Ink_AFac[i] * s, Ink_X[i], Ink_Y[i], 450., 440., 1., null)
        call Shi_Mano(p, Ink_Fac[i] * s, Ink_X[i], Ink_Y[i], 450. * Ink_AFac[i] * s / 128., 1.4, 450. * Ink_AFac[i] * s, 440., 1.)
        call Shi_Son2D("@MUERE@", Ink_X[i], Ink_Y[i], 90)
        call Ytx_Temblor(Ink_X[i], Ink_Y[i], 1200., 4., 0.4)
        loop
            exitwhen c >= 16
            if Ink_SE[i * 16 + c] != null then
                call DestroyEffect(Ink_SE[i * 16 + c])
                set Ink_SE[i * 16 + c] = null
                call Shi_Alma(p, Ink_X[i], Ink_Y[i])
            endif
            set c = c + 1
        endloop
    endif
    if k == 37 then
        call SetUnitAnimationByIndex(Ink_U[i], 7)
    endif
    return k >= 40
endfunction

// ---------------------------------------------------------------- 43: Infierno encadenado (R), 1500 de área, 10 s
function Shi_PasoInfierno takes integer i returns boolean
    local integer p = Ink_P[i]
    local integer k = Ink_K[i]
    local integer s = R2I(Ink_D[i])
    local real x = Ink_X[i]
    local real y = Ink_Y[i]
    local real r = 1500. * Ink_AFac[i]
    local integer iv = IMaxBJ(5, R2I(12. / Ink_S[i]))
    local integer j
    local real a
    local real jx
    local real jy
    local real jz
    // 1. Caen 12 cadenas del cielo (desde 2800) en dos anillos (0,35 r y 0,75 r).
    if s >= 0 and k <= 30 then
        set j = 0
        loop
            exitwhen j >= 12
            set a = 0.5236 * I2R(j) + Ink_A[i]
            set jx = x + r * (0.35 + 0.4 * I2R(ModuloInteger(j, 2))) * Cos(a)
            set jy = y + r * (0.35 + 0.4 * I2R(ModuloInteger(j, 2))) * Sin(a)
            set jz = Cop_Z(jx, jy)
            if Shi_RL[s * 12 + j] == null then
            elseif k < 30 then
                call MoveLightningEx(Shi_RL[s * 12 + j], true, jx, jy, jz + 2800., jx, jy, jz + 2800. * (1. - RMinBJ(1., I2R(k) / 10.)))
            else
                call DestroyLightning(Shi_RL[s * 12 + j])
                set Shi_RL[s * 12 + j] = null
            endif
            if k == 10 then
                call Fnx_Efe("@ANIMA@", jx, jy, 0., 1.2, 20)
            endif
            set j = j + 1
        endloop
        if k == 30 then
            set Shi_SlotOn[s] = false
            set Ink_D[i] = -1.
        endif
    endif
    // 2. Se abre la prisión (Hell Bound aplastada a 0,45 de alto, escala r/140) y retiene.
    if k == 12 then
        set Ink_U[i] = Ink_Pieza('hKk3', x, y, 0., 0., r / 140., 1., 255, 255, 255, 0)
        call SetUnitAnimationByIndex(Ink_U[i], 0)
        call Fnx_Efe("@ANIMA@", x, y, 0., r / 400., 20)
        call Shi_Son2D("@PUERTA@", x, y, 110)
        call Ytx_Temblor(x, y, r * 1.5, 4., 1.5)
    endif
    if k == 49 then
        call SetUnitAnimationByIndex(Ink_U[i], 1)
    endif
    if k >= 12 and k < 333 and ModuloInteger(k, 2) == 0 then
        call Cop_Atraer(p, x, y, r, 8., 450.)
    endif
    // 3. Cadenas del centro: empalan de 2 en 2 y arrastran por el aire (700 al llegar).
    if k >= 20 and k <= 300 and ModuloInteger(k - 20, iv) == 0 then
        call Shi_Jalon(p, Shi_Elegir(p, x, y, r), x, y, 1, 700., Ink_Fac[i])
        call Shi_Jalon(p, Shi_Elegir(p, x, y, r), x, y, 1, 700., Ink_Fac[i])
    endif
    // 4. Atadura: daño continuo a todo el círculo (marca).
    if k >= 30 and k < 333 and ModuloInteger(k, 10) == 0 then
        call Shi_Golpe(p, Ink_Fac[i], Ink_AFac[i], x, y, 1500., 90., 0., null)
    endif
    // 5. La mano demoníaca gigante golpea 3 veces (escala r/128: su palma cubre el diámetro).
    if k == 60 or k == 150 or k == 240 then
        call Shi_Mano(p, Ink_Fac[i], x, y, r / 128., 1., r, 1000., 1.)
        call Son_3D("@GEMA@", x, y, 115, "SpellsEAX", Player(p))
    endif
    // 2 Segadores vigilan el borde (su daño ya lleva el de las almas en Ink_Fac).
    if k == 40 then
        set Cop_Fac = Ink_Fac[i]
        set Cop_AFac = Ink_AFac[i]
        set Shi_GS = 1.
        call Shi_Segador(p, x + 0.7 * r * Cos(Ink_A[i] + 1.5708), y + 0.7 * r * Sin(Ink_A[i] + 1.5708), Ink_A[i] * bj_RADTODEG - 90.)
        call Shi_Segador(p, x + 0.7 * r * Cos(Ink_A[i] - 1.5708), y + 0.7 * r * Sin(Ink_A[i] - 1.5708), Ink_A[i] * bj_RADTODEG + 90.)
        set Cop_Fac = 1.
        set Cop_AFac = 1.
    endif
    // 6. Se cierra: golpe final.
    if k >= 333 then
        call SetUnitAnimationByIndex(Ink_U[i], 2)
        call Shi_Golpe(p, Ink_Fac[i], Ink_AFac[i], x, y, 1500., 600., 0., null)
        call Shi_Son2D("@PUERTA@", x, y, 110)
        return true
    endif
    return false
endfunction

function Shi_Paso takes integer i returns boolean
    local integer t = Ink_T[i]
    local boolean fin
    if t == 40 then
        return Shi_PasoGuadana(i)
    elseif t == 41 then
        return Shi_PasoCadenas(i)
    elseif t == 42 then
        return Shi_PasoSegador(i)
    elseif t == 43 then
        return Shi_PasoInfierno(i)
    elseif t == 45 then
        return Shi_PasoJalon(i)
    elseif t == 46 then
        return Shi_PasoAzul(i)
    elseif t == 47 then
        return Shi_PasoMano(i)
    endif
    set fin = Shi_PasoAlma(i)
    if fin then
        set Shi_Vuelo[Ink_P[i]] = IMaxBJ(0, Shi_Vuelo[Ink_P[i]] - 1)
    endif
    return fin
endfunction
'''

BOTONES = r'''// ======================================================================== v29l: Shinigami, botones y pasivas (v29m)
function Shi_BotQ takes nothing returns nothing
    local integer p = Cop_Inicio()
    local integer i
    local integer j = -1
    local real ar
    local real a
    if p < 0 then
        return
    endif
    set ar = Cop_AFac
    call Shi_Gastar(p, 200.)
    // 3 copias en abanico (±20°); el alcance no crece con las almas azules.
    loop
        exitwhen j > 1
        set a = Cop_LA + 0.35 * I2R(j)
        set i = Ink_Nueva(40, p, Cop_HX, Cop_HY)
        if i >= 0 then
            set Ink_A[i] = a
            set Ink_D[i] = 900. * ar
            set Ink_S[i] = Shi_GS
            set Ink_X2[i] = Cop_HX
            set Ink_Y2[i] = Cop_HY
            set Ink_G[i] = CreateGroup()
            set Ink_U[i] = Ink_Pieza('hKk1', Cop_HX, Cop_HY, 40., a * bj_RADTODEG, 0.8 * Cop_AFac * Shi_GS, 1.5, 200, 220, 255, 0)
            call SetUnitVertexColor(Ink_U[i], 200, 220, 255, 210)
            call SetUnitAnimationByIndex(Ink_U[i], 6)
        endif
        set j = j + 1
    endloop
    set Shi_GS = 1.
    call Shi_Son2D("@RAFAGA@", Cop_HX, Cop_HY, 100)
    call Shi_Anotar("Q fac " + R2S(Cop_Fac) + " area " + R2S(Cop_AFac))
    call Ink_Arrancar()
endfunction
function Shi_BotW takes nothing returns nothing
    local integer p = Cop_Inicio()
    local integer i
    if p < 0 then
        return
    endif
    call Cop_Punto(150., 900.)
    call Shi_Gastar(p, 1500.)
    set Cop_Fac = Cop_Fac * Shi_GS
    set i = Ink_Nueva(41, p, Cop_PX, Cop_PY)
    if i >= 0 then
        set Ink_S[i] = Shi_GS
        set Ink_U[i] = Ink_Pieza('hKk3', Cop_PX, Cop_PY, 0., 0., 1500. * Cop_AFac / 165., 1., 255, 255, 255, 0)
        call SetUnitAnimationByIndex(Ink_U[i], 0)
        call Fnx_Efe("@ANIMA@", Cop_PX, Cop_PY, 0., 2., 20)
    endif
    set Shi_GS = 1.
    call Shi_Son2D("@PUERTA@", Cop_PX, Cop_PY, 100)
    call Shi_Anotar("W fac " + R2S(Cop_Fac) + " area " + R2S(Cop_AFac))
    call Ink_Arrancar()
endfunction
function Shi_BotE takes nothing returns nothing
    local integer p = Cop_Inicio()
    local real a
    local real x
    local real y
    local integer j = -1
    if p < 0 then
        return
    endif
    call Cop_Punto(150., 900.)
    call Shi_Gastar(p, 350.)
    // 2 Segadores a 250 a cada lado del punto.
    loop
        exitwhen j > 1
        set a = Cop_LA + 1.5708 * I2R(j)
        set x = Cop_PX + 250. * Cop_AFac * Cos(a)
        set y = Cop_PY + 250. * Cop_AFac * Sin(a)
        if not Cop_Dentro(x, y) then
            set x = Cop_PX
            set y = Cop_PY
        endif
        call Shi_Segador(p, x, y, Cop_LA * bj_RADTODEG)
        set j = j + 2
    endloop
    set Shi_GS = 1.
    call Shi_Anotar("E fac " + R2S(Cop_Fac) + " area " + R2S(Cop_AFac) + " siega " + R2S(Shi_ArmasIv(p)))
    call Ink_Arrancar()
endfunction
function Shi_BotR takes nothing returns nothing
    local integer p = Cop_Inicio()
    local integer s
    local integer i
    local integer j = 0
    local real r
    local real jx
    local real jy
    if p < 0 then
        return
    endif
    call Cop_Punto(0., 900.)
    call Shi_Gastar(p, 1500.)
    set Cop_Fac = Cop_Fac * Shi_GS
    set i = Ink_Nueva(43, p, Cop_PX, Cop_PY)
    if i < 0 then
        set Shi_GS = 1.
        return
    endif
    set Ink_A[i] = Cop_LA
    set Ink_S[i] = Shi_GS
    set Shi_GS = 1.
    set r = 1500. * Cop_AFac
    set s = Shi_Slot()
    set Ink_D[i] = I2R(s)
    if s >= 0 then
        loop
            exitwhen j >= 12
            set jx = Cop_PX + r * (0.35 + 0.4 * I2R(ModuloInteger(j, 2))) * Cos(0.5236 * I2R(j) + Cop_LA)
            set jy = Cop_PY + r * (0.35 + 0.4 * I2R(ModuloInteger(j, 2))) * Sin(0.5236 * I2R(j) + Cop_LA)
            set Shi_RL[s * 12 + j] = AddLightningEx("SHCH", true, jx, jy, Cop_Z(jx, jy) + 2800., jx, jy, Cop_Z(jx, jy) + 2800.)
            set j = j + 1
        endloop
    endif
    call Shi_Son2D("@TIERRA@", Cop_PX, Cop_PY, 110)
    call Ytx_Temblor(Cop_PX, Cop_PY, r * 1.5, 3., 1.)
    call Shi_Anotar("R fac " + R2S(Cop_Fac) + " area " + R2S(Cop_AFac) + " r " + R2S(r))
    call Ink_Arrancar()
endfunction

// Pasivas (sólo por disparo): Marca de la muerte (marca y, v29m, a veces empala: 300; si muere, alma azul) y Mano del
// alma (mano demoníaca: 400 a 150, aturde 1,2 s, cada 3 s).
function Shi_Pasivas takes integer p, unit b returns nothing
    local real ahora = TimerGetElapsed(s__RapidPair_clock)
    local real c = RMaxBJ(0.04, RMinBJ(0.25, 0.25 * Arm_Int[Arm_W(p)]))
    local real x = GetUnitX(b)
    local real y = GetUnitY(b)
    if Tec_Niv[p * 200 + 164] > 0 then
        if Shi_Marcar(p, b) == 1 then
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\DeathCoil\\DeathCoilSpecialArt.mdl", b, "overhead"))
        endif
        // Empalamiento: más constante que la mano (la probabilidad del arma entera, cada 0,8 s como mucho).
        if ahora >= Shi_ImpCd[p] and GetRandomReal(0., 1.) < c then
            set Shi_ImpCd[p] = ahora + 0.8
            call Shi_Jalon(p, b, x, y, 2, 300., Tec_FacAb(p, 'AKqM'))
            set Cop_Fac = 1.
            set Cop_AFac = 1.
        endif
    endif
    if Tec_Niv[p * 200 + 166] > 0 and ahora >= Shi_ManoCd[p] and GetRandomReal(0., 1.) < c / 3. then
        set Shi_ManoCd[p] = ahora + 3.
        set Cop_Fac = Tec_FacAb(p, 'AKqA')
        call Shi_Mano(p, Cop_Fac, x, y, RMaxBJ(1.2, 150. * Cop_AFac / 128.), 1.6, 150. * Cop_AFac, 400., 1.2)
        call Son_3D("@GEMA@", x, y, 80, "SpellsEAX", Player(p))
        set Cop_Fac = 1.
        set Cop_AFac = 1.
    endif
    call Ink_Arrancar()
endfunction
'''

TOK = {'@MUERE@': MUERE, '@AZUL@': AZUL, '@ALMA@': ALMA, '@ANIMA@': ANIMA, '@PUERTA@': PUERTA, '@NACE@': NACE,
       '@GEMA@': GEMA, '@RAFAGA@': RAFAGA, '@TIERRA@': TIERRA}


def tok(t):
    for a, b in TOK.items():
        t = t.replace(a, b)
    assert '@' not in t, re.findall(r'@\w+@', t)
    return U(t)


cos = vieja('Shi_Cosecha')
assert cos.count('+ 12.\n') == 1
cos = cos.replace('+ 12.\n', '+ 20.\n')
NUEVO = (tok(NUEVO1) + ''.join(vieja(n) + '\n' for n in ['Shi_Anotar', 'Shi_Son2D', 'Shi_Marcar', 'Shi_Golpe', 'Shi_Garra'])
         + tok(NUEVO2) + '\n' + vieja('Shi_AlmaQuitar') + '\n' + cos + tok(NUEVO3) + '\n' + vieja('Shi_Destino')
         + tok(NUEVO4) + '\n' + vieja('Shi_PasoAlma') + tok(NUEVO5) + tok(NUEVO6) + '\n' + vieja('Shi_Slot')
         + tok(NUEVO7) + '\n')
assert src.count(VIEJO) == 1 and src.count(VIEJOB) == 1
src = src.replace(VIEJO, NUEVO).replace(VIEJOB, tok(BOTONES) + '\n')
assert 'Shi_CadGrupo' not in src and 'hKk4' not in src.split('function Shi_Anotar')[1].split('function Prc_Golpe')[0]

if PRUEBA:
    cambia('call PreloadGenEnd("lat\\\\v29l-1.txt")', 'call PreloadGenEnd("lat\\\\v29m-1.txt")')
    cambia('call Reg("inicio v29l-prueba")', 'call Reg("inicio v29m-prueba")')

src = src.replace('\n', '\r\n')
assert src.count('v29m') >= 10
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v29m listo', 'prueba' if PRUEBA else 'normal')
