#!/usr/bin/env python3
"""v29l (01/12/2026): rayo SHCH (cadenas del Shinigami) en Splats\\LightningData.slk del mapa, con la textura del juego
UI\\Glues\\SinglePlayer\\UndeadCampaign3D\\Chains.blp (tira de eslabones 128×32), sin ruido, 40 de ancho.
Uso: relampago_v29l.py ENTRADA.slk SALIDA.slk
"""
import sys
from pathlib import Path

b = Path(sys.argv[1]).read_bytes()
assert b'"SHCH"' not in b and b.count(b'B;Y29;X14;D0\r\n') == 1 and b.endswith(b'\r\nE\r\n')
fila = ['C;X1;Y30;K"SHCH"', 'C;X2;K"ShinigamiChains"', 'C;X3;K"UI\\Glues\\SinglePlayer\\UndeadCampaign3D"',
        'C;X4;K"Chains.blp"', 'C;X5;K60', 'C;X6;K40'] + ['C;X%d;K255' % x for x in range(7, 11)] + \
       ['C;X11;K0', 'C;X12;K1', 'C;X13;K2', 'C;X14;K1']
b = b.replace(b'B;Y29;X14;D0\r\n', b'B;Y30;X14;D0\r\n')
b = b[:-len(b'E\r\n')] + ''.join(l + '\r\n' for l in fila).encode('latin-1') + b'E\r\n'
Path(sys.argv[2]).write_bytes(b)
print('slk: SHCH en Y30')
