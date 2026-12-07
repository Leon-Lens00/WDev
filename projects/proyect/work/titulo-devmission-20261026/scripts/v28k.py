#!/usr/bin/env python3
"""v28k (30/11/2026), sobre v28j. Leon: "En ancho sobrepasará el huevo de la R que lanza? Sino para hacer más grande el
huevo también".
- Medido en los modelos: sol OrbFireX ±85 (centro a 77 de altura) ×3,5 ≈ 300 de radio; Warmth ±200 ×2,5 ≈ 500. El rayo
  del espíritu grande llega a ~520: lo sobrepasaba.
- Sol ×6 (≈ 510 de radio) a 150 de altura: su centro queda a ~610 y de ahí salen los 4 rayos (antes +370). Suelo
  (Warmth + PhoenixDown_2) ×4 (≈ 800).
Uso: v28k.py ENTRADA_V28J.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
for viejo, nuevo in [
        ('    set Fnx_U[i] = Fnx_Dumi(x, y, 100., 3.5)\r\n',
         '    // v28k: más grande que el rayo del espíritu grande (×6 a 150; antes ×3,5 a 100).\r\n'
         '    set Fnx_U[i] = Fnx_Dumi(x, y, 150., 6.)\r\n'),
        ('    set Fnx_U2[i] = Fnx_Dumi(x, y, 0., 2.5)\r\n', '    set Fnx_U2[i] = Fnx_Dumi(x, y, 0., 4.)\r\n'),
        ('    local real z = Cop_Z(x, y) + 370.\r\n', '    local real z = Cop_Z(x, y) + 610.\r\n')]:
    viejo, nuevo = (s.encode('utf-8').decode('latin-1') for s in (viejo, nuevo))
    assert src.count(viejo) == 1, viejo
    src = src.replace(viejo, nuevo)
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v28k: j listo')
