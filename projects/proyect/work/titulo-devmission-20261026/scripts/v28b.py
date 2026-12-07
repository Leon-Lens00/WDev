#!/usr/bin/env python3
"""v28b (30/11/2026), sobre v28a. Fénix tras la segunda prueba de Leon.

Leon: "mejoro, el sol aun sale mal [captura] la W termina cuando los proyectiles que orbitan se acaban? cuando
desaparecian aun se podia lanzar W, el danio de la W al impactar debe ser alto como la Q, el modo huevo hay que hacer
mas grande los modelos y efectos".
- Sol y suelo del huevo sobre `dumi` (la pieza de los misiles: tierra + Amrf, su Z es la del terreno + altura, la misma
  que usan los rayos), con los modelos pegados y escalados: sol OrbFireX ×3,5 a 100 de altura (centro ~370, de ahí
  salen los rayos), suelo Warmth + PhoenixDown_2 ×2,5. hFe1/hFw1 (unidades de vuelo) dejan de usarse.
- Efectos grandes del huevo con Fnx_Efe (dumi escalada + efecto pegado): FireNova2 ×3 al nacer; al estallar FireNova2
  ×4 en el centro, ThunderClap ×3 y anillos de FireNova2 ×2.
- W: 2900 en 300 al estallar cada espíritu (como la Q; antes 600).
- Sólo en las variantes con registro (función Reg): estado del botón W, lanzamientos sin espíritu y fin de espíritus.
Uso: v28b.py ENTRADA_V28A.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')
REG = 'function Reg takes string s returns nothing' in src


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


assert 'Fnx_BotPend' in src and 'Fnx_E2' not in src

cambia('\ninteger array Fnx_EspN\n', '\ninteger array Fnx_EspN\n// v28b: efectos pegados al sol y al suelo del huevo.\n'
       'effect array Fnx_E2\neffect array Fnx_E3\n')

# --- dos efectos más por pieza ---
cambia_en('Fnx_Nueva', '    set Fnx_E[i] = null\n', '    set Fnx_E[i] = null\n    set Fnx_E2[i] = null\n    set Fnx_E3[i] = null\n')
cambia_en('Fnx_Quitar', '''    if Fnx_E[i] != null then
        call DestroyEffect(Fnx_E[i])
    endif
''', '''    if Fnx_E[i] != null then
        call DestroyEffect(Fnx_E[i])
    endif
    if Fnx_E2[i] != null then
        call DestroyEffect(Fnx_E2[i])
    endif
    if Fnx_E3[i] != null then
        call DestroyEffect(Fnx_E3[i])
    endif
''')
cambia_en('Fnx_Quitar', '    set Fnx_E[i] = Fnx_E[n]\n', '    set Fnx_E[i] = Fnx_E[n]\n    set Fnx_E2[i] = Fnx_E2[n]\n    set Fnx_E3[i] = Fnx_E3[n]\n')
cambia_en('Fnx_Quitar', '    set Fnx_E[n] = null\n', '    set Fnx_E[n] = null\n    set Fnx_E2[n] = null\n    set Fnx_E3[n] = null\n')

# --- efecto grande: dumi escalada con el efecto pegado ---
antes_funcion('Fnx_Copia', r'''// v28b: efecto escalado (en 1.27b sólo se escala pegado a una unidad): dumi a la altura z, se quita a los k/10 s.
function Fnx_Dumi takes real x, real y, real z, real s returns unit
    local unit u = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'dumi', x, y, 270.)
    call SetUnitX(u, x)
    call SetUnitY(u, y)
    call SetUnitAnimationByIndex(u, 90)
    call SetUnitScale(u, s, s, s)
    call SetUnitFlyHeight(u, z, 0.)
    return u
endfunction
function Fnx_Efe takes string f, real x, real y, real z, real s, integer k returns nothing
    local unit u = Fnx_Dumi(x, y, z, s)
    call DestroyEffect(AddSpecialEffectTarget(f, u, "origin"))
    call Fnx_Soltar(u, k)
    set u = null
endfunction
''')

# --- huevo ---
cambia_en('Fnx_Huevo', '''    set Fnx_U[i] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'hFe1', x, y, 270.)
    // v28a: en el centro exacto y a 150 de altura, como el sol de DotA.
    call SetUnitX(Fnx_U[i], x)
    call SetUnitY(Fnx_U[i], y)
    call SetUnitFlyHeight(Fnx_U[i], 150., 0.)
    call SetUnitAnimation(Fnx_U[i], "birth")
    call QueueUnitAnimation(Fnx_U[i], "stand")
''', '''    // v28b: sol ×3,5 a 100 de altura sobre dumi (antes hFe1 de vuelo, que salía corrido).
    set Fnx_U[i] = Fnx_Dumi(x, y, 100., 3.5)
    set Fnx_E2[i] = AddSpecialEffectTarget("war3mapImported\\\\OrbFireX.mdx", Fnx_U[i], "origin")
''')
cambia_en('Fnx_Huevo', '''    set Fnx_U2[i] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'hFw1', x, y, 270.)
    call SetUnitX(Fnx_U2[i], x)
    call SetUnitY(Fnx_U2[i], y)
    set Fnx_E[i] = AddSpecialEffectTarget("war3mapImported\\\\PhoenixDown_2.mdx", Fnx_U2[i], "origin")
    call DestroyEffect(AddSpecialEffect("war3mapImported\\\\FireNova2.mdx", x, y))
''', '''    set Fnx_U2[i] = Fnx_Dumi(x, y, 0., 2.5)
    set Fnx_E[i] = AddSpecialEffectTarget("war3mapImported\\\\Warmth.mdx", Fnx_U2[i], "origin")
    set Fnx_E3[i] = AddSpecialEffectTarget("war3mapImported\\\\PhoenixDown_2.mdx", Fnx_U2[i], "origin")
    call Fnx_Efe("war3mapImported\\\\FireNova2.mdx", x, y, 0., 3., 20)
''')
cambia_en('Fnx_PasoHuevo', '    local real z = Cop_Z(x, y) + 300.\n', '    local real z = Cop_Z(x, y) + 370.\n')
cambia_en('Fnx_PasoHuevo', '''        call DestroyEffect(Fnx_E[i])
        set Fnx_E[i] = null
''', '''        call DestroyEffect(Fnx_E[i])
        set Fnx_E[i] = null
        call DestroyEffect(Fnx_E2[i])
        set Fnx_E2[i] = null
        call DestroyEffect(Fnx_E3[i])
        set Fnx_E3[i] = null
''')
cambia_en('Fnx_PasoHuevo', '''        call SetUnitAnimation(Fnx_U[i], "death")
        call Fnx_Soltar(Fnx_U[i], 15)
''', '''        call Fnx_Soltar(Fnx_U[i], 15)
''')
cambia_en('Fnx_Explota', '''    call DestroyEffect(AddSpecialEffect("war3mapImported\\\\FireNova2.mdx", x, y))
    call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Human\\\\Thunderclap\\\\ThunderClapCaster.mdl", x, y))
''', '''    // v28b: más grandes (dumi escalada).
    call Fnx_Efe("war3mapImported\\\\FireNova2.mdx", x, y, 0., 4., 20)
    call Fnx_Efe("Abilities\\\\Spells\\\\Human\\\\Thunderclap\\\\ThunderClapCaster.mdl", x, y, 0., 3., 20)
''')
cambia_en('Fnx_Explota', '''            call DestroyEffect(AddSpecialEffect("war3mapImported\\\\FireNova2.mdx", x + 450. * Cos(a), y + 450. * Sin(a)))
''', '''            call Fnx_Efe("war3mapImported\\\\FireNova2.mdx", x + 450. * Cos(a), y + 450. * Sin(a), 0., 2., 20)
''')
cambia_en('Fnx_Explota', '''            call DestroyEffect(AddSpecialEffect("war3mapImported\\\\FireNova2.mdx", x + 850. * Cos(a), y + 850. * Sin(a)))
''', '''            call Fnx_Efe("war3mapImported\\\\FireNova2.mdx", x + 850. * Cos(a), y + 850. * Sin(a), 0., 2., 20)
''')

# --- W: daño como la Q ---
cambia_en('Fnx_PasoBola', '        call Cop_Area(Fnx_P[i], null, 0., x, y, 300., 600.)\n',
          '        // v28b: como la Q (2900), antes 600.\n        call Cop_Area(Fnx_P[i], null, 0., x, y, 300., 2900.)\n')

# --- registro del botón W (sólo variantes con Reg) ---
if REG:
    cambia_en('Fnx_WBoton', '''    call SetPlayerAbilityAvailable(Player(p), 'AFq5', v and Fnx_Esp[p] > 0)
''', '''    call SetPlayerAbilityAvailable(Player(p), 'AFq5', v and Fnx_Esp[p] > 0)
    call Reg("fnx-w p=" + I2S(p) + " esp=" + I2S(Fnx_Esp[p]) + " invocar=" + Reg_B(v and Fnx_Esp[p] == 0) + " lanzar=" + Reg_B(v and Fnx_Esp[p] > 0))
''')
    cambia_en('Fnx_WLanzar', '''    if mejor >= 0 then
''', '''    call Reg("fnx-lanzar p=" + I2S(p) + " esp=" + I2S(Fnx_Esp[p]) + " elegido=" + I2S(mejor))
    if mejor >= 0 then
''')
    cambia_en('Fnx_PasoEsp', '''        set Fnx_Esp[p] = IMaxBJ(0, Fnx_Esp[p] - 1)
''', '''        call Reg("fnx-fin-espiritu p=" + I2S(p) + " k=" + I2S(k) + " vivo=" + Reg_B(h != null and UnitAlive(h)))
        set Fnx_Esp[p] = IMaxBJ(0, Fnx_Esp[p] - 1)
''')
    assert src.index(U('function Reg_B takes')) < src.index(U('function Fnx_WBoton'))

assert "'hFe1'" not in src and "'hFw1'" not in src
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v28b: j listo' + (' (con registro)' if REG else ''))
