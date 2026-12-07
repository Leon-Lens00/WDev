#!/usr/bin/env python3
"""v29f (01/12/2026), sobre v29e: Yetix rehecho a petición de Leon.

- Q Escarcha: 3 bolas en cono (±10°); cada una, al caer, levanta un cubo de hielo (pieza hYk4, bloque del aliento de
  escarcha del juego) que crece hasta su área, sube un poco tomando impulso y cae con fuerza: daño y aturdimiento.
- W Rayo glacial: detrás del rayo crece un muro de picos sobre camino de hielo; al final, abanico de 5 fragmentos.
- E Yetix volador: una copia de Yetix vuela al punto girando (su Stand 3, índice 2, con los sonidos del pingüino) con
  un cubo de hielo creciendo dentro hasta su área. Cada baja del jugador manda desde el cadáver un misil de hielo por
  tierra (golpea lo que cruza) a la instancia más cercana; debajo sube y la alimenta (+50 de área). Al acabar la carga
  cae sobre el enemigo más cercano o, si no hay, sube y cae con fuerza. Al impactar suena YetixGemi.
- R Era de hielo: pingüino girando en el centro, la lluvia de antes alternada con la ventisca del juego, pingüinos que
  se deslizan (Walk Swim) del borde al centro congelando lo que cruzan, 3 instancias de la E en zonas al azar y al
  final 3 anillos de picos hacia fuera con temblor de cámara (sólo visual) para quien esté cerca.
- Señuelo (pasiva 62): el pingüino sale deslizándose hacia el blanco, provoca donde se para y estalla.
- Camino de hielo: IcePath de DotA 6.83d (efecto de la W de Jakiro, war3mapImported\\YtxSenda.mdx).
Tipos de Ink de Yetix: 30 bola, 31 rayo, 32 Yetix volador, 33 Era de hielo, 34 golpe de la lluvia, 35 cubo de la Q,
36 misil de una baja, 37 pingüino que se desliza, 38 Señuelo.
Uso: v29f.py ENTRADA_V29E.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')
assert 'v29e' in src and 'v29f' not in src and 'Ytx_Volador' not in src


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:200])
    src = src.replace(viejo, nuevo)


def funcion(nombre):
    m = re.search(r'^( *)function ' + re.escape(nombre) + r' takes[^\n]*\n', src, re.M)
    assert m, nombre
    fin = src.index('\n' + m.group(1) + 'endfunction\n', m.end()) + len(m.group(1)) + len('endfunction\n') + 1
    return m.start(), fin


def tramo(desde, hasta, nuevo):
    """Cambia desde el texto `desde` hasta el final de la función `hasta`."""
    global src
    a = src.index(U(desde))
    assert src.count(U(desde)) == 1
    _, b = funcion(hasta)
    assert a < b
    src = src[:a] + U(nuevo) + src[b:]


def cambia_en(nombre, viejo, nuevo, veces=1):
    global src
    a, b = funcion(nombre)
    f = src[a:b]
    viejo, nuevo = U(viejo), U(nuevo)
    assert f.count(viejo) == veces, (nombre, f.count(viejo), viejo[:120])
    src = src[:a] + f.replace(viejo, nuevo) + src[b:]


# ---------------------------------------------------------------- globales
cambia('\nendglobals\n', '''
    // v29f: aturdimiento opcional de Lyx_Golpe (segundos; 0 = sin aturdir).
    real Lyx_Atu = 0.
endglobals
''')

# ---------------------------------------------------------------- Lyx_Golpe: aturdir
cambia_en('Lyx_Golpe', '''        if s > 0. then
            call Ytx_Congelar(u, s)
        endif
''', '''        if s > 0. then
            call Ytx_Congelar(u, s)
        endif
        // v29f: aturdir (la mitad en los jefes).
        if Lyx_Atu > 0. and GetWidgetLife(u) > 0.405 then
            if u == DevJefe or u == DevJefeB then
                call Cop_Aturdir(u, Lyx_Atu * 0.5)
            else
                call Cop_Aturdir(u, Lyx_Atu)
            endif
            call Cop_Arrancar()
        endif
''')
cambia_en('Lyx_Golpe', '''    set Lyx_PzN = 0
    return n''', '''    set Lyx_PzN = 0
    set Lyx_Atu = 0.
    return n''')

# ---------------------------------------------------------------- piezas de Yetix (sustituye las de v29e)
tramo('// ------------------------------------------------------------------------ Yetix\nfunction Ytx_Nova', 'Ytx_Paso', r'''// ------------------------------------------------------------------------ Yetix (v29f)
function Ytx_Nova takes integer p, real x, real y, real s returns nothing
    call Fnx_Efe("Abilities\\Spells\\Undead\\FrostNova\\FrostNovaTarget.mdl", x, y, 0., s, 20)
    call Son_3D("Abilities\\Spells\\Undead\\FrostNova\\FrostNovaTarget1.wav", x, y, 110, "SpellsEAX", Player(p))
endfunction

// v29f: camino de hielo (IcePath de DotA 6.83d, la W de Jakiro) en (x, y), guardado en los huecos SE de la pieza i:
// se quita con ella (Death del efecto).
function Ytx_Senda takes integer i, real x, real y returns nothing
    local integer j = 0
    if not Cop_Dentro(x, y) then
        return
    endif
    loop
        exitwhen j >= 16
        if Ink_SE[i * 16 + j] == null then
            set Ink_SE[i * 16 + j] = AddSpecialEffect("war3mapImported\\YtxSenda.mdx", x, y)
            return
        endif
        set j = j + 1
    endloop
endfunction

// Escala del cubo de hielo (hYk4: el bloque del aliento de escarcha mide ~270 de ancho a escala 1) para el radio r.
function Ytx_CuboEsc takes real r returns real
    return RMaxBJ(0.15, r / 135.)
endfunction

// Anillo de n picos de hielo (hYk3) a r de (x, y), escala s.
function Ytx_Picos takes real x, real y, real r, integer n, real s returns nothing
    local integer k = 0
    local real a
    loop
        exitwhen k >= n
        set a = (I2R(k) + 0.5) * 2. * bj_PI / I2R(n)
        if Cop_Dentro(x + r * Cos(a), y + r * Sin(a)) then
            call Ink_Pieza('hYk3', x + r * Cos(a), y + r * Sin(a), 0., a * bj_RADTODEG, s, 1., 255, 255, 255, 12)
            call SetUnitAnimationByIndex(Ink_Ult, 0)
        endif
        set k = k + 1
    endloop
endfunction

// Golpe seco en el suelo (pisotón del juego) de radio r.
function Ytx_Pisoton takes integer p, real x, real y, real r returns nothing
    call Fnx_Efe("Abilities\\Spells\\Orc\\WarStomp\\WarStompCaster.mdl", x, y, 0., r / 250., 20)
    call Son_3D("Units\\Orc\\Tauren\\Warstomp.wav", x, y, 110, "SpellsEAX", Player(p))
endfunction

// Escarcha: bola en arco (cumbre 450) de (X2, Y2) a (X, Y) en D pasos; al caer levanta el cubo de hielo (tipo 35).
function Ytx_PasoBola takes integer i returns boolean
    local real q = I2R(Ink_K[i]) / Ink_D[i]
    local integer j
    if q < 1. then
        call SetUnitX(Ink_U[i], Ink_X2[i] + (Ink_X[i] - Ink_X2[i]) * q)
        call SetUnitY(Ink_U[i], Ink_Y2[i] + (Ink_Y[i] - Ink_Y2[i]) * q)
        call SetUnitFlyHeight(Ink_U[i], 70. * (1. - q) + 30. * q + 1800. * q * (1. - q), 0.)
        return false
    endif
    set Cop_Fac = Ink_Fac[i]
    set Cop_AFac = Ink_AFac[i]
    set j = Ink_Nueva(35, Ink_P[i], Ink_X[i], Ink_Y[i])
    set Cop_Fac = 1.
    set Cop_AFac = 1.
    if j >= 0 then
        set Ink_S[j] = 250.
        set Ink_U[j] = Ink_Pieza('hYk4', Ink_X[i], Ink_Y[i], 0., GetRandomReal(0., 360.), 0.15, 1., 200, 230, 255, 0)
        call SetUnitAnimationByIndex(Ink_U[j], 0)
    endif
    call Son_3D("Abilities\\Spells\\Other\\FrostBolt\\FrostBoltHit1.wav", Ink_X[i], Ink_Y[i], 100, "SpellsEAX", Player(Ink_P[i]))
    return true
endfunction

// Cubo de la Escarcha: crece hasta su área (S) en 0,39 s, sube a 180 tomando impulso (0,3 s) y cae con fuerza
// (0,12 s): 350 a S y aturde 1,2 s. Se rompe (Death) y deja camino de hielo.
function Ytx_PasoCubo takes integer i returns boolean
    local integer k = Ink_K[i]
    local real r = Ink_S[i] * Ink_AFac[i]
    local real s = Ytx_CuboEsc(r)
    local integer j = 0
    if k <= 13 then
        set s = s * I2R(k) / 13.
        call SetUnitScale(Ink_U[i], s, s, s)
        if k == 13 then
            call SetUnitAnimationByIndex(Ink_U[i], 1)
        endif
        return false
    elseif k <= 23 then
        call SetUnitFlyHeight(Ink_U[i], 180. * SquareRoot(I2R(k - 13) / 10.), 0.)
        return false
    elseif k < 27 then
        call SetUnitFlyHeight(Ink_U[i], 180. * (1. - I2R(k - 23) / 4.), 0.)
        return false
    elseif k == 27 then
        call SetUnitFlyHeight(Ink_U[i], 0., 0.)
        call SetUnitAnimationByIndex(Ink_U[i], 2)
        call Ytx_Nova(Ink_P[i], Ink_X[i], Ink_Y[i], r / 285.)
        call Ytx_Pisoton(Ink_P[i], Ink_X[i], Ink_Y[i], r)
        call Ytx_Senda(i, Ink_X[i], Ink_Y[i])
        loop
            exitwhen j >= 4
            call Ytx_Senda(i, Ink_X[i] + 0.55 * r * Cos(j * bj_PI / 2.), Ink_Y[i] + 0.55 * r * Sin(j * bj_PI / 2.))
            set j = j + 1
        endloop
        call Ytx_Picos(Ink_X[i], Ink_Y[i], 0.8 * r, 6, 1.)
        set Lyx_Atu = 1.2
        call Lyx_Golpe(Ink_P[i], Ink_Fac[i], Ink_AFac[i], Ink_X[i], Ink_Y[i], Ink_S[i], 350., 0., null)
        return false
    endif
    return k >= 100
endfunction

// Rayo glacial: recorre 1000 en 0,45 s; 500 una vez a cada enemigo a 120, congela 2 s y le clava un fragmento. Detrás
// crece un muro de picos sobre camino de hielo; al final estalla en abanico de 5 fragmentos (300 a 150, congela 1 s).
function Ytx_PasoRayo takes integer i returns boolean
    local integer k = Ink_K[i]
    local real d = 1000. * Ink_AFac[i] * RMinBJ(1., I2R(k) / 15.)
    local real x = Ink_X2[i] + d * Cos(Ink_A[i])
    local real y = Ink_Y2[i] + d * Sin(Ink_A[i])
    local integer j = -2
    local real a
    local real fx
    local real fy
    if k > 15 then
        return k >= 75
    endif
    call SetUnitX(Ink_U[i], x)
    call SetUnitY(Ink_U[i], y)
    set Lyx_PzId = 'hYk3'
    set Lyx_PzN = 99
    set Lyx_PzS = 1.
    set Lyx_PzK = 12
    if Lyx_Golpe(Ink_P[i], Ink_Fac[i], Ink_AFac[i], x, y, 120., 500., 2., Ink_G[i]) > 0 then
        call Son_3D("Abilities\\Spells\\Other\\FrostBolt\\FrostBoltHit1.wav", x, y, 90, "SpellsEAX", Player(Ink_P[i]))
    endif
    if ModuloInteger(k, 2) == 0 then
        if Cop_Dentro(x, y) then
            call Ink_Pieza('hYk3', x, y, 0., Ink_A[i] * bj_RADTODEG + GetRandomReal(-30., 30.), 1.3, 1., 255, 255, 255, 25)
            call SetUnitAnimationByIndex(Ink_Ult, 0)
        endif
        call Ytx_Senda(i, x, y)
    endif
    if k == 15 then
        if Ink_E[i] != null then
            call DestroyEffect(Ink_E[i])
            set Ink_E[i] = null
        endif
        loop
            exitwhen j > 2
            set a = Ink_A[i] + I2R(j) * 20. * bj_DEGTORAD
            set fx = x + 200. * Ink_AFac[i] * Cos(a)
            set fy = y + 200. * Ink_AFac[i] * Sin(a)
            if Cop_Dentro(fx, fy) then
                call Ink_Pieza('hYk3', fx, fy, 0., a * bj_RADTODEG, 1.2, 1., 255, 255, 255, 15)
                call SetUnitAnimationByIndex(Ink_Ult, 0)
                call Lyx_Golpe(Ink_P[i], Ink_Fac[i], Ink_AFac[i], fx, fy, 150., 300., 1., Ink_G[i])
            endif
            set j = j + 1
        endloop
        call Ytx_Nova(Ink_P[i], x, y, Ink_AFac[i])
    endif
    return false
endfunction

// Coloca la copia voladora (U) a la altura h y su cubo (SU[i*16]) a escala cs, centrado en el pingüino.
function Ytx_VolPon takes integer i, real x, real y, real h, real cs returns nothing
    local unit c = Ink_SU[i * 16]
    if Cop_Dentro(x, y) then
        call SetUnitX(Ink_U[i], x)
        call SetUnitY(Ink_U[i], y)
        if c != null then
            call SetUnitX(c, x)
            call SetUnitY(c, y)
        endif
    endif
    call SetUnitFlyHeight(Ink_U[i], h, 0.)
    if c != null then
        call SetUnitScale(c, cs, cs, cs)
        call SetUnitFlyHeight(c, RMaxBJ(0., h + 100. - 94. * cs), 0.)
    endif
    set c = null
endfunction

// Impacto del Yetix volador: A a S (área con lo que le han dado las bajas), congela 2,5 s; suena YetixGemi.
function Ytx_VolImpacto takes integer i, real x, real y returns nothing
    local real r = Ink_S[i] * Ink_AFac[i]
    local integer j = 0
    set Ink_X[i] = x
    set Ink_Y[i] = y
    call Ytx_VolPon(i, x, y, 0., Ytx_CuboEsc(r))
    call SetUnitAnimationByIndex(Ink_U[i], 5)
    call SetUnitAnimationByIndex(Ink_SU[i * 16], 2)
    call Ytx_Nova(Ink_P[i], x, y, r / 285.)
    call Ytx_Pisoton(Ink_P[i], x, y, r)
    call Ytx_Picos(x, y, 0.75 * r, 12, 1.4)
    call Ytx_Senda(i, x, y)
    loop
        exitwhen j >= 8
        call Ytx_Senda(i, x + 0.5 * r * Cos(j * bj_PI / 4.), y + 0.5 * r * Sin(j * bj_PI / 4.))
        set j = j + 1
    endloop
    call Lyx_Golpe(Ink_P[i], Ink_Fac[i], Ink_AFac[i], x, y, Ink_S[i], Ink_A[i], 2.5, null)
    call Son_3D("war3mapImported\\YtxGemi.wav", x, y, 127, "SpellsEAX", Player(Ink_P[i]))
    set Ink_Fase[i] = 4
    set Ink_D[i] = I2R(Ink_K[i] + 70)
endfunction

// Yetix volador (E, Fase 0) e instancias de la Era de hielo (Fase 1): la copia vuela de (X2, Y2) a (X, Y) subiendo a
// 350 en 0,5 s y gira (Stand 3, índice 2) con los sonidos del pingüino; el cubo crece hasta su área (S) en 1,2 s y
// después con cada baja (+50). Al acabar la carga (paso D) cae sobre el enemigo más cercano a 1500 (Fase 2, 0,36 s) o,
// si no hay, sube a 750 y cae con fuerza (Fase 3). Fase 4: tras el impacto, hasta el paso D.
function Ytx_PasoVolador takes integer i returns boolean
    local integer k = Ink_K[i]
    local integer f = Ink_Fase[i]
    local real sc = Ytx_CuboEsc(Ink_S[i] * Ink_AFac[i])
    local real q
    local real x = Ink_X[i]
    local real y = Ink_Y[i]
    local real h = 350.
    local unit u
    if f == 4 then
        return I2R(k) >= Ink_D[i]
    endif
    if f <= 1 then
        if k <= 17 then
            set q = I2R(k) / 17.
            set x = Ink_X2[i] + (Ink_X[i] - Ink_X2[i]) * q
            set y = Ink_Y2[i] + (Ink_Y[i] - Ink_Y2[i]) * q
            set h = 350. * q + 200. * q * (1. - q)
        else
            set h = 350. + 25. * Sin(I2R(k) * 0.12)
        endif
        if ModuloInteger(k, 35) == 1 then
            call SetUnitAnimationByIndex(Ink_U[i], 2)
            call Son_3D("Units\\Critters\\Penguin\\PenguinWhat" + I2S(1 + ModuloInteger(k / 35, 2)) + ".wav", x, y, 110, "SpellsEAX", Player(Ink_P[i]))
        endif
        call Ytx_VolPon(i, x, y, h, sc * RMinBJ(1., I2R(k) / 40.))
        if I2R(k) >= Ink_D[i] then
            set Ink_X2[i] = x
            set Ink_Y2[i] = y
            set Ink_D[i] = I2R(k)
            set u = Fnx_Cerca(Ink_P[i], x, y, 1500.)
            if u != null then
                set Ink_Fase[i] = 2
                set Ink_X[i] = GetUnitX(u)
                set Ink_Y[i] = GetUnitY(u)
            else
                set Ink_Fase[i] = 3
            endif
            call Son_3D("Units\\Critters\\Penguin\\PenguinWhat1.wav", x, y, 127, "SpellsEAX", Player(Ink_P[i]))
            set u = null
        endif
        return false
    endif
    set q = I2R(k) - Ink_D[i]
    if f == 2 then
        set q = RMinBJ(1., q / 12.)
        set x = Ink_X2[i] + (Ink_X[i] - Ink_X2[i]) * q
        set y = Ink_Y2[i] + (Ink_Y[i] - Ink_Y2[i]) * q
        set h = 350. * (1. - q * q)
    else
        set x = Ink_X2[i]
        set y = Ink_Y2[i]
        if q <= 12. then
            set h = 350. + 400. * SquareRoot(q / 12.)
            set q = 0.
        else
            set q = RMinBJ(1., (q - 12.) / 5.)
            set h = 750. * (1. - q * q)
        endif
    endif
    call Ytx_VolPon(i, x, y, h, sc)
    if q >= 1. then
        call Ytx_VolImpacto(i, x, y)
    endif
    return false
endfunction

// Instancia de Yetix volador de p que carga en (x, y), o -1.
function Ytx_Instancia takes integer p, real x, real y returns integer
    local integer j = 0
    loop
        exitwhen j >= Ink_N
        if Ink_T[j] == 32 and Ink_P[j] == p and Ink_Fase[j] <= 1 and RAbsBJ(Ink_X[j] - x) < 1. and RAbsBJ(Ink_Y[j] - y) < 1. then
            return j
        endif
        set j = j + 1
    endloop
    return -1
endfunction

// Una baja alimenta la instancia j: +50 de área (hasta 1500) y destello de hielo en el pingüino.
function Ytx_Alimentar takes integer j returns nothing
    set Ink_S[j] = RMinBJ(1500., Ink_S[j] + 50.)
    call Fnx_Efe("Abilities\\Spells\\Undead\\FrostNova\\FrostNovaTarget.mdl", Ink_X[j], Ink_Y[j], GetUnitFlyHeight(Ink_U[j]), 0.8, 20)
    call Son_3D("Abilities\\Spells\\Other\\FrostBolt\\FrostBoltHit1.wav", Ink_X[j], Ink_Y[j], 90, "SpellsEAX", Player(Ink_P[j]))
endfunction

// Misil de una baja: por tierra (45 por paso) hacia la instancia (X2, Y2); golpea lo que cruza (150 a 100, congela
// 0,5 s, una vez) y deja camino de hielo. Debajo de la instancia sube en 8 pasos y la alimenta. Si la instancia ya
// cayó, se deshace. Fase 2: espera a que se apague el camino.
function Ytx_PasoMisil takes integer i returns boolean
    local real dx = Ink_X2[i] - Ink_X[i]
    local real dy = Ink_Y2[i] - Ink_Y[i]
    local real d = SquareRoot(dx * dx + dy * dy)
    local integer j
    local real q
    if Ink_Fase[i] == 2 then
        return I2R(Ink_K[i]) >= Ink_D[i]
    endif
    set j = Ytx_Instancia(Ink_P[i], Ink_X2[i], Ink_Y2[i])
    if j < 0 or Ink_K[i] > 200 then
        if Ink_E[i] != null then
            call DestroyEffect(Ink_E[i])
            set Ink_E[i] = null
        endif
        call Fnx_Efe("Abilities\\Spells\\Undead\\FrostNova\\FrostNovaTarget.mdl", Ink_X[i], Ink_Y[i], 0., 0.5, 20)
        set Ink_Fase[i] = 2
        set Ink_D[i] = I2R(Ink_K[i] + 45)
        return false
    endif
    if Ink_Fase[i] == 0 then
        if d > 45. then
            set Ink_X[i] = Ink_X[i] + 45. * dx / d
            set Ink_Y[i] = Ink_Y[i] + 45. * dy / d
            call SetUnitX(Ink_U[i], Ink_X[i])
            call SetUnitY(Ink_U[i], Ink_Y[i])
            call SetUnitFacing(Ink_U[i], Atan2(dy, dx) * bj_RADTODEG)
            call Lyx_Golpe(Ink_P[i], Ink_Fac[i], Ink_AFac[i], Ink_X[i], Ink_Y[i], 100., 150., 0.5, Ink_G[i])
            if ModuloInteger(Ink_K[i], 3) == 0 then
                call Ytx_Senda(i, Ink_X[i], Ink_Y[i])
            endif
            return false
        endif
        set Ink_X[i] = Ink_X2[i]
        set Ink_Y[i] = Ink_Y2[i]
        call SetUnitX(Ink_U[i], Ink_X[i])
        call SetUnitY(Ink_U[i], Ink_Y[i])
        set Ink_Fase[i] = 1
        set Ink_D[i] = I2R(Ink_K[i])
        return false
    endif
    set q = RMinBJ(1., (I2R(Ink_K[i]) - Ink_D[i]) / 8.)
    call SetUnitFlyHeight(Ink_U[i], 30. + (GetUnitFlyHeight(Ink_U[j]) + 70.) * q, 0.)
    if q >= 1. then
        call Ytx_Alimentar(j)
        if Ink_E[i] != null then
            call DestroyEffect(Ink_E[i])
            set Ink_E[i] = null
        endif
        set Ink_Fase[i] = 2
        set Ink_D[i] = I2R(Ink_K[i] + 45)
    endif
    return false
endfunction

// v29f: cada baja de p alimenta la instancia de Yetix volador más cercana que esté cargando (llamada desde
// Oro_Muerte, como la W del Fénix, que después arranca el reloj de Ink). Con la lista casi llena, la alimenta sin misil.
function Ytx_Muerte takes integer p, unit d returns nothing
    local integer j = 0
    local integer m = -1
    local integer i
    local real bd = 999999999.
    local real dd
    local real x = GetUnitX(d)
    local real y = GetUnitY(d)
    loop
        exitwhen j >= Ink_N
        if Ink_T[j] == 32 and Ink_P[j] == p and Ink_Fase[j] <= 1 then
            set dd = (Ink_X[j] - x) * (Ink_X[j] - x) + (Ink_Y[j] - y) * (Ink_Y[j] - y)
            if dd < bd then
                set bd = dd
                set m = j
            endif
        endif
        set j = j + 1
    endloop
    if m < 0 then
        return
    endif
    if Ink_N >= 100 then
        call Ytx_Alimentar(m)
        return
    endif
    set Cop_Fac = Ink_Fac[m]
    set Cop_AFac = Ink_AFac[m]
    set i = Ink_Nueva(36, p, x, y)
    set Cop_Fac = 1.
    set Cop_AFac = 1.
    if i < 0 then
        call Ytx_Alimentar(m)
        return
    endif
    set Ink_X2[i] = Ink_X[m]
    set Ink_Y2[i] = Ink_Y[m]
    set Ink_G[i] = CreateGroup()
    set Ink_U[i] = Fnx_Dumi(x, y, 30., 1.)
    call SetUnitFacing(Ink_U[i], Atan2(Ink_Y[m] - y, Ink_X[m] - x) * bj_RADTODEG)
    set Ink_E[i] = AddSpecialEffectTarget("Abilities\\Spells\\Undead\\FreezingBreath\\FreezingBreathMissile.mdl", Ink_U[i], "origin")
endfunction

// Pingüino que se desliza (Walk Swim) de (X, Y) a (X2, Y2) a 20 por paso: 250 a 110 y congela 1 s a cada enemigo que
// cruza (una vez), con camino de hielo; al llegar, Death Swim y nova pequeña.
function Ytx_PasoDesliza takes integer i returns boolean
    local real dx = Ink_X2[i] - Ink_X[i]
    local real dy = Ink_Y2[i] - Ink_Y[i]
    local real d = SquareRoot(dx * dx + dy * dy)
    if Ink_Fase[i] == 1 then
        return I2R(Ink_K[i]) >= Ink_D[i]
    endif
    if d > 20. and Ink_K[i] < 90 then
        set Ink_X[i] = Ink_X[i] + 20. * dx / d
        set Ink_Y[i] = Ink_Y[i] + 20. * dy / d
        call SetUnitX(Ink_U[i], Ink_X[i])
        call SetUnitY(Ink_U[i], Ink_Y[i])
        call Lyx_Golpe(Ink_P[i], Ink_Fac[i], Ink_AFac[i], Ink_X[i], Ink_Y[i], 110., 250., 1., Ink_G[i])
        if ModuloInteger(Ink_K[i], 4) == 0 then
            call Ytx_Senda(i, Ink_X[i], Ink_Y[i])
        endif
        if ModuloInteger(Ink_K[i], 22) == 0 then
            call SetUnitAnimationByIndex(Ink_U[i], 6)
        endif
        return false
    endif
    call SetUnitAnimationByIndex(Ink_U[i], 8)
    call Ytx_Nova(Ink_P[i], Ink_X[i], Ink_Y[i], 0.7 * Ink_AFac[i])
    set Ink_Fase[i] = 1
    set Ink_D[i] = I2R(Ink_K[i] + 45)
    return false
endfunction

// Pingüino deslizante de la Era de hielo i: desde un punto del borde (900) hacia el centro.
function Ytx_Deslizar takes integer i returns nothing
    local real a = GetRandomReal(0., 2. * bj_PI)
    local real r = 900. * Ink_AFac[i]
    local real x = Ink_X[i] + r * Cos(a)
    local real y = Ink_Y[i] + r * Sin(a)
    local integer j
    if not Cop_Dentro(x, y) then
        return
    endif
    set Cop_Fac = Ink_Fac[i]
    set Cop_AFac = Ink_AFac[i]
    set j = Ink_Nueva(37, Ink_P[i], x, y)
    set Cop_Fac = 1.
    set Cop_AFac = 1.
    if j < 0 then
        return
    endif
    set Ink_X2[j] = Ink_X[i]
    set Ink_Y2[j] = Ink_Y[i]
    set Ink_G[j] = CreateGroup()
    set Ink_U[j] = Ink_Pieza('hYk1', x, y, 0., a * bj_RADTODEG + 180., 0.8, 1.5, 200, 230, 255, 0)
    call SetUnitAnimationByIndex(Ink_U[j], 6)
    call Son_3D("Units\\Critters\\Penguin\\PenguinWhat2.wav", x, y, 90, "SpellsEAX", Player(Ink_P[i]))
endfunction

// Era de hielo: 8 s con el pingüino girando en el centro; cada 0,21 s cae en un punto al azar a 900 la lluvia de
// escarcha o (una de cada dos) la ventisca del juego, con su golpe a los 0,45 s (300 a 200, congela 0,5 s); cada 1 s un
// pingüino se desliza del borde al centro. Al final, 3 anillos de picos (300, 600 y 900) cada 0,24 s: 1000 una vez y
// congela 3 s; temblor de cámara 1 s a los jugadores con el héroe cerca (Fase guarda a quién, sólo visual).
function Ytx_PasoEra takes integer i returns boolean
    local integer k = Ink_K[i]
    local integer n
    local integer b = 1
    local real a
    local real r
    local real x
    local real y
    local integer j
    if k >= 267 then
        if k == 267 or k == 275 or k == 283 then
            set n = (k - 259) / 8
            set r = 300. * I2R(n) * Ink_AFac[i]
            call Ytx_Picos(Ink_X[i], Ink_Y[i], r, 4 + 4 * n, 1.5)
            call Ytx_Nova(Ink_P[i], Ink_X[i], Ink_Y[i], r / 285.)
            call Lyx_Golpe(Ink_P[i], Ink_Fac[i], Ink_AFac[i], Ink_X[i], Ink_Y[i], 300. * I2R(n) + 50., 1000., 3., Ink_G[i])
            if n == 1 then
                call Ytx_Pisoton(Ink_P[i], Ink_X[i], Ink_Y[i], 600.)
                set j = 0
                loop
                    exitwhen j > 7
                    if Game_Hero[j] != null and IsUnitInRangeXY(Game_Hero[j], Ink_X[i], Ink_Y[i], 1500. * Ink_AFac[i]) then
                        call CameraSetEQNoiseForPlayer(Player(j), 4.)
                        set Ink_Fase[i] = Ink_Fase[i] + b
                    endif
                    set b = b * 2
                    set j = j + 1
                endloop
            elseif n == 3 then
                call SetUnitAnimationByIndex(Ink_U[i], 5)
            endif
        endif
        if k >= 300 then
            set j = 0
            loop
                exitwhen j > 7
                if ModuloInteger(Ink_Fase[i] / b, 2) == 1 then
                    call CameraClearNoiseForPlayer(Player(j))
                endif
                set b = b * 2
                set j = j + 1
            endloop
            return true
        endif
        return false
    endif
    if ModuloInteger(k, 35) == 1 then
        call SetUnitAnimationByIndex(Ink_U[i], 2)
        if ModuloInteger(k, 70) == 1 then
            call Son_3D("Units\\Critters\\Penguin\\PenguinWhat" + I2S(1 + ModuloInteger(k / 70, 2)) + ".wav", Ink_X[i], Ink_Y[i], 110, "SpellsEAX", Player(Ink_P[i]))
        endif
    endif
    if ModuloInteger(k, 33) == 20 and k < 240 then
        call Ytx_Deslizar(i)
    endif
    if ModuloInteger(k, 7) != 1 then
        return false
    endif
    set a = GetRandomReal(0., 2. * bj_PI)
    set r = 900. * Ink_AFac[i] * SquareRoot(GetRandomReal(0., 1.))
    set x = Ink_X[i] + r * Cos(a)
    set y = Ink_Y[i] + r * Sin(a)
    if not Cop_Dentro(x, y) then
        return false
    endif
    if ModuloInteger(k, 14) == 1 then
        call Fnx_Efe("Abilities\\Spells\\Human\\Blizzard\\BlizzardTarget.mdl", x, y, 0., Ink_AFac[i], 35)
    else
        call Ink_Pieza('hYk2', x, y, 0., GetRandomReal(0., 360.), Ink_AFac[i], 1., 255, 255, 255, 25)
        call SetUnitAnimationByIndex(Ink_Ult, 0)
    endif
    set Cop_Fac = Ink_Fac[i]
    set Cop_AFac = Ink_AFac[i]
    set j = Ink_Nueva(34, Ink_P[i], x, y)
    set Cop_Fac = 1.
    set Cop_AFac = 1.
    if ModuloInteger(k, 21) == 1 then
        call Son_3D("Abilities\\Spells\\Human\\Blizzard\\BlizzardTarget" + I2S(GetRandomInt(1, 3)) + ".wav", x, y, 80, "SpellsEAX", Player(Ink_P[i]))
    endif
    return false
endfunction

// Señuelo (pasiva 62): se desliza a 25 por paso hacia (X2, Y2) (150 a 100 y congela 0,5 s a lo que cruza), gira y
// provoca 3 s a 600 donde se para; luego estalla: 500 a 400 y congela 1,5 s.
function Ytx_PasoSenuelo takes integer i returns boolean
    local real dx = Ink_X2[i] - Ink_X[i]
    local real dy = Ink_Y2[i] - Ink_Y[i]
    local real d = SquareRoot(dx * dx + dy * dy)
    local integer k = Ink_K[i]
    if Ink_Fase[i] == 2 then
        return I2R(k) >= Ink_D[i]
    endif
    if Ink_Fase[i] == 0 then
        if d > 25. and k < 40 then
            set Ink_X[i] = Ink_X[i] + 25. * dx / d
            set Ink_Y[i] = Ink_Y[i] + 25. * dy / d
            call SetUnitX(Ink_U[i], Ink_X[i])
            call SetUnitY(Ink_U[i], Ink_Y[i])
            call Lyx_Golpe(Ink_P[i], Ink_Fac[i], Ink_AFac[i], Ink_X[i], Ink_Y[i], 100., 150., 0.5, Ink_G[i])
            if ModuloInteger(k, 4) == 0 then
                call Ytx_Senda(i, Ink_X[i], Ink_Y[i])
            endif
            if ModuloInteger(k, 22) == 0 then
                call SetUnitAnimationByIndex(Ink_U[i], 6)
            endif
            return false
        endif
        set Ink_Fase[i] = 1
        set Ink_D[i] = I2R(k + 100)
        call Son_3D("war3mapImported\\YtxKcharte.wav", Ink_X[i], Ink_Y[i], 80, "SpellsEAX", Player(Ink_P[i]))
    endif
    if I2R(k) < Ink_D[i] then
        if ModuloInteger(R2I(Ink_D[i]) - k, 33) == 1 then
            call Cop_Provocar(Ink_P[i], Ink_X[i], Ink_Y[i], 600. * Ink_AFac[i])
        endif
        if ModuloInteger(R2I(Ink_D[i]) - k, 35) == 0 then
            call SetUnitAnimationByIndex(Ink_U[i], 2)
        endif
        return false
    endif
    call SetUnitAnimationByIndex(Ink_U[i], 5)
    call Ytx_Nova(Ink_P[i], Ink_X[i], Ink_Y[i], 1.4 * Ink_AFac[i])
    call Lyx_Golpe(Ink_P[i], Ink_Fac[i], Ink_AFac[i], Ink_X[i], Ink_Y[i], 400., 500., 1.5, null)
    set Ink_Fase[i] = 2
    set Ink_D[i] = I2R(k + 45)
    return false
endfunction

function Ytx_Paso takes integer i returns boolean
    local integer t = Ink_T[i]
    if t == 30 then
        return Ytx_PasoBola(i)
    elseif t == 31 then
        return Ytx_PasoRayo(i)
    elseif t == 32 then
        return Ytx_PasoVolador(i)
    elseif t == 33 then
        return Ytx_PasoEra(i)
    elseif t == 35 then
        return Ytx_PasoCubo(i)
    elseif t == 36 then
        return Ytx_PasoMisil(i)
    elseif t == 37 then
        return Ytx_PasoDesliza(i)
    elseif t == 38 then
        return Ytx_PasoSenuelo(i)
    endif
    // 34: golpe de la lluvia de escarcha.
    if Ink_K[i] < 15 then
        return false
    endif
    call Lyx_Golpe(Ink_P[i], Ink_Fac[i], Ink_AFac[i], Ink_X[i], Ink_Y[i], 200., 300., 0.5, null)
    return true
endfunction
''')

cambia_en('Ink_Tick', '''        elseif t >= 30 and t <= 34 then
            // v29e: piezas de Yetix.''', '''        elseif t >= 30 and t <= 38 then
            // v29e: piezas de Yetix (v29f: hasta 38).''')

# ---------------------------------------------------------------- botones (sustituye Q W E R y el Muñeco de v29e)
tramo('function Ytx_BotQ takes nothing returns nothing\n', 'Ytx_BotR', r'''// v29f Escarcha: 3 bolas en cono (±10°) al punto (150-1100).
function Ytx_BotQ takes nothing returns nothing
    local integer p = Cop_Inicio()
    local integer i
    local integer n = -1
    local real a
    local real x
    local real y
    if p < 0 then
        return
    endif
    call Cop_Punto(150., 1100.)
    loop
        exitwhen n > 1
        set a = Cop_LA + I2R(n) * 10. * bj_DEGTORAD
        set x = Cop_HX + Cop_LD * Cos(a)
        set y = Cop_HY + Cop_LD * Sin(a)
        if Cop_Dentro(x, y) then
            set i = Ink_Nueva(30, p, x, y)
            if i >= 0 then
                set Ink_X2[i] = Cop_HX
                set Ink_Y2[i] = Cop_HY
                set Ink_D[i] = RMinBJ(30., 12. + Cop_LD / 80.)
                set Ink_U[i] = Fnx_Dumi(Cop_HX, Cop_HY, 70., 1.3)
                call SetUnitFacing(Ink_U[i], a * bj_RADTODEG)
                set Ink_E[i] = AddSpecialEffectTarget("Abilities\\Spells\\Undead\\FreezingBreath\\FreezingBreathMissile.mdl", Ink_U[i], "origin")
            endif
        endif
        set n = n + 1
    endloop
    call Son_3D("Abilities\\Spells\\Other\\FrostBolt\\FrostBoltLaunch1.wav", Cop_HX, Cop_HY, 100, "SpellsEAX", Player(p))
    call Ink_Arrancar()
endfunction

function Ytx_BotW takes nothing returns nothing
    local integer p = Cop_Inicio()
    local integer i
    if p < 0 then
        return
    endif
    set i = Ink_Nueva(31, p, Cop_HX, Cop_HY)
    if i >= 0 then
        set Ink_A[i] = Cop_LA
        set Ink_G[i] = CreateGroup()
        set Ink_U[i] = Fnx_Dumi(Cop_HX, Cop_HY, 70., 1.6)
        call SetUnitFacing(Ink_U[i], Cop_LA * bj_RADTODEG)
        set Ink_E[i] = AddSpecialEffectTarget("war3mapImported\\YtxRayo.mdl", Ink_U[i], "origin")
        call Son_3D("Abilities\\Spells\\Other\\FrostBolt\\FrostBoltLaunch1.wav", Cop_HX, Cop_HY, 120, "SpellsEAX", Player(p))
    endif
    call Ink_Arrancar()
endfunction

// Yetix volador (tipo 32) de (sx, sy) a (x, y): Fase f (0 E, 1 Era de hielo), área r, daño d, carga hasta el paso c.
function Ytx_Volador takes integer p, real sx, real sy, real x, real y, integer f, real r, real d, real c returns nothing
    local integer i = Ink_Nueva(32, p, x, y)
    if i < 0 then
        return
    endif
    set Ink_Fase[i] = f
    set Ink_X2[i] = sx
    set Ink_Y2[i] = sy
    set Ink_S[i] = r
    set Ink_A[i] = d
    set Ink_D[i] = c
    set Ink_U[i] = Ink_Pieza('hYk1', sx, sy, 0., Atan2(y - sy, x - sx) * bj_RADTODEG, 1., 1.6, 255, 255, 255, 0)
    call SetUnitAnimationByIndex(Ink_U[i], 2)
    set Ink_SU[i * 16] = Ink_Pieza('hYk4', sx, sy, 0., GetRandomReal(0., 360.), 0.15, 1., 190, 225, 255, 0)
    call SetUnitVertexColor(Ink_SU[i * 16], 190, 225, 255, 170)
    call SetUnitAnimationByIndex(Ink_SU[i * 16], 1)
endfunction

// v29f Yetix volador: la copia vuela de Yetix al punto (150-900); carga 5 s, área 450 (+50 por baja), 900 de daño.
function Ytx_BotE takes nothing returns nothing
    local integer p = Cop_Inicio()
    if p < 0 then
        return
    endif
    call Cop_Punto(150., 900.)
    call Ytx_Volador(p, Cop_HX, Cop_HY, Cop_PX, Cop_PY, 0, 450., 900., 167.)
    call Son_3D("war3mapImported\\YtxKcharte.wav", Cop_HX, Cop_HY, 110, "SpellsEAX", Player(p))
    call Ink_Arrancar()
endfunction

// v29f Era de hielo: pingüino girando en el centro y 3 Yetix voladores (área 350, 600 de daño) que caen al acabar.
function Ytx_BotR takes nothing returns nothing
    local integer p = Cop_Inicio()
    local integer i
    local integer n = 0
    local real a
    local real r
    local real x
    local real y
    if p < 0 then
        return
    endif
    call Cop_Punto(150., 1200.)
    set i = Ink_Nueva(33, p, Cop_PX, Cop_PY)
    if i >= 0 then
        set Ink_G[i] = CreateGroup()
        set Ink_U[i] = Ink_Pieza('hYk1', Cop_PX, Cop_PY, 0., Cop_LA * bj_RADTODEG + 180., 4. / 3., 1.6, 255, 255, 255, 0)
        call SetUnitAnimationByIndex(Ink_U[i], 2)
        call Son_3D("war3mapImported\\YtxKcharte.wav", Cop_PX, Cop_PY, 120, "SpellsEAX", Player(p))
        loop
            exitwhen n >= 3
            set a = Cop_LA + I2R(n) * 2.0944 + GetRandomReal(-0.5, 0.5)
            set r = GetRandomReal(350., 750.) * Cop_AFac
            set x = Cop_PX + r * Cos(a)
            set y = Cop_PY + r * Sin(a)
            if Cop_Dentro(x, y) then
                call Ytx_Volador(p, Cop_PX, Cop_PY, x, y, 1, 350., 600., 250.)
            endif
            set n = n + 1
        endloop
    endif
    call Ink_Arrancar()
endfunction
''')

# ---------------------------------------------------------------- Señuelo
cambia_en('Ytx_Pasivas', '''        call Ytx_Muneco(p, GetUnitX(h) + 150. * Cos(a), GetUnitY(h) + 150. * Sin(a), a * bj_RADTODEG, 1)
''', '''        // v29f: sale deslizándose de junto a Yetix hacia el blanco (como mucho 700).
        set k = Ink_Nueva(38, p, GetUnitX(h) + 100. * Cos(a), GetUnitY(h) + 100. * Sin(a))
        if k >= 0 then
            set Ink_X2[k] = Ink_X[k] + RMinBJ(700., SquareRoot((x - Ink_X[k]) * (x - Ink_X[k]) + (y - Ink_Y[k]) * (y - Ink_Y[k]))) * Cos(a)
            set Ink_Y2[k] = Ink_Y[k] + RMinBJ(700., SquareRoot((x - Ink_X[k]) * (x - Ink_X[k]) + (y - Ink_Y[k]) * (y - Ink_Y[k]))) * Sin(a)
            set Ink_G[k] = CreateGroup()
            set Ink_U[k] = Ink_Pieza('hYk1', Ink_X[k], Ink_Y[k], 0., a * bj_RADTODEG, 1., 1.5, 160, 210, 255, 0)
            call SetUnitVertexColor(Ink_U[k], 160, 210, 255, 200)
            call SetUnitAnimationByIndex(Ink_U[k], 6)
        endif
''')
cambia_en('Ytx_Pasivas', '''    // Señuelo: pingüino junto a Yetix hacia el blanco; provoca 3 s a 600 y estalla (500 a 400, congela 1,5 s).''',
          '''    // Señuelo: pingüino que se desliza hacia el blanco; provoca 3 s a 600 y estalla (500 a 400, congela 1,5 s).''')

# ---------------------------------------------------------------- bajas: alimentan al Yetix volador
cambia_en('Oro_Muerte', '''            call Fnx_Muerte(k, GetTriggerUnit())
''', '''            call Fnx_Muerte(k, GetTriggerUnit())
            // v29f: Yetix volador.
            call Ytx_Muerte(k, GetTriggerUnit())
            call Ink_Arrancar()
''')

# ---------------------------------------------------------------- precarga
cambia('''    call Preload("war3mapImported\\\\YtxRayo.mdx")
''', '''    call Preload("war3mapImported\\\\YtxRayo.mdx")
    // v29f: camino de hielo y bloque de hielo.
    call Preload("war3mapImported\\\\YtxSenda.mdx")
    call Preload("Abilities\\\\Spells\\\\Undead\\\\FreezingBreath\\\\FreezingBreathTargetArt.mdl")
''')

# ---------------------------------------------------------------- panel de habilidades
CL = '|cff808080'
JF = '|cff80c0ffEn jefes, congelar o aturdir: la mitad.|r'
TEXTOS = {
    55: ('Escarcha (|cffffcc00Q|r)', ['3 bolas de escarcha en cono (10° entre', 'ellas, hasta 1100). Cada una levanta un',
                                      'cubo de hielo que crece, toma impulso',
                                      'y cae con fuerza: 350 a 250 y aturde', '1,2 s.', '', JF,
                                      CL + 'Recarga 13,16 s, sin maná.|r']),
    56: ('Rayo glacial (|cffffcc00W|r)', ['Rayo recto de 1000 que atraviesa: 500', 'a cada enemigo y lo congela 2 s. Detrás',
                                          'crece un muro de picos sobre un camino', 'de hielo; al final estalla en 5',
                                          'fragmentos (300 a 150, congela 1 s).', '', JF, CL + 'Recarga 19,74 s, sin maná.|r']),
    57: ('Yetix volador (|cffffcc00E|r)', ['Una copia de Yetix vuela al punto y', 'gira 5 s con un cubo de hielo dentro.',
                                           'Cada baja tuya le manda un misil de', 'hielo por tierra: +50 de área. Luego',
                                           'cae sobre el enemigo más cercano: 900', 'a 450 o más y congela 2,5 s.', JF,
                                           CL + 'Recarga 19,74 s, sin maná.|r']),
    58: ('Era de hielo (|cffffcc00R|r)', ['Un pingüino gira en el centro: 8 s de', 'ventisca en 900, pingüinos que se',
                                          'deslizan congelando y 3 Yetix', 'voladores. Al final, 3 anillos de picos:',
                                          '1000 y congela 3 s.', '', JF, CL + 'Recarga 36,45 s, sin maná.|r']),
    62: ('Señuelo (pasiva)', ['Al acertar con el arma, a veces un', 'pingüino se desliza hacia el blanco,',
                              'provoca 3 s a 600 y luego estalla: 500', 'a 400 y congela 1,5 s.', '', '', '',
                              CL + 'Como mucho uno cada 10 s.|r']),
}
for x, (nom, lineas) in TEXTOS.items():
    limpio = lambda l: re.sub(r'\|c[0-9a-f]{8}|\|r', '', l)
    assert len(lineas) == 8 and all(len(limpio(l)) <= 42 for l in lineas), (x, [l for l in lineas if len(limpio(l)) > 42])
    src, n = re.subn(r'(    set Hab_Nom\[%d\] = )"[^"\n]*"' % x, lambda m: m.group(1) + '"' + U(nom) + '"', src)
    assert n == 1, x
    for l, s in enumerate(lineas):
        src, n = re.subn(r'(    set Hab_L\[%d\] = )"[^"\n]*"' % (x * 8 + l), lambda m: m.group(1) + '"' + U(s) + '"', src)
        assert n == 1, (x, l)

# Restos del Muñeco de v29e: no deben quedar.
assert 'Ytx_Muneco' not in src and 'Ytx_PasoMuneco' not in src, 'quedan restos del Muñeco'
src = src.replace('\n', '\r\n')
assert src.count('v29f') >= 10, src.count('v29f')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v29f listo')
