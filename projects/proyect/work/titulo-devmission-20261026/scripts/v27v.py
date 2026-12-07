#!/usr/bin/env python3
"""v27v (30/11/2026), sobre v27u: dos fugas de tablas hash que mostró memmix.mix (partida v27u de 43 min: entradas
enteras de tablas hash de 24.000 a 332.000, unas 70.000 por mapa, sin estancarse). Leon: "vamos con ello".
- Bala_Suelo guarda una entrada por casilla de 16 que cruza una bala (Bala_Celda, v16r) y no se vaciaba nunca: ahora
  apunta las columnas usadas y Etapa_Montar las vacía al pasar al escenario siguiente (la fila -1, árboles por handle,
  se conserva: está acotada por los destructibles del mapa).
- DevFuego_Muere quita también las claves 0 (jugador) y 2 (efecto de aparición) de DevWave_HT: la 2 sólo se lee al
  aparecer y la 0 en la muerte del núcleo Wave, donde el valor no se usa.
- Variantes con registro: el renglón "handles" añade las casillas guardadas y el vaciado anota columnas y casillas.
Uso: v27v.py ENTRADA_V27U.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:200])
    src = src.replace(viejo, nuevo)


assert 'v27v' not in src
reg = 'function Reg takes' in src

# 1. Globales.
cambia('hashtable Bala_Suelo= InitHashtable()\n', '''hashtable Bala_Suelo= InitHashtable()
// v27v: columnas de Bala_Suelo usadas en el escenario, para vaciarlas al pasar al siguiente.
boolean array Bala_ColVista
integer array Bala_ColLista
integer Bala_ColN= 0
integer Bala_CeldasN= 0
''')

# 2. Bala_Celda apunta la columna.
cambia('''            call SaveInteger(Bala_Suelo, ix, iy, v)
        endif
        return v == 1''', '''            call SaveInteger(Bala_Suelo, ix, iy, v)
            set Bala_CeldasN=Bala_CeldasN + 1
            if ix >= 0 and ix < 8191 and not Bala_ColVista[ix] then
                set Bala_ColVista[ix]=true
                set Bala_ColLista[Bala_ColN]=ix
                set Bala_ColN=Bala_ColN + 1
            endif
        endif
        return v == 1''')

# 3. Vaciado al cambiar de escenario.
vaciar = '''// v27v: vacía las casillas de suelo del escenario que se deja (memmix: ~70.000 entradas por mapa sin liberar).
function Bala_SueloVaciar takes nothing returns nothing
    local integer i = 0
%s    loop
        exitwhen i >= Bala_ColN
        call FlushChildHashtable(Bala_Suelo, Bala_ColLista[i])
        set Bala_ColVista[Bala_ColLista[i]] = false
        set i = i + 1
    endloop
    set Bala_ColN = 0
    set Bala_CeldasN = 0
endfunction

function Etapa_Montar takes nothing returns nothing
''' % ('    call Reg("suelo vaciado columnas " + I2S(Bala_ColN) + " casillas " + I2S(Bala_CeldasN))\n' if reg else '')
cambia('function Etapa_Montar takes nothing returns nothing\n', vaciar)
cambia('''    call DestroyTimer(GetExpiredTimer())
    // v27e: el mapa que se deja, para los portales.''', '''    call DestroyTimer(GetExpiredTimer())
    call Bala_SueloVaciar()
    // v27e: el mapa que se deja, para los portales.''')

# 4. DevWave_HT: claves 0 y 2 al morir.
cambia('''function DevFuego_Muere takes nothing returns nothing
    local integer h= GetHandleId(GetWaveEventUnit())
    local integer g
''', '''function DevFuego_Muere takes nothing returns nothing
    local integer h= GetHandleId(GetWaveEventUnit())
    local integer g
    // v27v: claves 0 y 2 de la aparición, que quedaban por cada enemigo muerto.
    call RemoveSavedInteger(DevWave_HT, h, 0)
    call RemoveSavedInteger(DevWave_HT, h, 2)
''')

# 5. Registro.
if reg:
    cambia('call Reg("handles " + I2S(GetHandleId(l) - 0x100000) + " sonidos " + I2S(SonP_N))',
           'call Reg("handles " + I2S(GetHandleId(l) - 0x100000) + " sonidos " + I2S(SonP_N) + " casillas " + I2S(Bala_CeldasN))')
var = ''
mm = re.search(r'call Reg\("inicio v27u-([a-z0-9-]+)"\)', src)
if mm:
    var = mm.group(1)
    cambia('call Reg("inicio v27u-%s")' % var, 'call Reg("inicio v27v-%s")' % var)
for x, y in (('call PreloadGenEnd("lat\\\\v27u-1.txt")', 'call PreloadGenEnd("lat\\\\v27v-1.txt")'),
             ('"lat\\\\v27u-lan-j"', '"lat\\\\v27v-lan-j"'),
             ('"lat\\\\v27u-registro-j"', '"lat\\\\v27v-registro-j"')):
    assert src.count(x) <= 1, x
    src = src.replace(x, y)
assert 'v27u-' not in re.sub(r'//[^\n]*', '', src), 'quedan nombres v27u'
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v27v: suelo de balas por escenario, claves de DevWave_HT', var and '(registro %s)' % var)
