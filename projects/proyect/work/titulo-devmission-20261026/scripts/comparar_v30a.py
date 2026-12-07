#!/usr/bin/env python3
"""v30a-balas-comparar (02/12/2026): prueba final de las balas frenadas por el motor, sobre la salida de
`balas_v30a.py motor`.

Leon: "genera tu ultima prueba para decidir si esto conviene o no".
- La bala sigue frenada por SetUnitPosition (como motor). A la vez, en cada tramo, se pregunta a la tabla de v30a
  (Bala_Libre con rejilla) si allí la habría parado; esa respuesta no cambia nada, sólo se anota.
- Al terminar cada bala recta se clasifica:
  - libre: ninguna de las dos la para (dio a una unidad o llegó al alcance);
  - ambas: las dos la paran en el mismo sitio (a menos de 64);
  - lejos: las dos la paran, pero el motor más adelante (atravesó lo primero);
  - falsa_u / falsa_o: sólo el motor la para; con una unidad a menos de 150 del punto, o sin ella;
  - atraviesa: la tabla la habría parado y el motor no; atr_golpe si después dio a una unidad.
- Los tiradores apuntan la mitad de las veces a un enemigo a menos de 1000 (si hay), para que haya choques con
  unidades.
Uso: comparar_v30a.py ENTRADA_MOTOR.j SALIDA.j [sinpathing]
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src and 'call Reg("inicio v30a-balas-motor")' in src and 'Pb_Saltar' not in src
src = src.replace('\r\n', '\n')


def cambia(viejo, nuevo):
    global src
    assert src.count(viejo) == 1, (src.count(viejo), viejo[:120])
    src = src.replace(viejo, nuevo)


cambia('boolean Bala_Tabla= false\n', 'boolean Bala_Tabla= true\n')
cambia('integer Pb_Desv= 0\n', '''integer Pb_Desv= 0
// v30a-balas-comparar: lo que habría hecho la tabla con cada bala.
boolean Pb_Saltar= true
boolean array Pb_Vieja
boolean array Pb_Pared
boolean array Pb_Golpe
boolean array Pb_FU
boolean array Pb_Lj
real array Pb_VX
real array Pb_VY
integer Pb_Bal= 0
integer Pb_Libres= 0
integer Pb_Ambas= 0
integer Pb_Lejos= 0
integer Pb_FalsaU= 0
integer Pb_FalsaO= 0
integer Pb_Atr= 0
integer Pb_AtrGolpe= 0
integer Pb_Golpes= 0
''')
cambia('''        if Pb_Motor then
            return true
        endif
''', '''        if Pb_Motor and Pb_Saltar then
            return true
        endif
''')
cambia('''            set Pb_Mot[this]=false
            set Pb_Choque[this]=false
''', '''            set Pb_Mot[this]=false
            set Pb_Choque[this]=false
            set Pb_Vieja[this]=false
            set Pb_Pared[this]=false
            set Pb_Golpe[this]=false
            set Pb_FU[this]=false
            set Pb_Lj[this]=false
''')
cambia('''            if ( Pb_Choque[m] and i == steps ) or not Bala_Libre(nx , ny , r , pot) then
''', '''            if Pb_Mot[m] and not Pb_Vieja[m] then
                set Pb_Saltar=false
                if not Bala_Libre(nx , ny , r , pot) then
                    set Pb_Vieja[m]=true
                    set Pb_VX[m]=nx
                    set Pb_VY[m]=ny
                endif
                set Pb_Saltar=true
            endif
            if ( Pb_Choque[m] and i == steps ) or not Bala_Libre(nx , ny , r , pot) then
''')
cambia('''            set s__RapidBolt_hits=s__RapidBolt_hits + 1
''', '''            set s__RapidBolt_hits=s__RapidBolt_hits + 1
            set Pb_Golpe[m]=true
''')
cambia('''        if result == 1 then
            set s__RapidBolt_walls=s__RapidBolt_walls + 1
''', '''        if result == 1 and Pb_Mot[m] and not Pb_Pared[m] then
            set Pb_Pared[m]=true
            if Pb_Vieja[m] then
                set Pb_Lj[m]=( Pb_VX[m] - s__Missile_x[m] ) * ( Pb_VX[m] - s__Missile_x[m] ) + ( Pb_VY[m] - s__Missile_y[m] ) * ( Pb_VY[m] - s__Missile_y[m] ) > 64. * 64.
            else
                call GroupEnumUnitsInRange(Arm_Enum, s__Missile_x[m], s__Missile_y[m], 150., null)
                loop
                    set target=FirstOfGroup(Arm_Enum)
                    exitwhen target == null
                    call GroupRemoveUnit(Arm_Enum, target)
                    if GetUnitTypeId(target) != 0 and GetWidgetLife(target) > 0.405 then
                        set Pb_FU[m]=true
                    endif
                endloop
            endif
        endif
        if result == 1 then
            set s__RapidBolt_walls=s__RapidBolt_walls + 1
''')
cambia('''    function s__RapidBolt_onRemove takes integer m returns boolean
''', '''    function s__RapidBolt_onRemove takes integer m returns boolean
        if Pb_Mot[m] then
            set Pb_Bal=Pb_Bal + 1
            if Pb_Golpe[m] then
                set Pb_Golpes=Pb_Golpes + 1
            endif
            if Pb_Vieja[m] and Pb_Pared[m] then
                if Pb_Lj[m] then
                    set Pb_Lejos=Pb_Lejos + 1
                else
                    set Pb_Ambas=Pb_Ambas + 1
                endif
            elseif Pb_Vieja[m] then
                set Pb_Atr=Pb_Atr + 1
                if Pb_Golpe[m] then
                    set Pb_AtrGolpe=Pb_AtrGolpe + 1
                endif
            elseif Pb_Pared[m] then
                if Pb_FU[m] then
                    set Pb_FalsaU=Pb_FalsaU + 1
                else
                    set Pb_FalsaO=Pb_FalsaO + 1
                endif
            else
                set Pb_Libres=Pb_Libres + 1
            endif
            set Pb_Mot[m]=false
        endif
''')
cambia('''" desplazados " + I2S(Pb_Desv))
    set Pb_Pos = 0
''', '''" desplazados " + I2S(Pb_Desv) + " balas " + I2S(Pb_Bal) + " golpes " + I2S(Pb_Golpes) + " libre_ambas " + I2S(Pb_Libres) + " ambas " + I2S(Pb_Ambas) + " lejos " + I2S(Pb_Lejos) + " falsa_u " + I2S(Pb_FalsaU) + " falsa_o " + I2S(Pb_FalsaO) + " atraviesa " + I2S(Pb_Atr) + " atr_golpe " + I2S(Pb_AtrGolpe))
    set Pb_Bal = 0
    set Pb_Golpes = 0
    set Pb_Libres = 0
    set Pb_Ambas = 0
    set Pb_Lejos = 0
    set Pb_FalsaU = 0
    set Pb_FalsaO = 0
    set Pb_Atr = 0
    set Pb_AtrGolpe = 0
    set Pb_Pos = 0
''')
cambia('function Pb_Tick takes nothing returns nothing\n', '''function Pb_Angulo takes unit a returns real
    local unit u
    local unit mejor = null
    local integer k = 0
    local real ang
    if GetRandomInt(0, 1) == 0 then
        return GetRandomReal(0., 2. * bj_PI)
    endif
    call GroupEnumUnitsInRange(Arm_Enum, GetUnitX(a), GetUnitY(a), 1000., null)
    loop
        set u = FirstOfGroup(Arm_Enum)
        exitwhen u == null
        call GroupRemoveUnit(Arm_Enum, u)
        if GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, Player(0)) then
            set k = k + 1
            if GetRandomInt(1, k) == 1 then
                set mejor = u
            endif
        endif
    endloop
    if mejor == null then
        return GetRandomReal(0., 2. * bj_PI)
    endif
    set ang = Atan2(GetUnitY(mejor) - GetUnitY(a), GetUnitX(mejor) - GetUnitX(a))
    set mejor = null
    return ang
endfunction

function Pb_Tick takes nothing returns nothing
''')
cambia('call Pb_Tiro(Pb_Tir[i], GetRandomInt(1, 4) * 7, GetRandomReal(0., 2. * bj_PI))',
       'call Pb_Tiro(Pb_Tir[i], GetRandomInt(1, 4) * 7, Pb_Angulo(Pb_Tir[i]))')
cambia('Prueba de balas (motor)', 'Prueba de balas (comparar)')
cambia('    call Reg("inicio v30a-balas-motor")\n', '    call Reg("inicio v30a-balas-comparar")\n')
cambia('"lat\\\\v30a-balas-motor.txt"', '"lat\\\\v30a-balas-comparar.txt"')
if len(sys.argv) > 3 and sys.argv[3] == 'sinpathing':
    # v30a-balas-sinpathing (Leon: "quitando el set patching on"): sin SetUnitPathing en el dummy; el resto igual.
    # Además: registro en dos líneas (Preload cortaba la larga) y los tiradores se centran en el héroe al empezar
    # la fase 1, para que Leon se ponga antes junto a árboles.
    cambia('''            set Pb_Mot[m]=true
            call SetUnitPathing(s__Missile_dummy[m], true)
''', '''            set Pb_Mot[m]=true
''')
    cambia('''" desplazados " + I2S(Pb_Desv) + " balas " + I2S(Pb_Bal)''',
           '''" desplazados " + I2S(Pb_Desv))
    call Reg("balas2 fase " + I2S(Pb_Fase) + " balas " + I2S(Pb_Bal)''')
    cambia('''        call Pb_Aviso("fase " + I2S(f + 1) + " de 4: " + I2S(Pb_N) + " tiradores.")
''', '''        if f == 1 then
            set Pb_CX = GetUnitX(Game_Hero[0])
            set Pb_CY = GetUnitY(Game_Hero[0])
            call Reg("balas centro x " + I2S(R2I(Pb_CX)) + " y " + I2S(R2I(Pb_CY)))
            call Pb_Mover()
        endif
        call Pb_Aviso("fase " + I2S(f + 1) + " de 4: " + I2S(Pb_N) + " tiradores.")
''')
    cambia('empieza. Qu\xe9date quieto y sin disparar unos 6 minutos.',
           'empieza. En 60 s los tiradores salen donde est\xe9s: ve junto a \xe1rboles y precipicios.')
    cambia('Prueba de balas (comparar)', 'Prueba de balas (sin pathing)')
    cambia('    call Reg("inicio v30a-balas-comparar")\n', '    call Reg("inicio v30a-balas-sinpathing")\n')
    cambia('"lat\\\\v30a-balas-comparar.txt"', '"lat\\\\v30a-balas-sinpathing.txt"')
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('listo', sys.argv[3] if len(sys.argv) > 3 else 'comparar')
