#!/usr/bin/env python3
"""v25b (26/11/2026), sobre el j de v25a: las llamadas del jefe salen del propio jefe.

Leon (26/11): las unidades de la llamada (grupos 800 + k) ya no aparecen en los puntos nPto ni alrededor del héroe:
salen del centro del jefe, sin efecto previo (WaveSpawnFxIn) pero con su efecto de salida (WaveSpawnFxOut, fxId del
slot, 1 = MassTeleportTarget). Sin el efecto previo no hace falta la espera de 1,5 s: aparecen a los 0,01 s.
Si el jefe no está vivo y visible, la llamada usa los puntos de siempre con su efecto previo.
Uso: v25b.py ENTRADA.j SALIDA.j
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
cambia('integer DevWave_EliteRR = 0\n', '''integer DevWave_EliteRR = 0
// v25b: la reserva en curso sale del jefe (sin efecto previo).
boolean DevWave_DesdeJefe = false
''')

# --- Posición: del jefe para los grupos 800..899 ---
cambia('''            if not s__Wave_selectSpawnPoint(this,800.0) then
                return
            endif

            set pid=DevWave_Dueno(this)''', '''            // v25b: las llamadas del jefe (grupos 800 + k) salen de su centro.
            set DevWave_DesdeJefe=s__WaveSlot_slotGroupId[s] >= 800 and s__WaveSlot_slotGroupId[s] < 900 and DevJefe != null and GetUnitTypeId(DevJefe) != 0 and GetWidgetLife(DevJefe) > 0.405 and not IsUnitHidden(DevJefe)
            if DevWave_DesdeJefe then
                set s__Wave_spawnX[this]=GetUnitX(DevJefe)
                set s__Wave_spawnY[this]=GetUnitY(DevJefe)
            elseif not s__Wave_selectSpawnPoint(this,800.0) then
                return
            endif

            set pid=DevWave_Dueno(this)''')
cambia('''            call TimerStart(s__PendingSpawn_t[ps], 1.50, false, function PendingSpawn_execute)''',
'''            if DevWave_DesdeJefe then
                call TimerStart(s__PendingSpawn_t[ps], 0.01, false, function PendingSpawn_execute)
            else
                call TimerStart(s__PendingSpawn_t[ps], 1.50, false, function PendingSpawn_execute)
            endif''')

# --- Sin efecto previo, pero se guarda el de salida ---
cambia('''            set DevWave_PsFx[DevWave_UltPs]=fx
            call WaveSpawnFxIn(fx , (WaveEventX) , (WaveEventY)) // INLINED!!''', '''            set DevWave_PsFx[DevWave_UltPs]=fx
            if not DevWave_DesdeJefe then
                call WaveSpawnFxIn(fx , (WaveEventX) , (WaveEventY)) // INLINED!!
            endif''')

if crlf:
    src = src.replace("\n", "\r\n")
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v25b: llamadas del jefe desde su centro, sin efecto previo')
