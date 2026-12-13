#!/usr/bin/env python3
"""v34z (09/12/2026), sobre v34y (y v34y-8). Leon: mejoras enemigas permanentes, 4 por mapa, nivel que sube cada 2
mapas; Sanadores más flojo (curaba mucho a los jefes); oro: 2 por enemigo caído para todos (bonus pequeño), el oro de
verdad por completar la misión y el mapa; requisitos de mapas superados en ciertos niveles de la tienda.
- Evo permanente (Evo_Perma): en cada menú de escenarios (Tnd_MenuIni) Evo_Robar añade 4 cartas, una por grupo (daño,
  parámetros, habilidad, conducta; si el grupo se acabó, otra de conducta), sin repetir y sin las que chocan (14
  Caparazón, 25 Ladrones, 32 Último aliento, 33 Estallido, 35 Horda): 36 cartas, todas en el mapa 9. Evo_Sortear usa todas las
  que hay, con el nivel 1 + mapas superados / 2 (máx. 7). Sin las tarjetas de la izquierda (Evo_Hud, EvoK_Hud).
- Sanadores: 0,5 % de la vida máxima por segundo (jefes 0,15 %), una sola vez por segundo aunque haya varias élites
  (antes 2 % por cada élite cercana).
- Oro: cada enemigo caído, 2 a todos; wave superada 150; Misión Secreta cumplida 800; mapa 1000 (Botín +10 %/nivel en
  waves, misión y mapa). Al superar el mapa, aviso con lo ganado en él por partes. Fuera 15 por élite y 150 por jefe.
- Requisitos (Tnd_ReqT[m*8+nivel]: mapas superados para comprar ese nivel). Sin requisito: Zancada, Dash, Alcance,
  Velocidad de bala y Botín.
- Pestaña ENEMIGOS: panel 'utP2', cartas de los enemigos (hasta 36, en la rejilla de los huecos con una fila intermedia) con icono, frase, valores al nivel
  actual y las nuevas del mapa. -evo (prueba): 4 cartas más ahora.
Uso: v34z.py ENTRADA_V34Y.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v34y:' in src and 'v34z:' not in src and len(sys.argv) == 3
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


def despues(nombre, texto):
    global src
    f = funcion(nombre)
    src = src.replace(f, f + '\n' + U(texto.lstrip('\n')))


def nueva(nombre, texto):
    global src
    src = src.replace(funcion(nombre), U(texto.lstrip('\n')))


cambia('unit array Tnd_Panel1\n', '''unit array Tnd_Panel1
// v34z: cartas permanentes de los enemigos, requisitos y oro por partes.
integer array Evo_Perm
integer Evo_PN = 0
integer Evo_UltN = 0
boolean array Evo_Tiene
integer Evo_RoboE = -1
boolean Evo_Perma = true
boolean Tnd_SinReq = false
integer array Tnd_ReqT
integer array Tnd_ESel
unit array Tnd_EIco
unit array Tnd_Panel2
integer array Tnd_GB
integer array Tnd_GW
integer array Tnd_GM
''')

# ---------------- Evo permanente ----------------
ed('Evo_Sortear', [('''    call Evo_Elegir(0, 6, 1)
    call Evo_Elegir(6, 5, 1)
    call Evo_Elegir(11, 7, 1)
    set Evo_Carta[Evo_N] = GetRandomInt(18, 40)
    set Evo_N = Evo_N + 1
    set e = Evo_Esc[IMinBJ(7, IMaxBJ(1, Etapa_Hechas + 1))]
''', '''    // v34z: todas las permanentes (Evo_Robar), al nivel 1 + mapas superados / 2.
    loop
        exitwhen Evo_N >= Evo_PN
        set Evo_Carta[Evo_N] = Evo_Perm[Evo_N]
        set Evo_N = Evo_N + 1
    endloop
    set e = Evo_Esc[Evo_Tier()]
''')])
antes('Evo_Sortear', '''
// v34z: nivel de las cartas enemigas en el mapa que se juega (o el siguiente, en el menú): sube cada 2 mapas.
function Evo_Tier takes nothing returns integer
    return IMinBJ(7, 1 + Etapa_Hechas / 2)
endfunction

// v34z: ¿c entra en el reparto? (fuera 14 Caparazón, 25 Ladrones -sin sobrecarga desde v33o- y las que chocan: 32
// Último aliento, 33 Estallido, 35 Horda).
function Evo_Vale takes integer c returns boolean
    return c != 14 and c != 25 and c != 32 and c != 33 and c != 35 and not Evo_Tiene[c]
endfunction

// v34z: una carta libre de a..b al azar (-1 si no queda).
function Evo_Libre takes integer a, integer b returns integer
    local integer n = 0
    local integer c = a
    local integer k
    loop
        exitwhen c > b
        if Evo_Vale(c) then
            set n = n + 1
        endif
        set c = c + 1
    endloop
    if n == 0 then
        return -1
    endif
    set k = GetRandomInt(1, n)
    set c = a
    loop
        if Evo_Vale(c) then
            set k = k - 1
            if k == 0 then
                return c
            endif
        endif
        set c = c + 1
    endloop
    return -1
endfunction

function Evo_Dar takes integer c returns nothing
    if c >= 0 then
        set Evo_Tiene[c] = true
        set Evo_Perm[Evo_PN] = c
        set Evo_PN = Evo_PN + 1
        set Evo_UltN = Evo_UltN + 1
    endif
endfunction

// v34z: 4 cartas permanentes, una por grupo; con el grupo agotado, de conducta; si no, de cualquiera.
function Evo_RobarYa takes nothing returns nothing
    local integer g = 0
    local integer c
    if not Evo_Datos then
        call Evo_Init()
    endif
    set Evo_UltN = 0
    loop
        exitwhen g > 3
        if g == 0 then
            set c = Evo_Libre(0, 5)
        elseif g == 1 then
            set c = Evo_Libre(6, 10)
        elseif g == 2 then
            set c = Evo_Libre(11, 17)
        else
            set c = Evo_Libre(18, 40)
        endif
        if c < 0 then
            set c = Evo_Libre(18, 40)
        endif
        if c < 0 then
            set c = Evo_Libre(0, 40)
        endif
        call Evo_Dar(c)
        set g = g + 1
    endloop
endfunction

// Una vez por mapa (menú de escenarios; también el primero).
function Evo_Robar takes nothing returns nothing
    if Evo_RoboE != Etapa_Hechas then
        set Evo_RoboE = Etapa_Hechas
        call Evo_RobarYa()
    endif
endfunction
''')
cambia('''            call Evo_Hud(p , cam)
            call EvoK_Hud(p , cam)
''', '''            // v34z: las cartas enemigas se ven en la tienda (pestaña ENEMIGOS).
            if not Evo_Perma then
                call Evo_Hud(p , cam)
                call EvoK_Hud(p , cam)
            endif
''')
# Sanadores.
cambia('''        // Sanadores: 2 % de vida por segundo a los enemigos a 450.
        if LoadBoolean(Evo_Tab, h, 16) then
            call GroupEnumUnitsInRange(Evo_TmpG, GetUnitX(u), GetUnitY(u), 450., null)
            loop
                set v = FirstOfGroup(Evo_TmpG)
                exitwhen v == null
                call GroupRemoveUnit(Evo_TmpG, v)
                if UnitAlive(v) and IsUnitInGroup(v, Evo_G) and GetWidgetLife(v) < GetUnitState(v, UNIT_STATE_MAX_LIFE) then
                    call SetWidgetLife(v, GetWidgetLife(v) + 0.02 * GetUnitState(v, UNIT_STATE_MAX_LIFE))
                endif
            endloop
''', '''        // Sanadores: 2 % de vida por segundo a los enemigos a 450. v34z: 0,5 % (jefes 0,15 %) y una vez por
        // segundo aunque haya varias élites cerca (clave 19 del curado: el EvoT_N de esta pasada).
        if LoadBoolean(Evo_Tab, h, 16) then
            call GroupEnumUnitsInRange(Evo_TmpG, GetUnitX(u), GetUnitY(u), 450., null)
            loop
                set v = FirstOfGroup(Evo_TmpG)
                exitwhen v == null
                call GroupRemoveUnit(Evo_TmpG, v)
                if UnitAlive(v) and IsUnitInGroup(v, Evo_G) and GetWidgetLife(v) < GetUnitState(v, UNIT_STATE_MAX_LIFE) and LoadInteger(Evo_Tab, GetHandleId(v), 19) != EvoT_N + 1 then
                    call SaveInteger(Evo_Tab, GetHandleId(v), 19, EvoT_N + 1)
                    if (DevJefe != null and v == DevJefe) or (DevJefeB != null and v == DevJefeB) or (DevJefeC != null and v == DevJefeC) or RazaJ_K(GetUnitTypeId(v)) >= 0 then
                        call SetWidgetLife(v, GetWidgetLife(v) + 0.0015 * GetUnitState(v, UNIT_STATE_MAX_LIFE))
                    else
                        call SetWidgetLife(v, GetWidgetLife(v) + 0.005 * GetUnitState(v, UNIT_STATE_MAX_LIFE))
                    endif
                endif
            endloop
''')
cambia('set Evo_ValTx[20] = "|cffffa040Élites|r: 2 % de vida/s a 450"',
       'set Evo_ValTx[20] = "|cffffa040Élites|r: 0,5 % de vida/s a 450 (jefe 0,15 %), sin sumarse"')
# Oro de wave y de misión.
cambia('''    // v30j: cartas Evo de los enemigos para la wave siguiente. v34l: se ven a la izquierda (EvoK_Hud).
    call Evo_Sortear()
''', '''    // v30j: cartas Evo de los enemigos para la wave siguiente. v34l: se ven a la izquierda (EvoK_Hud).
    call Evo_Sortear()
    // v34z: 150 de oro a todos por la wave superada.
    call ExecuteFunc("Tnd_Wave")
''')
cambia('''        call Racha_Sonar("Sound\\\\Interface\\\\QuestCompleted.wav")
        call Res_Evento()
''', '''        call Racha_Sonar("Sound\\\\Interface\\\\QuestCompleted.wav")
        call Res_Evento()
        // v34z: 800 de oro a todos.
        call ExecuteFunc("Tnd_Mision")
''')

# ---------------- núcleo de la tienda ----------------
nueva('Tnd_OroBaja', '''
// v34z: cada enemigo caído, 2 de oro a todos (antes 2 común y 15 élite para quien mata, 150 por jefe a todos).
function Tnd_OroBaja takes integer k, unit u returns nothing
    local integer p = 0
    loop
        exitwhen p > 7
        if Game_On[p] then
            call Tnd_Oro(p, 2)
            set Tnd_GB[p] = Tnd_GB[p] + 2
        endif
        set p = p + 1
    endloop
endfunction

// v34z: wave superada, 150 a todos (con Botín).
function Tnd_Wave takes nothing returns nothing
    local integer p = 0
    local integer v = 0
    loop
        exitwhen p > 7
        if Game_On[p] then
            set v = Tnd_OroB(p, 150)
            set Tnd_GW[p] = Tnd_GW[p] + v
            call Chat_Aviso(Player(p), 6., "|cffffcc00+" + I2S(v) + " de oro|r por la wave.")
        endif
        set p = p + 1
    endloop
endfunction

// v34z: Misión Secreta cumplida, 800 a todos (con Botín).
function Tnd_Mision takes nothing returns nothing
    local integer p = 0
    local integer v = 0
    loop
        exitwhen p > 7
        if Game_On[p] then
            set v = Tnd_OroB(p, 800)
            set Tnd_GM[p] = Tnd_GM[p] + v
            call Chat_Aviso(Player(p), 8., "|cffffcc00+" + I2S(v) + " de oro|r por la Misión Secreta.")
        endif
        set p = p + 1
    endloop
endfunction
''')
nueva('Tnd_Mapa', '''
// Mapa superado (Pod_Premio, jugador Tnd_JP). v34z: 1000 (con Botín) y lo ganado en el mapa por partes.
function Tnd_Mapa takes nothing returns nothing
    local integer p = Tnd_JP
    local integer v = Tnd_OroB(p, 1000)
    call Chat_Aviso(Player(p), 15., "|cffffcc00+" + I2S(v) + " de oro|r por el mapa. En este mapa: bajas " + I2S(Tnd_GB[p]) + ", waves " + I2S(Tnd_GW[p]) + ", misión " + I2S(Tnd_GM[p]) + ", mapa " + I2S(v) + " (total " + I2S(Tnd_GB[p] + Tnd_GW[p] + Tnd_GM[p] + v) + "). Tienda en el menú de escenarios.")
    set Tnd_GB[p] = 0
    set Tnd_GW[p] = 0
    set Tnd_GM[p] = 0
endfunction
''')
ed('Tnd_Txt', [('return "+10 % del oro de bajas, jefes y mapas"', 'return "+10 % del oro de waves, misión y mapa"')])
antes('Tnd_Subir', '''
// v34z: mapas superados que pide el nivel n de m (0: ninguno).
function Tnd_Req takes integer m, integer n returns integer
    return Tnd_ReqT[m * 8 + n]
endfunction
''')
ed('Tnd_Subir', [('    if n >= Tnd_Max[m] or (m >= 6 and GetUnitTypeId(Game_Hero[p]) == 0) then\n',
                  '    if n >= Tnd_Max[m] or (m >= 6 and GetUnitTypeId(Game_Hero[p]) == 0) or (not Tnd_SinReq and Etapa_Hechas < Tnd_Req(m, n + 1)) then\n')])
ed('Tnd_Comprar', [('''    set c = Tnd_Precio(m, n)
''', '''    if Etapa_Hechas < Tnd_Req(m, n + 1) then
        if not Tnd_Calla then
            call Chat_Aviso(Player(p), 6., Tnd_Nombre(p, m) + " nivel " + I2S(n + 1) + " pide " + I2S(Tnd_Req(m, n + 1)) + " mapas superados (llevas " + I2S(Etapa_Hechas) + ").")
        endif
        return false
    endif
    set c = Tnd_Precio(m, n)
''')])
ed('Tnd_Todo', [('''    local integer m = 0
''', '''    local integer m = 0
    set Tnd_SinReq = true
'''), ('''    call Chat_Aviso(Player(Tnd_JP), 10., "-poderes''', '''    set Tnd_SinReq = false
    call Chat_Aviso(Player(Tnd_JP), 10., "-poderes''')])
ed('Tnd_Chat', [('''    elseif SubString(s, 0, 9) == "-comprar " then''', '''    elseif s == "-evo" then
        call Evo_RobarYa()
        call Chat_Aviso(Player(p), 6., "-evo: 4 cartas más para los enemigos (" + I2S(Evo_PN) + ").")
    elseif SubString(s, 0, 9) == "-comprar " then''')])
ed('Tnd_Init', [('''        call TriggerRegisterPlayerChatEvent(t, Player(k), "-oro", true)
''', '''        call TriggerRegisterPlayerChatEvent(t, Player(k), "-oro", true)
        call TriggerRegisterPlayerChatEvent(t, Player(k), "-evo", true)
'''), ('''    call Tnd_Hueco(19, 1, 2, 2)
''', '''    call Tnd_Hueco(19, 1, 2, 2)
    // v34z: mapas superados por nivel (de 1 a 5; Q W E R empiezan en 1).
    call Tnd_R(0, 0, 0, 2, 4, 7)
    call Tnd_R(1, 0, 0, 2, 4, 7)
    call Tnd_R(2, 0, 0, 2, 4, 7)
    call Tnd_R(3, 0, 3, 6, 9, 0)
    call Tnd_R(4, 0, 2, 5, 0, 0)
    call Tnd_R(5, 0, 2, 4, 7, 0)
    call Tnd_R(6, 0, 1, 3, 5, 7)
    call Tnd_R(7, 0, 2, 4, 6, 8)
    call Tnd_R(9, 0, 2, 4, 6, 8)
    call Tnd_R(10, 0, 2, 4, 6, 0)
    call Tnd_R(11, 0, 1, 3, 5, 7)
    call Tnd_R(12, 0, 2, 4, 6, 8)
    call Tnd_R(14, 0, 3, 6, 0, 0)
    call Tnd_R(15, 0, 3, 6, 0, 0)
    call Tnd_R(18, 0, 1, 3, 5, 7)
    call Tnd_R(20, 0, 4, 0, 0, 0)
''')])
antes('Tnd_Init', '''
function Tnd_R takes integer m, integer a, integer b, integer c, integer d, integer e returns nothing
    set Tnd_ReqT[m * 8 + 1] = a
    set Tnd_ReqT[m * 8 + 2] = b
    set Tnd_ReqT[m * 8 + 3] = c
    set Tnd_ReqT[m * 8 + 4] = d
    set Tnd_ReqT[m * 8 + 5] = e
endfunction
''')

# ---------------- interfaz ----------------
antes('Tnd_Pintar', '''
// v34z: hueco i de la pestaña ENEMIGOS.
// Rejilla de los huecos de mejora (8 columnas) con una fila intermedia: las pares caen sobre las placas TndHitI.
function Tnd_EX takes integer i returns real
    return 170. + 118. * ModuloInteger(i, 8)
endfunction

function Tnd_EY takes integer i returns real
    return 285. + 87.5 * (i / 8)
endfunction

// Hueco de mejora (fila*8 + j) con placa en alguna página.
function Tnd_HayPlaca takes integer k returns boolean
    return Tnd_SlotM[k] >= 0 or Tnd_SlotM[24 + k] >= 0
endfunction

function Tnd_EGrupo takes integer c returns string
    if c <= 5 then
        return "|cffff8070Daño|r"
    elseif c <= 10 then
        return "|cff78beffParámetros|r"
    elseif c <= 17 then
        return "|cffc88cffHabilidad|r"
    endif
    return "|cffffc85aConducta|r"
endfunction

// v34z: textos de la pestaña ENEMIGOS (sincronía; Tnd_Pintar los pone en local).
function Tnd_PintarE takes integer p returns nothing
    local integer t = Evo_Tier()
    local real e = Evo_Esc[t]
    local integer i = Tnd_ESel[p]
    local integer c
    local string s = ""
    local integer k
    call Tnd_Fijar(1, "|cffd9edffMEJORAS DE LOS ENEMIGOS|r  |cff9aa8b8(" + I2S(Evo_PN) + " de 36, nivel " + I2S(t) + " de 7; sube cada 2 mapas)|r", 0.016, 110., 196., false)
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
    call Tnd_Fijar(29, "|cff9aa8b8PODERES Y ARMA|r", 0.016, 235., 723., true)
    call Tnd_Fijar(30, "|cff9aa8b8PARÁMETROS|r", 0.016, 480., 723., true)
    call Tnd_Fijar(31, "|cffffe9a0ENEMIGOS|r", 0.016, 725., 723., true)
    call Tnd_Fijar(18, "|cffffcc00Oro: " + I2S(GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD)) + "|r", 0.017, 1370., 192., true)
    if Evo_PN == 0 then
        call Tnd_Fijar(19, "|cffffcc00Sin mejoras|r", 0.02, 1370., 388., true)
        call Tnd_Fijar(20, "", 0.015, 1370., 420., true)
        call Tnd_Partir("Los enemigos ganan 4 mejoras permanentes en cada mapa.", 46)
        call Tnd_Fijar(27, "", 0.016, 1370., 632., true)
        call Tnd_Fijar(28, "", 0.019, 1370., 689., true)
        return
    endif
    set c = Evo_Perm[i]
    call Tnd_Fijar(19, "|cffffcc00" + Evo_Nom[c] + "|r", 0.02, 1370., 388., true)
    call Tnd_Fijar(20, Tnd_EGrupo(c), 0.015, 1370., 420., true)
    if c <= 10 then
        set s = "|cffff6060Jefe|r " + Evo_Num(c, Evo_V[c * 3] * e) + "|n|cffffa040Élites|r " + Evo_Num(c, Evo_V[c * 3 + 1] * e) + "|n|cffffe080Comunes|r " + Evo_Num(c, Evo_V[c * 3 + 2] * e)
    else
        set s = Evo_ValTx[c]
    endif
    call Tnd_Partir(Evo_Fr[c] + "|n" + s, 46)
    call Tnd_Fijar(27, "|cff9aa8b8Nivel enemigo " + I2S(t) + " de 7|r", 0.016, 1370., 632., true)
    if i >= Evo_PN - Evo_UltN then
        call Tnd_Fijar(28, "|cffffcc00NUEVA EN ESTE MAPA|r", 0.017, 1370., 689., true)
    else
        call Tnd_Fijar(28, "", 0.017, 1370., 689., true)
    endif
endfunction
''')
ed('Tnd_Pintar', [('''    if ab then
        if Tnd_PagV[p] == 0 then
''', '''    if ab and Tnd_PagV[p] == 2 then
        call Tnd_PintarE(p)
    elseif ab then
        call Tnd_Fijar(31, "|cff9aa8b8ENEMIGOS|r", 0.016, 725., 723., true)
        if Tnd_PagV[p] == 0 then
'''), ('''            if m >= 6 and GetUnitTypeId(Game_Hero[p]) == 0 then
                call Tnd_Fijar(28, "|cff808080TRAS EL MAPA 1|r", 0.017, 1370., 690., true)
''', '''            if m >= 6 and GetUnitTypeId(Game_Hero[p]) == 0 then
                call Tnd_Fijar(28, "|cff808080TRAS EL MAPA 1|r", 0.017, 1370., 690., true)
            elseif Etapa_Hechas < Tnd_Req(m, n + 1) then
                call Tnd_Fijar(27, "Cuesta |cffffcc00" + I2S(c) + "|r de oro · pide |cffff9050" + I2S(Tnd_Req(m, n + 1)) + " mapas|r (llevas " + I2S(Etapa_Hechas) + ")", 0.016, 1370., 632., true)
                call Tnd_Fijar(28, "|cff808080TRAS " + I2S(Tnd_Req(m, n + 1)) + " MAPAS|r", 0.017, 1370., 690., true)
'''), ('            exitwhen i > 30\n', '            exitwhen i > 31\n')])
# Los textos de Tnd_PintarE terminan con return antes de la descripción: la parte de las líneas queda fuera del if.
f = funcion('Tnd_Pintar')
a = f.index(U('        set i = 0\n        loop\n            exitwhen i > 5\n'))
b = f.index(U('    if GetLocalPlayer() == Player(p) then'))
bloque = f[a:b]
assert bloque.endswith('    endif\n'), bloque[-40:]
f2 = f[:a] + '    endif\n    if ab then\n' + bloque + f[b:]
src = src.replace(f, f2)

ed('Tnd_GrandePon', [('function Tnd_GrandePon takes integer p, integer m returns nothing\n',
                      'function Tnd_GrandeT takes integer p, integer tex returns nothing\n'),
                     ('Tnd_Icono(p, 1370., 300., 140., Tnd_Tex(p, m))', 'Tnd_Icono(p, 1370., 300., 140., tex)')])
despues('Tnd_GrandeT', '''
function Tnd_GrandePon takes integer p, integer m returns nothing
    call Tnd_GrandeT(p, Tnd_Tex(p, m))
endfunction

// v34z: icono grande y marco según la pestaña.
function Tnd_ElegidoPon takes integer p returns nothing
    local integer tex = 'DM04'
    if Tnd_PagV[p] == 2 then
        if Evo_PN > 0 then
            set tex = Evo_Tex[Evo_Perm[Tnd_ESel[p]]]
            call Sel_Mover(Tnd_Marca[p], Tnd_EX(Tnd_ESel[p]), Tnd_EY(Tnd_ESel[p]), 196.)
        endif
        if tex == 0 then
            set tex = 'DM04'
        endif
        call Tnd_GrandeT(p, tex)
    else
        call Sel_Mover(Tnd_Marca[p], Tnd_PX[Tnd_Sel[p]], Tnd_PY[Tnd_Sel[p]], 196.)
        call Tnd_GrandePon(p, Tnd_Sel[p])
    endif
endfunction
''')
nueva('Tnd_Crear', '''
function Tnd_Crear takes integer p returns nothing
    local integer m = 0
    local integer tex
    if Tnd_Panel[p] != null then
        return
    endif
    set Tnd_Panel[p] = Tnd_Modelo('utP0', 300., p)
    set Tnd_Panel1[p] = Tnd_Modelo('utP1', 300., p)
    set Tnd_Panel2[p] = Tnd_Modelo('utP2', 300., p)
    loop
        exitwhen m >= Tnd_N
        set Tnd_Ico[p * 32 + m] = Tnd_Icono(p, Tnd_PX[m], Tnd_PY[m], 84., Tnd_Tex(p, m))
        set m = m + 1
    endloop
    set m = 0
    loop
        exitwhen m >= Evo_PN or m >= 40
        set tex = Evo_Tex[Evo_Perm[m]]
        if tex == 0 then
            set tex = 'DM04'
        endif
        set Tnd_EIco[p * 40 + m] = Tnd_Icono(p, Tnd_EX(m), Tnd_EY(m), 70., tex)
        set m = m + 1
    endloop
    set Tnd_Grande[p] = Tnd_Icono(p, 1370., 300., 140., Tnd_Tex(p, Tnd_Sel[p]))
    set Tnd_Marca[p] = Tnd_Modelo('utM0', 196., p)
endfunction
''')
nueva('Tnd_Ver', '''
// v34y: sólo el panel y los iconos de la página abierta; el marco, si el elegido está en ella. v34z: y ENEMIGOS.
function Tnd_Ver takes integer p, boolean on returns nothing
    local integer m = 0
    local integer pg = Tnd_PagV[p]
    local real s = (0.544 / 718.18930543) * 300.
    local real s0 = 0.
    local real s1 = 0.
    local real s2 = 0.
    if Tnd_Panel[p] == null then
        return
    endif
    if on and pg == 0 then
        set s0 = s
    elseif on and pg == 1 then
        set s1 = s
    elseif on then
        set s2 = s
    endif
    call Esc_Pon(Tnd_Panel[p], s0, s0, s0)
    call Esc_Pon(Tnd_Panel1[p], s1, s1, s1)
    call Esc_Pon(Tnd_Panel2[p], s2, s2, s2)
    set s = 0.
    if on and ((pg < 2 and Tnd_Pag[Tnd_Sel[p]] == pg) or (pg == 2 and Evo_PN > 0)) then
        set s = (0.544 / 718.18930543) * 196.
    endif
    call Esc_Pon(Tnd_Marca[p], s, s, s)
    loop
        exitwhen m >= Tnd_N
        call Title_Show(Tnd_Ico[p * 32 + m], on and Tnd_Pag[m] == pg)
        set m = m + 1
    endloop
    set m = 0
    loop
        exitwhen m >= Evo_PN or m >= 40
        if Tnd_EIco[p * 40 + m] != null then
            call Title_Show(Tnd_EIco[p * 40 + m], on and pg == 2)
        endif
        set m = m + 1
    endloop
    call Title_Show(Tnd_Grande[p], on)
endfunction
''')
ed('Tnd_Abrir', [('''        call Sel_Mover(Tnd_Marca[p], Tnd_PX[Tnd_Sel[p]], Tnd_PY[Tnd_Sel[p]], 196.)
''', ''), ('''        call Tnd_GrandePon(p, Tnd_Sel[p])
''', '''        call Tnd_ElegidoPon(p)
''')])
ed('Tnd_Hit', [('''    if k == 20 then
''', '''    if k == 20 and Tnd_PagV[p] == 2 then
        return
    endif
    if k == 20 then
'''), ('''    elseif k == 30 or k == 31 then
        if Tnd_PagV[p] != k - 30 then
            set Tnd_PagV[p] = k - 30
            set Tnd_Sel[p] = Tnd_SlotM[Tnd_PagV[p] * 24]
            call UI_Click(p)
            call Sel_Mover(Tnd_Marca[p], Tnd_PX[Tnd_Sel[p]], Tnd_PY[Tnd_Sel[p]], 196.)
            call Tnd_GrandePon(p, Tnd_Sel[p])
            call Tnd_Ver(p, true)
''', '''    elseif k >= 30 and k <= 32 then
        if Tnd_PagV[p] != k - 30 then
            set Tnd_PagV[p] = k - 30
            if k < 32 then
                set Tnd_Sel[p] = Tnd_SlotM[Tnd_PagV[p] * 24]
            else
                set Tnd_ESel[p] = IMinBJ(Tnd_ESel[p], IMaxBJ(0, Evo_PN - 1))
            endif
            call UI_Click(p)
            call Tnd_ElegidoPon(p)
            call Tnd_Ver(p, true)
'''), ('''    if k >= 100 then
''', '''    // En ENEMIGOS, la placa de un hueco de mejora vale por la carta de la fila par que tiene encima.
    if k >= 100 and k < 200 and Tnd_PagV[p] == 2 then
        set k = 200 + ((k - 100) / 8) * 16 + ModuloInteger(k - 100, 8)
    endif
    if k >= 200 then
        if Tnd_PagV[p] == 2 and k - 200 < Evo_PN and k - 200 != Tnd_ESel[p] then
            set Tnd_ESel[p] = k - 200
            call UI_Click(p)
            call Tnd_ElegidoPon(p)
            call Tnd_Pintar(p)
        endif
        return
    endif
    if k >= 100 and Tnd_PagV[p] == 2 then
        return
    endif
    if k >= 100 then
''')])
ed('Tnd_Pistas', [('''            call Tnd_Track(p, "war3mapImported\\\\TndHitP.mdx", 480., 31)
''', '''            call Tnd_Track(p, "war3mapImported\\\\TndHitP.mdx", 480., 31)
            call Tnd_Track(p, "war3mapImported\\\\TndHitP.mdx", 725., 32)
            set k = 0
            loop
                exitwhen k >= 36
                if ModuloInteger(k / 8, 2) == 1 then
                    call Tnd_Track(p, "war3mapImported\\\\TndHitE" + I2S(k / 16) + ".mdx", Tnd_EX(k), 200 + k)
                elseif not Tnd_HayPlaca((k / 16) * 8 + ModuloInteger(k, 8)) then
                    call Tnd_Track(p, "war3mapImported\\\\TndHitI" + I2S(k / 16) + ".mdx", Tnd_EX(k), 200 + k)
                endif
                set k = k + 1
            endloop
''')])
ed('Tnd_MenuIni', [('        exitwhen i > 30\n', '        exitwhen i > 31\n'), ('''    if Tnd_HT == null then
''', '''    // v34z: las 4 cartas de los enemigos para este mapa (también en el primer menú).
    call Evo_Robar()
    set i = 0
    loop
        exitwhen i > 7
        set Tnd_ESel[i] = IMaxBJ(0, Evo_PN - Evo_UltN)
        set i = i + 1
    endloop
    set i = 0
    if Tnd_HT == null then
''')])
ed('Tnd_MenuCerrar', [('        exitwhen i > 30\n', '        exitwhen i > 31\n')])
ed('Tnd_MenuFin', [('            call Tnd_Quitar(Tnd_Panel1[p])\n', '''            call Tnd_Quitar(Tnd_Panel1[p])
            call Tnd_Quitar(Tnd_Panel2[p])
            set Tnd_Panel2[p] = null
            set m = 0
            loop
                exitwhen m >= 40
                if Tnd_EIco[p * 40 + m] != null then
                    call Tnd_Quitar(Tnd_EIco[p * 40 + m])
                    set Tnd_EIco[p * 40 + m] = null
                endif
                set m = m + 1
            endloop
'''), ('        exitwhen p > 30\n', '        exitwhen p > 31\n')])
cambia('v34y: 21 mejoras en dos páginas, iconos opacos.',
       'v34y: 21 mejoras en dos páginas, iconos opacos. v34z: enemigos permanentes, oro y requisitos.')
assert 'v34z:' in src
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v34z: cambio de bytes', len(src) - len(Path(sys.argv[1]).read_bytes()))
