#!/usr/bin/env python3
"""v28g (30/11/2026), sobre v28f. Leon: "como último paso habrá un espíritu base de la W que estará encima del fénix,
este base será más fuerte en explosión y más grande".
- Al activar la W nace un espíritu base (hFsp a escala 4,5, antes 2,5) a 330 de altura sobre el Fénix (Fnx_M 1 en el
  tipo 5; no ocupa puesto del círculo ni cuenta en el tope de 10). Relanzar la W no crea otro.
- Al acabar va al primer blanco barajado (Fnx_M 2 en el tipo 2) y estalla más fuerte: 5800 en 500 (la W normal 2900 en
  300), FireNova2 ×3 y ThunderClap ×2,5; su rayo del cielo quema 80 en 350 (normal 30 en 200). Sin blancos, se apaga.
Uso: v28g.py ENTRADA_V28F.j SALIDA.j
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


assert 'Fnx_WSoltar' in src and 'Fnx_WBase' not in src
cambia('\ninteger array Fnx_WT\n', '\ninteger array Fnx_WT\n// v28g: el jugador tiene ya el espíritu base de la W.\n'
       'boolean array Fnx_WBase\n')

# base fuera del círculo y del tope
cambia_en('Fnx_Tick', '        if Fnx_T[i] == 5 and Fnx_P[i] >= 0 and Fnx_P[i] < 8 then\n',
          '        if Fnx_T[i] == 5 and Fnx_M[i] == 0 and Fnx_P[i] >= 0 and Fnx_P[i] < 8 then\n', 2)

# nace con la W
cambia_en('Fnx_W', '''    call DestroyEffect(AddSpecialEffect("war3mapImported\\\\FireNova2.mdx", Cop_HX, Cop_HY))
''', '''    // v28g: espíritu base, grande, encima del Fénix.
    if not Fnx_WBase[p] then
        set i = Fnx_Nueva(5, p)
        if i >= 0 then
            set Fnx_M[i] = 1
            set Fnx_Fase[i] = 1
            set Fnx_U[i] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'hFsp', Cop_HX, Cop_HY, 0.)
            call SetUnitX(Fnx_U[i], Cop_HX)
            call SetUnitY(Fnx_U[i], Cop_HY)
            call SetUnitScale(Fnx_U[i], 4.5, 4.5, 4.5)
            call SetUnitFlyHeight(Fnx_U[i], 330., 0.)
            set Fnx_WBase[p] = true
        endif
    endif
    call DestroyEffect(AddSpecialEffect("war3mapImported\\\\FireNova2.mdx", Cop_HX, Cop_HY))
''')
cambia_en('Fnx_W', '    local integer p = Cop_Inicio()\n', '    local integer p = Cop_Inicio()\n    local integer i\n')

# paso: la base sigue al Fénix por encima
cambia_en('Fnx_PasoEsp', '''        set Fnx_Esp[p] = IMaxBJ(0, Fnx_Esp[p] - 1)
        set h = null
        return true
    endif
''', '''        if Fnx_M[i] == 1 then
            set Fnx_WBase[p] = false
        else
            set Fnx_Esp[p] = IMaxBJ(0, Fnx_Esp[p] - 1)
        endif
        set h = null
        return true
    endif
    if Fnx_M[i] == 1 then
        // v28g: la base va encima del Fénix.
        call SetUnitX(Fnx_U[i], GetUnitX(h))
        call SetUnitY(Fnx_U[i], GetUnitY(h))
        call SetUnitFacing(Fnx_U[i], Fnx_WAng[p] * bj_RADTODEG)
        set h = null
        return false
    endif
''')

# soltar: la base va al primer blanco y estalla fuerte
cambia_en('Fnx_WSoltar', '''                set u = Fnx_Bl[ModuloInteger(n, j)]
                set n = n + 1
''', '''                if Fnx_M[i] == 1 then
                    // v28g: la base, al primer blanco barajado y con estallido fuerte.
                    set u = Fnx_Bl[0]
                    set Fnx_M[i] = 2
                else
                    set u = Fnx_Bl[ModuloInteger(n, j)]
                    set n = n + 1
                    set Fnx_M[i] = 0
                endif
''')
cambia_en('Fnx_WSoltar', '''                set Fnx_T[i] = 2
                set Fnx_M[i] = 0
''', '''                set Fnx_T[i] = 2
''')
cambia_en('Fnx_WSoltar', '''    set Fnx_Esp[p] = 0
''', '''    set Fnx_Esp[p] = 0
    set Fnx_WBase[p] = false
''')

# estallido de la base
cambia_en('Fnx_PasoBola', '''        set Cop_oFre = 3.
        // v28b: como la Q (2900), antes 600.
        call Cop_Area(Fnx_P[i], null, 0., x, y, 300., 2900.)
''', '''        set Cop_oFre = 3.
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
''')
cambia_en('Fnx_PasoBola', '''        call Cop_Area(Fnx_P[i], null, 0., x, y, 200., 30.)
''', '''        if Fnx_M[i] == 2 then
            call Cop_Area(Fnx_P[i], null, 0., x, y, 350., 80.)
        else
            call Cop_Area(Fnx_P[i], null, 0., x, y, 200., 30.)
        endif
''')
assert src.index(U('function Fnx_Efe takes')) < src.index(U('function Fnx_PasoBola takes'))
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v28g: j listo')
