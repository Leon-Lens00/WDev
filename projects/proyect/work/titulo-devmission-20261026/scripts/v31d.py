#!/usr/bin/env python3
"""v31d (04/12/2026), sobre v31c.
- Pantalla de listos: Lst_Ver movía los retratos (SetUnitX/Y y altura) sólo en el cliente de quien entraba; mover
  unidades en un solo cliente desincroniza. Ahora se colocan en todos los clientes y sólo la escala y el color son locales.
- Diálogo: con 6 clientes en una PC la cámara tarda en asentarse y la medida de altura salía mal en alguno (panel
  descolocado). Se calibra también a 1, 2 y 3,5 s de abrir el panel.
Uso: v31d.py ENTRADA_V31C.j SALIDA.j"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v31c:' in src and 'v31d:' not in src and 'Lan_Reg' not in src
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


def funcion(nombre):
    m = re.search(r'^ *function ' + nombre + r' takes.*?^ *endfunction\n', src, re.S | re.M)
    assert m, nombre
    return m.group(0)


def reemplaza(nombre, nuevo):
    global src
    f = funcion(nombre)
    src = src.replace(f, U(nuevo.lstrip('\n')))


def cambia_en(nombre, viejo, nuevo, veces=1):
    global src
    f = funcion(nombre)
    viejo, nuevo = U(viejo), U(nuevo)
    assert f.count(viejo) == veces, (nombre, f.count(viejo), viejo[:160])
    src = src.replace(f, f.replace(viejo, nuevo))


def antes_de(nombre, codigo):
    global src
    f = funcion(nombre)
    src = src.replace(f, U(codigo.lstrip('\n')) + '\n' + f)


cambia_en('Lst_Ver', """    if GetLocalPlayer() != Player(p) then
        return
    endif
    if on then
        set a = 255
    endif""", """    // v31d: sitio, altura y animación de los retratos en todos los clientes (moverlos en uno solo desincroniza).
    if on then
        loop
            exitwhen i > 7
            if Lst_Ret[i] != null then
                set c = Lst_Celda(i)
                set d = Ret_Prof(c)
                set x = Title_WX(Shop_PY(Lst_PY(i)), d)
                set y = Title_WY(Lst_PX(i), d)
                call SetUnitX(Lst_Ret[i], x)
                call SetUnitY(Lst_Ret[i], y)
                call SetUnitFlyHeight(Lst_Ret[i], Shop_OJO - d - UserInterface_GetTerrainZ(x, y), 0)
                if c == 0 then
                    call SetUnitAnimationByIndex(Lst_Ret[i], DIALOGUE_RIGHT_IDLE)
                else
                    call SetUnitAnimationByIndex(Lst_Ret[i], 0)
                endif
            endif
            set i = i + 1
        endloop
        set i = 0
    endif
    if GetLocalPlayer() != Player(p) then
        return
    endif
    if on then
        set a = 255
    endif""")

cambia_en('Lst_Ver', """                set c = Lst_Celda(i)
                set d = Ret_Prof(c)
                set s = 176. * (0.302 / 387.73819261) * d / 21.4
                set x = Title_WX(Shop_PY(Lst_PY(i)), d)
                set y = Title_WY(Lst_PX(i), d)
                call SetUnitX(Lst_Ret[i], x)
                call SetUnitY(Lst_Ret[i], y)
                call SetUnitFlyHeight(Lst_Ret[i], Shop_OJO - d - UserInterface_GetTerrainZ(x, y), 0)
                if c == 0 then
                    call SetUnitAnimationByIndex(Lst_Ret[i], DIALOGUE_RIGHT_IDLE)
                else
                    call SetUnitAnimationByIndex(Lst_Ret[i], 0)
                endif
                call SetUnitVertexColor""", """                set d = Ret_Prof(Lst_Celda(i))
                set s = 176. * (0.302 / 387.73819261) * d / 21.4
                call SetUnitVertexColor""")

cambia_en('Dlg_Abrir', """    call TimerStart(CreateTimer(), 0.50, false, function ConversationUI___CalibrateCamera)
""", """    call TimerStart(CreateTimer(), 0.50, false, function ConversationUI___CalibrateCamera)
    // v31d: más medidas mientras se asienta la cámara (con muchos clientes en una PC tardaba y el panel salía descolocado).
    call TimerStart(CreateTimer(), 1.00, false, function ConversationUI___CalibrateCamera)
    call TimerStart(CreateTimer(), 2.00, false, function ConversationUI___CalibrateCamera)
    call TimerStart(CreateTimer(), 3.50, false, function ConversationUI___CalibrateCamera)
""")

out = src.replace('\n', '\r\n') if crlf else src
Path(sys.argv[2]).write_bytes(out.encode('latin-1'))
print('v31d listo')
