"""v32x (06/12/2026): arreglo del cierre al terminar de cargar v32w (y v32v).

Uso: v32x.py W3U_ENTRADA W3U_SALIDA UnitMetaData.slk J_ENTRADA J_SALIDA

- w3u: objetos_v32v/v32w guardaban 'umh1' (misil teledirigido, bool) como texto "0" (tipo 3): kind() sólo trataba
  'int' como entero. Aquí pasa a entero. Comprueba después que ningún campo bool/int quede guardado como texto.
- j: la precarga de presentaciones pedía los destructibles 'YN' de las razas 9-13, que no existen (sólo 0-8):
  JefePres_Dummy sólo para Raza <= 8.
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from w3b_titulo import parse, encode  # noqa: E402
from slk_v23c import leer_slk  # noqa: E402

W_IN, W_OUT, META, J_IN, J_OUT = sys.argv[1:6]
md = leer_slk(META)
ver, tablas = parse(Path(W_IN).read_bytes())
n = 0
nuevas = []
for filas in tablas:
    nf = []
    for base, new, mods in filas:
        nm = []
        for mid, ty, val, end in mods:
            if mid == b'umh1' and ty == 3:
                assert val in (b'0', b'1'), (new, val)
                ty, val = 0, struct.pack('<i', int(val))
                n += 1
            nm.append((mid, ty, val, end))
        nf.append((base, new, nm))
    nuevas.append(nf)
for filas in nuevas:
    for base, new, mods in filas:
        for mid, ty, val, end in mods:
            t = md.get(mid.decode('latin-1'), {}).get('type')
            # Numéricos guardados como texto (los udef reales y ucpt/ucbs de tipo real ya cargaban en v32k).
            if t in ('int', 'bool', 'real', 'unreal'):
                assert ty != 3, (new, mid, ty)
b = encode(ver, nuevas)
assert parse(b)[1] == nuevas
Path(W_OUT).write_bytes(b)

src = Path(J_IN).read_text(encoding='latin-1')
a = ("            call RemoveUnit(JefePres_Dummy('uidb', 'YN00' + Raza_Off(Raza) + i, 100., 100., 300., 270.))\n")
assert src.count(a) == 1
src = src.replace(a, "            // v32x: sólo las razas 0-8 tienen destructibles 'YN' (pedir uno inexistente cerraba el juego).\n"
                  "            if Raza <= 8 then\n    " + a + "            endif\n")
Path(J_OUT).write_text(src, encoding='latin-1')
print('v32x ok: umh1 a entero', n, '; precarga YN sólo razas 0-8')
