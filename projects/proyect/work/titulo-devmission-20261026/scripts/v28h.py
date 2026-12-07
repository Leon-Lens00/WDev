#!/usr/bin/env python3
"""v28h (30/11/2026), sobre v28g. Leon: "Ponle área de 1000 al grande como ajustando los efectos a ese área también,
de los peques será a 750 de area. Esa misma area aplica a la R también que también tendrá la posibilidad de lanzar un
espíritu grande".
- Espíritu grande (Fnx_M 2): 5800 en 1000 (antes 500); FireNova2 ×4 en el centro, 6 FireNova2 ×2,5 a 550 y ThunderClap
  ×4 (como el estallido del huevo, que cubre ~1100 con ×4 y anillos ×2). Rayo del cielo 80 en 500.
- Espíritus pequeños (Fnx_M 0: los de la W, los del final de la E y los del huevo): 2900 en 750 (antes 300); FireNova2
  ×3 en el centro y 3 ×2 a 400. Rayo del cielo 30 en 375 (antes 200).
- Huevo de la R: cada espíritu de W que lanza tiene un 25 % de salir grande.
Uso: v28h.py ENTRADA_V28G.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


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


assert 'Fnx_WBase' in src and 'v28h' not in src

cambia_en('Fnx_PasoBola', '''        call DestroyEffect(AddSpecialEffect("war3mapImported\\\\FireNova2.mdx", x, y))
        // v27y: cada uno de los 4 espíritus (antes una sola bola de 1400 en 400).
        set Cop_oFre = 3.
        if Fnx_M[i] == 2 then
            // v28g: espíritu base de la W: más grande y más fuerte.
            call Fnx_Efe("war3mapImported\\\\FireNova2.mdx", x, y, 0., 3., 20)
            call Fnx_Efe("Abilities\\\\Spells\\\\Human\\\\Thunderclap\\\\ThunderClapCaster.mdl", x, y, 0., 2.5, 20)
            call Son_3D("Abilities\\\\Spells\\\\Human\\\\ThunderClap\\\\ThunderClapCaster.wav", x, y, 120, "SpellsEAX", Player(Fnx_P[i]))
            call Cop_Area(Fnx_P[i], null, 0., x, y, 500., 5800.)
        else
            // v28b: como la Q (2900), antes 600.
            call Cop_Area(Fnx_P[i], null, 0., x, y, 300., 2900.)
        endif
''', '''        // v27y: cada uno de los 4 espíritus (antes una sola bola de 1400 en 400).
        set Cop_oFre = 3.
        if Fnx_M[i] == 2 then
            // v28g: espíritu grande; v28h: 1000 de área, efectos a esa medida.
            call Fnx_Efe("war3mapImported\\\\FireNova2.mdx", x, y, 0., 4., 20)
            call Fnx_Efe("Abilities\\\\Spells\\\\Human\\\\Thunderclap\\\\ThunderClapCaster.mdl", x, y, 0., 4., 20)
            set j = 0
            loop
                exitwhen j >= 6
                call Fnx_Efe("war3mapImported\\\\FireNova2.mdx", x + 550. * Cos(I2R(j) * bj_PI / 3.), y + 550. * Sin(I2R(j) * bj_PI / 3.), 0., 2.5, 15)
                set j = j + 1
            endloop
            call Son_3D("Abilities\\\\Spells\\\\Human\\\\ThunderClap\\\\ThunderClapCaster.wav", x, y, 120, "SpellsEAX", Player(Fnx_P[i]))
            call Cop_Area(Fnx_P[i], null, 0., x, y, 1000., 5800.)
        else
            // v28b: como la Q (2900); v28h: 750 de área (antes 300), efectos a esa medida.
            call Fnx_Efe("war3mapImported\\\\FireNova2.mdx", x, y, 0., 3., 15)
            set j = 0
            loop
                exitwhen j >= 3
                call Fnx_Efe("war3mapImported\\\\FireNova2.mdx", x + 400. * Cos(I2R(j) * 2. * bj_PI / 3.), y + 400. * Sin(I2R(j) * 2. * bj_PI / 3.), 0., 2., 15)
                set j = j + 1
            endloop
            call Cop_Area(Fnx_P[i], null, 0., x, y, 750., 2900.)
        endif
''')
cambia_en('Fnx_PasoBola', '''        if Fnx_M[i] == 2 then
            call Cop_Area(Fnx_P[i], null, 0., x, y, 350., 80.)
        else
            call Cop_Area(Fnx_P[i], null, 0., x, y, 200., 30.)
        endif
''', '''        // v28h: rayo del cielo a la mitad del área del estallido.
        if Fnx_M[i] == 2 then
            call Cop_Area(Fnx_P[i], null, 0., x, y, 500., 80.)
        else
            call Cop_Area(Fnx_P[i], null, 0., x, y, 375., 30.)
        endif
''')
f = funcion('Fnx_PasoBola')
assert 'local integer j' not in f
cambia_en('Fnx_PasoBola', '    local real z\n', '    local real z\n    local integer j\n')

# huevo: 25 % grande
cambia_en('Fnx_PasoHuevo', '''                call Fnx_Bola(p, 0, x, y, GetUnitX(b), GetUnitY(b))
''', '''                // v28h: 25 % de espíritu grande.
                if GetRandomInt(1, 4) == 1 then
                    set j = Fnx_Cnt
                    call Fnx_Bola(p, 2, x, y, GetUnitX(b), GetUnitY(b))
                    if Fnx_Cnt > j then
                        call SetUnitScale(Fnx_U[j], 4.5, 4.5, 4.5)
                    endif
                else
                    call Fnx_Bola(p, 0, x, y, GetUnitX(b), GetUnitY(b))
                endif
''')
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v28h: j listo')
