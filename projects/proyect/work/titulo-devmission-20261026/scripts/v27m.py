#!/usr/bin/env python3
"""v27m (29/11/2026), sobre v27l. Aguante de los enemigos en Rush y voces de los pingüinos.

Leon: "si, ajustemos eso para que no esten muy fragiles los enemigos, en aleatorio los enemigos de pinguinos al morir
soltaran los audios de /home/snz/Descargas/By_Yeti_Kcharte_vos.mp3 y este /home/snz/Descargas/YetixGemi.mp3, yeti gemi
tambien sonara al morir un jefe" / "yeti gemi sonara en cualquier jefe al morir de cualquier mapa, no cancelara el
sonido de peruchos que suena ahora con los jefes al morir, con esto sonarian dos sonidos al morir un jefe".

- Rush: el +65 % por mapa pasa a seguir el daño de las armas del tier del mapa (media de misil, subfusil, rifle, franco
  y escopeta: T1 1, T2 1,48, T3 2,83, T4 4,39, T5 7,24, T6 12,17, T7 19,83; mapas 8 y 9 a T7 con +15 % cada uno), y el
  aguante se fija con el arma del tier y fuego continuo de un jugador: jefe de la wave 5 ~30 s (×9,22 sobre v27l en el
  mapa 1), élite de la wave 5 ~6 s (×1,5); comunes, sólo el tier (el más duro ~2,5 s, como ahora en el mapa 1).
  Fuera de Rush, igual que antes.
- Pingüinos (raza 8): al morir, 1 de 2 (sin pisarse entre ellas) suena una de las dos voces al azar (PinguVoz1 «By Yeti
  Kcharte vos», PinguVoz2 «YetixGemi»), aparte de las de los peruchos.
- Cualquier jefe, en cualquier mapa y modo, suena YetixGemi al morir (con su propio canal; la voz de los peruchos sigue).
Uso: v27m.py ENTRADA_V27L.j SALIDA.j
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


def cambia_en(nombre, viejo, nuevo):
    global src
    f = funcion(nombre)
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(f) == 1 and f.count(viejo) == 1, (nombre, f.count(viejo), viejo[:120])
    src = src.replace(f, f.replace(viejo, nuevo))


def antes_funcion(nombre, texto):
    global src
    f = funcion(nombre)
    assert src.count(f) == 1
    src = src.replace(f, U(texto) + f)


for n in ('Pin_', 'Vida_TierF'):
    assert n not in src, n

cambia('\ninteger Peru_PROB= 65\n', '''
integer Peru_PROB= 65
// v27m: voces de los pingüinos (raza 8) y la del jefe (YetixGemi).
sound array Pin_H
real array Pin_Dur
sound Pin_HJ= null
boolean Pin_Suena= false
timer Pin_Reloj= null
''')

# --- sonidos ---
cambia_en('Peru_Registrar', '    set Peru_Reloj = CreateTimer()\n', '''    set Peru_Reloj = CreateTimer()
    // v27m: pingüinos y jefe.
    set Pin_Dur[0] = 1.66
    set Pin_Dur[1] = 0.51
    set Pin_H[0] = CreateSound("war3mapImported\\\\PinguVoz1.mp3", false, false, false, 10, 10, "")
    set Pin_H[1] = CreateSound("war3mapImported\\\\PinguVoz2.mp3", false, false, false, 10, 10, "")
    set Pin_HJ = CreateSound("war3mapImported\\\\PinguVoz2.mp3", false, false, false, 10, 10, "")
    call SetSoundVolume(Pin_H[0], 0)
    call StartSound(Pin_H[0])
    call SetSoundVolume(Pin_H[1], 0)
    call StartSound(Pin_H[1])
    call SetSoundVolume(Pin_HJ, 0)
    call StartSound(Pin_HJ)
    set Pin_Reloj = CreateTimer()
''')
antes_funcion('Peru_Muere', '''function Pin_Libre takes nothing returns nothing
    set Pin_Suena = false
endfunction

// v27m: un pingüino muere: 1 de 2 una de sus dos voces al azar, si no suena ya otra.
function Pin_Muere takes nothing returns nothing
    local integer i = GetRandomInt(0, 1)
    if Pin_Suena or Pin_H[0] == null or GetRandomInt(1, 2) == 1 then
        return
    endif
    set Pin_Suena = true
    call StopSound(Pin_H[i], false, false)
    call SetSoundVolume(Pin_H[i], 127)
    call StartSound(Pin_H[i])
    call TimerStart(Pin_Reloj, Pin_Dur[i] + 0.2, false, function Pin_Libre)
endfunction

// v27m: muere un jefe (cualquier mapa): YetixGemi en su propio canal, junto a la voz de los peruchos.
function Pin_Jefe takes nothing returns nothing
    if Pin_HJ == null then
        return
    endif
    call StopSound(Pin_HJ, false, false)
    call SetSoundVolume(Pin_HJ, 127)
    call StartSound(Pin_HJ)
endfunction

''')
cambia_en('Peru_Muere', '''    set Peru_Y = GetUnitY(WaveEventUnit)
''', '''    set Peru_Y = GetUnitY(WaveEventUnit)
    // v27m: pingüinos.
    if Raza == 8 then
        call Pin_Muere()
    endif
''')
cambia_en('DevJefe_Muere', '''    if not a and not b then
        set u=null
        return
    endif
''', '''    if not a and not b then
        set u=null
        return
    endif
    // v27m: YetixGemi con cualquier jefe.
    call Pin_Jefe()
''')

# --- vida en Rush ---
antes_funcion('Mut_Aparece', '''// v27m Rush: vida del mapa con E mapas pasados, como el daño medio de las armas de su tier (media de misil, subfusil,
// rifle, franco y escopeta con fuego continuo); los mapas 8 y 9, a T7, +15 % cada uno.
function Vida_TierF takes integer e returns real
    local real f = 19.83
    if e <= 0 then
        return 1.
    elseif e == 1 then
        return 1.477
    elseif e == 2 then
        return 2.827
    elseif e == 3 then
        return 4.394
    elseif e == 4 then
        return 7.241
    elseif e == 5 then
        return 12.17
    endif
    loop
        exitwhen e <= 6
        set f = f * 1.15
        set e = e - 1
    endloop
    return f
endfunction

''')
cambia_en('Mut_Aparece', '''    if Etapa_Hechas > 0 then
        set fac = 0.65
''', '''    // v27m Rush: con el tier del mapa (Vida_TierF) y aguante fijado: jefe de la wave 5 ~30 s y élite ~6 s con el arma
    // del tier y fuego continuo (Leon); comunes sólo el tier.
    if Rush_Modo then
        set fac = Vida_TierF(Etapa_Hechas)
        if g == 0 then
            set fac = fac * 9.22
        elseif g == 1 then
            set fac = fac * 1.5
        endif
        if fac > 1. then
            call BM_VidaMax(u, R2I(GetUnitState(u, UNIT_STATE_MAX_LIFE) * (fac - 1.) + 0.5))
            call SetWidgetLife(u, GetUnitState(u, UNIT_STATE_MAX_LIFE))
        endif
    elseif Etapa_Hechas > 0 then
        set fac = 0.65
''')
assert src.index('function Peru_Registrar takes') > src.index('globals')
assert re.search(r'^integer Raza\b', src, re.M), 'Raza'
assert src.index('function Pin_Jefe takes') < src.index('function DevJefe_Muere takes')

var = ''
mm = re.search(r'call Reg\("inicio v27l-([a-z0-9-]+)"\)', src)
if mm:
    var = mm.group(1)
    cambia('call Reg("inicio v27l-%s")' % var, 'call Reg("inicio v27m-%s")' % var)
for x, y in (('call PreloadGenEnd("lat\\\\v27l-1.txt")', 'call PreloadGenEnd("lat\\\\v27m-1.txt")'),
             ('"lat\\\\v27l-lan-j"', '"lat\\\\v27m-lan-j"'),
             ('"lat\\\\v27l-registro-j"', '"lat\\\\v27m-registro-j"')):
    assert src.count(x) <= 1, x
    src = src.replace(x, y)
assert 'v27l-' not in re.sub(r'//[^\n]*', '', src), 'quedan nombres v27l'
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v27m: vida de Rush por tier, voces de pingüinos y YetixGemi con los jefes', var and '(registro %s)' % var)
