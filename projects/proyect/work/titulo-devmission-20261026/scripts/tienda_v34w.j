// v34w: la R con 4 niveles (recarga 90/75/60/45 s, 50 de maná); técnicas por el personaje elegido aunque aún no
// haya cuerpo (primer menú). v34v: tienda (fase 1, sin interfaz). Mejoras m: 0-3 Q W E R (nivel 1-5; el 5 es la forma cargada), 4 Carga (0-3),
// 5 Ráfaga (0-4), 6 Vitalidad, 7 Filo, 8 Zancada, 9 Golpe de suerte, 10 Evasión, 11 Regeneración, 12 Sed de sangre,
// 13 Dash. Precio del siguiente nivel con el nivel actual n.
function Tnd_Precio takes integer m, integer n returns integer
    if m <= 2 then
        return 200 * n
    elseif m == 3 then
        return 300 * n
    elseif m == 4 then
        return 300 + 200 * n + 50 * n * (n - 1)
    elseif m == 5 then
        return 250 + 200 * n + 25 * n * (n - 1)
    endif
    return 150 * (n + 1)
endfunction

function Tnd_Oro takes integer p, integer n returns nothing
    call SetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD, GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD) + n)
endfunction

// Baja: común 2 y élite 15 para quien mata; jefe 150 para todos.
function Tnd_OroBaja takes integer k, unit u returns nothing
    local integer id = GetUnitTypeId(u)
    local integer p = 0
    if (DevJefe != null and u == DevJefe) or (DevJefeB != null and u == DevJefeB) or (DevJefeC != null and u == DevJefeC) or RazaJ_K(id) >= 0 or u == Jefe_Elite then
        loop
            exitwhen p > 7
            if Game_On[p] then
                call Tnd_Oro(p, 150)
            endif
            set p = p + 1
        endloop
    elseif RazaE_K(id) >= 0 then
        call Tnd_Oro(k, 15)
    else
        call Tnd_Oro(k, 2)
    endif
endfunction

// Mapa superado (Pod_Premio, jugador Tnd_JP).
function Tnd_Mapa takes nothing returns nothing
    call Tnd_Oro(Tnd_JP, 300)
    call Chat_Aviso(Player(Tnd_JP), 10., "|cffffcc00+300 de oro|r por el mapa. Mejoras en la tienda del menú de escenarios (abajo a la derecha).")
endfunction

// Técnicas del jugador: las del cuerpo o, si aún no lo hay (primer menú), las del personaje elegido.
function Tnd_Rango takes integer p returns nothing
    local integer r
    call Tec_Rango(p)
    if Tec_N == 0 and Sel_Pick[p] >= 0 and Sel_Pick[p] <= 8 then
        set r = Pj_Fila(Sel_Id[Sel_Pick[p]])
        if r >= 0 then
            set Tec_A = Pj_TecA[r]
            set Tec_N = Pj_TecN[r]
        endif
    endif
endfunction

function Tnd_X takes integer p, integer k returns integer
    local integer x
    call Tnd_Rango(p)
    set x = Tec_A
    loop
        exitwhen x >= Tec_A + Tec_N
        if Tec_Key(x) == k then
            return x
        endif
        set x = x + 1
    endloop
    return -1
endfunction

function Tnd_Nombre takes integer p, integer m returns string
    local integer x
    if m <= 3 then
        set x = Tnd_X(p, m)
        if x >= 0 then
            return Cua_Nom[x] + " (" + SubString("QWER", m, m + 1) + ")"
        endif
    endif
    return Tnd_Nom[m]
endfunction

// Lo que da el siguiente nivel.
function Tnd_Txt takes integer p, integer m returns string
    local integer n = Tnd_Niv[p * 16 + m] + 1
    local integer x
    if m <= 3 then
        set n = IMaxBJ(1, Tnd_Niv[p * 16 + m]) + 1
        set x = Tnd_X(p, m)
        if n >= 5 then
            return "su forma cargada (todos los niveles y su añadido)"
        elseif x >= 0 and m == 3 then
            return Tec_MejTxt(x, n - 2, m) + "; recarga " + I2S(105 - 15 * n) + " s"
        elseif x >= 0 then
            return Tec_MejTxt(x, n - 2, m)
        endif
        return ""
    elseif m == 4 then
        if n >= 3 then
            return "se llena en 3 s y el disparo cargado hace ×15 y es más grande"
        endif
        return "se llena sola en " + I2S(6 - n) + " s; llena, la A dispara el misil cargado"
    elseif m == 5 then
        return "escopeta y franco 1,5 s con tu disparo; recarga " + I2S(20 - 3 * n) + " s"
    elseif m == 6 then
        return "+100 de vida máxima"
    elseif m == 7 then
        return "+10 % de daño"
    elseif m == 8 then
        return "+20 de velocidad"
    elseif m == 9 then
        return "+5 % de crítico"
    elseif m == 10 then
        return "+5 % de evasión"
    elseif m == 11 then
        return "+2 de vida por segundo"
    elseif m == 12 then
        return "robas el 1 % más del daño"
    endif
    return "dash: -10 % de recarga y +10 % de distancia"
endfunction

// Aplica el nivel recién comprado de m.
function Tnd_Aplicar takes integer p, integer m returns nothing
    local unit u = Game_Hero[p]
    local integer e
    if m <= 3 then
        call Tec_Recalc(p)
    elseif m == 4 then
        set Pod_Mejora[p] = Tnd_Niv[p * 16 + 4] >= 3
        set Pod_Sucio[p] = true
    elseif m == 6 then
        call BM_VidaMax(u, 100)
        set Her_CVida[p] = Her_CVida[p] + 100
        call SetWidgetLife(u, GetWidgetLife(u) + 100.)
    elseif m == 7 then
        set Her_Filo[p] = Her_Filo[p] + 0.1
    elseif m == 8 then
        call SetUnitMoveSpeed(u, GetUnitMoveSpeed(u) + 20)
        set Her_Zancada[p] = Her_Zancada[p] + 20
        if Game_Pair[p] != 0 then
            set s__GroundMotion_speed[s__RapidPair_motion[Game_Pair[p]]] = ( 350. + Her_Zancada[p] ) * ( 1. - Mal_VelD[p] )
        endif
    elseif m == 9 then
        set Her_Crit[p] = Her_Crit[p] + 0.05
    elseif m == 10 then
        set e = IMinBJ(50, Her_Evasion[p] + 5)
        if Her_Evasion[p] >= 5 then
            call UnitRemoveAbility(u, 'SpE0' + Her_Evasion[p] / 5 - 1)
        endif
        set Her_Evasion[p] = e
        call UnitAddAbility(u, 'SpE0' + e / 5 - 1)
        call UnitMakeAbilityPermanent(u, true, 'SpE0' + e / 5 - 1)
    elseif m == 11 then
        call BM_Add(u, 2, 2)
        set Her_CReg[p] = Her_CReg[p] + 2
    elseif m == 12 then
        set Her_Robo[p] = Her_Robo[p] + 0.01
    elseif m == 13 then
        set Dash_RecRed[p] = RMinBJ(1. - 3.5 / 6., Dash_RecRed[p] + 0.1)
        set Dash_DistB[p] = RMinBJ(0.6, Dash_DistB[p] + 0.1)
    endif
    set u = null
endfunction

// Sube m un nivel sin mirar el oro.
function Tnd_Subir takes integer p, integer m returns boolean
    local integer n = Tnd_Niv[p * 16 + m]
    if m <= 3 then
        set n = IMaxBJ(1, n)
    endif
    if n >= Tnd_Max[m] or (m >= 6 and GetUnitTypeId(Game_Hero[p]) == 0) then
        return false
    endif
    set Tnd_Niv[p * 16 + m] = n + 1
    call Tnd_Aplicar(p, m)
    return true
endfunction

// Compra: comprueba el oro, sube y avisa. Devuelve si se compró.
function Tnd_Comprar takes integer p, integer m returns boolean
    local integer n = Tnd_Niv[p * 16 + m]
    local integer c
    local string t
    if m < 0 or m >= Tnd_N then
        return false
    endif
    if m <= 3 then
        set n = IMaxBJ(1, n)
    endif
    if n >= Tnd_Max[m] then
        if not Tnd_Calla then
            call Chat_Aviso(Player(p), 6., Tnd_Nombre(p, m) + " ya está al máximo.")
        endif
        return false
    endif
    set c = Tnd_Precio(m, n)
    if GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD) < c then
        if not Tnd_Calla then
            call Chat_Aviso(Player(p), 6., "Te falta oro: " + Tnd_Nombre(p, m) + " cuesta " + I2S(c) + ".")
        endif
        return false
    endif
    set t = Tnd_Txt(p, m)
    if not Tnd_Subir(p, m) then
        return false
    endif
    call SetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD, GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD) - c)
    if not Tnd_Calla then
        call Chat_Aviso(Player(p), 10., "|cffffcc00" + Tnd_Nombre(p, m) + " nivel " + I2S(n + 1) + ":|r " + t + ".")
    endif
    return true
endfunction

// -poderes (Tnd_JP): todo al máximo, sin oro.
function Tnd_Todo takes nothing returns nothing
    local integer m = 0
    loop
        exitwhen m >= Tnd_N
        loop
            exitwhen not Tnd_Subir(Tnd_JP, m)
        endloop
        set m = m + 1
    endloop
    call Chat_Aviso(Player(Tnd_JP), 10., "-poderes: todas las mejoras de la tienda al máximo (Q W E al nivel 5, R al 4).")
endfunction

function Tnd_Lista takes integer p returns nothing
    local integer m = 0
    local integer n
    local string s
    call DisplayTimedTextToPlayer(Player(p), 0., 0., 30., "|cffffcc00Tienda|r (oro " + I2S(GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD)) + "). -comprar N:")
    loop
        exitwhen m >= Tnd_N
        set n = Tnd_Niv[p * 16 + m]
        if m <= 3 then
            set n = IMaxBJ(1, n)
        endif
        set s = I2S(m) + ". " + Tnd_Nombre(p, m) + " " + I2S(n) + "/" + I2S(Tnd_Max[m])
        if n < Tnd_Max[m] then
            set s = s + " - " + I2S(Tnd_Precio(m, n)) + ": " + Tnd_Txt(p, m)
        endif
        call DisplayTimedTextToPlayer(Player(p), 0., 0., 30., s)
        set m = m + 1
    endloop
endfunction

function Tnd_Chat takes nothing returns nothing
    local integer p = GetPlayerId(GetTriggerPlayer())
    local string s = GetEventPlayerChatString()
    if p < 0 or p > 7 then
        return
    endif
    if s == "-tienda" then
        call Tnd_Lista(p)
    elseif s == "-oro" then
        call Tnd_Oro(p, 5000)
        call Chat_Aviso(Player(p), 6., "-oro: +5000 (prueba).")
    elseif SubString(s, 0, 9) == "-comprar " then
        call Tnd_Comprar(p, S2I(SubString(s, 9, StringLength(s))))
    endif
endfunction

function Tnd_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local integer k = 0
    loop
        exitwhen k > 7
        call TriggerRegisterPlayerChatEvent(t, Player(k), "-tienda", true)
        call TriggerRegisterPlayerChatEvent(t, Player(k), "-oro", true)
        call TriggerRegisterPlayerChatEvent(t, Player(k), "-comprar ", false)
        set k = k + 1
    endloop
    call TriggerAddAction(t, function Tnd_Chat)
    set t = null
    set k = 0
    loop
        exitwhen k > 2
        set Tnd_Max[k] = 5
        set k = k + 1
    endloop
    set Tnd_Max[3] = 4
    set Tnd_Max[4] = 3
    set Tnd_Nom[4] = "Carga"
    set Tnd_Max[5] = 4
    set Tnd_Nom[5] = "Ráfaga"
    set Tnd_Nom[6] = "Vitalidad"
    set Tnd_Nom[7] = "Filo"
    set Tnd_Nom[8] = "Zancada"
    set Tnd_Nom[9] = "Golpe de suerte"
    set Tnd_Nom[10] = "Evasión"
    set Tnd_Nom[11] = "Regeneración"
    set Tnd_Nom[12] = "Sed de sangre"
    set Tnd_Nom[13] = "Dash"
    set k = 6
    loop
        exitwhen k > 13
        set Tnd_Max[k] = 5
        set k = k + 1
    endloop
    set Tnd_Max[10] = 4
    set Tnd_Max[13] = 3
    set Tnd_TexF[4] = 'DL0N'
    set Tnd_TexF[5] = 'DS42'
    set Tnd_TexF[6] = 'DC09'
    set Tnd_TexF[7] = 'DC04'
    set Tnd_TexF[8] = 'DC01'
    set Tnd_TexF[9] = 'DC0B'
    set Tnd_TexF[10] = 'DC0E'
    set Tnd_TexF[11] = 'DY0V'
    set Tnd_TexF[12] = 'DM00'
    set Tnd_TexF[13] = 'DC0M'
    // v34w: posiciones de los iconos (scripts/tienda_v34w.py): Q W E R, Carga y Ráfaga, parámetros.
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
endfunction

