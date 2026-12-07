#!/usr/bin/env python3
"""diag-v31m b: el aviso sale 1,5 s después (el limpiador del chat lo borraba) y la línea «tiempo» va tras PreloadGenStart.
diag-v31m (05/12/2026), sobre v31m-lan: diagnóstico de fps con interruptores por chat (todos los clientes a la vez):
  -hilos   los 79 envoltorios ExecuteFunc de v31f/v31g llaman directo (sin hilo nuevo) / vuelven a hilo.
  -barras  apaga / enciende las barras de vida en modelo (relojes de 0,03 y 0,05 s y las 80+ piezas).
  -registro añade «tiempo» (segundos de partida) para sacar llamadas por segundo de las líneas «hilo».
Uso: diag_v31m.py ENTRADA_V31M_LAN.j SALIDA.j"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v31m-lan' in src and 'Diag_T' not in src
AVISO = 'timer Diag_Av= CreateTimer()\nstring Diag_Txt= ""\n'
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
src = src.replace('v31m-lan', 'v31m-diag')

n = 0
def env(m):
    global n
    n += 1
    ind, f = m.group(1), m.group(2)
    return (f'{ind}if HT_Directo then\n{ind}    call {f}()\n{ind}else\n{ind}    call ExecuteFunc("{f}")\n{ind}endif\n')
src = re.sub(r'^( *)call ExecuteFunc\("(\w+__T)"\)\n', env, src, flags=re.M)
assert n >= 79, n
src = src.replace('globals\n', 'globals\n// diag-v31m: interruptores -hilos y -barras.\nboolean HT_Directo= false\n' + AVISO + 'boolean Barras_Off= false\ntimer Diag_T= CreateTimer()\n', 1)

def antes(fn, cod):
    global src
    m = re.search(r'^function ' + fn + r' takes nothing returns nothing\n((?:    local [^\n]*\n)*)', src, re.M)
    assert m, fn
    src = src[:m.end()] + cod + src[m.end():]

antes('Barras_Heroes', '    if Barras_Off then\n        return\n    endif\n')
antes('Barras_Enemigos', '    if Barras_Off then\n        return\n    endif\n')

diag = '''
function Diag_Ocultar takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i >= 64
        if Barras_BU[i] != null then
            call SetUnitVertexColor(Barras_BU[i], 255, 255, 255, 0)
        endif
        if Barras_BJ[i] != null then
            call SetUnitVertexColor(Barras_BJ[i], 255, 255, 255, 0)
        endif
        if i < 12 and Barras_HB[i] != null then
            call SetUnitVertexColor(Barras_HB[i], 255, 255, 255, 0)
        endif
        set i = i + 1
    endloop
endfunction

function Diag_Mostrar takes nothing returns nothing
    call DisplayTimedTextToPlayer(GetLocalPlayer(), 0, 0, 8, Diag_Txt)
endfunction

function Diag_Chat takes string s returns nothing
    if s == "-hilos" then
        set HT_Directo = not HT_Directo
        if HT_Directo then
            set Diag_Txt = ("|cffffcc00diag: hilos DIRECTOS (sin ExecuteFunc)|r")
        else
            set Diag_Txt = ("|cffffcc00diag: hilos con ExecuteFunc (normal)|r")
        endif
        call TimerStart(Diag_Av, 1.5, false, function Diag_Mostrar)
    elseif s == "-barras" then
        set Barras_Off = not Barras_Off
        if Barras_Off then
            call Diag_Ocultar()
            set Diag_Txt = ("|cffffcc00diag: barras APAGADAS|r")
        else
            set Diag_Txt = ("|cffffcc00diag: barras encendidas|r")
        endif
        call TimerStart(Diag_Av, 1.5, false, function Diag_Mostrar)
    endif
endfunction

'''
m = re.search(r'^function Chat_Evento takes', src, re.M)
src = src[:m.start()] + diag.lstrip('\n') + src[m.start():]
a = '''    local integer p = GetPlayerId(GetTriggerPlayer())
    if not HealthBars__Visible then'''
assert src.count(a) == 1
src = src.replace(a, '''    local integer p = GetPlayerId(GetTriggerPlayer())
    call Diag_Chat(s)
    if not HealthBars__Visible then''')
a = '            call Preload("hilo " + HT_Nom[i] + " " + I2S(HT_Ini[i]) + "/" + I2S(HT_Fin[i]))\n'
assert src.count(a) == 1
m = re.search(r'^function Lan_Reg takes nothing returns nothing\n.*?    call PreloadGenStart\(\)\n', src, re.M | re.S)
src = src[:m.end()] + '    call Preload("tiempo " + R2S(TimerGetElapsed(Diag_T)) + " directo " + I2S(IntegerTertiaryOp(HT_Directo, 1, 0)) + " barras_off " + I2S(IntegerTertiaryOp(Barras_Off, 1, 0)))\n' + src[m.end():]
m = re.search(r'^function main takes nothing returns nothing\n((?:    local [^\n]*\n)*)', src, re.M)
src = src[:m.end()] + '    call TimerStart(Diag_T, 100000., false, null)\n' + src[m.end():]
out = src.replace('\n', '\r\n') if crlf else src
Path(sys.argv[2]).write_bytes(out.encode('latin-1'))
print('diag listo, envoltorios', n)
