#!/usr/bin/env python3
"""v27x (30/11/2026), sobre v27w. Fénix elegible en la celda 3 (técnicas 89-92), según el diseño de Leon a partir de
DotA 6.83d (estudio en Proyect/docs/planes/dota-683d-heroes-e-ia.md). Sin pasiva, sin maná; todo lo hacen copias.

- 89 Q Icarus Dive (AFq1, 20 s, punto): una copia del Fénix recorre la elipse de DotA (1400 de largo, 500 de ancho,
  2 s): sale por la izquierda, llega a la punta a mitad de camino y vuelve por la derecha. Quema una vez a cada enemigo
  que toca (225) y lo frena 4 s.
- 90 W Bola solar (AFq2, 30 s, punto): proyectil al punto; estalla con la explosión nuclear (400) y deja 3 s un rayo
  del cielo al suelo (el de la E) que quema en 250.
- 91 E Rayo solar (AFq3, 30 s, unidad): dos copias a izquierda y derecha del Fénix, mirando al blanco, le lanzan un
  rayo 5 s. Daño constante cerca del blanco (250) y menor a lo largo de cada rayo (90). El rayo mide lo que haya entre
  la copia y el blanco; las copias siguen al Fénix. Si el blanco muere, pasa al enemigo más cercano.
- 92 R Supernova (AFq4, 90 s, punto): dos copias, como en la E, hacen Icarus en espejo hacia el punto (una sale por la
  izquierda y la otra por la derecha) y se encuentran en la punta, giran una alrededor de la otra y bajan al centro,
  donde nace el huevo. El huevo dura 10 s: hasta 4 rayos como la E a enemigos distintos cercanos, y suelta fénix que
  hacen Icarus y vuelven al huevo y bolas solares. Al acabar estalla (500) y aturde 1 s.
Daño: Tec_T6 = Tec_Base, así Cop_Fac = curva del tier; el código pasa el daño de T6.
Uso: v27x.py ENTRADA_V27W.j SALIDA.j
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
    assert src.count(f) == 1 and f.count(viejo) == 1, (nombre, f.count(viejo), viejo[:120])
    src = src.replace(f, f.replace(viejo, nuevo))


def al_final(nombre, texto):
    """Añade texto justo antes del endfunction de la función."""
    global src
    f = funcion(nombre)
    assert src.count(f) == 1 and f.endswith('\nendfunction\n')
    src = src.replace(f, f[:-len('endfunction\n')] + U(texto) + 'endfunction\n')


def antes_funcion(nombre, texto):
    global src
    f = funcion(nombre)
    assert src.count(f) == 1
    src = src.replace(f, U(texto) + '\n' + f)


assert 'Fnx_' not in src and "'hFnx'" not in src

# --- variables ---
cambia('\nendglobals\n', '''
// v27x: Fénix. Una lista de piezas: 1 Icarus (copia), 2 bola solar, 3 rayo solar de la E, 4 huevo de la R.
integer Fnx_Cnt = 0
timer Fnx_Reloj = null
group Fnx_GT = null
group Fnx_GX = null
integer array Fnx_T
integer array Fnx_M
integer array Fnx_P
integer array Fnx_K
integer array Fnx_NT
integer array Fnx_Fase
unit array Fnx_U
unit array Fnx_U2
unit array Fnx_B
effect array Fnx_E
lightning array Fnx_L
lightning array Fnx_L2
group array Fnx_G
real array Fnx_SX
real array Fnx_SY
real array Fnx_TX
real array Fnx_TY
real array Fnx_A
real array Fnx_Lg
real array Fnx_S
real array Fnx_Fac
real array Fnx_AFac
real array Fnx_D
real array Fnx_Rad
unit array Fnx_HB
lightning array Fnx_HL
endglobals
''')

# --- personaje: registro, cuerpo, botones, -pj ---
cambia_en('Pj_Registro', '''    call Pj_Fijar('hIvb', 2, 0, 'hMfI', 1., 'DT4I', 'hbiI', "Ivan", 105, 6)
''', '''    call Pj_Fijar('hIvb', 2, 0, 'hMfI', 1., 'DT4I', 'hbiI', "Ivan", 105, 6)
    // v27x: Fénix, celda 3; técnicas 89-92 (Q W E R, sin pasiva).
    call Pj_Fijar('hFnx', 3, 0, 'hMfF', 0.55, 'DT4F', 'hbiF', "Fénix", 89, 4)
''')
cambia_en('Game_Cuerpo', '''    if Hero_Choice[p] == 2 then
        set id='hIvb'
    endif
''', '''    if Hero_Choice[p] == 2 then
        set id='hIvb'
    endif
    // v27x: celda 3, Fénix.
    if Hero_Choice[p] == 3 then
        set id='hFnx'
    endif
''')
cambia_en('Don_Botones', '''    else
        call UnitAddAbility(Game_Ctrl[p], 'ATa1')
''', '''    elseif id == 'hFnx' then
        // v27x: Fénix (Q Icarus Dive, W Bola solar, E Rayo solar, R Supernova).
        call UnitAddAbility(Game_Ctrl[p], 'AFq1')
        call UnitAddAbility(Game_Ctrl[p], 'AFq2')
        call UnitAddAbility(Game_Ctrl[p], 'AFq3')
        call UnitAddAbility(Game_Ctrl[p], 'AFq4')
    else
        call UnitAddAbility(Game_Ctrl[p], 'ATa1')
''')
cambia_en('Pj_Cambiar', '''k < 0 or k > 2 or''', '''k < 0 or k > 3 or''')
cambia_en('Pj_Cambiar', '''"Uso: -pj N   0 Tauren, 1 Cairne, 2 Ivan"''', '''"Uso: -pj N   0 Tauren, 1 Cairne, 2 Ivan, 3 Fénix"''')
cambia("        call s__UnitHitShape_register('hIvb' , 1.6 , 48.) // v27g: Ivan, como h005\n",
       "        call s__UnitHitShape_register('hIvb' , 1.6 , 48.) // v27g: Ivan, como h005\n"
       "        call s__UnitHitShape_register('hFnx' , 1.6 , 48.) // v27x: Fénix, como Ivan\n")

# --- técnicas 89-92 ---
TEC = [  # x, puente, T6 (= base), tecla, ini, nombre, carta
    (89, 'AFq1', 2900., 'Q', 1, 'Icarus Dive', 'DL0L'),
    (90, 'AFq2', 2000., 'W', 0, 'Bola solar', 'DL0M'),
    (91, 'AFq3', 2100., 'E', 0, 'Rayo solar', 'DL0N'),
    (92, 'AFq4', 5800., 'R', 0, 'Supernova', 'DL0O'),
]
t = '    // v27x: técnicas del Fénix (T6 = base: el factor es la curva del tier).\n'
for x, pu, t6, te, ini, nom, ca in TEC:
    t += f'''    set Tec_Puente[{x}] = '{pu}'
    set Tec_Real[{x}] = 0
    set Tec_Max[{x}] = 6
    set Tec_T6[{x}] = {t6:.1f}
    set Tec_Base[{x}] = {t6:.1f}
    set Tec_Tecla[{x}] = "{te}"
    set Tec_Ini[{x}] = {ini}
    set Cua_Nom[{x}] = "{nom}"
    set Cua_Des[{x}] = "Técnica."
    set Cua_Tex[{x}] = '{ca}'
'''
cambia("    set Cua_Tex[110] = 'DL0K'\n", "    set Cua_Tex[110] = 'DL0K'\n" + t)
cambia_en('Tec_FacAb', '''        if x == 78 then
            set x = 105
        endif
''', '''        if x == 78 then
            set x = 89
        endif
        // v27x: Fénix (89-92).
        if x == 93 then
            set x = 105
        endif
''')
cambia_en('Tec_FacAb', '''            if x == 65 or x == 71 or x == 72 or x == 105 then''',
          '''            if x == 65 or x == 71 or x == 72 or x == 105 or ( x >= 89 and x <= 92 ) then''')

# --- selección: icono de la celda, retrato, iconos y textos de las técnicas ---
cambia('''    set Hero_Icon[2] = 'DT4I'
''', '''    set Hero_Icon[2] = 'DT4I'
    // v27x: la celda 3 es el Fénix.
    set Hero_Icon[3] = 'DT4F'
''')
cambia('''    call Ret_Crear(2, 'dpi2')
''', '''    call Ret_Crear(2, 'dpi2')
    // v27x: Fénix.
    call Ret_Crear(3, 'dpf3')
''')
ico = '    // v27x: Fénix.\n'
for x, xx, ca in [(89, 1403.0, 'DL0L'), (90, 1445.0, 'DL0M'), (91, 1487.0, 'DL0N'), (92, 1529.0, 'DL0O')]:
    ico += f'''    set Hab_Ico[{x}] = Title_Pic('uidb', {xx}, 528, 38, 38, 402, '{ca}')
    call SetUnitScale(Hab_Ico[{x}], 0, 0, 0)
'''
cambia_en('Hab_Build', '''    call SetUnitScale(Hab_Ico[110], 0, 0, 0)
''', '''    call SetUnitScale(Hab_Ico[110], 0, 0, 0)
''' + ico)
HAB = {
    89: ('Icarus Dive (|cffffcc00Q|r)', [
        'Una copia del Fénix vuela en una', 'elipse hacia el punto y vuelve: quema',
        'una vez a cada enemigo que toca y', 'lo frena 4 s.', '', '', '', '|cff808080Recarga 20 s, sin maná.|r']),
    90: ('Bola solar (|cffffcc00W|r)', [
        'Lanza una bola de fuego al punto:', 'estalla como una bomba y deja 3 s un',
        'rayo del cielo que sigue quemando', 'alrededor.', '', '', '', '|cff808080Recarga 30 s, sin maná.|r']),
    91: ('Rayo solar (|cffffcc00E|r)', [
        'Elige un enemigo: dos copias, a cada', 'lado del Fénix, le lanzan un rayo 5 s.',
        'Quema cerca del blanco y algo menos', 'a lo largo del rayo. Si muere, salta',
        'al enemigo más cercano.', '', '', '|cff808080Recarga 30 s, sin maná.|r']),
    92: ('Supernova (|cffffcc00R|r)', [
        'Dos copias hacen Icarus en espejo', 'hacia el punto, giran juntas y nace',
        'un huevo de 10 s: 4 rayos a enemigos', 'distintos, fénix que salen y vuelven',
        'y bolas solares. Al final estalla y', 'aturde 1 s.', '', '|cff808080Recarga 90 s, sin maná.|r']),
}
h = '''    // v27x: Fénix, celda 3 (Q W E R).
    set Hab_N[3] = 4
    set Hab_Orden[24] = 89
    set Hab_Orden[25] = 90
    set Hab_Orden[26] = 91
    set Hab_Orden[27] = 92
'''
for x, (nom, ls) in HAB.items():
    assert len(ls) == 8 and all(len(l.replace('|cff808080', '').replace('|r', '')) <= 40 for l in ls), x
    h += f'    set Hab_Nom[{x}] = "{nom}"\n'
    for k, l in enumerate(ls):
        h += f'    set Hab_L[{x * 8 + k}] = "{l}"\n'
al_final('Hab_Datos', h)
cambia('''    call Preload("war3mapImported\\\\NuclearExplosion.mdx")
''', '''    call Preload("war3mapImported\\\\NuclearExplosion.mdx")
    // v27x: Fénix.
    call Preload("units\\\\human\\\\phoenix\\\\PhoenixEgg.mdx")
    call Preload("war3mapImported\\\\RetratoFenix.mdx")
''')
cambia("    call RegisterSpellEffectEvent('ACb1', function Cop_Grieta)\n",
       "    call RegisterSpellEffectEvent('ACb1', function Cop_Grieta)\n"
       "    // v27x: Fénix.\n"
       "    call RegisterSpellEffectEvent('AFq1', function Fnx_Q)\n"
       "    call RegisterSpellEffectEvent('AFq2', function Fnx_W)\n"
       "    call RegisterSpellEffectEvent('AFq3', function Fnx_EIni)\n"
       "    call RegisterSpellEffectEvent('AFq4', function Fnx_R)\n")

# --- código del Fénix (antes de Prc_Golpe: usa Cop_*, Tec_FacAb e Ivn_Pieza) ---
antes_funcion('Prc_Golpe', r'''// v27x: Fénix. Blanco válido del jugador p.
function Fnx_Valido takes integer p, unit u returns boolean
    return u != null and GetUnitTypeId(u) != 0 and UnitAlive(u) and s__GroundCollision_isTarget(u, Cop_Fuente(p), Player(p))
endfunction
// Enemigo válido más cercano a (x, y) dentro de r que no esté en Fnx_GX.
function Fnx_Cerca takes integer p, real x, real y, real r returns unit
    local unit u
    local unit mejor = null
    local real bd = r * r
    local real d
    if Cop_Enum == null then
        set Cop_Enum = CreateGroup()
    endif
    call GroupEnumUnitsInRange(Cop_Enum, x, y, r, null)
    loop
        set u = FirstOfGroup(Cop_Enum)
        exitwhen u == null
        call GroupRemoveUnit(Cop_Enum, u)
        if Fnx_Valido(p, u) and not IsUnitInGroup(u, Fnx_GX) then
            set d = (GetUnitX(u) - x) * (GetUnitX(u) - x) + (GetUnitY(u) - y) * (GetUnitY(u) - y)
            if d <= bd then
                set bd = d
                set mejor = u
            endif
        endif
    endloop
    set u = mejor
    set mejor = null
    return u
endfunction
// Enemigo válido al azar dentro de r de (x, y).
function Fnx_Azar takes integer p, real x, real y, real r returns unit
    local unit u
    local unit elegido = null
    local integer n = 0
    if Cop_Enum == null then
        set Cop_Enum = CreateGroup()
    endif
    call GroupEnumUnitsInRange(Cop_Enum, x, y, r, null)
    loop
        set u = FirstOfGroup(Cop_Enum)
        exitwhen u == null
        call GroupRemoveUnit(Cop_Enum, u)
        if Fnx_Valido(p, u) then
            set n = n + 1
            if GetRandomInt(1, n) == 1 then
                set elegido = u
            endif
        endif
    endloop
    set u = elegido
    set elegido = null
    return u
endfunction
// Rayo de fuego (Finger of Death teñido de naranja).
function Fnx_Rayo takes real x1, real y1, real z1, real x2, real y2, real z2 returns lightning
    local lightning l = AddLightningEx("AFOD", true, x1, y1, z1, x2, y2, z2)
    call SetLightningColor(l, 1., 0.6, 0.2, 1.)
    return l
endfunction
function Fnx_ZU takes unit u returns real
    return Cop_Z(GetUnitX(u), GetUnitY(u)) + GetUnitFlyHeight(u) + 60.
endfunction
// Pieza de efecto ya creada que se quita a los k décimos (lista de Ivan).
function Fnx_Soltar takes unit u, integer k returns nothing
    if Ivn_N >= 32 then
        call RemoveUnit(u)
        return
    endif
    set Ivn_U[Ivn_N] = u
    set Ivn_K[Ivn_N] = k
    set Ivn_N = Ivn_N + 1
    if Ivn_Reloj == null then
        set Ivn_Reloj = CreateTimer()
    endif
    if Ivn_N == 1 then
        call TimerStart(Ivn_Reloj, 0.1, true, function Ivn_Paso)
    endif
endfunction
// Copia del Fénix que puede volar.
function Fnx_Copia takes integer p, real x, real y, real ang returns unit
    local unit u = CreateUnit(Player(p), 'hCpF', x, y, ang * bj_RADTODEG)
    call SetUnitPathing(u, false)
    if UnitAddAbility(u, 'Amrf') then
        call UnitRemoveAbility(u, 'Amrf')
    endif
    return u
endfunction
// Pieza nueva de la lista (o -1 si está llena).
function Fnx_Nueva takes integer tipo, integer p returns integer
    local integer i = Fnx_Cnt
    local integer j = 0
    if i >= 64 then
        return -1
    endif
    set Fnx_Cnt = i + 1
    set Fnx_T[i] = tipo
    set Fnx_M[i] = 0
    set Fnx_P[i] = p
    set Fnx_K[i] = 0
    set Fnx_NT[i] = 0
    set Fnx_Fase[i] = 0
    set Fnx_U[i] = null
    set Fnx_U2[i] = null
    set Fnx_B[i] = null
    set Fnx_E[i] = null
    set Fnx_L[i] = null
    set Fnx_L2[i] = null
    set Fnx_G[i] = null
    set Fnx_S[i] = 1.
    set Fnx_Fac[i] = Cop_Fac
    set Fnx_AFac[i] = Cop_AFac
    loop
        exitwhen j >= 4
        set Fnx_HB[i * 4 + j] = null
        set Fnx_HL[i * 4 + j] = null
        set j = j + 1
    endloop
    return i
endfunction
// Quita la pieza i: libera lo suyo y pasa la última a su lugar.
function Fnx_Quitar takes integer i returns nothing
    local integer j = 0
    local integer n
    if Fnx_U[i] != null then
        call RemoveUnit(Fnx_U[i])
    endif
    if Fnx_U2[i] != null then
        call RemoveUnit(Fnx_U2[i])
    endif
    if Fnx_E[i] != null then
        call DestroyEffect(Fnx_E[i])
    endif
    if Fnx_L[i] != null then
        call DestroyLightning(Fnx_L[i])
    endif
    if Fnx_L2[i] != null then
        call DestroyLightning(Fnx_L2[i])
    endif
    if Fnx_G[i] != null then
        call DestroyGroup(Fnx_G[i])
    endif
    loop
        exitwhen j >= 4
        if Fnx_HL[i * 4 + j] != null then
            call DestroyLightning(Fnx_HL[i * 4 + j])
        endif
        set j = j + 1
    endloop
    set Fnx_Cnt = Fnx_Cnt - 1
    set n = Fnx_Cnt
    set Fnx_T[i] = Fnx_T[n]
    set Fnx_M[i] = Fnx_M[n]
    set Fnx_P[i] = Fnx_P[n]
    set Fnx_K[i] = Fnx_K[n]
    set Fnx_NT[i] = Fnx_NT[n]
    set Fnx_Fase[i] = Fnx_Fase[n]
    set Fnx_U[i] = Fnx_U[n]
    set Fnx_U2[i] = Fnx_U2[n]
    set Fnx_B[i] = Fnx_B[n]
    set Fnx_E[i] = Fnx_E[n]
    set Fnx_L[i] = Fnx_L[n]
    set Fnx_L2[i] = Fnx_L2[n]
    set Fnx_G[i] = Fnx_G[n]
    set Fnx_SX[i] = Fnx_SX[n]
    set Fnx_SY[i] = Fnx_SY[n]
    set Fnx_TX[i] = Fnx_TX[n]
    set Fnx_TY[i] = Fnx_TY[n]
    set Fnx_A[i] = Fnx_A[n]
    set Fnx_Lg[i] = Fnx_Lg[n]
    set Fnx_S[i] = Fnx_S[n]
    set Fnx_Fac[i] = Fnx_Fac[n]
    set Fnx_AFac[i] = Fnx_AFac[n]
    set Fnx_D[i] = Fnx_D[n]
    set Fnx_Rad[i] = Fnx_Rad[n]
    set j = 0
    loop
        exitwhen j >= 4
        set Fnx_HB[i * 4 + j] = Fnx_HB[n * 4 + j]
        set Fnx_HL[i * 4 + j] = Fnx_HL[n * 4 + j]
        set Fnx_HB[n * 4 + j] = null
        set Fnx_HL[n * 4 + j] = null
        set j = j + 1
    endloop
    set Fnx_U[n] = null
    set Fnx_U2[n] = null
    set Fnx_B[n] = null
    set Fnx_E[n] = null
    set Fnx_L[n] = null
    set Fnx_L2[n] = null
    set Fnx_G[n] = null
endfunction
// Icarus: copia en la elipse de DotA desde (sx, sy) con la punta en (sx, sy) + lg en la dirección a.
// s = 1 sale por la izquierda; -1 por la derecha (espejo). nt pasos de 0,03 s para la vuelta entera.
// m: 0 Q (vuelve y se va), 1 R (para en la punta, gira y hace el huevo), 2 fénix del huevo (vuelve al huevo).
function Fnx_Icaro takes integer p, integer m, real sx, real sy, real a, real lg, real s, integer nt, real d, real r returns nothing
    local integer i = Fnx_Nueva(1, p)
    if i < 0 then
        return
    endif
    set Fnx_M[i] = m
    set Fnx_U[i] = Fnx_Copia(p, sx, sy, a + s * bj_PI / 2.)
    call SetUnitAnimation(Fnx_U[i], "walk")
    set Fnx_SX[i] = sx
    set Fnx_SY[i] = sy
    set Fnx_TX[i] = sx + lg * Cos(a)
    set Fnx_TY[i] = sy + lg * Sin(a)
    set Fnx_A[i] = a
    set Fnx_Lg[i] = lg
    set Fnx_S[i] = s
    set Fnx_NT[i] = nt
    set Fnx_D[i] = d
    set Fnx_Rad[i] = r
    set Fnx_G[i] = CreateGroup()
endfunction
// Bola solar de (sx, sy) a (tx, ty). m: 0 la de la W (bomba y rayo del cielo), 1 la del huevo (explosión menor).
function Fnx_Bola takes integer p, integer m, real sx, real sy, real tx, real ty returns nothing
    local integer i = Fnx_Nueva(2, p)
    local real d
    if i < 0 then
        return
    endif
    set d = SquareRoot((tx - sx) * (tx - sx) + (ty - sy) * (ty - sy))
    set Fnx_M[i] = m
    set Fnx_U[i] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'dumi', sx, sy, Atan2(ty - sy, tx - sx) * bj_RADTODEG)
    call SetUnitFlyHeight(Fnx_U[i], 150., 0.)
    call SetUnitAnimationByIndex(Fnx_U[i], 90)
    set Fnx_E[i] = AddSpecialEffectTarget("Abilities\\Weapons\\PhoenixMissile\\Phoenix_Missile.mdl", Fnx_U[i], "origin")
    set Fnx_SX[i] = sx
    set Fnx_SY[i] = sy
    set Fnx_TX[i] = tx
    set Fnx_TY[i] = ty
    set Fnx_NT[i] = IMaxBJ(8, R2I(d / 45.))
endfunction
// Huevo en (x, y) (lo llama la copia de la R al terminar el giro, con Cop_Fac de la R).
function Fnx_Huevo takes integer p, real x, real y returns nothing
    local integer i = Fnx_Nueva(4, p)
    if i < 0 then
        return
    endif
    set Fnx_TX[i] = x
    set Fnx_TY[i] = y
    set Fnx_NT[i] = 333
    set Fnx_U[i] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'hFe1', x, y, 270.)
    call SetUnitAnimation(Fnx_U[i], "birth")
    call QueueUnitAnimation(Fnx_U[i], "stand")
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Other\\Incinerate\\FireLordDeathExplode.mdl", x, y))
endfunction
// Daño de un rayo de fuego: cerca del blanco (250) y, a los que no, a lo largo del rayo (90). Fnx_GT evita repetir.
function Fnx_Quema takes integer p, real ox, real oy, unit b, real dc, real dl returns nothing
    call Cop_Opc()
    call Cop_Area(p, Fnx_GT, 0., GetUnitX(b), GetUnitY(b), 250., dc)
    set Cop_oSeg = true
    set Cop_oX2 = GetUnitX(b)
    set Cop_oY2 = GetUnitY(b)
    call Cop_Area(p, Fnx_GT, 0., ox, oy, 90., dl)
    call Cop_Opc()
endfunction
// Paso de un Icarus (tipo 1).
function Fnx_PasoIcaro takes integer i returns boolean
    local unit u = Fnx_U[i]
    local integer k = Fnx_K[i] + 1
    local real s
    local real al
    local real la
    local real x
    local real y
    local real q
    local real r
    set Fnx_K[i] = k
    set Cop_Fac = Fnx_Fac[i]
    set Cop_AFac = Fnx_AFac[i]
    if Fnx_Fase[i] == 0 then
        set s = (1. - 2. * I2R(k) / I2R(Fnx_NT[i])) * bj_PI
        set al = Fnx_Lg[i] / 2. * (1. + Cos(s))
        set la = Fnx_S[i] * 250. * Sin(s)
        set x = Fnx_SX[i] + al * Cos(Fnx_A[i]) - la * Sin(Fnx_A[i])
        set y = Fnx_SY[i] + al * Sin(Fnx_A[i]) + la * Cos(Fnx_A[i])
        if Cop_Dentro(x, y) then
            call SetUnitFacing(u, Atan2(y - GetUnitY(u), x - GetUnitX(u)) * bj_RADTODEG)
            call SetUnitX(u, x)
            call SetUnitY(u, y)
        endif
        call SetUnitFlyHeight(u, 60. + 90. * RAbsBJ(Sin(s)), 0.)
        if ModuloInteger(k, 2) == 0 then
            call Cop_Opc()
            set Cop_oFre = 4.
            call Cop_Area(Fnx_P[i], Fnx_G[i], 0., GetUnitX(u), GetUnitY(u), Fnx_Rad[i], Fnx_D[i])
            call Cop_Opc()
        endif
        if ModuloInteger(k, 4) == 0 then
            call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Other\\ImmolationRed\\ImmolationRedDamage.mdl", GetUnitX(u), GetUnitY(u)))
        endif
        if Fnx_M[i] == 1 and k * 2 >= Fnx_NT[i] then
            // R: en la punta empieza a girar alrededor del punto.
            set Fnx_Fase[i] = 1
            set Fnx_K[i] = 0
        elseif k >= Fnx_NT[i] then
            call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Other\\Incinerate\\FireLordDeathExplode.mdl", GetUnitX(u), GetUnitY(u)))
            set u = null
            return true
        endif
    else
        // Giro (40 pasos): se abre hasta 220 y vuelve al centro, cada copia en el lado contrario; luego, el huevo.
        set q = I2R(k) / 40.
        set r = 220. * Sin(bj_PI * q)
        set s = Fnx_A[i] + Fnx_S[i] * bj_PI / 2. + 3. * bj_PI * q
        set x = Fnx_TX[i] + r * Cos(s)
        set y = Fnx_TY[i] + r * Sin(s)
        call SetUnitFacing(u, (s + bj_PI / 2.) * bj_RADTODEG)
        call SetUnitX(u, x)
        call SetUnitY(u, y)
        call SetUnitFlyHeight(u, 60. + 160. * Sin(bj_PI * q), 0.)
        if ModuloInteger(k, 4) == 0 then
            call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Other\\ImmolationRed\\ImmolationRedDamage.mdl", x, y))
        endif
        if k >= 40 then
            if Fnx_S[i] > 0. then
                call Fnx_Huevo(Fnx_P[i], Fnx_TX[i], Fnx_TY[i])
            endif
            set u = null
            return true
        endif
    endif
    set u = null
    return false
endfunction
// Paso de una bola solar (tipo 2): vuelo, explosión y, la de la W, rayo del cielo 3 s.
function Fnx_PasoBola takes integer i returns boolean
    local integer k = Fnx_K[i] + 1
    local real t
    local real x = Fnx_TX[i]
    local real y = Fnx_TY[i]
    local real z
    set Fnx_K[i] = k
    set Cop_Fac = Fnx_Fac[i]
    set Cop_AFac = Fnx_AFac[i]
    if Fnx_Fase[i] == 0 then
        set t = RMinBJ(1., I2R(k) / I2R(Fnx_NT[i]))
        call SetUnitX(Fnx_U[i], Fnx_SX[i] + (x - Fnx_SX[i]) * t)
        call SetUnitY(Fnx_U[i], Fnx_SY[i] + (y - Fnx_SY[i]) * t)
        call SetUnitFlyHeight(Fnx_U[i], 150. + 1000. * t * (1. - t), 0.)
        call SetUnitAnimationByIndex(Fnx_U[i], R2I(90.5 + 40. * (1. - 2. * t)))
        if t < 1. then
            return false
        endif
        call DestroyEffect(Fnx_E[i])
        set Fnx_E[i] = null
        call RemoveUnit(Fnx_U[i])
        set Fnx_U[i] = null
        call Cop_Opc()
        if Fnx_M[i] == 1 then
            call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Other\\Incinerate\\FireLordDeathExplode.mdl", x, y))
            call Cop_Area(Fnx_P[i], null, 0., x, y, 300., 900.)
            return true
        endif
        // La W: bomba nuclear y rayo del cielo.
        call Ivn_Pieza('hFn1', x, y, 1., 30)
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Orc\\WarStomp\\WarStompCaster.mdl", x, y))
        call Cop_Area(Fnx_P[i], null, 0., x, y, 400., 1400.)
        set z = Cop_Z(x, y)
        set Fnx_L[i] = Fnx_Rayo(x, y, z + 1600., x, y, z)
        set Fnx_L2[i] = Fnx_Rayo(x + 12., y, z + 1600., x + 12., y, z)
        set Fnx_Fase[i] = 1
        set Fnx_K[i] = 0
        return false
    endif
    // Rayo del cielo: 100 pasos (3 s); quema cada 8 y se apaga en los 10 últimos.
    if ModuloInteger(k, 8) == 0 then
        call Cop_Opc()
        call Cop_Area(Fnx_P[i], null, 0., x, y, 250., 60.)
    endif
    if ModuloInteger(k, 16) == 0 then
        call DestroyEffect(AddSpecialEffect("Abilities\\Weapons\\FireBallMissile\\FireBallMissile.mdl", x, y))
    endif
    if k > 90 then
        call SetLightningColor(Fnx_L[i], 1., 0.6, 0.2, I2R(100 - k) / 10.)
        call SetLightningColor(Fnx_L2[i], 1., 0.6, 0.2, I2R(100 - k) / 10.)
    endif
    return k >= 100
endfunction
// Paso del rayo solar de la E (tipo 3): 167 pasos (5 s).
function Fnx_PasoRayos takes integer i returns boolean
    local integer p = Fnx_P[i]
    local unit h = Game_Hero[p]
    local unit b = Fnx_B[i]
    local real hx
    local real hy
    local real bx
    local real by
    local real a
    local real x1
    local real y1
    local real x2
    local real y2
    local integer k = Fnx_K[i] + 1
    set Fnx_K[i] = k
    if h == null or not UnitAlive(h) or k >= Fnx_NT[i] then
        set h = null
        set b = null
        return true
    endif
    set hx = GetUnitX(h)
    set hy = GetUnitY(h)
    if not Fnx_Valido(p, b) or (GetUnitX(b) - hx) * (GetUnitX(b) - hx) + (GetUnitY(b) - hy) * (GetUnitY(b) - hy) > 1800. * 1800. then
        // El blanco murió o se alejó: el enemigo más cercano a donde estaba (600) o al Fénix (1200).
        if b != null and GetUnitTypeId(b) != 0 then
            set Fnx_TX[i] = GetUnitX(b)
            set Fnx_TY[i] = GetUnitY(b)
        endif
        call GroupClear(Fnx_GX)
        set b = Fnx_Cerca(p, Fnx_TX[i], Fnx_TY[i], 600.)
        if b == null then
            set b = Fnx_Cerca(p, hx, hy, 1200.)
        endif
        set Fnx_B[i] = b
        if b == null then
            set h = null
            return true
        endif
    endif
    set bx = GetUnitX(b)
    set by = GetUnitY(b)
    set Fnx_TX[i] = bx
    set Fnx_TY[i] = by
    set a = Atan2(by - hy, bx - hx)
    set x1 = hx + 180. * Cos(a + bj_PI / 2.)
    set y1 = hy + 180. * Sin(a + bj_PI / 2.)
    set x2 = hx + 180. * Cos(a - bj_PI / 2.)
    set y2 = hy + 180. * Sin(a - bj_PI / 2.)
    call SetUnitX(Fnx_U[i], x1)
    call SetUnitY(Fnx_U[i], y1)
    call SetUnitX(Fnx_U2[i], x2)
    call SetUnitY(Fnx_U2[i], y2)
    call SetUnitFacing(Fnx_U[i], Atan2(by - y1, bx - x1) * bj_RADTODEG)
    call SetUnitFacing(Fnx_U2[i], Atan2(by - y2, bx - x2) * bj_RADTODEG)
    call MoveLightningEx(Fnx_L[i], true, x1, y1, Cop_Z(x1, y1) + 190., bx, by, Fnx_ZU(b))
    call MoveLightningEx(Fnx_L2[i], true, x2, y2, Cop_Z(x2, y2) + 190., bx, by, Fnx_ZU(b))
    if ModuloInteger(k, 40) == 1 then
        call SetUnitAnimation(Fnx_U[i], "spell")
        call SetUnitAnimation(Fnx_U2[i], "spell")
    endif
    if ModuloInteger(k, 8) == 0 then
        set Cop_Fac = Fnx_Fac[i]
        set Cop_AFac = Fnx_AFac[i]
        call Fnx_Quema(p, x1, y1, b, 100., 35.)
        call Fnx_Quema(p, x2, y2, b, 0., 35.)
        call GroupClear(Fnx_GT)
    endif
    if ModuloInteger(k, 16) == 0 then
        call DestroyEffect(AddSpecialEffect("Abilities\\Weapons\\FireBallMissile\\FireBallMissile.mdl", bx, by))
    endif
    set h = null
    set b = null
    return false
endfunction
// Paso del huevo de la R (tipo 4): 333 pasos (10 s).
function Fnx_PasoHuevo takes integer i returns boolean
    local integer p = Fnx_P[i]
    local integer k = Fnx_K[i] + 1
    local integer j
    local real x = Fnx_TX[i]
    local real y = Fnx_TY[i]
    local real z = Cop_Z(x, y) + 230.
    local real d
    local unit b
    set Fnx_K[i] = k
    set Cop_Fac = Fnx_Fac[i]
    set Cop_AFac = Fnx_AFac[i]
    if k >= Fnx_NT[i] then
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Other\\Doom\\DoomDeath.mdl", x, y))
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Other\\Incinerate\\FireLordDeathExplode.mdl", x, y))
        call Cop_Opc()
        set Cop_oAtu = 1.
        call Cop_Area(p, null, 0., x, y, 500., 1500.)
        call Cop_Opc()
        call SetUnitAnimation(Fnx_U[i], "death")
        call Fnx_Soltar(Fnx_U[i], 15)
        set Fnx_U[i] = null
        return true
    endif
    // Cada 8 pasos: los 4 rayos a enemigos distintos (900) y su quemadura.
    if ModuloInteger(k, 8) == 0 then
        call GroupClear(Fnx_GX)
        set j = 0
        loop
            exitwhen j >= 4
            set b = Fnx_HB[i * 4 + j]
            if Fnx_Valido(p, b) and (GetUnitX(b) - x) * (GetUnitX(b) - x) + (GetUnitY(b) - y) * (GetUnitY(b) - y) <= 1000. * 1000. then
                call GroupAddUnit(Fnx_GX, b)
            else
                set Fnx_HB[i * 4 + j] = null
            endif
            set j = j + 1
        endloop
        set j = 0
        loop
            exitwhen j >= 4
            if Fnx_HB[i * 4 + j] == null then
                set b = Fnx_Cerca(p, x, y, 900.)
                set Fnx_HB[i * 4 + j] = b
                if b != null then
                    call GroupAddUnit(Fnx_GX, b)
                endif
            endif
            set b = Fnx_HB[i * 4 + j]
            if b == null then
                if Fnx_HL[i * 4 + j] != null then
                    call DestroyLightning(Fnx_HL[i * 4 + j])
                    set Fnx_HL[i * 4 + j] = null
                endif
            else
                if Fnx_HL[i * 4 + j] == null then
                    set Fnx_HL[i * 4 + j] = Fnx_Rayo(x, y, z, GetUnitX(b), GetUnitY(b), Fnx_ZU(b))
                endif
                call Fnx_Quema(p, x, y, b, 130., 45.)
            endif
            set j = j + 1
        endloop
        call GroupClear(Fnx_GT)
    endif
    set j = 0
    loop
        exitwhen j >= 4
        set b = Fnx_HB[i * 4 + j]
        if Fnx_HL[i * 4 + j] != null and b != null and GetUnitTypeId(b) != 0 then
            call MoveLightningEx(Fnx_HL[i * 4 + j], true, x, y, z, GetUnitX(b), GetUnitY(b), Fnx_ZU(b))
        endif
        set j = j + 1
    endloop
    // Cada 40 pasos sale un fénix (Icarus que vuelve al huevo) o una bola solar, por turnos.
    if k >= 30 and ModuloInteger(k - 30, 40) == 0 then
        set b = Fnx_Azar(p, x, y, 900.)
        if b != null then
            if ModuloInteger((k - 30) / 40, 2) == 0 then
                set d = RMaxBJ(300., RMinBJ(1200., SquareRoot((GetUnitX(b) - x) * (GetUnitX(b) - x) + (GetUnitY(b) - y) * (GetUnitY(b) - y)) + 100.))
                call Fnx_Icaro(p, 2, x, y, Atan2(GetUnitY(b) - y, GetUnitX(b) - x), d, 2. * I2R(GetRandomInt(0, 1)) - 1., 50, 1200., 200.)
            else
                call Fnx_Bola(p, 1, x, y, GetUnitX(b), GetUnitY(b))
            endif
        endif
    endif
    set b = null
    return false
endfunction
function Fnx_Tick takes nothing returns nothing
    local integer i = Fnx_Cnt - 1
    local integer t
    local boolean fin
    loop
        exitwhen i < 0
        set t = Fnx_T[i]
        if t == 1 then
            set fin = Fnx_PasoIcaro(i)
        elseif t == 2 then
            set fin = Fnx_PasoBola(i)
        elseif t == 3 then
            set fin = Fnx_PasoRayos(i)
        else
            set fin = Fnx_PasoHuevo(i)
        endif
        if fin then
            call Fnx_Quitar(i)
        endif
        set i = i - 1
    endloop
    set Cop_Fac = 1.
    set Cop_AFac = 1.
    call Cop_Arrancar()
    if Fnx_Cnt <= 0 then
        set Fnx_Cnt = 0
        call PauseTimer(Fnx_Reloj)
    endif
endfunction
function Fnx_Arrancar takes nothing returns nothing
    if Fnx_Reloj == null then
        set Fnx_Reloj = CreateTimer()
    endif
    if Fnx_GT == null then
        set Fnx_GT = CreateGroup()
        set Fnx_GX = CreateGroup()
    endif
    if Fnx_Cnt > 0 then
        call TimerStart(Fnx_Reloj, 0.03, true, function Fnx_Tick)
    endif
    set Cop_Fac = 1.
    set Cop_AFac = 1.
endfunction
// Q Icarus Dive: una copia hace la elipse hacia el punto (1400 × 500, 2 s).
function Fnx_Q takes nothing returns nothing
    local integer p = Cop_Inicio()
    if p < 0 then
        return
    endif
    call Fnx_Icaro(p, 0, Cop_HX, Cop_HY, Cop_LA, 1400., 1., 67, 2900., 225.)
    call Fnx_Arrancar()
endfunction
// W Bola solar: al punto (150-1200).
function Fnx_W takes nothing returns nothing
    local integer p = Cop_Inicio()
    if p < 0 then
        return
    endif
    call Cop_Punto(150., 1200.)
    call Fnx_Bola(p, 0, Cop_HX, Cop_HY, Cop_PX, Cop_PY)
    call Fnx_Arrancar()
endfunction
// E Rayo solar: blanco elegido (o el enemigo más cercano a 300 del punto).
function Fnx_EIni takes nothing returns nothing
    local integer p = Cop_Inicio()
    local unit b
    local integer i
    if p < 0 then
        return
    endif
    if Fnx_GT == null then
        set Fnx_GT = CreateGroup()
        set Fnx_GX = CreateGroup()
    endif
    set b = GetSpellTargetUnit()
    if b != null then
        set Cop_PX = GetUnitX(b)
        set Cop_PY = GetUnitY(b)
    endif
    if not Fnx_Valido(p, b) then
        call GroupClear(Fnx_GX)
        set b = Fnx_Cerca(p, Cop_PX, Cop_PY, 300.)
    endif
    set i = -1
    if b != null then
        set i = Fnx_Nueva(3, p)
    endif
    if i >= 0 then
        set Fnx_B[i] = b
        set Fnx_TX[i] = GetUnitX(b)
        set Fnx_TY[i] = GetUnitY(b)
        set Fnx_NT[i] = 167
        set Fnx_U[i] = Fnx_Copia(p, Cop_HX, Cop_HY, Cop_LA)
        set Fnx_U2[i] = Fnx_Copia(p, Cop_HX, Cop_HY, Cop_LA)
        call SetUnitFlyHeight(Fnx_U[i], 80., 0.)
        call SetUnitFlyHeight(Fnx_U2[i], 80., 0.)
        set Fnx_L[i] = Fnx_Rayo(Cop_HX, Cop_HY, Cop_Z(Cop_HX, Cop_HY) + 190., Fnx_TX[i], Fnx_TY[i], Fnx_ZU(b))
        set Fnx_L2[i] = Fnx_Rayo(Cop_HX, Cop_HY, Cop_Z(Cop_HX, Cop_HY) + 190., Fnx_TX[i], Fnx_TY[i], Fnx_ZU(b))
    endif
    set b = null
    call Fnx_Arrancar()
endfunction
// R Supernova: dos copias en espejo hacen Icarus con la punta en el punto (300-1500), giran y hacen el huevo.
function Fnx_R takes nothing returns nothing
    local integer p = Cop_Inicio()
    local real x
    local real y
    local real d
    if p < 0 then
        return
    endif
    call Cop_Punto(300., 1500.)
    set x = Cop_HX + 150. * Cos(Cop_LA + bj_PI / 2.)
    set y = Cop_HY + 150. * Sin(Cop_LA + bj_PI / 2.)
    set d = SquareRoot((Cop_PX - x) * (Cop_PX - x) + (Cop_PY - y) * (Cop_PY - y))
    call Fnx_Icaro(p, 1, x, y, Atan2(Cop_PY - y, Cop_PX - x), d, 1., 67, 1000., 200.)
    set x = Cop_HX + 150. * Cos(Cop_LA - bj_PI / 2.)
    set y = Cop_HY + 150. * Sin(Cop_LA - bj_PI / 2.)
    set d = SquareRoot((Cop_PX - x) * (Cop_PX - x) + (Cop_PY - y) * (Cop_PY - y))
    call Fnx_Icaro(p, 1, x, y, Atan2(Cop_PY - y, Cop_PX - x), d, -1., 67, 1000., 200.)
    call Fnx_Arrancar()
endfunction''')

Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v27x: Fénix (celda 3, técnicas 89-92)')
