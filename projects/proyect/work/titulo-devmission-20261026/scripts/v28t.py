#!/usr/bin/env python3
"""v28t (30/11/2026), sobre v28s. Leon: "funciona bien, hace falta ajustar modelos a lo que usa el dota 1 ahora, ejemplo el
meteoro del dota 1 es rojizo y mas grande, el tornado al levantar a las unidades los hace girar con otras acciones mas que
le dan realismo que solo levantarlo, y ver las otras habilidades tambien para ver que efectos faltan".

Efectos como unidades propias (hIk1, hIk2, hIk4-hIk6; objetos_v28t.py), con el color, tamaño y velocidad de las de DotA 6.83d
(unitui.slk de e01K, e01L, e01O, u00O, n01X):
- Meteoro: InfernalBirth rojo (255,0,0) a ×2, velocidad 0,58; cae a 1,3 s (antes 0,75). Rodillo DemonHunterMissile
  rojo a ×5 (antes ×3 sin color); al acabar hace su Death.
- EMP: al estallar ThunderClapCaster a ×3 y velocidad 0,3 (como e01O).
- Tornado: los levantados giran (facing +40 por paso), dan vueltas pequeñas (radio 20) y se balancean en el aire.
- Muro de hielo: bloques azulados (175,175,255) a ×1,25 con orientación al azar, Birth y luego Stand; Death al acabar.
- Deafening Blast de la R: ondas NeutralizationMissile a ×4 (antes ×2); Death al acabar.
Uso: v28t.py ENTRADA_V28S.j SALIDA.j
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



assert 'v28s' in src and 'v28t' not in src and 'hIk' not in src

cambia('effect array Lev_E\n', 'effect array Lev_E\n// v28t: ángulo del giro de los levantados; última pieza creada.\nreal array Lev_Ang\nunit Ink_Ult = null\n')

antes_funcion('Ink_Nueva', '''// v28t: pieza con su propio modelo (hIk1, hIk2, hIk4-hIk6) para teñirla, escalarla y darle velocidad como en DotA.
// k > 0: se quita sola a los k/10 s (lista de Ivan). Queda en Ink_Ult.
function Ink_Pieza takes integer id, real x, real y, real z, real f, real s, real ts, integer r, integer g, integer b, integer k returns unit
    set Ink_Ult = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), id, x, y, f)
    call SetUnitX(Ink_Ult, x)
    call SetUnitY(Ink_Ult, y)
    call SetUnitScale(Ink_Ult, s, s, s)
    call SetUnitTimeScale(Ink_Ult, ts)
    call SetUnitVertexColor(Ink_Ult, r, g, b, 255)
    call SetUnitFlyHeight(Ink_Ult, z, 0.)
    if k > 0 then
        call Fnx_Soltar(Ink_Ult, k)
    endif
    return Ink_Ult
endfunction
// v28t: la pieza principal hace su Death y se quita al segundo.
function Ink_SoltarU takes integer i returns nothing
    if Ink_U[i] != null then
        call SetUnitAnimation(Ink_U[i], "death")
        call Fnx_Soltar(Ink_U[i], 10)
        set Ink_U[i] = null
    endif
endfunction''')

# --- meteoro ---
cambia_en('Ink_Meteoro', '''    call Fnx_Efe("Units\\\\Demon\\\\Infernal\\\\InfernalBirth.mdl", x, y, 0., 1.5 * s, 35)''',
          '''    // v28t: rojo, ×2 y a 0,58 como en DotA (sólo tiene Birth).
    call Ink_Pieza('hIk1', x, y, 0., a * bj_RADTODEG, 2. * s, 0.58, 255, 0, 0, 18)
    call SetUnitAnimationByIndex(Ink_Ult, 0)''')
cambia_en('Ink_PasoMeteoro', '        if Ink_K[i] < 25 then', '        if Ink_K[i] < 43 then')
cambia_en('Ink_PasoMeteoro', '''        set Ink_U[i] = Fnx_Dumi(Ink_X[i], Ink_Y[i], 40. * s, 3. * s)
        set Ink_E[i] = AddSpecialEffectTarget("Abilities\\\\Weapons\\\\DemonHunterMissile\\\\DemonHunterMissile.mdl", Ink_U[i], "origin")''',
          '''        // v28t: rodillo rojo a ×5 como en DotA.
        set Ink_U[i] = Ink_Pieza('hIk2', Ink_X[i], Ink_Y[i], 40. * s, Ink_A[i] * bj_RADTODEG, 5. * s, 1., 255, 0, 0, 0)''')
cambia_en('Ink_PasoMeteoro', '''    if not Cop_Dentro(x, y) then
        return true''', '''    if not Cop_Dentro(x, y) then
        call Ink_SoltarU(i)
        return true''')
cambia_en('Ink_PasoMeteoro', '''    set Ink_D[i] = Ink_D[i] - 9.
    return Ink_D[i] <= 0.''', '''    set Ink_D[i] = Ink_D[i] - 9.
    if Ink_D[i] <= 0. then
        call Ink_SoltarU(i)
        return true
    endif
    return false''')

# --- EMP ---
cambia_en('Ink_PasoEmp', '''    call Fnx_Efe("Abilities\\\\Spells\\\\Human\\\\Thunderclap\\\\ThunderClapCaster.mdl", Ink_X[i], Ink_Y[i], 0., 3. * s, 20)''',
          '''    // v28t: ThunderClapCaster ×3 a 0,3 como en DotA (stand de 1,3 s, que así dura 4,3 s).
    call Ink_Pieza('hIk4', Ink_X[i], Ink_Y[i], 0., 270., 3. * s, 0.3, 255, 255, 255, 44)
    call SetUnitAnimationByIndex(Ink_Ult, 1)''')

# --- muro ---
cambia_en('Ink_Muro', '''        set Ink_SE[i * 16 + j] = AddSpecialEffect("Abilities\\\\Spells\\\\Undead\\\\FreezingBreath\\\\FreezingBreathTargetArt.mdl", Ink_X[i] + 80. * j * Cos(a), Ink_Y[i] + 80. * j * Sin(a))''',
          '''        // v28t: bloques azulados ×1,25 con orientación al azar, Birth y luego Stand (como u00O de DotA).
        set Ink_SU[i * 16 + j] = Ink_Pieza('hIk5', Ink_X[i] + 80. * j * Cos(a), Ink_Y[i] + 80. * j * Sin(a), 0., GetRandomReal(0., 360.), 1.25, 1., 175, 175, 255, 0)
        call SetUnitAnimation(Ink_Ult, "birth")
        call QueueUnitAnimation(Ink_Ult, "stand")''')
cambia_en('Ink_PasoMuro', '''    return Ink_K[i] >= 200''', '''    if Ink_K[i] >= 200 then
        // v28t: los bloques hacen su Death (Ink_Quitar los quita al segundo).
        set j = 0
        loop
            exitwhen j >= 16
            if Ink_SU[i * 16 + j] != null then
                call SetUnitAnimation(Ink_SU[i * 16 + j], "death")
            endif
            set j = j + 1
        endloop
        return true
    endif
    return false''')
cambia('function Ink_PasoMuro takes integer i returns boolean\n', 'function Ink_PasoMuro takes integer i returns boolean\n    local integer j\n')

# --- R: ondas ×4 ---
cambia_en('Ink_PasoR', '''                set Ink_SU[i * 16 + j] = Fnx_Dumi(Ink_X2[i], Ink_Y2[i], 60., 2.)
                call SetUnitFacing(Ink_SU[i * 16 + j], 30. * j)
                set Ink_SE[i * 16 + j] = AddSpecialEffectTarget("Abilities\\\\Spells\\\\Items\\\\WandOfNeutralization\\\\NeutralizationMissile.mdl", Ink_SU[i * 16 + j], "origin")''',
          '''                // v28t: ondas a ×4 como n01X de DotA.
                set Ink_SU[i * 16 + j] = Ink_Pieza('hIk6', Ink_X2[i], Ink_Y2[i], 60., 30. * j, 4., 1., 255, 255, 255, 0)''')
cambia_en('Ink_PasoR', '''                if Ink_SU[i * 16 + j] != null then
                    call Fnx_Soltar(Ink_SU[i * 16 + j], 10)''', '''                if Ink_SU[i * 16 + j] != null then
                    call SetUnitAnimation(Ink_SU[i * 16 + j], "death")
                    call Fnx_Soltar(Ink_SU[i * 16 + j], 10)''')

# --- tornado: giro, vueltas y balanceo de los levantados ---
cambia_en('Ink_Levantar', '''    set Lev_Pausa[Lev_N] = not IsUnitPaused(u)''', '''    set Lev_Pausa[Lev_N] = not IsUnitPaused(u)
    set Lev_Ang[Lev_N] = 0.''')
cambia_en('Ink_LevTick', '''    local unit u
''', '''    local unit u
    local real e
    local real a
''')
cambia_en('Ink_LevTick', '''            set Lev_E[i] = Lev_E[Lev_N]
''', '''            set Lev_E[i] = Lev_E[Lev_N]
            set Lev_Ang[i] = Lev_Ang[Lev_N]
''')
cambia_en('Ink_LevTick', '''            set Lev_E[Lev_N] = null
        endif''', '''            set Lev_E[Lev_N] = null
        else
            // v28t: gira sobre sí, da vueltas de radio 20 (sumadas a la posición, sin estorbar al empuje) y, ya
            // arriba (0,5 s), se balancea ±35.
            set e = I2R(97 - Lev_K[i])
            set a = Lev_Ang[i] + 0.5
            call SetUnitX(u, GetUnitX(u) + 20. * ( Cos(a) - Cos(Lev_Ang[i]) ))
            call SetUnitY(u, GetUnitY(u) + 20. * ( Sin(a) - Sin(Lev_Ang[i]) ))
            set Lev_Ang[i] = a
            call SetUnitFacing(u, GetUnitFacing(u) + 40.)
            if e > 17. then
                call SetUnitFlyHeight(u, GetUnitDefaultFlyHeight(u) + 350. + 35. * Sin(( e - 17. ) * 0.3), 0.)
            endif
        endif''')

assert src.count("v28t") >= 9, src.count("v28t")
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v28t: efectos del Invoker como DotA')
