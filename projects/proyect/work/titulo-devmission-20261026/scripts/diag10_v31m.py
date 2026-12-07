#!/usr/bin/env python3
"""diag10-v31m (05/12/2026), sobre v31m-diag3 (automático, todo activo, sin ciclo): cuenta efectos y unidades creados
por la función que los crea. Cada AddSpecialEffect, AddSpecialEffectTarget y CreateUnit del mapa pasa por un contador
con el número de su función. Al empezar la wave 2 se guarda una foto; -registro escribe, por función, el total y lo
creado desde la foto, con los segundos transcurridos.
Uso: diag10_v31m.py ENTRADA_DIAG3.j SALIDA.j
"""
import re, sys
src = open(sys.argv[1], encoding='latin-1').read()
def cambia(v, n):
    global src
    assert src.count(v) == 1, (src.count(v), v[:100])
    src = src.replace(v, n)
cambia('        if Auto_W2 == 80 then\n', '        if Auto_W2 == 1 then\n            call Ef_Foto()\n        endif\n        if Auto_W2 == -1 then\n')
lines = src.split('\n')
nombres = []
fid = -1
out = []
for l in lines:
    m = re.match(r'function (\w+) takes', l)
    if m:
        fid = -1
        nombres_actual = m.group(1)
    if ('AddSpecialEffect' in l or 'CreateUnit(' in l) and not l.lstrip().startswith('//') and 'function ' not in l:
        if fid < 0:
            nombres.append(nombres_actual); fid = len(nombres) - 1
        l = re.sub(r'\bAddSpecialEffectTarget\(', 'Ef_T(%d, ' % fid, l)
        l = re.sub(r'\bAddSpecialEffect\(', 'Ef_P(%d, ' % fid, l)
        l = re.sub(r'(?<![\w.])CreateUnit\(', 'Ef_U(%d, ' % fid, l)
    out.append(l)
src = '\n'.join(out)
N = len(nombres)
src = src.replace('globals\n', 'globals\n    integer array Ef_E\n    integer array Ef_UC\n    integer array Ef_E0\n    integer array Ef_U0\n    real Ef_T0 = 0.\n    string array Ef_Nom\n', 1)
fun = '''
function Ef_P takes integer i, string m, real x, real y returns effect
    set Ef_E[i] = Ef_E[i] + 1
    return AddSpecialEffect(m, x, y)
endfunction
function Ef_T takes integer i, string m, widget w, string a returns effect
    set Ef_E[i] = Ef_E[i] + 1
    return AddSpecialEffectTarget(m, w, a)
endfunction
function Ef_U takes integer i, player p, integer id, real x, real y, real f returns unit
    set Ef_UC[i] = Ef_UC[i] + 1
    return CreateUnit(p, id, x, y, f)
endfunction
'''
i = src.index('\nendglobals\n')
k = src.index('\nfunction ', i)
src = src[:k] + '\n' + fun + src[k:]
# Ef_Foto y el volcado van antes de Lan_Reg (que usa Diag_T, ya declarado).
foto = 'function Ef_Foto takes nothing returns nothing\n    local integer i = 0\n    set Ef_T0 = TimerGetElapsed(Diag_T)\n    loop\n        exitwhen i >= %d\n        set Ef_E0[i] = Ef_E[i]\n        set Ef_U0[i] = Ef_UC[i]\n        set i = i + 1\n    endloop\nendfunction\n' % N
foto += 'function Ef_Volcar takes nothing returns nothing\n    local integer i = 0\n'
foto += ''.join('    set Ef_Nom[%d] = "%s"\n' % (k, n) for k, n in enumerate(nombres))
foto += '''    call Preload("efectos t " + R2S(TimerGetElapsed(Diag_T)) + " foto " + R2S(Ef_T0))
    loop
        exitwhen i >= %d
        if Ef_E[i] + Ef_UC[i] > 0 then
            call Preload("ef " + Ef_Nom[i] + " e " + I2S(Ef_E[i]) + " u " + I2S(Ef_UC[i]) + " w2e " + I2S(Ef_E[i] - Ef_E0[i]) + " w2u " + I2S(Ef_UC[i] - Ef_U0[i]))
        endif
        set i = i + 1
    endloop
endfunction
''' % N
cambia('function Lan_Reg takes nothing returns nothing\n', foto + 'function Lan_Reg takes nothing returns nothing\n')
cambia('    call Preload("v31m-diag j" + I2S(me)', '    call Ef_Volcar()\n    call Preload("v31m-diag j" + I2S(me)')
open(sys.argv[2], 'w', encoding='latin-1', newline='').write(src)
print('diag10: funciones con creación', N)
