#!/usr/bin/env python3
"""diag13-v31n (05/12/2026), sobre un j automático (diag3 + v31n): perfil del script. Cada función cuenta sus
entradas (Pf_C) y las vueltas de sus bucles (Pf_L). Foto al empezar la wave 2; -registro escribe por función lo
ocurrido desde la foto. Se omiten funciones constant y las de arranque (Init/main/config) para no rozar el límite de
operaciones.
Uso: diag13_v31n.py ENTRADA.j SALIDA.j
"""
import re, sys
src = open(sys.argv[1], encoding='latin-1').read()
def cambia(v, n):
    global src
    assert src.count(v) == 1, (src.count(v), v[:100])
    src = src.replace(v, n)
cambia('        if Auto_W2 == 80 then\n', '        if Auto_W2 == 1 then\n            call ExecuteFunc("Pf_Foto")\n        endif\n        if Auto_W2 == -1 then\n')
lines = src.split('\n')
out = []; nombres = []; i = 0; fid = -1; enf = False
salta = re.compile(r'(?i)init|^main$|^config$|Datos|Llenar|^Pf_|^Cn_|^Lan_Reg$|Precarga|Preload')
while i < len(lines):
    l = lines[i]
    m = re.match(r'\s*function (\w+) takes', l)
    if m:
        nom = m.group(1); fid = -1; enf = False
        out.append(l); i += 1
        if not salta.search(nom):
            nombres.append(nom); fid = len(nombres) - 1; enf = True
            while i < len(lines) and (re.match(r'\s*local ', lines[i]) or lines[i].strip() == '' or lines[i].strip().startswith('//')):
                out.append(lines[i]); i += 1
            out.append('    set Pf_C[%d] = Pf_C[%d] + 1' % (fid, fid))
        continue
    if re.match(r'\s*endfunction', l):
        enf = False
    out.append(l)
    if enf and re.match(r'\s*loop\s*(//.*)?$', l):
        out.append('    set Pf_L[%d] = Pf_L[%d] + 1' % (fid, fid))
    i += 1
src = '\n'.join(out)
N = len(nombres)
src = src.replace('globals\n', 'globals\n    integer array Pf_C\n    integer array Pf_L\n    integer array Pf_C0\n    integer array Pf_L0\n    real Pf_T0 = 0.\n    string array Pf_Nom\n    integer Pf_I = 0\n', 1)
fun = 'function Pf_Foto takes nothing returns nothing\n    local integer i = 0\n    set Pf_T0 = TimerGetElapsed(Diag_T)\n    loop\n        exitwhen i >= %d\n        set Pf_C0[i] = Pf_C[i]\n        set Pf_L0[i] = Pf_L[i]\n        set i = i + 1\n    endloop\nendfunction\n' % N
# nombres en trozos de 500 para no rozar el límite de operaciones
for k in range(0, N, 500):
    fun += 'function Pf_Nombres%d takes nothing returns nothing\n' % (k // 500) + ''.join('    set Pf_Nom[%d] = "%s"\n' % (j, nombres[j]) for j in range(k, min(N, k + 500))) + 'endfunction\n'
fun += 'function Pf_Trozo takes nothing returns nothing\n    local integer f = IMinBJ(Pf_I + 600, %d)\n    local integer c\n    local integer l\n    loop\n        exitwhen Pf_I >= f\n        set c = Pf_C[Pf_I] - Pf_C0[Pf_I]\n        set l = Pf_L[Pf_I] - Pf_L0[Pf_I]\n        if c + l > 0 then\n            call Preload("pf " + Pf_Nom[Pf_I] + " " + I2S(c) + " " + I2S(l))\n        endif\n        set Pf_I = Pf_I + 1\n    endloop\nendfunction\n' % N
fun += 'function Pf_Volcar takes nothing returns nothing\n' + ''.join('    call ExecuteFunc("Pf_Nombres%d")\n' % (k // 500) for k in range(0, N, 500))
fun += '    call Preload("perfil t " + R2S(TimerGetElapsed(Diag_T)) + " foto " + R2S(Pf_T0))\n    set Pf_I = 0\n' + ''.join('    call ExecuteFunc("Pf_Trozo")\n' for _ in range(0, N, 600)) + 'endfunction\n'
cambia('function Lan_Reg takes nothing returns nothing\n', fun + 'function Lan_Reg takes nothing returns nothing\n')
cambia('    call Preload("v31m-diag j" + I2S(me)', '    call ExecuteFunc("Pf_Volcar")\n    call Preload("v31m-diag j" + I2S(me)')
open(sys.argv[2], 'w', encoding='latin-1', newline='').write(src)
print('diag13: funciones medidas', N)
