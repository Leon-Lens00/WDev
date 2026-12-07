#!/usr/bin/env python3
"""v29s (01/12/2026), sobre v29r. Lob con los efectos de sangre que eligió Leon:
- Frenesí: orbes rojos (Phoenix_Missile en rojo, hLk3) en órbita en lugar de zarpazos.
- Sangrado: Hemorrhage pegado a cada enemigo que sangra.
- Q: cada enemigo que toca la Embestida recibe una gota (BloodySplat Missile) que cae y estalla (Blood Explosion).
- E Nubes de sangre (antes Estallido): 5 nubes (BloodCloud) 5 s con rayo de sangre cada 0,5 s; desatada 7 y 7 s.
- R Luna de sangre en 1750: sello de Ivan y base del huevo del Fénix en rojo bajo la luna, estampidas radiales de
  lobos rojos con explosión de sangre grande, 3 nubes gigantes, misiles de sangre (Blood Missile) con estallido
  UDeathBlood; se mantienen la copia que caza y los 4 lobos fantasma.
Sólo -prueba: registro lat\\v29s-1.txt (además: nubes de la E).
Uso: v29s.py ENTRADA_V29R.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')
assert 'v29r' in src and 'v29s' not in src and 'Lob_FreT' in src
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


def quita(nombre, comentario):
    """Quita la función y su comentario de cabecera (texto exacto)."""
    global src
    f = funcion(nombre)
    bloque = U(comentario) + f + '\n'
    assert src.count(bloque) == 1, nombre
    src = src.replace(bloque, '')



REG = (lambda s: '    call Reg(' + s + ')\n') if PRUEBA else (lambda s: '')
IMP = 'war3mapImported\\\\'

# ---------------------------------------------------------------------------------------------------- globales
cambia('// v29r: última vez que Lob ganó Frenesí.\nreal array Lob_FreT\n',
       '// v29r: última vez que Lob ganó Frenesí.\nreal array Lob_FreT\n'
       '// v29s: hemorragia pegada a los que sangran; gotas y misiles de sangre que caen (Lgt_*); grupo de la estampida.\n'
       'effect array Lsg_E\nunit array Lgt_U\ninteger array Lgt_P\ninteger array Lgt_K\nreal array Lgt_X\nreal array Lgt_Y\n'
       'real array Lgt_F\nreal array Lgt_AF\nboolean array Lgt_G\ninteger Lgt_N = 0\nboolean Lob_GotaOn = false\n'
       'group Lob_GS = null\nlocation Lob_Loc = null\n')

# Más piezas que se quitan solas (explosiones de sangre).
cambia_en('Fnx_Soltar', '    if Ivn_N >= 128 then\n', '    // v29s: 256 (explosiones de sangre de Lob).\n    if Ivn_N >= 256 then\n')

# ---------------------------------------------------------------------------------------------------- sangrado
cambia_en('Lob_Sangrar', '''            set Lsg_F[m] = RMaxBJ(Lsg_F[m], f)
            return
''', '''            set Lsg_F[m] = RMaxBJ(Lsg_F[m], f)
            if Lsg_E[m] == null then
                set Lsg_E[m] = AddSpecialEffectTarget("''' + IMP + '''LobHemorragia.mdx", u, "chest")
            endif
            return
''')
cambia_en('Lob_Sangrar', '''    set Lsg_F[m] = f
    set Lsg_N = m + 1
''', '''    set Lsg_F[m] = f
    // v29s: Hemorrhage (Vinz) mientras sangra.
    set Lsg_E[m] = AddSpecialEffectTarget("''' + IMP + '''LobHemorragia.mdx", u, "chest")
    set Lsg_N = m + 1
''')
pon('Lsg_Quitar', '''function Lsg_Quitar takes integer m returns nothing
    if Lsg_E[m] != null then
        call DestroyEffect(Lsg_E[m])
    endif
    set Lsg_N = Lsg_N - 1
    set Lsg_U[m] = Lsg_U[Lsg_N]
    set Lsg_P[m] = Lsg_P[Lsg_N]
    set Lsg_C[m] = Lsg_C[Lsg_N]
    set Lsg_T[m] = Lsg_T[Lsg_N]
    set Lsg_F[m] = Lsg_F[Lsg_N]
    set Lsg_E[m] = Lsg_E[Lsg_N]
    set Lsg_U[Lsg_N] = null
    set Lsg_E[Lsg_N] = null
endfunction
''')

# ---------------------------------------------------------------------------------------------------- gotas
antes_funcion('Lob_Golpe', r'''// ------------------------------------------------------------------------ v29s: sangre
// Dentro del área jugable (las piezas no se crean ni se mueven fuera).
function Lob_CX takes real x returns real
    return RMinBJ(RMaxBJ(x, GetRectMinX(bj_mapInitialPlayableArea) + 64.), GetRectMaxX(bj_mapInitialPlayableArea) - 64.)
endfunction
function Lob_CY takes real y returns real
    return RMinBJ(RMaxBJ(y, GetRectMinY(bj_mapInitialPlayableArea) + 64.), GetRectMaxY(bj_mapInitialPlayableArea) - 64.)
endfunction

// Pieza de sangre (su Birth) en (x, y) a escala s que se quita a los k/10 s; sólo vista: si la lista de Ivan va
// llena, no sale.
function Lob_Pieza takes integer id, real x, real y, real s, integer k returns nothing
    if Ivn_N >= 230 then
        return
    endif
    call Ink_Pieza(id, x, y, 0., GetRandomReal(0., 360.), s, 1., 255, 255, 255, k)
    call SetUnitAnimationByIndex(Ink_Ult, 0)
endfunction

// Gota de sangre (BloodySplat Missile) que cae desde 700 en 0,45 s, o misil de sangre grande (Blood Missile, g) desde
// 1100 en 0,6 s; al caer estalla (Lob_GotaCae). Hasta 64 a la vez.
function Lob_Gota takes integer p, real fac, real afac, real x, real y, boolean g returns nothing
    local integer m = Lgt_N
    local real z = 700.
    local integer t = 15
    if m >= 64 then
        return
    endif
    set x = Lob_CX(x)
    set y = Lob_CY(y)
    if g then
        set z = 1100.
        set t = 20
        call Ink_Pieza('hLk5', x, y, z, 270., 2.5 * afac, 1., 255, 255, 255, 0)
    else
        call Ink_Pieza('hLk4', x, y, z, 270., 1.3, 1., 255, 255, 255, 0)
    endif
    call SetUnitFlyHeight(Ink_Ult, 0., z / (0.03 * I2R(t)))
    call SetUnitAnimationByIndex(Ink_Ult, 0)
    set Lgt_U[m] = Ink_Ult
    set Lgt_P[m] = p
    set Lgt_K[m] = t
    set Lgt_X[m] = x
    set Lgt_Y[m] = y
    set Lgt_F[m] = fac
    set Lgt_AF[m] = afac
    set Lgt_G[m] = g
    set Lgt_N = m + 1
endfunction
''')
cambia_en('Lob_Golpe', '''        call Lob_Sangrar(p, u, n, fac)
    endloop
''', '''        call Lob_Sangrar(p, u, n, fac)
        // v29s: en la Embestida, una gota de sangre cae sobre cada enemigo tocado.
        if Lob_GotaOn then
            call Lob_Gota(p, fac, afac, GetUnitX(u), GetUnitY(u), false)
        endif
    endloop
''')
antes_funcion('Lob_Tick', r'''// La gota m llegó al suelo: sale de la lista y estalla (gota 200 a 150 y 1 marca; misil 400 a 300 y 2 marcas).
function Lob_GotaCae takes integer m returns nothing
    local unit u = Lgt_U[m]
    local integer p = Lgt_P[m]
    local real x = Lgt_X[m]
    local real y = Lgt_Y[m]
    local real f = Lgt_F[m]
    local real af = Lgt_AF[m]
    local boolean g = Lgt_G[m]
    set Lgt_N = Lgt_N - 1
    set Lgt_U[m] = Lgt_U[Lgt_N]
    set Lgt_P[m] = Lgt_P[Lgt_N]
    set Lgt_K[m] = Lgt_K[Lgt_N]
    set Lgt_X[m] = Lgt_X[Lgt_N]
    set Lgt_Y[m] = Lgt_Y[Lgt_N]
    set Lgt_F[m] = Lgt_F[Lgt_N]
    set Lgt_AF[m] = Lgt_AF[Lgt_N]
    set Lgt_G[m] = Lgt_G[Lgt_N]
    set Lgt_U[Lgt_N] = null
    call SetUnitAnimationByIndex(u, 1)
    call Fnx_Soltar(u, 25)
    if g then
        call Lob_Pieza('hLk8', x, y, 2.2 * af, 30)
        call Lob_Golpe(p, f, af, x, y, 300., 400., 2)
    else
        call Lob_Pieza('hLk7', x, y, 0.9 * af, 23)
        call Lob_Golpe(p, f, af, x, y, 150., 200., 1)
    endif
    set u = null
endfunction
''')
cambia_en('Lob_Tick', '''    set Lob_Giro = Lob_Giro + 0.09
''', '''    // v29s: gotas y misiles de sangre que caen.
    set m = Lgt_N - 1
    loop
        exitwhen m < 0
        if m < Lgt_N then
            set Lgt_K[m] = Lgt_K[m] - 1
            if Lgt_K[m] <= 0 then
                call Lob_GotaCae(m)
            endif
        endif
        set m = m - 1
    endloop
    set Lob_Giro = Lob_Giro + 0.09
''')

# ---------------------------------------------------------------------------------------------------- Frenesí: orbes rojos
cambia_en('Lob_Tick', '''            set Lob_FreU[j] = Ink_Pieza('hLk1', GetUnitX(h), GetUnitY(h), 60., 0., 0.45, 1., 255, 255, 255, 0)
            call SetUnitAnimationByIndex(Lob_FreU[j], 0)
''', '''            // v29s: orbe rojo (Phoenix_Missile en rojo) en lugar del zarpazo.
            set Lob_FreU[j] = Ink_Pieza('hLk3', GetUnitX(h), GetUnitY(h), 110., 0., 0.55, 1., 255, 70, 70, 0)
''')
cambia_en('Lob_Tick', '''            set s = 0.45
            if n >= 10 then
                set s = 0.7
            endif
''', '''            set s = 0.55
            if n >= 10 then
                set s = 0.9
            endif
''')
cambia_en('Lob_Tick', '''                call SetUnitX(u, GetUnitX(h) + 95. * Cos(a))
                call SetUnitY(u, GetUnitY(h) + 95. * Sin(a))
''', '''                call SetUnitX(u, GetUnitX(h) + 115. * Cos(a))
                call SetUnitY(u, GetUnitY(h) + 115. * Sin(a))
''')
cambia_en('Lob_Tick', '''                // El zarpazo no se repite solo (Stand de 1 s sin bucle): se relanza cada 0,9 s, escalonado.
                if ModuloInteger(Lsg_K + 3 * j, 30) == 0 then
                    call SetUnitAnimationByIndex(u, 0)
                endif
''', '')
cambia('// Cada paso de Ink_Tick: sangrado cada 33 pasos (~1 s) y zarpazos del Frenesí en órbita (v29r: el Frenesí baja\n'
       '// 1 por segundo tras 5 s sin ganarlo).\n',
       '// Cada paso de Ink_Tick: sangrado cada 33 pasos (~1 s) y zarpazos del Frenesí en órbita (v29r: el Frenesí baja\n'
       '// 1 por segundo tras 5 s sin ganarlo; v29s: orbes rojos en lugar de zarpazos, y gotas de sangre que caen).\n')
cambia('    if Lsg_N > 0 or Lob_Orb > 0 then\n', '    if Lsg_N > 0 or Lob_Orb > 0 or Lgt_N > 0 then\n')
cambia('Shi_Orb > 0 or Lsg_N > 0 or Lob_Orb > 0 )', 'Shi_Orb > 0 or Lsg_N > 0 or Lob_Orb > 0 or Lgt_N > 0 )')

# ---------------------------------------------------------------------------------------------------- Q: gotas
f = funcion('Lob_PasoEmb')
g = f
for viejo in ['            call Lob_Golpe(p, Ink_Fac[i], Ink_AFac[i], x, y, 150., 250., 1)\n',
              '        call Lob_Golpe(p, Ink_Fac[i], Ink_AFac[i], x, y, 250., 600., 1)\n',
              '        call Lob_Golpe(p, Ink_Fac[i], Ink_AFac[i], x, y, 400., 1200., 2)\n']:
    ind = viejo[:len(viejo) - len(viejo.lstrip())]
    assert g.count(viejo) >= 1, viejo
    g = g.replace(viejo, ind + 'set Lob_GotaOn = true\n' + viejo + ind + 'set Lob_GotaOn = false\n')
assert g.count('set Lob_GotaOn = true') == 4
src = src.replace(f, g)

# ---------------------------------------------------------------------------------------------------- nubes y estampida
# El comentario de v29q de la Luna se rehace abajo (antes de meter funciones delante de ella).
m = re.search(r'^// v29q Luna de sangre \(tipo 26\)[^\n]*\n(//[^\n]*\n)*(?=function Lob_PasoLuna takes)', src, re.M)
assert m
src = src[:m.start()] + src[m.end():]
antes_funcion('Lob_PasoLuna', r'''// v29s: rayo de sangre (Finger of Death en rojo) de (x1, y1, z1) a (x2, y2, z2) sobre el suelo, 0,27 s (lista de
// rayos de Ink).
function Lob_Rayo takes real x1, real y1, real z1, real x2, real y2, real z2 returns nothing
    if Ilr_N >= 64 then
        return
    endif
    if Lob_Loc == null then
        set Lob_Loc = Location(0., 0.)
    endif
    call MoveLocation(Lob_Loc, x1, y1)
    set z1 = z1 + GetLocationZ(Lob_Loc)
    call MoveLocation(Lob_Loc, x2, y2)
    set z2 = z2 + GetLocationZ(Lob_Loc)
    set Ilr_L[Ilr_N] = AddLightningEx("AFOD", true, x1, y1, z1, x2, y2, z2)
    call SetLightningColor(Ilr_L[Ilr_N], 1., 0.2, 0.2, 1.)
    set Ilr_K[Ilr_N] = 9
    set Ilr_N = Ilr_N + 1
endfunction

// v29s Nube de sangre (tipo 48, BloodCloud de Tirlititi): quieta en (Ink_X, Ink_Y) Ink_D pasos; cada Ink_S pasos
// lanza un rayo de sangre a su blanco (en Ink_G; lo sigue hasta que muere o sale de alcance, luego busca otro, mejor
// si sangra) que estalla: normal 260 a 150 y 1 marca; gigante de la Luna (Fase 1) 600 a 350 y 2 marcas.
function Lob_PasoNube takes integer i returns boolean
    local integer p = Ink_P[i]
    local integer k = Ink_K[i]
    local real x = Ink_X[i]
    local real y = Ink_Y[i]
    local real r = 750. * Ink_AFac[i]
    local real z = 230.
    local real tx
    local real ty
    local unit u
    if Ink_Fase[i] == 1 then
        set r = 1200. * Ink_AFac[i]
        set z = 480.
    endif
    if k >= R2I(Ink_D[i]) then
        if Ink_U[i] != null then
            call SetUnitAnimationByIndex(Ink_U[i], 2)
        endif
        return true
    endif
    if k < 15 or k + 10 >= R2I(Ink_D[i]) or ModuloInteger(k, R2I(Ink_S[i])) != 0 then
        return false
    endif
    set u = FirstOfGroup(Ink_G[i])
    if u != null then
        if not UnitAlive(u) or ( GetUnitX(u) - x ) * ( GetUnitX(u) - x ) + ( GetUnitY(u) - y ) * ( GetUnitY(u) - y ) > r * r then
            set u = null
        endif
    endif
    if u == null then
        call GroupClear(Ink_G[i])
        set u = Lob_Objetivo(p, x, y, r)
        if u == null then
            return false
        endif
        call GroupAddUnit(Ink_G[i], u)
    endif
    set tx = GetUnitX(u)
    set ty = GetUnitY(u)
    set u = null
    call Lob_Rayo(x, y, z, tx, ty, 50.)
    if Ink_U[i] != null then
        call SetUnitAnimationByIndex(Ink_U[i], 3)
        call QueueUnitAnimation(Ink_U[i], "stand")
    endif
    if Ink_Fase[i] == 1 then
        call Lob_Pieza('hLk7', tx, ty, 2. * Ink_AFac[i], 23)
        call Lob_Golpe(p, Ink_Fac[i], Ink_AFac[i], tx, ty, 350., 600., 2)
    else
        call Lob_Pieza('hLk7', tx, ty, 0.8 * Ink_AFac[i], 23)
        call Lob_Golpe(p, Ink_Fac[i], Ink_AFac[i], tx, ty, 150., 260., 1)
    endif
    return false
endfunction

// Nube de sangre de p en (x, y) durante d pasos (g: gigante de la Luna, ×4 a 480 de alto).
function Lob_Nube takes integer p, real x, real y, real fac, real afac, boolean g, integer d returns nothing
    local integer i
    local real s = 1.2 * afac
    local real z = 230.
    set x = Lob_CX(x)
    set y = Lob_CY(y)
    set i = Ink_Nueva(48, p, x, y)
    if i < 0 then
        return
    endif
    set Ink_Fac[i] = fac
    set Ink_AFac[i] = afac
    set Ink_D[i] = I2R(d)
    set Ink_S[i] = 17.
    // Escalonadas: no disparan todas a la vez.
    set Ink_K[i] = -GetRandomInt(0, 12)
    set Ink_G[i] = CreateGroup()
    if g then
        set Ink_Fase[i] = 1
        set s = 4. * afac
        set z = 480.
        set Ink_S[i] = 15.
    endif
    set Ink_U[i] = Ink_Pieza('hLk6', x, y, z, 270., s, 1., 255, 255, 255, 0)
    call SetUnitAnimationByIndex(Ink_U[i], 0)
    call QueueUnitAnimation(Ink_U[i], "stand")
endfunction

// v29s Estampida (tipo 49): Ink_A lobos rojos salen de (Ink_X2, Ink_Y2) en abanico (giro Ink_S) y corren Ink_D pasos
// a 35 por paso; cada 2 pasos muerden a los que tocan a 130 (una vez por estampida, Ink_G): 2 marcas y 350, con
// explosión de sangre grande (Blood Explosion de DeadEnd123).
function Lob_PasoEstampida takes integer i returns boolean
    local integer p = Ink_P[i]
    local integer k = Ink_K[i]
    local integer n = R2I(Ink_A[i])
    local integer j = 0
    local real e = 35. * Ink_AFac[i] * I2R(k)
    local real a
    local real x
    local real y
    local unit u
    if Lob_GS == null then
        set Lob_GS = CreateGroup()
    endif
    if k >= R2I(Ink_D[i]) then
        loop
            exitwhen j >= n
            call SetUnitVertexColor(Ink_SU[i * 16 + j], 255, 30, 30, 0)
            set j = j + 1
        endloop
        return true
    endif
    call GroupClear(Lob_GS)
    loop
        exitwhen j >= n
        set a = Ink_S[i] + 6.2832 * I2R(j) / I2R(n)
        set x = Lob_CX(Ink_X2[i] + e * Cos(a))
        set y = Lob_CY(Ink_Y2[i] + e * Sin(a))
        call SetUnitX(Ink_SU[i * 16 + j], x)
        call SetUnitY(Ink_SU[i * 16 + j], y)
        if ModuloInteger(k, 2) == 0 then
            call Ink_Tocan(p, x, y, 130. * Ink_AFac[i])
            loop
                set u = FirstOfGroup(Ink_Grupo)
                exitwhen u == null
                call GroupRemoveUnit(Ink_Grupo, u)
                if not IsUnitInGroup(u, Ink_G[i]) then
                    call GroupAddUnit(Ink_G[i], u)
                    call GroupAddUnit(Lob_GS, u)
                endif
            endloop
        endif
        set j = j + 1
    endloop
    loop
        set u = FirstOfGroup(Lob_GS)
        exitwhen u == null
        call GroupRemoveUnit(Lob_GS, u)
        call Lob_Pieza('hLk7', GetUnitX(u), GetUnitY(u), 1.6 * Ink_AFac[i], 23)
        // Primero el sangrado: si la mordida mata, cuenta para el Frenesí.
        call Lob_Sangrar(p, u, 2, Ink_Fac[i])
        call Ink_Dano(p, u, 350. * Ink_Fac[i])
    endloop
    return false
endfunction

// Estampida de n lobos rojos (hasta 16) desde (cx, cy).
function Lob_Estampida takes integer p, real cx, real cy, real fac, real afac, integer n returns nothing
    local integer i = Ink_Nueva(49, p, cx, cy)
    local integer j = 0
    local real a
    if i < 0 then
        return
    endif
    set n = IMinBJ(n, 16)
    set Ink_Fac[i] = fac
    set Ink_AFac[i] = afac
    set Ink_A[i] = I2R(n)
    set Ink_S[i] = GetRandomReal(0., 6.2832)
    set Ink_D[i] = 50.
    set Ink_G[i] = CreateGroup()
    loop
        exitwhen j >= n
        set a = Ink_S[i] + 6.2832 * I2R(j) / I2R(n)
        set Ink_SU[i * 16 + j] = Ink_Pieza('hLk2', cx, cy, 0., a * bj_RADTODEG, 0.9 * afac, 1.8, 255, 30, 30, 0)
        call SetUnitAnimationByIndex(Ink_SU[i * 16 + j], 7)
        set j = j + 1
    endloop
    call Son_3D("Units\\Critters\\Wolf\\Wolf1.wav", cx, cy, 120, "SpellsEAX", Player(p))
endfunction
''')

# ---------------------------------------------------------------------------------------------------- Luna
pon('Lob_PasoLuna', r'''function Lob_PasoLuna takes integer i returns boolean
    local integer p = Ink_P[i]
    local integer k = Ink_K[i]
    local integer d = R2I(Ink_D[i])
    local real r = 1750. * Ink_AFac[i]
    local real cx = Ink_X2[i]
    local real cy = Ink_Y2[i]
    local integer j
    local integer n
    local real a
    local real e
    if k <= 30 and Ink_U[i] != null then
        set e = 3. * I2R(k) / 30.
        call SetUnitScale(Ink_U[i], e, e, e)
    endif
    if k < d and k >= 20 and ModuloInteger(k - 20, 100) == 0 then
        set n = 12
        if Ink_Fase[i] == 1 then
            set n = 16
        endif
        call Lob_Estampida(p, cx, cy, Ink_Fac[i], Ink_AFac[i], n)
    endif
    if k == 30 then
        set n = 3 + Ink_Fase[i]
        set j = 0
        loop
            exitwhen j >= n
            set a = Ink_A[i] + 6.2832 * I2R(j) / I2R(n)
            call Lob_Nube(p, cx + 0.5 * r * Cos(a), cy + 0.5 * r * Sin(a), Ink_Fac[i], Ink_AFac[i], true, d - 30)
            set j = j + 1
        endloop
    endif
    if k < d and k >= 30 and ModuloInteger(k, 15) == 0 then
        set a = GetRandomReal(0., 6.2832)
        set e = SquareRoot(GetRandomReal(0., 1.)) * 0.9 * r
        call Lob_Gota(p, Ink_Fac[i], Ink_AFac[i], cx + e * Cos(a), cy + e * Sin(a), true)
    endif
    if k == d then
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Other\\HowlOfTerror\\HowlCaster.mdl", cx, cy))
        call Son_3D("Units\\Critters\\Wolf\\Wolf2.wav", cx, cy, 127, "SpellsEAX", Player(p))
        call Lob_Golpe(p, Ink_Fac[i], 1., cx, cy, r, Tec_Base[51], 3)
        call Lob_Garra(cx, cy, 45., 4. * Ink_AFac[i])
        call Lob_Garra(cx, cy, 135., 4. * Ink_AFac[i])
        call Lob_Garra(cx, cy, 90., 4.6 * Ink_AFac[i])
        call Lob_Pieza('hLk8', cx, cy, 5. * Ink_AFac[i], 30)
        call Lob_Sangre(p, cx, cy)
    endif
    if k > d then
        set j = IMaxBJ(0, 255 - 13 * (k - d))
        if Ink_U[i] != null then
            call SetUnitVertexColor(Ink_U[i], 255, 40, 40, j)
        endif
        if Ink_SU[i * 16] != null then
            call SetUnitVertexColor(Ink_SU[i * 16], 255, 30, 30, j)
        endif
    endif
    return k >= d + 20
endfunction
''')
antes_funcion('Lob_PasoLuna', '''// v29s Luna de sangre (tipo 26): Ink_D pasos sobre (Ink_X2, Ink_Y2) en 1750: luna roja que crece en 1 s sobre el sello
// de Ivan en rojo (Ink_SU 0) y la base del huevo del Fénix en rojo (dumi Ink_SU 1 con efecto Ink_SE 1); estampida de
// lobos rojos cada 3 s (12, desatada 16), 3 nubes gigantes (desatada 4) y un misil de sangre que cae cada 0,45 s. Al
// final, zarpazo enorme en todo el área (Tec_Base[51], 3 marcas). Desatada: Fase 1.''')
assert '// v29s Luna de sangre' in src and '// v29q Luna de sangre (tipo 26)' not in src

cambia_en('Lob_Paso', '''    elseif t == 29 then
        return Lob_PasoLobo(i)
    endif
''', '''    elseif t == 29 then
        return Lob_PasoLobo(i)
    elseif t == 48 then
        return Lob_PasoNube(i)
    elseif t == 49 then
        return Lob_PasoEstampida(i)
    endif
''')
cambia_en('Lob_Paso', '    // v29q: 25 Embestida en cadena, 26 Luna de sangre, 27 Estallido de sangre, 28 copia de caza, 29 lobo fantasma.\n',
          '    // v29q: 25 Embestida en cadena, 26 Luna de sangre, 27 Estallido de sangre, 28 copia de caza, 29 lobo fantasma.\n'
          '    // v29s: 48 nube de sangre, 49 estampida (27 ya no se usa).\n')
cambia_en('Ink_Tick', '''        elseif t >= 40 and t <= 47 then
''', '''        elseif t == 48 or t == 49 then
            // v29s: nubes de sangre y estampida de Lob.
            set fin = Lob_Paso(i)
        elseif t >= 40 and t <= 47 then
''')

# ---------------------------------------------------------------------------------------------------- E y R
pon('Lob_BotE', '''function Lob_BotE takes nothing returns nothing
    local integer p = Cop_Inicio()
    local boolean x
    local integer n = 5
    local integer d = 167
    local integer j = 0
    local real a
    local real f
    local real af
    if p < 0 then
        return
    endif
    // v29s Nubes de sangre (antes Estallido de sangre): 5 nubes 5 s alrededor de Lob; desatada 7 nubes 7 s.
    set x = Lob_Desata(p)
    set f = Cop_Fac
    set af = Cop_AFac
    if x then
        set n = 7
        set d = 233
    endif
    loop
        exitwhen j >= n
        set a = Cop_LA + 6.2832 * I2R(j) / I2R(n)
        call Lob_Nube(p, Cop_HX + 320. * af * Cos(a), Cop_HY + 320. * af * Sin(a), f, af, false, d)
        set j = j + 1
    endloop
    call DestroyEffect(AddSpecialEffect("Objects\\\\Spawnmodels\\\\Human\\\\HumanLargeDeathExplode\\\\HumanLargeDeathExplode.mdl", Cop_HX, Cop_HY))
    call Son_3D("Units\\\\Critters\\\\Wolf\\\\Wolf1.wav", Cop_HX, Cop_HY, 110, "SpellsEAX", Player(p))
''' + REG('"lob nubes n=" + I2S(n) + " Ink_N=" + I2S(Ink_N)') + '''    call Ink_Arrancar()
endfunction
''')
cambia_en('Lob_BotR', '''        call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Human\\\\MassTeleport\\\\MassTeleportTarget.mdl", Cop_PX, Cop_PY))
    endif
''', '''        call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Human\\\\MassTeleport\\\\MassTeleportTarget.mdl", Cop_PX, Cop_PY))
        // v29s: sello de Ivan en rojo cubriendo 1750 y base del huevo del Fénix en rojo bajo la luna.
        if x then
            set Ink_Fase[i] = 1
        endif
        set Ink_A[i] = GetRandomReal(0., 6.2832)
        set Ink_SU[i * 16] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'hIv0', Cop_PX, Cop_PY, 270.)
        call SetUnitTimeScale(Ink_SU[i * 16], 0.4)
        set a = 1750. * Cop_AFac / 320.
        call SetUnitScale(Ink_SU[i * 16], a, a, a)
        call SetUnitVertexColor(Ink_SU[i * 16], 255, 30, 30, 255)
        set Ink_SU[i * 16 + 1] = Fnx_Dumi(Cop_PX, Cop_PY, 0., 7. * Cop_AFac)
        set Ink_SE[i * 16 + 1] = AddSpecialEffectTarget("''' + IMP + '''LobSuelo.mdx", Ink_SU[i * 16 + 1], "origin")
    endif
''')
cambia_en('Lob_BotR', '    // v29q Luna de sangre: 10 s (desatada 14) en 900 alrededor del punto.\n',
          '    // v29q Luna de sangre: 10 s (desatada 14) alrededor del punto (v29s: en 1750).\n')

# ---------------------------------------------------------------------------------------------------- textos
cambia('    set Cua_Nom[50] = "Estallido de sangre"\n', '    set Cua_Nom[50] = "Nubes de sangre"\n')
cambia('    set Hab_Nom[50] = "Estallido de sangre (|cffffcc00E|r)"\n', '    set Hab_Nom[50] = "Nubes de sangre (|cffffcc00E|r)"\n')
R = '|cffff4040'
HAB = {
    48: ['Lob embiste hasta 750 con zarpazos', 'que sangran; a cada enemigo tocado le', 'cae una gota de sangre (200 a 150).',
         'Al llegar salta a otro que sangre a', '600 (hasta 3 saltos) con zarpazo doble.', R + 'Desatada: 5 saltos y X carmesí|r',
         R + '(1200 a 400).|r'],
    50: ['5 nubes de sangre 5 s junto a Lob:', 'cada 0,5 s un rayo de sangre estalla', 'en su blanco (260 a 150) y lo hace',
         'sangrar; al matarlo buscan otro.', '', R + 'Desatada: 7 nubes durante 7 s.|r', ''],
    51: ['Luna de sangre 10 s en 1750: estampida', 'de lobos rojos cada 3 s (350), misiles', 'de sangre (400 a 300), 3 nubes gigantes',
         '(600 a 350), copia que caza y 4 lobos.', 'Al final, zarpazo enorme en el área.',
         R + 'Desatada: 14 s, 16 lobos por estampida|r', R + 'y 4 nubes gigantes.|r'],
}
for x, lineas in HAB.items():
    assert len(lineas) == 7
    for l, t in enumerate(lineas):
        visible = re.sub(r'\|c[0-9a-f]{8}|\|r', '', t)
        assert len(visible) <= 39, (x, t)
        n = x * 8 + l
        m = re.findall(r'^    set Hab_L\[' + str(n) + r'\] = "[^"\n]*"\n', src, re.M)
        assert len(m) == 1, n
        src = src.replace(m[0], U(f'    set Hab_L[{n}] = "{t}"\n'))

# Precarga de los modelos nuevos junto a la de Warmth.
cambia('    call Preload("war3mapImported\\\\Warmth.mdx")\n',
       '    call Preload("war3mapImported\\\\Warmth.mdx")\n' +
       ''.join(f'    call Preload("{IMP}{m}.mdx")\n' for m in
               ['LobHemorragia', 'LobExplosion', 'LobUDeath', 'LobNube', 'LobGota', 'LobMisil', 'LobSuelo', 'LobOrbe']))

if PRUEBA:
    cambia('call PreloadGenEnd("lat\\\\v29r-1.txt")', 'call PreloadGenEnd("lat\\\\v29s-1.txt")')
    cambia('call Reg("inicio v29r-prueba")', 'call Reg("inicio v29s-prueba")')

src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v29s listo', 'prueba' if PRUEBA else 'normal')
