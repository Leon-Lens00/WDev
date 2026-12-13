#!/usr/bin/env python3
"""v35w (11/12/2026), sobre v35v. Leon: fuera del menú Swamped Temple (0), Gold Port (2), Base Militar (4) y Campo de
Yetix (5): quedan 8 mapas a elegir y la Torre al final (9 en total).
Celdas 0, 2, 10 y 11 en Men_Off: no aparecen ni reaccionan al ratón; sus escenarios cuentan como jugados desde el inicio
(Men_Hechos parte de 4), así la Torre se abre tras los 8 restantes sin tocar los umbrales de 12. Textos: «Mapas N/8» y
«Completa los 8 mapas».
Uso: v35w.py IN.j OUT.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v35v:' in src and 'v35w' not in src and 'Men_Off' not in src and len(sys.argv) == 3


def r(a, b, n=1):
    global src
    a = a.encode('utf-8').decode('latin-1')
    b = b.encode('utf-8').decode('latin-1')
    assert src.count(a) == n, (src.count(a), a[:120])
    src = src.replace(a, b)


r('    integer Men_Hechos = 0\n', '    integer Men_Hechos = 0\n    boolean array Men_Off\n')
# Datos: desactivar celdas y contar sus escenarios como hechos (una sola vez: Men_Datos sale si Men_HT existe).
r('''    set Men_PielG[11] = 'XM15'
''', '''    set Men_PielG[11] = 'XM15'
    // v35w: Swamped Temple, Gold Port, Base Militar y Campo de Yetix fuera del menú (8 mapas y la Torre).
    set Men_Off[0] = true
    set Men_Off[2] = true
    set Men_Off[10] = true
    set Men_Off[11] = true
    set Men_Jugado[0] = true
    set Men_Jugado[2] = true
    set Men_Jugado[4] = true
    set Men_Jugado[5] = true
    set Men_Hechos = Men_Hechos + 4
''')
# Aparición: las celdas apagadas no se muestran.
r('''        call Title_Show(Men_Blanco[i], true)
        set Men_ApT[i] = n + 4
        call StartSound(Men_ApS[Men_ApI])
        set Men_ApI = ModuloInteger(Men_ApI + 1, 4)
''', '''        if not Men_Off[i] then
            call Title_Show(Men_Blanco[i], true)
            set Men_ApT[i] = n + 4
            call StartSound(Men_ApS[Men_ApI])
            set Men_ApI = ModuloInteger(Men_ApI + 1, 4)
        endif
''')
# Ratón: sin resalte ni nombre en las apagadas.
r('''    local integer p = Men_EncP
    if not Men_On or Tnd_Ab[p] or Men_HovP[p] == null then
        return
    endif
''', '''    local integer p = Men_EncP
    if not Men_On or Tnd_Ab[p] or Men_HovP[p] == null then
        return
    endif
    if c >= 0 and c < 12 and Men_Off[c] then
        return
    endif
''')
r('''"|cffd9edffMapas " + I2S(Men_Hechos) + "/12|r", 0.022, 1650., 70., 9 + StringLength(I2S(Men_Hechos)))''',
  '''"|cffd9edffMapas " + I2S(Men_Hechos - 4) + "/8|r", 0.022, 1650., 70., 8 + StringLength(I2S(Men_Hechos - 4)))''')
r('"|cff8a8a8aCompleta los 12 mapas|r", 0.016, 961., 462., 21)', '"|cff8a8a8aCompleta los 8 mapas|r", 0.016, 961., 462., 20)')
a = ' v35v: sin castigo por alcance.'
r(a, a + ' v35w: 8 mapas en el menú y la Torre.')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v35w: cambio de bytes', len(src.encode('latin-1')) - len(Path(sys.argv[1]).read_bytes()))
