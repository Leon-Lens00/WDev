#!/usr/bin/env python3
"""v35a (09/12/2026), sobre v34z (y v34z-8). Leon (capturas de la tienda): profundidades (en ENEMIGOS la banda y las
pestañas apagadas), los cuadros de abajo no se podían pulsar donde estaba el cursor (pestaña ENEMIGOS sobre el
hexágono 7) y textos por centrar.
- Placas de clic de la tienda creadas antes que las de los escenarios (Tnd_PistasYa antes de Men_Pistas): la de los
  hexágonos (MenHitF, 150 × 130, y MenHitC 300 × 300), creada antes, se quedaba el clic donde se solapan. Hipótesis:
  gana la primera creada (la de la tienda estaba incluso más cerca). Con la tienda cerrada, clic y paso del ratón
  sobre una placa de la tienda van al hexágono que tiene debajo (Tnd_HexDe, por el centro de la placa).
- Pestañas en X 200/395/590 (190 de ancho, placa 180).
- Centrado: Tnd_Ancho estima el ancho (mayúsculas 0,66, espacio 0,35, resto 0,47 del tamaño; tildes 0,6) en lugar de
  0,43 por letra (las mayúsculas salían ~20 px a la derecha). Descripción del cuadro derecho centrada.
- ENEMIGOS: título y recuento en dos textos (no se parte la línea); «NUEVA» sobre las cartas nuevas del mapa en lugar
  de la lista de abajo.
Uso: v35a.py ENTRADA_V34Z.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v34z:' in src and 'v35a:' not in src and len(sys.argv) == 3
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


def funcion(nombre):
    m = re.search(r'\n( *)function ' + nombre + r' takes [^\n]*\n.*?\n\1endfunction\n', src, re.S)
    assert m and len(re.findall(r'\n *function ' + nombre + ' takes', src)) == 1, nombre
    return m.group(0)[1:]


def ed(nombre, pares):
    global src
    f = funcion(nombre)
    f2 = f
    for viejo, nuevo, *n in pares:
        assert f2.count(U(viejo)) == (n[0] if n else 1), (nombre, f2.count(U(viejo)), viejo[:80])
        f2 = f2.replace(U(viejo), U(nuevo))
    src = src.replace(f, f2)


def antes(nombre, texto):
    global src
    f = funcion(nombre)
    src = src.replace(f, U(texto.lstrip('\n')) + '\n' + f)


cambia('integer array Tnd_GM\n', '''integer array Tnd_GM
// v35a: hexágono bajo una placa de la tienda (clic/paso con la tienda cerrada).
integer Men_FwdC = -1
trigger Tnd_EncT = null
''')
# Pestañas.
for a, b in (('235.', '200.'), ('480.', '395.'), ('725.', '590.')):
    cambia(', 0.016, %s, 723., true)' % a, ', 0.016, %s, 723., true)' % b, 3 if a != '725.' else 2)
cambia('call Tnd_Track(p, "war3mapImported\\\\TndHitP.mdx", 235., 30)', 'call Tnd_Track(p, "war3mapImported\\\\TndHitP.mdx", 200., 30)')
cambia('call Tnd_Track(p, "war3mapImported\\\\TndHitP.mdx", 480., 31)', 'call Tnd_Track(p, "war3mapImported\\\\TndHitP.mdx", 395., 31)')
cambia('call Tnd_Track(p, "war3mapImported\\\\TndHitP.mdx", 725., 32)', 'call Tnd_Track(p, "war3mapImported\\\\TndHitP.mdx", 590., 32)')

# Centrado.
antes('Tnd_Fijar', '''
// v35a: ancho estimado en unidades del tamaño del texto (sin códigos de color).
function Tnd_Ancho takes string s returns real
    local integer i = 0
    local integer l = StringLength(s)
    local real w = 0.
    local string c
    local string t = SubString("Á", 0, 1)
    loop
        exitwhen i >= l
        set c = SubString(s, i, i + 1)
        if c == "|" and SubString(s, i + 1, i + 2) == "c" then
            set i = i + 10
        elseif c == "|" and SubString(s, i + 1, i + 2) == "r" then
            set i = i + 2
        elseif c == t then
            set w = w + 0.6
            set i = i + 2
        else
            if c == " " then
                set w = w + 0.35
            elseif c != StringCase(c, false) then
                set w = w + 0.66
            else
                set w = w + 0.47
            endif
            set i = i + 1
        endif
    endloop
    return w
endfunction
''')
ed('Tnd_Fijar', [('set w = Tnd_Largo(s) * 0.43 * size * 1080.', 'set w = Tnd_Ancho(s) * size * 1080.')])
ed('Tnd_Pintar', [('call Tnd_Fijar(21 + i, s, 0.0145, 1152., 455. + 27. * i, false)',
                   'call Tnd_Fijar(21 + i, s, 0.0145, 1370., 455. + 27. * i, true)')])

# ENEMIGOS: título, recuento y NUEVA.
ed('Tnd_PintarE', [('''    call Tnd_Fijar(1, "|cffd9edffMEJORAS DE LOS ENEMIGOS|r  |cff9aa8b8(" + I2S(Evo_PN) + " de 36, nivel " + I2S(t) + " de 7; sube cada 2 mapas)|r", 0.016, 110., 196., false)
    set k = IMaxBJ(0, Evo_PN - Evo_UltN)
    loop
        exitwhen k >= Evo_PN
        if s != "" then
            set s = s + ", "
        endif
        set s = s + Evo_Nom[Evo_Perm[k]]
        set k = k + 1
    endloop
    if s == "" then
        call Tnd_Fijar(2, "", 0.015, 110., 692., false)
    else
        call Tnd_Fijar(2, "|cffffcc00Nuevas en este mapa:|r " + s, 0.015, 110., 692., false)
    endif
    call Tnd_Fijar(3, "", 0.016, 961., 432., true)
    set k = 4
    loop
        exitwhen k > 17
        call Tnd_Fijar(k, "", 0.013, 961., 432., true)
        set k = k + 1
    endloop
''', '''    call Tnd_Fijar(1, "|cffd9edffMEJORAS DE LOS ENEMIGOS|r", 0.016, 110., 196., false)
    call Tnd_Fijar(2, "|cff9aa8b8" + I2S(Evo_PN) + " de 36   ·   nivel " + I2S(t) + " de 7   ·   sube cada 2 mapas|r", 0.014, 440., 198., false)
    call Tnd_Fijar(3, "", 0.016, 961., 432., true)
    // «NUEVA» sobre las cartas que entraron en este mapa (textos 4..17).
    set k = 4
    loop
        exitwhen k > 17
        call Tnd_Fijar(k, "", 0.011, 961., 432., true)
        set k = k + 1
    endloop
    set k = IMaxBJ(0, Evo_PN - Evo_UltN)
    loop
        exitwhen k >= Evo_PN or k - (Evo_PN - Evo_UltN) > 13
        call Tnd_Fijar(4 + k - (Evo_PN - Evo_UltN), "|cffffcc00NUEVA|r", 0.011, Tnd_EX(k), Tnd_EY(k) + 26., true)
        set k = k + 1
    endloop
''')])

# Hexágono bajo una placa de la tienda.
antes('Tnd_Hit', '''
// v35a: hexágono (0..11, 12 el centro) que tiene debajo el centro de la placa k de la tienda; -1 si ninguno.
function Tnd_HexDe takes integer k returns integer
    local real x
    local real y
    local integer c = 0
    if k == 20 then
        set x = 1370.
        set y = 700.
    elseif k >= 30 and k <= 32 then
        set x = 200. + 195. * (k - 30)
        set y = 735.
    elseif k >= 100 and k < 200 then
        set x = 170. + 118. * ModuloInteger(k - 100, 8)
        set y = 285. + 175. * ((k - 100) / 8)
    elseif k >= 200 then
        set x = Tnd_EX(k - 200)
        set y = Tnd_EY(k - 200)
    else
        return -1
    endif
    loop
        exitwhen c > 11
        if RAbsBJ(x - Men_PX[c]) <= 75. and RAbsBJ(y - Men_PY[c]) <= 65. then
            return c
        endif
        set c = c + 1
    endloop
    if RAbsBJ(x - 961.) <= 150. and RAbsBJ(y - 428.) <= 150. then
        return 12
    endif
    return -1
endfunction
''')
ed('Tnd_Hit', [('''    if not Tnd_Ab[p] then
        return
    endif
''', '''    if not Tnd_Ab[p] then
        // v35a: con la tienda cerrada, la placa vale por el hexágono que tiene debajo.
        if p == Men_Host then
            set Men_FwdC = Tnd_HexDe(k)
            if Men_FwdC >= 0 then
                call ExecuteFunc("Men_ClicF")
            endif
        endif
        return
    endif
''')])
antes('Tnd_MenuIni', '''
function Tnd_Encima takes nothing returns nothing
    local integer h = GetHandleId(GetTriggeringTrackable())
    local integer k = LoadInteger(Tnd_HT, h, 0)
    local integer p = LoadInteger(Tnd_HT, h, 1)
    if Men_On and p == Men_Host and not Tnd_Ab[p] and k != 21 then
        set Men_FwdC = Tnd_HexDe(k)
        if Men_FwdC >= 0 then
            call ExecuteFunc("Men_EncimaF")
        endif
    endif
endfunction

function Tnd_Datos takes nothing returns nothing
    if Tnd_HT == null then
        set Tnd_HT = InitHashtable()
        set Tnd_HitT = CreateTrigger()
        call TriggerAddAction(Tnd_HitT, function Tnd_Hit)
        set Tnd_EncT = CreateTrigger()
        call TriggerAddAction(Tnd_EncT, function Tnd_Encima)
    endif
endfunction

// v35a: placas de la tienda antes que las de los hexágonos (Men_Pistas).
function Tnd_PistasYa takes nothing returns nothing
    call Tnd_Datos()
    call Tnd_Pistas()
endfunction
''')
ed('Tnd_MenuIni', [('''    if Tnd_HT == null then
        set Tnd_HT = InitHashtable()
        set Tnd_HitT = CreateTrigger()
        call TriggerAddAction(Tnd_HitT, function Tnd_Hit)
    endif
''', '''    call Tnd_Datos()
''')])
ed('Tnd_Track', [('''    call TriggerRegisterTrackableHitEvent(Tnd_HitT, t)
''', '''    call TriggerRegisterTrackableHitEvent(Tnd_HitT, t)
    call TriggerRegisterTrackableTrackEvent(Tnd_EncT, t)
''')])
cambia('''    call Men_Efecto()
    call Men_Pistas()
    call Men_Textos()
''', '''    call Men_Efecto()
    call Tnd_PistasYa()
    call Men_Pistas()
    call Men_Textos()
''')
# Men_Clic / Men_Encima por número.
ed('Men_Clic', [('''function Men_Clic takes nothing returns nothing
    local integer c = LoadInteger(Men_HT, GetHandleId(GetTriggeringTrackable()), 0)
''', '''function Men_ClicK takes integer c returns nothing
''')])
ed('Men_Encima', [('''function Men_Encima takes nothing returns nothing
    local integer c = LoadInteger(Men_HT, GetHandleId(GetTriggeringTrackable()), 0)
''', '''function Men_EncimaK takes integer c returns nothing
''')])
src = src.replace(funcion('Men_ClicK'), funcion('Men_ClicK') + U('''
function Men_Clic takes nothing returns nothing
    call Men_ClicK(LoadInteger(Men_HT, GetHandleId(GetTriggeringTrackable()), 0))
endfunction

function Men_ClicF takes nothing returns nothing
    call Men_ClicK(Men_FwdC)
endfunction
'''))
src = src.replace(funcion('Men_EncimaK'), funcion('Men_EncimaK') + U('''
function Men_Encima takes nothing returns nothing
    call Men_EncimaK(LoadInteger(Men_HT, GetHandleId(GetTriggeringTrackable()), 0))
endfunction

function Men_EncimaF takes nothing returns nothing
    call Men_EncimaK(Men_FwdC)
endfunction
'''))
cambia('v34z: enemigos permanentes, oro y requisitos.', 'v34z: enemigos permanentes, oro y requisitos. v35a: clics, centrado.')
assert 'v35a:' in src
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v35a: cambio de bytes', len(src) - len(Path(sys.argv[1]).read_bytes()))
