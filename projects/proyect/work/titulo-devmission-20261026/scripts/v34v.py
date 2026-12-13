#!/usr/bin/env python3
"""v34v (09/12/2026), sobre v34u (y v34u-8). Fase 1 de docs/planes/devmission-tienda-niveles.md (reglas, sin la
interfaz de la tienda). Leon: «regresemos las R a como estaban, como definitiva ... dejemos sus adicionales que ganan
por nivel ... cargada ahora pasa a ser un nivel, recarga solo permite lanzar ahora un misil con la A, los jugadores
vuelven a tener todos sus poderes pero a nivel 1, solo se podra subir de nivel ahora comprando ... la carga tambien
sera una mejora ... al comprarla se recarga sola ... rafaga de 1.5 segundo de escopeta franco ... CD».
- R entera (sin ×0,4 ni el corte de v34u). Q W E R a nivel 1 desde el inicio; niveles 2-5 sólo comprados; nivel 5 =
  la forma cargada con el daño normal (Tauren: sus valores cargados ×0,2). Sin botones cargados ni aprender por mapa.
- Carga: mejora comprada (3 niveles, se llena sola en 5/4/3 s; el 3 hace el disparo ×15 y más grande); sin T.
- Ráfaga: mejora de 4 niveles; con la recarga lista (17/14/11/8 s), el disparo abre 1,5 s en que la escopeta y el
  franco disparan también, a su ritmo y del tier de tu arma.
- Oro (Tnd_Oro): baja 2, élite 15, jefe 150 a todos, 300 al terminar un mapa. Parámetros del héroe comprables.
- Prueba hasta la fase 2: -tienda (lista), -comprar N, -oro (5000); -poderes lo sube todo.
Uso: v34v.py ENTRADA_V34U.j SALIDA.j [--prueba8]
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v34u:' in src and 'v34v:' not in src
prueba8 = sys.argv[3:] == ['--prueba8']
assert sys.argv[3:] in ([], ['--prueba8'])
assert ('v34h-8 (prueba)' in src) == prueba8
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
src0 = src
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


def funcion(nombre):
    m = re.search(r'\n( *)function ' + nombre + r' takes [^\n]*\n.*?\n\1endfunction\n', src, re.S)
    assert m and len(re.findall(r'\n *function ' + nombre + ' takes', src)) == 1, nombre
    return m.group(0)[1:]


def ed(nombre, pares):
    global src
    f = funcion(nombre)
    f2 = f
    for viejo, nuevo in pares:
        assert f2.count(U(viejo)) == 1, (nombre, f2.count(U(viejo)), viejo[:80])
        f2 = f2.replace(U(viejo), U(nuevo))
    assert src.count(f) == 1
    src = src.replace(f, f2)


def antes_de(nombre, nuevo):
    global src
    f = funcion(nombre)
    assert src.count('\n' + f) == 1
    src = src.replace('\n' + f, '\n' + U(nuevo) + f)


# --- globales ---
cambia('integer Tec_RC = 0\n', '''integer Tec_RC = 0
// v34v: tienda (fase 1). Tnd_Niv[p*16+m]: 0-3 Q W E R (1-5), 4 Carga, 5 Ráfaga, 6-13 parámetros del héroe.
integer array Tnd_Niv
integer array Tnd_Max
string array Tnd_Nom
integer Tnd_N = 14
integer Tnd_JP = 0
real array Raf_Hasta
real array Raf_Listo
real array Raf_E
real array Raf_F
''')

# --- la R vuelve a ser entera: sin el corte de v34u ---
ed('Tec_Paso', [('                set Tec_RC = 1\n', ''), ('                set Tec_RC = 0\n', '')])
ed('Ivn_OcasoEn', [('    set Ivo_Rc[s] = Tec_RC > 0 or m < 1.\n', '    set Ivo_Rc[s] = Tec_RC > 0\n')])

# --- Tec_Lanzar: nivel 5 comprado = cargada con el daño normal ---
f = funcion('Tec_Lanzar')
corte = U('    // v34t: todos llevan sus mejoras dentro de cada técnica')
assert f.count(corte) == 1
cola = '''    // v34v: el nivel 5 (comprado en la tienda) es la forma cargada con el daño normal; la R vuelve a ser la definitiva.
    if Tnd_Niv[p * 16 + k] >= 5 then
        set carga = true
        set n = 4
    endif
    set Tec_PLv = IMaxBJ(1, n)
    if carga then
        set Tec_PLv = Tec_PLv + 10
    endif
    if xi >= 63 and xi <= 69 then
        // Tauren: sus valores cargados son ×5 de los normales.
        if carga then
            set m = 0.2
        endif
        call Tec_Uno(p, a, x, y, b, m, 1., false, 0., 0.)
        set Tec_PLv = 0
        set b = null
        return
    endif
    // Lob: la cargada sale siempre desatada.
    if carga and xi >= 48 and xi <= 54 then
        set Lob_Fre[p] = IMaxBJ(Lob_Fre[p], 10)
    endif
    set hx = GetUnitX(Game_Hero[p])
    set hy = GetUnitY(Game_Hero[p])
    call Tec_Uno(p, a, x, y, b, m, r, false, 0., 0.)
    call Tec_Extra(p, a, xi, hx, hy, x, y, m)
    if carga and k == 3 then
        set Tec_PLv = 4
        call Tec_Clones(p, x, y, m)
    endif
    set Tec_PLv = 0
    set b = null
endfunction
'''
f2 = f[:f.index(corte)] + U(cola)
src = src.replace(f, f2)

# --- sin botones cargados ---
ed('Tec_Botones', [('        set v = x >= 0 and Tec_Niv[p * 200 + x] > 0 and Pod_Est[p] == 2 and t >= Tec_CdC[p * 4 + k] and UnitAlive(Game_Hero[p])\n',
                    '        // v34v: sin cargadas aparte (la forma cargada es el nivel 5).\n        set v = false\n')])

# --- niveles comprados: todas a nivel 1 desde el inicio ---
ed('Tec_Recalc', [('            if Tec_Apr[p] > k then\n                set n = IMinBJ(4, 1 + (Tec_Mej[p] - k + 3) / 4)\n            endif\n',
                   '            // v34v: nivel comprado (1-4; el 5 lo mira Tec_Lanzar).\n'
                   '            if Tec_Apr[p] > k then\n                set n = IMinBJ(4, IMaxBJ(1, Tnd_Niv[p * 16 + k]))\n            endif\n')])
ed('Tec_Empezar', [('    // v34r: niveles según lo aprendido en los mapas.\n',
                    '    // v34r: niveles según lo aprendido en los mapas. v34v: las 4 desde el inicio, niveles de la tienda.\n'
                    '    set Tec_Apr[p] = 4\n')])

# --- carga: mejora comprada que se llena sola; sin T ---
ed('Pod_Jugadores', [('        if Pod_Est[p] > 0 then\n', '''        // v34v: con la mejora Carga se llena sola (5/4/3 s); llena, la A dispara el cargado.
        if Pod_Est[p] == 0 and Tnd_Niv[p * 16 + 4] > 0 and UnitAlive(Game_Hero[p]) and Game_Pair[p] != 0 then
            if not s__RapidPair_down[Game_Pair[p]] then
                set Pod_Est[p] = 1
                set Pod_Car[p] = 0.
                set Pod_Fx[p] = AddSpecialEffectTarget("Abilities\\\\Spells\\\\Orc\\\\Purge\\\\PurgeBuffTarget.mdl", Game_Hero[p], "origin")
            endif
        endif
        if Pod_Est[p] > 0 then
'''), ('                if Pod_Car[p] >= 2.5 then\n', '                if Pod_Car[p] >= 6. - I2R(Tnd_Niv[p * 16 + 4]) then\n')])
ed('Pod_Botones', [("    call UnitAddAbility(Game_Ctrl[p], 'PoT0')\n", "    // v34v: sin T (la carga es una mejora de la tienda).\n")])

# --- premio de mapa: oro; sin técnicas ni mejora de carga por mapa ---
ed('Pod_Premio', [('            call Tec_Ganar(p)\n            if Mis_LargaRes == 1 and not Pod_Mejora[p] then\n'
                   '                set Pod_Mejora[p] = true\n                set Pod_Sucio[p] = true\n'
                   '                call Chat_Aviso(Player(p), 12., "|cffffcc00Mejora de carga:|r el disparo cargado (A) hace ×15 y es más grande.")\n'
                   '            endif\n',
                   '            // v34v: 300 de oro por mapa superado (las mejoras se compran en la tienda).\n'
                   '            set Tnd_JP = p\n            call ExecuteFunc("Tnd_Mapa")\n')])
ed('Pod_Chat', [('    set Tec_Apr[p] = 4\n    set Tec_Mej[p] = 12\n    call Tec_Recalc(p)\n    set Pod_Mejora[p] = true\n    set Pod_Sucio[p] = true\n'
                 '    call Chat_Aviso(Player(p), 10., "-poderes: Q W E R al nivel 4 con todas sus mejoras y la mejora de carga. T carga; llena, A y Q W E R salen cargadas.")\n',
                 '    // v34v: todas las mejoras de la tienda al máximo.\n    set Tnd_JP = p\n    call ExecuteFunc("Tnd_Todo")\n')])
cambia('''    call RegisterSpellEffectEvent('PoT0', function Pod_Cargar)\n''',
       '''    call RegisterSpellEffectEvent('PoT0', function Pod_Cargar)\n    call ExecuteFunc("Tnd_Init")\n''')

# --- ráfaga en el disparo básico ---
ed('Arm_Emitir', [('        local integer np= Arm_Perd[w] + Arm_BPerd[p * 7 + c]\n', '''        local integer np= Arm_Perd[w] + Arm_BPerd[p * 7 + c]
        local real rt
        local integer w2
        local integer n2
        local integer lm
'''), ('''                call Arm_Tiro(this , w , angle + GetRandomReal(- disp, disp) * bj_DEGTORAD , range)
            endif
            set n=n + 1
        endloop
''', '''                call Arm_Tiro(this , w , angle + GetRandomReal(- disp, disp) * bj_DEGTORAD , range)
            endif
            set n=n + 1
        endloop
        // v34v: Ráfaga (tienda): con su recarga lista, este disparo abre 1,5 s en que la escopeta y el franco del tier
        // de tu arma disparan también, a su ritmo. Recarga 17/14/11/8 s.
        if Tnd_Niv[p * 16 + 5] > 0 then
            set rt = TimerGetElapsed(s__RapidPair_clock)
            if rt >= Raf_Listo[p] then
                set Raf_Hasta[p] = rt + 1.5
                set Raf_Listo[p] = rt + 20. - 3. * I2R(Tnd_Niv[p * 16 + 5])
                set Raf_E[p] = 0.
                set Raf_F[p] = 0.
            endif
            if rt < Raf_Hasta[p] then
                set lm = s__RapidPair_lastMissile[this]
                if rt >= Raf_E[p] then
                    set w2 = 4 * 7 + ModuloInteger(w, 7)
                    set Raf_E[p] = rt + Arm_Int[w2]
                    call Son_Disparo(s__RapidPair_actor[this] , w2)
                    set n2 = IMaxBJ(1, Arm_Perd[w2])
                    set n = 0
                    loop
                        exitwhen n >= n2
                        if n2 > 1 then
                            call Arm_Tiro(this , w2 , angle + ( - Arm_Disp[w2] + 2. * Arm_Disp[w2] * I2R(n) / I2R(n2 - 1) ) * bj_DEGTORAD , Arm_Alc[w2])
                        else
                            call Arm_Tiro(this , w2 , angle , Arm_Alc[w2])
                        endif
                        set n = n + 1
                    endloop
                endif
                if rt >= Raf_F[p] then
                    set w2 = 3 * 7 + ModuloInteger(w, 7)
                    set Raf_F[p] = rt + Arm_Int[w2]
                    call Son_Disparo(s__RapidPair_actor[this] , w2)
                    call Arm_Tiro(this , w2 , angle , Arm_Alc[w2])
                endif
                set s__RapidPair_lastMissile[this] = lm
            endif
        endif
''')])

# --- oro por bajas ---
ed('Oro_Muerte', [('            call Man_Baja(k, GetTriggerUnit())\n',
                   '            call Man_Baja(k, GetTriggerUnit())\n            // v34v: oro para la tienda.\n            call Tnd_OroBaja(k, GetTriggerUnit())\n')])

# --- bloque de la tienda (antes de Oro_Muerte) ---
antes_de('Oro_Muerte', (Path(__file__).resolve().parent / 'tienda_v34v.j').read_text(encoding='utf-8'))

cambia('v34t: niveles propios en todos. v34u: R normal corta.',
       'v34t: niveles propios en todos. v34u: R normal corta. v34v: niveles por tienda.')
assert 'v34v:' in src
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('cambio de bytes', len(src) - len(src0))
