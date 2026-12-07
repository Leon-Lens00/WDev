#!/usr/bin/env python3
"""v27z (30/11/2026), sobre v27y. Fénix con los efectos y sonidos de su versión de DotA 6.83d.

Leon: "se ve bien, solo seria ajustar los efectos que lleva el dota 1, usa un diferente rayo huevo y otros efectos de
sus habilidades propio" y "hasta sonidos en las habilidades como el huevo, algo adicional el huevo al terminar explota
como en el dota 1, aumentemos su area mucho mas tambien, adicional como es unidad volar hay que darle altura en el
juego, usando el truco de los misiles que agrega habilidad de cuervo para aumentar altura sin necesidad de convertir a
volador".
- Rayos (E, huevo, rayo del cielo de la W): rayo SRAY de DotA (LightningData.slk con DrainManaLightning.blp) en lugar
  de AFOD teñido; FireRayTarget en el punto que quema.
- Icarus (Q, R y los del huevo): estela de LargeBuildingFire1 que dura 1,2 s (pieza tipo 6); FireNova2 al acabar.
- Espíritus (W y bolas del huevo): unidad hFsp con FireSpirit_2 (antes dumi + Phoenix_Missile); al estallar Firaga_2 y
  FireNova2 además de la bomba pequeña.
- Huevo: el sol de DotA (hFe1 pasa a OrbFireX ×2) sobre Warmth (hFw1) con PhoenixDown_2. Rayos y salidas a 1300 (antes
  900); al acabar estalla como en DotA (FireNova2, ThunderClap) con área 1100 (antes 500), anillos de FireNova2 y
  FireTrapUp sobre los alcanzados.
- Sonidos del juego (los que usa DotA cuando existen en 1.27b): fuego del Sun Ray, huevo, ThunderClap, ataque del
  fénix, lluvia de fuego (en vez de VolcanoLoop, que no está en los MPQ de 1.27b).
- El Fénix vuela a 150 con el truco de Amrf (sigue siendo unidad de tierra); copias y rayos a esa altura.
- Lista de piezas a 128 (antes 64) por las estelas; Fnx_Soltar a 128 como Ivn_Pieza.
Uso: v27z.py ENTRADA_V27Y.j SALIDA.j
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


assert 'Fnx_Esp' in src and 'Fnx_Fuego' not in src and 'SRAY' not in src

SON = lambda f, x, y, v, p: f'call Son_3D("{f}", {x}, {y}, {v}, "SpellsEAX", Player({p}))'
FUEGO_S = r'Sound\\Buildings\\Fire\\OrcHumanLargeBuildingFire1.wav'

# --- lista de piezas: 128 y piezas que mueren con animación ---
cambia_en('Fnx_Nueva', '    if i >= 64 then\n', '    if i >= 128 then\n')
cambia_en('Fnx_Soltar', '    if Ivn_N >= 32 then\n', '    if Ivn_N >= 128 then\n')

# --- rayo SRAY de DotA ---
cambia_en('Fnx_Rayo', '''    local lightning l = AddLightningEx("AFOD", true, x1, y1, z1, x2, y2, z2)
    call SetLightningColor(l, 1., 0.6, 0.2, 1.)
''', '''    // v27z: SRAY de DotA (LightningData.slk, DrainManaLightning.blp), sin teñir.
    local lightning l = AddLightningEx("SRAY", true, x1, y1, z1, x2, y2, z2)
''')
cambia_en('Fnx_PasoBola', '''        call SetLightningColor(Fnx_L[i], 1., 0.6, 0.2, I2R(100 - k) / 10.)
        call SetLightningColor(Fnx_L2[i], 1., 0.6, 0.2, I2R(100 - k) / 10.)
''', '''        call SetLightningColor(Fnx_L[i], 1., 1., 1., I2R(100 - k) / 10.)
        call SetLightningColor(Fnx_L2[i], 1., 1., 1., I2R(100 - k) / 10.)
''')

# --- estela de fuego (tipo 6) y explosión final del huevo ---
antes_funcion('Fnx_Icaro', r'''// v27z: estela de Icarus como en DotA (LargeBuildingFire1), 1,2 s.
function Fnx_Fuego takes integer p, real x, real y returns nothing
    local integer i = Fnx_Nueva(6, p)
    if i < 0 then
        return
    endif
    set Fnx_NT[i] = 40
    set Fnx_E[i] = AddSpecialEffect("Environment\\LargeBuildingFire\\LargeBuildingFire1.mdl", x, y)
endfunction
function Fnx_PasoFuego takes integer i returns boolean
    set Fnx_K[i] = Fnx_K[i] + 1
    return Fnx_K[i] >= Fnx_NT[i]
endfunction
''')
cambia_en('Fnx_Tick', '''        elseif t == 5 then
            set fin = Fnx_PasoEsp(i)
''', '''        elseif t == 5 then
            set fin = Fnx_PasoEsp(i)
        elseif t == 6 then
            set fin = Fnx_PasoFuego(i)
''')

# --- Icarus: altura del Fénix (150), estela y FireNova2 ---
cambia_en('Fnx_PasoIcaro', '        call SetUnitFlyHeight(u, 60. + 90. * RAbsBJ(Sin(s)), 0.)\n',
          '        call SetUnitFlyHeight(u, 150. + 90. * RAbsBJ(Sin(s)), 0.)\n')
cambia_en('Fnx_PasoIcaro', '''        if ModuloInteger(k, 4) == 0 then
            call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Other\\\\ImmolationRed\\\\ImmolationRedDamage.mdl", GetUnitX(u), GetUnitY(u)))
        endif
''', '''        if ModuloInteger(k, 5) == 0 then
            call Fnx_Fuego(Fnx_P[i], GetUnitX(u), GetUnitY(u))
        endif
''')
cambia_en('Fnx_PasoIcaro', '''            call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Other\\\\Incinerate\\\\FireLordDeathExplode.mdl", GetUnitX(u), GetUnitY(u)))
''', '''            call DestroyEffect(AddSpecialEffect("war3mapImported\\\\FireNova2.mdx", GetUnitX(u), GetUnitY(u)))
''')
cambia_en('Fnx_PasoIcaro', '        call SetUnitFlyHeight(u, 60. + 160. * Sin(bj_PI * q), 0.)\n',
          '        call SetUnitFlyHeight(u, 150. + 120. * Sin(bj_PI * q), 0.)\n')
cambia_en('Fnx_PasoIcaro', '''        if ModuloInteger(k, 4) == 0 then
            call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Other\\\\ImmolationRed\\\\ImmolationRedDamage.mdl", x, y))
        endif
''', '''        if ModuloInteger(k, 5) == 0 then
            call Fnx_Fuego(Fnx_P[i], x, y)
        endif
''')

# --- bolas: espíritu de fuego de DotA ---
cambia_en('Fnx_Bola', '''    set Fnx_U[i] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'dumi', sx, sy, Atan2(ty - sy, tx - sx) * bj_RADTODEG)
    call SetUnitFlyHeight(Fnx_U[i], 150., 0.)
    call SetUnitAnimationByIndex(Fnx_U[i], 90)
    set Fnx_E[i] = AddSpecialEffectTarget("Abilities\\\\Weapons\\\\PhoenixMissile\\\\Phoenix_Missile.mdl", Fnx_U[i], "origin")
''', '''    // v27z: espíritu de fuego de DotA (FireSpirit_2) en lugar de dumi + Phoenix_Missile.
    set Fnx_U[i] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'hFsp', sx, sy, Atan2(ty - sy, tx - sx) * bj_RADTODEG)
    call SetUnitFlyHeight(Fnx_U[i], 170., 0.)
''')
cambia_en('Fnx_PasoBola', '        call SetUnitFlyHeight(Fnx_U[i], 150. + 1000. * t * (1. - t), 0.)\n'
          '        call SetUnitAnimationByIndex(Fnx_U[i], R2I(90.5 + 40. * (1. - 2. * t)))\n',
          '        call SetUnitFlyHeight(Fnx_U[i], 170. + 1000. * t * (1. - t), 0.)\n')
cambia_en('Fnx_PasoBola', '''        call DestroyEffect(Fnx_E[i])
        set Fnx_E[i] = null
        call RemoveUnit(Fnx_U[i])
        set Fnx_U[i] = null
''', '''        call SetUnitAnimation(Fnx_U[i], "death")
        call Fnx_Soltar(Fnx_U[i], 5)
        set Fnx_U[i] = null
        call DestroyEffect(AddSpecialEffect("war3mapImported\\\\Firaga_2.mdx", x, y))
        ''' + SON(r'Abilities\\Spells\\Demon\\RainOfFire\\RainOfFireTarget2.wav', 'x', 'y', 110, 'Fnx_P[i]') + '''
''')
cambia_en('Fnx_PasoBola', '''            call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Other\\\\Incinerate\\\\FireLordDeathExplode.mdl", x, y))
''', '''            call DestroyEffect(AddSpecialEffect("war3mapImported\\\\FireNova2.mdx", x, y))
''')
cambia_en('Fnx_PasoBola', '''        call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Orc\\\\WarStomp\\\\WarStompCaster.mdl", x, y))
''', '''        call DestroyEffect(AddSpecialEffect("war3mapImported\\\\FireNova2.mdx", x, y))
''')
cambia_en('Fnx_PasoBola', '''        set Fnx_L2[i] = Fnx_Rayo(x + 12., y, z + 1600., x + 12., y, z)
''', '''        set Fnx_L2[i] = Fnx_Rayo(x + 12., y, z + 1600., x + 12., y, z)
        ''' + SON(FUEGO_S, 'x', 'y', 110, 'Fnx_P[i]') + '''
''')
cambia_en('Fnx_PasoBola', '''    if ModuloInteger(k, 16) == 0 then
        call DestroyEffect(AddSpecialEffect("Abilities\\\\Weapons\\\\FireBallMissile\\\\FireBallMissile.mdl", x, y))
''', '''    if ModuloInteger(k, 7) == 0 then
        call DestroyEffect(AddSpecialEffect("war3mapImported\\\\FireRayTarget.mdx", x, y))
''')

# --- E: copias y rayos a la altura del Fénix, FireRayTarget y sonido del Sun Ray ---
cambia_en('Fnx_PasoRayos', '''    call MoveLightningEx(Fnx_L[i], true, x1, y1, Cop_Z(x1, y1) + 190., bx, by, Fnx_ZU(b))
    call MoveLightningEx(Fnx_L2[i], true, x2, y2, Cop_Z(x2, y2) + 190., bx, by, Fnx_ZU(b))
''', '''    call MoveLightningEx(Fnx_L[i], true, x1, y1, Cop_Z(x1, y1) + 260., bx, by, Fnx_ZU(b))
    call MoveLightningEx(Fnx_L2[i], true, x2, y2, Cop_Z(x2, y2) + 260., bx, by, Fnx_ZU(b))
    if k == 110 then
        ''' + SON(FUEGO_S, 'hx', 'hy', 110, 'p') + '''
    endif
''')
cambia_en('Fnx_PasoRayos', '''    if ModuloInteger(k, 16) == 0 then
        call DestroyEffect(AddSpecialEffect("Abilities\\\\Weapons\\\\FireBallMissile\\\\FireBallMissile.mdl", bx, by))
''', '''    if ModuloInteger(k, 7) == 0 then
        call DestroyEffect(AddSpecialEffect("war3mapImported\\\\FireRayTarget.mdx", bx, by))
''')
cambia_en('Fnx_EIni', '''        call SetUnitFlyHeight(Fnx_U[i], 80., 0.)
        call SetUnitFlyHeight(Fnx_U2[i], 80., 0.)
        set Fnx_L[i] = Fnx_Rayo(Cop_HX, Cop_HY, Cop_Z(Cop_HX, Cop_HY) + 190., Fnx_TX[i], Fnx_TY[i], Fnx_ZU(b))
        set Fnx_L2[i] = Fnx_Rayo(Cop_HX, Cop_HY, Cop_Z(Cop_HX, Cop_HY) + 190., Fnx_TX[i], Fnx_TY[i], Fnx_ZU(b))
''', '''        call SetUnitFlyHeight(Fnx_U[i], 150., 0.)
        call SetUnitFlyHeight(Fnx_U2[i], 150., 0.)
        set Fnx_L[i] = Fnx_Rayo(Cop_HX, Cop_HY, Cop_Z(Cop_HX, Cop_HY) + 260., Fnx_TX[i], Fnx_TY[i], Fnx_ZU(b))
        set Fnx_L2[i] = Fnx_Rayo(Cop_HX, Cop_HY, Cop_Z(Cop_HX, Cop_HY) + 260., Fnx_TX[i], Fnx_TY[i], Fnx_ZU(b))
        ''' + SON(FUEGO_S, 'Cop_HX', 'Cop_HY', 110, 'p') + '''
''')

# --- huevo: sol de DotA, sonidos, área mayor y explosión final ---
cambia_en('Fnx_Huevo', '''    call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Other\\\\Incinerate\\\\FireLordDeathExplode.mdl", x, y))
''', '''    // v27z: como la Supernova de DotA: sol (OrbFireX) sobre Warmth con PhoenixDown_2.
    set Fnx_U2[i] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'hFw1', x, y, 270.)
    set Fnx_E[i] = AddSpecialEffectTarget("war3mapImported\\\\PhoenixDown_2.mdx", Fnx_U2[i], "origin")
    call DestroyEffect(AddSpecialEffect("war3mapImported\\\\FireNova2.mdx", x, y))
    ''' + SON(r'Units\\Human\\Phoenix\\PhoenixEggWhat1.wav', 'x', 'y', 120, 'p') + '''
    ''' + SON(r'Abilities\\Spells\\Demon\\RainOfFire\\RainOfFireLoop1.wav', 'x', 'y', 100, 'p') + '''
''')
antes_funcion('Fnx_PasoHuevo', r'''// v27z: explosión final del huevo como en DotA (FireNova2 y ThunderClap), más grande: anillos a 450 y 850 y
// FireTrapUp sobre los enemigos a 1100 (hasta 24).
function Fnx_Explota takes integer p, real x, real y returns nothing
    local integer j = 0
    local integer n = 0
    local real a
    local unit u
    call DestroyEffect(AddSpecialEffect("war3mapImported\\FireNova2.mdx", x, y))
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\Thunderclap\\ThunderClapCaster.mdl", x, y))
    loop
        exitwhen j >= 16
        if j < 6 then
            set a = I2R(j) * bj_PI / 3.
            call DestroyEffect(AddSpecialEffect("war3mapImported\\FireNova2.mdx", x + 450. * Cos(a), y + 450. * Sin(a)))
        else
            set a = I2R(j - 6) * bj_PI / 5. + bj_PI / 10.
            call DestroyEffect(AddSpecialEffect("war3mapImported\\FireNova2.mdx", x + 850. * Cos(a), y + 850. * Sin(a)))
        endif
        set j = j + 1
    endloop
    call Son_3D("Abilities\\Spells\\Human\\ThunderClap\\ThunderClapCaster.wav", x, y, 127, "SpellsEAX", Player(p))
    call Son_3D("Units\\Human\\Phoenix\\PhoenixBirth.wav", x, y, 120, "SpellsEAX", Player(p))
    if Cop_Enum == null then
        set Cop_Enum = CreateGroup()
    endif
    call GroupEnumUnitsInRange(Cop_Enum, x, y, 1100., null)
    loop
        set u = FirstOfGroup(Cop_Enum)
        exitwhen u == null
        call GroupRemoveUnit(Cop_Enum, u)
        if n < 24 and Fnx_Valido(p, u) then
            set n = n + 1
            call DestroyEffect(AddSpecialEffect("Doodads\\Cinematic\\FireTrapUp\\FireTrapUp.mdl", GetUnitX(u), GetUnitY(u)))
        endif
    endloop
endfunction
''')
cambia_en('Fnx_PasoHuevo', '    local real z = Cop_Z(x, y) + 230.\n', '    local real z = Cop_Z(x, y) + 170.\n')
cambia_en('Fnx_PasoHuevo', '''    set Cop_AFac = Fnx_AFac[i]
    if k >= Fnx_NT[i] then
        call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Other\\\\Doom\\\\DoomDeath.mdl", x, y))
        call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Other\\\\Incinerate\\\\FireLordDeathExplode.mdl", x, y))
        call Cop_Opc()
        set Cop_oAtu = 1.
        call Cop_Area(p, null, 0., x, y, 500., 1500.)
''', '''    set Cop_AFac = Fnx_AFac[i]
    if ModuloInteger(k, 133) == 0 and k < Fnx_NT[i] then
        ''' + SON(r'Abilities\\Spells\\Demon\\RainOfFire\\RainOfFireLoop1.wav', 'x', 'y', 100, 'p') + '''
    endif
    if k >= Fnx_NT[i] then
        call Fnx_Explota(p, x, y)
        call DestroyEffect(Fnx_E[i])
        set Fnx_E[i] = null
        call Fnx_Soltar(Fnx_U2[i], 10)
        set Fnx_U2[i] = null
        call Cop_Opc()
        set Cop_oAtu = 1.
        call Cop_Area(p, null, 0., x, y, 1100., 1500.)
''')
cambia_en('Fnx_PasoHuevo', '<= 1000. * 1000. then', '<= 1400. * 1400. then')
cambia_en('Fnx_PasoHuevo', '                set b = Fnx_Cerca(p, x, y, 900.)\n', '                set b = Fnx_Cerca(p, x, y, 1300.)\n')
cambia_en('Fnx_PasoHuevo', '        set b = Fnx_Azar(p, x, y, 900.)\n', '        set b = Fnx_Azar(p, x, y, 1300.)\n')
cambia_en('Fnx_PasoHuevo', 'RMinBJ(1200., SquareRoot(', 'RMinBJ(1400., SquareRoot(')

# --- W: espíritus FireSpirit_2, sonidos ---
cambia_en('Fnx_PasoEsp', '''        call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Other\\\\Incinerate\\\\FireLordDeathExplode.mdl", GetUnitX(Fnx_U[i]), GetUnitY(Fnx_U[i])))
''', '''        call DestroyEffect(AddSpecialEffect("war3mapImported\\\\Firaga_2.mdx", GetUnitX(Fnx_U[i]), GetUnitY(Fnx_U[i])))
''')
cambia_en('Fnx_W', '''        set Fnx_U[i] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'dumi', Cop_HX + 160. * Cos(Fnx_A[i]), Cop_HY + 160. * Sin(Fnx_A[i]), 0.)
        call SetUnitFlyHeight(Fnx_U[i], 150., 0.)
        call SetUnitAnimationByIndex(Fnx_U[i], 90)
        set Fnx_E[i] = AddSpecialEffectTarget("Abilities\\\\Weapons\\\\PhoenixMissile\\\\Phoenix_Missile.mdl", Fnx_U[i], "origin")
''', '''        // v27z: espíritu de DotA (FireSpirit_2), a la altura del Fénix.
        set Fnx_U[i] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'hFsp', Cop_HX + 160. * Cos(Fnx_A[i]), Cop_HY + 160. * Sin(Fnx_A[i]), 0.)
        call SetUnitFlyHeight(Fnx_U[i], 170., 0.)
''')
cambia_en('Fnx_W', '''    call Fnx_WBoton(p)
''', '''    call DestroyEffect(AddSpecialEffect("war3mapImported\\\\FireNova2.mdx", Cop_HX, Cop_HY))
    ''' + SON(r'Abilities\\Spells\\Human\\FlameStrike\\FlameStrikeBirth1.wav', 'Cop_HX', 'Cop_HY', 95, 'p') + '''
    call Fnx_WBoton(p)
''')
cambia_en('Fnx_WLanzar', '''        set Fnx_Esp[p] = IMaxBJ(0, Fnx_Esp[p] - 1)
''', '''        set Fnx_Esp[p] = IMaxBJ(0, Fnx_Esp[p] - 1)
        ''' + SON(r'Abilities\\Weapons\\PhoenixMissile\\PhoenixAttack.wav', 'x', 'y', 120, 'p') + '''
''')

# --- Q y R: sonidos ---
cambia_en('Fnx_Q', '''    call Fnx_Icaro(p, 0, Cop_HX, Cop_HY, Cop_LA, 1400., 1., 67, 2900., 225.)
''', '''    call Fnx_Icaro(p, 0, Cop_HX, Cop_HY, Cop_LA, 1400., 1., 67, 2900., 225.)
    ''' + SON(r'Abilities\\Spells\\Other\\BreathOfFire\\BreathOfFire1.wav', 'Cop_HX', 'Cop_HY', 120, 'p') + '''
''')
cambia_en('Fnx_R', '''    call Cop_Punto(300., 1500.)
''', '''    call Cop_Punto(300., 1500.)
    ''' + SON(r'Units\\Human\\Phoenix\\PhoenixToEgg.wav', 'Cop_HX', 'Cop_HY', 120, 'p') + '''
''')

# --- el Fénix vuela (Amrf) sin ser volador ---
cambia_en('Game_Cuerpo', '''    set Game_Hero[p]=CreateUnit(Player(p), id, x, y, 270)
''', '''    set Game_Hero[p]=CreateUnit(Player(p), id, x, y, 270)
    // v27z: el Fénix vuela a 150 con el truco de Amrf (sigue siendo unidad de tierra).
    if id == 'hFnx' then
        if UnitAddAbility(Game_Hero[p], 'Amrf') then
            call UnitRemoveAbility(Game_Hero[p], 'Amrf')
        endif
        call SetUnitFlyHeight(Game_Hero[p], 150., 0.)
    endif
''')

# --- precarga ---
cambia('''    // v27x: Fénix.
    call Preload("units\\\\human\\\\phoenix\\\\PhoenixEgg.mdx")
''', '''    // v27x: Fénix. v27z: efectos de DotA.
    call Preload("war3mapImported\\\\OrbFireX.mdx")
    call Preload("war3mapImported\\\\Warmth.mdx")
    call Preload("war3mapImported\\\\PhoenixDown_2.mdx")
    call Preload("war3mapImported\\\\FireSpirit_2.mdx")
    call Preload("war3mapImported\\\\FireNova2.mdx")
    call Preload("war3mapImported\\\\Firaga_2.mdx")
    call Preload("war3mapImported\\\\FireRayTarget.mdx")
    call Preload("war3mapImported\\\\DrainManaLightning.blp")
''')

assert 'PhoenixEgg.mdx' not in src and 'Phoenix_Missile.mdl' not in funcion('Fnx_W') + funcion('Fnx_Bola')
assert '"AFOD"' not in funcion('Fnx_Rayo')
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v27z: j listo')
