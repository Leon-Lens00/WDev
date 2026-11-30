#!/usr/bin/env python3
"""v25x (27/11/2026), sobre v25w.

1. Leon (tras v25w-prueba): sin Refuerzo de mejoras al coger la bolsa del último jefe (empezaba en 781,6 s, con la
   victoria ya en marcha). `cogida and Jefe_Pend > 0`; vale para los tres escenarios (Jefe_Pend es 0 tras el último).
2. Leon: "los refuerzos que son arrojados, se detendran y chocan con algo como arbol o precipicios, y lanzara ahora un
   maximo de 1500". Antes DevWave_Destino buscaba 8 rumbos con camino libre a 550-950 y el refuerzo frenaba suave.
   Ahora: rumbo al azar y distancia 700-1500; se recorre la recta cada 32 y se para en el último punto libre
   (caminable y con la sonda en su sitio: precipicios, árboles, bloqueadores, borde del mapa). Si el rumbo da menos
   de 200, hasta 4 rumbos más y se queda el más largo. Al chocar llega con más velocidad (frenada cuadrática, no
   cúbica) y levanta polvo al pararse.
3. Diálogos: guion nuevo (DialogueData en el script del diálogo; ver hacer-v25x.sh).
En la de prueba, `lat\\v25x-1.txt`.
Uso: v25x.py ENTRADA.j SALIDA.j DIALOGUEDATA.j DIALOGUEPROJECTION.j DIALOGUEDATA_V25S.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


# 1. Sin Refuerzo tras el último jefe.
cambia('''                // v25m: cofre cogido: Refuerzo de mejoras.
                if cogida then
                    call ExecuteFunc("Ref_Empezar")
''', '''                // v25m: cofre cogido: Refuerzo de mejoras. v25x: no tras el último jefe.
                if cogida and Jefe_Pend > 0 then
                    call ExecuteFunc("Ref_Empezar")
''')

# 2. Lanzamiento con choque.
cambia('real array Lanz_T\n', 'real array Lanz_T\nboolean array Lanz_C\nboolean Lanz_Choca = false\nboolean array DevWave_PsLc\nboolean DevWave_LzC = false\n')
cambia('''                set f=1. - ( 1. - a ) * ( 1. - a ) * ( 1. - a )
''', '''                // v25x: si choca, frenada cuadrática (llega con más velocidad).
                if Lanz_C[i] then
                    set f=1. - ( 1. - a ) * ( 1. - a )
                else
                    set f=1. - ( 1. - a ) * ( 1. - a ) * ( 1. - a )
                endif
''')
cambia('''                if u != null and GetUnitTypeId(u) != 0 then
                    call PauseUnit(u, false)
                endif
                set Lanz_N=Lanz_N - 1
''', '''                if u != null and GetUnitTypeId(u) != 0 then
                    call PauseUnit(u, false)
                    if Lanz_C[i] then
                        call DestroyEffect(AddSpecialEffect("Objects\\\\Spawnmodels\\\\Undead\\\\ImpaleTargetDust\\\\ImpaleTargetDust.mdl", GetUnitX(u), GetUnitY(u)))
                    endif
                endif
                set Lanz_N=Lanz_N - 1
                set Lanz_C[i]=Lanz_C[Lanz_N]
''')
cambia('''        set Lanz_T[Lanz_N]=0.
        set Lanz_N=Lanz_N + 1
''', '''        set Lanz_T[Lanz_N]=0.
        set Lanz_C[Lanz_N]=Lanz_Choca
        set Lanz_N=Lanz_N + 1
''')
cambia('''                call Lanz_Empezar(u , DevWave_PsLx[ps] , DevWave_PsLy[ps])
''', '''                set Lanz_Choca=DevWave_PsLc[ps]
                call Lanz_Empezar(u , DevWave_PsLx[ps] , DevWave_PsLy[ps])
                set Lanz_Choca=false
''')
cambia('''                set DevWave_PsLy[ps]=DevWave_LzY
''', '''                set DevWave_PsLy[ps]=DevWave_LzY
                set DevWave_PsLc[ps]=DevWave_LzC
''')
cambia('''    function DevWave_Destino takes real bx,real by returns nothing
        local integer i= 0
        local real a
        local real d
        set DevWave_LzX=bx
        set DevWave_LzY=by
        loop
            exitwhen i >= 8
            set a=GetRandomReal(0., 6.283185)
            set d=GetRandomReal(550., 950.) * ( 1. - 0.08 * i )
            if DevWave_Abierto(bx , by , bx + d * Cos(a) , by + d * Sin(a)) then
                set DevWave_LzX=bx + d * Cos(a)
                set DevWave_LzY=by + d * Sin(a)
                return
            endif
            set i=i + 1
        endloop
    endfunction
''', '''    // v25x: punto libre para el lanzamiento: caminable (precipicios, borde) y con la sonda en su sitio (árboles,
    // bloqueadores y piezas con caminos).
    function DevWave_PasoLibre takes real x,real y returns boolean
        if not DevWave_Libre(x , y) then
            return false
        endif
        if DevWave_Sonda == null then
            set DevWave_Sonda=CreateItem('afac', x, y)
        endif
        call SetItemPosition(DevWave_Sonda, x, y)
        call SetItemVisible(DevWave_Sonda, false)
        return ( GetItemX(DevWave_Sonda) - x ) * ( GetItemX(DevWave_Sonda) - x ) + ( GetItemY(DevWave_Sonda) - y ) * ( GetItemY(DevWave_Sonda) - y ) < 400.
    endfunction

    // v25x: rumbo al azar a 700-1500 en recta; se para en el último punto libre antes de un choque. Hasta 5 rumbos
    // mientras el recorrido sea menor de 200; se queda el más largo. DevWave_LzC: se paró por choque.
    function DevWave_Destino takes real bx,real by returns nothing
        local integer i= 0
        local integer k
        local integer n
        local real a
        local real d
        local real mejor= - 1.
        local real lx
        local real ly
        local boolean c
        set DevWave_LzX=bx
        set DevWave_LzY=by
        set DevWave_LzC=false
        loop
            exitwhen i >= 5 or mejor >= 200.
            set a=GetRandomReal(0., 6.283185)
            set d=GetRandomReal(700., 1500.)
            set n=R2I(d / 32.)
            set lx=bx
            set ly=by
            set c=false
            set k=2
            loop
                exitwhen k > n
                if not DevWave_PasoLibre(bx + 32. * k * Cos(a) , by + 32. * k * Sin(a)) then
                    set c=true
                    exitwhen true
                endif
                set lx=bx + 32. * k * Cos(a)
                set ly=by + 32. * k * Sin(a)
                set k=k + 1
            endloop
            // Al chocar, un paso atrás del último libre.
            if c and k > 3 then
                set lx=bx + 32. * ( k - 2 ) * Cos(a)
                set ly=by + 32. * ( k - 2 ) * Sin(a)
            endif
            set d=SquareRoot(( lx - bx ) * ( lx - bx ) + ( ly - by ) * ( ly - by ))
            if d > mejor then
                set mejor=d
                set DevWave_LzX=lx
                set DevWave_LzY=ly
                set DevWave_LzC=c
            endif
            set i=i + 1
        endloop
    endfunction
''')

# 3. Diálogos (dialogo_v25x): los cuatro de llegada reescritos con Evo y el epílogo (56-69).
import re
POR_ESC = 14
gen = Path(sys.argv[3]).read_text('utf-8')
proj = Path(sys.argv[4]).read_text('utf-8')
gen_v25s = Path(sys.argv[5]).read_text('utf-8')
def sub1(t, a, b):
    assert t.count(a) == 1, a
    return t.replace(a, b)


# --- DialogueData generado -> JASS plano, con Cairne a la izquierda (como v24j.py) ---
def plano(g, n):
    g = sub1(g, " constant integer DIALOGUE_LEFT_TYPE = 'dpa0'\n", " constant integer DIALOGUE_LEFT_TYPE = 'dca0'\n")
    g = sub1(g, ' constant integer DIALOGUE_LEFT_TALK = 3\n', ' constant integer DIALOGUE_LEFT_TALK = 1\n')
    g = sub1(g, ' constant integer DIALOGUE_LEFT_IDLE_COUNT = 3\n', ' constant integer DIALOGUE_LEFT_IDLE_COUNT = 1\n')
    g = sub1(g, ''' set DialogueLeftIdle[0] = 0
 set DialogueLeftIdleDuration[0] = 3.333000
 set DialogueLeftIdle[1] = 1
 set DialogueLeftIdleDuration[1] = 10.000000
 set DialogueLeftIdle[2] = 2
 set DialogueLeftIdleDuration[2] = 5.200000
''', ''' set DialogueLeftIdle[0] = 0
 set DialogueLeftIdleDuration[0] = 12.000000
''')
    assert f' constant integer DIALOGUE_COUNT = {n}\n' in g
    a = g.index('globals\n')
    b = g.index('endglobals\n', a)
    glob = g[a + len('globals\n'):b]
    assert 'private' not in glob
    glob = '\n'.join(l.strip() for l in glob.splitlines()) + '\n'
    a = g.index('function DialogueText takes')
    b = g.index('private function Init takes')
    funcs = g[a:b]
    cargas = re.findall(r'^private function (Load\d+) takes nothing returns nothing$', funcs, re.M)
    assert cargas == ['Load%d' % i for i in range(len(cargas))], cargas
    funcs = re.sub(r'^private function (Load\d+) ', r'function DialogueData___\1 ', funcs, flags=re.M)
    assert 'private' not in funcs
    init = 'function DialogueData___Init takes nothing returns nothing\n' + ''.join(
        ' call ExecuteFunc("DialogueData___%s")\n' % c for c in cargas) + 'endfunction\n'
    # Cursor global de todos los mensajes: los arrays JASS llegan a 8191.
    assert max(int(x) for x in re.findall(r'set DialogueBody0\[(\d+)\]', funcs)) < 8191
    return U(glob), U(funcs + init)


pa = proj.index('globals\n')
pb = proj.index('endglobals\n', pa)
for l in proj[pa + 8:pb].strip().splitlines():
    nom, val = l.strip().split(' = ')
    assert U(nom + '= ' + val.replace('-', '- ')) in src, l
def corrige(t):
    """Palabras pegadas, como v24l.py: los trozos siguientes del mismo renglón tras uno que acaba en espacio se corren
    0,0104 de pantalla (acumulado)."""
    fin = {int(a): int(b) for a, b in re.findall(r'set DialogueEnd\[(\d+)\] = (\d+)', t)}
    cuerpo = {(int(a), int(b)): c for a, b, c in re.findall(r'set DialogueBody(\d+)\[(\d+)\] = "([^"]*)"', t)}
    ye = {(int(a), int(b)): c for a, b, c in re.findall(r'set DialogueY(\d+)\[(\d+)\] = (-?[\d.]+)', t)}
    mover = {}
    pares = 0
    for pg, e in fin.items():
        acum = 0.
        for s in range(1, 12):
            if ye.get((s, pg)) != ye.get((s - 1, pg)):
                acum = 0.
                continue
            a, b = cuerpo.get((s - 1, e), ''), cuerpo.get((s, e), '')
            if a and b and a.endswith(' '):
                acum += 0.0104
                pares += 1
            if acum:
                mover[(s, pg)] = acum

    def corre(m):
        s, pg, v = int(m.group(1)), int(m.group(2)), m.group(3)
        if (s, pg) not in mover:
            return m.group(0)
        return f'set DialogueX{s}[{pg}] = {float(v) + mover[(s, pg)]:.6f}'

    return re.sub(r'set DialogueX(\d+)\[(\d+)\] = (-?[\d.]+)', corre, t), pares



glob, funcs = plano(gen, 5 * POR_ESC)
funcs, pares = corrige(funcs)
glob0, funcs0 = plano(gen_v25s, 4 * POR_ESC)
funcs0, pares0 = corrige(funcs0)
a = src.index('//globals from DialogueData:\nconstant boolean LIBRARY_DialogueData=true\n')
a = src.index('\n', src.index('\n', a) + 1) + 1
b = src.index('//endglobals from DialogueData\n')
assert src[a:b] == glob0
src = src[:a] + glob + src[b:]
a = src.index('function DialogueText takes')
b = src.index('function DialogueData___Init takes nothing returns nothing\n')
b = src.index('endfunction\n', b) + len('endfunction\n')
assert src[a:b] == funcs0
src = src[:a] + funcs + src[b:]
assert src.count('function DialogueText takes') == 1
cambia('''integer Dlg_Desde= 0
integer Dlg_Hasta= 56
''', '''integer Dlg_Desde= 0
// v25x: epílogo Evo 56-69, tras la última tanda del escenario final (Dlg_Epilogo).
integer Dlg_Hasta= 70
boolean Dlg_Epi= false
''')
cambia('''    set Dlg_Desde = IMinBJ(3, IMaxBJ(0, Esc_Elegido)) * 14
    set Dlg_Hasta = Dlg_Desde + 14
''', '''    set Dlg_Desde = IMinBJ(3, IMaxBJ(0, Esc_Elegido)) * 14
    if Dlg_Epi then
        set Dlg_Desde = 56
    endif
    set Dlg_Hasta = Dlg_Desde + 14
''')
cambia('''    // v24n: READY y luego la oleada (antes 3 s de espera).
    call Ready_Empezar()
endfunction
''', '''    // v24n: READY y luego la oleada (antes 3 s de espera). v25x: tras el epílogo, la victoria.
    if Dlg_Epi then
        call TimerStart(CreateTimer(), 1., false, function Ronda_Victoria)
    else
        call Ready_Empezar()
    endif
endfunction
''')
# Epílogo: al cerrarse el cuadro de resultados de la última tanda (sus textos ya fuera); respaldo a 90 s.
cambia('''function ConversationUI___Start takes nothing returns nothing
''', '''// v25x: epílogo Evo antes de la victoria del escenario final.
function Dlg_Epilogo takes nothing returns nothing
    if Dlg_Epi or Game_First < 0 then
        return
    endif
    set Dlg_Epi = true
    call ConversationUI___Montar()
endfunction

function ConversationUI___Start takes nothing returns nothing
''')
cambia('''    // v24n: sólo el último escenario acaba sin descanso.
    if Ronda_Numero >= Ronda_TOTAL and Esc_Final then
        return
    endif
''', '''    // v24n: sólo el último escenario acaba sin descanso. v25x: y con su epílogo.
    if Ronda_Numero >= Ronda_TOTAL and Esc_Final then
        call ExecuteFunc("Dlg_Epilogo")
        return
    endif
''')
cambia('''// v18p: al cerrarse el cuadro de resultados (Punt_Tick, por nombre)''', '''// v25x: respaldo del epílogo si el cuadro de resultados no llegara a cerrarse.
function Dlg_EpiRespaldo takes nothing returns nothing
    call DestroyTimer(GetExpiredTimer())
    call ExecuteFunc("Dlg_Epilogo")
endfunction

// v18p: al cerrarse el cuadro de resultados (Punt_Tick, por nombre)''')
cambia('''            call TimerStart(CreateTimer(), 6., false, function Ronda_Victoria)
''', '''            // v25x: la victoria va tras el epílogo (Dlg_Epilogo al cerrarse el cuadro); respaldo a 90 s.
            call TimerStart(CreateTimer(), 90., false, function Dlg_EpiRespaldo)
''')
VOCES = {56: 'Tauren\\\\TaurenYes2', 59: 'Cairne\\\\CairneWhat3', 62: 'Tauren\\\\TaurenWhat2',
         64: 'Tauren\\\\TaurenPissed2', 69: 'Cairne\\\\CairneYes1'}
cambia('''    elseif pg == 55 then
        return "Units\\\\Orc\\\\Cairne\\\\CairneWarcry1.wav"
    endif
''', '''    elseif pg == 55 then
        return "Units\\\\Orc\\\\Cairne\\\\CairneWarcry1.wav"
''' + ''.join(f'''    elseif pg == {k} then
        return "Units\\\\Orc\\\\{v}.wav"
''' for k, v in VOCES.items()) + '''    endif
''')
# Prueba: registro de los 60 primeros lanzamientos (distancia y choque) y del epílogo.
if 'function Reg takes string s returns nothing' in src:
    cambia('boolean DevWave_LzC = false\n', 'boolean DevWave_LzC = false\ninteger Lanz_RegN = 0\n')
    cambia('''            set i=i + 1
        endloop
    endfunction

    function s__Wave_start takes''', '''            set i=i + 1
        endloop
        if Lanz_RegN < 60 then
            set Lanz_RegN=Lanz_RegN + 1
            call Reg("lanza " + I2S(R2I(mejor)) + " choque " + I2S(IntegerTertiaryOp(DevWave_LzC, 1, 0)) + " rumbos " + I2S(i))
        endif
    endfunction

    function s__Wave_start takes''')
    cambia('''    set Dlg_Epi = true
    call ConversationUI___Montar()
''', '''    set Dlg_Epi = true
    call Reg("epilogo")
    call ConversationUI___Montar()
''')
    cambia('''    if Dlg_Epi then
        call TimerStart(CreateTimer(), 1., false, function Ronda_Victoria)
''', '''    if Dlg_Epi then
        call Reg("epilogo fin, victoria")
        call TimerStart(CreateTimer(), 1., false, function Ronda_Victoria)
''')
if 'lat\\\\v25w-1.txt' in src:
    cambia('call PreloadGenEnd("lat\\\\v25w-1.txt")', 'call PreloadGenEnd("lat\\\\v25x-1.txt")')
    cambia('call Reg("inicio v25w-prueba")', 'call Reg("inicio v25x-prueba")')
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v25x: sin Refuerzo final, lanzamientos con choque a 1500')
