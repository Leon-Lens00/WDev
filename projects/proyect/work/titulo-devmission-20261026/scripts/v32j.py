#!/usr/bin/env python3
"""v32j (05/12/2026): lo que se ve durante la wave, más ligero. Sobre v32i.
Leon: «en las misiones el icono que sea fijo ... termines solo lo que va durante la wave ... las barra a solo 1
estan bien, chat hay que remover, que sea como es nativamente».
- Cuadro de la wave: icono fijo (BTNScroll dentro de MisCuadro.mdx); fuera el Ico_Skin por misión.
- Barras de enemigos: una unidad por hueco (BarraC.mdx de 253 secuencias: común 0-100, élite 101-201, jefe
  202 + vida / 2) en lugar de dos (40 unidades menos). Clase y altura base se guardan al asignar el hueco.
- Barras de héroes: el alfa sólo se escribe al cambiar.
- Chat: el del juego. Sin panel propio ni borrado de mensajes; los avisos del mapa vuelven al texto nativo; fuera
  las 5 filas de texto (5 unidades) por jugador.
- Mal_Hay sólo se mira cuando el panel de maldiciones puede verse; Recarga_Cerca no recorre zonas con la maldición
  de recarga.
Uso: v32j.py ENTRADA.j SALIDA.j
"""
import re, sys
src = open(sys.argv[1], encoding='latin-1').read()


def u(t):
    return t.encode('utf-8').decode('latin-1')


def cambia(v, n, veces=1):
    global src
    v, n = u(v), u(n)
    assert src.count(v) == veces, (src.count(v), v[:160])
    src = src.replace(v, n)


def cuerpo(nombre):
    m = re.search(r'^function %s takes.*?^endfunction\n' % nombre, src, re.M | re.S)
    assert m, nombre
    return m


def cambia_en(fun, v, n, veces=1):
    global src
    v, n = u(v), u(n)
    m = cuerpo(fun)
    t = m.group(0)
    assert t.count(v) == veces, (fun, t.count(v), v[:160])
    src = src[:m.start()] + t.replace(v, n) + src[m.end():]


def reemplaza(fun, nuevo):
    global src
    nuevo = u(nuevo)
    m = cuerpo(fun)
    src = src[:m.start()] + nuevo + src[m.end():]


cambia('\nendglobals\n', '''
    // v32j: barras de enemigos en una pieza (clase y altura base por hueco); alfa de la barra del héroe.
    integer array Barras_Cl
    real array Barras_Z0
    integer array BarH_A
endglobals
''')

# ---- icono fijo del cuadro de la wave
cambia_en('Mis_Hud', '''        call Ico_Skin(MisM[p], Mis_IcoId(Mis_Tipo))
''', '')

# ---- barras de enemigos: una pieza por hueco
cambia_en('Barras_Libre', '''        call SetUnitVertexColor(Barras_BJ[i], 255, 255, 255, 0)
''', '')
cambia_en('Barras_Libre', '''        set BarA_J[i] = 1
''', '')
cambia_en('Barras_Init', '''        set Barras_BJ[i] = Barras_PiezaDe('ubrj')
''', '')
cambia_en('Barras_Golpe', '''        set Barras_Unidad[i] = u
''', '''        set Barras_Unidad[i] = u
        // v32j: clase y altura base al asignar el hueco.
        set Barras_Cl[i] = Barras_Clase(u)
        set Barras_Z0[i] = 130. + LoadReal(Barras_HT, 1, GetUnitTypeId(u))
        if IsUnitType(u, UNIT_TYPE_FLYING) then
            set Barras_Z0[i] = Barras_Z0[i] + 120.
        endif
''')
reemplaza('Barras_Enemigos', '''function Barras_Enemigos takes nothing returns nothing
    local integer i = 0
    local integer n
    local integer activos = 0
    local unit u
    local unit b
    set Barras_Ahora = Barras_Ahora + 0.05
    loop
        exitwhen i >= Barras_ENEMIGOS()
        set u = Barras_Unidad[i]
        if u != null then
            if Barras_Fin[i] <= Barras_Ahora or GetUnitTypeId(u) == 0 or GetWidgetLife(u) <= 0.405 then
                call Barras_Libre(i)
            else
                set activos = activos + 1
                // v32j: una pieza BarraC (253 secuencias): común 0-100, élite 101-201, jefe 202 + vida / 2.
                set n = Barras_Porcentaje(u)
                if Barras_Cl[i] == 2 then
                    set n = 202 + n / 2
                else
                    set n = Barras_Cl[i] * 101 + n
                endif
                set b = Barras_BU[i]
                if n != Barras_Pct[i] then
                    set Barras_Pct[i] = n
                    call SetUnitAnimationByIndex(b, n)
                endif
                call SetUnitX(b, GetUnitX(u))
                call SetUnitY(b, GetUnitY(u))
                call SetUnitFlyHeight(b, Barras_Z0[i] + GetUnitFlyHeight(u), 0.)
                set BarA_U[i] = Barras_Alfa(b, BarA_U[i], Barras_Visible(u))
            endif
        endif
        set i = i + 1
    endloop
    if activos == 0 then
        call PauseTimer(Barras_RelojEnemigos)
        set Barras_EnemigosCorre = false
    endif
    set u = null
    set b = null
endfunction
''')

# ---- barras de héroes: alfa sólo al cambiar
cambia_en('Barras_Heroes', '''                call Barras_Poner(Barras_HB[p], u, 205. + GetUnitFlyHeight(u), e <= 100 and Barras_Visible(u) and not Ola_PremioOn and not Mis_Previa())
''', '''                // v32j: posición en cada paso; el alfa sólo cuando cambia.
                call SetUnitX(Barras_HB[p], GetUnitX(u))
                call SetUnitY(Barras_HB[p], GetUnitY(u))
                call SetUnitFlyHeight(Barras_HB[p], 205. + GetUnitFlyHeight(u), 0.)
                set BarH_A[p] = Barras_Alfa(Barras_HB[p], BarH_A[p], e <= 100 and Barras_Visible(u) and not Ola_PremioOn and not Mis_Previa())
''')
cambia_en('Barras_Heroes', '''                call SetUnitVertexColor(Barras_HB[p], 255, 255, 255, 0)
''', '''                call SetUnitVertexColor(Barras_HB[p], 255, 255, 255, 0)
                set BarH_A[p] = 1
''')

# ---- chat nativo
reemplaza('Chat_Aviso__0', '''function Chat_Aviso__0 takes player pl, real dur, string s returns nothing
    // v32j: texto del juego.
    call DisplayTimedTextToPlayer(pl, 0., 0., dur, s)
endfunction
''')
reemplaza('Chat_AvisoTodos', '''function Chat_AvisoTodos takes real dur, string s returns nothing
    // v32j: texto del juego.
    call DisplayTimedTextToForce(GetPlayersAll(), dur, s)
endfunction
''')
reemplaza('Chat_Init', '''function Chat_Init takes nothing returns nothing
    // v32j: chat del juego; sin disparador que borre los mensajes.
    set Chat_Reloj = CreateTimer()
endfunction
''')
cambia_en('Racha_Alta', '''        // v30h: las 5 filas del chat (sin texttag hasta que se vean).
        set i = 0
        loop
            exitwhen i > 4
            set Chat_UI[p * 5 + i] = s__UIText_createEx(Player(p) , 0. , 0. , 1.)
            call Racha_TTQuitar(Chat_UI[p * 5 + i])
            set Chat_Fila[p * 5 + i] = -1
            set Chat_VShow[p * 5 + i] = false
            set i = i + 1
        endloop
        set Chat_Visto[p] = -1
        set Chat_Ok[p] = true
''', '''        // v32j: sin filas de chat propio (chat del juego).
''')
cambia('''            call Chat_Hud(p , cam)
''', '')

# ---- maldiciones y recarga
cambia('call MalC_Hud(p, cam, vis and Mal_Hay(p) and Ronda_Activa and e > 0.98 and not Mis_Previa())',
       'call MalC_Hud(p, cam, vis and Ronda_Activa and e > 0.98 and not Mis_Previa() and Mal_Hay(p))')
cambia_en('Recarga_Cerca', '''    if not Ronda_Activa or not UnitAlive(Game_Hero[p]) then''',
          '''    if not Ronda_Activa or Mal_Q[p * 20 + 14] > 0 or not UnitAlive(Game_Hero[p]) then''')

cuerpo_g = src.split('\nendglobals\n', 1)[1]
for v in ('Barras_BJ[', 'BarA_J[', 'Chat_Hud(p', 'Ico_Skin(MisM'):
    assert v not in cuerpo_g, v
open(sys.argv[2], 'w', encoding='latin-1', newline='').write(src)
print('v32j ok')
