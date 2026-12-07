#!/usr/bin/env python3
"""v30b-motor (02/12/2026): variante jugable de v30b con las balas de las armas frenadas por el motor.

Leon: "brindame dos mapa jugables, con tabla, la de ahora, y con la tabla desactivada pero aplicando setunitposition a
solo los misiles con las collision activada, esto sin alterar los otros misiles de poderes".
- Sólo cambia RapidBolt, que únicamente usan las armas (Arm_Tiro es el único que llama a shootFamily); las técnicas
  no usan Bala_Libre ni Bala_Barrer.
- Tabla desactivada: Bala_Libre siempre libre (suelo y árboles ya no se comprueban, tampoco en la boca del arma).
- Las balas sin área (subfusil, rifle, francotirador, escopeta) llevan pathing y se mueven con SetUnitPosition; si el
  motor las deja a más de 2 del punto pedido, chocan contra pared en ese tramo. Las de área (misil, granada) siguen
  como en v30a: no comprueban paredes en vuelo.
- Al retirar la bala se apaga el pathing del dummy, para que el reciclador lo devuelva como estaba.
Uso: motor_v30b.py ENTRADA_V30B.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src and 'Bala_ClaseR' in src and 'Pb_Mot' not in src
src = src.replace('\r\n', '\n')


def cambia(viejo, nuevo):
    global src
    assert src.count(viejo) == 1, (src.count(viejo), viejo[:120])
    src = src.replace(viejo, nuevo)


cambia('integer Bala_ArbolesN= 0\n', '''integer Bala_ArbolesN= 0
// v30b-motor: balas de las armas frenadas por el pathing del motor (SetUnitPosition), sin tabla.
boolean array Pb_Mot
boolean array Pb_Choque
''')
B12 = ' ' * 12
cambia('            set s__Missile_allocated[this]=true\n' + B12 + '\n            return this\n',
       '            set s__Missile_allocated[this]=true\n            set Pb_Mot[this]=false\n'
       '            set Pb_Choque[this]=false\n' + B12 + '\n            return this\n')
cambia('''                        call SetUnitX(u, newX)
                        call SetUnitY(u, newY)
''', '''                        if Pb_Mot[this] then
                            call SetUnitPosition(u, newX, newY)
                            if ( GetUnitX(u) - newX ) * ( GetUnitX(u) - newX ) + ( GetUnitY(u) - newY ) * ( GetUnitY(u) - newY ) > 4. then
                                set Pb_Choque[this]=true
                            endif
                        else
                            call SetUnitX(u, newX)
                            call SetUnitY(u, newY)
                        endif
''')
cambia('''    function Bala_Libre takes real px,real py,real r,integer pot returns boolean
        local integer ix
        local integer iy
        local integer v
        local integer q
        local boolean libre
''', '''    function Bala_Libre takes real px,real py,real r,integer pot returns boolean
        local integer ix
        local integer iy
        local integer v
        local integer q
        local boolean libre
        // v30b-motor: sin tabla; las paredes las pone el motor.
        return true
''')
cambia('''            if not Bala_Libre(nx , ny , r , pot) then
                set s__GroundCollision_reason=1
''', '''            if ( Pb_Choque[m] and i == steps ) or not Bala_Libre(nx , ny , r , pot) then
                set s__GroundCollision_reason=1
''')
cambia('''        set Bala_Area[m]=Arm_Area[w] * ( 1. + Arm_BArea[i] )
''', '''        set Bala_Area[m]=Arm_Area[w] * ( 1. + Arm_BArea[i] )
        if Bala_Area[m] <= 0. then
            set Pb_Mot[m]=true
            call SetUnitPathing(s__Missile_dummy[m], true)
        endif
''')
cambia('''    function s__RapidBolt_onRemove takes integer m returns boolean
''', '''    function s__RapidBolt_onRemove takes integer m returns boolean
        if Pb_Mot[m] then
            set Pb_Mot[m]=false
            call SetUnitPathing(s__Missile_dummy[m], false)
        endif
''')
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v30b-motor listo')
