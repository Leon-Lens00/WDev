#!/usr/bin/env python3
"""v24t (26/11/2026), sobre el j de v24s: el jefe siguiente sale al coger la bolsa del anterior.

Aviso de Leon del 26/11: al coger la bolsa del jefe anterior el siguiente no salía; seguía esperando a que no quedasen
refuerzos ni enemigos de la oleada. Causa: la puerta del jefe (s__Wave_killGatePassed) exige además
toKillRemaining <= killGate (killGate = jefes que quedan), es decir, que sólo queden jefes por matar.
- Jefe_Libre: se pone al coger la bolsa del jefe (o al caducar sus 60 s) y deja pasar sin contar muertes sólo al
  jefe siguiente (el de killGate == Jefe_Pend). Se apaga al salir ese jefe y al empezar la oleada.
- Con Jefe_Libre el jefe tampoco espera al tope de enemigos en el mapa (DevWave_Limite) ni al tope por bot: si están
  llenos sólo puede salir el jefe, con el dueño por defecto si ningún bot tiene hueco.
- El primer jefe de la oleada sigue saliendo cuando sólo quedan jefes por matar.
Uso: v24t.py ENTRADA.j SALIDA.j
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


cambia('boolean Jefe_Mover = false\n', 'boolean Jefe_Mover = false\n// v24t: el jefe siguiente sale ya (bolsa del anterior cogida o caducada).\nboolean Jefe_Libre = false\n')
cambia('''            if s__Wave_toKillRemaining[this] > s__WaveSlot_killGate[s] then
                return false
            endif''', '''            // v24t: tras la bolsa del jefe anterior, el siguiente no espera a refuerzos ni a la oleada.
            if s__Wave_toKillRemaining[this] > s__WaveSlot_killGate[s] and not ( s__WaveSlot_isBoss[s] and Jefe_Libre and s__WaveSlot_killGate[s] == Jefe_Pend ) then
                return false
            endif''')
cambia('''            set Jefe_Mover = true
            set Jefe_Espera = false
            set Jefe_Bolsa = null''', '''            set Jefe_Mover = true
            set Jefe_Espera = false
            set Jefe_Libre = true
            set Jefe_Bolsa = null''')
cambia('''    set DevJefe=GetWaveEventUnit()
    // v24q: donde estaba la bolsa del jefe anterior.''', '''    set DevJefe=GetWaveEventUnit()
    set Jefe_Libre = false
    // v24q: donde estaba la bolsa del jefe anterior.''')
cambia('''    set Jefe_Espera = false
    set Jefe_Mover = false
    set Jefe_Bolsa = null
    call Bolsa_Ronda()''', '''    set Jefe_Espera = false
    set Jefe_Mover = false
    set Jefe_Libre = false
    set Jefe_Bolsa = null
    call Bolsa_Ronda()''')
cambia('''            local real bestF= 0.
            if DevWave_Dueno(this) < 0 then
                return 0
            endif
            loop
                exitwhen i >= s__Wave_slotCount[this]
                set s=s___Wave_slots[s__Wave_slots[this]+i]
                if s__WaveSlot_remaining[s] > 0 and s__WaveSlot_active[s] < s__WaveSlot_limit[s] and s__Wave_killGatePassed(this,s) then''', '''            local real bestF= 0.
            // v24t: con topes llenos sólo el jefe liberado por su bolsa.
            local boolean lleno= ( DevWave_Limite > 0 and s__Wave_activeOnMap[this] >= DevWave_Limite ) or DevWave_Dueno(this) < 0
            if lleno and not Jefe_Libre then
                return 0
            endif
            loop
                exitwhen i >= s__Wave_slotCount[this]
                set s=s___Wave_slots[s__Wave_slots[this]+i]
                if s__WaveSlot_remaining[s] > 0 and s__WaveSlot_active[s] < s__WaveSlot_limit[s] and ( not lleno or s__WaveSlot_isBoss[s] ) and s__Wave_killGatePassed(this,s) then''')
cambia('''            if DevWave_Limite > 0 and s__Wave_activeOnMap[this] >= DevWave_Limite then
                return
            endif
            set s=s__Wave_pickSlot(this)''', '''            if DevWave_Limite > 0 and s__Wave_activeOnMap[this] >= DevWave_Limite and not Jefe_Libre then
                return
            endif
            set s=s__Wave_pickSlot(this)''')
cambia('''            set pid=DevWave_Dueno(this)
            if not s__Wave_isTrackedPid(this,pid) then''', '''            set pid=DevWave_Dueno(this)
            if pid < 0 and Jefe_Libre and s__WaveSlot_isBoss[s] then
                set pid=WAVE_DEFAULT_OWNER_MIN
            endif
            if not s__Wave_isTrackedPid(this,pid) then''')
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v24t: jefe al coger la bolsa')
