#!/usr/bin/env python3
"""v28r (30/11/2026), sobre v28q. Leon: "a la pasiva de kael aumentemos al doble la escala y area, al fenix su pasiva de
renace reducir a 30 de cd".

- Raising Heart ×2: Starlight círculo ×6,8, esfera hasta ×20, resplandor ×12, rayo ×14, daño en 800 a lo largo de 6000;
  Excellion círculo ×5, rayo ×10, daño en 600 a lo largo de 4000. Alturas y distancias delante de la copia también ×2.
- Renacer: recarga interna 30 s (antes 60).
Uso: v28r.py ENTRADA_V28Q.j SALIDA.j
"""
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


def funcion(nombre):
    m = re.search(r'^( *)function ' + re.escape(nombre) + r' takes[^\n]*\n', src, re.M)
    assert m, nombre
    fin = src.index('\n' + m.group(1) + 'endfunction\n', m.end()) + len(m.group(1)) + len('endfunction\n') + 1
    return src[m.start():fin]


def cambia_en(nombre, viejo, nuevo, veces=1):
    global src
    f = funcion(nombre)
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(f) == 1 and f.count(viejo) == veces, (nombre, f.count(viejo), viejo[:120])
    src = src.replace(f, f.replace(viejo, nuevo))


def antes_funcion(nombre, texto):
    global src
    f = funcion(nombre)
    assert src.count(f) == 1
    src = src.replace(f, U(texto) + '\n' + f)




assert 'Fnr_U' in src and 'v28r' not in src

# Raising Heart al doble (sobre las medidas de v28q).
cambia_en('Ivh_Tick', '''                call Ivh_Rayo(i, x + 30. * Cos(a), y + 30. * Sin(a), 180., 5., 0.6, 2000., 300., 350.)''',
          '''                // v28r: el doble de escala y área.
                call Ivh_Rayo(i, x + 60. * Cos(a), y + 60. * Sin(a), 360., 10., 0.6, 4000., 600., 350.)''')
cambia_en('Ivh_Tick', '''                set s = 1. + 9. * I2R(k) / 60.''', '''                set s = 2. + 18. * I2R(k) / 60.''')
cambia_en('Ivh_Tick', '''                    call Fnx_Efe("Abilities\\\\Spells\\\\Items\\\\VampiricPotion\\\\VampPotionCaster.mdl", x, y, 0., 6., 20)''',
          '''                    call Fnx_Efe("Abilities\\\\Spells\\\\Items\\\\VampiricPotion\\\\VampPotionCaster.mdl", x, y, 0., 12., 20)''')
cambia_en('Ivh_Tick', '''                call Fnx_Efe("Abilities\\\\Spells\\\\Human\\\\Thunderclap\\\\ThunderClapCaster.mdl", x + 150. * Cos(a), y + 150. * Sin(a), 0., 2.5, 20)''',
          '''                call Fnx_Efe("Abilities\\\\Spells\\\\Human\\\\Thunderclap\\\\ThunderClapCaster.mdl", x + 300. * Cos(a), y + 300. * Sin(a), 0., 5., 20)''')
cambia_en('Ivh_Tick', '''                call Ivh_Rayo(i, x + 100. * Cos(a), y + 100. * Sin(a), 250., 7., 0.2, 3000., 400., 1000.)''',
          '''                // v28r: el doble de escala y área.
                call Ivh_Rayo(i, x + 200. * Cos(a), y + 200. * Sin(a), 500., 14., 0.2, 6000., 800., 1000.)''')
cambia_en('Ivh_Nuevo', '''        set Ivh_U1[i] = Ivh_Dumi(x, y, 5., 3.4, a)
        set Ivh_U2[i] = Ivh_Dumi(x + 100. * Cos(a), y + 100. * Sin(a), 250., 3.4, a)
        set Ivh_U3[i] = Ivh_Dumi(x + 110. * Cos(a), y + 110. * Sin(a), 250., 1., a)
''', '''        // v28r: todo al doble.
        set Ivh_U1[i] = Ivh_Dumi(x, y, 5., 6.8, a)
        set Ivh_U2[i] = Ivh_Dumi(x + 200. * Cos(a), y + 200. * Sin(a), 500., 6.8, a)
        set Ivh_U3[i] = Ivh_Dumi(x + 220. * Cos(a), y + 220. * Sin(a), 500., 2., a)
''')
cambia_en('Ivh_Nuevo', '''        set Ivh_U1[i] = Ivh_Dumi(x, y, 5., 2.5, a)
        set Ivh_U2[i] = Ivh_Dumi(x + 30. * Cos(a), y + 30. * Sin(a), 180., 2.5, a)
''', '''        // v28r: todo al doble.
        set Ivh_U1[i] = Ivh_Dumi(x, y, 5., 5., a)
        set Ivh_U2[i] = Ivh_Dumi(x + 60. * Cos(a), y + 60. * Sin(a), 360., 5., a)
''')

# Renacer cada 30 s.
cambia_en('Gua_Tick', '''                set Fnr_Cd[p] = TimerGetElapsed(s__RapidPair_clock) + 60.
''', '''                // v28r: recarga 30 s (antes 60).
                set Fnr_Cd[p] = TimerGetElapsed(s__RapidPair_clock) + 30.
''')
cambia('set Cua_Des[94] = "Pasiva: con poca vida, huevo de|n5 s invulnerable (cada 60 s)."',
       'set Cua_Des[94] = "Pasiva: con poca vida, huevo de|n5 s invulnerable (cada 30 s)."')
cambia('    set Hab_L[759] = "|cff808080Cada 60 s; si cae, se recarga.|r"\n',
       '    set Hab_L[759] = "|cff808080Cada 30 s; si cae, se recarga.|r"\n', 2)

Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v28r: j listo')
