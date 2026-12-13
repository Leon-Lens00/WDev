#!/usr/bin/env python3
"""v35v (11/12/2026), sobre v35u. Leon: el daño por enemigo no se reduce porque la técnica alcance a muchos o tenga
interacciones (meteoros del Invoker, Fénix, agarres del Shinigami). Se quita el castigo por alcance de v30t (×0,6 casi
toda la pantalla, ×0,7 área grande) en Tec_Base; se conserva la estimación de daño bruto y las subidas a un blanco.
- R de Lob, Yetix, Fénix, Invoker y Shinigami: Tec_Base × 0,6 (≈ ×1,67 de daño).
- E del Shinigami y Q de Ivan: Tec_Base × 0,7 (≈ ×1,43).
Cop_Area, Shi_Golpe y los jalones ya dan el daño completo a cada unidad tocada; no cambian.
Uso: v35v.py IN.j OUT.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v35u:' in src and 'v35v' not in src and len(sys.argv) == 3


def r(a, b, n=1):
    global src
    a = a.encode('utf-8').decode('latin-1')
    b = b.encode('utf-8').decode('latin-1')
    assert src.count(a) == n, (src.count(a), a[:120])
    src = src.replace(a, b)


for x, viejo, nuevo in ((51, '18100.', '10860.'), (58, '12300.', '7380.'), (92, '16100.', '9660.'),
                        (98, '19300.', '11580.'), (163, '16600.', '9960.'), (162, '5250.', '3675.'),
                        (107, '556.', '389.')):
    r(f'    set Tec_Base[{x}] = {viejo}\n',
      f'    // v35v: sin castigo por alcance (v30t {viejo}).\n    set Tec_Base[{x}] = {nuevo}\n')
a = ' v35u: daño de técnicas por nivel de tienda, cargada y mapas superados.'
r(a, a + ' v35v: sin castigo por alcance.')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v35v: cambio de bytes', len(src.encode('latin-1')) - len(Path(sys.argv[1]).read_bytes()))
