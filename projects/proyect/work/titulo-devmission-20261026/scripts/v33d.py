"""v33d (07/12/2026), sobre v33c. Cierre de todos los clientes al empezar la wave 1 del mapa 2 (vídeo de Leon,
recording_2026-12-07_01.00.09: se cierra justo cuando el contador pasa a «Mapa 2 - Wave 1»).

Lo único nuevo que corre en ese instante (desde v33a) es la precarga de los jefes de la wave por ticks (JefePres_PreTic):
pegaba el modelo del jefe como efecto en un 'dumi' a escala 0, lo destruía y quitaba la unidad en el mismo instante. En
el mapa 1 eran modelos del juego (murlocs); en el 2, importados (PeruanoObrero, PeruanaSidosa). Precarga_Todo ya crea
una vez todas las unidades 'zj' al cargar, así que sus modelos están cargados: la precarga por efecto se quita.

Uso: v33d.py J_ENTRADA J_SALIDA [mapa2] [sinbra]
  mapa2: prueba, empieza en el escenario 1 (Ciudadela, mapa 2 del viaje).
  sinbra: prueba, sin las variantes brasileñas de la raza 6 (Fetish, v32v), que nunca se han visto en partida.
  nofix: prueba, sin el arreglo de la precarga (para reproducir el cierre).
"""
import sys
from pathlib import Path

J_IN, J_OUT = sys.argv[1:3]
OPC = set(sys.argv[3:])
src = Path(J_IN).read_text(encoding='latin-1')


def cambia(viejo, nuevo, n=1):
    global src
    viejo, nuevo = viejo.encode('utf-8').decode('latin-1'), nuevo.encode('utf-8').decode('latin-1')
    assert src.count(viejo) == n, (src.count(viejo), viejo[:80])
    src = src.replace(viejo, nuevo)


if 'nofix' not in OPC:
    cambia('''    if ModuloInteger(JefePres_Paso, 2) == 0 then
        set id = 'zj00' + Raza_Off(JefePres_Raza) + kk
        // v33a: el jefe se presenta como efecto: se precarga su modelo así, en un 'dumi' oculto.
        set u = CreateUnit(CAMERA_DUMMY_PLAYER, 'dumi', 0., 0., 270.)
        call Hud_Ver(u, false)
        call DestroyEffect(AddSpecialEffectTarget(JefePres_Mdl(id), u, "origin"))
    else''', '''    if ModuloInteger(JefePres_Paso, 2) == 0 then
        // v33d: sin precarga por efecto (cerraba el juego al empezar la wave 1 del mapa 2); Precarga_Todo ya crea las
        // unidades 'zj' al cargar.
        set u = null
    else''')
    cambia('''    call RemoveUnit(u)
    set u = null
    set JefePres_Paso = JefePres_Paso + 1''', '''    if u != null then
        call RemoveUnit(u)
    endif
    set u = null
    set JefePres_Paso = JefePres_Paso + 1''')
if 'mapa2' in OPC:
    cambia('\ninteger Esc_Elegido = 0\n', '\ninteger Esc_Elegido = 1\n')
if 'sinbra' in OPC:
    cambia('''    local integer m = Raza_Variantes()
    local integer i = 0
    if k < 0 or k > 9 then''', '''    local integer m = Raza_Variantes()
    local integer i = 0
    if Raza == 6 or k < 0 or k > 9 then''')
Path(J_OUT).write_text(src, encoding='latin-1')
print('v33d ok', sorted(OPC))
