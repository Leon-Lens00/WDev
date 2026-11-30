#!/usr/bin/env python3
"""v25c (26/11/2026), sobre el j de v25b: tope por fase, goteo más lento y reparto de comunes por jugador.

Leon (26/11), tras ver la tabla de topes:
- Tope por fase m: (8 + 0,5 × tanda de 1 jugador) × (1 + 0,25 (J − 1)), máximo 90 (antes 25/40 por oleada, máx. 60).
  1 jugador: 18 22 25 29 32 | 35 39 42 45 49. Se fija en DevWave_Entrada (inicio de oleada y cada Fase_Siguiente).
- Goteo: 4 apariciones por segundo con 1 jugador, +25 % por jugador (antes 10/s). La carta de velocidad sigue
  dividiendo el intervalo.
- Reparto: cada común (grupos 700..899, tandas y llamadas) se asigna por turnos a un jugador con cupo libre
  (cupo = tope / jugadores, redondeo arriba); si todos están llenos, al que menos tiene. Persigue a ese héroe (clave 1,
  como las élites) y sale cerca de él: 15 % a 400-800 del héroe, si no el más cercano de 8 puntos nPto al azar (a más
  de 500 si hay). Las llamadas siguen saliendo del jefe. Élites y jefes no cambian. La cuenta (DevWave_RepN, clave 6)
  baja al morir o retirarse la unidad y si la reserva falla.
Uso: v25c.py ENTRADA.j SALIDA.j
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


def tramo_cambia(ini, fin, nuevo):
    """Sustituye desde ini (incluido) hasta fin (excluido)."""
    global src
    ini, fin = U(ini), U(fin)
    assert src.count(ini) == 1, ini[:80]
    i = src.index(ini)
    j = src.index(fin, i)
    src = src[:i] + U(nuevo) + src[j:]


# --- Globales ---
cambia('boolean DevWave_DesdeJefe = false\n', '''boolean DevWave_DesdeJefe = false
// v25c: reparto de comunes por jugador.
integer array DevWave_RepN
integer array DevWave_PsJug
integer DevWave_RepRR = 0
integer DevWave_RepJ = - 1
''')

# --- Elegir jugador y punto (antes de s__Wave_start, que va tras selectSpawnPoint) ---
cambia('''        function s__Wave_start takes integer this returns nothing
''', '''        // v25c: jugador con cupo libre por turnos (cupo = tope / jugadores); si todos llenos, el que menos tiene.
        function DevWave_Reparto takes nothing returns integer
            local integer p= 0
            local integer i= 0
            local integer nv= 0
            local integer cuota
            local integer menor= - 1
            loop
                exitwhen p > 11
                if Game_On[p] and Vidas_EnPartida[p] and GetPlayerSlotState(Player(p)) == PLAYER_SLOT_STATE_PLAYING then
                    set nv=nv + 1
                endif
                set p=p + 1
            endloop
            if nv == 0 then
                return - 1
            endif
            set cuota=IMaxBJ(1, ( DevWave_Limite + nv - 1 ) / nv)
            loop
                exitwhen i > 11
                set p=ModuloInteger(DevWave_RepRR + i, 12)
                if Game_On[p] and Vidas_EnPartida[p] and GetPlayerSlotState(Player(p)) == PLAYER_SLOT_STATE_PLAYING then
                    if DevWave_RepN[p] < cuota then
                        set DevWave_RepRR=p + 1
                        return p
                    endif
                    if menor < 0 or DevWave_RepN[p] < DevWave_RepN[menor] then
                        set menor=p
                    endif
                endif
                set i=i + 1
            endloop
            set DevWave_RepRR=menor + 1
            return menor
        endfunction
        // v25c: punto para el común del jugador p: 15 % cerca de su héroe, si no el nPto más cercano de 8 al azar.
        function DevWave_PuntoPara takes integer this,integer p returns boolean
            local unit h= Game_Hero[p]
            local real hx
            local real hy
            local real x
            local real y
            local real a
            local real d
            local real dLejos= 0.
            local real dCerca= 0.
            local integer iLejos= - 1
            local integer iCerca= - 1
            local integer pi
            local integer n= 0
            if h == null or GetUnitTypeId(h) == 0 or not UnitAlive(h) then
                set h=null
                return s__Wave_selectSpawnPoint(this,800.0)
            endif
            set hx=GetUnitX(h)
            set hy=GetUnitY(h)
            set h=null
            if GetRandomInt(1, 100) <= s__Wave_nearUnitChance[this] then
                loop
                    exitwhen n >= 10
                    set a=GetRandomReal(0.0, 6.28318)
                    set d=GetRandomReal(400.0, 800.0)
                    set x=hx + d * Cos(a)
                    set y=hy + d * Sin(a)
                    if DevWave_Abierto(hx , hy , x , y) then
                        set DevWave_Cerca=DevWave_Cerca + 1
                        set s__Wave_spawnX[this]=x
                        set s__Wave_spawnY[this]=y
                        return true
                    endif
                    set n=n + 1
                endloop
                set n=0
            endif
            loop
                exitwhen n >= 8
                set pi=s__Wave_getRandomPointIndex(this)
                exitwhen pi < 0
                set x=s___Wave_pointX[s__Wave_pointX[this]+pi] - hx
                set y=s___Wave_pointY[s__Wave_pointY[this]+pi] - hy
                set d=x * x + y * y
                if d >= 250000. and ( iLejos < 0 or d < dLejos ) then
                    set iLejos=pi
                    set dLejos=d
                endif
                if iCerca < 0 or d < dCerca then
                    set iCerca=pi
                    set dCerca=d
                endif
                set n=n + 1
            endloop
            if iLejos < 0 then
                set iLejos=iCerca
            endif
            if iLejos < 0 then
                return s__Wave_selectSpawnPoint(this,800.0)
            endif
            set s__Wave_spawnX[this]=s___Wave_pointX[s__Wave_pointX[this]+iLejos]
            set s__Wave_spawnY[this]=s___Wave_pointY[s__Wave_pointY[this]+iLejos]
            return true
        endfunction
        function s__Wave_start takes integer this returns nothing
''')

# --- trySpawn: jugador asignado y su punto ---
cambia('''            // v25b: las llamadas del jefe (grupos 800 + k) salen de su centro.
            set DevWave_DesdeJefe=''', '''            // v25c: los comunes (700..899) van repartidos por jugador.
            set DevWave_RepJ=- 1
            if not s__WaveSlot_isBoss[s] and s__WaveSlot_slotGroupId[s] >= 700 and s__WaveSlot_slotGroupId[s] < 900 then
                set DevWave_RepJ=DevWave_Reparto()
            endif
            // v25b: las llamadas del jefe (grupos 800 + k) salen de su centro.
            set DevWave_DesdeJefe=''')
cambia('''            elseif not s__Wave_selectSpawnPoint(this,800.0) then
                return
            endif''', '''            elseif DevWave_RepJ >= 0 then
                if not DevWave_PuntoPara(this , DevWave_RepJ) then
                    return
                endif
            elseif not s__Wave_selectSpawnPoint(this,800.0) then
                return
            endif''')
cambia('''            set DevWave_UltPs=ps
''', '''            set DevWave_UltPs=ps
            set DevWave_PsJug[ps]=DevWave_RepJ
            if DevWave_RepJ >= 0 then
                set DevWave_RepN[DevWave_RepJ]=DevWave_RepN[DevWave_RepJ] + 1
            endif
''')

# --- Aparición: clave 1 (persigue) y 6 (cuenta); reservas fallidas ---
cambia('''            call RemoveSavedInteger(DevWave_HT, GetHandleId(u), 1)
''', '''            if DevWave_PsJug[ps] >= 0 then
                call SaveInteger(DevWave_HT, GetHandleId(u), 1, DevWave_PsJug[ps])
                call SaveInteger(DevWave_HT, GetHandleId(u), 6, DevWave_PsJug[ps])
            else
                call RemoveSavedInteger(DevWave_HT, GetHandleId(u), 1)
                call RemoveSavedInteger(DevWave_HT, GetHandleId(u), 6)
            endif
''')
cambia('''            if ( u == null ) or ( GetUnitTypeId(u) == 0 ) then
                call sc__Wave_cancelReservedSpawn(s__PendingSpawn_wave[ps],s__PendingSpawn_slot[ps] , s__PendingSpawn_pid[ps] , true)''',
'''            if ( u == null ) or ( GetUnitTypeId(u) == 0 ) then
                if DevWave_PsJug[ps] >= 0 then
                    set DevWave_RepN[DevWave_PsJug[ps]]=IMaxBJ(0, DevWave_RepN[DevWave_PsJug[ps]] - 1)
                endif
                call sc__Wave_cancelReservedSpawn(s__PendingSpawn_wave[ps],s__PendingSpawn_slot[ps] , s__PendingSpawn_pid[ps] , true)''')
cambia('''            if s__Wave_pendingEpoch[s__PendingSpawn_wave[ps]] != s__PendingSpawn_epoch[ps] then
''', '''            if s__Wave_pendingEpoch[s__PendingSpawn_wave[ps]] != s__PendingSpawn_epoch[ps] then
                if DevWave_PsJug[ps] >= 0 then
                    set DevWave_RepN[DevWave_PsJug[ps]]=IMaxBJ(0, DevWave_RepN[DevWave_PsJug[ps]] - 1)
                endif
''')
cambia('''function DevFuego_Muere takes nothing returns nothing
    local integer h= GetHandleId(GetWaveEventUnit())
    local integer g
''', '''function DevFuego_Muere takes nothing returns nothing
    local integer h= GetHandleId(GetWaveEventUnit())
    local integer g
    // v25c: libera el cupo del jugador al que iba.
    if HaveSavedInteger(DevWave_HT, h, 6) then
        set g=LoadInteger(DevWave_HT, h, 6)
        set DevWave_RepN[g]=IMaxBJ(0, DevWave_RepN[g] - 1)
        call RemoveSavedInteger(DevWave_HT, h, 6)
    endif
''')

# --- Tope por fase ---
cambia('''        call DevWave_Sorteo(m , t)
''', '''        call DevWave_Sorteo(m , t)
        // v25c: tope por fase, (8 + 0,5 × tanda de 1 jugador) × (1 + 0,25 (J − 1)), máximo 90.
        set DevWave_Limite=IMinBJ(R2I(( 8. + 0.5 * R2I(3.375 * ( 4 + 2 * m ) + 0.5) ) * ( 1. + 0.25 * ( DevWave_Jug - 1 ) ) + 0.5), 90)
''')
cambia('''        set DevWave_Limite=IMinBJ(R2I(( 25. + 3. * ( n - 5 ) ) * ( 1. + 0.25 * ( DevWave_Jug - 1 ) ) + 0.5), 60)
''', '''        // v25c: el tope lo fija DevWave_Entrada por fase.
''')
cambia('''        local integer k0= IMaxBJ(0, n - Ronda_Paso)
        local integer sb= 0
''', '''        local integer k0= IMaxBJ(0, n - Ronda_Paso)
        local integer sb= 0
        local integer q= 0
''')
cambia('''        set f=1. + ( DevWave_Jug - 1 ) * IMaxBJ(0, IMinBJ(200, DevWave_PCT_BASE)) / 100.
''', '''        set f=1. + ( DevWave_Jug - 1 ) * IMaxBJ(0, IMinBJ(200, DevWave_PCT_BASE)) / 100.
        // v25c: cupos por jugador desde cero en cada oleada.
        loop
            exitwhen q > 11
            set DevWave_RepN[q]=0
            set q=q + 1
        endloop
''')

# --- Goteo ---
cambia('''        set w=s__Wave_create(40 , 15 , 0.10 / ( 1 + Cua_Activa[9] ) , n , Ronda_TOTAL)''',
'''        // v25c: 4 por segundo con 1 jugador, +25 % por jugador (antes 10/s).
        set w=s__Wave_create(40 , 15 , 0.25 / ( 1. + 0.25 * ( DevWave_Jug - 1 ) ) / ( 1 + Cua_Activa[9] ) , n , Ronda_TOTAL)''')

if crlf:
    src = src.replace("\n", "\r\n")
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v25c: tope por fase, goteo 4/s, reparto de comunes por jugador')
