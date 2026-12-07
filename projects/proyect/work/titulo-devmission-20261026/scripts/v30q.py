#!/usr/bin/env python3
"""v30q (04/12/2026), sobre v30p. Pedido de Leon tras jugar la v30p:
- Pantalla de listos: retratos sin Langosta (como los de la selección y la charla, que sí se ven) y las dos filas más
  arriba (la segunda quedaba bajo la consola).
- Misión cumplida o fracasada: en vez del aviso en el panel de chat, la tarjeta de la wave se hace grande 4 s con su
  icono, teñida de verde o rojo.
- Chat: el mensaje nativo de quien escribe llegaba después del borrado; ahora se borra durante 1 s tras cada mensaje.
- Música de las waves +8 % (84 -> 91).
Uso: v30q.py ENTRADA_V30P.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'Obj_TxTodo' in src and 'Mis_FinT' not in src and 'Lan_Reg' not in src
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


def cambia_en(nombre, viejo, nuevo, veces=1):
    global src
    f = funcion(nombre)
    viejo, nuevo = U(viejo), U(nuevo)
    assert f.count(viejo) == veces, (nombre, f.count(viejo), viejo[:160])
    src = src.replace(f, f.replace(viejo, nuevo))


def reemplaza(nombre, nuevo):
    global src
    f = funcion(nombre)
    src = src.replace(f, U(nuevo.lstrip('\n')))


def antes_de(nombre, codigo):
    global src
    f = funcion(nombre)
    src = src.replace(f, U(codigo.lstrip('\n')) + '\n' + f)


def despues_de(nombre, codigo):
    global src
    f = funcion(nombre)
    src = src.replace(f, f + '\n' + U(codigo.lstrip('\n')))


# ---------------------------------------------------------------- globales
cambia('integer Cri_Sol = 0\n', '''integer Cri_Sol = 0
// v30q
real Mis_FinT = -100.
integer Chat_LimpN = 0
''')

# ---------------------------------------------------------------- pantalla de listos
cambia_en('Lst_PY', 'return 330. + 420. * (i / 4)', 'return 290. + 335. * (i / 4)')
cambia_en('Lst_Piezas', '''            call UnitAddAbility(Lst_Ret[i], s__Interface_LOCUST_ID)
            call UnitRemoveAbility(Lst_Ret[i], s__Interface_LOCUST_ID)
''', '            // v30q: sin Langosta, como los retratos de la selección y de la charla (con ella no se veía).\n')
cambia_en('Lst_Pintar', 'Lst_PY(i) - 185., 0.024)', 'Lst_PY(i) - 165., 0.024)')
cambia_en('Lst_Pintar', '"Listo", Lst_PX(i), Lst_PY(i) + 165., 0.024)', '"Listo", Lst_PX(i), Lst_PY(i) + 155., 0.024)')
cambia_en('Lst_Pintar', '"Esperando...", Lst_PX(i), Lst_PY(i) + 165., 0.022)', '"Esperando...", Lst_PX(i), Lst_PY(i) + 155., 0.022)')

# ---------------------------------------------------------------- misión cumplida / fracasada en su tarjeta
cambia_en('Mis_Cumplir', '    call Chat_AvisoTodos(6., "|cff60ff60Misión cumplida:|r " + Mis_Nombre(Mis_Tipo))\n',
          '    // v30q: la tarjeta de la wave se hace grande 4 s (Mis_Hud), en vez del aviso en el chat.\n    set Mis_FinT = TimerGetElapsed(s__RapidPair_clock)\n')
cambia_en('Mis_Fallar', '    call Chat_AvisoTodos(6., "|cffff5050Misión fracasada:|r " + Mis_Nombre(Mis_Tipo))\n',
          '    set Mis_FinT = TimerGetElapsed(s__RapidPair_clock)\n')
cambia_en('Mis_Hud', '    set big = Mis_Previa() or Premio_Vis[p]\n',
          '    set big = Mis_Previa() or Premio_Vis[p] or ( Ronda_Activa and TimerGetElapsed(s__RapidPair_clock) - Mis_FinT < 4. )\n')
cambia_en('Mis_Hud', '''            set s = ""
            set k = 0
            loop
                exitwhen k > 15
                if Mal_Q[p * 20 + k] > 0 then''', '''            // v30q: tarjeta de la wave verde si se cumplió y roja si fracasó.
            set a8 = 0
            if GetLocalPlayer() == Player(p) then
                set a8 = 255
            endif
            if Mis_Estado == 1 then
                call SetUnitVertexColor(MisC_Bg[p * 3 + 1], 130, 255, 130, a8)
            elseif Mis_Estado == 2 then
                call SetUnitVertexColor(MisC_Bg[p * 3 + 1], 255, 100, 100, a8)
            else
                call SetUnitVertexColor(MisC_Bg[p * 3 + 1], 255, 215, 120, a8)
            endif
            set s = ""
            set k = 0
            loop
                exitwhen k > 15
                if Mal_Q[p * 20 + k] > 0 then''')

# ---------------------------------------------------------------- chat: borrar durante 1 s
reemplaza('Chat_Limpiar', '''
// v30q: borra el texto del juego cada 0,05 s durante 1 s (el mensaje propio llega más tarde que el evento).
function Chat_Limpiar takes nothing returns nothing
    call ClearTextMessages()
    set Chat_LimpN = Chat_LimpN - 1
    if Chat_LimpN <= 0 then
        call PauseTimer(Chat_Reloj)
    endif
endfunction
''')
cambia_en('Chat_Evento', '    call TimerStart(Chat_Reloj, 0., false, function Chat_Limpiar)\n', '''    set Chat_LimpN = 20
    call TimerStart(Chat_Reloj, 0.05, true, function Chat_Limpiar)
''')

# ---------------------------------------------------------------- música +8 %
cambia_en('Ronda_TemaCrear', '    call SetSoundVolume(Ronda_TemaNuevo, 84)\n', '    // v30q: 84 -> 91 (+8 %, Leon).\n    call SetSoundVolume(Ronda_TemaNuevo, 91)\n')

out = src.replace('\n', '\r\n') if crlf else src
Path(sys.argv[2]).write_bytes(out.encode('latin-1'))
print('v30q listo')
