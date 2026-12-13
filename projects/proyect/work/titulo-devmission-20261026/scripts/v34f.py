#!/usr/bin/env python3
r"""v34f (07/12/2026), sobre v34e (vídeo de Leon 23.51.38: «la cámara o el portal no suben al ritmo»). Subían juntos,
pero la cámara iba a la altura del ojo de la selección (117 + 766·g) y el centro del portal está ~188 más arriba
(210 × 1,45 + vuelo): el portal subía cortado por arriba y en la fase 2 «bajaba» al centro (la cámara +234). Ahora en
la fase 1 la cámara va de 117 al centro del portal al final del vuelo (766 + 305 = 1071) y en la fase 2 sólo
+46 hasta 1117 (el centro del portal en el menú: 760 + 210 × 1,7 ≈ 1117): el portal queda centrado todo el viaje.
Uso: v34f.py ENTRADA_V34E.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v34e:' in src and 'v34f:' not in src
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


cambia('''        set z = 117. + 766. * g
        call SetUnitFlyHeight(Sel_Portal, 766. * g, RAbsBJ(z - Sel_CamZ) / 0.03)
''', '''        // v34f: la cámara acaba en el centro del portal (vuelo 766 + 305), no a la altura del ojo + 766.
        set z = 117. + 954. * g
        call SetUnitFlyHeight(Sel_Portal, 766. * g, 766. * RAbsBJ(g - Men_G) / 0.03)
        set Men_G = g
''')
cambia('''        set z = 883. + 234. * g
''', '''        // v34f: de 1071 a 1117 (antes 883 + 234).
        set z = 1071. + 46. * g
''')
cambia('''function Men_Subir takes nothing returns nothing
    set Men_Fase = 1
''', '''function Men_Subir takes nothing returns nothing
    set Men_Fase = 1
    set Men_G = 0.
''')
cambia('''    unit Men_Esfera = null
''', '''    unit Men_Esfera = null
    // v34f: el avance del vuelo en el tick anterior.
    real Men_G = 0.
''')

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v34f: cámara centrada en el portal durante el vuelo')
