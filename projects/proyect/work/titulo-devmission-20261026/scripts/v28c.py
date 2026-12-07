#!/usr/bin/env python3
"""v28c (30/11/2026), sobre v28b. Fénix tras la tercera prueba de Leon.

Leon: "ahora si esta bien, solo que la W aun sale el lanzar el proyectil cuando estos ya desaparecieron, aumentemos
danio a la E y, la R tambien lanzara proyectiles de W durante su estancia, el sonido de la R ajustemos para que dure 10
segundos, los Q W E que lanza el huvo tambien debe tener un danio mas alto por provenir de la R".
- Botón W: el registro de v28b-prueba muestra la cuenta bien (esp=0 → invocar=1 lanzar=0) y ningún lanzamiento sin
  espíritus, así que lo que queda es el botón que se ve. Además de SetPlayerAbilityAvailable, AFq5 se quita del
  controlador cuando no quedan espíritus y se vuelve a dar al invocar; el cambio va 5 pasos (0,15 s) después del
  lanzamiento, fuera de la orden. El registro anota el nivel real de AFq5 en el controlador.
- E: quema del blanco 100 → 220 y del rayo 35 → 60 por pulso (cada 0,24 s, 5 s).
- R (huevo, 10 s): lanza cada 20 pasos (0,6 s) un fénix (Q) o un espíritu de W (bola con bomba y rayo del cielo, antes
  la bola menor de 900), dos W por cada Q. Lo que lanza el huevo (Q, W y los 4 rayos de E) lleva ×1,5 sobre el factor
  de la R; el fénix del huevo pega como la Q (2900, antes 1200) y los rayos como la E nueva (220/60). El estallido
  final sigue igual (1500).
- Sonido de la R: un bucle propio (RainOfFireLoop1, 4 s) que suena los 10 s y se corta al estallar; antes se repetía
  cada 4 s y la última vuelta seguía 2 s tras el estallido.
Uso: v28c.py ENTRADA_V28B.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')
REG = 'function Reg takes string s returns nothing' in src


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


assert 'Fnx_E2' in src and 'Fnx_BotT' not in src

cambia('\neffect array Fnx_E3\n', '\neffect array Fnx_E3\n// v28c: botón W con retardo y bucle de sonido del huevo por jugador.\n'
       'integer array Fnx_BotT\nsound array Fnx_SonR\n')

# --- botón W: quitar/dar AFq5 en el controlador, con retardo ---
cambia_en('Fnx_WBoton', '''    call SetPlayerAbilityAvailable(Player(p), 'AFq5', v and Fnx_Esp[p] > 0)
''', '''    call SetPlayerAbilityAvailable(Player(p), 'AFq5', v and Fnx_Esp[p] > 0)
    // v28c: además, AFq5 sólo existe en el controlador mientras quedan espíritus.
    if Game_Ctrl[p] != null then
        if v and Fnx_Esp[p] > 0 then
            if GetUnitAbilityLevel(Game_Ctrl[p], 'AFq5') == 0 then
                call UnitAddAbility(Game_Ctrl[p], 'AFq5')
            endif
        else
            call UnitRemoveAbility(Game_Ctrl[p], 'AFq5')
        endif
    endif
''')
if REG:
    cambia_en('Fnx_WBoton', '''    call Reg("fnx-w p=''', '''    call Reg("fnx-w-ctrl p=" + I2S(p) + " afq5=" + I2S(GetUnitAbilityLevel(Game_Ctrl[p], 'AFq5')))
    call Reg("fnx-w p=''')
    # el Reg de v28b quedó antes del bloque nuevo: moverlo detrás para anotar el estado final.
    f = funcion('Fnx_WBoton')
    lineas = f.split('\n')
    regs = [l for l in lineas if 'call Reg(' in l]
    assert len(regs) == 2
    resto = [l for l in lineas if 'call Reg(' not in l]
    k = resto.index('endfunction')
    src = src.replace(f, '\n'.join(resto[:k] + regs + resto[k:]))
cambia_en('Fnx_W', '    set Fnx_BotPend[p] = true\n', '    set Fnx_BotT[p] = 5\n')
cambia_en('Fnx_WLanzar', '    set Fnx_BotPend[p] = true\n', '    set Fnx_BotT[p] = 5\n')
cambia_en('Fnx_Tick', '''    set t = 0
    loop
        exitwhen t >= 8
        if Fnx_EspN[t] != Fnx_Esp[t] or Fnx_BotPend[t] then
''', '''    set t = 0
    loop
        exitwhen t >= 8
        // v28c: refresco del botón 5 pasos después de invocar o lanzar.
        if Fnx_BotT[t] > 0 then
            set Fnx_BotT[t] = Fnx_BotT[t] - 1
            if Fnx_BotT[t] == 0 then
                set Fnx_BotPend[t] = true
            endif
        endif
        if Fnx_EspN[t] != Fnx_Esp[t] or Fnx_BotPend[t] then
''')
# el reloj no se para con un refresco pendiente
cambia_en('Fnx_Tick', '''    if Fnx_Cnt <= 0 then
        set Fnx_Cnt = 0
        call PauseTimer(Fnx_Reloj)
    endif
''', '''    set t = 0
    loop
        exitwhen t >= 8 or Fnx_BotT[t] > 0
        set t = t + 1
    endloop
    if Fnx_Cnt <= 0 and t >= 8 then
        set Fnx_Cnt = 0
        call PauseTimer(Fnx_Reloj)
    endif
''')

# --- E: más daño ---
cambia_en('Fnx_PasoRayos', '''        call Fnx_Quema(p, x1, y1, b, 100., 35.)
        call Fnx_Quema(p, x2, y2, b, 0., 35.)
''', '''        // v28c: más daño (antes 100 y 35).
        call Fnx_Quema(p, x1, y1, b, 220., 60.)
        call Fnx_Quema(p, x2, y2, b, 0., 60.)
''')

# --- huevo: bucle de sonido de 10 s ---
cambia_en('Fnx_Huevo', '''    call Son_3D("Abilities\\\\Spells\\\\Demon\\\\RainOfFire\\\\RainOfFireLoop1.wav", x, y, 100, "SpellsEAX", Player(p))
''', '''    // v28c: bucle propio los 10 s (se corta al estallar).
    if Fnx_SonR[p] == null then
        set Fnx_SonR[p] = CreateSound("Abilities\\\\Spells\\\\Demon\\\\RainOfFire\\\\RainOfFireLoop1.wav", true, true, true, 10, 10, "SpellsEAX")
        call SetSoundChannel(Fnx_SonR[p], 11)
        call SetSoundDistances(Fnx_SonR[p], 600., 10000.)
        call SetSoundDistanceCutoff(Fnx_SonR[p], 3000.)
    endif
    call StopSound(Fnx_SonR[p], false, false)
    if GetLocalPlayer() == Player(p) then
        call SetSoundVolume(Fnx_SonR[p], 100)
    else
        call SetSoundVolume(Fnx_SonR[p], 75)
    endif
    call SetSoundPosition(Fnx_SonR[p], x, y, 0.)
    call StartSound(Fnx_SonR[p])
''')
cambia_en('Fnx_PasoHuevo', '''    if ModuloInteger(k, 133) == 0 and k < Fnx_NT[i] then
        call Son_3D("Abilities\\\\Spells\\\\Demon\\\\RainOfFire\\\\RainOfFireLoop1.wav", x, y, 100, "SpellsEAX", Player(p))
    endif
''', '')

# --- huevo: ×1,5 a lo que lanza, W en lugar de la bola menor ---
cambia_en('Fnx_PasoHuevo', '''    set Cop_Fac = Fnx_Fac[i]
    set Cop_AFac = Fnx_AFac[i]
''', '''    // v28c: lo que lanza el huevo (Q, W y rayos) pega ×1,5 por venir de la R.
    set Cop_Fac = Fnx_Fac[i] * 1.5
    set Cop_AFac = Fnx_AFac[i]
''')
cambia_en('Fnx_PasoHuevo', '''        call Fnx_Explota(p, x, y)
''', '''        // el estallido final, sin el ×1,5.
        set Cop_Fac = Fnx_Fac[i]
        if Fnx_SonR[p] != null then
            call StopSound(Fnx_SonR[p], false, true)
        endif
        call Fnx_Explota(p, x, y)
''')
cambia_en('Fnx_PasoHuevo', '                call Fnx_Quema(p, x, y, b, 130., 45.)\n',
          '                // v28c: como la E nueva (antes 130 y 45).\n                call Fnx_Quema(p, x, y, b, 220., 60.)\n')
cambia_en('Fnx_PasoHuevo', '''    // Cada 40 pasos sale un fénix (Icarus que vuelve al huevo) o una bola solar, por turnos.
    if k >= 30 and ModuloInteger(k - 30, 40) == 0 then
        set b = Fnx_Azar(p, x, y, 1300.)
        if b != null then
            if ModuloInteger((k - 30) / 40, 2) == 0 then
                set d = RMaxBJ(300., RMinBJ(1400., SquareRoot((GetUnitX(b) - x) * (GetUnitX(b) - x) + (GetUnitY(b) - y) * (GetUnitY(b) - y)) + 100.))
                call Fnx_Icaro(p, 2, x, y, Atan2(GetUnitY(b) - y, GetUnitX(b) - x), d, 2. * I2R(GetRandomInt(0, 1)) - 1., 50, 1200., 200.)
            else
                call Fnx_Bola(p, 1, x, y, GetUnitX(b), GetUnitY(b))
            endif
        endif
    endif
''', '''    // v28c: cada 20 pasos sale un fénix (Q, 2900 como la Q) o un espíritu de W (bomba y rayo del cielo), dos W por Q.
    if k >= 30 and ModuloInteger(k - 30, 20) == 0 then
        set b = Fnx_Azar(p, x, y, 1300.)
        if b != null then
            if ModuloInteger((k - 30) / 20, 3) == 0 then
                set d = RMaxBJ(300., RMinBJ(1400., SquareRoot((GetUnitX(b) - x) * (GetUnitX(b) - x) + (GetUnitY(b) - y) * (GetUnitY(b) - y)) + 100.))
                call Fnx_Icaro(p, 2, x, y, Atan2(GetUnitY(b) - y, GetUnitX(b) - x), d, 2. * I2R(GetRandomInt(0, 1)) - 1., 50, 2900., 225.)
            else
                call Fnx_Bola(p, 0, x, y, GetUnitX(b), GetUnitY(b))
            endif
        endif
    endif
''')

assert 'Fnx_BotPend[p] = true' not in src
if REG:
    assert src.index(U('function Reg_B takes')) < src.index(U('function Fnx_WBoton'))
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v28c: j listo' + (' (con registro)' if REG else ''))
