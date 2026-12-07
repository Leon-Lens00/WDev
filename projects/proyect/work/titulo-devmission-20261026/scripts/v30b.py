#!/usr/bin/env python3
"""v30b (02/12/2026), sobre v30a: tabla de choques de las balas para todas las armas, vaciada por escenario y con tope.

Leon (tras las pruebas v30a-balas): "agrega las armas que faltan. adicional un mensaje que dira cada 5 cuantos datos
hay en ambas tablas que dura solo 3 seg"; "el vaciado de datos entre mapas ya esta?"; "hay algo mas que correjir a la
tabla?".
- Clases de radio: hasta v30a sólo 6, 16,2, 18 y 30 usaban la rejilla (Bala_Clase); francotirador 15, escopeta 50 y
  cualquier radio con Calibre grueso calculaban cada vez. Ahora el radio se redondea hacia arriba a una de 13 clases
  (6, 10, 15, 16,2, 18, 24, 30, 40, 50, 64, 80, 100, 128) y se calcula con el radio de la clase. Más de 128: sin tabla.
  2 bits por clase en la casilla (4^12 como mucho); fuera la época (Bala_Epoca, que nunca cambiaba).
- Vaciado: Bala_SueloVaciar (al montar cada escenario, desde v27v) sólo vaciaba la tabla de suelo. Ahora vacía también
  la rejilla (por columnas usadas, como el suelo) y los tipos de árbol por handle (fila -1), que podían quedar
  obsoletos si el juego reutiliza el número de handle con otro destructible.
- Tope: si suelo + rejilla pasan de 150.000 casillas, se vacían (se vuelven a llenar solas).
- Sólo en la de prueba: cada 5 s un mensaje de 3 s con las casillas de cada tabla (y al registro).
Uso: v30b.py ENTRADA_V30A.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src and 'Bala_RejillaN' not in src
src = src.replace('\r\n', '\n')
PRUEBA = 'call Reg("inicio v30a-prueba")' in src


def cambia(viejo, nuevo):
    global src
    assert src.count(viejo) == 1, (src.count(viejo), viejo[:120])
    src = src.replace(viejo, nuevo)


CLASES = [6., 10., 15., 16.2, 18., 24., 30., 40., 50., 64., 80., 100., 128.]
assert 4 ** len(CLASES) - 1 < 2 ** 31

cambia('integer Bala_CeldasN= 0\n', '''integer Bala_CeldasN= 0
// v30b: columnas de Bala_Rejilla usadas en el escenario, casillas de la rejilla y tipos de árbol guardados.
boolean array Bala_RColVista
integer array Bala_RColLista
integer Bala_RColN= 0
integer Bala_RejillaN= 0
integer Bala_ArbolesN= 0
''')

cambia('''                call SaveInteger(Bala_Suelo, - 1, h, k)
''', '''                call SaveInteger(Bala_Suelo, - 1, h, k)
                set Bala_ArbolesN=Bala_ArbolesN + 1
''')


def cadena(cond, val, otro):
    lineas = []
    for i, (c, v) in enumerate(zip(cond, val)):
        lineas.append(f'        {"if" if i == 0 else "elseif"} {c} then\n            return {v}\n')
    return ''.join(lineas) + f'        endif\n        return {otro}\n'


def r(x):
    return f'{x:.4g}' if x != int(x) else f'{int(x)}.'


clase = cadena([f'r <= {r(c)}01' if c != int(c) else f'r <= {int(c)}.01' for c in CLASES],
               [str(4 ** k) for k in range(len(CLASES))], '0')
radio = cadena([f'pot == {4 ** k}' for k in range(len(CLASES))], [r(c) for c in CLASES], '0.')
cambia('''    function Bala_Clase takes real r returns integer
        if r == 6. then
            return 1
        elseif r == 16.2 then
            return 4
        elseif r == 18. then
            return 16
        elseif r == 30. then
            return 64
        endif
        return 0
    endfunction
''', '''    // v30b: el radio, redondeado hacia arriba a una de 13 clases (pot = 4^k); más de 128, sin tabla.
    function Bala_Clase takes real r returns integer
''' + clase + '''    endfunction

    function Bala_ClaseR takes integer pot returns real
''' + radio + '''    endfunction
''')

cambia('''        set v=LoadInteger(Bala_Rejilla, ix, iy)
        if v / 256 != Bala_Epoca then
            set v=Bala_Epoca * 256
        endif
        set q=( v - ( v / 256 ) * 256 ) / pot
        if q - ( q / 2 ) * 2 == 1 then
            set q=q / 2
            return q - ( q / 2 ) * 2 == 0
        endif
        set libre=Bala_Calcular(s__WorldBounds_minX + ix * 16 + 8. , s__WorldBounds_minY + iy * 16 + 8. , r)
        if libre then
            set v=v + pot
        else
            set v=v + 3 * pot
        endif
        call SaveInteger(Bala_Rejilla, ix, iy, v)
        return libre
''', '''        set v=LoadInteger(Bala_Rejilla, ix, iy)
        set q=v / pot
        if q - ( q / 2 ) * 2 == 1 then
            set q=q / 2
            return q - ( q / 2 ) * 2 == 0
        endif
        set libre=Bala_Calcular(s__WorldBounds_minX + ix * 16 + 8. , s__WorldBounds_minY + iy * 16 + 8. , Bala_ClaseR(pot))
        if v == 0 then
            set Bala_RejillaN=Bala_RejillaN + 1
            if ix < 8191 and not Bala_RColVista[ix] then
                set Bala_RColVista[ix]=true
                set Bala_RColLista[Bala_RColN]=ix
                set Bala_RColN=Bala_RColN + 1
            endif
        endif
        if libre then
            set v=v + pot
        else
            set v=v + 3 * pot
        endif
        call SaveInteger(Bala_Rejilla, ix, iy, v)
        if Bala_CeldasN + Bala_RejillaN > 150000 then
            call ExecuteFunc("Bala_SueloVaciar")
        endif
        return libre
''')

viejo_vaciar = '''    loop
        exitwhen i >= Bala_ColN
        call FlushChildHashtable(Bala_Suelo, Bala_ColLista[i])
        set Bala_ColVista[Bala_ColLista[i]] = false
        set i = i + 1
    endloop
    set Bala_ColN = 0
    set Bala_CeldasN = 0
endfunction
'''
assert src.count(viejo_vaciar) == 1
cambia(viejo_vaciar, viejo_vaciar[:-len('endfunction\n')] + '''    // v30b: también la rejilla y los tipos de árbol por handle.
    set i = 0
    loop
        exitwhen i >= Bala_RColN
        call FlushChildHashtable(Bala_Rejilla, Bala_RColLista[i])
        set Bala_RColVista[Bala_RColLista[i]] = false
        set i = i + 1
    endloop
    call FlushChildHashtable(Bala_Suelo, - 1)
    set Bala_RColN = 0
    set Bala_RejillaN = 0
    set Bala_ArbolesN = 0
endfunction
''')

if PRUEBA:
    cambia('''function Etapa_Montar takes nothing returns nothing
''', '''// v30b-prueba: casillas de las dos tablas cada 5 s (mensaje de 3 s y registro).
function Bala_Aviso takes nothing returns nothing
    local string s = "suelo " + I2S(Bala_CeldasN) + "  rejilla " + I2S(Bala_RejillaN) + "  \xe1rboles " + I2S(Bala_ArbolesN)
    call DisplayTimedTextToPlayer(GetLocalPlayer(), 0., 0., 3., "|cffffcc00Tabla de balas:|r " + s)
    call Reg("tabla " + s)
endfunction

function Bala_AvisoIniciar takes nothing returns nothing
    call TimerStart(CreateTimer(), 5., true, function Bala_Aviso)
endfunction

function Etapa_Montar takes nothing returns nothing
''')
    cambia('call PreloadGenEnd("lat\\\\v30a-1.txt")', 'call PreloadGenEnd("lat\\\\v30b-1.txt")')
    cambia('    call Reg("inicio v30a-prueba")\n',
           '    call Reg("inicio v30b-prueba")\n    call ExecuteFunc("Bala_AvisoIniciar")\n')

assert 'Bala_Epoca' not in src.split('integer Bala_Epoca= 1\n', 1)[1]
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v30b listo', 'prueba' if PRUEBA else 'normal')
