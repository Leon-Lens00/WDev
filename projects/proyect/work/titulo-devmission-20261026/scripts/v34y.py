#!/usr/bin/env python3
"""v34y (09/12/2026), sobre v34x (y v34x-8). Leon (captura de v34x): «agrega alcance, velocidad y daño del ataque
normal a mejorar, que no sea tanto ... cadencia también, podrían ser 3 niveles máximo en cada una ... en defensa sería
sólo armadura, agrega el resto»; «ajusta la profundidad de los elementos que se ven cubiertos o grises»; «agregaríamos
página también para no saturar».
- Mejoras nuevas (Tnd_N 14 -> 21; Tnd_Niv e iconos por jugador de 16 en 16 -> de 32 en 32): 14 Daño (+5 %), 15
  Cadencia (+5 %), 16 Alcance (+10 %), 17 Velocidad de bala (+15 %), las cuatro 3 niveles y en todas las armas;
  18 Armadura (+2, 5 niveles), 19 Botín (+10 % del oro de bajas, jefes y mapas, 3 niveles), 20 Impulso extra (+1
  carga de dash, 2 niveles). Cargador no: desde v33o no hay munición ni sobrecarga.
- Dos páginas con pestañas abajo a la izquierda: 1 «PODERES Y ARMA» (Habilidades, Agregados, Ataque normal) y 2
  «PARÁMETROS» (Vida y defensa, Movimiento, Combate y fortuna). Un panel por página ('utP0', 'utP1').
- Iconos con el dummy opaco 'utI0' (TndIcono.mdl): los marcos del panel ya no se dibujan encima.
- Placas de clic por hueco (fila, columna), con la mejora según la página (Tnd_SlotM); pestañas con TndHitP.
Uso: v34y.py ENTRADA_V34X.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v34x:' in src and 'v34y:' not in src and len(sys.argv) == 3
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


def nueva(nombre, texto):
    global src
    f = funcion(nombre)
    src = src.replace(f, U(texto.lstrip('\n')))


# --- globales y paso por jugador ---
cambia('integer Tnd_N = 14\n', 'integer Tnd_N = 21\n')
cambia('unit array Tnd_Ico\n', 'unit array Tnd_Ico\n// v34y: páginas de la tienda.\ninteger array Tnd_Pag\ninteger array '
       'Tnd_SlotM\ninteger array Tnd_PagV\ninteger array Tnd_Slot\nunit array Tnd_Panel1\n')
n16 = src.count('Tnd_Niv[p * 16 + ') + src.count('Tnd_Ico[p * 16 + ')
assert n16 >= 15, n16
src = src.replace('Tnd_Niv[p * 16 + ', 'Tnd_Niv[p * 32 + ').replace('Tnd_Ico[p * 16 + ', 'Tnd_Ico[p * 32 + ')
cambia('Tnd_Niv[p*16+m]: 0-3 Q W E R (1-5), 4 Carga, 5 Ráfaga, 6-13 parámetros del héroe.',
       'Tnd_Niv[p*32+m] (v34y; antes p*16): 0-3 Q W E R (1-5), 4 Carga, 5 Ráfaga, 6-13 parámetros del héroe, 14-17 '
       'ataque normal, 18 Armadura, 19 Botín, 20 Impulso extra.')

# --- núcleo ---
ed('Tnd_Precio', [('    endif\n    return 150 * (n + 1)\n',
                   '    elseif m >= 14 and m <= 17 then\n        return 200 * (n + 1)\n    elseif m == 19 then\n'
                   '        return 200 * (n + 1)\n    elseif m == 20 then\n        return 400 * (n + 1)\n    endif\n'
                   '    return 150 * (n + 1)\n')])
src = src.replace(funcion('Tnd_OroBaja'), U('''// v34y: oro que gana p con Botín (+10 % por nivel).
function Tnd_OroB takes integer p, integer n returns integer
    local integer v = n + n * Tnd_Niv[p * 32 + 19] / 10
    call Tnd_Oro(p, v)
    return v
endfunction

''') + funcion('Tnd_OroBaja'))
ed('Tnd_OroBaja', [('call Tnd_Oro(p, 150)', 'call Tnd_OroB(p, 150)'), ('call Tnd_Oro(k, 15)', 'call Tnd_OroB(k, 15)'),
                   ('call Tnd_Oro(k, 2)', 'call Tnd_OroB(k, 2)')])
ed('Tnd_Mapa', [('    call Tnd_Oro(Tnd_JP, 300)\n    call Chat_Aviso(Player(Tnd_JP), 10., "|cffffcc00+300 de oro|r',
                 '    local integer v = Tnd_OroB(Tnd_JP, 300)\n    call Chat_Aviso(Player(Tnd_JP), 10., "|cffffcc00+" + '
                 'I2S(v) + " de oro|r')])
ed('Tnd_Txt', [('    endif\n    return "dash: -10 % de recarga y +10 % de distancia"\n',
                '''    elseif m == 14 then
        return "+5 % de daño del ataque normal"
    elseif m == 15 then
        return "+5 % de cadencia del ataque normal"
    elseif m == 16 then
        return "+10 % de alcance del ataque normal"
    elseif m == 17 then
        return "+15 % de velocidad de la bala"
    elseif m == 18 then
        return "+2 de armadura"
    elseif m == 19 then
        return "+10 % del oro de bajas, jefes y mapas"
    elseif m == 20 then
        return "+1 carga de dash"
    endif
    return "dash: -10 % de recarga y +10 % de distancia"
''')])
ed('Tnd_Aplicar', [('    local integer e\n', '    local integer e\n    local integer i\n'),
                   ('''        set Dash_DistB[p] = RMinBJ(0.6, Dash_DistB[p] + 0.1)
    endif
''', '''        set Dash_DistB[p] = RMinBJ(0.6, Dash_DistB[p] + 0.1)
    elseif m >= 14 and m <= 17 then
        // v34y: ataque normal, en todas las armas (p * 7 + categoría).
        set e = 0
        loop
            exitwhen e > 6
            set i = p * 7 + e
            if m == 14 then
                set Arm_Calibre[i] = Arm_Calibre[i] + 0.05
            elseif m == 15 then
                set Arm_BCad[i] = Arm_BCad[i] + 0.05
            elseif m == 16 then
                set Arm_BAlc[i] = Arm_BAlc[i] + 0.1
            else
                set Arm_BVel[i] = Arm_BVel[i] + 0.15
            endif
            set e = e + 1
        endloop
    elseif m == 18 then
        call BM_Add(u, 0, 2)
        set Her_CArm[p] = Her_CArm[p] + 2
    elseif m == 20 then
        set Dash_Extra[p] = IMinBJ(2, Dash_Extra[p] + 1)
    endif
''')])
ed('Tnd_Init', [('''    set Tnd_TexF[13] = 'DC0M'
''', '''    set Tnd_TexF[13] = 'DC0M'
    // v34y: ataque normal, Armadura, Botín e Impulso extra.
    set Tnd_Nom[14] = "Daño"
    set Tnd_Nom[15] = "Cadencia"
    set Tnd_Nom[16] = "Alcance"
    set Tnd_Nom[17] = "Velocidad de bala"
    set Tnd_Nom[18] = "Armadura"
    set Tnd_Nom[19] = "Botín"
    set Tnd_Nom[20] = "Impulso extra"
    set Tnd_Max[14] = 3
    set Tnd_Max[15] = 3
    set Tnd_Max[16] = 3
    set Tnd_Max[17] = 3
    set Tnd_Max[18] = 5
    set Tnd_Max[19] = 3
    set Tnd_Max[20] = 2
    set Tnd_TexF[14] = 'DC0R'
    set Tnd_TexF[15] = 'DME8'
    set Tnd_TexF[16] = 'DC0H'
    set Tnd_TexF[17] = 'DY0A'
    set Tnd_TexF[18] = 'DY0W'
    set Tnd_TexF[19] = 'DC0G'
    set Tnd_TexF[20] = 'DC0K'
'''), ('''    // v34w: posiciones de los iconos (scripts/tienda_v34w.py): Q W E R, Carga y Ráfaga, parámetros.
    set k = 0
    loop
        exitwhen k >= Tnd_N
        if k <= 3 then
            set Tnd_Fila[k] = 0
            set Tnd_PX[k] = 170. + 118. * k
        elseif k <= 5 then
            set Tnd_Fila[k] = 1
            set Tnd_PX[k] = 170. + 118. * (k - 4)
        else
            set Tnd_Fila[k] = 2
            set Tnd_PX[k] = 170. + 118. * (k - 6)
        endif
        set Tnd_PY[k] = 285. + 175. * Tnd_Fila[k]
        set k = k + 1
    endloop
''', '''    // v34y: páginas (scripts/tienda_v34y.py). 1: Q W E R | Carga, Ráfaga | Daño, Cadencia, Alcance, Velocidad.
    // 2: Vitalidad, Regeneración, Armadura, Evasión, Sed de sangre | Zancada, Dash, Impulso extra | Filo, Golpe de
    // suerte, Botín.
    set k = 0
    loop
        exitwhen k >= 48
        set Tnd_SlotM[k] = -1
        set k = k + 1
    endloop
    call Tnd_Hueco(0, 0, 0, 0)
    call Tnd_Hueco(1, 0, 0, 1)
    call Tnd_Hueco(2, 0, 0, 2)
    call Tnd_Hueco(3, 0, 0, 3)
    call Tnd_Hueco(4, 0, 1, 0)
    call Tnd_Hueco(5, 0, 1, 1)
    call Tnd_Hueco(14, 0, 2, 0)
    call Tnd_Hueco(15, 0, 2, 1)
    call Tnd_Hueco(16, 0, 2, 2)
    call Tnd_Hueco(17, 0, 2, 3)
    call Tnd_Hueco(6, 1, 0, 0)
    call Tnd_Hueco(11, 1, 0, 1)
    call Tnd_Hueco(18, 1, 0, 2)
    call Tnd_Hueco(10, 1, 0, 3)
    call Tnd_Hueco(12, 1, 0, 4)
    call Tnd_Hueco(8, 1, 1, 0)
    call Tnd_Hueco(13, 1, 1, 1)
    call Tnd_Hueco(20, 1, 1, 2)
    call Tnd_Hueco(7, 1, 2, 0)
    call Tnd_Hueco(9, 1, 2, 1)
    call Tnd_Hueco(19, 1, 2, 2)
''')])
f = funcion('Tnd_Init')
src = src.replace(f, U('''// v34y: la mejora m va en la página pag, fila y columna j (Tnd_Slot: su orden en la página, para su texttag).
function Tnd_Hueco takes integer m, integer pag, integer fila, integer j returns nothing
    local integer k = 0
    local integer n = 0
    set Tnd_Pag[m] = pag
    set Tnd_Fila[m] = fila
    set Tnd_PX[m] = 170. + 118. * j
    set Tnd_PY[m] = 285. + 175. * fila
    set Tnd_SlotM[pag * 24 + fila * 8 + j] = m
    loop
        exitwhen k >= 24
        if Tnd_SlotM[pag * 24 + k] >= 0 then
            set Tnd_Slot[Tnd_SlotM[pag * 24 + k]] = n
            set n = n + 1
        endif
        set k = k + 1
    endloop
endfunction

''') + f)

# --- interfaz ---
ed('Tnd_Icono', [("Title_Pic('uidb',", "Title_Pic('utI0',")])
ed('Tnd_Pintar', [('''        call Tnd_Fijar(1, "|cffd9edffHABILIDADES|r", 0.016, 110., 196., false)
        call Tnd_Fijar(2, "|cffd9edffAGREGADOS|r", 0.016, 110., 371., false)
        call Tnd_Fijar(3, "|cffd9edffVIDA Y PARÁMETROS|r", 0.016, 110., 546., false)
        set k = 0
        loop
            exitwhen k >= Tnd_N
''', '''        if Tnd_PagV[p] == 0 then
            call Tnd_Fijar(1, "|cffd9edffHABILIDADES|r", 0.016, 110., 196., false)
            call Tnd_Fijar(2, "|cffd9edffAGREGADOS|r", 0.016, 110., 371., false)
            call Tnd_Fijar(3, "|cffd9edffATAQUE NORMAL|r", 0.016, 110., 546., false)
            call Tnd_Fijar(29, "|cffffe9a0PODERES Y ARMA|r", 0.016, 235., 723., true)
            call Tnd_Fijar(30, "|cff9aa8b8PARÁMETROS|r", 0.016, 480., 723., true)
        else
            call Tnd_Fijar(1, "|cffd9edffVIDA Y DEFENSA|r", 0.016, 110., 196., false)
            call Tnd_Fijar(2, "|cffd9edffMOVIMIENTO|r", 0.016, 110., 371., false)
            call Tnd_Fijar(3, "|cffd9edffCOMBATE Y FORTUNA|r", 0.016, 110., 546., false)
            call Tnd_Fijar(29, "|cff9aa8b8PODERES Y ARMA|r", 0.016, 235., 723., true)
            call Tnd_Fijar(30, "|cffffe9a0PARÁMETROS|r", 0.016, 480., 723., true)
        endif
        set k = 4
        loop
            exitwhen k > 17
            call Tnd_Fijar(k, "", 0.013, 961., 432., true)
            set k = k + 1
        endloop
        set k = 0
        loop
            exitwhen k >= Tnd_N
            if Tnd_Pag[k] == Tnd_PagV[p] then
'''), ('''            call Tnd_Fijar(4 + k, s, 0.013, Tnd_PX[k], Tnd_PY[k] + 52., true)
            set k = k + 1
''', '''            call Tnd_Fijar(4 + Tnd_Slot[k], s, 0.013, Tnd_PX[k], Tnd_PY[k] + 52., true)
            endif
            set k = k + 1
'''), ('''            exitwhen i > 28
''', '''            exitwhen i > 30
''')])
# El cuerpo del bucle de niveles queda un nivel más adentro.
f = funcion('Tnd_Pintar')
a = f.index(U('            if Tnd_Pag[k] == Tnd_PagV[p] then\n')) + len(U('            if Tnd_Pag[k] == Tnd_PagV[p] then\n'))
b = f.index(U('            call Tnd_Fijar(4 + Tnd_Slot[k]'))
f2 = f[:a] + ''.join('    ' + l + '\n' for l in f[a:b].rstrip('\n').split('\n')) + '    ' + f[b:]
src = src.replace(f, f2)

nueva('Tnd_Crear', '''
function Tnd_Crear takes integer p returns nothing
    local integer m = 0
    if Tnd_Panel[p] != null then
        return
    endif
    set Tnd_Panel[p] = Tnd_Modelo('utP0', 300., p)
    set Tnd_Panel1[p] = Tnd_Modelo('utP1', 300., p)
    loop
        exitwhen m >= Tnd_N
        set Tnd_Ico[p * 32 + m] = Tnd_Icono(p, Tnd_PX[m], Tnd_PY[m], 84., Tnd_Tex(p, m))
        set m = m + 1
    endloop
    set Tnd_Grande[p] = Tnd_Icono(p, 1370., 300., 140., Tnd_Tex(p, Tnd_Sel[p]))
    set Tnd_Marca[p] = Tnd_Modelo('utM0', 196., p)
endfunction
''')
nueva('Tnd_Ver', '''
// v34y: sólo el panel y los iconos de la página abierta; el marco, si el elegido está en ella.
function Tnd_Ver takes integer p, boolean on returns nothing
    local integer m = 0
    local real s = (0.544 / 718.18930543) * 300.
    local real s0 = 0.
    local real s1 = 0.
    if Tnd_Panel[p] == null then
        return
    endif
    if on and Tnd_PagV[p] == 0 then
        set s0 = s
    elseif on then
        set s1 = s
    endif
    call Esc_Pon(Tnd_Panel[p], s0, s0, s0)
    call Esc_Pon(Tnd_Panel1[p], s1, s1, s1)
    set s = 0.
    if on and Tnd_Pag[Tnd_Sel[p]] == Tnd_PagV[p] then
        set s = (0.544 / 718.18930543) * 196.
    endif
    call Esc_Pon(Tnd_Marca[p], s, s, s)
    loop
        exitwhen m >= Tnd_N
        call Title_Show(Tnd_Ico[p * 32 + m], on and Tnd_Pag[m] == Tnd_PagV[p])
        set m = m + 1
    endloop
    call Title_Show(Tnd_Grande[p], on)
endfunction
''')
ed('Tnd_Hit', [('''    elseif k >= 0 and k < Tnd_N and k != Tnd_Sel[p] then
''', '''    elseif k == 30 or k == 31 then
        if Tnd_PagV[p] != k - 30 then
            set Tnd_PagV[p] = k - 30
            set Tnd_Sel[p] = Tnd_SlotM[Tnd_PagV[p] * 24]
            call UI_Click(p)
            call Sel_Mover(Tnd_Marca[p], Tnd_PX[Tnd_Sel[p]], Tnd_PY[Tnd_Sel[p]], 196.)
            call Tnd_GrandePon(p, Tnd_Sel[p])
            call Tnd_Ver(p, true)
            call Tnd_Pintar(p)
        endif
        return
    endif
    if k >= 100 then
        set k = Tnd_SlotM[Tnd_PagV[p] * 24 + k - 100]
        if k < 0 then
            return
        endif
    endif
    if k >= 0 and k < Tnd_N and k != Tnd_Sel[p] then
''')])
nueva('Tnd_Pistas', '''
// Una vez por jugador (los trackables no se pueden quitar). v34y: una placa por hueco (fila, columna) usado en
// alguna página (clase 100 + fila * 8 + columna) y las dos pestañas (30 y 31).
function Tnd_Pistas takes nothing returns nothing
    local integer p = 0
    local integer k
    loop
        exitwhen p > 7
        if not Tnd_TrHecho[p] and GetPlayerController(Player(p)) == MAP_CONTROL_USER and GetPlayerSlotState(Player(p)) == PLAYER_SLOT_STATE_PLAYING then
            set Tnd_TrHecho[p] = true
            set k = 0
            loop
                exitwhen k >= 24
                if Tnd_SlotM[k] >= 0 or Tnd_SlotM[24 + k] >= 0 then
                    call Tnd_Track(p, "war3mapImported\\\\TndHitI" + I2S(k / 8) + ".mdx", 170. + 118. * ModuloInteger(k, 8), 100 + k)
                endif
                set k = k + 1
            endloop
            call Tnd_Track(p, "war3mapImported\\\\TndHitC.mdx", 1370., 20)
            call Tnd_Track(p, "war3mapImported\\\\TndHitB.mdx", 1760., 21)
            call Tnd_Track(p, "war3mapImported\\\\TndHitP.mdx", 235., 30)
            call Tnd_Track(p, "war3mapImported\\\\TndHitP.mdx", 480., 31)
        endif
        set p = p + 1
    endloop
endfunction
''')
ed('Tnd_MenuIni', [('        exitwhen i > 28\n', '        exitwhen i > 30\n')])
ed('Tnd_MenuCerrar', [('        exitwhen i > 28\n', '        exitwhen i > 30\n')])
ed('Tnd_MenuFin', [('            call Tnd_Quitar(Tnd_Panel[p])\n', '            call Tnd_Quitar(Tnd_Panel[p])\n            call Tnd_Quitar(Tnd_Panel1[p])\n'),
                   ('            set Tnd_Panel[p] = null\n', '            set Tnd_Panel[p] = null\n            set Tnd_Panel1[p] = null\n'),
                   ('        exitwhen p > 28\n', '        exitwhen p > 30\n')])
cambia('v34x: profundidad de la tienda e icono grande.',
       'v34x: profundidad de la tienda e icono grande. v34y: 21 mejoras en dos páginas, iconos opacos.')
assert 'v34y:' in src
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v34y: cambio de bytes', len(src) - len(Path(sys.argv[1]).read_bytes()))
