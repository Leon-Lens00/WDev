#!/usr/bin/env python3
"""v28q (30/11/2026), sobre v28p. Raising Heart al tamaño del original; pasivas por arma; Plumas con la Q; huevo oculto.

Leon: "si hacemos esa nueva pasiva de kael mas grande y mas area como en el mismo mapa original? a cambio los ataques ya
no tendra posibilidad de activar QWER, a cambio el ataque activara esa nueva pasiva, con eso tendra poca probabilidad con
ataque pero con habilidades tendra la probabilidad actual / la pasiva del fenix, ahora casteara Q en lugar del W, y la
probabilidad de activacion solo sera con ataque de arma, no aplica con danio de poderes / esto mismo para los demas
personajes, activacion de pasiva es solo por ataques de arma y no habilidades, excepto ivan" y "cuando el fenix entra
en modo huevo hay que ocultarlo o reducir su escala a 0 ... y regrese a aparecer al terminar el huevo ... el efecto que
acompana al huevo debe seguirlo al personaje tambien".

- Raising Heart con las medidas de TwilightsEve-Solo (h03U/h045/h044 y h049/h03V): Starlight con círculo ×3,4, esfera
  que crece hasta ×10, resplandor ×6 y rayo OrbitalRay ×7 a velocidad 20 %; daño en 400 a lo largo de 3000. Excellion con
  círculo ×2,5 y rayo ×5 a velocidad 60 %; daño en 300 a lo largo de 2000. RhRayo ya trae las medidas del original
  (modelos_v28q.cjs).
- Ivan: el disparo ya no lanza Q/W/E/R (fuera Ivn_Proc); al acertar, 25 % de las veces que salta la Chispa, Raising
  Heart (mismas tiradas 40 %/70 % y recargas 8 s/3 s). Con técnicas sigue igual.
- Plumas ardientes: sólo los disparos marcan (fuera de Cop_Area); con 3, un Icarus Dive (Q) hacia el enemigo, uno cada
  2 s como mucho.
- Cairne, Réplica: ya no sale con las técnicas; sale con el disparo (en Prc_Golpe, junto a la Marca).
- Renacer: el Fénix queda a escala 0 durante el huevo y vuelve a 0,75 (su usca) al acabar; el huevo ya le seguía.
Uso: v28q.py ENTRADA_V28P.j SALIDA.j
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



def reemplaza(nombre, texto):
    global src
    f = funcion(nombre)
    assert src.count(f) == 1
    src = src.replace(f, U(texto) + '\n')


assert 'Ivh_Tick' in src and 'Fnr_U' not in src
cambia('\nreal array Fnr_Fin\n', '\nreal array Fnr_Fin\n// v28q: Fénix escondido durante Renacer.\nunit array Fnr_U\n')

# ---------------------------------------------------------------- Raising Heart con las medidas del original
reemplaza('Ivh_Rayo', r'''// Rayo de (bx, by) hacia ang a altura z: escala s del modelo (1672·s de largo), velocidad ts; daño en r a lo largo de lg.
// v28q: medidas de TwilightsEve (antes RhRayo de 1000 a escala 1 y el daño a lo largo del modelo).
function Ivh_Rayo takes integer i, real bx, real by, real z, real s, real ts, real lg, real r, real dano returns nothing
    local integer p = Ivh_P[i]
    local real a = Ivh_A[i]
    set Ivh_U4[i] = Ivh_Dumi(bx, by, z, s, a)
    call SetUnitTimeScale(Ivh_U4[i], ts)
    set Ivh_E4[i] = AddSpecialEffectTarget("war3mapImported\\RhRayo.mdx", Ivh_U4[i], "origin")
    call Son_3D("Abilities\\Spells\\Orc\\LightningBolt\\LightningBolt.wav", bx, by, 120, "SpellsEAX", Player(p))
    call Cop_Opc()
    set Cop_oSeg = true
    set Cop_oX2 = bx + lg * Cos(a)
    set Cop_oY2 = by + lg * Sin(a)
    call Cop_Area(p, null, a, bx, by, r, dano)
    call Cop_Opc()
endfunction''')
reemplaza('Ivh_Tick', r'''function Ivh_Tick takes nothing returns nothing
    local integer i = Ivh_N - 1
    local integer k
    local real a
    local real x
    local real y
    local real s
    local boolean fin
    loop
        exitwhen i < 0
        set k = Ivh_K[i] + 1
        set Ivh_K[i] = k
        set a = Ivh_A[i]
        set x = Ivh_X[i]
        set y = Ivh_Y[i]
        set fin = false
        set Cop_Fac = Ivh_Fac[i]
        set Cop_AFac = Ivh_AFac[i]
        if Ivh_T[i] == 1 then
            // Excellion Buster (v28q, como el original): rayo ×5 a 60 % a los 0,25 s; 350 en 300 a lo largo de 2000.
            if k == 5 then
                call Ivh_Rayo(i, x + 30. * Cos(a), y + 30. * Sin(a), 180., 5., 0.6, 2000., 300., 350.)
            elseif k == 25 then
                call Ivh_Soltar(Ivh_U4[i], Ivh_E4[i])
                set Ivh_U4[i] = null
                set Ivh_E4[i] = null
            elseif k >= 30 then
                set fin = true
            endif
        else
            // Starlight Breaker (v28q, como el original): la esfera crece 3 s hasta ×10, resplandor ×6, rayo ×7 a 20 %;
            // 1000 en 400 a lo largo de 3000.
            if k < 60 then
                set s = 1. + 9. * I2R(k) / 60.
                call SetUnitScale(Ivh_U3[i], s, s, s)
                if ModuloInteger(k, 20) == 1 then
                    call Fnx_Efe("Abilities\\Spells\\Items\\VampiricPotion\\VampPotionCaster.mdl", x, y, 0., 6., 20)
                endif
            elseif k == 60 then
                call Ivh_Soltar(Ivh_U3[i], Ivh_E3[i])
                set Ivh_U3[i] = null
                set Ivh_E3[i] = null
                call Fnx_Efe("Abilities\\Spells\\Human\\Thunderclap\\ThunderClapCaster.mdl", x + 150. * Cos(a), y + 150. * Sin(a), 0., 2.5, 20)
                call Son_3D("Abilities\\Spells\\Human\\MassTeleport\\MassTeleportTarget.wav", x, y, 120, "SpellsEAX", Player(Ivh_P[i]))
                call Ivh_Rayo(i, x + 100. * Cos(a), y + 100. * Sin(a), 250., 7., 0.2, 3000., 400., 1000.)
            elseif k == 90 then
                call Ivh_Soltar(Ivh_U4[i], Ivh_E4[i])
                set Ivh_U4[i] = null
                set Ivh_E4[i] = null
            elseif k >= 100 then
                set fin = true
            endif
        endif
        if fin then
            call Ivh_Quitar(i)
        endif
        set i = i - 1
    endloop
    set Cop_Fac = 1.
    set Cop_AFac = 1.
    if Ivh_N <= 0 then
        set Ivh_N = 0
        call PauseTimer(Ivh_Reloj)
    endif
endfunction''')
cambia_en('Ivh_Nuevo', r'''        call Cop_Gesto(p, 'hCpI', "spell channel", 150)
        set Ivh_U1[i] = Ivh_Dumi(x, y, 5., 3.4, a)
        set Ivh_U2[i] = Ivh_Dumi(x + 90. * Cos(a), y + 90. * Sin(a), 140., 2., a)
        set Ivh_U3[i] = Ivh_Dumi(x + 150. * Cos(a), y + 150. * Sin(a), 140., 1., a)
''', r'''        // v28q: medidas del original (círculo ×3,4 a 100 delante; la esfera en su centro).
        call Cop_Gesto(p, 'hCpI', "spell channel", 167)
        set Ivh_U1[i] = Ivh_Dumi(x, y, 5., 3.4, a)
        set Ivh_U2[i] = Ivh_Dumi(x + 100. * Cos(a), y + 100. * Sin(a), 250., 3.4, a)
        set Ivh_U3[i] = Ivh_Dumi(x + 110. * Cos(a), y + 110. * Sin(a), 250., 1., a)
''')
cambia_en('Ivh_Nuevo', r'''        set Ivh_U1[i] = Ivh_Dumi(x, y, 5., 1.6, a)
        set Ivh_U2[i] = Ivh_Dumi(x + 70. * Cos(a), y + 70. * Sin(a), 120., 1.1, a)
''', r'''        // v28q: círculo ×2,5 a 30 delante, como el original.
        set Ivh_U1[i] = Ivh_Dumi(x, y, 5., 2.5, a)
        set Ivh_U2[i] = Ivh_Dumi(x + 30. * Cos(a), y + 30. * Sin(a), 180., 2.5, a)
''')

# ---------------------------------------------------------------- pasivas sólo por arma
cambia_en('Prc_Golpe', '''        // v27l: y a veces una de sus técnicas.
        call Ivn_Proc(p, Prc_T)
''', '''        // v28q: el disparo ya no lanza Q/W/E/R (Ivn_Proc); a veces Raising Heart hacia el blanco.
        if GetRandomInt(1, 100) <= 25 then
            set px = Cop_PX
            set py = Cop_PY
            set Cop_PX = GetUnitX(Prc_T)
            set Cop_PY = GetUnitY(Prc_T)
            call Ivn_Corazon(p)
            set Cop_PX = px
            set Cop_PY = py
        endif
''')
cambia_en('Prc_Golpe', '''    local real c
''', '''    local real c
    local real px
    local real py
''')
cambia_en('Prc_Golpe', '''        call Cop_MarcaHacer(p)
        set Cop_Fac = 1.
        set Cop_AFac = 1.
''', '''        call Cop_MarcaHacer(p)
        set Cop_Fac = 1.
        set Cop_AFac = 1.
        // v28q: Réplica sale con el disparo (antes con cada técnica).
        call Cop_Replica(p, GetUnitX(Prc_T), GetUnitY(Prc_T))
''')
# Quitar las llamadas de las técnicas (todas salvo la nueva de Prc_Golpe).
partes = src.split('\n')
fuera = 0
dentro_prc = False
for k, l in enumerate(partes):
    if l.startswith('function '):
        dentro_prc = l.startswith('function Prc_Golpe ')
    if l.strip().startswith('call Cop_Replica(') and not dentro_prc:
        partes[k] = l[:len(l) - len(l.lstrip())] + U('// v28q: Réplica sólo con el disparo (Prc_Golpe).')
        fuera += 1
assert fuera == 6, fuera
src = '\n'.join(partes)

cambia_en('Cop_Area', '''                // v28p: Plumas ardientes.
                call Fpl_Marca(p, u)
''', '')
cambia_en('Fpl_Tick', '''                set Fpl_Cd[p] = ahora + 1.5
                set Fpl_L[i] = false
                set Fpl_C[i] = 0
                set Cop_Fac = Tec_FacAb(p, 'AFqP')
                call Fnx_Bola(p, 0, GetUnitX(h), GetUnitY(h), GetUnitX(u), GetUnitY(u))
''', r'''                // v28q: un Icarus Dive (Q) hacia el enemigo (antes un espíritu de W), uno cada 2 s como mucho.
                set Fpl_Cd[p] = ahora + 2.
                set Fpl_L[i] = false
                set Fpl_C[i] = 0
                set Cop_Fac = Tec_FacAb(p, 'AFqP')
                set d = SquareRoot((GetUnitX(u) - GetUnitX(h)) * (GetUnitX(u) - GetUnitX(h)) + (GetUnitY(u) - GetUnitY(h)) * (GetUnitY(u) - GetUnitY(h)))
                call Fnx_Icaro(p, 2, GetUnitX(h), GetUnitY(h), Atan2(GetUnitY(u) - GetUnitY(h), GetUnitX(u) - GetUnitX(h)), RMaxBJ(300., RMinBJ(1400., d + 100.)), 2. * I2R(GetRandomInt(0, 1)) - 1., 50, 600., 225.)
                call Son_3D("Abilities\\Spells\\Other\\BreathOfFire\\BreathOfFire1.wav", GetUnitX(h), GetUnitY(h), 120, "SpellsEAX", Player(p))
''')

# ---------------------------------------------------------------- Renacer: Fénix oculto
cambia_en('Fnx_Renacer', '''    call SetUnitInvulnerable(h, true)
''', '''    call SetUnitInvulnerable(h, true)
    // v28q: el Fénix no se ve dentro del huevo (vuelve a 0,75 al acabar).
    call SetUnitScale(h, 0., 0., 0.)
    set Fnr_U[p] = h
''')
VUELVE = '''            if Fnr_U[p] != null then
                call SetUnitScale(Fnr_U[p], 0.75, 0.75, 0.75)
                set Fnr_U[p] = null
            endif
'''
cambia_en('Fnx_PasoHuevo', '''            set Fnr_On[p] = false
''', '''            set Fnr_On[p] = false
            // v28q: vuelve a verse.
''' + VUELVE)
cambia_en('Gua_Tick', '''                set Fnr_On[p] = false
                call SetUnitInvulnerable(h, Ronda_Descanso)
''', '''                set Fnr_On[p] = false
                call SetUnitInvulnerable(h, Ronda_Descanso)
''' + VUELVE.replace('            ', '                '))

# ---------------------------------------------------------------- textos
cambia("set Cua_Des[93] = \"Pasiva: tus golpes queman; con 3|nquemaduras sale un espíritu de W.\"",
       "set Cua_Des[93] = \"Pasiva: tus disparos queman; con 3|nquemaduras sale un Icarus Dive.\"")
cambia("set Cua_Des[104] = \"Pasiva: al lanzar técnicas, a veces|nStarlight o Excellion Buster.\"",
       "set Cua_Des[104] = \"Pasiva: técnicas y, menos, disparos:|nStarlight o Excellion Buster.\"")
datos = ['    // v28q: pasivas sólo por disparo (salvo Raising Heart, también con técnicas).\n']


def textos(x, nombre, lineas):
    assert len(lineas) == 8 and all(len(l.replace('|cff808080', '').replace('|r', '')) <= 42 for l in lineas), lineas
    if nombre:
        datos.append('    set Hab_Nom[%d] = "%s"\n' % (x, nombre))
    for k, l in enumerate(lineas):
        datos.append('    set Hab_L[%d] = "%s"\n' % (x * 8 + k, l))


textos(106, None, [
    'Al acertar con el arma, un rayo cae', 'sobre el enemigo con más vida y salta', 'a otros. A veces el disparo activa',
    'también Raising Heart.', '', '', '', '|cff808080Como mucho una vez cada 2 s.|r'])
textos(104, None, [
    'Al lanzar Q, W, E o R (y a veces al', 'acertar con el arma): una copia carga',
    '3 s Starlight Breaker, un rayo enorme', 'en línea recta. Si no, a menudo lanza', 'Excellion Buster, más corto, al momento.',
    'Starlight como mucho cada 8 s y', 'Excellion cada 3 s.', '|cff808080Pasiva, sin maná.|r'])
textos(93, None, [
    'Tus disparos queman al enemigo: se', 'acumula hasta 3 veces y cada una quema', 'cada segundo 3 s. Al llegar a 3, una',
    'copia del Fénix sale en Icarus Dive', 'hacia ese enemigo. Las técnicas no', 'queman.', '',
    '|cff808080Un Icarus Dive cada 2 s como mucho.|r'])
textos(94, None, [
    'Al bajar del 25 % de vida, el Fénix se', 'esconde en un huevo 5 s: invulnerable,', 'sigue disparando y lanzando técnicas.',
    'El huevo lanza 2 rayos, fénix y', 'espíritus como la R, a la mitad; al', 'final estalla y renace con vida llena.',
    '', '|cff808080Cada 60 s; si cae, se recarga.|r'])
textos(77, None, [
    'Al acertar con el arma, a veces (con la', 'Marca) aturde 1 s a los enemigos a 250', 'de Cairne y 0,75 s a los de 250 del',
    'blanco. Las técnicas ya no la activan.', '', '', '', ''])
cambia_en('Hab_Datos', '''    set Hab_NomW[3] = 87.0
''', '''    set Hab_NomW[3] = 87.0
''' + ''.join(datos))

assert 'Ivn_Proc(p, Prc_T)' not in src
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v28q: j listo')
