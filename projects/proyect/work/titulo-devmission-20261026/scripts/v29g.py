#!/usr/bin/env python3
"""v29g (01/12/2026), sobre v29f: ajustes de Yetix tras la prueba de Leon.

- Q: el cubo sube a 450 (antes 180) tomando impulso y cae acelerando.
- E: en cada giro (cada 35 pasos, con su sonido) lanza desde el Yetix volador una bola de la Escarcha al suelo, al
  enemigo más cercano de su área (o a un punto de ella): al caer, su cubo.
- R: pingüino del centro más grande (×2,4) con su sonido en cada giro (intervalo de la E); pingüinos deslizantes cada
  0,5 s; impactos de la lluvia con el doble de área y tamaño, y cada uno cura a Yetix un 1 % de su vida máxima. Al
  acabar los anillos el pingüino grande se forra de un cubo de hielo grande, sube y se lanza al enemigo más cercano
  (o cae desde arriba): 1500 a 600, congela 3 s, YetixGemi.
- Temblor de cámara por script (Sacude_Mag, como el de Goku): FollowCamera mueve cámara e interfaz juntas y el HUD no
  se descuadra. Se quita solo (Ytx_SacFin).
- Pasiva Fragmentos: además, la mitad de las veces un pingüino deslizante hacia el blanco o una bola de la Escarcha.
- Voces de Yetix (Kcharte al lanzar E/R, YetixGemi al impactar) en 2D a 127 y precalentadas; los WAV, más altos.
- Temas de música: volumen 113 -> 73 (-35 %).
- Sólo -prueba: empieza en el mapa 1 (Esc_Elegido 0), registro en lat\\v29g-1.txt y líneas «ytx» de Yetix.
Uso: v29g.py ENTRADA_V29F.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')
assert 'v29f' in src and 'v29g' not in src and 'Ytx_Volador' in src
PRUEBA = 'function Reg takes string s returns nothing' in src


def R(s):
    """Quita las líneas de registro fuera de la -prueba."""
    return s if PRUEBA else re.sub(r'^.*call Ytx_Reg\(.*\n', '', s, flags=re.M)


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(R(nuevo))
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:200])
    src = src.replace(viejo, nuevo)


def funcion(nombre):
    m = re.search(r'^( *)function ' + re.escape(nombre) + r' takes[^\n]*\n', src, re.M)
    assert m, nombre
    fin = src.index('\n' + m.group(1) + 'endfunction\n', m.end()) + len(m.group(1)) + len('endfunction\n') + 1
    return m.start(), fin


def sustituye(nombre, nuevo, comentario_previo=None):
    """Cambia la función entera (y, si se da, el comentario que la precede)."""
    global src
    a, b = funcion(nombre)
    if comentario_previo is not None:
        c = U(comentario_previo)
        assert src[a - len(c):a] == c, (nombre, src[a - len(c) - 40:a])
        a -= len(c)
    src = src[:a] + U(R(nuevo)) + src[b:]


def antes_de(nombre, nuevo):
    global src
    a, _ = funcion(nombre)
    src = src[:a] + U(R(nuevo)) + src[a:]


def cambia_en(nombre, viejo, nuevo, veces=1):
    global src
    a, b = funcion(nombre)
    f = src[a:b]
    viejo, nuevo = U(viejo), U(R(nuevo))
    assert f.count(viejo) == veces, (nombre, f.count(viejo), viejo[:120])
    src = src[:a] + f.replace(viejo, nuevo) + src[b:]


# ---------------------------------------------------------------- globales
cambia('''    real Lyx_Atu = 0.
endglobals
''', '''    real Lyx_Atu = 0.
    // v29g: fin del temblor de Yetix por jugador (reloj de RapidPair), curas de la lluvia y registro.
    real array Ytx_SacFin
    integer array Ytx_CuraN
    integer Ytx_RegN = 0
endglobals
''')

# ---------------------------------------------------------------- temblor que mueve también la interfaz
cambia_en('ConversationUI___FollowCamera', '''                call s__Camera_setPosition(cam,x , y , z)
''', '''                // v29g: el temblor de Yetix se quita solo al acabar su tiempo.
                if Ytx_SacFin[p] > 0. and TimerGetElapsed(s__RapidPair_clock) >= Ytx_SacFin[p] then
                    set Sacude_Mag[p] = 0.
                    set Ytx_SacFin[p] = 0.
                endif
                call s__Camera_setPosition(cam,x , y , z)
''')

# ---------------------------------------------------------------- música -35 %
cambia_en('Ronda_TemaCrear', '''    // v27n: 84 -> 113 (+35 %, Leon).
    call SetSoundVolume(Ronda_TemaNuevo, 113)''', '''    // v27n: 84 -> 113 (+35 %, Leon). v29g: 113 -> 73 (-35 %, Leon).
    call SetSoundVolume(Ronda_TemaNuevo, 73)''')

# ---------------------------------------------------------------- voces precalentadas
cambia('''    call Son_Cero("war3mapImported\\\\PuntEstrella2.wav")
''', '''    call Son_Cero("war3mapImported\\\\PuntEstrella2.wav")
    // v29g: voces de Yetix (2D).
    call Son_Cero("war3mapImported\\\\YtxKcharte.wav")
    call Son_Cero("war3mapImported\\\\YtxGemi.wav")
''')

# ---------------------------------------------------------------- ayudas nuevas (antes de Ytx_Nova)
if PRUEBA:
    antes_de('Ytx_Nova', r'''// v29g: registro de Yetix (sólo -prueba), con tope.
function Ytx_Reg takes string s returns nothing
    if Ytx_RegN < 600 then
        set Ytx_RegN = Ytx_RegN + 1
        call Reg("ytx " + s)
    endif
endfunction

''')
antes_de('Ytx_Nova', r'''// v29g: voz de Yetix en 2D a 127 para todos (en 3D, lejos de la cámara, se oía muy bajo).
function Ytx_Voz takes string f returns nothing
    call Racha_Sonar(f)
endfunction

// v29g: cura a Yetix de p la fracción q de su vida máxima; el destello, una de cada 4 curas.
function Ytx_Curar takes integer p, real q returns nothing
    local unit h = Game_Hero[p]
    if h != null and GetWidgetLife(h) > 0.405 then
        call SetWidgetLife(h, GetWidgetLife(h) + q * GetUnitState(h, UNIT_STATE_MAX_LIFE))
        set Ytx_CuraN[p] = Ytx_CuraN[p] + 1
        if ModuloInteger(Ytx_CuraN[p], 4) == 1 then
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Human\\Heal\\HealTarget.mdl", h, "origin"))
        endif
    endif
    set h = null
endfunction

// v29g: temblor por script durante t s a los jugadores con el héroe a r de (x, y): FollowCamera desplaza la cámara
// lógica hasta m y la interfaz, que se proyecta desde ella, se mueve con la cámara (el ruido nativo la descuadraba).
function Ytx_Temblor takes real x, real y, real r, real m, real t returns nothing
    local integer j = 0
    loop
        exitwhen j > 7
        if Game_Hero[j] != null and IsUnitInRangeXY(Game_Hero[j], x, y, r) then
            set Sacude_Mag[j] = RMaxBJ(Sacude_Mag[j], m)
            set Ytx_SacFin[j] = RMaxBJ(Ytx_SacFin[j], TimerGetElapsed(s__RapidPair_clock) + t)
        endif
        set j = j + 1
    endloop
endfunction

''')

# ---------------------------------------------------------------- Q: bola con altura de salida y cubo más alto
antes_de('Ytx_PasoBola', r'''// v29g: bola de la Escarcha de (sx, sy) a altura sz hacia (x, y); al caer levanta el cubo (tipo 35). Con Cop_Fac y
// Cop_AFac de quien la lanza.
function Ytx_Bola takes integer p, real sx, real sy, real sz, real x, real y returns nothing
    local integer i
    local real d = SquareRoot((x - sx) * (x - sx) + (y - sy) * (y - sy))
    if not Cop_Dentro(x, y) then
        return
    endif
    set i = Ink_Nueva(30, p, x, y)
    if i < 0 then
        return
    endif
    set Ink_X2[i] = sx
    set Ink_Y2[i] = sy
    set Ink_A[i] = sz
    set Ink_D[i] = RMinBJ(30., 12. + d / 80.)
    set Ink_U[i] = Fnx_Dumi(sx, sy, RMaxBJ(70., sz), 1.3)
    call SetUnitFacing(Ink_U[i], Atan2(y - sy, x - sx) * bj_RADTODEG)
    set Ink_E[i] = AddSpecialEffectTarget("Abilities\\Spells\\Undead\\FreezingBreath\\FreezingBreathMissile.mdl", Ink_U[i], "origin")
endfunction

''')
cambia_en('Ytx_PasoBola', '''    local real q = I2R(Ink_K[i]) / Ink_D[i]
    local integer j
''', '''    local real q = I2R(Ink_K[i]) / Ink_D[i]
    local integer j
    // v29g: desde la altura de salida (A; las del Yetix volador salen de arriba, con menos arco).
    local real h0 = RMaxBJ(70., Ink_A[i])
    local real b = 1800.
    if h0 > 70. then
        set b = 400.
    endif
''')
cambia_en('Ytx_PasoBola', '''        call SetUnitFlyHeight(Ink_U[i], 70. * (1. - q) + 30. * q + 1800. * q * (1. - q), 0.)''',
          '''        call SetUnitFlyHeight(Ink_U[i], h0 * (1. - q) + 30. * q + b * q * (1. - q), 0.)''')

sustituye('Ytx_PasoCubo', r'''// Cubo de la Escarcha: crece hasta su área (S) en 0,39 s, sube a 450 tomando impulso (0,42 s; v29f: 180) y cae
// acelerando (0,15 s): 350 a S y aturde 1,2 s. Se rompe (Death) y deja camino de hielo.
function Ytx_PasoCubo takes integer i returns boolean
    local integer k = Ink_K[i]
    local real r = Ink_S[i] * Ink_AFac[i]
    local real s = Ytx_CuboEsc(r)
    local real q
    local integer j = 0
    if k <= 13 then
        set s = s * I2R(k) / 13.
        call SetUnitScale(Ink_U[i], s, s, s)
        if k == 13 then
            call SetUnitAnimationByIndex(Ink_U[i], 1)
        endif
        return false
    elseif k <= 27 then
        call SetUnitFlyHeight(Ink_U[i], 450. * SquareRoot(I2R(k - 13) / 14.), 0.)
        return false
    elseif k < 32 then
        set q = I2R(k - 27) / 4.
        call SetUnitFlyHeight(Ink_U[i], 450. * (1. - q * q), 0.)
        return false
    elseif k == 32 then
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
        set j = Lyx_Golpe(Ink_P[i], Ink_Fac[i], Ink_AFac[i], Ink_X[i], Ink_Y[i], Ink_S[i], 350., 0., null)
        call Ytx_Reg("Q cubo cae j" + I2S(Ink_P[i]) + " golpea " + I2S(j))
        return false
    endif
    return k >= 105
endfunction
''', '''// Cubo de la Escarcha: crece hasta su área (S) en 0,39 s, sube a 180 tomando impulso (0,3 s) y cae con fuerza
// (0,12 s): 350 a S y aturde 1,2 s. Se rompe (Death) y deja camino de hielo.
''')

# ---------------------------------------------------------------- W: registro del abanico
cambia_en('Ytx_PasoRayo', '''    local real fy
''', '''    local real fy
    // v29g: fragmentos del abanico y golpes (registro de la -prueba).
    local integer nf = 0
    local integer ng = 0
''')
cambia_en('Ytx_PasoRayo', '''                call Lyx_Golpe(Ink_P[i], Ink_Fac[i], Ink_AFac[i], fx, fy, 150., 300., 1., Ink_G[i])
''', '''                set nf = nf + 1
                set ng = ng + Lyx_Golpe(Ink_P[i], Ink_Fac[i], Ink_AFac[i], fx, fy, 150., 300., 1., Ink_G[i])
''')
cambia_en('Ytx_PasoRayo', '''        call Ytx_Nova(Ink_P[i], x, y, Ink_AFac[i])
''', '''        call Ytx_Nova(Ink_P[i], x, y, Ink_AFac[i])
        call Ytx_Reg("W abanico j" + I2S(Ink_P[i]) + " fragmentos " + I2S(nf) + " golpean " + I2S(ng) + " en " + I2S(R2I(x)) + "," + I2S(R2I(y)))
''')

# ---------------------------------------------------------------- E: cubo según la altura del pingüino; bolas al girar
sustituye('Ytx_VolPon', r'''// Coloca la copia voladora (U) a la altura h y su cubo (SU[i*16]) a escala cs, centrado a c sobre los pies del
// pingüino (v29g: c 100 el Yetix volador, 240 el pingüino grande de la Era de hielo).
function Ytx_VolPon takes integer i, real x, real y, real h, real cs, real c returns nothing
    local unit u = Ink_SU[i * 16]
    if Cop_Dentro(x, y) then
        call SetUnitX(Ink_U[i], x)
        call SetUnitY(Ink_U[i], y)
        if u != null then
            call SetUnitX(u, x)
            call SetUnitY(u, y)
        endif
    endif
    call SetUnitFlyHeight(Ink_U[i], h, 0.)
    if u != null then
        call SetUnitScale(u, cs, cs, cs)
        call SetUnitFlyHeight(u, RMaxBJ(0., h + c - 94. * cs), 0.)
    endif
    set u = null
endfunction
''', '''// Coloca la copia voladora (U) a la altura h y su cubo (SU[i*16]) a escala cs, centrado en el pingüino.
''')
cambia_en('Ytx_VolImpacto', '''    call Ytx_VolPon(i, x, y, 0., Ytx_CuboEsc(r))''', '''    call Ytx_VolPon(i, x, y, 0., Ytx_CuboEsc(r), 100.)''')
cambia_en('Ytx_VolImpacto', '''    call Lyx_Golpe(Ink_P[i], Ink_Fac[i], Ink_AFac[i], x, y, Ink_S[i], Ink_A[i], 2.5, null)
    call Son_3D("war3mapImported\\\\YtxGemi.wav", x, y, 127, "SpellsEAX", Player(Ink_P[i]))
''', '''    set j = Lyx_Golpe(Ink_P[i], Ink_Fac[i], Ink_AFac[i], x, y, Ink_S[i], Ink_A[i], 2.5, null)
    call Ytx_Voz("war3mapImported\\\\YtxGemi.wav")
    call Ytx_Reg("E cae j" + I2S(Ink_P[i]) + " fase " + I2S(Ink_Fase[i]) + " area " + I2S(R2I(Ink_S[i])) + " golpea " + I2S(j))
''')
antes_de('Ytx_PasoVolador', r'''// v29g: en cada giro el Yetix volador i lanza desde (x, y, h) una bola de la Escarcha al enemigo más cercano de su
// área o, si no hay, a un punto de ella.
function Ytx_VolBola takes integer i, real x, real y, real h returns nothing
    local real r = Ink_S[i] * Ink_AFac[i]
    local unit u = Fnx_Cerca(Ink_P[i], Ink_X[i], Ink_Y[i], r)
    local real a = GetRandomReal(0., 2. * bj_PI)
    local real d = 0.6 * r * SquareRoot(GetRandomReal(0., 1.))
    local real tx = Ink_X[i] + d * Cos(a)
    local real ty = Ink_Y[i] + d * Sin(a)
    if u != null then
        set tx = GetUnitX(u)
        set ty = GetUnitY(u)
    endif
    set Cop_Fac = Ink_Fac[i]
    set Cop_AFac = Ink_AFac[i]
    call Ytx_Bola(Ink_P[i], x, y, h + 100., tx, ty)
    set Cop_Fac = 1.
    set Cop_AFac = 1.
    set u = null
endfunction

''')
cambia_en('Ytx_PasoVolador', '''        if ModuloInteger(k, 35) == 1 then
            call SetUnitAnimationByIndex(Ink_U[i], 2)
            call Son_3D("Units\\\\Critters\\\\Penguin\\\\PenguinWhat" + I2S(1 + ModuloInteger(k / 35, 2)) + ".wav", x, y, 110, "SpellsEAX", Player(Ink_P[i]))
        endif
        call Ytx_VolPon(i, x, y, h, sc * RMinBJ(1., I2R(k) / 40.))''', '''        if ModuloInteger(k, 35) == 1 then
            call SetUnitAnimationByIndex(Ink_U[i], 2)
            call Son_3D("Units\\\\Critters\\\\Penguin\\\\PenguinWhat" + I2S(1 + ModuloInteger(k / 35, 2)) + ".wav", x, y, 110, "SpellsEAX", Player(Ink_P[i]))
            // v29g: en el mismo intervalo (antes provocaba el muñeco), una bola de la Escarcha al suelo.
            if k > 17 then
                call Ytx_VolBola(i, x, y, h)
            endif
        endif
        call Ytx_VolPon(i, x, y, h, sc * RMinBJ(1., I2R(k) / 40.), 100.)''')
cambia_en('Ytx_PasoVolador', '''    call Ytx_VolPon(i, x, y, h, sc)
''', '''    call Ytx_VolPon(i, x, y, h, sc, 100.)
''')
cambia_en('Ytx_VolImpacto', '''    local integer j = 0
''', '''    local integer j = 0
    // v29g: j cuenta después los golpeados (registro).
''')
cambia_en('Ytx_Alimentar', '''    set Ink_S[j] = RMinBJ(1500., Ink_S[j] + 50.)
''', '''    set Ink_S[j] = RMinBJ(1500., Ink_S[j] + 50.)
    call Ytx_Reg("E alimenta j" + I2S(Ink_P[j]) + " area " + I2S(R2I(Ink_S[j])))
''')

# ---------------------------------------------------------------- pingüino deslizante desde cualquier punto
sustituye('Ytx_Deslizar', r'''// v29g: pingüino deslizante de p de (sx, sy) a (tx, ty), a escala s, con Cop_Fac y Cop_AFac de quien lo lanza.
function Ytx_DeslizaDe takes integer p, real sx, real sy, real tx, real ty, real s returns nothing
    local integer j
    local real a = Atan2(ty - sy, tx - sx)
    if not Cop_Dentro(sx, sy) then
        return
    endif
    set j = Ink_Nueva(37, p, sx, sy)
    if j < 0 then
        return
    endif
    set Ink_X2[j] = tx
    set Ink_Y2[j] = ty
    set Ink_G[j] = CreateGroup()
    set Ink_U[j] = Ink_Pieza('hYk1', sx, sy, 0., a * bj_RADTODEG, s, 1.5, 200, 230, 255, 0)
    call SetUnitAnimationByIndex(Ink_U[j], 6)
    call Son_3D("Units\\Critters\\Penguin\\PenguinWhat2.wav", sx, sy, 90, "SpellsEAX", Player(p))
endfunction

// Pingüino deslizante de la Era de hielo i: desde un punto del borde (900) hacia el centro.
function Ytx_Deslizar takes integer i returns nothing
    local real a = GetRandomReal(0., 2. * bj_PI)
    local real r = 900. * Ink_AFac[i]
    set Cop_Fac = Ink_Fac[i]
    set Cop_AFac = Ink_AFac[i]
    call Ytx_DeslizaDe(Ink_P[i], Ink_X[i] + r * Cos(a), Ink_Y[i] + r * Sin(a), Ink_X[i], Ink_Y[i], 0.8)
    set Cop_Fac = 1.
    set Cop_AFac = 1.
endfunction
''', '''// Pingüino deslizante de la Era de hielo i: desde un punto del borde (900) hacia el centro.
''')

# ---------------------------------------------------------------- R
sustituye('Ytx_PasoEra', r'''// v29g: el pingüino grande de la Era de hielo cae en (x, y): 1500 a 600, congela 3 s; YetixGemi y temblor.
function Ytx_EraImpacto takes integer i, real x, real y returns nothing
    local real r = 600. * Ink_AFac[i]
    local integer j = 0
    call Ytx_VolPon(i, x, y, 0., Ytx_CuboEsc(r), 240.)
    call SetUnitAnimationByIndex(Ink_U[i], 5)
    call SetUnitAnimationByIndex(Ink_SU[i * 16], 2)
    call Ytx_Nova(Ink_P[i], x, y, r / 285.)
    call Ytx_Pisoton(Ink_P[i], x, y, r)
    call Ytx_Picos(x, y, 0.75 * r, 14, 1.6)
    call Ytx_Senda(i, x, y)
    loop
        exitwhen j >= 8
        call Ytx_Senda(i, x + 0.5 * r * Cos(j * bj_PI / 4.), y + 0.5 * r * Sin(j * bj_PI / 4.))
        set j = j + 1
    endloop
    set j = Lyx_Golpe(Ink_P[i], Ink_Fac[i], Ink_AFac[i], x, y, 600., 1500., 3., null)
    call Ytx_Voz("war3mapImported\\YtxGemi.wav")
    call Ytx_Temblor(x, y, 1500. * Ink_AFac[i], 12., 1.)
    call Ytx_Reg("R pinguino grande cae j" + I2S(Ink_P[i]) + " golpea " + I2S(j))
    set Ink_A[i] = 2.
    set Ink_D[i] = I2R(Ink_K[i])
endfunction

// Era de hielo (v29g): 8 s con el pingüino grande girando en el centro (su sonido en cada giro); cada 0,21 s cae en un
// punto al azar a 900 la lluvia de escarcha o (una de cada dos) la ventisca del juego, con su golpe a los 0,45 s (300 a
// 400, congela 0,5 s; cura a Yetix un 1 %); cada 0,5 s un pingüino se desliza del borde al centro. Al final, 3 anillos
// de picos (300, 600 y 900) cada 0,24 s: 1000 una vez y congela 3 s, con temblor. Después el pingüino se forra de un
// cubo de hielo (0,6 s), sube a 300 y se lanza al enemigo más cercano a 2000 (A 0) o, si no hay, sube a 750 y cae (A 1).
// A 2: tras el impacto, 2,1 s hasta acabar.
function Ytx_PasoEra takes integer i returns boolean
    local integer k = Ink_K[i]
    local integer n
    local real a
    local real r
    local real x
    local real y
    local real q
    local real h
    local real cs
    local integer j
    local unit u
    if k >= 267 then
        if k == 267 or k == 275 or k == 283 then
            set n = (k - 259) / 8
            set r = 300. * I2R(n) * Ink_AFac[i]
            call Ytx_Picos(Ink_X[i], Ink_Y[i], r, 4 + 4 * n, 1.5)
            call Ytx_Nova(Ink_P[i], Ink_X[i], Ink_Y[i], r / 285.)
            set j = Lyx_Golpe(Ink_P[i], Ink_Fac[i], Ink_AFac[i], Ink_X[i], Ink_Y[i], 300. * I2R(n) + 50., 1000., 3., Ink_G[i])
            call Ytx_Reg("R anillo " + I2S(n) + " golpea " + I2S(j))
            if n == 1 then
                call Ytx_Pisoton(Ink_P[i], Ink_X[i], Ink_Y[i], 600.)
                call Ytx_Temblor(Ink_X[i], Ink_Y[i], 1500. * Ink_AFac[i], 8., 1.)
            elseif n == 3 then
                set Ink_SU[i * 16] = Ink_Pieza('hYk4', Ink_X[i], Ink_Y[i], 0., GetRandomReal(0., 360.), 0.15, 1., 190, 225, 255, 0)
                call SetUnitVertexColor(Ink_SU[i * 16], 190, 225, 255, 170)
                call SetUnitAnimationByIndex(Ink_SU[i * 16], 1)
                call Son_3D("Abilities\\Spells\\Undead\\FreezingBreath\\FreezingBreathTarget1.wav", Ink_X[i], Ink_Y[i], 120, "SpellsEAX", Player(Ink_P[i]))
            endif
        endif
        if k <= 283 then
            return false
        endif
        set cs = Ytx_CuboEsc(600. * Ink_AFac[i])
        if ModuloInteger(k, 35) == 1 and Ink_A[i] < 2. then
            call SetUnitAnimationByIndex(Ink_U[i], 2)
            call Son_3D("Units\\Critters\\Penguin\\PenguinWhat" + I2S(1 + ModuloInteger(k / 35, 2)) + ".wav", Ink_X[i], Ink_Y[i], 120, "SpellsEAX", Player(Ink_P[i]))
        endif
        if k <= 303 then
            set q = I2R(k - 283) / 20.
            call Ytx_VolPon(i, Ink_X[i], Ink_Y[i], 300. * SquareRoot(q), cs * q, 240.)
            return false
        endif
        if k == 304 then
            set u = Fnx_Cerca(Ink_P[i], Ink_X[i], Ink_Y[i], 2000. * Ink_AFac[i])
            set Ink_A[i] = 1.
            if u != null then
                set Ink_X2[i] = GetUnitX(u)
                set Ink_Y2[i] = GetUnitY(u)
                set Ink_A[i] = 0.
            endif
            call Son_3D("Units\\Critters\\Penguin\\PenguinWhat1.wav", Ink_X[i], Ink_Y[i], 127, "SpellsEAX", Player(Ink_P[i]))
            call Ytx_Reg("R pinguino grande se lanza j" + I2S(Ink_P[i]) + " blanco " + Reg_B(u != null))
            set u = null
            return false
        endif
        if Ink_A[i] >= 2. then
            return I2R(k) >= Ink_D[i] + 70.
        endif
        set q = I2R(k - 304)
        set x = Ink_X[i]
        set y = Ink_Y[i]
        if Ink_A[i] < 0.5 then
            set q = RMinBJ(1., q / 12.)
            set x = Ink_X[i] + (Ink_X2[i] - Ink_X[i]) * q
            set y = Ink_Y[i] + (Ink_Y2[i] - Ink_Y[i]) * q
            set h = 300. * (1. - q * q)
        elseif q <= 12. then
            set h = 300. + 450. * SquareRoot(q / 12.)
            set q = 0.
        else
            set q = RMinBJ(1., (q - 12.) / 5.)
            set h = 750. * (1. - q * q)
        endif
        call Ytx_VolPon(i, x, y, h, cs, 240.)
        if q >= 1. then
            call Ytx_EraImpacto(i, x, y)
        endif
        return false
    endif
    if ModuloInteger(k, 35) == 1 then
        call SetUnitAnimationByIndex(Ink_U[i], 2)
        call Son_3D("Units\\Critters\\Penguin\\PenguinWhat" + I2S(1 + ModuloInteger(k / 35, 2)) + ".wav", Ink_X[i], Ink_Y[i], 120, "SpellsEAX", Player(Ink_P[i]))
    endif
    if ModuloInteger(k, 17) == 3 and k >= 20 and k < 240 then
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
        call Fnx_Efe("Abilities\\Spells\\Human\\Blizzard\\BlizzardTarget.mdl", x, y, 0., 2. * Ink_AFac[i], 35)
    else
        call Ink_Pieza('hYk2', x, y, 0., GetRandomReal(0., 360.), 2. * Ink_AFac[i], 1., 255, 255, 255, 25)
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
''', '''// Era de hielo: 8 s con el pingüino girando en el centro; cada 0,21 s cae en un punto al azar a 900 la lluvia de
// escarcha o (una de cada dos) la ventisca del juego, con su golpe a los 0,45 s (300 a 200, congela 0,5 s); cada 1 s un
// pingüino se desliza del borde al centro. Al final, 3 anillos de picos (300, 600 y 900) cada 0,24 s: 1000 una vez y
// congela 3 s; temblor de cámara 1 s a los jugadores con el héroe cerca (Fase guarda a quién, sólo visual).
''')
cambia_en('Ytx_Paso', '''    call Lyx_Golpe(Ink_P[i], Ink_Fac[i], Ink_AFac[i], Ink_X[i], Ink_Y[i], 200., 300., 0.5, null)
    return true''', '''    // v29g: el doble de área (antes 200) y cura a Yetix un 1 % de su vida máxima.
    call Lyx_Golpe(Ink_P[i], Ink_Fac[i], Ink_AFac[i], Ink_X[i], Ink_Y[i], 400., 300., 0.5, null)
    call Ytx_Curar(Ink_P[i], 0.01)
    return true''')

# ---------------------------------------------------------------- botones
sustituye('Ytx_BotQ', r'''// v29f Escarcha: 3 bolas en cono (±10°) al punto (150-1100).
function Ytx_BotQ takes nothing returns nothing
    local integer p = Cop_Inicio()
    local integer n = -1
    local real a
    if p < 0 then
        return
    endif
    call Cop_Punto(150., 1100.)
    loop
        exitwhen n > 1
        set a = Cop_LA + I2R(n) * 10. * bj_DEGTORAD
        call Ytx_Bola(p, Cop_HX, Cop_HY, 0., Cop_HX + Cop_LD * Cos(a), Cop_HY + Cop_LD * Sin(a))
        set n = n + 1
    endloop
    call Son_3D("Abilities\\Spells\\Other\\FrostBolt\\FrostBoltLaunch1.wav", Cop_HX, Cop_HY, 100, "SpellsEAX", Player(p))
    call Ink_Arrancar()
endfunction
''', '''// v29f Escarcha: 3 bolas en cono (±10°) al punto (150-1100).
''')
cambia_en('Ytx_BotE', '''    call Son_3D("war3mapImported\\\\YtxKcharte.wav", Cop_HX, Cop_HY, 110, "SpellsEAX", Player(p))
''', '''    call Ytx_Voz("war3mapImported\\\\YtxKcharte.wav")
    call Ytx_Reg("E lanza j" + I2S(p) + " a " + I2S(R2I(Cop_PX)) + "," + I2S(R2I(Cop_PY)))
''')
cambia_en('Ytx_BotR', '''        set Ink_U[i] = Ink_Pieza('hYk1', Cop_PX, Cop_PY, 0., Cop_LA * bj_RADTODEG + 180., 4. / 3., 1.6, 255, 255, 255, 0)
        call SetUnitAnimationByIndex(Ink_U[i], 2)
        call Son_3D("war3mapImported\\\\YtxKcharte.wav", Cop_PX, Cop_PY, 120, "SpellsEAX", Player(p))
''', '''        // v29g: más grande (×2,4; antes 4/3).
        set Ink_U[i] = Ink_Pieza('hYk1', Cop_PX, Cop_PY, 0., Cop_LA * bj_RADTODEG + 180., 2.4, 1.6, 255, 255, 255, 0)
        call SetUnitAnimationByIndex(Ink_U[i], 2)
        call Ytx_Voz("war3mapImported\\\\YtxKcharte.wav")
        call Ytx_Reg("R lanza j" + I2S(p) + " en " + I2S(R2I(Cop_PX)) + "," + I2S(R2I(Cop_PY)))
''')

# ---------------------------------------------------------------- pasiva Fragmentos
cambia_en('Ytx_Pasivas', '''        call Son_3D("Abilities\\\\Spells\\\\Other\\\\FrostBolt\\\\FrostBoltHit1.wav", x, y, 80, "SpellsEAX", Player(p))
    endif
''', '''        call Son_3D("Abilities\\\\Spells\\\\Other\\\\FrostBolt\\\\FrostBoltHit1.wav", x, y, 80, "SpellsEAX", Player(p))
        // v29g: además, la mitad de las veces un pingüino deslizante hacia el blanco o una bola de la Escarcha.
        if GetRandomReal(0., 1.) < 0.5 then
            if GetRandomInt(0, 1) == 0 then
                call Ytx_DeslizaDe(p, GetUnitX(h), GetUnitY(h), x + 250. * Cos(a), y + 250. * Sin(a), 0.8)
                call Ytx_Reg("pasiva pinguino j" + I2S(p))
            else
                call Ytx_Bola(p, GetUnitX(h), GetUnitY(h), 0., x, y)
                call Ytx_Reg("pasiva bola j" + I2S(p))
            endif
        endif
    endif
''')

# ---------------------------------------------------------------- panel de habilidades
CL = '|cff808080'
JF = '|cff80c0ffEn jefes, congelar o aturdir: la mitad.|r'
TEXTOS = {
    55: ('Escarcha (|cffffcc00Q|r)', ['3 bolas de escarcha en cono (10° entre', 'ellas, hasta 1100). Cada una levanta un',
                                      'cubo de hielo que crece, sube alto',
                                      'tomando impulso y cae con fuerza: 350', 'a 250 y aturde 1,2 s.', '', JF,
                                      CL + 'Recarga 13,16 s, sin maná.|r']),
    57: ('Yetix volador (|cffffcc00E|r)', ['Una copia de Yetix vuela al punto y', 'gira 5 s con un cubo de hielo; en cada',
                                           'vuelta lanza una bola de la Escarcha.', 'Cada baja tuya: +50 de área. Luego cae',
                                           'sobre el enemigo más cercano: 900 a', '450 o más y congela 2,5 s.', JF,
                                           CL + 'Recarga 19,74 s, sin maná.|r']),
    58: ('Era de hielo (|cffffcc00R|r)', ['Pingüino gigante girando: 8 s de', 'ventisca en 900 que te cura, pingüinos',
                                          'que se deslizan y 3 Yetix voladores;', '3 anillos de picos (1000, congela 3 s)',
                                          'y el pingüino, forrado de hielo, se', 'lanza: 1500 a 600, congela 3 s.', JF,
                                          CL + 'Recarga 36,45 s, sin maná.|r']),
    60: ('Fragmentos (pasiva)', ['Al acertar con el arma, a veces brotan', '3 fragmentos de hielo detrás del',
                                 'blanco: 250 a 150 cada uno. La mitad', 'de las veces, además, un pingüino que',
                                 'se desliza o una bola de la Escarcha.', '', '', CL + 'Como mucho una vez cada 1 s.|r']),
}
for x, (nom, lineas) in TEXTOS.items():
    limpio = lambda l: re.sub(r'\|c[0-9a-f]{8}|\|r', '', l)
    assert len(lineas) == 8 and all(len(limpio(l)) <= 42 for l in lineas), (x, [l for l in lineas if len(limpio(l)) > 42])
    src, n = re.subn(r'(    set Hab_Nom\[%d\] = )"[^"\n]*"' % x, lambda m: m.group(1) + '"' + U(nom) + '"', src)
    assert n == 1, x
    for l, s in enumerate(lineas):
        src, n = re.subn(r'(    set Hab_L\[%d\] = )"[^"\n]*"' % (x * 8 + l), lambda m: m.group(1) + '"' + U(s) + '"', src)
        assert n == 1, (x, l)

# ---------------------------------------------------------------- sólo -prueba
if PRUEBA:
    cambia('''    set Esc_Elegido = 7
    // v26m-prueba: directo a la selva Zandalari; sigue al templo (8), el final.
''', '''    // v26m-prueba: directo a la selva Zandalari; sigue al templo (8), el final.
    // v29g-prueba: empieza en el mapa 1 (Leon).
    set Esc_Elegido = 0
''')
    cambia('call PreloadGenEnd("lat\\\\v27w-1.txt")', 'call PreloadGenEnd("lat\\\\v29g-1.txt")')
    cambia('call Reg("inicio v27w-prueba")', 'call Reg("inicio v29g-prueba")')

assert 'Ytx_Reg(' not in src or PRUEBA
assert 'Ytx_Deslizar takes' in src and src.count('function Ytx_VolPon takes integer i, real x, real y, real h, real cs, real c') == 1
src = src.replace('\n', '\r\n')
assert src.count('v29g') >= 10, src.count('v29g')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v29g listo', 'prueba' if PRUEBA else 'normal')
