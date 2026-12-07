#!/usr/bin/env python3
"""v30a-balas (02/12/2026): prueba del impacto de la tabla de choques de las balas, sobre v30a-prueba.

Leon: "crea 2 pruebas, 4 - 8 jugadores disparando ilimitadamente al alzar con eso apagado y otro encendido para ver el
impacto".
- modo `tabla`: como v30a (rejilla Bala_Rejilla, suelo Bala_Suelo y tipo de árbol guardados).
- modo `sin`: nada guardado; cada comprobación prueba el suelo con la sonda y mira el tipo de cada árbol. Mismos
  resultados (mismo punto de prueba por casilla), sólo cambia el coste.
- modo `motor` (Leon: "quita la explosion por choke de arboles y ponle SetUnitPosition, haber que pasaba"): las balas
  no comprueban suelo ni árboles (Bala_Libre siempre libre); el dummy de cada bala lleva pathing y se mueve con
  SetUnitPosition; si el motor lo deja a más de 2 del punto pedido, cuenta como pared en ese tramo. Las unidades se
  siguen comprobando igual.
- Tiradores simulados (unidades 'dcst' del rojo, en una sola partida): cuando aparece el héroe del rojo, 60 s sin
  tiradores, 120 s con 4, 120 s con 8 y 60 s sin. Cada uno dispara 10 balas/s en dirección al azar, arma al azar entre
  subfusil, rifle, francotirador y escopeta (T1), sin munición ni sobrecarga; cada 2 s salta a otro punto a menos
  de 900 de donde estaba el héroe. Toda máquina ejecuta el mismo JASS, así que el coste por cliente es el de N
  jugadores disparando lo mismo.
- Registro cada 5 s en lat\\v30a-balas-<modo>.txt: fase, disparos, llamadas a la comprobación, aciertos de la rejilla,
  cálculos completos, puntos de suelo, sondas reales, búsquedas de destructibles y árboles mirados.
Uso: balas_v30a.py tabla|sin|motor ENTRADA_V30A_PRUEBA.j SALIDA.j
"""
import sys
from pathlib import Path

modo = sys.argv[1]
assert modo in ('tabla', 'sin', 'motor')
src = Path(sys.argv[2]).read_bytes().decode('latin-1')
assert '\r\n' in src and 'call Reg("inicio v30a-prueba")' in src and 'Pb_Disparos' not in src
src = src.replace('\r\n', '\n')


def cambia(viejo, nuevo):
    global src
    assert src.count(viejo) == 1, (src.count(viejo), viejo[:120])
    src = src.replace(viejo, nuevo)


MOTOR_G = '''boolean Pb_Motor= true
boolean array Pb_Mot
boolean array Pb_Choque
integer Pb_Pos= 0
integer Pb_Desv= 0
''' if modo == 'motor' else ''
cambia('integer Bala_CeldasN= 0\n', f'''integer Bala_CeldasN= 0
// v30a-balas: tabla de choques encendida o apagada, contadores de cada 5 s y tiradores simulados.
boolean Bala_Tabla= {'true' if modo == 'tabla' else 'false'}
{MOTOR_G}integer Pb_Disparos= 0
integer Pb_Libre= 0
integer Pb_Rejilla= 0
integer Pb_Calcular= 0
integer Pb_Puntos= 0
integer Pb_Sondas= 0
integer Pb_Enum= 0
integer Pb_Arboles= 0
integer Pb_Fase= -1
integer Pb_N= 0
integer Pb_Vuelta= 0
real Pb_T= 0.
real Pb_CX= 0.
real Pb_CY= 0.
unit array Pb_Tir
''')

# Suelo por punto.
cambia('''        local integer v= LoadInteger(Bala_Suelo, ix, iy)
        if v == 0 then
            set v=2
''', '''        local integer v= 0
        set Pb_Puntos=Pb_Puntos + 1
        if not Bala_Tabla then
            set Pb_Sondas=Pb_Sondas + 1
            return s__GroundCollision_point(s__WorldBounds_minX + ix * 16 + 8. , s__WorldBounds_minY + iy * 16 + 8.)
        endif
        set v=LoadInteger(Bala_Suelo, ix, iy)
        if v == 0 then
            set Pb_Sondas=Pb_Sondas + 1
            set v=2
''')
# Tipo de árbol.
cambia('''            set k=LoadInteger(Bala_Suelo, - 1, h)
            if k == 0 then
                set k=2
                if GetDestructableOccluderHeight(d) >= 32. or IsTreeAlive(d) then
                    set k=1
                endif
                call SaveInteger(Bala_Suelo, - 1, h, k)
            endif
''', '''            set k=0
            if Bala_Tabla then
                set k=LoadInteger(Bala_Suelo, - 1, h)
            endif
            if k == 0 then
                set Pb_Arboles=Pb_Arboles + 1
                set k=2
                if GetDestructableOccluderHeight(d) >= 32. or IsTreeAlive(d) then
                    set k=1
                endif
                if Bala_Tabla then
                    call SaveInteger(Bala_Suelo, - 1, h, k)
                endif
            endif
''')
cambia('''    function Bala_Calcular takes real px,real py,real r returns boolean
        local integer i= 0
        local real a
''', '''    function Bala_Calcular takes real px,real py,real r returns boolean
        local integer i= 0
        local real a
        set Pb_Calcular=Pb_Calcular + 1
''')
cambia('        call EnumDestructablesInRect(s__GroundCollision_area, null, function Bala_Arbol)\n',
       '        set Pb_Enum=Pb_Enum + 1\n'
       '        call EnumDestructablesInRect(s__GroundCollision_area, null, function Bala_Arbol)\n')
# Rejilla.
cambia('''        local boolean libre
        if pot == 0 or px <= s__WorldBounds_minX or py <= s__WorldBounds_minY then
''', '''        local boolean libre
        set Pb_Libre=Pb_Libre + 1
        if pot == 0 or not Bala_Tabla or px <= s__WorldBounds_minX or py <= s__WorldBounds_minY then
''')
cambia('''        if q - ( q / 2 ) * 2 == 1 then
''', '''        if q - ( q / 2 ) * 2 == 1 then
            set Pb_Rejilla=Pb_Rejilla + 1
''')

# Tiradores (después de RapidBolt, Arm_* y Game_Hero; se arranca por ExecuteFunc desde Reg_Init).
cambia('function Bala_SueloVaciar takes nothing returns nothing\n', '''// v30a-balas: una bala del arma w desde la unidad a, como Arm_Tiro sin las mejoras del jugador.
function Pb_Tiro takes unit a, integer w, real angle returns nothing
    local integer m
    set Arm_Alcance = Arm_Alc[w]
    call Arm_Bala(w / 7, ModuloInteger(w, 7) + 1)
    set m = s__RapidBolt_shootFamily(a, GetUnitX(a) + 1000. * Cos(angle), GetUnitY(a) + 1000. * Sin(angle), GetPlayerColor(GetOwningPlayer(a)), Arm_Familia(ModuloInteger(w, 7) + 1))
    set Arm_Alcance = s__RapidBolt_RANGE
    set Arm_BalaModelo = ""
    set Arm_BalaZ = s__RapidBolt_HEIGHT
    set Arm_BalaArco = 0.
    set Arm_BalaVel = 1200.
    set Bala_Dano[m] = Arm_Dano[w]
    set Bala_Tipo[m] = Arm_Tipo[w]
    set Bala_Crit[m] = 0.
    set Bala_Area[m] = Arm_Area[w]
    set Bala_Perfora[m] = 0
    set Pb_Disparos = Pb_Disparos + 1
endfunction

function Pb_Aviso takes string s returns nothing
    call DisplayTimedTextToPlayer(Player(0), 0., 0., 10., "|cffffcc00Prueba de balas (''' + modo + '''):|r " + s)
endfunction

function Pb_Log takes nothing returns nothing
    call Reg("balas fase " + I2S(Pb_Fase) + " tiradores " + I2S(Pb_N) + " disparos " + I2S(Pb_Disparos) + " libre " + I2S(Pb_Libre) + " rejilla " + I2S(Pb_Rejilla) + " calcular " + I2S(Pb_Calcular) + " puntos " + I2S(Pb_Puntos) + " sondas " + I2S(Pb_Sondas) + " enum " + I2S(Pb_Enum) + " arboles " + I2S(Pb_Arboles) + " casillas " + I2S(Bala_CeldasN))
    set Pb_Disparos = 0
    set Pb_Libre = 0
    set Pb_Rejilla = 0
    set Pb_Calcular = 0
    set Pb_Puntos = 0
    set Pb_Sondas = 0
    set Pb_Enum = 0
    set Pb_Arboles = 0
    if Pb_Fase >= 4 then
        call DestroyTimer(GetExpiredTimer())
    endif
endfunction

function Pb_Mover takes nothing returns nothing
    local integer i = 0
    local real a
    local real d
    loop
        exitwhen i >= 8
        set a = GetRandomReal(0., 2. * bj_PI)
        set d = GetRandomReal(0., 900.)
        call SetUnitX(Pb_Tir[i], RMinBJ(s__WorldBounds_maxX - 64., RMaxBJ(s__WorldBounds_minX + 64., Pb_CX + d * Cos(a))))
        call SetUnitY(Pb_Tir[i], RMinBJ(s__WorldBounds_maxY - 64., RMaxBJ(s__WorldBounds_minY + 64., Pb_CY + d * Sin(a))))
        set i = i + 1
    endloop
endfunction

function Pb_Tick takes nothing returns nothing
    local integer i = 0
    local integer f
    set Pb_T = Pb_T + 0.1
    if Pb_T < 60. then
        set f = 0
        set Pb_N = 0
    elseif Pb_T < 180. then
        set f = 1
        set Pb_N = 4
    elseif Pb_T < 300. then
        set f = 2
        set Pb_N = 8
    elseif Pb_T < 360. then
        set f = 3
        set Pb_N = 0
    else
        set f = 4
        set Pb_N = 0
    endif
    if f != Pb_Fase then
        set Pb_Fase = f
        call Reg("balas cambio fase " + I2S(f) + " tiradores " + I2S(Pb_N))
        if f == 4 then
            call Pb_Aviso("terminada. Ya puedes cerrar el juego.")
            call DestroyTimer(GetExpiredTimer())
            return
        endif
        call Pb_Aviso("fase " + I2S(f + 1) + " de 4: " + I2S(Pb_N) + " tiradores.")
    endif
    set Pb_Vuelta = Pb_Vuelta + 1
    if ModuloInteger(Pb_Vuelta, 20) == 0 then
        call Pb_Mover()
    endif
    loop
        exitwhen i >= Pb_N
        call Pb_Tiro(Pb_Tir[i], GetRandomInt(1, 4) * 7, GetRandomReal(0., 2. * bj_PI))
        set i = i + 1
    endloop
endfunction

function Pb_Esperar takes nothing returns nothing
    local integer i = 0
    if Game_Hero[0] == null or GetWidgetLife(Game_Hero[0]) <= 0.405 then
        return
    endif
    call DestroyTimer(GetExpiredTimer())
    set Pb_CX = GetUnitX(Game_Hero[0])
    set Pb_CY = GetUnitY(Game_Hero[0])
    loop
        exitwhen i >= 8
        set Pb_Tir[i] = CreateUnit(Player(0), 'dcst', Pb_CX, Pb_CY, 0.)
        set i = i + 1
    endloop
    call Pb_Mover()
    call Reg("balas empieza tabla " + Reg_B(Bala_Tabla) + " x " + I2S(R2I(Pb_CX)) + " y " + I2S(R2I(Pb_CY)))
    call Pb_Aviso("empieza. Quédate quieto y sin disparar unos 6 minutos.")
    call TimerStart(CreateTimer(), 0.1, true, function Pb_Tick)
    call TimerStart(CreateTimer(), 5., true, function Pb_Log)
endfunction

function Pb_Init takes nothing returns nothing
    call TimerStart(CreateTimer(), 1., true, function Pb_Esperar)
endfunction

function Bala_SueloVaciar takes nothing returns nothing
''')
if modo == 'motor':
    cambia('''" casillas " + I2S(Bala_CeldasN))
    set Pb_Disparos = 0
''', '''" casillas " + I2S(Bala_CeldasN) + " posiciones " + I2S(Pb_Pos) + " desplazados " + I2S(Pb_Desv))
    set Pb_Pos = 0
    set Pb_Desv = 0
    set Pb_Disparos = 0
''')
    cambia('''            set s__Missile_allocated[this]=true
            
            return this
''', '''            set s__Missile_allocated[this]=true
            set Pb_Mot[this]=false
            set Pb_Choque[this]=false
            
            return this
''')
    cambia('''        set m=s__Missile_createXYZ(s__GroundCollision_x , s__GroundCollision_y , s__RapidBolt_HEIGHT , px , py , Arm_BalaZ)
''', '''        set m=s__Missile_createXYZ(s__GroundCollision_x , s__GroundCollision_y , s__RapidBolt_HEIGHT , px , py , Arm_BalaZ)
        // v30a-balas-motor: la bala la frena el pathing del motor.
        if Pb_Motor and Arm_BalaArco == 0. then
            set Pb_Mot[m]=true
            call SetUnitPathing(s__Missile_dummy[m], true)
        endif
''')
    cambia('''                        call SetUnitX(u, newX)
                        call SetUnitY(u, newY)
''', '''                        if Pb_Mot[this] then
                            set Pb_Pos=Pb_Pos + 1
                            call SetUnitPosition(u, newX, newY)
                            if ( GetUnitX(u) - newX ) * ( GetUnitX(u) - newX ) + ( GetUnitY(u) - newY ) * ( GetUnitY(u) - newY ) > 4. then
                                set Pb_Choque[this]=true
                                set Pb_Desv=Pb_Desv + 1
                            endif
                        else
                            call SetUnitX(u, newX)
                            call SetUnitY(u, newY)
                        endif
''')
    cambia('''        local boolean libre
        set Pb_Libre=Pb_Libre + 1
''', '''        local boolean libre
        set Pb_Libre=Pb_Libre + 1
        if Pb_Motor then
            return true
        endif
''')
    cambia('''            if not Bala_Libre(nx , ny , r , pot) then
                set s__GroundCollision_reason=1
''', '''            if ( Pb_Choque[m] and i == steps ) or not Bala_Libre(nx , ny , r , pot) then
                set s__GroundCollision_reason=1
''')
cambia('    call Reg("inicio v30a-prueba")\n',
       f'    call Reg("inicio v30a-balas-{modo}")\n    call ExecuteFunc("Pb_Init")\n')
cambia('    call PreloadGenEnd("lat\\\\v30a-1.txt")\n', f'    call PreloadGenEnd("lat\\\\v30a-balas-{modo}.txt")\n')
Path(sys.argv[3]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print(f'v30a-balas-{modo} listo')
