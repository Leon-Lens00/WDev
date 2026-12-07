#!/usr/bin/env python3
"""v28n (30/11/2026), sobre v28m. La R de Ivan trae de vuelta su planeta.

Leon: "ahora la R de ivan trae de vuelta su planeta, esta aparecera en el mismo area de cast y crecera, saliendo esos
mismos efectos de explosion del planeta como esta en la animacion original, para luego explotar al terminar el tiempo".
- Planeta (hIv4, earthLOW: esfera de radio ~105 a escala 1, apoyada en z 4-214) en el punto de la R desde el paso 10.
  Radio 0,3 del área (120 → 390 a 1300), con un crecimiento inicial de 2,5 s desde el 10 %; flota a 0,25 de su radio.
- Del planeta salen las explosiones de la animación original (Ivan_Eve: NuclearExplosion hIv5, DoomDeath hIv6,
  ExplosionBIG hIv7, a la escala que tenían frente al planeta ×3: 0,2 / 0,55 / 1,1 de la escala del planeta):
  pequeñas (×0,6) cada 0,6 s en su superficie (pasos 25-82) y la secuencia grande del original (pasos 85, 90, 94 y 97)
  en su cara delantera, en lugar de en el suelo.
- Al terminar (paso 100) el planeta estalla: DoomDeath y ExplosionBIG a su altura y se quita; siguen las ondas, piezas y
  el daño de v28m.
Uso: v28n.py ENTRADA_V28M.j SALIDA.j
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


assert 'Cop_FrenarArea' in src and 'Ivo_Pla' not in src

cambia('\nunit array Ivo_Sig\n', '\nunit array Ivo_Sig\n// v28n: el planeta de la R.\nunit array Ivo_Pla\n')

antes_funcion('Ivn_OcasoFin', r'''// v28n: pieza de la R a una altura (Amrf para poder elevar también las de tierra).
function Ivn_PiezaZ takes integer id, real x, real y, real z, real ts, integer k, real s returns nothing
    local integer n = Ivn_N
    call Ivn_PiezaE(id, x, y, ts, k, s)
    if Ivn_N > n then
        call SetUnitX(Ivn_U[n], x)
        call SetUnitY(Ivn_U[n], y)
        if UnitAddAbility(Ivn_U[n], 'Amrf') then
            call UnitRemoveAbility(Ivn_U[n], 'Amrf')
        endif
        call SetUnitFlyHeight(Ivn_U[n], z, 0.)
    endif
endfunction
// v28n: radio del planeta en el paso k para un área r: 0,3 del área, creciendo del 10 % al 100 % entre los pasos 10 y 35.
function Ivn_PlanetaR takes real r, integer k returns real
    return 0.3 * r * (0.1 + 0.9 * RMinBJ(1., I2R(k - 10) / 25.))
endfunction
// v28n: escala (radio ~105 del modelo a escala 1) y altura (flota a 0,25 del radio) del planeta.
function Ivn_PlanetaTam takes integer s, real rp returns nothing
    if Ivo_Pla[s] != null then
        call SetUnitScale(Ivo_Pla[s], rp / 105., rp / 105., rp / 105.)
        call SetUnitFlyHeight(Ivo_Pla[s], 0.25 * rp, 0.)
    endif
endfunction
''')

# --- fin: el planeta estalla ---
cambia_en('Ivn_OcasoFin', '''    call Ivn_PiezaE('hIv5', x, y, 1., 40, 0.6 * g)
''', '''    // v28n: el planeta estalla a su altura (centro a 1,29 de su radio) y se quita.
    local real rp = 0.3 * 1300. * Ivo_AFac[s]
    local real ps = rp / 105.
    call Ivn_PiezaZ('hIv6', x, y, 1.29 * rp, 0.6, 20, 0.8 * ps)
    call Ivn_PiezaZ('hIv7', x, y, 1.29 * rp, 0.5, 30, 1.1 * ps)
    if Ivo_Pla[s] != null then
        call RemoveUnit(Ivo_Pla[s])
        set Ivo_Pla[s] = null
    endif
    call Ivn_PiezaE('hIv5', x, y, 1., 40, 0.6 * g)
''')
# los locals deben ir antes de la primera sentencia: la nueva declaración sube con las demás
f = funcion('Ivn_OcasoFin')
lin = f.split('\n')
dec = [l for l in lin if l.startswith('    local real rp') or l.startswith('    local real ps')]
assert len(dec) == 2
resto = [l for l in lin if l not in dec]
k = max(i for i, l in enumerate(resto) if l.startswith('    local '))
src = src.replace(f, '\n'.join(resto[:k + 1] + dec + resto[k + 1:]))

# --- paso: aparece, crece y suelta explosiones ---
cambia_en('Ivn_OcasoPaso', '''    local real g = SquareRoot(r / 580.)
''', '''    local real g = SquareRoot(r / 580.)
    // v28n: planeta (radio rp, escala ps, centro a la altura zc).
    local real rp = Ivn_PlanetaR(r, k)
    local real ps = rp / 105.
    local real zc = 1.29 * rp
    local integer id
''')
cambia_en('Ivn_OcasoPaso', '''    if k == 50 or k == 80 then
''', '''    if k == 10 then
        set Ivo_Pla[s] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'hIv4', x, y, 270.)
        call SetUnitX(Ivo_Pla[s], x)
        call SetUnitY(Ivo_Pla[s], y)
        if UnitAddAbility(Ivo_Pla[s], 'Amrf') then
            call UnitRemoveAbility(Ivo_Pla[s], 'Amrf')
        endif
        call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Human\\\\MassTeleport\\\\MassTeleportTarget.mdl", x, y))
    endif
    if k >= 10 then
        call Ivn_PlanetaTam(s, rp)
    endif
    // v28n: explosiones pequeñas en la superficie del planeta, por turnos NuclearExplosion, DoomDeath, ExplosionBIG.
    if k >= 25 and k <= 82 and ModuloInteger(k - 25, 6) == 0 then
        set n = ModuloInteger((k - 25) / 6, 3)
        set a = GetRandomReal(0., 2. * bj_PI)
        set d = GetRandomReal(0.3, 0.7) * rp
        if n == 0 then
            call Ivn_PiezaZ('hIv5', x + d * Cos(a), y + d * Sin(a), zc + 0.5 * rp, 0.6, 30, 0.12 * ps)
        elseif n == 1 then
            call Ivn_PiezaZ('hIv6', x + d * Cos(a), y + d * Sin(a), zc + 0.5 * rp, 0.8, 15, 0.33 * ps)
        else
            call Ivn_PiezaZ('hIv7', x + d * Cos(a), y + d * Sin(a), zc + 0.5 * rp, 0.6, 30, 0.66 * ps)
        endif
    endif
    if k == 50 or k == 80 then
''')
# la secuencia grande del original, en la cara delantera del planeta (como rx, ry = planeta - (144, 96) a escala 3)
for viejo, nuevo in [
        ("        call Ivn_PiezaE('hIv5', x, y, 0.4, 30, 0.6 * g)\n",
         "        call Ivn_PiezaZ('hIv5', x - 0.45 * rp, y - 0.3 * rp, zc, 0.4, 30, 0.2 * ps)\n"),
        ("        call Ivn_PiezaE('hIv6', x, y, 0.6, 15, 1.65 * g)\n",
         "        call Ivn_PiezaZ('hIv6', x - 0.45 * rp, y - 0.3 * rp, zc, 0.6, 15, 0.55 * ps)\n"),
        ("        call Ivn_PiezaE('hIv7', x, y, 0.4, 30, 3.3 * g)\n",
         "        call Ivn_PiezaZ('hIv7', x - 0.45 * rp, y - 0.3 * rp, zc, 0.4, 30, 1.1 * ps)\n"),
        ("        call Ivn_PiezaE('hIv5', x, y, 1., 30, 0.6 * g)\n",
         "        call Ivn_PiezaZ('hIv5', x - 0.45 * rp, y - 0.3 * rp, zc, 1., 30, 0.2 * ps)\n")]:
    cambia_en('Ivn_OcasoPaso', viejo, nuevo)

f = funcion('Ivn_OcasoPaso')
assert "'hIv5', x, y" not in f and f.count('Ivn_PiezaZ(') == 7
assert src.index(U('function Ivn_PiezaZ takes')) < src.index(U('function Ivn_OcasoFin takes')) < src.index(U('function Ivn_OcasoPaso takes'))
assert src.index(U('function Ivn_PiezaE takes')) < src.index(U('function Ivn_PiezaZ takes'))
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v28n: j listo')
