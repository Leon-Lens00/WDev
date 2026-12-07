"""v33b (06/12/2026): fuera las 140 unidades de presentación 'yp' del w3u (sus PresRaza*.mdx se quitaron en v32n; desde
v33b la presentación usa el modelo de la unidad del jefe como efecto). Uso: objetos_v33b.py W3U_ENTRADA W3U_SALIDA"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import parse, encode

b = Path(sys.argv[1]).read_bytes()
v, t = parse(b)
assert encode(v, t) == b
antes = len(t[1])
t[1] = [r for r in t[1] if r[1][:2] != b'yp']
assert antes - len(t[1]) == 140, antes - len(t[1])
assert not [r for r in t[0] if r[0][:2] == b'yp']
o = encode(v, t)
assert encode(*parse(o)) == o
Path(sys.argv[2]).write_bytes(o)
print('w3u: -140 unidades yp (%d -> %d propias)' % (antes, len(t[1])))
