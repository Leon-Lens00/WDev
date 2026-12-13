// v34t: añadidos por nivel y de la cargada de los 8 personajes que no son el Tauren (Tec_Extra, tras lanzar la
// técnica con Tec_Uno). Daño con el factor del lanzamiento (Tec_Ov con el multiplicador: ×5 la cargada).
function Tec_XF takes nothing returns nothing
    set Cop_Fac = Tec_XFac
    set Cop_AFac = Tec_XAFac
endfunction

function Tec_XCtx takes integer p, integer a returns nothing
    set Tec_Ov = true
    set Tec_OvP = p
    set Tec_OvA = a
    set Tec_OvMul = Tec_XM
    set Tec_OvAre = 1.
    set Tec_OvHay = false
    set Tec_OvB = null
endfunction

// Otra vez la misma técnica (con el mismo nivel) hacia (x, y).
function Tec_XUno takes integer p, integer a, real x, real y returns nothing
    call Tec_Uno(p, a, x, y, null, Tec_XM, 1., false, 0., 0.)
    call Tec_XCtx(p, a)
endfunction

function Tec_XArea takes integer p, real x, real y, real r, real dano, real atu, real fre, string fx returns nothing
    if not Cop_Dentro(x, y) then
        return
    endif
    call Tec_XF()
    call Cop_Opc()
    set Cop_oAtu = atu
    set Cop_oFre = fre
    call Cop_Area(p, null, 0., x, y, r, dano)
    call Cop_Opc()
    if fx != "" then
        call DestroyEffect(AddSpecialEffect(fx, x, y))
    endif
endfunction

// A todos los enemigos en r (× área) de (x, y): 1 congela s, 2 maldice, 3 sangra s marcas, 4 Plumas ardientes.
function Tec_XTodos takes integer p, real x, real y, real r, integer modo, real s returns nothing
    local unit u
    call Ink_Tocan(p, x, y, r * Tec_XAFac)
    loop
        set u = FirstOfGroup(Ink_Grupo)
        exitwhen u == null
        call GroupRemoveUnit(Ink_Grupo, u)
        if not IsUnitType(u, UNIT_TYPE_STRUCTURE) then
            if modo == 1 then
                call Ytx_Congelar(u, s)
            elseif modo == 2 then
                call Shi_Maldecir(p, u)
            elseif modo == 3 then
                call Lob_Sangrar(p, u, R2I(s), Tec_XFac)
            else
                call Fpl_Marca(p, u)
            endif
        endif
    endloop
endfunction

function Tec_XCura takes integer p, real f returns nothing
    local unit h = Game_Hero[p]
    if UnitAlive(h) then
        call SetWidgetLife(h, GetWidgetLife(h) + f * GetUnitState(h, UNIT_STATE_MAX_LIFE))
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Items\\AIhe\\AIheTarget.mdl", h, "origin"))
    endif
    set h = null
endfunction

function Tec_XIvh takes integer p, integer t, real x, real y returns nothing
    set Ivh_QP = p
    set Ivh_QT = t
    set Ivh_QX = x
    set Ivh_QY = y
    call ExecuteFunc("Ivh_Nuevo")
endfunction

function Tec_XEscudo takes integer p returns nothing
    if Tec_IveU[p] != Game_Hero[p] then
        set Tec_IveU[p] = Game_Hero[p]
        if Ive_Tr == null then
            set Ive_Tr = CreateTrigger()
            call TriggerAddAction(Ive_Tr, function Ivn_EscudoDano)
        endif
        call TriggerRegisterUnitEvent(Ive_Tr, Game_Hero[p], EVENT_UNIT_DAMAGED)
    endif
    call Ivn_EscudoEn(p)
endfunction

function Tec_XMarca takes integer p, real hx, real hy, real px, real py returns nothing
    set Cop_HX = hx
    set Cop_HY = hy
    set Cop_PX = px
    set Cop_PY = py
    set Cop_LA = Atan2(py - hy, px - hx)
    set Cop_LD = SquareRoot((px - hx) * (px - hx) + (py - hy) * (py - hy))
    call Tec_XF()
    call Cop_MarcaHacer(p)
endfunction

function Tec_XMortero takes integer p, real x, real y returns nothing
    if Cop_Dentro(x, y) then
        call Tec_XF()
        call Ink_Nueva(18, p, x, y)
    endif
endfunction

function Tec_XCai takes integer p, integer a, integer x, integer lv, boolean cg, real hx, real hy, real px, real py, real la, real d returns nothing
    local real o = la + bj_PI / 2.
    if x == 72 then
        if lv >= 2 then
            call Tec_XMarca(p, hx, hy, px, py)
        endif
        if lv >= 3 then
            call Tec_XUno(p, a, hx + d * Cos(la + 0.44), hy + d * Sin(la + 0.44))
            call Tec_XUno(p, a, hx + d * Cos(la - 0.44), hy + d * Sin(la - 0.44))
        endif
        if lv >= 4 then
            call Tec_XArea(p, px, py, 300., 300., 1., 0., "Abilities\\Spells\\Orc\\WarStomp\\WarStompCaster.mdl")
        endif
        if cg then
            call Tec_XUno(p, a, hx + d * Cos(la + bj_PI), hy + d * Sin(la + bj_PI))
            call Tec_XUno(p, a, hx + d * Cos(o), hy + d * Sin(o))
            call Tec_XUno(p, a, hx - d * Cos(o), hy - d * Sin(o))
        endif
    elseif x == 73 then
        if lv >= 2 then
            call Tec_XF()
            call Cop_Replica(p, px, py)
        endif
        if lv >= 3 then
            call Tec_XUno(p, a, px + 300. * Cos(o), py + 300. * Sin(o))
        endif
        if lv >= 4 then
            call Cop_Atraer(p, px, py, 600. * Tec_XAFac, 200., 120.)
            call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\Thunderclap\\ThunderClapCaster.mdl", px, py))
        endif
        if cg then
            call Tec_XUno(p, a, px - 300. * Cos(o), py - 300. * Sin(o))
            call Tec_XF()
            call Cop_Replica(p, px, py)
        endif
    elseif x == 74 then
        if lv >= 2 then
            call Tec_XUno(p, a, hx + d * Cos(la + 0.44), hy + d * Sin(la + 0.44))
        endif
        if lv >= 3 then
            call Tec_XArea(p, hx, hy, 350., 200., 0., 2., "Abilities\\Spells\\Orc\\WarStomp\\WarStompCaster.mdl")
        endif
        if lv >= 4 then
            call Tec_XUno(p, a, hx + d * Cos(la - 0.44), hy + d * Sin(la - 0.44))
        endif
        if cg then
            call Tec_XUno(p, a, hx + d * Cos(o), hy + d * Sin(o))
            call Tec_XUno(p, a, hx - d * Cos(o), hy - d * Sin(o))
            call Tec_XUno(p, a, hx - d * Cos(la), hy - d * Sin(la))
        endif
    elseif x == 70 then
        if lv >= 2 then
            call Tec_XArea(p, px, py, 400., 400., 1.5, 0., "Abilities\\Spells\\Human\\Thunderclap\\ThunderClapCaster.mdl")
        endif
        if lv >= 3 then
            call Cop_Atraer(p, px, py, 1000. * Tec_XAFac, 250., 250.)
        endif
        if lv >= 4 and not cg then
            call Tec_Eco(p, a, px, py, 2., Tec_XM * 0.6, 1.)
        endif
        if cg then
            call Tec_XF()
            call Cop_Replica(p, px, py)
        endif
    endif
endfunction

function Tec_XIvn takes integer p, integer a, integer x, integer lv, boolean cg, real hx, real hy, real px, real py, real la, real d returns nothing
    if x == 107 then
        if lv >= 2 then
            call Tec_XF()
            call Ivn_QDesde(p, hx, hy, 900., 1.)
        endif
        if lv >= 3 then
            call Tec_XUno(p, a, hx + d * Cos(la + 0.5), hy + d * Sin(la + 0.5))
        endif
        if lv >= 4 then
            call Tec_XF()
            call Ivn_Nova(p, px, py, 350., 300., 1., true)
        endif
        if cg then
            call Tec_XUno(p, a, hx + d * Cos(la - 0.5), hy + d * Sin(la - 0.5))
            call Tec_XF()
            call Ivn_Nova(p, px, py, 600., 600., 1., true)
        endif
    elseif x == 108 then
        if lv >= 2 then
            call Tec_XEscudo(p)
        endif
        if lv >= 3 then
            call Tec_XF()
            call Ivn_QDesde(p, px, py, 900., 1.)
        endif
        if lv >= 4 then
            call Tec_XF()
            call Ivn_Nova(p, px, py, 700., 600., 1., true)
        endif
        if cg then
            call Tec_XUno(p, a, hx + d * Cos(la + 0.6), hy + d * Sin(la + 0.6))
            call Tec_XUno(p, a, hx + d * Cos(la - 0.6), hy + d * Sin(la - 0.6))
        endif
    elseif x == 110 then
        if lv >= 2 then
            call Tec_XF()
            call Ivn_Nova(p, hx, hy, 300., 200., 1., true)
        endif
        if lv >= 3 then
            call Tec_XUno(p, a, hx + d * Cos(la + 0.5), hy + d * Sin(la + 0.5))
        endif
        if lv >= 4 then
            call Tec_XIvh(p, 1, px, py)
        endif
        if cg then
            call Tec_XUno(p, a, hx + d * Cos(la - 0.5), hy + d * Sin(la - 0.5))
            call Tec_XIvh(p, 2, px, py)
        endif
    elseif x == 105 then
        if lv >= 2 then
            call Tec_XF()
            call Ivn_Nova(p, hx, hy, 500., 400., 1., true)
        endif
        if lv >= 3 then
            call Tec_XIvh(p, 1, px, py)
        endif
        if lv >= 4 and not cg then
            call Tec_Eco(p, a, px, py, 2., Tec_XM * 0.6, 1.)
        endif
        if cg then
            call Tec_XIvh(p, 2, px, py)
        endif
    endif
endfunction

function Tec_XFnx takes integer p, integer a, integer x, integer lv, boolean cg, real hx, real hy, real px, real py, real la, real d returns nothing
    local real o = la + bj_PI / 2.
    if x == 89 then
        if lv >= 2 then
            call Tec_XF()
            call Fnx_Icaro(p, 0, hx, hy, la, 1400., -1., 67, 600., 225.)
        endif
        if lv >= 3 then
            call Tec_XArea(p, hx, hy, 350., 400., 0., 0., "war3mapImported\\FireNova2.mdx")
        endif
        if lv >= 4 then
            call Tec_XTodos(p, px, py, 500., 4, 0.)
        endif
        if cg then
            call Tec_XF()
            call Fnx_Icaro(p, 0, hx, hy, la + 0.5, 1400., 1., 67, 600., 225.)
            call Tec_XF()
            call Fnx_Icaro(p, 0, hx, hy, la - 0.5, 1400., -1., 67, 600., 225.)
        endif
    elseif x == 90 then
        if lv >= 2 then
            set Fnx_WT[p] = 333
        endif
        if lv >= 3 then
            call Tec_XArea(p, hx, hy, 400., 300., 0., 0., "war3mapImported\\FireNova2.mdx")
        endif
        if lv >= 4 then
            call Tec_XF()
            call Fnx_Icaro(p, 0, hx, hy, la, 800., 1., 40, 300., 180.)
        endif
        if cg then
            set Fnx_WT[p] = 500
            call Tec_XArea(p, hx, hy, 600., 600., 1., 0., "war3mapImported\\FireNova2.mdx")
        endif
    elseif x == 91 then
        if lv >= 2 then
            call Tec_XArea(p, px, py, 300., 300., 0., 0., "Abilities\\Spells\\Other\\Incinerate\\FireLordDeathExplode.mdl")
        endif
        if lv >= 3 then
            call Tec_XTodos(p, px, py, 400., 4, 0.)
        endif
        if lv >= 4 then
            call Tec_XUno(p, a, px + 400. * Cos(la), py + 400. * Sin(la))
        endif
        if cg then
            call Tec_XUno(p, a, px + 400. * Cos(o), py + 400. * Sin(o))
            call Tec_XUno(p, a, px - 400. * Cos(o), py - 400. * Sin(o))
        endif
    elseif x == 92 then
        if lv >= 2 then
            call Tec_XArea(p, hx, hy, 500., 500., 0., 0., "war3mapImported\\FireNova2.mdx")
        endif
        if lv >= 3 then
            call Tec_XF()
            call Fnx_Icaro(p, 0, hx, hy, la, d, 1., 67, 600., 225.)
        endif
        if lv >= 4 and not cg then
            call Tec_Eco(p, a, px, py, 2., Tec_XM * 0.6, 1.)
        endif
        if cg then
            call Tec_XTodos(p, px, py, 900., 4, 0.)
        endif
    endif
    call Fnx_Arrancar()
endfunction

function Tec_XInk takes integer p, integer a, integer x, integer lv, boolean cg, real hx, real hy, real px, real py, real la, real d returns nothing
    local integer j
    local real s
    local real e
    if x == 95 then
        if lv >= 2 then
            call Tec_XF()
            call Ink_Sol(p, px, py, 0.5)
        endif
        if lv >= 3 then
            call Tec_XF()
            call Ink_Meteoro(p, hx + d * Cos(la + 0.35), hy + d * Sin(la + 0.35), la + 0.35, 1.)
            call Tec_XF()
            call Ink_Meteoro(p, hx + d * Cos(la - 0.35), hy + d * Sin(la - 0.35), la - 0.35, 1.)
        endif
        if lv >= 4 then
            call Tec_XF()
            call Ink_Emp(p, px, py, 0.5)
        endif
        if cg then
            call Tec_XF()
            call Ink_Sol(p, px, py, 1.)
            call Tec_XF()
            call Ink_Meteoro(p, hx + d * Cos(la + 0.7), hy + d * Sin(la + 0.7), la + 0.7, 1.)
            call Tec_XF()
            call Ink_Meteoro(p, hx + d * Cos(la - 0.7), hy + d * Sin(la - 0.7), la - 0.7, 1.)
        endif
    elseif x == 97 then
        if lv >= 2 then
            call Tec_XF()
            call Ink_Muro(p, px, py, la + bj_PI / 2.)
        endif
        if lv >= 3 then
            call Tec_XF()
            call Ink_Tornado(p, hx, hy, la + 0.35, 3200.)
            call Tec_XF()
            call Ink_Tornado(p, hx, hy, la - 0.35, 3200.)
        endif
        if lv >= 4 then
            call Tec_XF()
            call Ink_Sol(p, px, py, 0.5)
        endif
        if cg then
            call Tec_XF()
            call Ink_Emp(p, px, py, 1.)
            call Tec_XF()
            call Ink_Muro(p, px + 300. * Cos(la), py + 300. * Sin(la), la + bj_PI / 2.)
            call Tec_XF()
            call Ink_Muro(p, px - 300. * Cos(la), py - 300. * Sin(la), la + bj_PI / 2.)
        endif
    elseif x == 101 then
        if lv >= 2 then
            call Tec_XF()
            call Ink_Emp(p, px, py, 0.5)
        endif
        if lv >= 3 then
            call Tec_XF()
            call Ink_Blast(p, hx, hy, la + 0.52)
            call Tec_XF()
            call Ink_Blast(p, hx, hy, la - 0.52)
        endif
        if lv >= 4 then
            call Tec_XF()
            call Ink_Anillo(p, hx, hy)
        endif
        if cg then
            call Tec_XF()
            call Ink_Blast(p, hx, hy, la + bj_PI)
            call Tec_XF()
            call Ink_Blast(p, hx, hy, la + bj_PI / 2.)
            call Tec_XF()
            call Ink_Blast(p, hx, hy, la - bj_PI / 2.)
        endif
    elseif x == 98 then
        if lv >= 2 then
            set j = 0
            loop
                exitwhen j >= 3
                set s = la + I2R(j) * 2.0944
                set e = GetRandomReal(250., 600.)
                if Cop_Dentro(px + e * Cos(s), py + e * Sin(s)) then
                    call Tec_XF()
                    call Ink_Sol(p, px + e * Cos(s), py + e * Sin(s), 0.5)
                endif
                set j = j + 1
            endloop
        endif
        if lv >= 3 then
            call Tec_XF()
            call Ink_Meteoro(p, px, py, la, 1.)
        endif
        if lv >= 4 and not cg then
            call Tec_Eco(p, a, px, py, 2., Tec_XM * 0.6, 1.)
        endif
        if cg then
            call Tec_XF()
            call Ink_Anillo(p, hx, hy)
            call Tec_XF()
            call Ink_Emp(p, px, py, 1.)
        endif
    endif
    call Ink_Arrancar()
endfunction

function Tec_XSld takes integer p, integer a, integer x, integer lv, boolean cg, real hx, real hy, real px, real py, real la, real d returns nothing
    local real o = la + bj_PI / 2.
    if x == 40 then
        if lv >= 2 then
            call Tec_XMortero(p, px + 180. * Cos(o), py + 180. * Sin(o))
        endif
        if lv >= 3 then
            call Tec_XF()
            call Sld_Granada(p, 1, px, py)
        endif
        if lv >= 4 then
            call Tec_XMortero(p, px - 180. * Cos(o), py - 180. * Sin(o))
        endif
        if cg then
            call Tec_XF()
            call Sld_Granada(p, 0, px, py)
            call Tec_XF()
            call Sld_Granada(p, 2, px, py)
        endif
    elseif x == 41 then
        if lv >= 2 then
            call Tec_XCura(p, 0.15)
        endif
        if lv >= 3 then
            call Tec_XF()
            call Sld_Barriles(p, px, py)
        endif
        if lv >= 4 then
            call Tec_XUno(p, a, px + 250. * Cos(o), py + 250. * Sin(o))
        endif
        if cg then
            call Tec_XUno(p, a, px - 250. * Cos(o), py - 250. * Sin(o))
            call Tec_XCura(p, 0.3)
        endif
    elseif x == 42 then
        if lv >= 2 then
            call Tec_XF()
            call Sld_Granada(p, 0, px, py)
        endif
        if lv >= 3 then
            call Tec_XF()
            call Sld_Granada(p, 2, px, py)
        endif
        if lv >= 4 then
            call Tec_XUno(p, a, px + 400. * Cos(o), py + 400. * Sin(o))
        endif
        if cg then
            call Tec_XUno(p, a, px - 400. * Cos(o), py - 400. * Sin(o))
            call Tec_XF()
            call Sld_Granada(p, 1, px, py)
        endif
    elseif x == 43 then
        if lv >= 3 then
            call Tec_XF()
            call Sld_Granada(p, 2, px, py)
        endif
        if lv >= 4 and not cg then
            call Tec_Eco(p, a, px, py, 2., Tec_XM * 0.6, 1.)
        endif
        if cg then
            call Tec_XCura(p, 0.3)
        endif
    endif
    call Ink_Arrancar()
endfunction

function Tec_XLob takes integer p, integer a, integer x, integer lv, boolean cg, real hx, real hy, real px, real py, real la, real d returns nothing
    local integer j
    local real s
    local real o = la + bj_PI / 2.
    local integer f = 0
    if cg then
        set f = 1
    endif
    if x == 48 then
        if lv >= 2 then
            call Tec_XTodos(p, px, py, 300., 3, 2.)
        endif
        if lv >= 3 then
            call Tec_XUno(p, a, hx + d * Cos(la + 0.44), hy + d * Sin(la + 0.44))
        endif
        if lv >= 4 then
            call Lob_Golpe(p, Tec_XFac, Tec_XAFac, px, py, 300., 400., 1)
            call Lob_Garra(px, py, la * bj_RADTODEG + 45., 2.2 * Tec_XAFac)
            call Lob_Sangre(p, px, py)
        endif
        if cg then
            call Tec_XUno(p, a, hx + d * Cos(la - 0.44), hy + d * Sin(la - 0.44))
        endif
    elseif x == 49 then
        if lv >= 3 then
            call Tec_XTodos(p, hx, hy, 700., 3, 1.)
        endif
        if lv >= 4 then
            call Tec_XF()
            call Lob_Lobo(p, hx + 90. * Cos(o), hy + 90. * Sin(o), 8., f)
            call Tec_XF()
            call Lob_Lobo(p, hx - 90. * Cos(o), hy - 90. * Sin(o), 8., f)
        endif
    elseif x == 50 then
        if lv >= 3 then
            call Lob_Golpe(p, Tec_XFac, Tec_XAFac, hx, hy, 350., 300., 1)
            call Lob_Garra(hx, hy, la * bj_RADTODEG, 2.4 * Tec_XAFac)
            call Lob_Garra(hx, hy, la * bj_RADTODEG + 90., 2.4 * Tec_XAFac)
        endif
        if lv >= 4 then
            set j = 0
            loop
                exitwhen j >= 5
                set s = la + 0.6283 + 6.2832 * I2R(j) / 5.
                call Lob_Nube(p, hx + 640. * Tec_XAFac * Cos(s), hy + 640. * Tec_XAFac * Sin(s), Tec_XFac, Tec_XAFac, false, 267)
                set j = j + 1
            endloop
        endif
    elseif x == 51 then
        if lv >= 2 then
            call Tec_XTodos(p, px, py, 900., 3, 2.)
        endif
        if lv >= 3 then
            call Tec_XF()
            call Lob_Caza(p, hx, hy, px, py, 1.6, 6)
        endif
        if lv >= 4 then
            call Cop_FrenarArea(p, px, py, 900. * Tec_XAFac, 3.)
        endif
    endif
    call Ink_Arrancar()
endfunction

function Tec_XYtx takes integer p, integer a, integer x, integer lv, boolean cg, real hx, real hy, real px, real py, real la, real d returns nothing
    local integer j
    local real s
    local real o = la + bj_PI / 2.
    if x == 55 then
        if lv >= 3 then
            call Ytx_Nova(p, px, py, 1.)
            call Lyx_Golpe(p, Tec_XFac, Tec_XAFac, px, py, 250., 300., 1., null)
        endif
        if lv >= 4 then
            call Tec_XTodos(p, px, py, 300., 1, 1.)
        endif
        if cg then
            set j = 0
            loop
                exitwhen j >= 4
                set s = la + 0.35 * I2R(j - 2 + j / 2)
                call Tec_XF()
                call Ytx_Bola(p, hx, hy, 0., hx + d * Cos(s), hy + d * Sin(s))
                set j = j + 1
            endloop
        endif
    elseif x == 56 then
        if lv >= 3 then
            call Tec_XF()
            call Ytx_Bola(p, hx, hy, 0., px, py)
        endif
        if lv >= 4 then
            call Tec_XTodos(p, px, py, 350., 1, 1.5)
        endif
        if cg then
            call Tec_XUno(p, a, hx + d * Cos(la + 0.5), hy + d * Sin(la + 0.5))
            call Tec_XUno(p, a, hx + d * Cos(la - 0.5), hy + d * Sin(la - 0.5))
        endif
    elseif x == 57 then
        if lv >= 2 and Cop_Dentro(px + 300. * Cos(o), py + 300. * Sin(o)) then
            call Tec_XF()
            call Ytx_Volador(p, hx, hy, px + 300. * Cos(o), py + 300. * Sin(o), 0, 450., 1300., 167.)
        endif
        if lv >= 3 then
            set j = 0
            loop
                exitwhen j >= 3
                set s = la + I2R(j) * 2.0944
                call Tec_XF()
                call Ytx_Bola(p, hx, hy, 0., px + 250. * Cos(s), py + 250. * Sin(s))
                set j = j + 1
            endloop
        endif
        if lv >= 4 then
            call Ytx_Nova(p, hx, hy, 1.1)
            call Lyx_Golpe(p, Tec_XFac, Tec_XAFac, hx, hy, 300., 400., 1., null)
        endif
        if cg and Cop_Dentro(px - 300. * Cos(o), py - 300. * Sin(o)) then
            call Tec_XF()
            call Ytx_Volador(p, hx, hy, px - 300. * Cos(o), py - 300. * Sin(o), 0, 450., 1300., 167.)
        endif
    elseif x == 58 then
        if lv >= 3 then
            call Ytx_Nova(p, px, py, 1.6)
            call Lyx_Golpe(p, Tec_XFac, Tec_XAFac, px, py, 500., 400., 1., null)
        endif
        if lv >= 4 then
            call Tec_XTodos(p, px, py, 600., 1, 2.)
        endif
        if cg then
            call Ytx_Nova(p, hx, hy, 1.6)
            call Lyx_Golpe(p, Tec_XFac, Tec_XAFac, hx, hy, 500., 400., 1., null)
        endif
    endif
    call Ink_Arrancar()
endfunction

function Tec_XShi takes integer p, integer a, integer x, integer lv, boolean cg, real hx, real hy, real px, real py, real la, real d returns nothing
    local integer j
    if x == 160 then
        if lv >= 2 then
            call Shi_Mano(p, Tec_XFac, px, py, RMaxBJ(1.2, 150. * Tec_XAFac / 128.), 1.6, 150. * Tec_XAFac, 400., 1.2)
        endif
        if lv >= 3 then
            call Shi_Guadana(p, px, py, 350. * Tec_XAFac, Tec_XFac)
        endif
        if lv >= 4 then
            call Tec_XUno(p, a, hx - d * Cos(la), hy - d * Sin(la))
        endif
        if cg then
            call Shi_Guadana(p, px, py, 350. * Tec_XAFac, Tec_XFac)
            call Shi_Guadana(p, px, py, 350. * Tec_XAFac, Tec_XFac)
            call Tec_XTodos(p, px, py, 500., 2, 0.)
        endif
    elseif x == 161 then
        if lv >= 2 then
            call Shi_Mano(p, Tec_XFac, px, py, RMaxBJ(2., 300. * Tec_XAFac / 128.), 1.6, 300. * Tec_XAFac, 600., 1.5)
        endif
        if lv >= 3 then
            call Shi_Guadana(p, px, py, 750. * Tec_XAFac, Tec_XFac)
            call Shi_Guadana(p, px, py, 750. * Tec_XAFac, Tec_XFac)
        endif
        if lv >= 4 then
            call Tec_XTodos(p, px, py, 750., 2, 0.)
        endif
        if cg then
            set j = 0
            loop
                exitwhen j >= 4
                call Shi_Guadana(p, px, py, 750. * Tec_XAFac, Tec_XFac)
                set j = j + 1
            endloop
        endif
    elseif x == 162 then
        if lv >= 3 then
            call Tec_XF()
            call Shi_Segador(p, px - 250. * Tec_XAFac * Cos(la), py - 250. * Tec_XAFac * Sin(la), la * bj_RADTODEG)
        endif
        if lv >= 4 then
            call Tec_XTodos(p, px, py, 400., 2, 0.)
        endif
        if cg then
            call Tec_XF()
            call Shi_Segador(p, px + 250. * Tec_XAFac * Cos(la), py + 250. * Tec_XAFac * Sin(la), la * bj_RADTODEG)
            call Shi_Mano(p, Tec_XFac, px, py, RMaxBJ(1.2, 150. * Tec_XAFac / 128.), 1.6, 150. * Tec_XAFac, 400., 1.2)
        endif
    elseif x == 163 then
        if lv >= 2 then
            set j = 0
            loop
                exitwhen j >= 4
                call Shi_Guadana(p, px, py, 1500. * Tec_XAFac, Tec_XFac)
                set j = j + 1
            endloop
        endif
        if lv >= 3 then
            call Shi_Mano(p, Tec_XFac, px, py, 3., 1.6, 450. * Tec_XAFac, 800., 2.)
        endif
        if lv >= 4 then
            call Tec_XTodos(p, px, py, 1500., 2, 0.)
        endif
        if cg then
            set j = 0
            loop
                exitwhen j >= 4
                call Shi_Guadana(p, px, py, 1500. * Tec_XAFac, Tec_XFac)
                set j = j + 1
            endloop
        endif
    endif
    call Ink_Arrancar()
endfunction

// Tras Tec_Uno en Tec_Lanzar: (x, y) el punto pulsado; usa el punto que dejó la técnica (Cop_PX, Cop_PY) si vale.
function Tec_Extra takes integer p, integer a, integer xi, real hx, real hy, real x, real y, real m returns nothing
    local integer lv = Tec_Lv()
    local boolean cg = Tec_PLv >= 10
    local real px = Cop_PX
    local real py = Cop_PY
    local real la
    local real d
    if Cop_N >= 190 or not UnitAlive(Game_Hero[p]) or (lv <= 1 and not cg) then
        return
    endif
    if not Cop_Dentro(px, py) then
        set px = x
        set py = y
    endif
    set la = Atan2(py - hy, px - hx)
    set d = RMaxBJ(150., SquareRoot((px - hx) * (px - hx) + (py - hy) * (py - hy)))
    set Tec_XM = m
    call Tec_XCtx(p, a)
    set Tec_XFac = Tec_FacAb(p, a)
    set Tec_XAFac = Cop_AFac
    if xi >= 70 and xi <= 77 then
        call Tec_XCai(p, a, xi, lv, cg, hx, hy, px, py, la, d)
        call Cop_Arrancar()
    elseif xi >= 104 and xi <= 110 then
        call Tec_XIvn(p, a, xi, lv, cg, hx, hy, px, py, la, d)
    elseif xi >= 89 and xi <= 94 then
        call Tec_XFnx(p, a, xi, lv, cg, hx, hy, px, py, la, d)
    elseif xi >= 95 and xi <= 102 then
        call Tec_XInk(p, a, xi, lv, cg, hx, hy, px, py, la, d)
    elseif xi >= 40 and xi <= 47 then
        call Tec_XSld(p, a, xi, lv, cg, hx, hy, px, py, la, d)
    elseif xi >= 48 and xi <= 54 then
        call Tec_XLob(p, a, xi, lv, cg, hx, hy, px, py, la, d)
    elseif xi >= 55 and xi <= 62 then
        call Tec_XYtx(p, a, xi, lv, cg, hx, hy, px, py, la, d)
    elseif xi >= 160 and xi <= 166 then
        call Tec_XShi(p, a, xi, lv, cg, hx, hy, px, py, la, d)
    endif
    set Tec_Ov = false
    set Tec_OvB = null
    set Tec_OvHay = false
    set Tec_OvMul = 1.
    set Tec_OvAre = 1.
    set Cop_Fac = 1.
    set Cop_AFac = 1.
endfunction

