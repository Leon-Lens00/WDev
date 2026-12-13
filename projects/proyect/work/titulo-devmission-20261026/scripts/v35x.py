#!/usr/bin/env python3
"""v35x (11/12/2026), sobre v35w. Leon, con 9 escenarios (8 y la Torre):
- Menú: las 8 celdas en un anillo simétrico con las filas de placas que ya hay (arriba, abajo, izquierda, derecha y
  4 diagonales); apagadas las 4 intermedias (1, 5, 7, 11), con los escenarios quitados.
- Tienda: mapas superados que pide cada nivel × 2/3 (pensados para 12, ahora 8) y oro × 1,5 (baja 3, wave 225,
  Misión Secreta 1200, mapa 1500): el mismo oro en toda la partida que con 12 mapas.
- Torre: Hielo y Laberinto con muros y decorado (torre_v35x.py -> torre_v35x.j); Pueblo, Bosque y Santuario igual.
- Portales: el doble de tiempo (llamadas de los jefes cada 30 s; portales de la Torre 1 enemigo cada 2 s) y respetan
  el tope de unidades de la wave (DevWave_Limite) además del de seguridad (140).
Uso: v35x.py IN.j OUT.j   (lee scripts/torre_v35x.j)
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v35w:' in src and 'v35x' not in src and len(sys.argv) == 3
deco = (Path(__file__).parent / 'torre_v35x.j').read_bytes().decode('latin-1')


def r(a, b, n=1):
    global src
    a = a.encode('utf-8').decode('latin-1')
    b = b.encode('utf-8').decode('latin-1')
    assert src.count(a) == n, (src.count(a), a[:120])
    src = src.replace(a, b)


# ---- menú: anillo de 8
celdas = {0: (1, '01'), 2: (3, '03'), 3: (9, '09'), 4: (6, '06'), 6: (7, '07'), 8: (10, '0A'), 9: (11, '0B'),
          10: (12, '0C'), 1: (0, '00'), 5: (2, '02'), 7: (4, '04'), 11: (5, '05')}
nuevo = '''    // v35w: Swamped Temple, Gold Port, Base Militar y Campo de Yetix fuera del menú (8 mapas y la Torre).
    // v35x: las 8 en anillo simétrico (filas 0, 2, 3, 4 y 6); apagadas las celdas intermedias 1, 5, 7 y 11.
    set Men_Off[1] = true
    set Men_Off[5] = true
    set Men_Off[7] = true
    set Men_Off[11] = true
'''
for c in sorted(celdas):
    e, s = celdas[c]
    nuevo += "    set Men_Esc[%d] = %d\n    set Men_Piel[%d] = 'XM%s'\n    set Men_PielG[%d] = 'XM1%s'\n" % (c, e, c, s, c, s[1])
r('''    // v35w: Swamped Temple, Gold Port, Base Militar y Campo de Yetix fuera del menú (8 mapas y la Torre).
    set Men_Off[0] = true
    set Men_Off[2] = true
    set Men_Off[10] = true
    set Men_Off[11] = true
''', nuevo)

# ---- tienda: requisitos × 2/3
REQ = {0: (0, 0, 1, 3, 5), 1: (0, 0, 1, 3, 5), 2: (0, 0, 1, 3, 5), 3: (0, 2, 4, 6, 0), 4: (0, 1, 3, 0, 0),
       5: (0, 1, 3, 5, 0), 6: (0, 1, 2, 3, 5), 7: (0, 1, 3, 4, 5), 9: (0, 1, 3, 4, 5), 10: (0, 1, 3, 4, 0),
       11: (0, 1, 2, 3, 5), 12: (0, 1, 3, 4, 5), 14: (0, 2, 4, 0, 0), 15: (0, 2, 4, 0, 0), 18: (0, 1, 2, 3, 5),
       20: (0, 3, 0, 0, 0)}
m = re.search(r'(    call Tnd_R\(0, .*?\n)((?:    call Tnd_R\(.*\n)+)', src)
viejo = m.group(0)
assert viejo.count('call Tnd_R(') == len(REQ), viejo
r(viejo, '    // v35x: mapas superados que pide cada nivel × 2/3 (8 mapas antes de la Torre; antes para 12).\n' +
  ''.join('    call Tnd_R(%d, %s)\n' % (k, ', '.join(map(str, v))) for k, v in REQ.items()))

# ---- oro × 1,5
r('''            call Tnd_Oro(p, 2)
            set Tnd_GB[p] = Tnd_GB[p] + 2''', '''            // v35x: 3 (× 1,5 con 8 mapas).
            call Tnd_Oro(p, 3)
            set Tnd_GB[p] = Tnd_GB[p] + 3''')
r('set v = Tnd_OroB(p, 150)', 'set v = Tnd_OroB(p, 225)')
r('set v = Tnd_OroB(p, 800)', 'set v = Tnd_OroB(p, 1200)')
r('local integer v = Tnd_OroB(p, 1000)', 'local integer v = Tnd_OroB(p, 1500)')

# ---- Torre: decorado de los 5 tramos (5, 6 y 9 idénticos)
m = re.search(r'// v33n: decorado de la Torre \(torre_v33n\.py.*?\nfunction Tor_Deco takes integer t returns nothing\n.*?\nendfunction\n', src, re.S)
assert m and src.count('function Tor_Deco takes') == 1
src = src.replace(m.group(0), deco)

# ---- portales: el doble de tiempo y tope de la wave
for b in ('A', 'B', 'C'):
    r('        call TimerStart(DevJefe%s_Portal, 15., false, function Por_Lanzar%s)' % ('' if b == 'A' else b, b),
      '        call TimerStart(DevJefe%s_Portal, 30., false, function Por_Lanzar%s)' % ('' if b == 'A' else b, b))
r('''                set Por_Sig[i] = t + 15.''', '''                set Por_Sig[i] = t + 30.''')
r('    call TimerStart(Ptl_Reloj, 1., true, function Ptl_Tic)', '    call TimerStart(Ptl_Reloj, 2., true, function Ptl_Tic)')
r('''        set o = DevWave_Dueno(Ronda_Wave)
        exitwhen o < 0
        set k = Por_Tipo[i * 5 + GetRandomInt(0, 4)]''', '''        // v35x: también el tope de unidades de la wave.
        exitwhen DevWave_Limite > 0 and s__Wave_activeOnMap[Ronda_Wave] >= DevWave_Limite
        set o = DevWave_Dueno(Ronda_Wave)
        exitwhen o < 0
        set k = Por_Tipo[i * 5 + GetRandomInt(0, 4)]''')
r('''    if s__Wave_activeOnMap[w] >= 140 then
        return
    endif
    set o = DevWave_Dueno(w)''', '''    if s__Wave_activeOnMap[w] >= 140 or ( DevWave_Limite > 0 and s__Wave_activeOnMap[w] >= DevWave_Limite ) then
        return
    endif
    set o = DevWave_Dueno(w)''')
a = ' v35w: 8 mapas en el menú y la Torre.'
r(a, a + ' v35x: anillo de 8, tienda para 8 mapas, muros en Hielo y Laberinto, portales a la mitad y con tope.')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v35x: cambio de bytes', len(src.encode('latin-1')) - len(Path(sys.argv[1]).read_bytes()))
