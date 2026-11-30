#!/usr/bin/env python3
"""v26y (28/11/2026), sobre v26x: sonidos reutilizados en lugar de uno nuevo por disparo/impacto (memoria).

Medición del 28/11 (v26x-jugadores-registro, 1 jugador, Cairne): la memoria residente subía ~1,7 MB/min con la virtual
plana. Dos fotos de la memoria del juego separadas 5,3 min (/proc/PID/smaps y censo de textos): +8,1 MB en la memoria
anónima del juego, +3,6 MB en wine-mapping; lo que más se multiplicaba eran rutas de sonido (SonSub3.wav +796,
SonFus3 +328, SonCarne1..4 +280 cada uno, SupTic +259, SonExplota +155) y la etiqueta interna '+snd'. Sospecha (no
demostrada): cada CreateSound deja memoria, sobre todo los que no llegan a sonar (KillSoundWhenDone sólo libera al
acabar de sonar). También crecían sonidos propios del motor (pasos, ataque del tauren), así que puede ser en parte
movimiento normal de la memoria.

Cambio: SonP_Toma(f, d3, eax, k) da en rueda uno de k sonidos (k <= 8) creados una sola vez por archivo, en todos los
clientes como antes (código sincronizado). Los 3D se crean con canal 11, distancias 600/10000, corte 3000 y un tono
fijo por hueco (0,95 + 0,02 k; SetSoundPitch sobre un sonido ya usado no es fiable). Usan el grupo:
- Son_3D (impactos carne/piedra, explosiones): 6 por archivo.
- Son_Crear (un sonido por bala, Son_Disparo): 6 por archivo; Son_Disparo ya no mata el sonido al cortarlo.
- SupTic de la tirada (Sup_Hud), Punt_Sonar (resultados) y el caso sin registrar de Racha_Sonar: 4-6, 2D.
Registro (prueba, lan, jugadores-registro): cada 60 s "handles N sonidos M": N = id del handle nuevo más alto (un
Location creado y borrado); si sube sin parar, algo no se libera.
Uso: v26y.py ENTRADA_V26X.j SALIDA.j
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


cambia('sound array Son_Ring\n', '''sound array Son_Ring
// v26y: sonidos reutilizados por archivo (grupo i: SonP_S[i * 8 + 0..k-1]).
string array SonP_F
sound array SonP_S
integer array SonP_I
integer array SonP_K
integer SonP_N = 0
''')

cambia('function Son_3D takes string f, real x, real y, integer vol, string eax, player owner returns nothing\n',
       '''// v26y: uno de los k sonidos de f, en rueda; se crean una sola vez (todos los clientes, como antes CreateSound).
function SonP_Toma takes string f, boolean d3, string eax, integer k returns sound
    local integer i = 0
    local integer j
    loop
        exitwhen i >= SonP_N
        if SonP_F[i] == f then
            set j = SonP_I[i]
            set SonP_I[i] = ModuloInteger(j + 1, SonP_K[i])
            return SonP_S[i * 8 + j]
        endif
        set i = i + 1
    endloop
    if SonP_N >= 1000 or f == "" or f == null then
        return null
    endif
    set k = IMaxBJ(1, IMinBJ(8, k))
    set SonP_F[i] = f
    set SonP_K[i] = k
    set SonP_I[i] = ModuloInteger(1, k)
    set j = 0
    loop
        exitwhen j >= k
        set SonP_S[i * 8 + j] = CreateSound(f, false, d3, d3, 10, 10, eax)
        if d3 then
            call SetSoundChannel(SonP_S[i * 8 + j], 11)
            call SetSoundDistances(SonP_S[i * 8 + j], 600., 10000.)
            call SetSoundDistanceCutoff(SonP_S[i * 8 + j], 3000.)
            call SetSoundPitch(SonP_S[i * 8 + j], 0.95 + 0.02 * I2R(j))
        endif
        set j = j + 1
    endloop
    set SonP_N = i + 1
    return SonP_S[i * 8]
endfunction

function Son_3D takes string f, real x, real y, integer vol, string eax, player owner returns nothing
''')
# Son_3D y Son_Crear: del grupo, sin CreateSound ni KillSoundWhenDone.
cambia('''    set s = CreateSound(f, false, true, true, 10, 10, eax)
    call SetSoundChannel(s, 11)
    call SetSoundDistances(s, 600., 10000.)
    call SetSoundDistanceCutoff(s, 3000.)
    call SetSoundPitch(s, 0.95 + 0.01 * I2R(Son_Tono))
    call SetSoundVolume(s, v)
    call SetSoundPosition(s, x, y, 0.)
    call StartSound(s)
    call KillSoundWhenDone(s)
    set s = null
endfunction''', '''    // v26y: del grupo de 6 (antes CreateSound + KillSoundWhenDone por sonido).
    set s = SonP_Toma(f, true, eax, 6)
    if s == null then
        return
    endif
    call StopSound(s, false, false)
    call SetSoundVolume(s, v)
    call SetSoundPosition(s, x, y, 0.)
    call StartSound(s)
    set s = null
endfunction''')
cambia('''    set s = CreateSound(f, false, true, true, 10, 10, eax)
    call SetSoundChannel(s, 11)
    call SetSoundDistances(s, 600., 10000.)
    call SetSoundDistanceCutoff(s, 3000.)
    call SetSoundPitch(s, 0.95 + 0.01 * I2R(Son_Tono))
    call SetSoundVolume(s, v)
    call SetSoundPosition(s, x, y, 0.)
    call StartSound(s)
    return s
endfunction''', '''    // v26y: del grupo de 6 (antes uno nuevo por bala).
    set s = SonP_Toma(f, true, eax, 6)
    if s == null then
        return null
    endif
    call StopSound(s, false, false)
    call SetSoundVolume(s, v)
    call SetSoundPosition(s, x, y, 0.)
    call StartSound(s)
    return s
endfunction''')
cambia('''    if Son_Ring[p * 4 + i] != null then
        call StopSound(Son_Ring[p * 4 + i], true, false)
    endif''', '''    // v26y: el sonido es del grupo; se corta sin borrarlo.
    if Son_Ring[p * 4 + i] != null then
        call StopSound(Son_Ring[p * 4 + i], false, false)
    endif''')
# SupTic de la tirada.
cambia('''        set snd = CreateSound("war3mapImported\\\\SupTic.wav", false, false, false, 10, 10, "DefaultEAXON")
        call SetSoundDuration(snd, 688)
        call SetSoundChannel(snd, 0)
        call SetSoundVolume(snd, 0)
        if shown and GetLocalPlayer() == Player(p) then
            call SetSoundVolume(snd, 100)
        endif
        call StartSound(snd)
        call KillSoundWhenDone(snd)
        set snd = null''', '''        // v26y: del grupo de 6 (antes uno nuevo por cambio).
        set snd = SonP_Toma("war3mapImported\\\\SupTic.wav", false, "DefaultEAXON", 6)
        call StopSound(snd, false, false)
        call SetSoundDuration(snd, 688)
        call SetSoundChannel(snd, 0)
        call SetSoundVolume(snd, 0)
        if shown and GetLocalPlayer() == Player(p) then
            call SetSoundVolume(snd, 100)
        endif
        call StartSound(snd)
        set snd = null''')
# Punt_Sonar (resultados).
cambia('''function Punt_Sonar takes string f, integer dur, integer vol returns nothing
    local sound snd = CreateSound(f, false, false, false, 10, 10, "DefaultEAXON")
    call SetSoundDuration(snd, dur)''', '''function Punt_Sonar takes string f, integer dur, integer vol returns nothing
    // v26y: del grupo de 4 (antes uno nuevo por sonido).
    local sound snd = SonP_Toma(f, false, "DefaultEAXON", 4)
    call StopSound(snd, false, false)
    call SetSoundDuration(snd, dur)''')
cambia('''    call SetSoundVolume(snd, 0)
    if Punt_Visible(GetPlayerId(GetLocalPlayer())) then
        call SetSoundVolume(snd, vol)
    endif
    call StartSound(snd)
    call KillSoundWhenDone(snd)
    set snd = null''', '''    call SetSoundVolume(snd, 0)
    if Punt_Visible(GetPlayerId(GetLocalPlayer())) then
        call SetSoundVolume(snd, vol)
    endif
    call StartSound(snd)
    set snd = null''')
# Racha_Sonar, archivo sin registrar.
cambia('''    set x = CreateSound(f, false, false, false, 10, 10, "")
    call SetSoundVolume(x, 127)
    call StartSound(x)
    call KillSoundWhenDone(x)
    set x = null''', '''    // v26y: del grupo de 2 (antes uno nuevo por aviso).
    set x = SonP_Toma(f, false, "", 2)
    call StopSound(x, false, false)
    call SetSoundVolume(x, 127)
    call StartSound(x)
    set x = null''')
# SonP_Toma va antes de su primer usuario (Racha_Sonar; Punt_Sonar, Sup_Hud y Son_3D están detrás).
m = re.search(r'// v26y: uno de los k sonidos[^\n]*\nfunction SonP_Toma .*?\nendfunction\n\n', src, re.S)
bloque = m.group(0)
src = src[:m.start()] + src[m.end():]
cambia('function Racha_Sonar takes string f returns nothing\n', bloque + 'function Racha_Sonar takes string f returns nothing\n')
assert src.index('function SonP_Toma') < min(src.index('SonP_Toma('), src.index('SonP_Toma("war3mapImported'))

var = ''
if 'call Reg("inicio v26x-' in src:
    var = re.search(r'call Reg\("inicio v26x-([a-z-]+)"\)', src).group(1)
    cambia('function Reg_Init takes nothing returns nothing\n', '''// v26y: cada 60 s el id del handle nuevo más alto y los grupos de sonido; si sube sin parar, algo no se libera.
function Hid_Tick takes nothing returns nothing
    local location l = Location(0., 0.)
    call Reg("handles " + I2S(GetHandleId(l) - 0x100000) + " sonidos " + I2S(SonP_N))
    call RemoveLocation(l)
    set l = null
endfunction

function Reg_Init takes nothing returns nothing
''')
    cambia('    call Reg("inicio v26x-%s")\n' % var,
           '    call Reg("inicio v26y-%s")\n    call TimerStart(CreateTimer(), 60., true, function Hid_Tick)\n' % var)
for a, b in (('call PreloadGenEnd("lat\\\\v26x-1.txt")', 'call PreloadGenEnd("lat\\\\v26y-1.txt")'),
             ('"lat\\\\v26x-lan-j"', '"lat\\\\v26y-lan-j"'),
             ('"lat\\\\v26x-registro-j"', '"lat\\\\v26y-registro-j"')):
    assert src.count(a) <= 1, a
    src = src.replace(a, b)
assert 'v26x' not in re.sub(r'//[^\n]*', '', src), 'quedan nombres v26x'
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v26y: sonidos reutilizados', var and '(registro %s)' % var)
