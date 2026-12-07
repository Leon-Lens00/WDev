#!/usr/bin/env python3
"""v28p (30/11/2026), sobre v28o. Pasivas nuevas, escudo de Ivan y panel de selección.

Leon: "plumas ardientes esta bien, al llegar a 3 podria soltar mejora un espiritu de W a la unidad / el renacer esta
bueno, coloquemos que pueda aun dispara estando en huevo como lanzar poderes, sara como su ultimate pero a la mitad, 5
segundos, llevara CD de 1 min interno, si muere al revivir el cd se refresca / implementemos de ivan tambien, y algo
respecto a su escudo de mana ... al borrar el efecto aun se muestre al no tener animacion death" y "donde estar cairne
revisan al tauren tambien en el apartado de seleccion salen habilidades que ya retiramos hace tiempo, adicional en la
parte de arriba del portrait colocaremos el nombre del personaje pikeado".

- Raising Heart (Ivan, técnica 104, pasiva; del objeto I04N de TwilightsEve-Solo): al lanzar Q, W, E o R, 40 % de
  Starlight Breaker (como mucho cada 8 s): una copia carga 3 s con el círculo (RhCirculo/RhCirculoV) y una esfera que
  crece, y dispara un rayo de 2000 (RhRayo ×2): 1000 en 300 a lo largo. Si no, 70 % de Excellion Buster (cada 3 s como
  mucho): rayo inmediato de 1000 (RhRayo ×1), 350 en 150. Lista Ivh_* con reloj de 0,05 s; la copia es Cop_Gesto.
- Plumas ardientes (Fénix, 93): disparos (Prc_Golpe) y técnicas (Cop_Area) dejan quemaduras que se acumulan hasta 3
  (60 por segundo cada una, 3 s). Al llegar a 3, un espíritu de W (Fnx_Bola m 0) va del Fénix al enemigo, uno cada
  1,5 s como mucho. Lista Fpl_* con reloj de 0,25 s.
- Renacer (Fénix, 94): con menos del 25 % de vida, huevo de 5 s (Fnx_Huevo con Fnx_M 1) que sigue al Fénix: invulnerable,
  puede disparar y lanzar técnicas; 2 rayos, fénix y espíritus la mitad de seguido que la R, factor ×1 (la R ×1,5);
  estalla en 550 con 750 y renace con la vida llena. Recarga interna 60 s (Gua_Tick), vuelve a 0 si cae o muere.
- Energy Shield: ManaShieldCaster no tiene Death y quedaba a la vista al destruirlo. Ahora va en una dumi que sigue a
  Ivan (Ive_D, reloj 0,03 s) y al acabar se esconde y se quita.
- Selección: fuera las técnicas retiradas (Tauren 64 Rugido y 66 Garra; Cairne 75 Lanza), textos de Disparo encantado
  y de la R de Ivan al día, iconos centrados donde los busca Hab_Clic (Ivan y Fénix iban medio hueco corridos) y el
  nombre del personaje sobre el retrato (Hab_NomTag).
Uso: v28p.py ENTRADA_V28O.j SALIDA.j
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


assert 'Ivn_PlanetaZ' in src and 'Ivh_Tick' not in src

cambia('\nsound array Fnx_SonR\n', '''
sound array Fnx_SonR
// v28p: Raising Heart (Ivan), Plumas ardientes y Renacer (Fénix), escudo de Ivan en dumi y nombre en la selección.
integer Ivh_N = 0
timer Ivh_Reloj = null
integer Ivh_QP = 0
integer Ivh_QT = 0
real Ivh_QX = 0.
real Ivh_QY = 0.
integer array Ivh_P
integer array Ivh_T
integer array Ivh_K
real array Ivh_A
real array Ivh_X
real array Ivh_Y
real array Ivh_Fac
real array Ivh_AFac
unit array Ivh_U1
unit array Ivh_U2
unit array Ivh_U3
unit array Ivh_U4
effect array Ivh_E1
effect array Ivh_E2
effect array Ivh_E3
effect array Ivh_E4
real array Ivh_CdS
real array Ivh_CdE
integer Fpl_N = 0
integer Fpl_Paso = 0
timer Fpl_Reloj = null
unit array Fpl_U
integer array Fpl_P
integer array Fpl_C
integer array Fpl_T
boolean array Fpl_L
effect array Fpl_Fx
real array Fpl_Cd
boolean array Fnr_On
real array Fnr_Cd
real array Fnr_Fin
unit array Ive_D
timer Ive_Seg = null
texttag Hab_NomTag = null
string array Hab_NomTxt
real array Hab_NomW
''')

# ---------------------------------------------------------------- técnicas: rangos, factor y botones
cambia('''    call Pj_Fijar('hIvb', 2, 0, 'hMfI', 1., 'DT4I', 'hbiI', "Ivan", 105, 6)''',
       '''    // v28p: Ivan 104-110 (104 Raising Heart).
    call Pj_Fijar('hIvb', 2, 0, 'hMfI', 1., 'DT4I', 'hbiI', "Ivan", 104, 7)''')
cambia('''    call Pj_Fijar('hFnx', 3, 0, 'hMfF', 0.55, 'DT4F', 'hbiF', "Fénix", 89, 4)''',
       '''    // v28p: Fénix 89-94 (93 Plumas ardientes, 94 Renacer).
    call Pj_Fijar('hFnx', 3, 0, 'hMfF', 0.55, 'DT4F', 'hbiF', "Fénix", 89, 6)''')
cambia_en('Tec_FacAb', '''        if x == 93 then
            set x = 105
        endif
''', '''        // v28p: Fénix hasta 94 y Ivan desde 104.
        if x == 95 then
            set x = 104
        endif
''')
cambia_en('Tec_Aplicar', '''        elseif x == 106 or x == 109 then
''', '''        elseif x == 106 or x == 109 or x == 93 or x == 94 or x == 104 then
            // v28p: también Plumas ardientes, Renacer y Raising Heart.
''')
cambia('''    set Cua_Tex[110] = 'DL0K'
''', '''    set Cua_Tex[110] = 'DL0K'
    // v28p: pasivas nuevas (sin botón; el puente sólo identifica el factor en Tec_FacAb).
    set Tec_Puente[93] = 'AFqP'
    set Tec_Real[93] = 0
    set Tec_Max[93] = 6
    set Tec_T6[93] = 2900.0
    set Tec_Base[93] = 2900.0
    set Tec_Tecla[93] = ""
    set Tec_Ini[93] = 1
    set Cua_Nom[93] = "Plumas ardientes"
    set Cua_Des[93] = "Pasiva: tus golpes queman; con 3|nquemaduras sale un espíritu de W."
    set Cua_Tex[93] = 'DL0P'
    set Tec_Puente[94] = 'AFqR'
    set Tec_Real[94] = 0
    set Tec_Max[94] = 6
    set Tec_T6[94] = 5800.0
    set Tec_Base[94] = 5800.0
    set Tec_Tecla[94] = ""
    set Tec_Ini[94] = 1
    set Cua_Nom[94] = "Renacer"
    set Cua_Des[94] = "Pasiva: con poca vida, huevo de|n5 s invulnerable (cada 60 s)."
    set Cua_Tex[94] = 'DL0Q'
    set Tec_Puente[104] = 'AIqH'
    set Tec_Real[104] = 0
    set Tec_Max[104] = 6
    set Tec_T6[104] = 1050.0
    set Tec_Base[104] = 350.0
    set Tec_Tecla[104] = ""
    set Tec_Ini[104] = 1
    set Cua_Nom[104] = "Raising Heart"
    set Cua_Des[104] = "Pasiva: al lanzar técnicas, a veces|nStarlight o Excellion Buster."
    set Cua_Tex[104] = 'DL0R'
''', 1)
assert src.count(U("set Cua_Tex[110] = 'DL0K'")) == 1

# ---------------------------------------------------------------- selección: textos, orden, iconos y nombre
def grad(nombre):
    a, b = (0x96, 0xcd, 0xff), (0xfa, 0xfd, 0xff)
    n = len(nombre)
    out = []
    for k, ch in enumerate(nombre):
        t = 1 - abs((k - (n - 1) / 2) / ((n - 1) / 2)) if n > 1 else 1
        c = ''.join('%02x' % round(a[j] + (b[j] - a[j]) * t) for j in range(3))
        out.append('|cff%s%s|r' % (c, ch))
    return ''.join(out)


NOMBRES = [(0, 'Tauren'), (1, 'Cairne'), (2, 'Ivan'), (3, 'Fénix')]
datos = ['''    // v28p: técnicas retiradas fuera del panel (Tauren 64 y 66, Cairne 75) y las pasivas nuevas.
    set Hab_N[0] = 5
    set Hab_Orden[0] = 65
    set Hab_Orden[1] = 67
    set Hab_Orden[2] = 68
    set Hab_Orden[3] = 63
    set Hab_Orden[4] = 69
    set Hab_N[1] = 7
    set Hab_Orden[8] = 72
    set Hab_Orden[9] = 73
    set Hab_Orden[10] = 74
    set Hab_Orden[11] = 70
    set Hab_Orden[12] = 71
    set Hab_Orden[13] = 76
    set Hab_Orden[14] = 77
    set Hab_N[2] = 7
    set Hab_Orden[16] = 107
    set Hab_Orden[17] = 108
    set Hab_Orden[18] = 110
    set Hab_Orden[19] = 105
    set Hab_Orden[20] = 106
    set Hab_Orden[21] = 109
    set Hab_Orden[22] = 104
    set Hab_N[3] = 6
    set Hab_Orden[24] = 89
    set Hab_Orden[25] = 90
    set Hab_Orden[26] = 91
    set Hab_Orden[27] = 92
    set Hab_Orden[28] = 93
    set Hab_Orden[29] = 94
''']


def textos(x, nombre, lineas):
    assert len(lineas) == 8 and all(len(l.replace('|cff808080', '').replace('|r', '')) <= 42 for l in lineas), lineas
    datos.append('    set Hab_Nom[%d] = "%s"\n' % (x, nombre))
    for k, l in enumerate(lineas):
        datos.append('    set Hab_L[%d] = "%s"\n' % (x * 8 + k, l))


textos(69, 'Disparo encantado (pasiva)', [
    'Al acertar, a veces (más con armas', 'lentas) el disparo suelta una onda', 'alrededor del blanco: daña 300 más y',
    'aturde. Como mucho cada 3 s sale', 'además un espíritu de la R sobre el', 'enemigo con más vida cercano.', '', ''])
textos(105, "Twilight's Eve (|cffffcc00R|r)", [
    'Una copia de Ivan la carga 10 s: los', 'enemigos del área van más lentos y un', 'planeta crece sobre el punto entre',
    'explosiones; la Q, la W y los fénix', 'caen dentro. Al final el planeta', 'estalla y frena 3 s.', '',
    '|cff808080Recarga 27 s, sin maná.|r'])
textos(104, 'Raising Heart (pasiva)', [
    'Al lanzar Q, W, E o R: a veces una', 'copia carga 3 s Starlight Breaker, un', 'rayo enorme en línea recta. Si no,',
    'a menudo lanza Excellion Buster, un', 'rayo más corto al momento.', 'Starlight como mucho cada 8 s y',
    'Excellion cada 3 s.', '|cff808080Pasiva, sin maná.|r'])
textos(93, 'Plumas ardientes (pasiva)', [
    'Tus disparos y técnicas queman al', 'enemigo: se acumula hasta 3 veces y', 'cada una quema cada segundo 3 s.',
    'Al llegar a 3, un espíritu de fuego', 'de la W vuela del Fénix al enemigo y', 'estalla.', '',
    '|cff808080Un espíritu cada 1,5 s como mucho.|r'])
textos(94, 'Renacer (pasiva)', [
    'Al bajar del 25 % de vida, el Fénix se', 'vuelve huevo 5 s: es invulnerable y', 'sigue disparando y lanzando técnicas.',
    'El huevo lanza 2 rayos, fénix y', 'espíritus como la R, a la mitad; al', 'final estalla y renace con vida llena.',
    '', '|cff808080Cada 60 s; si cae, se recarga.|r'])
for c, nom in NOMBRES:
    datos.append('    set Hab_NomTxt[%d] = "%s"\n    set Hab_NomW[%d] = %.1f\n' % (c, grad(nom), c, len(nom) * 0.03 * 580))
cambia_en('Hab_Datos', '''    set Hab_L[743] = "|cff808080Recarga 27 s, sin maná.|r"
''', '''    set Hab_L[743] = "|cff808080Recarga 27 s, sin maná.|r"
''' + ''.join(datos))

# Iconos donde Hab_Clic los busca: X = 1487 + 42 * (i - (N - 1) / 2).
orden = {0: [65, 67, 68, 63, 69], 1: [72, 73, 74, 70, 71, 76, 77], 2: [107, 108, 110, 105, 106, 109, 104],
         3: [89, 90, 91, 92, 93, 94]}
pos = {x: 1487 + 42 * (i - (len(l) - 1) / 2) for l in orden.values() for i, x in enumerate(l)}
f = funcion('Hab_Build')
g = f
for x, X in pos.items():
    pat = re.compile(r"(    set Hab_Ico\[%d\] = Title_Pic\('uidb', )([0-9.]+)(, 528)" % x)
    if x in (93, 94, 104):
        assert not pat.search(g)
        continue
    assert len(pat.findall(g)) == 1, x
    g = pat.sub(lambda m: m.group(1) + '%.1f' % X + m.group(3), g)
nuevos = ''.join("    set Hab_Ico[%d] = Title_Pic('uidb', %.1f, 528, 38, 38, 402, '%s')\n"
                 "    call SetUnitScale(Hab_Ico[%d], 0, 0, 0)\n" % (x, pos[x], t, x)
                 for x, t in [(93, 'DL0P'), (94, 'DL0Q'), (104, 'DL0R')])
ancla = "    call SetUnitScale(Hab_Ico[92], 0, 0, 0)\n"
assert g.count(ancla) == 1
g = g.replace(ancla, ancla + '    // v28p: pasivas nuevas; todos los iconos centrados como los busca Hab_Clic.\n' + nuevos)
ancla = '''            call Tx_At(Hab_Tag[l], 1330, 584 + 17 * (l - 1), 0.0145, 0)
        endif
        set l = l + 1
    endloop
'''
assert g.count(ancla) == 1
g = g.replace(ancla, ancla + '''    // v28p: nombre del personaje sobre el retrato.
    set Hab_NomTag = CreateTextTag()
    call SetTextTagPermanent(Hab_NomTag, true)
    call SetTextTagText(Hab_NomTag, "", 0.03)
    call SetTextTagVisibility(Hab_NomTag, false)
''')
src = src.replace(f, U(g))
cambia_en('Hab_Mostrar', '''    if c < 0 or c > 8 then
        call SetTextTagVisibility(Hab_Tag[0], false)
        return
    endif
''', '''    if c < 0 or c > 8 then
        call SetTextTagVisibility(Hab_Tag[0], false)
        call SetTextTagVisibility(Hab_NomTag, false)
        return
    endif
    // v28p: nombre del personaje sobre el retrato (marco DT3E de 1487, 394; borde de arriba en 253).
    if Hab_NomTxt[c] != null and Hab_NomTxt[c] != "" then
        call SetTextTagText(Hab_NomTag, Hab_NomTxt[c], 0.03)
        call Tx_At(Hab_NomTag, 1487, 222, 0.03, Hab_NomW[c])
        call SetTextTagVisibility(Hab_NomTag, true)
    else
        call SetTextTagVisibility(Hab_NomTag, false)
    endif
''')

# ---------------------------------------------------------------- escudo de Ivan en una dumi
antes_funcion('Ivn_EscudoFin', r'''// v28p: ManaShieldCaster no tiene Death: destruido seguía a la vista. Va en una dumi que sigue a Ivan y se esconde.
function Ivn_EscudoSigue takes nothing returns nothing
    local integer p = 0
    local boolean alguno = false
    loop
        exitwhen p > 7
        if Ive_D[p] != null and Game_Hero[p] != null then
            call SetUnitX(Ive_D[p], GetUnitX(Game_Hero[p]))
            call SetUnitY(Ive_D[p], GetUnitY(Game_Hero[p]))
            set alguno = true
        endif
        set p = p + 1
    endloop
    if not alguno then
        call PauseTimer(Ive_Seg)
    endif
endfunction
function Ivn_EscudoPon takes integer p returns nothing
    local unit h = Game_Hero[p]
    if Ive_D[p] == null and h != null then
        set Ive_D[p] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'dumi', GetUnitX(h), GetUnitY(h), 270.)
        call SetUnitX(Ive_D[p], GetUnitX(h))
        call SetUnitY(Ive_D[p], GetUnitY(h))
        call SetUnitAnimationByIndex(Ive_D[p], 90)
        call SetUnitFlyHeight(Ive_D[p], 0., 0.)
        set Ive_Fx[p] = AddSpecialEffectTarget("Abilities\\Spells\\Human\\ManaShield\\ManaShieldCaster.mdl", Ive_D[p], "origin")
    endif
    if Ive_Seg == null then
        set Ive_Seg = CreateTimer()
    endif
    call TimerStart(Ive_Seg, 0.03, true, function Ivn_EscudoSigue)
    set h = null
endfunction
function Ivn_EscudoQuita takes integer p returns nothing
    if Ive_Fx[p] != null then
        call DestroyEffect(Ive_Fx[p])
        set Ive_Fx[p] = null
    endif
    if Ive_D[p] != null then
        call ShowUnit(Ive_D[p], false)
        call RemoveUnit(Ive_D[p])
        set Ive_D[p] = null
    endif
endfunction''')
cambia_en('Ivn_EscudoFin', '''    if Ive_Fx[p] != null then
        call DestroyEffect(Ive_Fx[p])
        set Ive_Fx[p] = null
    endif
''', '''    call Ivn_EscudoQuita(p)
''')
for fn in ('Ivn_Escudo', 'Ivn_EscudoEn'):
    cambia_en(fn, '''    if Ive_Fx[p] == null then
        set Ive_Fx[p] = AddSpecialEffectTarget("Abilities\\\\Spells\\\\Human\\\\ManaShield\\\\ManaShieldCaster.mdl", Game_Hero[p], "origin")
    endif
''', '''    call Ivn_EscudoPon(p)
''')

# ---------------------------------------------------------------- Raising Heart: enganche en Q W E R
antes_funcion('Ivn_QLanzar', '''// v28p: Raising Heart (pasiva 104). Al lanzar Q, W, E o R: 40 % Starlight Breaker (cada 8 s como mucho); si no,
// 70 % Excellion Buster (cada 3 s como mucho). La técnica la hace Ivh_Nuevo (más abajo) hacia Cop_PX/Cop_PY.
function Ivn_Corazon takes integer p returns nothing
    local real ahora = TimerGetElapsed(s__RapidPair_clock)
    local integer tipo = 0
    if p < 0 or p > 7 or Tec_Niv[p * 200 + 104] <= 0 or GetUnitTypeId(Game_Hero[p]) != 'hIvb' then
        return
    endif
    if ahora >= Ivh_CdS[p] and GetRandomInt(1, 100) <= 40 then
        set tipo = 2
        set Ivh_CdS[p] = ahora + 8.
    elseif ahora >= Ivh_CdE[p] and GetRandomInt(1, 100) <= 70 then
        set tipo = 1
        set Ivh_CdE[p] = ahora + 3.
    endif
    if tipo == 0 then
        return
    endif
    set Ivh_QP = p
    set Ivh_QT = tipo
    set Ivh_QX = Cop_PX
    set Ivh_QY = Cop_PY
    call ExecuteFunc("Ivh_Nuevo")
endfunction''')
cambia_en('Ivn_QLanzar', '''    call Cop_Punto(150., 1200.)
''', '''    call Cop_Punto(150., 1200.)
    call Ivn_Corazon(p)
''')
cambia_en('Ivn_WLanzar', '''    call Cop_Punto(150., 900.)
''', '''    call Cop_Punto(150., 900.)
    call Ivn_Corazon(p)
''')
cambia_en('Ivn_Fenix', '''    call Cop_Punto(150., 1000.)
''', '''    call Cop_Punto(150., 1000.)
    call Ivn_Corazon(p)
''')
cambia_en('Ivn_Ocaso', '''    call Ivn_OcasoEn(p, 1.)
''', '''    call Ivn_Corazon(p)
    call Ivn_OcasoEn(p, 1.)
''')

# ---------------------------------------------------------------- Plumas ardientes: marcas (antes de Cop_Area)
antes_funcion('Cop_Area', '''// v28p: Plumas ardientes (pasiva 93 del Fénix): marca o renueva la quemadura de u (hasta 3). Sólo listas; el daño y el
// espíritu los hace Fpl_Tick (más abajo), así el daño de un espíritu no lanza otro dentro del mismo golpe.
function Fpl_Marca takes integer p, unit u returns nothing
    local integer i = 0
    if p < 0 or p > 7 or u == null or GetUnitTypeId(Game_Hero[p]) != 'hFnx' or Tec_Niv[p * 200 + 93] <= 0 then
        return
    endif
    if GetWidgetLife(u) <= 0.405 then
        return
    endif
    loop
        exitwhen i >= Fpl_N
        if Fpl_U[i] == u and Fpl_P[i] == p then
            set Fpl_T[i] = 12
            if Fpl_C[i] < 3 then
                set Fpl_C[i] = Fpl_C[i] + 1
                if Fpl_C[i] == 3 then
                    set Fpl_L[i] = true
                endif
            endif
            return
        endif
        set i = i + 1
    endloop
    if Fpl_N >= 64 then
        return
    endif
    set Fpl_U[i] = u
    set Fpl_P[i] = p
    set Fpl_C[i] = 1
    set Fpl_T[i] = 12
    set Fpl_L[i] = false
    set Fpl_Fx[i] = AddSpecialEffectTarget("Abilities\\\\Spells\\\\Other\\\\BreathOfFire\\\\BreathOfFireDamage.mdl", u, "chest")
    set Fpl_N = i + 1
    if i == 0 then
        call ExecuteFunc("Fpl_Arrancar")
    endif
endfunction''')
cambia_en('Cop_Area', '''                call Barras_Golpe(src, u)
                set Cop_oSuma = Cop_oSuma + d
''', '''                call Barras_Golpe(src, u)
                set Cop_oSuma = Cop_oSuma + d
                // v28p: Plumas ardientes.
                call Fpl_Marca(p, u)
''')
cambia('''        if Prc_P >= 0 and Prc_P <= 11 and ( GetUnitTypeId(Game_Hero[Prc_P]) == 'h005' or GetUnitTypeId(Game_Hero[Prc_P]) == 'h006' or GetUnitTypeId(Game_Hero[Prc_P]) == 'hIvb' ) then''',
       '''        if Prc_P >= 0 and Prc_P <= 11 and ( GetUnitTypeId(Game_Hero[Prc_P]) == 'h005' or GetUnitTypeId(Game_Hero[Prc_P]) == 'h006' or GetUnitTypeId(Game_Hero[Prc_P]) == 'hIvb' or GetUnitTypeId(Game_Hero[Prc_P]) == 'hFnx' ) then''')
cambia_en('Prc_Golpe', '''    if h == null or Prc_T == null or not UnitAlive(h) or ahora < Prc_Listo[p] then
        set h = null
        return
    endif
''', '''    // v28p: el Fénix sólo marca Plumas ardientes en cada impacto.
    if t == 'hFnx' then
        call Fpl_Marca(p, Prc_T)
        set h = null
        return
    endif
    if h == null or Prc_T == null or not UnitAlive(h) or ahora < Prc_Listo[p] then
        set h = null
        return
    endif
''')

# ---------------------------------------------------------------- Renacer: huevo M 1 en Fnx_PasoHuevo
cambia_en('Fnx_PasoHuevo', '''    set Fnx_K[i] = k
    // v28c: lo que lanza el huevo (Q, W y rayos) pega ×1,5 por venir de la R.
    set Cop_Fac = Fnx_Fac[i] * 1.5
''', '''    set Fnx_K[i] = k
    // v28p: Renacer (M 1): el huevo va con el Fénix; si cae o cambia de cuerpo, acaba ya.
    if Fnx_M[i] == 1 then
        set b = Game_Hero[p]
        if b == null or not UnitAlive(b) or GetUnitTypeId(b) != 'hFnx' then
            set k = Fnx_NT[i]
            set Fnx_K[i] = k
        else
            set x = GetUnitX(b)
            set y = GetUnitY(b)
            set Fnx_TX[i] = x
            set Fnx_TY[i] = y
            call SetUnitX(Fnx_U[i], x)
            call SetUnitY(Fnx_U[i], y)
            call SetUnitX(Fnx_U2[i], x)
            call SetUnitY(Fnx_U2[i], y)
            set z = Cop_Z(x, y) + 290.
        endif
    endif
    // v28c: lo que lanza el huevo (Q, W y rayos) pega ×1,5 por venir de la R (v28p: ×1 en Renacer).
    set Cop_Fac = Fnx_Fac[i] * (1.5 - 0.5 * I2R(Fnx_M[i]))
''')
cambia_en('Fnx_PasoHuevo', '''        set Cop_Fac = Fnx_Fac[i]
        if Fnx_SonR[p] != null then
            call StopSound(Fnx_SonR[p], false, true)
        endif
        call Fnx_Explota(p, x, y)
''', '''        set Cop_Fac = Fnx_Fac[i]
        if Fnx_SonR[p] != null and Fnx_M[i] == 0 then
            call StopSound(Fnx_SonR[p], false, true)
        endif
        // v28p: Renacer estalla a la mitad (área y daño).
        if Fnx_M[i] == 1 then
            set Cop_AFac = Fnx_AFac[i] * 0.5
        endif
        call Fnx_Explota(p, x, y)
''')
cambia_en('Fnx_PasoHuevo', '''        call Cop_Area(p, null, 0., x, y, 1100., 1500.)
        call Cop_Opc()
''', '''        set Cop_AFac = Fnx_AFac[i]
        call Cop_Area(p, null, 0., x, y, 1100. * (1. - 0.5 * I2R(Fnx_M[i])), 1500. * (1. - 0.5 * I2R(Fnx_M[i])))
        call Cop_Opc()
        // v28p: fin de Renacer: vuelve a ser vulnerable (salvo en el descanso) y con la vida llena.
        if Fnx_M[i] == 1 then
            set Fnr_On[p] = false
            set b = Game_Hero[p]
            if b != null and GetUnitTypeId(b) == 'hFnx' then
                call SetUnitInvulnerable(b, Ronda_Descanso)
                if UnitAlive(b) then
                    call SetWidgetLife(b, GetUnitState(b, UNIT_STATE_MAX_LIFE))
                endif
            endif
        endif
''')
cambia_en('Fnx_PasoHuevo', '''            if Fnx_HB[i * 4 + j] == null then
''', '''            // v28p: Renacer sólo con 2 rayos.
            if Fnx_HB[i * 4 + j] == null and ( Fnx_M[i] == 0 or j < 2 ) then
''')
cambia_en('Fnx_PasoHuevo', '''    if k >= 30 and ModuloInteger(k - 30, 20) == 0 then
''', '''    // v28p: Renacer, la mitad de seguido (cada 40 pasos).
    if k >= 30 and ModuloInteger(k - 30, 20 + 20 * Fnx_M[i]) == 0 then
''')
cambia_en('Fnx_PasoHuevo', '''            if ModuloInteger((k - 30) / 20, 3) == 0 then
''', '''            if ModuloInteger((k - 30) / (20 + 20 * Fnx_M[i]), 3) == 0 then
''')

# ---------------------------------------------------------------- funciones nuevas antes de Prc_Golpe
antes_funcion('Prc_Golpe', r'''// v28p: Renacer (pasiva 94): huevo de 5 s sobre el Fénix (Fnx_PasoHuevo con Fnx_M 1), invulnerable.
function Fnx_Renacer takes integer p returns nothing
    local unit h = Game_Hero[p]
    local real x = GetUnitX(h)
    local real y = GetUnitY(h)
    local integer i = Fnx_Nueva(4, p)
    if i < 0 then
        set h = null
        return
    endif
    set Fnx_M[i] = 1
    set Fnx_TX[i] = x
    set Fnx_TY[i] = y
    set Fnx_NT[i] = 167
    set Fnx_U[i] = Fnx_Dumi(x, y, 60., 3.)
    set Fnx_E2[i] = AddSpecialEffectTarget("war3mapImported\\OrbFireX.mdx", Fnx_U[i], "origin")
    set Fnx_U2[i] = Fnx_Dumi(x, y, 0., 2.)
    set Fnx_E[i] = AddSpecialEffectTarget("war3mapImported\\Warmth.mdx", Fnx_U2[i], "origin")
    set Fnx_E3[i] = AddSpecialEffectTarget("war3mapImported\\PhoenixDown_2.mdx", Fnx_U2[i], "origin")
    call Fnx_Efe("war3mapImported\\FireNova2.mdx", x, y, 0., 1.5, 20)
    call Son_3D("Units\\Human\\Phoenix\\PhoenixToEgg.wav", x, y, 120, "SpellsEAX", Player(p))
    call SetUnitInvulnerable(h, true)
    set Fnr_On[p] = true
    set Fnr_Fin[p] = TimerGetElapsed(s__RapidPair_clock) + 6.
    call Fnx_Arrancar()
    set h = null
endfunction

// v28p: Plumas ardientes: cada 0,25 s; daño cada 1 s (60 por quemadura × factor) y, con 3, un espíritu de W.
function Fpl_Quitar takes integer i returns nothing
    local integer n = Fpl_N - 1
    if Fpl_Fx[i] != null then
        call DestroyEffect(Fpl_Fx[i])
    endif
    set Fpl_U[i] = Fpl_U[n]
    set Fpl_P[i] = Fpl_P[n]
    set Fpl_C[i] = Fpl_C[n]
    set Fpl_T[i] = Fpl_T[n]
    set Fpl_L[i] = Fpl_L[n]
    set Fpl_Fx[i] = Fpl_Fx[n]
    set Fpl_U[n] = null
    set Fpl_Fx[n] = null
    set Fpl_N = n
endfunction
function Fpl_Tick takes nothing returns nothing
    local integer i = Fpl_N - 1
    local integer p
    local unit u
    local unit h
    local real d
    local real ahora = TimerGetElapsed(s__RapidPair_clock)
    set Fpl_Paso = Fpl_Paso + 1
    loop
        exitwhen i < 0
        set u = Fpl_U[i]
        set p = Fpl_P[i]
        set Fpl_T[i] = Fpl_T[i] - 1
        if GetUnitTypeId(u) == 0 or GetWidgetLife(u) <= 0.405 or Fpl_T[i] <= 0 then
            call Fpl_Quitar(i)
        else
            if ModuloInteger(Fpl_Paso, 4) == 0 and Fpl_C[i] > 0 then
                set Cop_Fac = Tec_FacAb(p, 'AFqP')
                set d = Her_Dano(p, 60. * I2R(Fpl_C[i]) * Cop_Fac)
                call UnitDamageTarget(Cop_Fuente(p), u, d, false, false, Dano_Ataque(6), Dano_TipoArma, null)
                call Barras_Golpe(Cop_Fuente(p), u)
            endif
            set h = Game_Hero[p]
            if Fpl_L[i] and ahora >= Fpl_Cd[p] and h != null and UnitAlive(h) and GetUnitTypeId(h) == 'hFnx' and GetWidgetLife(u) > 0.405 then
                set Fpl_Cd[p] = ahora + 1.5
                set Fpl_L[i] = false
                set Fpl_C[i] = 0
                set Cop_Fac = Tec_FacAb(p, 'AFqP')
                call Fnx_Bola(p, 0, GetUnitX(h), GetUnitY(h), GetUnitX(u), GetUnitY(u))
                call Fnx_Arrancar()
            endif
        endif
        set i = i - 1
    endloop
    set Cop_Fac = 1.
    set Cop_AFac = 1.
    if Fpl_N <= 0 then
        set Fpl_N = 0
        call PauseTimer(Fpl_Reloj)
    endif
    set u = null
    set h = null
endfunction
function Fpl_Arrancar takes nothing returns nothing
    if Fpl_Reloj == null then
        set Fpl_Reloj = CreateTimer()
    endif
    call TimerStart(Fpl_Reloj, 0.25, true, function Fpl_Tick)
endfunction

// v28p: Raising Heart. Pieza de efecto mirando a ang (la dumi gira el modelo pegado).
function Ivh_Dumi takes real x, real y, real z, real s, real ang returns unit
    local unit u = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'dumi', x, y, ang * bj_RADTODEG)
    call SetUnitX(u, x)
    call SetUnitY(u, y)
    call SetUnitAnimationByIndex(u, 90)
    call SetUnitScale(u, s, s, s)
    call SetUnitFlyHeight(u, z, 0.)
    return u
endfunction
// Los círculos y el rayo no tienen Death: se esconde la dumi y se quita a 1 s.
function Ivh_Soltar takes unit u, effect e returns nothing
    if e != null then
        call DestroyEffect(e)
    endif
    if u != null then
        call ShowUnit(u, false)
        call Fnx_Soltar(u, 10)
    endif
endfunction
function Ivh_Quitar takes integer i returns nothing
    local integer n = Ivh_N - 1
    call Ivh_Soltar(Ivh_U1[i], Ivh_E1[i])
    call Ivh_Soltar(Ivh_U2[i], Ivh_E2[i])
    call Ivh_Soltar(Ivh_U3[i], Ivh_E3[i])
    call Ivh_Soltar(Ivh_U4[i], Ivh_E4[i])
    set Ivh_P[i] = Ivh_P[n]
    set Ivh_T[i] = Ivh_T[n]
    set Ivh_K[i] = Ivh_K[n]
    set Ivh_A[i] = Ivh_A[n]
    set Ivh_X[i] = Ivh_X[n]
    set Ivh_Y[i] = Ivh_Y[n]
    set Ivh_Fac[i] = Ivh_Fac[n]
    set Ivh_AFac[i] = Ivh_AFac[n]
    set Ivh_U1[i] = Ivh_U1[n]
    set Ivh_U2[i] = Ivh_U2[n]
    set Ivh_U3[i] = Ivh_U3[n]
    set Ivh_U4[i] = Ivh_U4[n]
    set Ivh_E1[i] = Ivh_E1[n]
    set Ivh_E2[i] = Ivh_E2[n]
    set Ivh_E3[i] = Ivh_E3[n]
    set Ivh_E4[i] = Ivh_E4[n]
    set Ivh_U1[n] = null
    set Ivh_U2[n] = null
    set Ivh_U3[n] = null
    set Ivh_U4[n] = null
    set Ivh_E1[n] = null
    set Ivh_E2[n] = null
    set Ivh_E3[n] = null
    set Ivh_E4[n] = null
    set Ivh_N = n
endfunction
// Rayo de (x, y) hacia ang: escala s (largo 1000·s), radio de daño r, daño dano.
function Ivh_Rayo takes integer i, real bx, real by, real s, real r, real dano returns nothing
    local integer p = Ivh_P[i]
    local real a = Ivh_A[i]
    set Ivh_U4[i] = Ivh_Dumi(bx, by, 120. + 20. * s, s, a)
    set Ivh_E4[i] = AddSpecialEffectTarget("war3mapImported\\RhRayo.mdx", Ivh_U4[i], "origin")
    call Son_3D("Abilities\\Spells\\Orc\\LightningBolt\\LightningBolt.wav", bx, by, 120, "SpellsEAX", Player(p))
    call Cop_Opc()
    set Cop_oSeg = true
    set Cop_oX2 = bx + 1000. * s * Cos(a)
    set Cop_oY2 = by + 1000. * s * Sin(a)
    call Cop_Area(p, null, a, bx, by, r, dano)
    call Cop_Opc()
endfunction
function Ivh_Tick takes nothing returns nothing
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
            // Excellion Buster: rayo a los 0,25 s (1000 de largo, 350 en 150); se esconde a 1 s (el modelo repite).
            if k == 5 then
                call Ivh_Rayo(i, x + 60. * Cos(a), y + 60. * Sin(a), 1., 150., 350.)
            elseif k == 24 then
                call Ivh_Soltar(Ivh_U4[i], Ivh_E4[i])
                set Ivh_U4[i] = null
                set Ivh_E4[i] = null
            elseif k >= 30 then
                set fin = true
            endif
        else
            // Starlight Breaker: la esfera crece 3 s (×1 a ×5), luego el rayo de 2000 (1000 en 300).
            if k < 60 then
                set s = 1. + 4. * I2R(k) / 60.
                call SetUnitScale(Ivh_U3[i], s, s, s)
                if ModuloInteger(k, 20) == 1 then
                    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Items\\VampiricPotion\\VampPotionCaster.mdl", x, y))
                endif
            elseif k == 60 then
                call Ivh_Soltar(Ivh_U3[i], Ivh_E3[i])
                set Ivh_U3[i] = null
                set Ivh_E3[i] = null
                call Fnx_Efe("Abilities\\Spells\\Human\\Thunderclap\\ThunderClapCaster.mdl", x + 150. * Cos(a), y + 150. * Sin(a), 0., 1.5, 20)
                call Son_3D("Abilities\\Spells\\Human\\MassTeleport\\MassTeleportTarget.wav", x, y, 120, "SpellsEAX", Player(Ivh_P[i]))
                call Ivh_Rayo(i, x + 100. * Cos(a), y + 100. * Sin(a), 2., 300., 1000.)
            elseif k == 79 then
                call Ivh_Soltar(Ivh_U4[i], Ivh_E4[i])
                set Ivh_U4[i] = null
                set Ivh_E4[i] = null
            elseif k >= 90 then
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
endfunction
// Llamada desde Ivn_Corazon con ExecuteFunc (datos en Ivh_Q*). Guarda y repone el estado Cop_* de la técnica.
function Ivh_Nuevo takes nothing returns nothing
    local integer p = Ivh_QP
    local unit h = Game_Hero[p]
    local integer i = Ivh_N
    local real f = Cop_Fac
    local real af = Cop_AFac
    local real hx = Cop_HX
    local real hy = Cop_HY
    local real la = Cop_LA
    local real ld = Cop_LD
    local real px = Cop_PX
    local real py = Cop_PY
    local real x0
    local real y0
    local real a
    local real x
    local real y
    local real lado = 2. * I2R(GetRandomInt(0, 1)) - 1.
    if i >= 16 or h == null then
        set h = null
        return
    endif
    set Ivh_N = i + 1
    set x0 = GetUnitX(h)
    set y0 = GetUnitY(h)
    set a = Atan2(Ivh_QY - y0, Ivh_QX - x0)
    if (Ivh_QX - x0) * (Ivh_QX - x0) + (Ivh_QY - y0) * (Ivh_QY - y0) < 2500. then
        set a = GetUnitFacing(h) * bj_DEGTORAD
    endif
    set x = x0 + 130. * Cos(a + lado * bj_PI / 2.)
    set y = y0 + 130. * Sin(a + lado * bj_PI / 2.)
    set Ivh_P[i] = p
    set Ivh_T[i] = Ivh_QT
    set Ivh_K[i] = 0
    set Ivh_A[i] = a
    set Ivh_X[i] = x
    set Ivh_Y[i] = y
    set Ivh_Fac[i] = Tec_FacAb(p, 'AIqH')
    set Ivh_AFac[i] = Cop_AFac
    set Ivh_U3[i] = null
    set Ivh_E3[i] = null
    set Ivh_U4[i] = null
    set Ivh_E4[i] = null
    // La copia (fantasma azul de Cop_Gesto) junto a Ivan, mirando al punto.
    set Cop_HX = x
    set Cop_HY = y
    set Cop_LA = a
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\MassTeleport\\MassTeleportCaster.mdl", x, y))
    if Ivh_QT == 2 then
        call Cop_Gesto(p, 'hCpI', "spell channel", 150)
        set Ivh_U1[i] = Ivh_Dumi(x, y, 5., 3.4, a)
        set Ivh_U2[i] = Ivh_Dumi(x + 90. * Cos(a), y + 90. * Sin(a), 140., 2., a)
        set Ivh_U3[i] = Ivh_Dumi(x + 150. * Cos(a), y + 150. * Sin(a), 140., 1., a)
        set Ivh_E3[i] = AddSpecialEffectTarget("Abilities\\Weapons\\FarseerMissile\\FarseerMissile.mdl", Ivh_U3[i], "origin")
        call Son_3D("Abilities\\Spells\\NightElf\\Starfall\\StarfallCaster1.wav", x, y, 120, "SpellsEAX", Player(p))
    else
        call Cop_Gesto(p, 'hCpI', "spell", 50)
        set Ivh_U1[i] = Ivh_Dumi(x, y, 5., 1.6, a)
        set Ivh_U2[i] = Ivh_Dumi(x + 70. * Cos(a), y + 70. * Sin(a), 120., 1.1, a)
    endif
    set Ivh_E1[i] = AddSpecialEffectTarget("war3mapImported\\RhCirculo.mdx", Ivh_U1[i], "origin")
    set Ivh_E2[i] = AddSpecialEffectTarget("war3mapImported\\RhCirculoV.mdx", Ivh_U2[i], "origin")
    call Cop_Arrancar()
    if Ivh_Reloj == null then
        set Ivh_Reloj = CreateTimer()
    endif
    if i == 0 then
        call TimerStart(Ivh_Reloj, 0.05, true, function Ivh_Tick)
    endif
    set Cop_Fac = f
    set Cop_AFac = af
    set Cop_HX = hx
    set Cop_HY = hy
    set Cop_LA = la
    set Cop_LD = ld
    set Cop_PX = px
    set Cop_PY = py
    set h = null
endfunction
''')

# ---------------------------------------------------------------- Renacer: disparo en Gua_Tick
cambia_en('Gua_Tick', '''        set p = p + 1
    endloop
''', '''        // v28p: Renacer (Fénix): con menos del 25 % de vida, cada 60 s; al caer o morir la recarga vuelve a 0.
        if h != null and GetUnitTypeId(h) == 'hFnx' then
            set this = s__RapidPair_fromController(Game_Ctrl[p])
            if Fnr_On[p] and TimerGetElapsed(s__RapidPair_clock) > Fnr_Fin[p] then
                // seguro: si el huevo no acabó (lista llena o cambio de mapa), quitar la invulnerabilidad.
                set Fnr_On[p] = false
                call SetUnitInvulnerable(h, Ronda_Descanso)
            endif
            if not UnitAlive(h) or this == 0 or s__RapidPair_down[this] then
                set Fnr_Cd[p] = 0.
            elseif Tec_Niv[p * 200 + 94] > 0 and not Fnr_On[p] and TimerGetElapsed(s__RapidPair_clock) >= Fnr_Cd[p] and GetWidgetLife(h) < 0.25 * GetUnitState(h, UNIT_STATE_MAX_LIFE) then
                set Fnr_Cd[p] = TimerGetElapsed(s__RapidPair_clock) + 60.
                set Cop_Fac = Tec_FacAb(p, 'AFqR')
                call Fnx_Renacer(p)
                set Cop_Fac = 1.
                set Cop_AFac = 1.
            endif
        endif
        set p = p + 1
    endloop
''')

# ---------------------------------------------------------------- precarga de los modelos nuevos
cambia('''    call Preload("war3mapImported\\\\NuclearExplosion.mdx")
''', '''    call Preload("war3mapImported\\\\NuclearExplosion.mdx")
    // v28p: Raising Heart.
    call Preload("war3mapImported\\\\RhRayo.mdx")
    call Preload("war3mapImported\\\\RhCirculo.mdx")
    call Preload("war3mapImported\\\\RhCirculoV.mdx")
''')

assert U('function Ivh_Nuevo') in src and src.index(U('function Ivn_Corazon')) < src.index(U('function Ivn_QLanzar'))
assert src.index(U('function Fpl_Marca')) < src.index(U('function Cop_Area'))
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v28p: j listo')
