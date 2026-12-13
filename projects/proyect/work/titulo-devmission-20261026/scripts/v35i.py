#!/usr/bin/env python3
"""v35i (09/12/2026), sobre v35e (y v35e-8; v35i-pistas sobre v35h-pistas). Leon: con la tienda abierta, el ratón
detecta las placas (hover) pero el clic no llega a ninguna, ni quitando todas las piezas. Propuesta de Leon: al abrir
la tienda la cámara se mueve a la derecha y la tienda se monta allí, lejos de todo lo del menú.
- Toda la tienda (paneles, iconos, marca, textos y placas) va Tnd_OFF = 1600 más a la derecha en X (terreno a 850,
  igual que bajo el menú, de X 3000 a 5800).
- Al abrir la tienda, la cámara del jugador sigue al ancla con desplazamiento Tnd_OFF; al cerrarla, vuelve a 0.
- El botón TIENDA se queda en el menú (texto 0, placa 21, Tnd_Boton); en la tienda hay otro botón CERRAR
  (Tnd_Boton2, Tnd_TxC y otra placa 21).
Uso: v35i.py ENTRADA.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v35e:' in src and 'v35i' not in src and len(sys.argv) == 3
pistas = 'v35h-pistas:' in src


def r(a, b, n=1):
    global src
    assert src.count(a) == n, (src.count(a), a[:120])
    src = src.replace(a, b)


r('unit Tnd_Boton = null\n', 'unit Tnd_Boton = null\n'
  '// v35i: la tienda se monta Tnd_OFF a la derecha del menú, con su propio botón CERRAR.\n'
  'real Tnd_OFF = 1600.\nunit Tnd_Boton2 = null\ntexttag Tnd_TxC = null\n')
r('function Tnd_Fijar takes integer i, string s, real size, real px, real py, boolean centro returns nothing\n',
  '''// v35i: X de la tienda (desplazada a la derecha del menú).
function Tnd_SX takes real px, real r returns real
    return Sel_PX(px, r) + Tnd_OFF
endfunction

function Tnd_Mov takes unit u, real px, real py, real r returns nothing
    call Sel_Mover(u, px, py, r)
    call SetUnitX(u, GetUnitX(u) + Tnd_OFF)
endfunction

function Tnd_Fijar takes integer i, string s, real size, real px, real py, boolean centro returns nothing
''')
r('''    set Tnd_TX[i] = Sel_PX(px - w / 2. + 150. * size, 150.)
''', '''    set Tnd_TX[i] = Sel_PX(px - w / 2. + 150. * size, 150.)
    // v35i: todo menos el botón TIENDA (0) va a la tienda.
    if i != 0 then
        set Tnd_TX[i] = Tnd_TX[i] + Tnd_OFF
    endif
''')
r('''        call Tnd_Fijar(0, "|cffffe9a0CERRAR|r", 0.02, 1795., 748., true)
''', '''        // v35i: CERRAR es otro texto (Tnd_TxC) en la tienda; el del menú sigue diciendo TIENDA.
        call Tnd_Fijar(0, "|cffffe9a0TIENDA|r", 0.02, 1795., 748., true)
''')
r('''    local unit u = Sel_Modelo(id, r)
    call SaveInteger(UI_HT, 4, GetHandleId(u), p + 1)
''', '''    local unit u = Sel_Modelo(id, r)
    call SetUnitX(u, GetUnitX(u) + Tnd_OFF)
    call SaveInteger(UI_HT, 4, GetHandleId(u), p + 1)
''')
r('''    call Sel_Mover(u, px, py, 200.)
    call Title_Show(u, false)
''', '''    call Tnd_Mov(u, px, py, 200.)
    call Title_Show(u, false)
''')
r('call Sel_Mover(Tnd_Marca[p], ', 'call Tnd_Mov(Tnd_Marca[p], ', 3)
if pistas:
    r('call Sel_Mover(Tnd_Ico[p * 32 + m], ', 'call Tnd_Mov(Tnd_Ico[p * 32 + m], ')
    r('call Sel_Mover(Tnd_EIco[p * 40 + m], ', 'call Tnd_Mov(Tnd_EIco[p * 40 + m], ')
r('    set t = CreateTrackable(path, Sel_PX(px, 140.), Sel_EY + 140., 0.)\n',
  '    set t = CreateTrackable(path, Tnd_SX(px, 140.), Sel_EY + 140., 0.)\n')
r('''            call Tnd_Track(p, "war3mapImported\\\\TndHitB.mdx", 1760., 21)
''', '''            call Tnd_Track(p, "war3mapImported\\\\TndHitB.mdx", 1760., 21)
            // v35i: la placa del botón TIENDA en el menú (la de arriba es CERRAR, en la tienda).
            set Tnd_OFF = 0.
            call Tnd_Track(p, "war3mapImported\\\\TndHitB.mdx", 1760., 21)
            set Tnd_OFF = 1600.
''')
r('''function Tnd_Abrir takes integer p, boolean on returns nothing
''', '''function Tnd_Abrir takes integer p, boolean on returns nothing
    // v35i: la cámara de ese jugador se va a la tienda (a la derecha) o vuelve al menú.
    if GetLocalPlayer() == Player(p) then
        if on then
            call SetCameraTargetController(Sel_Ancla, Tnd_OFF, 0., false)
        else
            call SetCameraTargetController(Sel_Ancla, 0., 0., false)
        endif
    endif
''')
r('''        if Tnd_Ab[i] then
            set Tnd_Ab[i] = false
            call Tnd_Ver(i, false)
''', '''        if Tnd_Ab[i] then
            set Tnd_Ab[i] = false
            call Tnd_Ver(i, false)
            if GetLocalPlayer() == Player(i) then
                call SetCameraTargetController(Sel_Ancla, 0., 0., false)
            endif
''')
r('''    if Tnd_Boton != null then
        call Esc_Pon(Tnd_Boton, 0., 0., 0.)
    endif
''', '''    if Tnd_Boton != null then
        call Esc_Pon(Tnd_Boton, 0., 0., 0.)
    endif
    if Tnd_Boton2 != null then
        call Esc_Pon(Tnd_Boton2, 0., 0., 0.)
    endif
    if Tnd_TxC != null then
        call SetTextTagVisibility(Tnd_TxC, false)
    endif
''')
r('''    call Tnd_Quitar(Tnd_Boton)
    set Tnd_Boton = null
''', '''    call Tnd_Quitar(Tnd_Boton)
    set Tnd_Boton = null
    call Tnd_Quitar(Tnd_Boton2)
    set Tnd_Boton2 = null
    if Tnd_TxC != null then
        call DestroyTextTag(Tnd_TxC)
        set Tnd_TxC = null
    endif
''')
r('''    set Tnd_Boton = Sel_Modelo('utB0', 300.)
    call Tnd_Pistas()
''', '''    set Tnd_Boton = Sel_Modelo('utB0', 300.)
    // v35i: el botón CERRAR de la tienda, con su texto, siempre a la vista allí (sólo lo ve quien tiene la cámara en
    // la tienda).
    set Tnd_Boton2 = Sel_Modelo('utB0', 300.)
    call SetUnitX(Tnd_Boton2, GetUnitX(Tnd_Boton2) + Tnd_OFF)
    if Tnd_TxC == null then
        set Tnd_TxC = CreateTextTag()
        call SetTextTagPermanent(Tnd_TxC, true)
    endif
    call SetTextTagText(Tnd_TxC, "|cffffe9a0CERRAR|r", 0.02 * Sel_TxF)
    call SetTextTagPos(Tnd_TxC, Sel_PX(1795. - Tnd_Ancho("|cffffe9a0CERRAR|r") * 0.02 * 1080. / 2. + 3., 150.) + Tnd_OFF, Sel_EY + 150., Sel_PZ(748. + 0.75 * 1080. * 0.02, 150.) - Sel_GZ)
    call SetTextTagVisibility(Tnd_TxC, true)
    call Tnd_Pistas()
''')
a = 'v35e: iconos de la tienda con uidb.'
r(a, a + ' v35i: tienda a la derecha del menú.')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v35i: cambio de bytes', len(src.encode('latin-1')) - len(Path(sys.argv[1]).read_bytes()))
