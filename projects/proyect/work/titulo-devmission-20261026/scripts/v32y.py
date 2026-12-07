"""v32y (06/12/2026): causa del cierre al cargar v32n..v32x.

Uso: v32y.py EXTRAIDO_DIR J_ENTRADA J_SALIDA

v32n (archivos_v32n.py) quitó del mapa imágenes de intro, título, modos, nombres de jefe y los rayos de la
presentación, pero sus destructibles de piel (DT*, DP04-08, DPN*, YN*) siguen en el w3b. UserInterface_ApplySkin
crea el destructible para cambiar la piel; con una textura que no está en el mapa, el juego se cierra
(v32x-diag: última marca Precarga_Todo, JefePres_Dummy('uidg', 'DP04'), textura JefeRayo1.blp).

Arreglo: tabla Skin_Falta con los destructibles cuya textura importada (war3mapImported\\) no está en el mapa,
calculada aquí del w3b y de los archivos extraídos; ApplySkin no hace nada con ellos.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from w3b_titulo import parse  # noqa: E402

X, J_IN, J_OUT = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
files = {str(p.relative_to(X)).replace('/', '\\').lower() for p in X.rglob('*') if p.is_file()}
_, (orig, cust) = parse((X / 'war3map.w3b').read_bytes())
falta = []
for base, new, mods in cust:
    for mid, ty, val, end in mods:
        if mid == b'btxf':
            f = val.decode('latin-1').lower()
            if f.startswith('war3mapimported\\') and f not in files and f + '.blp' not in files:
                falta.append(new.decode('latin-1'))
falta = sorted(set(falta))
assert 'DP04' in falta and 'DP00' not in falta and len(falta) > 100, len(falta)

src = Path(J_IN).read_text(encoding='latin-1')
g = src.index('\nendglobals\n')
src = src[:g] + '\n    // v32y: destructibles de piel sin su textura en el mapa.\n    hashtable Skin_FaltaHT = null' + src[g:]
a = '    function UserInterface_ApplySkin takes unit u,integer texture returns boolean\n'
assert src.count(a) == 1
fn = ['// v32y: pieles cuya textura importada no está en el mapa (quitadas en v32n). Ponerlas cerraba el juego.',
      'function Skin_Falta takes integer t returns boolean',
      '    if Skin_FaltaHT == null then',
      '        set Skin_FaltaHT = InitHashtable()']
fn += ["        call SaveBoolean(Skin_FaltaHT, '%s', 0, true)" % i for i in falta]
fn += ['    endif', '    return LoadBoolean(Skin_FaltaHT, t, 0)', 'endfunction', '', '']
src = src.replace(a, '\n'.join(fn) + a)
b = '''        local boolean out= false
        
        if ( texture != 0 ) then
            
            call UnitAddAbility(u, s__Interface_SKIN_CHANGE_ABILITY)'''
assert src.count(b) == 1
src = src.replace(b, b.replace('if ( texture != 0 ) then', 'if ( texture != 0 ) and not Skin_Falta(texture) then'))
Path(J_OUT).write_text(src, encoding='latin-1')
print('v32y ok: pieles sin textura', len(falta))
