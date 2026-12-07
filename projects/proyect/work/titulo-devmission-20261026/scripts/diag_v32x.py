"""v32x-diag (06/12/2026): registro de la carga para hallar dónde se cierra v32x (Leon: «un informe con cada
precargado sabremos en cual terminar o da crash»).

Uso: diag_v32x.py J_ENTRADA J_SALIDA

Antes de cada instrucción de main, Precarga_Todo, Peru_Registrar, Son_Init, DevWave_Inicio y Title_Init escribe
CustomMapData/lat/v32x-diag.txt con sólo la última marca («Función:línea» y, en la precarga, e/i/x de los bucles).
Al entrar en cada función que llama main deja «> Función». Tras main, un reloj escribe «vivo N» cada 0,25 s
durante 30 s con la última marca. Si el juego se cierra, la última línea del archivo es el paso que lo rompió.
"""
import re
import sys
from pathlib import Path

J_IN, J_OUT = sys.argv[1:3]
L = Path(J_IN).read_text(encoding='latin-1').split('\n')
ARCH = 'lat\\\\%s.txt' % (sys.argv[3] if len(sys.argv) > 3 else 'v32x-diag')

def rango(nombre):
    a = next(i for i, l in enumerate(L) if re.match(r'function %s takes' % nombre, l))
    b = next(i for i in range(a, len(L)) if L[i].startswith('endfunction'))
    return a, b

# Funciones que llama main (directas o por ExecuteFunc).
a, b = rango('main')
llamadas = []
for l in L[a:b]:
    for m in re.finditer(r'call (\w+)\(|ExecuteFunc\("(\w+)"\)', l):
        n = m.group(1) or m.group(2)
        if n not in llamadas and n not in ('ExecuteFunc', 'RemoveUnit', 'CreateUnit', 'Player', 'SetCameraBounds') \
                and any(re.match(r'function %s takes' % n, x) for x in L):
            llamadas.append(n)
POR_LINEA = ['main', 'Precarga_Todo', 'Peru_Registrar', 'Son_Init', 'DevWave_Inicio', 'Title_Init']
inserta = {}   # índice de línea -> texto a insertar antes
for f in set(llamadas) | set(POR_LINEA):
    a, b = rango(f)
    if f in POR_LINEA:
        extra = ' + " e=" + I2S(e) + " i=" + I2S(i)' if f == 'Precarga_Todo' else ''
        for k in range(a + 1, b):
            s = L[k].strip()
            if s.startswith(('call ', 'set ')) and not s.startswith('set Dg_'):
                ind = L[k][:len(L[k]) - len(L[k].lstrip())]
                inserta[k] = '%scall Dg("%s:%d"%s)' % (ind, f, k + 1, extra)
    else:
        k = a + 1
        while L[k].strip().startswith('local ') or not L[k].strip() or L[k].strip().startswith('//'):
            k += 1
        inserta.setdefault(k, '    call Dg("> %s")' % f)
# Fin de main: marca y reloj.
a, b = rango('main')
inserta[b] = ('    call Dg("main fin")\n'
              '    call TimerStart(CreateTimer(), 0.25, true, function Dg_Tic)')
out = []
for i, l in enumerate(L):
    if i in inserta:
        out.append(inserta[i])
    out.append(l)
src = '\n'.join(out)
g = src.index('\nendglobals\n')
src = src[:g] + '\n    string Dg_Ult = ""\n    integer Dg_N = 0' + src[g:]
e = src.index('\nendglobals\n') + len('\nendglobals\n')
nat = [m.end() for m in re.finditer(r'(?m)^\s*native .*\n', src)]
if nat and nat[-1] > e:
    e = nat[-1]
src = src[:e] + '''
// v32x-diag: última marca de la carga en CustomMapData\\lat\\v32x-diag.txt.
function Dg takes string s returns nothing
    set Dg_Ult = s
    call PreloadGenClear()
    call Preload(s)
    call PreloadGenEnd("%s")
endfunction

function Dg_Tic takes nothing returns nothing
    set Dg_N = Dg_N + 1
    call PreloadGenClear()
    call Preload("vivo " + I2S(Dg_N) + " (ultima marca: " + Dg_Ult + ")")
    call PreloadGenEnd("%s")
    if Dg_N >= 120 then
        call DestroyTimer(GetExpiredTimer())
    endif
endfunction
''' % (ARCH, ARCH) + src[e:]
Path(J_OUT).write_text(src, encoding='latin-1')
print('v32x-diag: marcas', len(inserta), 'funciones de main', len(llamadas))
