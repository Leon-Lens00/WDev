"""v33d-mapa2-diag (07/12/2026): diagnóstico del cierre al empezar la wave 1 del mapa 2 (informe
2026-12-07-010000-devmission-v33c-cierre-wave1-mapa2.md). Se cierra igual con y sin la precarga de jefes por efecto y
con y sin las variantes brasileñas.

Uso: diag_v33d.py J_ENTRADA J_SALIDA NOMBRE

- Cada función empieza con Dg_E("nombre"): guarda el nombre y, con Dg_On, escribe en CustomMapData/lat/NOMBRE.txt las
  16 últimas entradas (número y función), de la más vieja a la más nueva. Escritura inmediata: si el juego se cierra, la
  última línea del archivo es la última función que empezó.
- Ronda_LanzarYa (empieza la wave) activa Dg_On y marca cada una de sus instrucciones.
- Antes de eso, un reloj escribe cada 1 s «vivo N | función» (para saber si se cerró antes de empezar la wave).
"""
import re
import sys
from pathlib import Path

J_IN, J_OUT, NOMBRE = sys.argv[1:4]
# b: el registro detallado empieza al entrar en la partida (Title_Partida), no al lanzar la wave.
DESDE = sys.argv[4] if len(sys.argv) > 4 else 'Ronda_LanzarYa'
# c: Dlg_Fin, sólo cuando de verdad cierra el diálogo (tras «set Dlg_Espera=false»), y 8 entradas en vez de 16.
ANILLO = 8 if DESDE == 'Dlg_Fin' else 16
ARCH = 'lat\\\\%s.txt' % NOMBRE
L = Path(J_IN).read_text(encoding='latin-1').split('\n')
POR_LINEA = ['Ronda_LanzarYa']
CAB = re.compile(r'^function (\w+) takes')
inserta = {}
funcs = []
i = 0
while i < len(L):
    m = CAB.match(L[i])
    if not m:
        i += 1
        continue
    f = m.group(1)
    b = next(k for k in range(i + 1, len(L)) if L[k].strip() == 'endfunction')
    funcs.append(f)
    if f in POR_LINEA:
        for k in range(i + 1, b):
            s = L[k].strip()
            if s.startswith(('call ', 'set ')):
                ind = L[k][:len(L[k]) - len(L[k].lstrip())]
                inserta[k] = '%scall Dg_E("%s:%d")' % (ind, f, k + 1)
    k = i + 1
    while k < b and (L[k].strip().startswith('local ') or not L[k].strip() or L[k].strip().startswith('//')):
        k += 1
    pre = '    call Dg_E("%s")' % f
    if f == DESDE and f != 'Dlg_Fin':
        pre = '    set Dg_On = true\n' + pre
    inserta[k] = pre + ('\n' + inserta[k] if k in inserta else '')
    i = b + 1
for f in POR_LINEA:
    assert f in funcs, f
a = next(i for i, l in enumerate(L) if l.startswith('function main takes'))
b = next(k for k in range(a, len(L)) if L[k].strip() == 'endfunction')
inserta[b] = '    call TimerStart(CreateTimer(), 1., true, function Dg_Tic)'
out = []
for i, l in enumerate(L):
    if i in inserta:
        out.append(inserta[i])
    out.append(l)
src = '\n'.join(out)
if DESDE == 'Dlg_Fin':
    assert src.count('    set Dlg_Espera=false\n') == 1
    src = src.replace('    set Dlg_Espera=false\n', '    set Dlg_Espera=false\n    set Dg_On = true\n')
g = src.index('\nendglobals\n')
src = src[:g] + '\n    string Dg_F = ""\n    boolean Dg_On = false\n    string array Dg_R\n    integer Dg_N = 0\n    integer Dg_V = 0' + src[g:]
e = src.index('\nendglobals\n') + len('\nendglobals\n')
nat = [m.end() for m in re.finditer(r'(?m)^\s*native .*\n', src)]
if nat and nat[-1] > e:
    e = nat[-1]
src = src[:e] + '''
// v33d-diag: últimas funciones en CustomMapData\\\\lat\\\\%(n)s.txt.
function Dg_E takes string f returns nothing
    local integer i
    set Dg_F = f
    if Dg_On then
        set Dg_N = Dg_N + 1
        set Dg_R[Dg_N - (Dg_N / %(r)d) * %(r)d] = I2S(Dg_N) + " " + f
        call PreloadGenClear()
        set i = Dg_N - %(r)d + 1
        loop
            exitwhen i > Dg_N
            if i >= 1 then
                call Preload(Dg_R[i - (i / %(r)d) * %(r)d])
            endif
            set i = i + 1
        endloop
        call PreloadGenEnd("%(a)s")
    endif
endfunction

function Dg_Tic takes nothing returns nothing
    if Dg_On then
        call DestroyTimer(GetExpiredTimer())
        return
    endif
    set Dg_V = Dg_V + 1
    call PreloadGenClear()
    call Preload("vivo " + I2S(Dg_V) + " | funcion " + Dg_F)
    call PreloadGenEnd("%(a)s")
endfunction
''' % {'n': NOMBRE, 'a': ARCH, 'r': ANILLO} + src[e:]
Path(J_OUT).write_text(src, encoding='latin-1')
print('%s: funciones %d, marcas en Ronda_LanzarYa %d' % (NOMBRE, len(funcs), sum('Ronda_LanzarYa:' in v for v in inserta.values())))
