#!/usr/bin/env python3
"""v27y (30/11/2026), sobre v27x. Fénix: la W como Fire Spirits de DotA y recargas como los demás personajes.

Leon: "La W sera como en el dota que solo cambiamos al momento de explotar el proyectil al punto con adicionales, genera
4 proyectiles que se pueden lanzar orbitando al hero, adicional los CD sera como el resto de personajes, bajos CD".
- W (AFq2, sin blanco, 14,62 s): 4 espíritus de fuego giran alrededor del Fénix 20 s. Mientras queden, el botón W es
  AFq5 (al punto, 0,3 s) y lanza el espíritu que mire más hacia el punto; al llegar estalla como la antigua bola solar
  (bomba más pequeña, frena 3 s) y deja el rayo del cielo 3 s. AFq2 se oculta con SetPlayerAbilityAvailable (su
  recarga sigue) y vuelve al agotarse los espíritus.
- Recargas (objetos): Q 9,75, W 14,62, E 14,62, R 27, como Tauren, Cairne e Ivan. Aquí sólo los textos.
Uso: v27y.py ENTRADA_V27X.j SALIDA.j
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

assert 'Fnx_Esp' not in src and 'Fnx_Bola' in src

cambia('\ninteger Fnx_Cnt = 0\n', '\ninteger Fnx_Cnt = 0\n// v27y: espíritus de fuego (W) en órbita por jugador.\ninteger array Fnx_Esp\n')
cambia_en('Don_Botones', '''        call UnitAddAbility(Game_Ctrl[p], 'AFq2')
''', '''        call UnitAddAbility(Game_Ctrl[p], 'AFq2')
        // v27y: lanzar espíritu (mismo hueco y tecla que la W); sólo se ve con espíritus en órbita.
        call UnitAddAbility(Game_Ctrl[p], 'AFq5')
        call SetPlayerAbilityAvailable(Player(p), 'AFq2', Fnx_Esp[p] == 0)
        call SetPlayerAbilityAvailable(Player(p), 'AFq5', Fnx_Esp[p] > 0)
''')
cambia_en('Tec_Aplicar', '''        call SetPlayerAbilityAvailable(Player(p), Tec_Puente[x], v)
''', '''        call SetPlayerAbilityAvailable(Player(p), Tec_Puente[x], v)
        // v27y: la W del Fénix es invocar (AFq2) o lanzar (AFq5) según queden espíritus.
        if x == 90 then
            call SetPlayerAbilityAvailable(Player(p), 'AFq2', v and Fnx_Esp[p] == 0)
            call SetPlayerAbilityAvailable(Player(p), 'AFq5', v and Fnx_Esp[p] > 0)
        endif
''')
cambia('    set Cua_Nom[90] = "Bola solar"\n', '    set Cua_Nom[90] = "Espíritus de fuego"\n')
NUEVO = {
    90: ('Espíritus de fuego (|cffffcc00W|r)', [
        'Cuatro espíritus de fuego giran 20 s', 'alrededor del Fénix. W de nuevo lanza',
        'uno al punto: estalla como una bomba,', 'frena 3 s y deja 3 s un rayo del cielo',
        'que sigue quemando alrededor.', '', '', '|cff808080Recarga 14,62 s, sin maná.|r']),
}
cambia('    set Hab_Nom[90] = "Bola solar (|cffffcc00W|r)"\n', f'    set Hab_Nom[90] = "{NUEVO[90][0]}"\n')
viejo = ["Lanza una bola de fuego al punto:", "estalla como una bomba y deja 3 s un", "rayo del cielo que sigue quemando",
         "alrededor.", "", "", "", "|cff808080Recarga 30 s, sin maná.|r"]
for k, (a, b) in enumerate(zip(viejo, NUEVO[90][1])):
    assert len(b.replace('|cff808080', '').replace('|r', '')) <= 40
    cambia(f'    set Hab_L[{720 + k}] = "{a}"\n', f'    set Hab_L[{720 + k}] = "{b}"\n')
for i, a, b in [(719, '20', '9,75'), (735, '30', '14,62'), (743, '90', '27')]:
    cambia(f'    set Hab_L[{i}] = "|cff808080Recarga {a} s, sin maná.|r"\n', f'    set Hab_L[{i}] = "|cff808080Recarga {b} s, sin maná.|r"\n')

# Estallido de cada espíritu: menos que la bola única de v27x (son 4) y frena 3 s.
cambia_en('Fnx_PasoBola', '''        call Cop_Area(Fnx_P[i], null, 0., x, y, 400., 1400.)
''', '''        // v27y: cada uno de los 4 espíritus (antes una sola bola de 1400 en 400).
        set Cop_oFre = 3.
        call Cop_Area(Fnx_P[i], null, 0., x, y, 300., 600.)
        call Cop_Opc()
''')
cambia_en('Fnx_PasoBola', '''        call Cop_Area(Fnx_P[i], null, 0., x, y, 250., 60.)
''', '''        call Cop_Area(Fnx_P[i], null, 0., x, y, 200., 30.)
''')
cambia_en('Fnx_Tick', '''        else
            set fin = Fnx_PasoHuevo(i)
''', '''        elseif t == 5 then
            set fin = Fnx_PasoEsp(i)
        else
            set fin = Fnx_PasoHuevo(i)
''')
# Paso de un espíritu en órbita (tipo 5) y botones; antes de Fnx_Tick.
antes_funcion('Fnx_Tick', r'''// v27y: botón W del Fénix según queden espíritus (con la técnica aprendida).
function Fnx_WBoton takes integer p returns nothing
    local boolean v = Tec_Niv[p * 200 + 90] > 0
    call SetPlayerAbilityAvailable(Player(p), 'AFq2', v and Fnx_Esp[p] == 0)
    call SetPlayerAbilityAvailable(Player(p), 'AFq5', v and Fnx_Esp[p] > 0)
endfunction
// v27y: espíritu de fuego (tipo 5) girando alrededor del Fénix 20 s (667 pasos); Fnx_A es su desfase.
function Fnx_PasoEsp takes integer i returns boolean
    local integer p = Fnx_P[i]
    local unit h = Game_Hero[p]
    local integer k = Fnx_K[i] + 1
    local real a
    set Fnx_K[i] = k
    if k >= Fnx_NT[i] or h == null or not UnitAlive(h) or GetUnitTypeId(h) != 'hFnx' then
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Other\\Incinerate\\FireLordDeathExplode.mdl", GetUnitX(Fnx_U[i]), GetUnitY(Fnx_U[i])))
        set Fnx_Esp[p] = IMaxBJ(0, Fnx_Esp[p] - 1)
        if Fnx_Esp[p] == 0 then
            call Fnx_WBoton(p)
        endif
        set h = null
        return true
    endif
    set a = Fnx_A[i] + 0.12 * I2R(k)
    call SetUnitX(Fnx_U[i], GetUnitX(h) + 160. * Cos(a))
    call SetUnitY(Fnx_U[i], GetUnitY(h) + 160. * Sin(a))
    call SetUnitFacing(Fnx_U[i], (a + bj_PI / 2.) * bj_RADTODEG)
    set h = null
    return false
endfunction''')
cambia_en('Fnx_W', '''    call Cop_Punto(150., 1200.)
    call Fnx_Bola(p, 0, Cop_HX, Cop_HY, Cop_PX, Cop_PY)
    call Fnx_Arrancar()
''', r'''    // v27y: invoca 4 espíritus que giran alrededor (los de antes, si quedaran, se apagan).
    set j = 0
    loop
        exitwhen j >= 4
        set i = Fnx_Nueva(5, p)
        exitwhen i < 0
        set Fnx_A[i] = I2R(j) * bj_PI / 2.
        set Fnx_NT[i] = 667
        set Fnx_U[i] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'dumi', Cop_HX + 160. * Cos(Fnx_A[i]), Cop_HY + 160. * Sin(Fnx_A[i]), 0.)
        call SetUnitFlyHeight(Fnx_U[i], 150., 0.)
        call SetUnitAnimationByIndex(Fnx_U[i], 90)
        set Fnx_E[i] = AddSpecialEffectTarget("Abilities\\Weapons\\PhoenixMissile\\Phoenix_Missile.mdl", Fnx_U[i], "origin")
        set Fnx_Esp[p] = Fnx_Esp[p] + 1
        set j = j + 1
    endloop
    call Fnx_WBoton(p)
    call Fnx_Arrancar()
''')
cambia_en('Fnx_W', '''    local integer p = Cop_Inicio()
''', '''    local integer p = Cop_Inicio()
    local integer i
    local integer j
''')
cambia("    call RegisterSpellEffectEvent('AFq2', function Fnx_W)\n",
       "    call RegisterSpellEffectEvent('AFq2', function Fnx_W)\n"
       "    // v27y: lanzar un espíritu.\n"
       "    call RegisterSpellEffectEvent('AFq5', function Fnx_WLanzar)\n")
antes_funcion('Fnx_EIni', r'''// v27y: lanza al punto (150-1400) el espíritu del jugador que mire más hacia él; el daño es el de la W (tier).
function Fnx_WLanzar takes nothing returns nothing
    local integer p = Cop_Inicio()
    local integer i
    local integer mejor = -1
    local real c
    local real bc = -2.
    local real x
    local real y
    local real d
    if p < 0 then
        return
    endif
    set Cop_Fac = Tec_FacAb(p, 'AFq2')
    call Cop_Punto(150., 1400.)
    set i = Fnx_Cnt - 1
    loop
        exitwhen i < 0
        if Fnx_T[i] == 5 and Fnx_P[i] == p then
            set c = Cos(Atan2(GetUnitY(Fnx_U[i]) - Cop_HY, GetUnitX(Fnx_U[i]) - Cop_HX) - Cop_LA)
            if c > bc then
                set bc = c
                set mejor = i
            endif
        endif
        set i = i - 1
    endloop
    if mejor >= 0 then
        set i = mejor
        set x = GetUnitX(Fnx_U[i])
        set y = GetUnitY(Fnx_U[i])
        set d = SquareRoot((Cop_PX - x) * (Cop_PX - x) + (Cop_PY - y) * (Cop_PY - y))
        // Pasa a ser una bola solar (tipo 2) desde donde está, con el factor de ahora.
        set Fnx_T[i] = 2
        set Fnx_M[i] = 0
        set Fnx_K[i] = 0
        set Fnx_Fase[i] = 0
        set Fnx_SX[i] = x
        set Fnx_SY[i] = y
        set Fnx_TX[i] = Cop_PX
        set Fnx_TY[i] = Cop_PY
        set Fnx_NT[i] = IMaxBJ(8, R2I(d / 45.))
        set Fnx_Fac[i] = Cop_Fac
        set Fnx_AFac[i] = Cop_AFac
        call SetUnitFacing(Fnx_U[i], Atan2(Cop_PY - y, Cop_PX - x) * bj_RADTODEG)
        set Fnx_Esp[p] = IMaxBJ(0, Fnx_Esp[p] - 1)
    endif
    call Fnx_WBoton(p)
    call Fnx_Arrancar()
endfunction''')

Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v27y: W con 4 espíritus de fuego, recargas como los demás')
