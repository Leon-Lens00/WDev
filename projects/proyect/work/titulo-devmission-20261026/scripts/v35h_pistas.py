#!/usr/bin/env python3
"""v35h-pistas (09/12/2026), sobre v35g-pistas: Leon: con -d aloc y -d quitar sigue sin clic (sólo «encima»).
Con las piezas borradas tampoco llega: no son las unidades. Cada disparador de clic de placas de los otros sistemas
(Guia_Trig, Shop_Hit, Men_HitT, Sel_HitT, Title_HitTrig) escribe también en pantalla al recibir un clic, para ver si otra
placa invisible se queda el clic de la tienda. Tnd_Hit escribe además el id de la placa.
Uso: v35h_pistas.py ENTRADA_V35G_PISTAS.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v35g-pistas:' in src and 'v35h' not in src and len(sys.argv) == 3


def r(a, b):
    global src
    assert src.count(a) == 1, a[:120]
    src = src.replace(a, b)


SIS = [('Guia_Trig', 'guía'), ('Shop_Hit', 'tienda vieja'), ('Men_HitT', 'hexágonos'), ('Sel_HitT', 'selección'),
       ('Title_HitTrig', 'título')]
f = '// v35h-pistas: cualquier clic de placa de los otros sistemas se escribe en pantalla.\n'
for t, nom in SIS:
    f += ('function Dbg_%s takes nothing returns nothing\n'
          '    call DisplayTimedTextToPlayer(GetLocalPlayer(), 0., 0., 10., "|cffffff00clic de %s|r placa " + '
          'I2S(GetHandleId(GetTriggeringTrackable())))\nendfunction\n') % (t, nom)
f += 'function Dbg_Enganchar takes nothing returns nothing\n'
for t, nom in SIS:
    f += '    if %s != null then\n        call TriggerAddAction(%s, function Dbg_%s)\n    else\n' \
         '        call DisplayTimedTextToPlayer(GetLocalPlayer(), 0., 0., 10., "sin disparador: %s")\n    endif\n' % (t, t, t, nom)
f += 'endfunction\n'
r('function Men_ApFin takes nothing returns nothing\n', f.encode('utf-8').decode('latin-1') + 'function Men_ApFin takes nothing returns nothing\n')
r('''    // v35g-pistas: tienda abierta desde el principio.
    if not Tnd_Ab[Men_Host] then''', '''    // v35g-pistas: tienda abierta desde el principio.
    call Dbg_Enganchar()
    if not Tnd_Ab[Men_Host] then''')
r('"|cffff6060clic placa tienda|r " + I2S(k))', '"|cffff6060clic placa tienda|r " + I2S(k) + " (" + I2S(h) + ")")')
r('"|cffa0a0a0encima|r " + I2S(k))', '"|cffa0a0a0encima|r " + I2S(k) + " (" + I2S(h) + ")")')
a = 'v35e: iconos de la tienda con uidb. v35g-pistas: diagn'
r(a, a.replace('v35g', 'v35h-pistas: clics de todos los sistemas. v35g'))
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v35h-pistas: cambio de bytes', len(src.encode('latin-1')) - len(Path(sys.argv[1]).read_bytes()))
