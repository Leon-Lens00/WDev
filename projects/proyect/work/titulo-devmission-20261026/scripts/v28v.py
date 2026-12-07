#!/usr/bin/env python3
"""v28v (01/12/2026), sobre v28u. Leon: "ahora la W pasa a activarse con los ataques de disparo como pasiva, Deafening Blast
pasa a ser la E y la E de tornado se va a la W, ahora otra pasiva, que al castear Q W E habra una chance de castearla en
radial como el blast de R, adicional el blast se casteara varias veces en la R tambien ya que solo lo hace una vez al
inicio, adicional el Sun Strike en dota 1 tiene un efecto visual inicial antes de aplicar el danio, debemos agregar ello".

- EMP (96) pasiva por disparo: sobre el blanco, misma tirada que las otras (4-25 % según arma), cada 6 s como mucho.
  Puente falso AVqE.
- Tornado (97) pasa a la W (AVq2).
- Deafening Blast (101, nueva) en la E (AVq3): onda ×4 que avanza 1000 × área a 1100/s; 600 a 200 × área, empuje 500 en su
  sentido y 4 s sin ataque, una vez por enemigo (DotA: 33 por paso de 0,03 s, radio 200).
- Blast en círculo (102, pasiva nueva, puente falso AVqR): al lanzar Q, W o E, 30 % de un anillo como el de la R alrededor
  del héroe.
- R: el anillo es su propia pieza (Ink_Anillo) y sale 5 veces: al llegar y cada 1,8 s durante la lluvia.
- EMP: al estallar cura al héroe de quien lo lanzó el 12 % de su vida máxima (Leon: "y EMP curara ahora al jugador al
  explotar"); también los EMP de la R, sin multiplicar por su tamaño.
- Sun Strike: la marca VampPotionCaster queda los 1,7 s hasta el golpe (antes se destruía al crearla y no se veía).
- Invoker con 8 técnicas (95-102); el salto de Tec_FacAb pasa a 103.
Uso: v28v.py ENTRADA_V28U.j SALIDA.j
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


def grad(nombre):
    a, b = (0x96, 0xcd, 0xff), (0xfa, 0xfd, 0xff)
    n = len(nombre)
    out = []
    for k, ch in enumerate(nombre):
        t = 1 - abs((k - (n - 1) / 2) / ((n - 1) / 2)) if n > 1 else 1
        c = ''.join('%02x' % round(a[j] + (b[j] - a[j]) * t) for j in range(3))
        out.append('|cff%s%s|r' % (c, ch))
    return ''.join(out)



assert 'v28u' in src and 'v28v' not in src and 'Ink_Anillo' not in src

cambia('real array Lev_Ang\n', 'real array Lev_Ang\n// v28v: recarga del EMP pasivo.\nreal array Ink_EmpCd\n')

# ---------------------------------------------------------------- técnicas
cambia('''    call Pj_Fijar('hInv', 4, 0, 'hMfV', 1., 'DT4V', 'hbiV', "Invoker", 95, 6)''',
       '''    // v28v: 8 técnicas (95-102): Deafening Blast y Blast en círculo.
    call Pj_Fijar('hInv', 4, 0, 'hMfV', 1., 'DT4V', 'hbiV', "Invoker", 95, 8)''')
cambia_en('Tec_FacAb', '''        if x == 101 then
            set x = 104''', '''        // v28v: Invoker hasta 102.
        if x == 103 then
            set x = 104''')
cambia_en('Tec_FacAb', '''( x >= 95 and x <= 98 ) then''', '''( x >= 95 and x <= 98 ) or x == 101 then''')
cambia_en('Tec_Aplicar', '''or x == 99 or x == 100 then''', '''or x == 99 or x == 100 or x == 96 or x == 102 then
            // v28v: también el EMP y el Blast en círculo (pasivas del Invoker).''')
cambia('''    set Tec_Puente[96] = 'AVq2'
''', '''    // v28v: el EMP es pasiva por disparo (puente falso AVqE) y empieza sabido.
    set Tec_Puente[96] = 'AVqE'
''')
cambia('''    set Tec_Tecla[96] = "W"
    set Tec_Ini[96] = 0
    set Cua_Nom[96] = "EMP"
    set Cua_Des[96] = "Técnica."
''', '''    set Tec_Tecla[96] = ""
    set Tec_Ini[96] = 1
    set Cua_Nom[96] = "EMP"
    set Cua_Des[96] = "Pasiva: tus disparos cargan a veces|nun EMP sobre el blanco que te cura."
''')
cambia('''    set Tec_Puente[97] = 'AVq3'
''', '''    // v28v: el Tornado pasa a la W.
    set Tec_Puente[97] = 'AVq2'
''')
cambia('''    set Tec_Tecla[97] = "E"
''', '''    set Tec_Tecla[97] = "W"
''')
nuevas = ''
for x, pu, t6, tecla, ini, nom, des, cua in [
        (101, 'AVq3', 2100., 'E', 0, 'Deafening Blast', 'Técnica.', 'DL0Y'),
        (102, 'AVqR', 2900., '', 1, 'Blast en círculo', 'Pasiva: al lanzar Q, W o E, a veces|nun Deafening Blast en círculo.', 'DL0Z')]:
    nuevas += f'''    set Tec_Puente[{x}] = '{pu}'
    set Tec_Real[{x}] = 0
    set Tec_Max[{x}] = 6
    set Tec_T6[{x}] = {t6:.1f}
    set Tec_Base[{x}] = {t6:.1f}
    set Tec_Tecla[{x}] = "{tecla}"
    set Tec_Ini[{x}] = {ini}
    set Cua_Nom[{x}] = "{nom}"
    set Cua_Des[{x}] = "{des}"
    set Cua_Tex[{x}] = '{cua}'
'''
cambia('''    set Cua_Tex[100] = 'DL0X'
''', '''    set Cua_Tex[100] = 'DL0X'
    // v28v: Deafening Blast (E) y Blast en círculo (pasiva).
''' + nuevas)
cambia_en('Don_Botones', '''        // v28s: Invoker (Q Chaos Meteor, W EMP, E Tornado, R Cataclismo); las pasivas no tienen botón.''',
          '''        // v28s: Invoker; v28v: Q Chaos Meteor, W Tornado, E Deafening Blast, R Cataclismo. Las pasivas no tienen botón.''')

# ---------------------------------------------------------------- panel
TEXTOS = {
    96: ('EMP (pasiva)', ['Al acertar con el arma, a veces una', 'carga eléctrica crece 2,9 s sobre el',
                          'blanco y estalla: daño fuerte a 700 y', 'te cura el 12 % de la vida.', '', '', '',
                          '|cff808080Como mucho uno cada 6 s.|r']),
    97: ('Tornado (|cffffcc00W|r)', ['Un tornado recorre 3200 hacia el punto', 'y levanta 2,9 s a los enemigos que',
                                     'toca. En el aire se les puede seguir', 'dañando; al caer reciben daño.', '', '', '',
                                     '|cff808080Recarga 14,62 s, sin maná.|r']),
    98: ('Cataclismo (|cffffcc00R|r)', ['Una copia sube al cielo sobre el punto', 'entre rayos y lanza 5 Deafening Blast',
                                        'en círculo: empujan y quitan el ataque.', 'Mientras, 8 s de lluvia al azar: Sun',
                                        'Strike, meteoritos y EMP 2,5 veces', 'mayores y tornados.', '',
                                        '|cff808080Recarga 27 s, sin maná.|r']),
    101: ('Deafening Blast (|cffffcc00E|r)', ['Una onda sónica avanza 1000 hacia el', 'punto: daña, empuja y quita el ataque',
                                              '4 s a cada enemigo que toca.', '', '', '', '',
                                              '|cff808080Recarga 14,62 s, sin maná.|r']),
    102: ('Blast en círculo (pasiva)', ['Al lanzar Q, W o E, a veces sale de ti', 'un Deafening Blast en círculo, como el',
                                        'de la R: daña, empuja y quita el', 'ataque 4 s.', '', '', '',
                                        '|cff808080Probabilidad del 30 %.|r']),
}
datos = ''
for x, (nom, lineas) in TEXTOS.items():
    assert len(lineas) == 8 and all(len(l.replace('|cff808080', '').replace('|r', '')) <= 42 for l in lineas), x
    if x <= 98:
        bloque = re.search(r'    set Hab_Nom\[%d\] = "[^\n]*\n(    set Hab_L\[\d+\] = "[^\n]*\n){8}' % x, src)
        assert bloque and src.count(bloque.group(0)) == 1, x
        nuevo = '    set Hab_Nom[%d] = "%s"\n' % (x, U(nom)) + ''.join('    set Hab_L[%d] = "%s"\n' % (x * 8 + l, U(t)) for l, t in enumerate(lineas))
        src = src.replace(bloque.group(0), nuevo)
    else:
        datos += '    set Hab_Nom[%d] = "%s"\n' % (x, nom) + ''.join('    set Hab_L[%d] = "%s"\n' % (x * 8 + l, t) for l, t in enumerate(lineas))
ORDEN = [95, 97, 101, 98, 96, 99, 100, 102]
viejo = '    set Hab_N[4] = 6\n' + ''.join('    set Hab_Orden[%d] = %d\n' % (32 + k, x) for k, x in enumerate(range(95, 101)))
cambia(viejo, '    // v28v: 8 técnicas; Q W E R y luego las pasivas.\n    set Hab_N[4] = 8\n' +
       ''.join('    set Hab_Orden[%d] = %d\n' % (32 + k, x) for k, x in enumerate(ORDEN)) + datos)
CARTA = {95: 'DL0S', 96: 'DL0T', 97: 'DL0U', 98: 'DL0V', 99: 'DL0W', 100: 'DL0X', 101: 'DL0Y', 102: 'DL0Z'}
X6 = {95: 1382., 96: 1424., 97: 1466., 98: 1508., 99: 1550., 100: 1592.}
viejo = ''.join("    set Hab_Ico[%d] = Title_Pic('uidb', %.1f, 528, 38, 38, 402, '%s')\n    call SetUnitScale(Hab_Ico[%d], 0, 0, 0)\n"
                % (x, X6[x], CARTA[x], x) for x in range(95, 101))
cambia(viejo, '    // v28v: 8 iconos en el orden del panel.\n' +
       ''.join("    set Hab_Ico[%d] = Title_Pic('uidb', %.1f, 528, 38, 38, 402, '%s')\n    call SetUnitScale(Hab_Ico[%d], 0, 0, 0)\n"
               % (x, 1487 + 42 * (k - 3.5), CARTA[x], x) for k, x in enumerate(ORDEN)))

# ---------------------------------------------------------------- Sun Strike: la marca se ve hasta el golpe
cambia_en('Ink_Sol', '''    call Fnx_Efe("Abilities\\\\Spells\\\\Items\\\\VampiricPotion\\\\VampPotionCaster.mdl", x, y, 0., 4. * s, 20)''',
          '''    // v28v: la marca queda hasta el golpe (Ink_Quitar la destruye); antes se destruía al crearla y no se veía.
    set Ink_U[i] = Fnx_Dumi(x, y, 0., 4. * s)
    set Ink_E[i] = AddSpecialEffectTarget("Abilities\\\\Spells\\\\Items\\\\VampiricPotion\\\\VampPotionCaster.mdl", Ink_U[i], "origin")''')

# ---------------------------------------------------------------- EMP cura
cambia_en('Ink_PasoEmp', '''    call Ink_Area(i, Ink_X[i], Ink_Y[i], 700. * s, 1800.)''', '''    call Ink_Area(i, Ink_X[i], Ink_Y[i], 700. * s, 1800.)
    // v28v: cura al héroe de quien lo lanzó el 12 % de su vida máxima.
    if UnitAlive(Game_Hero[Ink_P[i]]) then
        call SetWidgetLife(Game_Hero[Ink_P[i]], GetWidgetLife(Game_Hero[Ink_P[i]]) + 0.12 * GetUnitState(Game_Hero[Ink_P[i]], UNIT_STATE_MAX_LIFE))
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\\\Spells\\\\Human\\\\Heal\\\\HealTarget.mdl", Game_Hero[Ink_P[i]], "origin"))
    endif''')

# ---------------------------------------------------------------- anillo y blast
antes_funcion('Ink_Lluvia', r'''// v28v: Deafening Blast en anillo (R y pasiva 102): 12 ondas ×4 que se abren hasta 1000 × área en 30 pasos (0,9 s).
function Ink_Anillo takes integer p, real x, real y returns nothing
    local integer i = Ink_Nueva(7, p, x, y)
    local integer j = 0
    if i < 0 then
        return
    endif
    set Ink_G[i] = CreateGroup()
    loop
        exitwhen j >= 12
        set Ink_SU[i * 16 + j] = Ink_Pieza('hIk6', x, y, 60., 30. * j, 4., 1., 255, 255, 255, 0)
        set j = j + 1
    endloop
    call Fnx_Efe("Abilities\\Spells\\Human\\Thunderclap\\ThunderClapCaster.mdl", x, y, 0., 3., 20)
    call Son_3D("Abilities\\Spells\\Orc\\Shockwave\\Shockwave.wav", x, y, 127, "SpellsEAX", Player(p))
endfunction
// v28v: Deafening Blast de la E: una onda ×4 que avanza 1000 × área a 1100/s (DotA: 33 por paso de 0,03 s, radio 200).
function Ink_Blast takes integer p, real x, real y, real a returns nothing
    local integer i = Ink_Nueva(8, p, x, y)
    if i < 0 then
        return
    endif
    set Ink_A[i] = a
    set Ink_D[i] = 1000. * Cop_AFac
    set Ink_G[i] = CreateGroup()
    set Ink_U[i] = Ink_Pieza('hIk6', x, y, 60., a * bj_RADTODEG, 4., 1., 255, 255, 255, 0)
    call Son_3D("Abilities\\Spells\\Orc\\Shockwave\\Shockwave.wav", x, y, 127, "SpellsEAX", Player(p))
endfunction
// v28v: golpe del blast (una vez por enemigo y pieza): 600, empuje 500 en el ángulo dado y 4 s sin ataque.
function Ink_GolpeBlast takes integer i, unit u, real ang returns nothing
    call GroupAddUnit(Ink_G[i], u)
    call Ink_Dano(Ink_P[i], u, 600. * Ink_Fac[i])
    if GetWidgetLife(u) > 0.405 then
        call Ink_Empujar(u, ang, 500.)
        call Ink_Desarmar(u, 4.)
    endif
endfunction
function Ink_PasoAnillo takes integer i returns boolean
    local real r = 33.3 * I2R(Ink_K[i]) * Ink_AFac[i]
    local integer j = 0
    local real x
    local real y
    local unit u
    loop
        exitwhen j >= 12
        set x = Ink_X[i] + r * Cos(j * bj_PI / 6.)
        set y = Ink_Y[i] + r * Sin(j * bj_PI / 6.)
        if Ink_SU[i * 16 + j] != null and Cop_Dentro(x, y) then
            call SetUnitX(Ink_SU[i * 16 + j], x)
            call SetUnitY(Ink_SU[i * 16 + j], y)
        endif
        set j = j + 1
    endloop
    call Ink_Tocan(Ink_P[i], Ink_X[i], Ink_Y[i], r)
    loop
        set u = FirstOfGroup(Ink_Grupo)
        exitwhen u == null
        call GroupRemoveUnit(Ink_Grupo, u)
        if not IsUnitInGroup(u, Ink_G[i]) then
            call Ink_GolpeBlast(i, u, Atan2(GetUnitY(u) - Ink_Y[i], GetUnitX(u) - Ink_X[i]))
        endif
    endloop
    if Ink_K[i] < 30 then
        return false
    endif
    set j = 0
    loop
        exitwhen j >= 12
        if Ink_SU[i * 16 + j] != null then
            call SetUnitAnimation(Ink_SU[i * 16 + j], "death")
        endif
        set j = j + 1
    endloop
    return true
endfunction
function Ink_PasoBlast takes integer i returns boolean
    local real x = Ink_X[i] + 33. * Cos(Ink_A[i])
    local real y = Ink_Y[i] + 33. * Sin(Ink_A[i])
    local unit u
    if not Cop_Dentro(x, y) then
        call Ink_SoltarU(i)
        return true
    endif
    set Ink_X[i] = x
    set Ink_Y[i] = y
    call SetUnitX(Ink_U[i], x)
    call SetUnitY(Ink_U[i], y)
    call Ink_Tocan(Ink_P[i], x, y, 200. * Ink_AFac[i])
    loop
        set u = FirstOfGroup(Ink_Grupo)
        exitwhen u == null
        call GroupRemoveUnit(Ink_Grupo, u)
        if not IsUnitInGroup(u, Ink_G[i]) then
            call Ink_GolpeBlast(i, u, Ink_A[i])
        endif
    endloop
    set Ink_D[i] = Ink_D[i] - 33.
    if Ink_D[i] <= 0. then
        call Ink_SoltarU(i)
        return true
    endif
    return false
endfunction''')
cambia_en('Ink_Tick', '''        elseif t == 5 then
            set fin = Ink_PasoSol(i)
''', '''        elseif t == 5 then
            set fin = Ink_PasoSol(i)
        elseif t == 7 then
            set fin = Ink_PasoAnillo(i)
        elseif t == 8 then
            set fin = Ink_PasoBlast(i)
''')

# ---------------------------------------------------------------- R: anillo como pieza, 5 veces
f = funcion('Ink_PasoR')
a = f.index('        if k == 50 then\n')
b = f.index('    elseif k < 347 then\n')
nf = f[:a] + '''        if k == 50 then
            // v28v: el anillo es su propia pieza; sale aquí y 4 veces más durante la lluvia.
            set Cop_Fac = Ink_Fac[i]
            set Cop_AFac = Ink_AFac[i]
            call Ink_Anillo(p, Ink_X2[i], Ink_Y2[i])
        endif
''' + f[b:]
nf = nf.replace('''            call Ink_Lluvia(i)
        endif
''', '''            call Ink_Lluvia(i)
        endif
        if ModuloInteger(k - 50, 60) == 0 then
            set Cop_Fac = Ink_Fac[i]
            set Cop_AFac = Ink_AFac[i]
            call Ink_Anillo(p, Ink_X2[i], Ink_Y2[i])
        endif
''', 1)
assert nf.count('call Ink_Anillo') == 2 and 'NeutralizationMissile' not in nf and 'Ink_Empujar' not in nf
src = src.replace(f, nf)
cambia('''// R: copia que sube (0-50), Deafening Blast en anillo (50-80) y 8 s de lluvia (80-347).''',
       '''// R: copia que sube (0-50), Deafening Blast en anillo (v28v: a los 50, 110, 170, 230 y 290) y 8 s de lluvia (80-347).''')

# ---------------------------------------------------------------- botones y pasivas
antes_funcion('Ink_BotQ', '''// v28v: pasiva Blast en círculo: al lanzar Q, W o E, 30 % de un anillo alrededor del héroe.
function Ink_Radial takes integer p returns nothing
    if Tec_Niv[p * 200 + 102] > 0 and GetRandomReal(0., 1.) < 0.3 then
        set Cop_Fac = Tec_FacAb(p, 'AVqR')
        call Ink_Anillo(p, GetUnitX(Game_Hero[p]), GetUnitY(Game_Hero[p]))
    endif
endfunction''')
cambia_en('Ink_BotQ', '''    call Ink_Meteoro(p, Cop_PX, Cop_PY, Cop_LA, 1.)
''', '''    call Ink_Meteoro(p, Cop_PX, Cop_PY, Cop_LA, 1.)
    call Ink_Radial(p)
''')
cambia_en('Ink_BotW', '''    call Cop_Punto(150., 1200.)
    call Ink_Emp(p, Cop_PX, Cop_PY, 1.)
''', '''    // v28v: la W es el Tornado (el EMP pasa a pasiva).
    call Ink_Tornado(p, Cop_HX, Cop_HY, Cop_LA, 3200.)
    call Ink_Radial(p)
''')
cambia_en('Ink_BotE', '''    call Ink_Tornado(p, Cop_HX, Cop_HY, Cop_LA, 3200.)
''', '''    // v28v: la E es Deafening Blast.
    call Ink_Blast(p, Cop_HX, Cop_HY, Cop_LA)
    call Ink_Radial(p)
''')
cambia_en('Ink_Pasivas', '''    call Ink_Arrancar()
    set h = null''', '''    // v28v: EMP pasivo sobre el blanco, cada 6 s como mucho.
    if Tec_Niv[p * 200 + 96] > 0 and ahora >= Ink_EmpCd[p] and GetRandomReal(0., 1.) < c then
        set Ink_EmpCd[p] = ahora + 6.
        set Cop_Fac = Tec_FacAb(p, 'AVqE')
        call Ink_Emp(p, GetUnitX(b), GetUnitY(b), 1.)
    endif
    call Ink_Arrancar()
    set h = null''')

assert src.count("v28v") >= 15, src.count("v28v")
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v28v: Invoker con W Tornado, E Deafening Blast, EMP pasivo que cura y Blast en círculo')
