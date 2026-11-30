#!/usr/bin/env python3
"""v23a (23/11/2026): Refrescar como botón; 5 cartas en las mejoras del héroe; Refrescar también en Armas.

Leon: "en las mejoras de habilidades esto agregalo de forma compacta en la esquina superior izquierda, como boton
pequenio pero algo largo por el espacio, y asi se aprovecha una carta mas de seleccion y esa que siempre sale, tambien
agregaremos esa para las armas para barabajar o refrescar".
- Botón Refrescar (pieza 'DS0A' 210 x 46 en (215, 150), trackable 53, texto "Refrescar (N)" con el texttag
  Cua_TCompra[0], que sólo usa la pantalla de inicio): visible en las cartas del héroe y en las de Armas; gris sin
  refrescos.
- Héroe: la quinta casilla deja de ser el refresco y es una carta más (Her_Cartas reparte 5; pasos guardados, pulls
  extra, puesta al día y manos compradas, de 4 a 5: HerC_H5C/Q/T como la quinta de Armas de v22v).
- Armas: ArmC_Refrescar reparte 5 cartas nuevas (en una mano comprada, con la calidad del pull, como HerC_AbrirA).
- Los dos refrescos comparten Her_Refrescos y cuestan 1 de suerte, como el de v18y.
Uso: v23a.py ENTRADA.j SALIDA.j [prueba]
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
prueba = len(sys.argv) > 3 and sys.argv[3] == 'prueba'
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:120])
    src = src.replace(viejo, nuevo)


def en(fn, viejo, nuevo, veces=1):
    """Cambia dentro del cuerpo de la función fn."""
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    i = src.index(f'function {fn} ')
    fin = src.index('\nendfunction', i) + 1
    cuerpo = src[i:fin]
    assert cuerpo.count(viejo) == veces, (fn, cuerpo.count(viejo), viejo[:120])
    src = src[:i] + cuerpo.replace(viejo, nuevo) + src[fin:]


# Globales.
cambia('integer array HerC_A5T\n', 'integer array HerC_A5T\n'
       '// v23a: quinta carta de la mano del héroe de cada pull de la cola (p * 8 + i).\n'
       'integer array HerC_H5C\ninteger array HerC_H5Q\ninteger array HerC_H5T\n'
       '// v23a: botón Refrescar de las pantallas de cartas.\nunit Cua_RefBt = null\n')

# 1) Reparto del héroe: 5 cartas.
en('Her_Cartas', '        exitwhen i > 3\n        // v22r', '        exitwhen i > 4\n        // v22r')
en('Her_Cartas', '''    set i = 0
    loop
        exitwhen i > 3
        if Her_Cal[k + i] >= 2''', '''    set i = 0
    loop
        exitwhen i > 4
        if Her_Cal[k + i] >= 2''')
en('Her_CartasExtra', '        exitwhen i > 3\n', '        exitwhen i > 4\n')
en('HerC_Mano', '        exitwhen i > 3\n', '        exitwhen i > 4\n')
en('Her_AlDia', '        exitwhen i > 3\n', '        exitwhen i > 4\n')
cambia('    return Cua_HCand[k] == x or Cua_HCand[k + 1] == x or Cua_HCand[k + 2] == x or Cua_HCand[k + 3] == x\n',
       '    return Cua_HCand[k] == x or Cua_HCand[k + 1] == x or Cua_HCand[k + 2] == x or Cua_HCand[k + 3] == x or Cua_HCand[k + 4] == x\n')
# Pasos guardados (Her_Sortear).
en('Her_Sortear', '                        exitwhen h > 3\n', '                        exitwhen h > 4\n')
en('Her_Sortear', '                    exitwhen h > 3\n', '                    exitwhen h > 4\n')
en('Her_Sortear', 'lc[m * 4 + h]', 'lc[m * 5 + h]')
en('Her_Sortear', 'lq[m * 4 + h]', 'lq[m * 5 + h]')
en('Her_Sortear', 'lt[m * 4 + h]', 'lt[m * 5 + h]')
en('Her_Sortear', 'lc[j * 4 + h]', 'lc[j * 5 + h]')
en('Her_Sortear', 'lq[j * 4 + h]', 'lq[j * 5 + h]')
en('Her_Sortear', 'lt[j * 4 + h]', 'lt[j * 5 + h]')
# Manos compradas del héroe: quinta carta.
en('HerC_Quitar', '        set HerC_A5T[a] = HerC_A5T[a + 1]\n', '        set HerC_A5T[a] = HerC_A5T[a + 1]\n'
   '        set HerC_H5C[a] = HerC_H5C[a + 1]\n        set HerC_H5Q[a] = HerC_H5Q[a + 1]\n        set HerC_H5T[a] = HerC_H5T[a + 1]\n')
en('HerC_AbrirH', '''            set Her_Tipo[k + c] = HerC_HT[b + c]
            set c = c + 1
        endloop
''', '''            set Her_Tipo[k + c] = HerC_HT[b + c]
            set c = c + 1
        endloop
        // v23a: quinta carta.
        set Cua_HCand[k + 4] = HerC_H5C[p * 8]
        set Her_Cal[k + 4] = HerC_H5Q[p * 8]
        set Her_Tipo[k + 4] = HerC_H5T[p * 8]
''')
en('HerC_Soltar', '''            set HerC_HT[b + c] = Her_Tipo[k + c]
            set c = c + 1
        endloop
''', '''            set HerC_HT[b + c] = Her_Tipo[k + c]
            set c = c + 1
        endloop
        // v23a: quinta carta.
        set HerC_H5C[p * 8] = Cua_HCand[k + 4]
        set HerC_H5Q[p * 8] = Her_Cal[k + 4]
        set HerC_H5T[p * 8] = Her_Tipo[k + 4]
''')

# 2) La quinta casilla del héroe es una carta.
en('Cua_Item', '''    if c == 4 then
        return 29
    endif
''', '')
en('Cua_Pintar', '(c < 4 or Cua_Modo[p] == 3) and ', '')
en('Her_Nombre', '''    if c == 4 and Cua_Modo[p] != 3 then
        call Her_ColorTxt(2)
        return Cua_Nom[29]
    endif
''', '')
en('Her_Des', '''    if c == 4 and Cua_Modo[p] != 3 then
        if Her_Refrescos[p] <= 0 then
            return "|cff909090Sin refrescos.|nLa suerte: " + I2S(Her_Suerte[p]) + ".|r"
        endif
        return "Cambia las 4 cartas.|nQuedan " + I2S(Her_Refrescos[p]) + " (-1 suerte)."
    endif
''', '')
en('Her_Tinte', '''    if c == 4 and Cua_Modo[p] != 3 then
        set Her_R = 90
        set Her_G = 110
        set Her_B = 150
        if Her_Refrescos[p] <= 0 then
            set Her_R = 70
            set Her_G = 70
            set Her_B = 80
        endif
        return
    endif
''', '')
en('Car_NivTxt', '    if (c == 4 and Cua_Modo[p] != 3) or Tec_EsTec(x) then\n', '    if Tec_EsTec(x) then\n')
en('Cua_Ver', '''                    if k < 4 then
                        call Her_TipoColor(Cua_HCand[Her_K(p, k)])
                        set ba = a
                    endif
''', '''                    call Her_TipoColor(Cua_HCand[Her_K(p, k)])
                    set ba = a
''')
en('Cua_Clic', '''    // v18y: la quinta carta del héroe refresca; las otras aplican su mejora.
    if Cua_Modo[p] == 1 and Cua_Paso[p] >= 3 and c / 2 == 4 then
        if Cua_Fla[p] > 0 then
            return
        endif
        call Her_Refrescar(p)
        return
    endif
''', '')
en('Her_Refrescar', '''    call Cua_Pintar(p)
    call Cua_Ver(p)
''', '''    set Cop_Log = "refrescar heroe j" + I2S(p) + " paso " + I2S(Cua_Paso[p]) + " quedan " + I2S(Her_Refrescos[p]) + " suerte " + I2S(Her_Suerte[p])
    call ExecuteFunc("Cop_Anotar")
    call Cua_Pintar(p)
    call Cua_Ver(p)
''')

# 3) Refrescar en Armas y el clic del botón.
cambia('''// Clic en el botón de la posición s (0-8). Sin efecto todavía: se avisa y se anota.
''', '''// v23a: Refrescar en Armas: 5 cartas nuevas; en una mano comprada, con la calidad de su pull (como HerC_AbrirA).
function ArmC_Refrescar takes integer p returns nothing
    local integer k = p * 40 + 35
    local integer c = 0
    local integer x
    if Her_Refrescos[p] <= 0 then
        call UI_Error(p)
        return
    endif
    call UI_Click(p)
    set Her_Refrescos[p] = Her_Refrescos[p] - 1
    set Her_Suerte[p] = IMaxBJ(0, Her_Suerte[p] - 1)
    call ArmC_Cartas(p)
    if ArmC_Comp[p] then
        loop
            exitwhen c > 4
            if Her_EsMaldita(Cua_HCand[k + c]) then
                call ArmC_Poner(p, c, HerC_Libre(k), -1)
            endif
            set x = Cua_HCand[k + c]
            if x != 86 and x != 87 and x != 88 then
                set Her_Cal[k + c] = HerC_Cal(HerC_R[p * 8])
            endif
            set c = c + 1
        endloop
    endif
    set Cop_Log = "refrescar armas j" + I2S(p) + " comprada " + I2S(IntegerTertiaryOp(ArmC_Comp[p], 1, 0)) + " quedan " + I2S(Her_Refrescos[p]) + " suerte " + I2S(Her_Suerte[p])
    call ExecuteFunc("Cop_Anotar")
    call Cua_Pintar(p)
    call Cua_Ver(p)
endfunction

function Cua_RefClic takes integer p returns nothing
    if not Cua_RefVale(p) or Cua_Fla[p] > 0 then
        return
    endif
    if Cua_Modo[p] == 3 then
        call ArmC_Refrescar(p)
    else
        call Her_Refrescar(p)
    endif
endfunction

// Clic en el botón de la posición s (0-8). Sin efecto todavía: se avisa y se anota.
''')
en('Shop_Clic', '''    if k >= 50 and k <= 52 then''', '''    if k == 53 then
        call Cua_RefClic(p)
        return
    endif
    if k >= 50 and k <= 52 then''')

cambia('function Cua_Ver takes integer p returns nothing\n', '''// v23a: botón Refrescar (trackable 53): cartas del héroe o de Armas a la vista.
function Cua_RefVale takes integer p returns boolean
    if not Cua_Open[p] then
        return false
    endif
    if Cua_Modo[p] == 1 then
        return Cua_Paso[p] >= 3 and Cua_Paso[p] < Her_FinDe(p)
    endif
    return Cua_Modo[p] == 3 and (ArmC_Quedan[p] > 0 or ArmC_Comp[p])
endfunction

function Cua_Ver takes integer p returns nothing\n''')

# 4) Pieza, trackable y texto del botón.
en('Cua_Construir', '''    // v18g: pie de la ventana en textura.
''', '''    // v23a: botón Refrescar arriba a la izquierda (trackable 53).
    set Cua_RefBt = Cua_Pic(215, 150, 210, 46, 399, 'DS0A')
    set p = 0
    loop
        exitwhen p > 11
        if GetPlayerSlotState(Player(p)) == PLAYER_SLOT_STATE_PLAYING and GetPlayerController(Player(p)) == MAP_CONTROL_USER then
            call Shop_Pista(p, "war3mapImported\\\\CuaHitBtn.mdx", 215, 150, 53)
        endif
        set p = p + 1
    endloop
    // v18g: pie de la ventana en textura.
''')
en('Cua_Ver', '''    if Cua_TCab == null or not ver then
        return
    endif
''', '''    // v23a: botón Refrescar en las cartas del héroe y de Armas; su texto en Cua_TCompra[0] (libre fuera del inicio).
    set a = 0
    set ic = 255
    if ver and not inicio and Cua_RefVale(p) then
        set a = 255
        if Her_Refrescos[p] <= 0 then
            set ic = 110
        endif
    endif
    call SetUnitVertexColor(Cua_RefBt, ic, ic, ic, a)
    if Cua_TCompra[0] != null and not inicio then
        if a > 0 then
            call SetTextTagText(Cua_TCompra[0], "Refrescar (" + I2S(Her_Refrescos[p]) + ")", 0.02)
            call Cua_At(Cua_TCompra[0], 215, 129, 0.02, StringLength("Refrescar (" + I2S(Her_Refrescos[p]) + ")") * 0.02 * 470.)
            if ic < 255 then
                call SetTextTagColor(Cua_TCompra[0], 140, 140, 150, 255)
            else
                call SetTextTagColor(Cua_TCompra[0], 235, 240, 245, 255)
            endif
        endif
        call SetTextTagVisibility(Cua_TCompra[0], a > 0)
    endif
    if Cua_TCab == null or not ver then
        return
    endif
''')
# El color de Cua_TCompra[0] vuelve al de la compra en el inicio.
en('Cua_Ver', '''                call SetTextTagText(Cua_TCompra[c], HerC_Texto(c), 0.02)
''', '''                call SetTextTagText(Cua_TCompra[c], HerC_Texto(c), 0.02)
                call SetTextTagColor(Cua_TCompra[c], 235, 240, 245, 255)
''')
cambia('    // v19n: las 5 casillas de las mejoras del héroe (4 cartas y el refresco).\n',
       '    // v19n: las 5 casillas de las mejoras del héroe (v23a: 5 cartas; el refresco es un botón).\n')

assert 'c == 4 and Cua_Modo[p] != 3' not in src
if prueba:
    n = src.count('lat\\\\v22z-')
    assert n > 0
    cambia('lat\\\\v22z-', 'lat\\\\v23a-', n)
    cambia('v22z-don.txt', 'v23a-don.txt', src.count('v22z-don.txt'))
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v23a', 'prueba' if prueba else 'normal', len(src.splitlines()), 'líneas')
