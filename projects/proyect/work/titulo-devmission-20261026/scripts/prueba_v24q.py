#!/usr/bin/env python3
"""Sólo prueba, v24q-prueba (26/11/2026): sobre el j de v24q.py aplicado a v24p-prueba.

Registro en CustomMapData/lat/v24q-1.txt (antes v24n-1.txt). Añade: oleada total (Ola_N), mutaciones de cada
Mutación Evo con su nivel, subida al pasar de mapa (tiers del jugador 0 y mutaciones subidas), jefe que espera a su
bolsa y dónde sale, cajas de élite (cartucho y cargador del arma en mano) y vida máxima de élites y jefes al salir.
Uso: prueba_v24q.py ENTRADA.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


def tras(ancla, linea):
    cambia(ancla, ancla + linea)


cambia('call PreloadGenEnd("lat\\\\v24n-1.txt")', 'call PreloadGenEnd("lat\\\\v24q-1.txt")')
cambia('call Reg("inicio v24n-prueba")', 'call Reg("inicio v24q-prueba")')
tras('''    call Reg("oleada numero=" + I2S(Ronda_Numero)''', ''' + " ola=" + I2S(Ola_N)''')
tras('''            set Jefe_Espera = true
''', '''            call Reg("jefe espera bolsa en=" + I2S(R2I(GetUnitX(u))) + "," + I2S(R2I(GetUnitY(u))))
''')
tras('''            set Jefe_Y = GetUnitY(Jefe_Bolsa)
''', '''            call Reg("jefe suelto cogida=" + Reg_B(cogida) + " en=" + I2S(R2I(Jefe_X)) + "," + I2S(R2I(Jefe_Y)))
''')
tras('''    if Jefe_Mover then
        set Jefe_Mover = false
''', '''        call Reg("jefe movido a la bolsa " + I2S(R2I(Jefe_X)) + "," + I2S(R2I(Jefe_Y)))
''')
cambia('''        call Son_Ui(p, Son_CajaSnd, 127)
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\\\Spells\\\\Items\\\\AIma\\\\AImaTarget.mdl", h, "origin"))''',
       '''        call Son_Ui(p, Son_CajaSnd, 127)
        call Reg("caja elite p=" + I2S(p) + " cat=" + I2S(Arm_Cat[p]) + " clip=" + I2S(Arm_Clip[p * 7 + Arm_Cat[p]]) + " mag=" + I2S(Arm_MagJ(p, Arm_W(p))) + " rva=" + I2S(Arm_Rva[p * 7 + Arm_Cat[p]]))
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\\\Spells\\\\Items\\\\AIma\\\\AImaTarget.mdl", h, "origin"))''')
cambia('''        if Mut_Es(x) and Mut_Nivel[x] == 1 then
            call Mut_Subir(x)
        endif
        set x = x + 1
    endloop
endfunction''', '''        if Mut_Es(x) and Mut_Nivel[x] == 1 then
            call Mut_Subir(x)
            set c = c + 1
        endif
        set x = x + 1
    endloop
    call Reg("etapa subir hechas=" + I2S(Etapa_Hechas) + " mutaciones=" + I2S(c) + " tiers0=" + I2S(Arm_Tier[0]) + I2S(Arm_Tier[1]) + I2S(Arm_Tier[2]) + I2S(Arm_Tier[3]) + I2S(Arm_Tier[4]) + I2S(Arm_Tier[5]) + I2S(Arm_Tier[6]))
endfunction''')
cambia('''    loop
        exitwhen x > 150
        if Mut_Es(x) and Mut_Nivel[x] == 1 then''', '''    set c = 0
    loop
        exitwhen x > 150
        if Mut_Es(x) and Mut_Nivel[x] == 1 then''')
cambia('''            call Mut_Activar(x)
            set c = c + 1
        endloop
''', '''            call Mut_Activar(x)
            call Reg("mutacion grupo=" + I2S(k) + " x=" + I2S(x) + " nivel=" + I2S(Mut_Nivel[x]))
            set c = c + 1
        endloop
''')
tras('''        call BM_VidaMax(u, R2I(GetUnitState(u, UNIT_STATE_MAX_LIFE) * fac * Etapa_Hechas + 0.5))
        call SetWidgetLife(u, GetUnitState(u, UNIT_STATE_MAX_LIFE))
''', '''        if g < 2 then
            call Reg("vida g=" + I2S(g) + " id=" + I2S(id) + " max=" + I2S(R2I(GetUnitState(u, UNIT_STATE_MAX_LIFE))) + " hechas=" + I2S(Etapa_Hechas))
        endif
''')

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v24q-prueba: registro lat\\v24q-1.txt')
