// v34w: interfaz de la tienda en el menú de escenarios (Leon). Botón abajo a la derecha (todos lo ven; placa de clic
// propia de cada jugador). Al abrirla, cada jugador ve sólo la suya: cuadro izquierdo con los iconos por secciones,
// cuadro derecho con el elegido en grande, su nivel, lo que da el siguiente, el precio y comprar. Piezas con dueño
// (UI_HT 4: escala local), textos en un juego común de texttags puestos en local con cadenas calculadas en sincronía.
// Modelos y posiciones: scripts/tienda_v34w.py. Texttags: 0 botón, 1-3 secciones, 4-17 niveles de los iconos,
// 18 oro, 19 nombre, 20 nivel, 21-26 descripción, 27 precio, 28 comprar.

// Largo visible (sin |cffxxxxxx ni |r).
function Tnd_Largo takes string s returns integer
    local integer i = 0
    local integer n = 0
    local integer l = StringLength(s)
    local string c
    loop
        exitwhen i >= l
        set c = SubString(s, i, i + 1)
        if c == "|" and SubString(s, i + 1, i + 2) == "c" then
            set i = i + 10
        elseif c == "|" and SubString(s, i + 1, i + 2) == "r" then
            set i = i + 2
        else
            set n = n + 1
            set i = i + 1
        endif
    endloop
    return n
endfunction

// Parte s en líneas de unos w caracteres (por espacios; |n fuerza salto) en Tnd_Lin[0..5].
function Tnd_Partir takes string s, integer w returns nothing
    local integer i = 0
    local integer l = StringLength(s)
    local integer ini = 0
    local integer esp = -1
    local integer n = 0
    local string c
    set Tnd_NLin = 0
    loop
        exitwhen i >= l or Tnd_NLin >= 6
        set c = SubString(s, i, i + 1)
        if c == "|" and SubString(s, i + 1, i + 2) == "n" then
            set Tnd_Lin[Tnd_NLin] = SubString(s, ini, i)
            set Tnd_NLin = Tnd_NLin + 1
            set ini = i + 2
            set i = ini
            set n = 0
            set esp = -1
        else
            if c == " " then
                set esp = i
            endif
            if c == "|" and SubString(s, i + 1, i + 2) == "c" then
                set i = i + 10
            elseif c == "|" and SubString(s, i + 1, i + 2) == "r" then
                set i = i + 2
            else
                set n = n + 1
                set i = i + 1
            endif
            if n > w and esp > ini then
                set Tnd_Lin[Tnd_NLin] = SubString(s, ini, esp)
                set Tnd_NLin = Tnd_NLin + 1
                set ini = esp + 1
                set i = ini
                set n = 0
                set esp = -1
            endif
        endif
    endloop
    if Tnd_NLin < 6 and ini < l then
        set Tnd_Lin[Tnd_NLin] = SubString(s, ini, l)
        set Tnd_NLin = Tnd_NLin + 1
    endif
endfunction

// Texto i (en sincronía; Tnd_Poner lo aplica en local). py: borde de arriba; centro: centrado en px.
function Tnd_Fijar takes integer i, string s, real size, real px, real py, boolean centro returns nothing
    local real w = 0.
    if centro then
        set w = Tnd_Largo(s) * 0.43 * size * 1080.
    endif
    set Tnd_S[i] = s
    set Tnd_SZ[i] = size * Sel_TxF
    set Tnd_TX[i] = Sel_PX(px - w / 2. + 150. * size, 150.)
    set Tnd_TZ[i] = Sel_PZ(py + 0.75 * 1080. * size, 150.) - Sel_GZ
endfunction

function Tnd_Poner takes integer i returns nothing
    call SetTextTagText(Tnd_Tx[i], Tnd_S[i], Tnd_SZ[i])
    call SetTextTagPos(Tnd_Tx[i], Tnd_TX[i], Sel_EY + 150., Tnd_TZ[i])
endfunction

function Tnd_NivV takes integer p, integer m returns integer
    if m <= 3 then
        return IMaxBJ(1, Tnd_Niv[p * 16 + m])
    endif
    return Tnd_Niv[p * 16 + m]
endfunction

function Tnd_Tex takes integer p, integer m returns integer
    local integer x
    if m <= 3 then
        set x = Tnd_X(p, m)
        if x >= 0 and Cua_Tex[x] != 0 then
            return Cua_Tex[x]
        endif
        return 'DM04'
    endif
    return Tnd_TexF[m]
endfunction

// Textos del jugador p (Men_On: el botón; abierta: todo lo demás).
function Tnd_Pintar takes integer p returns nothing
    local integer m = Tnd_Sel[p]
    local integer n = Tnd_NivV(p, m)
    local integer k
    local integer c
    local integer i
    local integer oro = GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD)
    local boolean ab = Tnd_Ab[p] and Men_On
    local string s
    if ab then
        call Tnd_Fijar(0, "|cffffe9a0CERRAR|r", 0.02, 1795., 748., true)
    else
        call Tnd_Fijar(0, "|cffffe9a0TIENDA|r", 0.02, 1795., 748., true)
    endif
    if ab then
        call Tnd_Fijar(1, "|cffd9edffHABILIDADES|r", 0.016, 110., 196., false)
        call Tnd_Fijar(2, "|cffd9edffAGREGADOS|r", 0.016, 110., 371., false)
        call Tnd_Fijar(3, "|cffd9edffVIDA Y PARÁMETROS|r", 0.016, 110., 546., false)
        set k = 0
        loop
            exitwhen k >= Tnd_N
            set i = Tnd_NivV(p, k)
            if i >= Tnd_Max[k] then
                set s = "|cffffcc00" + I2S(i) + "/" + I2S(Tnd_Max[k]) + "|r"
            elseif i == 0 then
                set s = "|cff808080" + I2S(i) + "/" + I2S(Tnd_Max[k]) + "|r"
            else
                set s = "|cffd9edff" + I2S(i) + "/" + I2S(Tnd_Max[k]) + "|r"
            endif
            call Tnd_Fijar(4 + k, s, 0.013, Tnd_PX[k], Tnd_PY[k] + 52., true)
            set k = k + 1
        endloop
        call Tnd_Fijar(18, "|cffffcc00Oro: " + I2S(oro) + "|r", 0.017, 1370., 186., true)
        call Tnd_Fijar(19, "|cffffcc00" + Tnd_Nombre(p, m) + "|r", 0.02, 1370., 388., true)
        if n >= Tnd_Max[m] then
            call Tnd_Fijar(20, "|cff9aa8b8Nivel " + I2S(n) + " / " + I2S(Tnd_Max[m]) + " (máximo)|r", 0.015, 1370., 420., true)
            call Tnd_Partir("Ya tiene todo lo que da la tienda.", 46)
            call Tnd_Fijar(27, "|cffffcc00Nivel máximo|r", 0.016, 1370., 632., true)
            call Tnd_Fijar(28, "|cff808080MÁXIMO|r", 0.019, 1370., 689., true)
        else
            set c = Tnd_Precio(m, n)
            call Tnd_Fijar(20, "|cff9aa8b8Nivel " + I2S(n) + " / " + I2S(Tnd_Max[m]) + "|r", 0.015, 1370., 420., true)
            call Tnd_Partir("|cffffcc00Siguiente nivel:|r " + Tnd_Txt(p, m) + ".", 46)
            call Tnd_Fijar(27, "Cuesta |cffffcc00" + I2S(c) + "|r de oro", 0.016, 1370., 632., true)
            if m >= 6 and GetUnitTypeId(Game_Hero[p]) == 0 then
                call Tnd_Fijar(28, "|cff808080TRAS EL MAPA 1|r", 0.017, 1370., 690., true)
            elseif oro < c then
                call Tnd_Fijar(28, "|cffff7070FALTA ORO|r", 0.019, 1370., 689., true)
            else
                call Tnd_Fijar(28, "|cff90ff90COMPRAR|r", 0.019, 1370., 689., true)
            endif
        endif
        set i = 0
        loop
            exitwhen i > 5
            set s = ""
            if i < Tnd_NLin then
                set s = Tnd_Lin[i]
            endif
            call Tnd_Fijar(21 + i, s, 0.0145, 1152., 455. + 27. * i, false)
            set i = i + 1
        endloop
    endif
    if GetLocalPlayer() == Player(p) then
        if Men_On then
            call Tnd_Poner(0)
        endif
        set i = 1
        loop
            exitwhen i > 28
            if ab then
                call Tnd_Poner(i)
            endif
            call SetTextTagVisibility(Tnd_Tx[i], ab)
            set i = i + 1
        endloop
        // El nombre del escenario (sobre la esfera) quedaría encima del cuadro izquierdo.
        call SetTextTagVisibility(Sel_Tx[4], not ab)
        call SetTextTagVisibility(Sel_Tx[5], not ab)
    endif
endfunction

function Tnd_Modelo takes integer id, real r, integer p returns unit
    local unit u = Sel_Modelo(id, r)
    call SaveInteger(UI_HT, 4, GetHandleId(u), p + 1)
    call Esc_Pon(u, 0., 0., 0.)
    set bj_lastCreatedUnit = u
    set u = null
    return bj_lastCreatedUnit
endfunction

function Tnd_Icono takes integer p, real px, real py, real w, integer tex returns unit
    local unit u = Title_Pic('uidb', px, py, w, w, 280., tex)
    call SaveInteger(UI_HT, 4, GetHandleId(u), p + 1)
    call Sel_Mover(u, px, py, 280.)
    call Title_Show(u, false)
    set bj_lastCreatedUnit = u
    set u = null
    return bj_lastCreatedUnit
endfunction

// Piezas de p (la primera vez que la abre en este menú; Tnd_MenuFin las quita).
function Tnd_Crear takes integer p returns nothing
    local integer m = 0
    if Tnd_Panel[p] != null then
        return
    endif
    set Tnd_Panel[p] = Tnd_Modelo('utP0', 300., p)
    loop
        exitwhen m >= Tnd_N
        set Tnd_Ico[p * 16 + m] = Tnd_Icono(p, Tnd_PX[m], Tnd_PY[m], 84., Tnd_Tex(p, m))
        set m = m + 1
    endloop
    set Tnd_Grande[p] = Tnd_Icono(p, 1370., 300., 140., Tnd_Tex(p, Tnd_Sel[p]))
    set Tnd_Marca[p] = Tnd_Modelo('utM0', 278., p)
endfunction

function Tnd_Ver takes integer p, boolean on returns nothing
    local integer m = 0
    local real s = 0.
    if Tnd_Panel[p] == null then
        return
    endif
    if on then
        set s = (0.544 / 718.18930543) * 300.
    endif
    call Esc_Pon(Tnd_Panel[p], s, s, s)
    if on then
        set s = (0.544 / 718.18930543) * 278.
    endif
    call Esc_Pon(Tnd_Marca[p], s, s, s)
    loop
        exitwhen m >= Tnd_N
        call Title_Show(Tnd_Ico[p * 16 + m], on)
        set m = m + 1
    endloop
    call Title_Show(Tnd_Grande[p], on)
endfunction

function Tnd_Abrir takes integer p, boolean on returns nothing
    if on then
        call Tnd_Crear(p)
        call Sel_Mover(Tnd_Marca[p], Tnd_PX[Tnd_Sel[p]], Tnd_PY[Tnd_Sel[p]], 278.)
        call Title_Skin(Tnd_Grande[p], Tnd_Tex(p, Tnd_Sel[p]))
    endif
    set Tnd_Ab[p] = on
    call Tnd_Ver(p, on)
    call Tnd_Pintar(p)
endfunction

function Tnd_Hit takes nothing returns nothing
    local integer h = GetHandleId(GetTriggeringTrackable())
    local integer k = LoadInteger(Tnd_HT, h, 0)
    local integer p = LoadInteger(Tnd_HT, h, 1)
    if not Men_On then
        return
    endif
    if k == 21 then
        call UI_Click(p)
        call Tnd_Abrir(p, not Tnd_Ab[p])
        return
    endif
    if not Tnd_Ab[p] then
        return
    endif
    if k == 20 then
        set Tnd_Calla = true
        if Tnd_Comprar(p, Tnd_Sel[p]) then
            call UI_Click(p)
        else
            call UI_Error(p)
        endif
        set Tnd_Calla = false
        call Tnd_Pintar(p)
    elseif k >= 0 and k < Tnd_N and k != Tnd_Sel[p] then
        set Tnd_Sel[p] = k
        call UI_Click(p)
        call Sel_Mover(Tnd_Marca[p], Tnd_PX[k], Tnd_PY[k], 278.)
        call Title_Skin(Tnd_Grande[p], Tnd_Tex(p, k))
        call Tnd_Pintar(p)
    endif
endfunction

// Placa de clic de p (sólo su cliente tiene el modelo) a 140 delante del ojo del menú.
function Tnd_Track takes integer p, string model, real px, integer k returns nothing
    local string path = ""
    local trackable t
    if GetLocalPlayer() == Player(p) then
        set path = model
    endif
    set t = CreateTrackable(path, Sel_PX(px, 140.), Sel_EY + 140., 0.)
    call SaveInteger(Tnd_HT, GetHandleId(t), 0, k)
    call SaveInteger(Tnd_HT, GetHandleId(t), 1, p)
    call TriggerRegisterTrackableHitEvent(Tnd_HitT, t)
    set t = null
endfunction

// Una vez por jugador (los trackables no se pueden quitar).
function Tnd_Pistas takes nothing returns nothing
    local integer p = 0
    local integer m
    loop
        exitwhen p > 7
        if not Tnd_TrHecho[p] and GetPlayerController(Player(p)) == MAP_CONTROL_USER and GetPlayerSlotState(Player(p)) == PLAYER_SLOT_STATE_PLAYING then
            set Tnd_TrHecho[p] = true
            set m = 0
            loop
                exitwhen m >= Tnd_N
                call Tnd_Track(p, "war3mapImported\\TndHitI" + I2S(Tnd_Fila[m]) + ".mdx", Tnd_PX[m], m)
                set m = m + 1
            endloop
            call Tnd_Track(p, "war3mapImported\\TndHitC.mdx", 1370., 20)
            call Tnd_Track(p, "war3mapImported\\TndHitB.mdx", 1760., 21)
        endif
        set p = p + 1
    endloop
endfunction

// Men_ApFin (ya con Men_On): botón, textos y placas.
function Tnd_MenuIni takes nothing returns nothing
    local integer i = 0
    if Tnd_HT == null then
        set Tnd_HT = InitHashtable()
        set Tnd_HitT = CreateTrigger()
        call TriggerAddAction(Tnd_HitT, function Tnd_Hit)
    endif
    loop
        exitwhen i > 28
        set Tnd_Tx[i] = CreateTextTag()
        call SetTextTagPermanent(Tnd_Tx[i], true)
        call SetTextTagVisibility(Tnd_Tx[i], false)
        set i = i + 1
    endloop
    set Tnd_Boton = Sel_Modelo('utB0', 300.)
    call Tnd_Pistas()
    set i = 0
    loop
        exitwhen i > 7
        set Tnd_Ab[i] = false
        call Tnd_Pintar(i)
        set i = i + 1
    endloop
    call SetTextTagVisibility(Tnd_Tx[0], true)
endfunction

// Men_Elegir: se cierran todas y se va el botón.
function Tnd_MenuCerrar takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i > 7
        if Tnd_Ab[i] then
            set Tnd_Ab[i] = false
            call Tnd_Ver(i, false)
        endif
        set i = i + 1
    endloop
    set i = 0
    loop
        exitwhen i > 28
        call SetTextTagVisibility(Tnd_Tx[i], false)
        set i = i + 1
    endloop
    if Tnd_Boton != null then
        call Esc_Pon(Tnd_Boton, 0., 0., 0.)
    endif
endfunction

function Tnd_Quitar takes unit u returns nothing
    local integer h = GetHandleId(u)
    if u != null then
        call FlushChildHashtable(Title_HT, h)
        call FlushChildHashtable(Esc_HT, h)
        call RemoveSavedInteger(UI_HT, 4, h)
        call RemoveUnit(u)
    endif
endfunction

// Men_Fin: fuera piezas y textos.
function Tnd_MenuFin takes nothing returns nothing
    local integer p = 0
    local integer m
    loop
        exitwhen p > 7
        if Tnd_Panel[p] != null then
            call Tnd_Quitar(Tnd_Panel[p])
            call Tnd_Quitar(Tnd_Marca[p])
            call Tnd_Quitar(Tnd_Grande[p])
            set m = 0
            loop
                exitwhen m >= Tnd_N
                call Tnd_Quitar(Tnd_Ico[p * 16 + m])
                set Tnd_Ico[p * 16 + m] = null
                set m = m + 1
            endloop
            set Tnd_Panel[p] = null
            set Tnd_Marca[p] = null
            set Tnd_Grande[p] = null
        endif
        set Tnd_Ab[p] = false
        set p = p + 1
    endloop
    set p = 0
    loop
        exitwhen p > 28
        if Tnd_Tx[p] != null then
            call DestroyTextTag(Tnd_Tx[p])
            set Tnd_Tx[p] = null
        endif
        set p = p + 1
    endloop
    call Tnd_Quitar(Tnd_Boton)
    set Tnd_Boton = null
endfunction

