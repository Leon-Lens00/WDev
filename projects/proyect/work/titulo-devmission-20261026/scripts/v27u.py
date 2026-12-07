#!/usr/bin/env python3
"""v27u (30/11/2026), sobre v27t: menos peso (recursos_v27u.py, musica_v27u.py) y la música precargada por mapa.

Leon: "en el mapa tambien solo precargaremos la musica que es usara en el mapa y luego se borrara ya que no se usara
mas, ya que actualmente creo estan cargadas todas desde el inicio".
- Precarga_Todo ya no precarga los 17 temas de oleada (sí DialogoTema, que suena en cada mapa, e IntroCancion).
- Ronda_TemaPrecargar: al abrir el diálogo de cada mapa (Dlg_Abrir) precarga sólo los dos temas de ese mapa (Rush:
  Ronda_TemaIndice sin y con Rush_TemaB; normal: los de las oleadas Ola_N y Ola_N + 1).
- Cada tema ya se crea al sonar y se destruye al pararse (v26s: Ronda_TemaCrear / StopSound(..., true, ...)); no hay
  forma en JASS de vaciar la caché de archivos de Preload, así que lo que se gana es no leer al empezar los que no
  van a sonar.
- Rutas de los duplicados quitados (duplicados.json de recursos_v27u.py) en las cadenas del j (precargas).
Uso: v27u.py ENTRADA_V27T.j DUPLICADOS.json SALIDA.j
"""
import json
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


assert 'v27u' not in src
# 1. Precarga_Todo sin los temas de oleada.
for i in range(1, 18):
    cambia('    call Preload("war3mapImported\\\\OleadaTema%d.mp3")\n' % i, '')
assert 'OleadaTema' not in re.search(r'function Precarga_Todo takes.*?endfunction', src, re.S).group(0)
cambia('    call Preload("war3mapImported\\\\DialogoTema.mp3")\n',
       '    // v27u: los temas de oleada ya no (Ronda_TemaPrecargar, al abrir el diálogo de cada mapa).\n'
       '    call Preload("war3mapImported\\\\DialogoTema.mp3")\n')

# 2. Los dos temas del mapa, al abrir su diálogo.
cambia('''function Ronda_TemaEmpezar takes nothing returns nothing
''', '''// v27u: precarga sólo los temas del mapa que empieza (Leon): Rush, los dos de Ronda_TemaIndice (antes y desde la
// tanda 6); normal, los de las oleadas Ola_N y Ola_N + 1.
function Ronda_TemaPrecargar takes nothing returns nothing
    local boolean b = Rush_TemaB
    local integer i = IMaxBJ(1, Ola_N)
    local integer k = i + 1
    if Rush_Modo then
        set Rush_TemaB = false
        set i = Ronda_TemaIndice()
        set Rush_TemaB = true
        set k = Ronda_TemaIndice()
        set Rush_TemaB = b
    endif
    if i >= 1 and i <= 17 then
        call Preload("war3mapImported\\\\OleadaTema" + I2S(i) + ".mp3")
    endif
    if k >= 1 and k <= 17 and k != i then
        call Preload("war3mapImported\\\\OleadaTema" + I2S(k) + ".mp3")
    endif
endfunction

function Ronda_TemaEmpezar takes nothing returns nothing
''')
cambia('''    if not Dlg_Epi then
        call Ronda_TemaParar()
        if Dlg_Tema != null then''', '''    if not Dlg_Epi then
        call Ronda_TemaParar()
        call Ronda_TemaPrecargar()
        if Dlg_Tema != null then''')

# 3. Rutas de duplicados.
n = 0
for viejo, nuevo in json.loads(Path(sys.argv[2]).read_text()):
    pat = re.compile('"' + re.escape(viejo.replace('\\', '\\\\')) + '"', re.I)
    src, c = pat.subn(lambda m: '"' + nuevo.replace('\\', '\\\\') + '"', src)
    n += c
low = src.lower()
for viejo, _ in json.loads(Path(sys.argv[2]).read_text()):
    assert ('"' + viejo.replace('\\', '\\\\') + '"').lower() not in low, viejo

var = ''
mm = re.search(r'call Reg\("inicio v27t-([a-z0-9-]+)"\)', src)
if mm:
    var = mm.group(1)
    cambia('call Reg("inicio v27t-%s")' % var, 'call Reg("inicio v27u-%s")' % var)
for x, y in (('call PreloadGenEnd("lat\\\\v27t-1.txt")', 'call PreloadGenEnd("lat\\\\v27u-1.txt")'),
             ('"lat\\\\v27t-lan-j"', '"lat\\\\v27u-lan-j"'),
             ('"lat\\\\v27t-registro-j"', '"lat\\\\v27u-registro-j"')):
    assert src.count(x) <= 1, x
    src = src.replace(x, y)
assert 'v27t-' not in re.sub(r'//[^\n]*', '', src), 'quedan nombres v27t'
Path(sys.argv[3]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v27u: música por mapa; %d rutas de duplicados' % n, var and '(registro %s)' % var)
