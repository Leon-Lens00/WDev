#!/usr/bin/env python3
"""v26z (28/11/2026), sobre v26y: sonidos por jugador según la cadencia del arma, y clics de movimiento sólo del héroe.

Leon: "crealos en base al rpm/rps de las armas, y por cada jugador para que no se solapen por la duracion y vayan en
armonia sin entrecortarse".

1. SonP_Toma(f, o, d3, eax, k): grupo por archivo y dueño o (0-15 jugador, 16 = interfaz), hasta 16 sonidos
   (SonP_S[i * 16 + j]), creados una sola vez y en rueda; el grupo crece si se pide un k mayor. Búsqueda por
   StringHash en una tabla (antes recorría la lista). Tono fijo por hueco 0,95..1,05.
2. Disparos (Son_Disparo): k = duración del sonido x 1,5 / intervalo del arma + 2 (tope 16); el 1,5 deja margen para
   las mejoras de cadencia. Así el hueco que se reutiliza ya terminó de sonar. Ya no se corta el disparo de 4 tiros
   atrás (antes un anillo de 4 por jugador lo paraba); el anterior sigue bajando a un tercio como antes.
   Duraciones medidas de los wav del mapa (Son_ArmaDur).
3. Impactos y explosiones (Son_3D): 8 por archivo y jugador. Tirada, resultados y rachas: grupo de interfaz (16).
4. RapidPair: la orden a un punto se escucha sólo en la unidad de control de cada héroe (TriggerRegisterUnitEvent al
   crearla), no en las 16 jugadores. Medición del 28/11 en v26x: los datos de evento de órdenes ('uped', 'uoed',
   'ordt') crecían ~630 por minuto con las oleadas recibiendo órdenes.
Uso: v26z.py ENTRADA_V26Y.j SALIDA.j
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
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


# Duraciones (s) de los wav de armas, medidas en v26y.
DUR = {'SonMis1': .392, 'SonMis2': 1.2, 'SonMis3': .434, 'SonSub1': .46, 'SonSub2': .36, 'SonSub3': .37,
       'SonSub4': .33, 'SonSub5': .52, 'SonSub6': .64, 'SonFus1': 1.0, 'SonFus2': .4, 'SonFus3': 1.0, 'SonFus4': .67,
       'SonFus5': .78, 'SonFus6': .94, 'SonFra1': 1.3, 'SonFra2': 1.3, 'SonFra3': 1.3, 'SonEsc1': .95, 'SonEsc2': .95,
       'SonEsc3': .95, 'SonEsc4': .95, 'SonEsc5': .95, 'SonEsc6': .95, 'SonGra': .425}

cambia('''integer array SonP_K
integer SonP_N = 0
''', '''integer array SonP_K
integer SonP_N = 0
// v26z: dueño de cada grupo, tabla StringHash -> grupo, duración del sonido de cada arma y disparador de clics.
integer array SonP_O
hashtable SonP_H = InitHashtable()
real array Son_ArmaDur
trigger RapP_T = null
''')

m = re.search(r'// v26y: uno de los k sonidos[^\n]*\nfunction SonP_Toma .*?\nendfunction\n', src, re.S)
src = src[:m.start()] + U('''// v26z: uno de los k sonidos de f para el dueño o (0-15 jugador, 16 interfaz), en rueda; hasta 16 por grupo, creados
// una sola vez y en todos los clientes (como antes CreateSound). Si se pide un k mayor, el grupo crece.
function SonP_Toma takes string f, integer o, boolean d3, string eax, integer k returns sound
    local integer i
    local integer j
    local integer h
    if f == "" or f == null then
        return null
    endif
    set k = IMaxBJ(1, IMinBJ(16, k))
    set h = StringHash(f)
    set i = LoadInteger(SonP_H, h, o) - 1
    if i >= 0 and (SonP_F[i] != f or SonP_O[i] != o) then
        set i = 0
        loop
            exitwhen i >= SonP_N
            exitwhen SonP_F[i] == f and SonP_O[i] == o
            set i = i + 1
        endloop
        if i >= SonP_N then
            set i = -1
        endif
    endif
    if i < 0 then
        if SonP_N >= 500 then
            return null
        endif
        set i = SonP_N
        set SonP_N = i + 1
        set SonP_F[i] = f
        set SonP_O[i] = o
        set SonP_K[i] = 0
        set SonP_I[i] = 0
        if not HaveSavedInteger(SonP_H, h, o) then
            call SaveInteger(SonP_H, h, o, i + 1)
        endif
    endif
    set j = SonP_K[i]
    loop
        exitwhen j >= k
        set SonP_S[i * 16 + j] = CreateSound(f, false, d3, d3, 10, 10, eax)
        if d3 then
            call SetSoundChannel(SonP_S[i * 16 + j], 11)
            call SetSoundDistances(SonP_S[i * 16 + j], 600., 10000.)
            call SetSoundDistanceCutoff(SonP_S[i * 16 + j], 3000.)
            call SetSoundPitch(SonP_S[i * 16 + j], 0.95 + 0.01 * I2R(ModuloInteger(j * 7, 11)))
        endif
        set j = j + 1
    endloop
    if k > SonP_K[i] then
        set SonP_K[i] = k
    endif
    set j = SonP_I[i]
    set SonP_I[i] = ModuloInteger(j + 1, SonP_K[i])
    return SonP_S[i * 16 + j]
endfunction
''') + src[m.end():]

# Son_3D: 8 por archivo y jugador.
cambia('''    // v26y: del grupo de 6 (antes CreateSound + KillSoundWhenDone por sonido).
    set s = SonP_Toma(f, true, eax, 6)''', '''    // v26z: 8 por archivo y jugador (v26y: 6 compartidos).
    if owner == null then
        set s = SonP_Toma(f, 16, true, eax, 8)
    else
        set s = SonP_Toma(f, GetPlayerId(owner), true, eax, 8)
    endif''')
# Son_Crear: k del disparo, por jugador.
cambia('function Son_Crear takes string f, real x, real y, integer vol, string eax, player owner returns sound\n',
       'function Son_Crear takes string f, real x, real y, integer vol, string eax, player owner, integer k returns sound\n')
cambia('''    // v26y: del grupo de 6 (antes uno nuevo por bala).
    set s = SonP_Toma(f, true, eax, 6)''', '''    // v26z: k sonidos de f para el dueño (v26y: 6 compartidos).
    set s = SonP_Toma(f, GetPlayerId(owner), true, eax, k)''')
# Son_Disparo: sin cortar el de 4 tiros atrás; k por cadencia.
cambia('''function Son_Disparo takes unit a, integer w returns nothing
    local integer p = GetPlayerId(GetOwningPlayer(a))
    local integer i = Son_RingI[p]
    local integer prev = p * 4 + ModuloInteger(i + 3, 4)
    local integer v = 127
    if Son_Arma[w] == null or Son_Arma[w] == "" then
        return
    endif
    if GetLocalPlayer() != Player(p) then
        set v = 95
    endif
    if Son_Ring[prev] != null then
        call SetSoundVolume(Son_Ring[prev], v / 3)
    endif
    // v26y: el sonido es del grupo; se corta sin borrarlo.
    if Son_Ring[p * 4 + i] != null then
        call StopSound(Son_Ring[p * 4 + i], false, false)
    endif
    set Son_Ring[p * 4 + i] = Son_Crear(Son_Arma[w], GetUnitX(a), GetUnitY(a), 127, "MissilesEAX", Player(p))
    set Son_RingI[p] = ModuloInteger(i + 1, 4)
endfunction''', '''// v26z: el grupo del jugador tiene k = duración x 1,5 / intervalo + 2 sonidos (tope 16), así el hueco que se reutiliza
// ya terminó de sonar y ningún disparo se corta; el anterior baja a un tercio como antes.
function Son_Disparo takes unit a, integer w returns nothing
    local integer p = GetPlayerId(GetOwningPlayer(a))
    local integer v = 127
    local integer k = 16
    if Son_Arma[w] == null or Son_Arma[w] == "" then
        return
    endif
    if GetLocalPlayer() != Player(p) then
        set v = 95
    endif
    if Son_Ring[p * 4] != null then
        call SetSoundVolume(Son_Ring[p * 4], v / 3)
    endif
    if Arm_Int[w] > 0.01 and Son_ArmaDur[w] > 0. then
        set k = IMinBJ(16, R2I(Son_ArmaDur[w] * 1.5 / Arm_Int[w]) + 2)
    endif
    set Son_Ring[p * 4] = Son_Crear(Son_Arma[w], GetUnitX(a), GetUnitY(a), 127, "MissilesEAX", Player(p), k)
endfunction''')
# Interfaz: dueño 16.
cambia('SonP_Toma("war3mapImported\\\\SupTic.wav", false, "DefaultEAXON", 6)',
       'SonP_Toma("war3mapImported\\\\SupTic.wav", 16, false, "DefaultEAXON", 6)')
cambia('local sound snd = SonP_Toma(f, false, "DefaultEAXON", 4)', 'local sound snd = SonP_Toma(f, 16, false, "DefaultEAXON", 4)')
cambia('set x = SonP_Toma(f, false, "", 2)', 'set x = SonP_Toma(f, 16, false, "", 2)')
assert len(re.findall(r'SonP_Toma\(f?[^,]*, (?:16|GetPlayerId)', src)) == 6, len(re.findall(r'SonP_Toma\(', src))

# Duraciones por arma, tras la última asignación de Son_Arma.
asig = dict(re.findall(r'set Son_Arma\[(\d+)\] = "war3mapImported\\\\(\w+)\.wav"\n', src))
assert len(asig) == 42 and set(asig.values()) <= set(DUR), sorted(set(asig.values()) - set(DUR))
lineas = ''.join('    set Son_ArmaDur[%s] = %s\n' % (w, DUR[f]) for w, f in sorted(asig.items(), key=lambda x: int(x[0])))
cambia('    set Son_Arma[48] = "war3mapImported\\\\SonGra.wav"\n',
       '    set Son_Arma[48] = "war3mapImported\\\\SonGra.wav"\n    // v26z: duración (s) del sonido de cada arma.\n' + lineas)

# RapidPair: orden a un punto sólo de las unidades de control.
cambia('        call RegisterPlayerUnitEvent(EVENT_PLAYER_UNIT_ISSUED_POINT_ORDER , function s__RapidPair_pointOrder)\n',
       '''        // v26z: sólo las unidades de control (antes las de los 16 jugadores, oleadas incluidas).
        if RapP_T == null then
            set RapP_T=CreateTrigger()
        endif
        call TriggerAddAction(RapP_T, function s__RapidPair_pointOrder)
''')
cambia('        call SaveInteger(Table___ht, (s__RapidPair_controls), (GetHandleId(proxy)), ( this)) // INLINED!!\n',
       '''        call SaveInteger(Table___ht, (s__RapidPair_controls), (GetHandleId(proxy)), ( this)) // INLINED!!
        // v26z: su orden a un punto.
        if RapP_T == null then
            set RapP_T=CreateTrigger()
        endif
        call TriggerRegisterUnitEvent(RapP_T, proxy, EVENT_UNIT_ISSUED_POINT_ORDER)
''')
assert 'EVENT_PLAYER_UNIT_ISSUED_POINT_ORDER' not in re.sub(r'//[^\n]*', '', src)

# Registros.
var = ''
mm = re.search(r'call Reg\("inicio v26y-([a-z-]+)"\)', src)
if mm:
    var = mm.group(1)
    cambia('call Reg("inicio v26y-%s")' % var, 'call Reg("inicio v26z-%s")' % var)
for a, b in (('call PreloadGenEnd("lat\\\\v26y-1.txt")', 'call PreloadGenEnd("lat\\\\v26z-1.txt")'),
             ('"lat\\\\v26y-lan-j"', '"lat\\\\v26z-lan-j"'),
             ('"lat\\\\v26y-registro-j"', '"lat\\\\v26z-registro-j"')):
    assert src.count(a) <= 1, a
    src = src.replace(a, b)
assert 'v26y' not in re.sub(r'//[^\n]*', '', src), 'quedan nombres v26y'
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v26z: sonidos por jugador y cadencia, clics sólo del héroe', var and '(registro %s)' % var)
