"""v32z-diag (06/12/2026): como diag_v32y.py, con marcas también en Inicio_Arranque, Ent_Azar y Title_Begin (entrada directa).
cierra al acabar la selección de héroe, ~49 s; v32l no).

Uso: diag_v32y.py J_ENTRADA J_SALIDA NOMBRE

- Antes de cada instrucción de las funciones de POR_LINEA escribe CustomMapData/lat/NOMBRE.txt con la marca
  (escritura inmediata: si el juego se cierra ahí, es la última línea).
- Al entrar en cualquier otra función guarda su nombre en Dg_F (sólo una asignación, sin escribir).
- Tras main, un reloj escribe cada 0,25 s durante 180 s «vivo N | función Dg_F | marca Dg_Ult».
"""
import re
import sys
from pathlib import Path

J_IN, J_OUT, NOMBRE = sys.argv[1:4]
ARCH = 'lat\\\\%s.txt' % NOMBRE
L = Path(J_IN).read_text(encoding='latin-1').split('\n')
POR_LINEA = ['main', 'Precarga_Todo', 'Peru_Registrar', 'Son_Init', 'DevWave_Inicio', 'Title_Init', 'Title_Exit',
             'Inicio_Arranque', 'Ent_Azar', 'Inicio_Entrar', 'Title_Begin', 'Title_Partida', 'Shop_Construir', 'ConversationUI___Start']
CAB = re.compile(r'^\s*function (\w+) takes')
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
        extra = ' + " e=" + I2S(e) + " i=" + I2S(i)' if f == 'Precarga_Todo' else ''
        for k in range(i + 1, b):
            s = L[k].strip()
            if s.startswith(('call ', 'set ')):
                ind = L[k][:len(L[k]) - len(L[k].lstrip())]
                inserta[k] = '%scall Dg("%s:%d"%s)' % (ind, f, k + 1, extra)
    k = i + 1
    while k < b and (L[k].strip().startswith('local ') or not L[k].strip() or L[k].strip().startswith('//')):
        k += 1
    pre = '    set Dg_F = "%s"' % f
    inserta[k] = pre + ('\n' + inserta[k] if k in inserta else '')
    i = b + 1
for f in POR_LINEA:
    assert f in funcs, f
a = next(i for i, l in enumerate(L) if l.startswith('function main takes'))
b = next(k for k in range(a, len(L)) if L[k].strip() == 'endfunction')
inserta[b] = ('    call Dg("main fin")\n    call TimerStart(CreateTimer(), 0.25, true, function Dg_Tic)')
out = []
for i, l in enumerate(L):
    if i in inserta:
        out.append(inserta[i])
    out.append(l)
src = '\n'.join(out)
g = src.index('\nendglobals\n')
src = src[:g] + '\n    string Dg_Ult = ""\n    string Dg_F = ""\n    integer Dg_N = 0' + src[g:]
e = src.index('\nendglobals\n') + len('\nendglobals\n')
nat = [m.end() for m in re.finditer(r'(?m)^\s*native .*\n', src)]
if nat and nat[-1] > e:
    e = nat[-1]
src = src[:e] + '''
// v32z-diag: última marca en CustomMapData\\\\lat\\\\%(n)s.txt.
function Dg takes string s returns nothing
    set Dg_Ult = s
    call PreloadGenClear()
    call Preload(s + " | funcion " + Dg_F)
    call PreloadGenEnd("%(a)s")
endfunction

function Dg_Tic takes nothing returns nothing
    set Dg_N = Dg_N + 1
    call PreloadGenClear()
    call Preload("vivo " + I2S(Dg_N) + " | funcion " + Dg_F + " | marca " + Dg_Ult)
    call PreloadGenEnd("%(a)s")
    if Dg_N >= 720 then
        call DestroyTimer(GetExpiredTimer())
    endif
endfunction
''' % {'n': NOMBRE, 'a': ARCH} + src[e:]
# Dg y Dg_Tic no se marcan a sí mismas (se añadieron después del recorrido).
Path(J_OUT).write_text(src, encoding='latin-1')
print('%s: marcas por línea %d, funciones %d' % (NOMBRE, sum('call Dg(' in v for v in inserta.values()), len(funcs)))
