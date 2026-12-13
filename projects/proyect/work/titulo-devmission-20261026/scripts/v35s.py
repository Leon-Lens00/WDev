#!/usr/bin/env python3
"""v35s (11/12/2026), sobre v35r (y v35r-8, -pistas, -lan). Leon: en multijugador 3 R a la vez dieron mucho lag;
revisar los efectos de los poderes y optimizarlos.
- Fénix: la explosión (ondas FireNova2 y ThunderClap) sólo al terminar el huevo (Fnx_Explota). La W, la Q, la E, el
  principio del huevo, Renacer y los extras por nivel usan el impacto Firaga_2. La W ya no saca la bomba hFn1 ni el rayo
  del cielo (sigue quemando el suelo 3 s sin efecto); el rayo del cielo sólo en los espíritus que lanza el huevo
  (Fnx_DeR). El huevo ya no tiende rayos a los enemigos (sigue quemándolos). Espíritus de la W sin enemigos a 1800:
  estallan donde están en lugar de desaparecer.
- Shinigami: modelo de área de la W y de la R al 60 % (y sus AnimateDead/DeathPact).
- Lob: R al 65 % (sello, suelo, luna, nubes, gotas, lobos y golpe final).
- Ivan: R al 60 % (planeta, sello, ondas y piezas).
- Pod_RVivas: R en curso de todos los jugadores (12 s cada una). Con 2 o más, Pod_Ligero: el huevo lanza la mitad, Lob
  la mitad de gotas y 8 lobos, Ivan la mitad de destellos, Shinigami sin las 12 bocanadas.
Uso: v35s.py IN.j OUT.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v35r:' in src and 'v35s' not in src and 'Pod_RVivas' not in src and len(sys.argv) == 3


def r(a, b, n=1):
    global src
    a = a.encode('utf-8').decode('latin-1')
    b = b.encode('utf-8').decode('latin-1')
    assert src.count(a) == n, (src.count(a), a[:120])
    src = src.replace(a, b)


NOVA = r'war3mapImported\\FireNova2.mdx'
FIRA = r'war3mapImported\\Firaga_2.mdx'

# --- globales ---
a = 'boolean JefePres_T= false\n'
r(a, a + '''// v35s: R en curso de todos los jugadores y espíritus de W lanzados por el huevo (con rayo del cielo).
integer Pod_RVivas= 0
boolean array Fnx_DeR
''')

# --- contador de R y modo ligero, antes de los personajes ---
a = 'function Ivn_Tier takes'
r(a, '''// v35s: R en curso (12 s cada una); con 2 o más, efectos de relleno a la mitad.
function Pod_Ligero takes nothing returns boolean
    return Pod_RVivas >= 2
endfunction
function Pod_RFin takes nothing returns nothing
    set Pod_RVivas = IMaxBJ(0, Pod_RVivas - 1)
    call DestroyTimer(GetExpiredTimer())
endfunction
function Pod_RIni takes nothing returns nothing
    set Pod_RVivas = Pod_RVivas + 1
    call TimerStart(CreateTimer(), 12., false, function Pod_RFin)
endfunction
''' + a)
a = '''    call Tec_Extra(p, a, xi, hx, hy, x, y, m)
    if carga and k == 3 then'''
r(a, '''    call Tec_Extra(p, a, xi, hx, hy, x, y, m)
    if k == 3 then
        call Pod_RIni()
    endif
    if carga and k == 3 then''')

# --- Fénix: lista con Fnx_DeR ---
r('''    set Fnx_U[i] = null
    set Fnx_U2[i] = null
    set Fnx_B[i] = null
    set Fnx_E[i] = null
''', '''    set Fnx_DeR[i] = false
    set Fnx_U[i] = null
    set Fnx_U2[i] = null
    set Fnx_B[i] = null
    set Fnx_E[i] = null
''')
r('''    set Fnx_Rad[i] = Fnx_Rad[n]
''', '''    set Fnx_Rad[i] = Fnx_Rad[n]
    set Fnx_DeR[i] = Fnx_DeR[n]
''')

# --- Fénix: impacto de los espíritus (W, E y huevo) sin explosión ni bomba; rayo del cielo sólo del huevo ---
r(f'''            call Fnx_Efe("{NOVA}", x, y, 0., 300. * Fnx_AFac[i] / 350., 15)
            call Cop_Area(Fnx_P[i], null, 0., x, y, 300., 300.)''', '''            call Cop_Area(Fnx_P[i], null, 0., x, y, 300., 300.)''')
r('''        call Ivn_Pieza('hFn1', x, y, 1., 30)
''', '')
a = src[src.index(f'            call Fnx_Efe("{NOVA}", x, y, 0., 1000. * Fnx_AFac[i] / 350., 20)'):]
a = a[:a.index('            call Son_3D("Abilities\\\\Spells\\\\Human\\\\ThunderClap\\\\ThunderClapCaster.wav", x, y, 120')]
assert a.count('\n') == 8, a
r(a, f'''            call Fnx_Efe("{FIRA}", x, y, 0., 2.5, 15)
''')
a = src[src.index(f'            call Fnx_Efe("{NOVA}", x, y, 0., 750. * Fnx_AFac[i] / 350., 15)'):]
a = a[:a.index('            call Cop_Area(Fnx_P[i], null, 0., x, y, 750., 500.)')]
assert a.count('\n') == 7, a
r(a, f'''            call Fnx_Efe("{FIRA}", x, y, 0., 1.6, 15)
''')
r('''        call Fnx_CieloRayos(i, x, y, z)
        call Son_3D("Sound\\\\Buildings\\\\Fire\\\\OrcHumanLargeBuildingFire1.wav"''', '''        if Fnx_DeR[i] then
            call Fnx_CieloRayos(i, x, y, z)
        endif
        call Son_3D("Sound\\\\Buildings\\\\Fire\\\\OrcHumanLargeBuildingFire1.wav"''')
r('''    if ModuloInteger(k, 7) == 0 then
        call DestroyEffect(AddSpecialEffect("war3mapImported\\\\FireRayTarget.mdx", x, y))''', '''    if ModuloInteger(k, 7) == 0 and Fnx_DeR[i] then
        call DestroyEffect(AddSpecialEffect("war3mapImported\\\\FireRayTarget.mdx", x, y))''')

# --- Fénix: otras ondas pasan al impacto Firaga_2 ---
r(f'''            call Fnx_Efe("{NOVA}", GetUnitX(u), GetUnitY(u), 0., Fnx_Rad[i] * Fnx_AFac[i] / 350., 15)''',
  f'''            call DestroyEffect(AddSpecialEffect("{FIRA}", GetUnitX(u), GetUnitY(u)))''')
r(f'''        call DestroyEffect(AddSpecialEffect("{NOVA}", GetUnitX(Fnx_U[i]), GetUnitY(Fnx_U[i])))
        call DestroyEffect(AddSpecialEffect("{NOVA}", GetUnitX(Fnx_U2[i]), GetUnitY(Fnx_U2[i])))''',
  f'''        call DestroyEffect(AddSpecialEffect("{FIRA}", GetUnitX(Fnx_U[i]), GetUnitY(Fnx_U[i])))
        call DestroyEffect(AddSpecialEffect("{FIRA}", GetUnitX(Fnx_U2[i]), GetUnitY(Fnx_U2[i])))''')
r(f'''    call DestroyEffect(AddSpecialEffect("{NOVA}", Cop_HX, Cop_HY))''',
  f'''    call DestroyEffect(AddSpecialEffect("{FIRA}", Cop_HX, Cop_HY))''')
r(f'''    call Fnx_Efe("{NOVA}", x, y, 0., 3., 20)
''', '')
r(f'''    call Fnx_Efe("{NOVA}", x, y, 0., 1.5, 20)''', f'''    call DestroyEffect(AddSpecialEffect("{FIRA}", x, y))''')
r(f'''0., 0., "{NOVA}")''', f'''0., 0., "{FIRA}")''', 3)
r(f'''1., 0., "{NOVA}")''', f'''1., 0., "{FIRA}")''')

# --- Fénix: el huevo sin rayos a los enemigos; espíritus del huevo con rayo del cielo; mitad en modo ligero ---
r('''                if Fnx_HL[i * 4 + j] == null then
                    set Fnx_HL[i * 4 + j] = Fnx_Rayo(x, y, z, GetUnitX(b), GetUnitY(b), Fnx_ZU(b))
                endif
''', '')
r('''    if k >= 30 and ModuloInteger(k - 30, 20 + 20 * Fnx_M[i]) == 0 then''',
  '''    if k >= 30 and ModuloInteger(k - 30, (20 + 20 * Fnx_M[i]) * (1 + IMinBJ(1, Pod_RVivas / 2))) == 0 then''')
r('''                if GetRandomInt(1, 4) == 1 then
                    set j = Fnx_Cnt
                    call Fnx_Bola(p, 2, x, y, GetUnitX(b), GetUnitY(b))
                    if Fnx_Cnt > j then
                        call Esc_Pon(Fnx_U[j], 4.5, 4.5, 4.5)
                    endif
                else
                    call Fnx_Bola(p, 0, x, y, GetUnitX(b), GetUnitY(b))
                endif
            endif''', '''                set j = Fnx_Cnt
                if GetRandomInt(1, 4) == 1 then
                    call Fnx_Bola(p, 2, x, y, GetUnitX(b), GetUnitY(b))
                    if Fnx_Cnt > j then
                        call Esc_Pon(Fnx_U[j], 4.5, 4.5, 4.5)
                    endif
                else
                    call Fnx_Bola(p, 0, x, y, GetUnitX(b), GetUnitY(b))
                endif
                if Fnx_Cnt > j then
                    set Fnx_DeR[j] = true
                endif
            endif''')

# --- Fénix: W sin enemigos cerca, estallan donde están ---
r('''        call GroupEnumUnitsInRange(Fnx_GW, GetUnitX(h), GetUnitY(h), 1500., null)''',
  '''        call GroupEnumUnitsInRange(Fnx_GW, GetUnitX(h), GetUnitY(h), 1800., null)''')
r(f'''            if j == 0 then
                call DestroyEffect(AddSpecialEffect("{FIRA}", x, y))
                call Fnx_Quitar(i)
            else''', f'''            if j == 0 then
                // v35s: sin enemigos, el espíritu cae y estalla donde está.
                if Fnx_M[i] == 1 then
                    set Fnx_M[i] = 2
                else
                    set Fnx_M[i] = 0
                endif
                set Fnx_T[i] = 2
                set Fnx_K[i] = 0
                set Fnx_Fase[i] = 0
                set Fnx_SX[i] = x
                set Fnx_SY[i] = y
                set Fnx_TX[i] = x
                set Fnx_TY[i] = y
                set Fnx_NT[i] = 8
                set Fnx_Fac[i] = Fnx_WFac[p]
                set Fnx_AFac[i] = Fnx_WAFac[p]
            else''')

# --- Shinigami: W y R al 60 % ---
r('''750. * Cop_AFac / 165.''', '''750. * Cop_AFac / 275.''')
r(r'''        call Fnx_Efe("Abilities\\Spells\\Undead\\AnimateDead\\AnimateDeadTarget.mdl", Cop_PX, Cop_PY, 0., 2., 20)''',
  r'''        call Fnx_Efe("Abilities\\Spells\\Undead\\AnimateDead\\AnimateDeadTarget.mdl", Cop_PX, Cop_PY, 0., 1.2, 20)''')
r(r'''AnimateDeadTarget.mdl", x, y, 0., r / 400., 20)''', r'''AnimateDeadTarget.mdl", x, y, 0., r / 670., 20)''', 2)
r(r'''DeathPactTarget.mdl", x, y, 0., r / 300., 20)''', r'''DeathPactTarget.mdl", x, y, 0., r / 500., 20)''')
r('''r / 140., 1., 255''', '''r / 235., 1., 255''')
r('''            if k == 10 then
                call Fnx_Efe("Abilities\\\\Spells\\\\Undead\\\\AnimateDead\\\\AnimateDeadTarget.mdl", jx, jy, 0., 1.2, 20)''',
  '''            if k == 10 and not Pod_Ligero() then
                call Fnx_Efe("Abilities\\\\Spells\\\\Undead\\\\AnimateDead\\\\AnimateDeadTarget.mdl", jx, jy, 0., 0.8, 20)''')

# --- Lob: R al 65 % ---
r('''set a = 1750. * Cop_AFac / 320.''', '''set a = 1750. * Cop_AFac / 490.''')
r('''Fnx_Dumi(Cop_PX, Cop_PY, 0., 7. * Cop_AFac)''', '''Fnx_Dumi(Cop_PX, Cop_PY, 0., 4.5 * Cop_AFac)''')
r('''set e = 3. * I2R(k) / 30.''', '''set e = 2. * I2R(k) / 30.''')
r('''        set s = 4. * afac''', '''        set s = 2.6 * afac''')
r("""'hLk5', x, y, z, 270., 2.5 * afac""", """'hLk5', x, y, z, 270., 1.6 * afac""")
r("""'hLk2', cx, cy, 0., a * bj_RADTODEG, 2.25 * afac, 1.8""", """'hLk2', cx, cy, 0., a * bj_RADTODEG, 1.5 * afac, 1.8""")
r('''        call Lob_Garra(cx, cy, 45., 4. * Ink_AFac[i])
        call Lob_Garra(cx, cy, 135., 4. * Ink_AFac[i])
        call Lob_Garra(cx, cy, 90., 4.6 * Ink_AFac[i])
        call Lob_Pieza('hLk8', cx, cy, 5. * Ink_AFac[i], 30)''', '''        call Lob_Garra(cx, cy, 45., 2.6 * Ink_AFac[i])
        call Lob_Garra(cx, cy, 135., 2.6 * Ink_AFac[i])
        call Lob_Garra(cx, cy, 90., 3. * Ink_AFac[i])
        call Lob_Pieza('hLk8', cx, cy, 3.2 * Ink_AFac[i], 30)''')
r('''        if Ink_Fase[i] == 1 then
            set n = 16
        endif
        call Lob_Estampida(p, cx, cy, Ink_Fac[i], Ink_AFac[i], n)''', '''        if Ink_Fase[i] == 1 then
            set n = 16
        endif
        if Pod_Ligero() then
            set n = 8
        endif
        call Lob_Estampida(p, cx, cy, Ink_Fac[i], Ink_AFac[i], n)''')
r('''    if k < d and k >= 30 and ModuloInteger(k, 15) == 0 then''',
  '''    if k < d and k >= 30 and ModuloInteger(k, 15 * (1 + IMinBJ(1, Pod_RVivas / 2))) == 0 then''')

# --- Ivan: R al 60 % ---
r('''return 0.3 * r * (0.1''', '''return 0.18 * r * (0.1''')
r('''local real rp = 0.3 * 1300.''', '''local real rp = 0.18 * 1300.''')
r('''local real g = SquareRoot(1300. * Ivo_AFac[s] / 580.)''', '''local real g = 0.7 * SquareRoot(1300. * Ivo_AFac[s] / 580.)''')
r('''local real g = SquareRoot(r / 580.)''', '''local real g = 0.7 * SquareRoot(r / 580.)''')
r('''local real f = r / 400.''', '''local real f = r / 670.''')
r('''1300. * Ivo_AFac[s] / 400.''', '''1300. * Ivo_AFac[s] / 670.''', 2)
r('''r / 320., r / 320., r / 320.''', '''r / 530., r / 530., r / 530.''', 2)
r('''    if k >= 20 and k < 59 and ModuloInteger(k - 20, 6) == 0 then
        set n = (k - 20) / 3''', '''    if k >= 20 and k < 59 and ModuloInteger(k - 20, 6 * (1 + IMinBJ(1, Pod_RVivas / 2))) == 0 then
        set n = (k - 20) / 3''')

a = ' v35r: Torre con 10 jefes de Dark Citadel en una wave de cada tramo.'
r(a, a + ' v35s: efectos de Fénix, Shinigami, Lob e Ivan aligerados; R simultáneas en modo ligero.')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v35s: cambio de bytes', len(src.encode('latin-1')) - len(Path(sys.argv[1]).read_bytes()))
