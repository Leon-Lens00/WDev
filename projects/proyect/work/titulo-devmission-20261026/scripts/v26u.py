#!/usr/bin/env python3
"""v26u (28/11/2026), sobre v26t: los jefes ya no mueren al aparecer con varios jugadores.

Reproducido el 28/11 con 4 clientes en LAN (lan4-v26t.sh, huecos 0, 2, 4 y 7, todos Cairne): desde la tanda 2 cada
jefe muere en el mismo instante en que sale, sin asesino (lat/v26t-registro-j*.txt, iguales en los 4):
  jefe aparece Atracador vida=11200/11200 -> jefe muere tras 0.00 s max=-16 asesino=ninguna
  Lanzasombras 16000 -> max=-96; Bruja del mar 20800 -> max=-176.
Causa: la vida por jugadores era la mejora 'Rdjv' (rhpo +100 % por nivel, nivel = jugadores - 1), un añadido fijo sobre
la vida base del tipo. Mut_Aparece luego baja la vida (tanda 2+, Rush -30 %) con habilidades de vida negativas
(BM_VidaMax, pasos de 256), que se restan de la vida base, no del añadido de la mejora: al pasar la base (2800, 4000,
5200) el jefe muere. Las cifras cuadran: 2800 - 11 x 256 = -16, 4000 - 16 x 256 = -96, 5200 - 21 x 256 = -176, y la
vida que queda después en la unidad muerta (8001, 9601, 11201) es la base con todo lo restado más el añadido de la
mejora. Con un jugador no hay añadido y lo restado nunca llega a la base.
Cambio: DevJefe_Mejora ya no investiga 'Rdjv'; guarda el número de jugadores (Jefe_JugVida, no baja si alguien se va,
como el nivel de la mejora). Mut_Aparece hace todo como con un jugador y al final multiplica la vida de los jefes que
llevaban la mejora (RazaJ_K(id) >= 0: 'zj' y 'nj') por ese número, sumando vida. Resultado igual al buscado:
base x jugadores x mutación x tanda x mapas x 0,7. La élite que sale como jefe no llevaba la mejora y sigue igual.
Uso: v26u.py ENTRADA_V26T.j SALIDA.j   (normal, intro-original, prueba, lan, jugadores, jugadores-registro)
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


cambia('boolean JefePres_Lista= false\n', '''boolean JefePres_Lista= false
// v26u: jugadores para la vida de los jefes (antes nivel de la mejora 'Rdjv'); no baja si alguien se va.
integer Jefe_JugVida = 1
''')
cambia('''    // La vida de los jefes se multiplica por jugadores con la mejora; el nivel no baja si alguien se va.
    function DevJefe_Mejora takes integer jug returns nothing
        local integer o= WAVE_DEFAULT_OWNER_MIN
        loop
            exitwhen o > WAVE_DEFAULT_OWNER_MAX
            call SetPlayerTechResearched(Player(o), 'Rdjv', jug - 1)
            set o=o + 1
        endloop
    endfunction
''', '''    // La vida de los jefes se multiplica por jugadores; no baja si alguien se va.
    // v26u: ya no con la mejora 'Rdjv' (su añadido no cuenta al restar vida y el jefe moría al salir); Mut_Aparece
    // multiplica al final.
    function DevJefe_Mejora takes integer jug returns nothing
        set Jefe_JugVida = IMaxBJ(Jefe_JugVida, jug)
    endfunction
''')
cambia('''    if d > 0. then
        call BM_Add(u, 1, R2I(Mut_DanoBase(id) * d + 0.5))
    endif
    if arm > 0 then
        call BM_Add(u, 0, arm)
    endif
''', '''    // v26u: vida de los jefes por jugadores, al final y sumando (antes la mejora 'Rdjv' desde el principio).
    if g == 0 and RazaJ_K(id) >= 0 and Jefe_JugVida > 1 then
        call BM_VidaMax(u, R2I(GetUnitState(u, UNIT_STATE_MAX_LIFE) * (Jefe_JugVida - 1) + 0.5))
        call SetWidgetLife(u, GetUnitState(u, UNIT_STATE_MAX_LIFE))
    endif
    if d > 0. then
        call BM_Add(u, 1, R2I(Mut_DanoBase(id) * d + 0.5))
    endif
    if arm > 0 then
        call BM_Add(u, 0, arm)
    endif
''')
assert "SetPlayerTechResearched(Player(o), 'Rdjv'" not in src
var = ''
if 'call Reg("inicio v26t-prueba")' in src:
    cambia('call PreloadGenEnd("lat\\\\v26t-1.txt")', 'call PreloadGenEnd("lat\\\\v26u-1.txt")')
    cambia('call Reg("inicio v26t-prueba")', 'call Reg("inicio v26u-prueba")')
    var = '(prueba)'
elif 'call Reg("inicio v26t-lan")' in src:
    cambia('"lat\\\\v26t-lan-j"', '"lat\\\\v26u-lan-j"')
    cambia('call Reg("inicio v26t-lan")', 'call Reg("inicio v26u-lan")')
    var = '(lan)'
elif 'call Reg("inicio v26t-jugadores-registro")' in src:
    cambia('"lat\\\\v26t-registro-j"', '"lat\\\\v26u-registro-j"')
    cambia('call Reg("inicio v26t-jugadores-registro")', 'call Reg("inicio v26u-jugadores-registro")')
    var = '(jugadores-registro)'
else:
    assert 'function Reg takes string s returns nothing' not in src
if var:
    # La vida final del jefe en el registro.
    cambia('''        call BM_VidaMax(u, R2I(GetUnitState(u, UNIT_STATE_MAX_LIFE) * (Jefe_JugVida - 1) + 0.5))
        call SetWidgetLife(u, GetUnitState(u, UNIT_STATE_MAX_LIFE))
    endif
''', '''        call BM_VidaMax(u, R2I(GetUnitState(u, UNIT_STATE_MAX_LIFE) * (Jefe_JugVida - 1) + 0.5))
        call SetWidgetLife(u, GetUnitState(u, UNIT_STATE_MAX_LIFE))
    endif
    if g == 0 then
        call Reg("jefe vida final " + I2S(R2I(GetWidgetLife(u))) + "/" + I2S(R2I(GetUnitState(u, UNIT_STATE_MAX_LIFE))) + " viva=" + Reg_B(UnitAlive(u)) + " jug=" + I2S(Jefe_JugVida))
    endif
''')
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v26u: vida de jefes por jugadores sin la mejora', var)
