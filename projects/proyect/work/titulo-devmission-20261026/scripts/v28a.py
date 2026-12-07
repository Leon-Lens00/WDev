#!/usr/bin/env python3
"""v28a (30/11/2026), sobre v27z. Arreglos del Fénix tras la prueba de Leon.

Leon: "la R esta chocando con la tecla de la Q, otro el huevo sale a un costado de lo que es el centro, segundo el dota
1 va al centro y lleva algo de altura tambien, la W la habilidad que cambie de icono para cuando entra en modo lanzar
los proyectiles, adicional cuando terminaraba o desaparecian los misiles que rotan de la W aun se podian lanzar, y creo
bug cuando el personaje moria con eso activado".
- Órdenes (objetos_v28a.py): los 5 puentes compartían "blizzard"; ahora uno por botón, como Tauren. Icono de lanzar.
- Sol de la R: se coloca con SetUnitX/Y en el punto exacto y a 150 de altura; los 4 rayos salen de su centro (+300).
- Botón W: Fnx_Tick cuenta los espíritus vivos de cada jugador y, si no coincide con Fnx_Esp (o se pidió), ajusta
  AFq2/AFq5 fuera del evento de la técnica. Fnx_W y Fnx_WLanzar ya no lo cambian dentro de su propio lanzamiento.
Uso: v28a.py ENTRADA_V27Z.j SALIDA.j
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


def funcion(nombre):
    m = re.search(r'^( *)function ' + re.escape(nombre) + r' takes[^\n]*\n', src, re.M)
    assert m, nombre
    fin = src.index('\n' + m.group(1) + 'endfunction\n', m.end()) + len(m.group(1)) + len('endfunction\n') + 1
    return src[m.start():fin]


def cambia_en(nombre, viejo, nuevo, veces=1):
    global src
    f = funcion(nombre)
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(f) == 1 and f.count(viejo) == veces, (nombre, f.count(viejo), viejo[:120])
    src = src.replace(f, f.replace(viejo, nuevo))


assert 'Fnx_Fuego' in src and 'Fnx_BotPend' not in src

cambia('\ninteger array Fnx_Esp\n', '\ninteger array Fnx_Esp\n// v28a: cuenta de espíritus en el paso y botón W pendiente.\n'
       'integer array Fnx_EspN\nboolean array Fnx_BotPend\n')

# --- sol de la R en el punto exacto y en el aire ---
cambia_en('Fnx_Huevo', '''    set Fnx_U[i] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'hFe1', x, y, 270.)
''', '''    set Fnx_U[i] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'hFe1', x, y, 270.)
    // v28a: en el centro exacto y a 150 de altura, como el sol de DotA.
    call SetUnitX(Fnx_U[i], x)
    call SetUnitY(Fnx_U[i], y)
    call SetUnitFlyHeight(Fnx_U[i], 150., 0.)
''')
cambia_en('Fnx_Huevo', '''    set Fnx_E[i] = AddSpecialEffectTarget(''', '''    call SetUnitX(Fnx_U2[i], x)
    call SetUnitY(Fnx_U2[i], y)
    set Fnx_E[i] = AddSpecialEffectTarget(''')
cambia_en('Fnx_PasoHuevo', '    local real z = Cop_Z(x, y) + 170.\n', '    local real z = Cop_Z(x, y) + 300.\n')

# --- botón W fuera del evento y según los espíritus que quedan ---
cambia_en('Fnx_W', '    call Fnx_WBoton(p)\n', '    set Fnx_BotPend[p] = true\n')
cambia_en('Fnx_WLanzar', '    call Fnx_WBoton(p)\n', '    set Fnx_BotPend[p] = true\n')
cambia_en('Fnx_Tick', '''    set Cop_Fac = 1.
    set Cop_AFac = 1.
    call Cop_Arrancar()
''', '''    // v28a: el botón W sigue a los espíritus vivos (cuenta real, fuera del evento de la técnica).
    set t = 0
    loop
        exitwhen t >= 8
        set Fnx_EspN[t] = 0
        set t = t + 1
    endloop
    set i = 0
    loop
        exitwhen i >= Fnx_Cnt
        if Fnx_T[i] == 5 and Fnx_P[i] >= 0 and Fnx_P[i] < 8 then
            set Fnx_EspN[Fnx_P[i]] = Fnx_EspN[Fnx_P[i]] + 1
        endif
        set i = i + 1
    endloop
    set t = 0
    loop
        exitwhen t >= 8
        if Fnx_EspN[t] != Fnx_Esp[t] or Fnx_BotPend[t] then
            set Fnx_Esp[t] = Fnx_EspN[t]
            set Fnx_BotPend[t] = false
            call Fnx_WBoton(t)
        endif
        set t = t + 1
    endloop
    set Cop_Fac = 1.
    set Cop_AFac = 1.
    call Cop_Arrancar()
''')
assert funcion('Fnx_WBoton') in src and src.index(U('function Fnx_WBoton')) < src.index(U('function Fnx_Tick'))
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v28a: j listo')
