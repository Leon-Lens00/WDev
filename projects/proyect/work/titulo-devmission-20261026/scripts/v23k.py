#!/usr/bin/env python3
"""v23k (24/11/2026): voces de los peruchos al matar unidades de las oleadas.

Leon: "recorta los silencios y aumenta el volumen de los sonidos muy bajos para que estén nivelados todos y las
agregaras al juego, sonaran en aleatorio al matar una unidad wave, sin interponerse uno entre otros".

- 45 voces (peruchos_v23k.py: PeruVoz01..45.mp3, sin silencios y a la misma sonoridad).
- Al morir de verdad una unidad de oleada (no las retiradas), si no está sonando ninguna voz, suena una al azar (nunca
  la misma dos veces seguidas), en 2D para todos, y no suena otra hasta que termina (su duración + 0,3 s).
- Un sonido por voz, creado y precargado a volumen 0 junto a las voces de racha (Racha_Alta), como Racha_Registrar.
- Prueba: cada voz que suena se anota en el registro de bolsas.
Uso: v23k.py ENTRADA.j SALIDA.j PERUCHOS_JSON [prueba]
"""
import json
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
voces = json.loads(Path(sys.argv[3]).read_text())
prueba = len(sys.argv) > 4 and sys.argv[4] == 'prueba'
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')
NV = len(voces)
assert NV == 45 and [v['archivo'] for v in voces] == [f'PeruVoz{i:02d}.mp3' for i in range(1, NV + 1)]
VOLUMEN = 120


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:120])
    src = src.replace(viejo, nuevo)


cambia('integer Raza= 0\n', f'''integer Raza= 0
// v23k: voces de los peruchos al matar unidades de oleada.
sound array Peru_H
real array Peru_Dur
integer Peru_N= 0
integer Peru_Ult= - 1
boolean Peru_Suena= false
timer Peru_Reloj= null
''')

datos = ''.join(f'    set Peru_Dur[{i}] = {v["dur"]:.2f}\n' for i, v in enumerate(voces))
cambia('''function Racha_Sonar takes string f returns nothing
''', f'''// v23k: las {NV} voces de los peruchos (peruchos_v23k.py), precargadas a volumen 0 como Racha_Registrar.
function Peru_Registrar takes nothing returns nothing
    local integer i = 0
{datos}    set Peru_N = {NV}
    loop
        exitwhen i >= Peru_N
        if i < 9 then
            set Peru_H[i] = CreateSound("war3mapImported\\\\PeruVoz0" + I2S(i + 1) + ".mp3", false, false, false, 10, 10, "")
        else
            set Peru_H[i] = CreateSound("war3mapImported\\\\PeruVoz" + I2S(i + 1) + ".mp3", false, false, false, 10, 10, "")
        endif
        call SetSoundVolume(Peru_H[i], 0)
        call StartSound(Peru_H[i])
        set i = i + 1
    endloop
    set Peru_Reloj = CreateTimer()
endfunction

function Peru_Libre takes nothing returns nothing
    set Peru_Suena = false
endfunction

// Al morir de verdad una unidad de oleada: una voz al azar si no suena ninguna (nunca la misma dos veces seguidas).
function Peru_Muere takes nothing returns nothing
    local integer i
    if WaveEventIsRetired or Peru_Suena or Peru_N == 0 then
        return
    endif
    if Peru_Ult < 0 then
        set i = GetRandomInt(0, Peru_N - 1)
    else
        set i = GetRandomInt(0, Peru_N - 2)
        if i >= Peru_Ult then
            set i = i + 1
        endif
    endif
    set Peru_Ult = i
    set Peru_Suena = true
    call StopSound(Peru_H[i], false, false)
    call SetSoundVolume(Peru_H[i], {VOLUMEN})
    call StartSound(Peru_H[i])
    call TimerStart(Peru_Reloj, Peru_Dur[i] + 0.3, false, function Peru_Libre)
{'    call ExecuteFunc("Peru_Anotar")' + chr(10) if prueba else ''}endfunction

function Racha_Sonar takes string f returns nothing
''')
cambia('''                call Racha_Registrar(Racha_Voz[i])
            endif
            set i = i + 1
        endloop
        set i = 0
        set Racha_Reloj = CreateTimer()
''', '''                call Racha_Registrar(Racha_Voz[i])
            endif
            set i = i + 1
        endloop
        // v23k: voces de los peruchos.
        call Peru_Registrar()
        set i = 0
        set Racha_Reloj = CreateTimer()
''')
cambia('    call RegisterWaveDeathEvent(function Cur_Muere)\n',
       '    call RegisterWaveDeathEvent(function Cur_Muere)\n    // v23k: voces de los peruchos.\n'
       '    call RegisterWaveDeathEvent(function Peru_Muere)\n')

if prueba:
    n = src.count('lat\\\\v23j-')
    assert n > 0
    cambia('lat\\\\v23j-', 'lat\\\\v23k-', n)
    if 'v23j-don.txt' in src:
        cambia('v23j-don.txt', 'v23k-don.txt', src.count('v23j-don.txt'))
    cambia('// v23j-prueba: raza, ronda y tipos de cada oleada.\n', '''// v23k-prueba: cada voz de los peruchos que suena.
function Peru_Anotar takes nothing returns nothing
    call Bolsa_Anotar("voz " + I2S(Peru_Ult + 1) + " " + R2SW(Peru_Dur[Peru_Ult], 1, 2) + " s ronda " + I2S(Ronda_Numero))
endfunction

// v23j-prueba: raza, ronda y tipos de cada oleada.
''')

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v23k', 'prueba' if prueba else 'normal', '; voces', NV, round(sum(v['dur'] for v in voces), 1), 's')
