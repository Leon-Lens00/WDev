#!/usr/bin/env python3
"""diag11-v31m (05/12/2026), sobre v31m-diag3 (automático, todo activo, sin ciclo): cuenta llamadas a nativas de
colocación/visibilidad/textos/búsquedas por la función que las hace, para ver qué sistema trabaja más por segundo.
Foto al empezar la wave 2; -registro escribe por función el total desde la foto, por nativa, y el censo de unidades.
Uso: diag11_v31m.py ENTRADA_DIAG3.j SALIDA.j
"""
import re, sys
src = open(sys.argv[1], encoding='latin-1').read()
NAT = [  # nombre, parámetros, retorno
 ('SetUnitX', 'unit a, real b', 'nothing'), ('SetUnitY', 'unit a, real b', 'nothing'),
 ('SetUnitFlyHeight', 'unit a, real b, real c', 'nothing'), ('SetUnitScale', 'unit a, real b, real c, real d', 'nothing'),
 ('SetUnitVertexColor', 'unit a, integer b, integer c, integer d, integer e', 'nothing'),
 ('SetUnitAnimationByIndex', 'unit a, integer b', 'nothing'), ('ShowUnit', 'unit a, boolean b', 'nothing'),
 ('SetUnitPosition', 'unit a, real b, real c', 'nothing'), ('SetUnitFacing', 'unit a, real b', 'nothing'),
 ('SetTextTagText', 'texttag a, string b, real c', 'nothing'), ('SetTextTagPos', 'texttag a, real b, real c, real d', 'nothing'),
 ('SetTextTagColor', 'texttag a, integer b, integer c, integer d, integer e', 'nothing'),
 ('SetTextTagVisibility', 'texttag a, boolean b', 'nothing'),
 ('GroupEnumUnitsInRange', 'group a, real b, real c, real d, boolexpr e', 'nothing'),
 ('GroupEnumUnitsInRect', 'group a, rect b, boolexpr c', 'nothing'),
 ('AddSpecialEffect', 'string a, real b, real c', 'effect'), ('AddSpecialEffectTarget', 'string a, widget b, string c', 'effect'),
 ('CreateUnit', 'player a, integer b, real c, real d, real e', 'unit'),
]
def cambia(v, n):
    global src
    assert src.count(v) == 1, (src.count(v), v[:100])
    src = src.replace(v, n)
cambia('        if Auto_W2 == 80 then\n', '        if Auto_W2 == 1 then\n            call Cn_Foto()\n        endif\n        if Auto_W2 == -1 then\n')
pat = re.compile(r'(?<![\w.])(' + '|'.join(n for n, _, _ in NAT) + r')\(')
nombres = []
out = []; fid = -1; cur = ''
for l in src.split('\n'):
    m = re.match(r'function (\w+) takes', l)
    if m:
        fid = -1; cur = m.group(1)
    elif pat.search(l) and not l.lstrip().startswith('//') and not l.lstrip().startswith('native'):
        if fid < 0:
            nombres.append(cur); fid = len(nombres) - 1
        l = pat.sub(lambda mm: 'Cn_%s(%d, ' % (mm.group(1), fid), l)
    out.append(l)
src = '\n'.join(out)
N = len(nombres)
src = src.replace('globals\n', 'globals\n    integer array Cn_F\n    integer array Cn_F0\n    integer array Cn_K\n    integer array Cn_K0\n    real Cn_T0 = 0.\n    string array Cn_Nom\n    integer Cn_Pz = 0\n    integer Cn_Un = 0\n    integer Cn_Vis = 0\n', 1)
fun = ''
for k, (n, a, r) in enumerate(NAT):
    args = ', '.join(x.split()[1] for x in a.split(', '))
    body = ('return ' if r != 'nothing' else 'call ') + '%s(%s)' % (n, args)
    fun += 'function Cn_%s takes integer i, %s returns %s\n    set Cn_F[i] = Cn_F[i] + 1\n    set Cn_K[%d] = Cn_K[%d] + 1\n    %s\nendfunction\n' % (n, a, r, k, k, body)
i = src.index('\nendglobals\n'); k = src.index('\nfunction ', i)
src = src[:k] + '\n' + fun + src[k:]
foto = 'function Cn_Foto takes nothing returns nothing\n    local integer i = 0\n    set Cn_T0 = TimerGetElapsed(Diag_T)\n    loop\n        exitwhen i >= %d\n        set Cn_F0[i] = Cn_F[i]\n        set i = i + 1\n    endloop\n    set i = 0\n    loop\n        exitwhen i >= %d\n        set Cn_K0[i] = Cn_K[i]\n        set i = i + 1\n    endloop\nendfunction\n' % (N, len(NAT))
foto += 'function Cn_Censo takes nothing returns nothing\n    local unit u = GetEnumUnit()\n    if GetOwningPlayer(u) == CAMERA_DUMMY_PLAYER then\n        set Cn_Pz = Cn_Pz + 1\n        if not IsUnitHidden(u) then\n            set Cn_Vis = Cn_Vis + 1\n        endif\n    elseif UnitAlive(u) then\n        set Cn_Un = Cn_Un + 1\n    endif\n    set u = null\nendfunction\n'
foto += 'function Cn_Volcar takes nothing returns nothing\n    local integer i = 0\n    local group g = CreateGroup()\n'
foto += ''.join('    set Cn_Nom[%d] = "%s"\n' % (k, n) for k, n in enumerate(nombres))
foto += '    set Cn_Pz = 0\n    set Cn_Un = 0\n    set Cn_Vis = 0\n    call GroupEnumUnitsInRect(g, bj_mapInitialPlayableArea, null)\n    call ForGroup(g, function Cn_Censo)\n    call DestroyGroup(g)\n    set g = null\n'
foto += '    call Preload("llamadas t " + R2S(TimerGetElapsed(Diag_T)) + " foto " + R2S(Cn_T0) + " piezas " + I2S(Cn_Pz) + " visibles " + I2S(Cn_Vis) + " vivas " + I2S(Cn_Un))\n'
foto += ''.join('    call Preload("nat %s " + I2S(Cn_K[%d] - Cn_K0[%d]))\n' % (n, k, k) for k, (n, _, _) in enumerate(NAT))
foto += '    loop\n        exitwhen i >= %d\n        if Cn_F[i] - Cn_F0[i] > 0 then\n            call Preload("fn " + Cn_Nom[i] + " " + I2S(Cn_F[i] - Cn_F0[i]))\n        endif\n        set i = i + 1\n    endloop\nendfunction\n' % N
cambia('function Lan_Reg takes nothing returns nothing\n', foto + 'function Lan_Reg takes nothing returns nothing\n')
cambia('    call Preload("v31m-diag j" + I2S(me)', '    call ExecuteFunc("Cn_Volcar")\n    call Preload("v31m-diag j" + I2S(me)')
open(sys.argv[2], 'w', encoding='latin-1', newline='').write(src)
print('diag11: funciones con nativas contadas', N)
