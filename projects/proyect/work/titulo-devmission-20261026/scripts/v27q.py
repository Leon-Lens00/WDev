#!/usr/bin/env python3
"""v27q (29/11/2026), sobre v27p. Vida de jefe por jugador +35 %, menos subida entre waves; Q y W de Ivan cada 0,5 s.

Leon: "por jugaor subira ahora un 35%, adicional acortar un poco la subida de vidad entre jefes de wave para que no
sean muy tanken de un jefe a otro / a ivan su su ahora lo casteara su rayo con animacion de channel 5 veces cada 0,5, su
W tambien sera 0.5 en lugar de 1 segundo".
- Jefes: por jugador de más +35 % (antes +100 %: ×J). También el jefe-élite de la wave 1 en Rush y, fuera de Rush, el
  jefe-élite (antes media vida de jefe por jugador).
- Subida entre waves: Jefe_VidaBase. Rush, desde la wave 1 (2676, como antes) +100 por wave (antes +169); fuera de
  Rush 2000 + 100 (t − 2) (antes 169).
- Q de Ivan (copia lanzada, también la de su pasiva): al caer, «spell channel» y 5 rayos cada 0,5 s (17 pasos), cada
  uno con su daño de antes. W: novas cada 0,5 s (antes 1 s).
Uso: v27q.py ENTRADA_V27P.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def funcion(nombre):
    m = re.search(r'^( *)function ' + re.escape(nombre) + r' takes[^\n]*\n', src, re.M)
    assert m, nombre
    fin = src.index('\n' + m.group(1) + 'endfunction\n', m.end()) + len(m.group(1)) + len('endfunction\n') + 1
    return src[m.start():fin]


def cambia_en(nombre, viejo, nuevo):
    global src
    f = funcion(nombre)
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(f) == 1 and f.count(viejo) == 1, (nombre, f.count(viejo), viejo[:120])
    src = src.replace(f, f.replace(viejo, nuevo))


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:200])
    src = src.replace(viejo, nuevo)


def antes_funcion(nombre, texto):
    global src
    f = funcion(nombre)
    assert src.count(f) == 1
    src = src.replace(f, U(texto) + f)


assert 'Jefe_VidaBase' not in src
antes_funcion('DevFuego_Aparece', '''// v27q: vida base del jefe de la tanda t (Jefe_TandaV). Rush: la de la wave 1 (2676) +100 por wave; si no,
// 2000 + 100 (t - 2). Antes 2000 + 169 (t - 2) en los dos.
function Jefe_VidaBase takes nothing returns real
    if Rush_Modo then
        return 2676. + 100. * (Jefe_TandaV() - 6)
    endif
    return 2000. + 100. * (Jefe_TandaV() - 2)
endfunction

// v27q: factor de vida por jugadores (+35 % por jugador de más; antes ×J).
function Jefe_JugF takes nothing returns real
    return 1. + 0.35 * (IMaxBJ(1, Jefe_JugVida) - 1)
endfunction

''')
cambia_en('Mut_Aparece', 'call BM_VidaMax(u, R2I(GetUnitState(u, UNIT_STATE_MAX_LIFE) * ((2000. + 169. * (Jefe_TandaV() - 2)) / (400. + 1200. * (RazaJ_K(id) + 1)) - 1.) + 0.5))',
          'call BM_VidaMax(u, R2I(GetUnitState(u, UNIT_STATE_MAX_LIFE) * (Jefe_VidaBase() / (400. + 1200. * (RazaJ_K(id) + 1)) - 1.) + 0.5))')
cambia_en('Mut_Aparece', '''    if g == 0 and RazaJ_K(id) >= 0 and Jefe_JugVida > 1 then
        call BM_VidaMax(u, R2I(GetUnitState(u, UNIT_STATE_MAX_LIFE) * (Jefe_JugVida - 1) + 0.5))''', '''    // v27q: +35 % por jugador de más.
    if g == 0 and RazaJ_K(id) >= 0 and Jefe_JugVida > 1 then
        call BM_VidaMax(u, R2I(GetUnitState(u, UNIT_STATE_MAX_LIFE) * (Jefe_JugF() - 1.) + 0.5))''')
# Jefe-élite (bits de DevFuego).
cambia('set n=R2I(( ( 2000. + 169. * ( Jefe_TandaV() - 2 ) ) * IMaxBJ(1, Jefe_JugVida) - 320. ) / 10. + 0.5)',
       'set n=R2I(( Jefe_VidaBase() * Jefe_JugF() - 320. ) / 10. + 0.5)')
cambia('set n=R2I(( 0.50 * ( 400. + 1200. * Rush_Tanda() ) * IMaxBJ(1, DevWave_Jug) - 320. ) / 10. + 0.5)',
       'set n=R2I(( 0.50 * ( 400. + 1200. * Rush_Tanda() ) * ( 1. + 0.35 * ( IMaxBJ(1, DevWave_Jug) - 1 ) ) - 320. ) / 10. + 0.5)')
assert src.index('function Jefe_JugF takes') < src.index('set n=R2I(( Jefe_VidaBase() * Jefe_JugF()')
assert src.index('function Jefe_TandaV takes') < src.index('function Jefe_VidaBase takes')
assert src.index('function Jefe_VidaBase takes') < src.index('function Mut_Aparece takes')

# Q de Ivan: 5 rayos cada 0,5 s con «spell channel».
cambia_en('Ivn_LanzaTick', '''                if Ivl_T[i] == 1 then
                    call SetUnitAnimation(u, "spell")
                    call Ivn_QDesde(p, x, y, 900., Ivl_M[i])
                    // Se va a los 0,6 s.
                    set Ivl_NT[i] = 20
                else''', '''                if Ivl_T[i] == 1 then
                    // v27q: canaliza 5 rayos, uno cada 0,5 s (antes uno con «spell»).
                    call SetUnitAnimation(u, "spell channel")
                    set Ivl_N[i] = 0
                    set Ivl_K[i] = 17
                else''')
cambia_en('Ivn_LanzaTick', '''                    // v27l: novas cada 1 s (33 pasos; antes 13).
                    set Ivl_NT[i] = 33
                    set Ivl_K[i] = 33''', '''                    // v27q: novas cada 0,5 s (17 pasos; v27l 33).
                    set Ivl_NT[i] = 17
                    set Ivl_K[i] = 17''')
cambia_en('Ivn_LanzaTick', '''            if Ivl_T[i] == 1 then
                if Ivl_K[i] >= Ivl_NT[i] then
                    set Ivl_Fase[i] = 2
                    set Ivl_K[i] = 0
                endif
            elseif Ivl_K[i] >= 33 then
                // Cinco novas cada 1 s, cada una más grande.''', '''            if Ivl_T[i] == 1 then
                if Ivl_K[i] >= 17 then
                    set Ivl_K[i] = 0
                    set Ivl_N[i] = Ivl_N[i] + 1
                    set Cop_AFac = Ivl_AFac[i]
                    call Ivn_QDesde(p, GetUnitX(u), GetUnitY(u), 900., Ivl_M[i])
                    if Ivl_N[i] >= 5 then
                        set Ivl_Fase[i] = 2
                        set Ivl_K[i] = 0
                    endif
                endif
            elseif Ivl_K[i] >= 17 then
                // Cinco novas cada 0,5 s (v27q), cada una más grande.''')
cambia('''    set Hab_L[856] = "Lanza una copia de Ivan al punto. Al"
    set Hab_L[857] = "caer suelta un rayo que salta entre"
    set Hab_L[858] = "enemigos: 4 en T1 y uno más por tier"
    set Hab_L[859] = "(10 en T7). Cada salto daña al"
    set Hab_L[860] = "enemigo y a los de su lado."
    set Hab_L[861] = ""
''', '''    set Hab_L[856] = "Lanza una copia de Ivan al punto. Al"
    set Hab_L[857] = "caer canaliza 5 rayos, uno cada 0,5 s,"
    set Hab_L[858] = "que saltan entre enemigos: 4 en T1 y"
    set Hab_L[859] = "uno más por tier (10 en T7). Cada salto"
    set Hab_L[860] = "daña al enemigo y a los de su lado."
    set Hab_L[861] = ""
''')
cambia('''    set Hab_L[864] = "Lanza una copia de Ivan al punto. Al"
    set Hab_L[865] = "caer suelta 5 novas de hielo, cada una"
''', '''    set Hab_L[864] = "Lanza una copia de Ivan al punto. Al"
    set Hab_L[865] = "caer suelta 5 novas, una cada 0,5 s y"
''')

var = ''
mm = re.search(r'call Reg\("inicio v27p-([a-z0-9-]+)"\)', src)
if mm:
    var = mm.group(1)
    cambia('call Reg("inicio v27p-%s")' % var, 'call Reg("inicio v27q-%s")' % var)
for x, y in (('call PreloadGenEnd("lat\\\\v27p-1.txt")', 'call PreloadGenEnd("lat\\\\v27q-1.txt")'),
             ('"lat\\\\v27p-lan-j"', '"lat\\\\v27q-lan-j"'),
             ('"lat\\\\v27p-registro-j"', '"lat\\\\v27q-registro-j"')):
    assert src.count(x) <= 1, x
    src = src.replace(x, y)
assert 'v27p-' not in re.sub(r'//[^\n]*', '', src), 'quedan nombres v27p'
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v27q: jefes +35 %/jugador y +100/wave; Q y W de Ivan cada 0,5 s', var and '(registro %s)' % var)
