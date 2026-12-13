// v34o: poderes estilo Mega Man X (plan docs/planes/devmission-poderes-x.md). Botones del controlador:
// T 'PoT0' empieza la carga (2,5 s); al llenarse se corta la ráfaga y A pasa a 'Arpc' (disparo cargado, un uso, Firebolt
// Major del color del jugador, ×20 del disparo; ×30 con la mejora de carga). Sólo el Tauren de momento: G 'PoG0' cambia
// de sección (huecos 1-4, 5-8, 9-12), Q W E R ('Psa0' + poder × 256 + posición) eligen el poder y F lo lanza:
// 'PFNa' + poder (normal, 6 de maná) o, cargado y con la mejora, 'PFCa' + poder (cargado, 25 de maná). Lanzar A o F
// cargados gasta la carga; morir la pierde. Cada mapa terminado da su poder (siguiente hueco libre) y con la Misión
// Secreta cumplida, la mejora de carga. Piezas propias Pz_* (reloj de 0,03 s); golpes, aturdir, frenar y empujar
// reutilizan las listas de las copias (Cop_*).
function Pod_EsTauren takes integer p returns boolean
    return GetUnitTypeId(Game_Hero[p]) == 'h005'
endfunction

// Daño base: el del disparo actual con sus mejoras (rifle T1 = 28).
function Pod_B takes integer p returns real
    if Arm_Tier[p * 7 + Arm_Cat[p]] <= 0 then
        return 28.
    endif
    return Arm_Calibrar(p, Arm_Dano[Arm_W(p)])
endfunction

function Pz_Nuevo takes integer p, integer w, integer t returns integer
    local integer i = Pz_N
    if i >= 160 then
        return -1
    endif
    set Pz_N = i + 1
    set Pz_P[i] = p
    set Pz_W[i] = w
    set Pz_T[i] = t
    set Pz_K[i] = 0
    set Pz_NT[i] = 0
    set Pz_F[i] = 0
    set Pz_U[i] = null
    set Pz_U2[i] = null
    set Pz_Ob[i] = null
    set Pz_E[i] = null
    set Pz_E2[i] = null
    set Pz_G[i] = null
    set Pz_L[i] = null
    set Pz_X[i] = 0.
    set Pz_Y[i] = 0.
    set Pz_A[i] = 0.
    set Pz_V[i] = 0.
    set Pz_D[i] = 0.
    set Pz_R[i] = 0.
    set Pz_H[i] = 0.
    set Pz_Z[i] = 60.
    set Pz_SX[i] = 0.
    set Pz_SY[i] = 0.
    set Pz_TX[i] = 0.
    set Pz_TY[i] = 0.
    return i
endfunction

// Pieza visible: unidad ficticia con el modelo pegado (los efectos pegados heredan la escala).
function Pz_Modelo takes integer i, string m, real x, real y, real a, real z, real e returns nothing
    set Pz_U[i] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'dumi', x, y, a * bj_RADTODEG)
    call SetUnitFlyHeight(Pz_U[i], z, 0.)
    if e != 1. then
        call Esc_Pon(Pz_U[i], e, e, e)
    endif
    if m != "" then
        set Pz_E[i] = AddSpecialEffectTarget(m, Pz_U[i], "origin")
    endif
    set Pz_X[i] = x
    set Pz_Y[i] = y
    set Pz_A[i] = a
    set Pz_Z[i] = z
endfunction

function Pz_Quitar takes integer i returns nothing
    local integer j
    // Armadura de piedra: devuelve la armadura; Velo de espíritus: el héroe vuelve a verse entero.
    if Pz_W[i] == 7 and Pz_T[i] == 3 and Pz_Ob[i] != null and GetUnitTypeId(Pz_Ob[i]) != 0 then
        call BM_Add(Pz_Ob[i], 0, -20)
    endif
    if Pz_W[i] == 1 and Pz_F[i] == 1 and Pz_Ob[i] != null and GetUnitTypeId(Pz_Ob[i]) != 0 then
        call SetUnitVertexColor(Pz_Ob[i], 255, 255, 255, 255)
    endif
    if Pz_E[i] != null then
        call DestroyEffect(Pz_E[i])
    endif
    if Pz_E2[i] != null then
        call DestroyEffect(Pz_E2[i])
    endif
    if Pz_U[i] != null then
        call RemoveUnit(Pz_U[i])
    endif
    if Pz_U2[i] != null then
        call RemoveUnit(Pz_U2[i])
    endif
    if Pz_G[i] != null then
        call DestroyGroup(Pz_G[i])
    endif
    if Pz_L[i] != null then
        call DestroyLightning(Pz_L[i])
    endif
    set Pz_N = Pz_N - 1
    set j = Pz_N
    set Pz_P[i] = Pz_P[j]
    set Pz_W[i] = Pz_W[j]
    set Pz_T[i] = Pz_T[j]
    set Pz_K[i] = Pz_K[j]
    set Pz_NT[i] = Pz_NT[j]
    set Pz_F[i] = Pz_F[j]
    set Pz_U[i] = Pz_U[j]
    set Pz_U2[i] = Pz_U2[j]
    set Pz_Ob[i] = Pz_Ob[j]
    set Pz_E[i] = Pz_E[j]
    set Pz_E2[i] = Pz_E2[j]
    set Pz_G[i] = Pz_G[j]
    set Pz_L[i] = Pz_L[j]
    set Pz_X[i] = Pz_X[j]
    set Pz_Y[i] = Pz_Y[j]
    set Pz_A[i] = Pz_A[j]
    set Pz_V[i] = Pz_V[j]
    set Pz_D[i] = Pz_D[j]
    set Pz_R[i] = Pz_R[j]
    set Pz_H[i] = Pz_H[j]
    set Pz_Z[i] = Pz_Z[j]
    set Pz_SX[i] = Pz_SX[j]
    set Pz_SY[i] = Pz_SY[j]
    set Pz_TX[i] = Pz_TX[j]
    set Pz_TY[i] = Pz_TY[j]
    set Pz_U[j] = null
    set Pz_U2[j] = null
    set Pz_Ob[j] = null
    set Pz_E[j] = null
    set Pz_E2[j] = null
    set Pz_G[j] = null
    set Pz_L[j] = null
endfunction

// Efecto extra de cada poder w (k × 2, +1 cargado) sobre la unidad u tocada en (x, y); a es la dirección de la pieza.
function Pod_Toque takes integer p, integer w, real a, real x, real y, unit u returns nothing
    local real b
    if w == 0 or w == 1 or w == 14 or w == 21 or w == 23 then
        call Cop_Frenar(u, 1.5)
    elseif w == 3 then
        call Cop_Aturdir(u, 1.2)
    elseif w == 4 or w == 7 then
        call Cop_Empujar(u, Atan2(GetUnitY(u) - y, GetUnitX(u) - x), 100.)
    elseif w == 5 or w == 11 then
        set b = a + bj_PI / 2.
        if Cos(a) * (GetUnitY(u) - y) - Sin(a) * (GetUnitX(u) - x) < 0. then
            set b = a - bj_PI / 2.
        endif
        call Cop_Empujar(u, b, 140.)
        if w == 11 then
            call Cop_Aturdir(u, 2.)
        else
            call Cop_Aturdir(u, 0.5)
        endif
    elseif w == 10 then
        call Cop_Aturdir(u, 1.2)
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\FrostArmor\\FrostArmorTarget.mdl", u, "chest"))
    elseif w == 12 then
        call Cop_Empujar(u, a, 220.)
    elseif w == 13 then
        call Cop_Elevar(u, 90.)
    elseif w == 15 then
        call Cop_Elevar(u, 160.)
        call Cop_Aturdir(u, 1.)
    elseif w == 17 then
        call Cop_Aturdir(u, Pod_tAtu)
        if Pod_tRaiz then
            call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\NightElf\\EntanglingRoots\\EntanglingRootsTarget.mdl", GetUnitX(u), GetUnitY(u)))
        endif
    elseif w == 22 then
        call Cop_Elevar(u, 70.)
    endif
endfunction

// Golpe de área del jugador p a r de (x, y), o a r del segmento hasta (Pod_SX2, Pod_SY2) con Pod_Seg. g (si no es
// null): cada unidad una vez. Devuelve los golpeados.
function Pod_Golpe takes integer p, integer w, group g, real a, real x, real y, real r, real d returns integer
    local unit src = Cop_Fuente(p)
    local player o = Player(p)
    local boolean antes = s__GroundCollision_shaped
    local boolean seg = Pod_Seg
    local unit u
    local integer n = 0
    local real cx = x
    local real cy = y
    local real er = r
    local real qx = x
    local real qy = y
    local real dx = 0.
    local real dy = 0.
    local real l2 = 0.
    local real t
    set Pod_Seg = false
    if seg then
        set dx = Pod_SX2 - x
        set dy = Pod_SY2 - y
        set l2 = dx * dx + dy * dy
        set cx = x + dx / 2.
        set cy = y + dy / 2.
        set er = SquareRoot(l2) / 2. + r
    endif
    set s__GroundCollision_shaped = true
    call GroupEnumUnitsInRange(Pod_Enum, cx, cy, er + 128., null)
    loop
        set u = FirstOfGroup(Pod_Enum)
        exitwhen u == null
        call GroupRemoveUnit(Pod_Enum, u)
        if seg then
            set t = 0.
            if l2 > 1. then
                set t = RMaxBJ(0., RMinBJ(1., ((GetUnitX(u) - x) * dx + (GetUnitY(u) - y) * dy) / l2))
            endif
            set qx = x + t * dx
            set qy = y + t * dy
        endif
        if s__GroundCollision_isTarget(u, src, o) and s__GroundCollision_touches(u, qx, qy, r) and not (g != null and IsUnitInGroup(u, g)) then
            if g != null then
                call GroupAddUnit(g, u)
            endif
            if d > 0. then
                call UnitDamageTarget(src, u, Her_Dano(p, d), false, false, Dano_Ataque(6), Dano_TipoArma, null)
                call Barras_Golpe(src, u)
            endif
            set n = n + 1
            if GetWidgetLife(u) > 0.405 then
                call Pod_Toque(p, w, a, qx, qy, u)
            endif
        endif
    endloop
    set s__GroundCollision_shaped = antes
    if n > 0 then
        call Cop_Arrancar()
    endif
    set src = null
    set o = null
    return n
endfunction

// El enemigo vivo más cercano a (x, y) que toca el radio r, en Pod_Blanco.
function Pod_Primero takes integer p, real x, real y, real r returns boolean
    local unit src = Cop_Fuente(p)
    local player o = Player(p)
    local boolean antes = s__GroundCollision_shaped
    local unit u
    local real e
    local real m = 1000000000.
    set Pod_Blanco = null
    set s__GroundCollision_shaped = true
    call GroupEnumUnitsInRange(Pod_Enum, x, y, r + 128., null)
    loop
        set u = FirstOfGroup(Pod_Enum)
        exitwhen u == null
        call GroupRemoveUnit(Pod_Enum, u)
        if GetWidgetLife(u) > 0.405 and s__GroundCollision_isTarget(u, src, o) and s__GroundCollision_touches(u, x, y, r) then
            set e = (GetUnitX(u) - x) * (GetUnitX(u) - x) + (GetUnitY(u) - y) * (GetUnitY(u) - y)
            if e < m then
                set m = e
                set Pod_Blanco = u
            endif
        endif
    endloop
    set s__GroundCollision_shaped = antes
    set src = null
    set o = null
    return Pod_Blanco != null
endfunction

// Punto pulsado llevado a una distancia entre a y b del héroe (fuera del mapa, el del héroe).
function Pod_Punto takes real a, real b returns nothing
    local real d = RMinBJ(b, RMaxBJ(a, Pod_PL))
    set Pod_PX = Pod_HX + d * Cos(Pod_PA)
    set Pod_PY = Pod_HY + d * Sin(Pod_PA)
    if not Cop_Dentro(Pod_PX, Pod_PY) then
        set Pod_PX = Pod_HX
        set Pod_PY = Pod_HY
    endif
endfunction

function Pod_Bala takes integer p, integer w, string m, real e, real z, real v, integer nt, real r, real d returns integer
    local integer i = Pz_Nuevo(p, w, 1)
    if i >= 0 then
        call Pz_Modelo(i, m, Pod_HX + 40. * Cos(Pod_PA), Pod_HY + 40. * Sin(Pod_PA), Pod_PA, z, e)
        set Pz_V[i] = v
        set Pz_NT[i] = nt
        set Pz_R[i] = r
        set Pz_D[i] = d
    endif
    return i
endfunction

// Salto de roca (tipo 2) desde (x, y) a 350 en la dirección a, f saltos más.
function Pod_Salto takes integer p, real x, real y, real a, integer f, real d returns nothing
    local integer i = Pz_Nuevo(p, 4, 2)
    if i < 0 then
        return
    endif
    call Pz_Modelo(i, "Abilities\\Weapons\\RockBoltMissile\\RockBoltMissile.mdl", x, y, a, 60., 1.6)
    set Pz_SX[i] = x
    set Pz_SY[i] = y
    set Pz_TX[i] = x + 350. * Cos(a)
    set Pz_TY[i] = y + 350. * Sin(a)
    if not Cop_Dentro(Pz_TX[i], Pz_TY[i]) then
        set Pz_TX[i] = x
        set Pz_TY[i] = y
    endif
    set Pz_NT[i] = 12
    set Pz_H[i] = 120.
    set Pz_F[i] = f
    set Pz_R[i] = 140.
    set Pz_D[i] = d
endfunction

// Disparo de halcón (tipo 1, guiado) hacia u.
function Pod_Halcon takes integer p, string m, real x, real y, unit u, real e, real d returns nothing
    local integer i = Pz_Nuevo(p, 8, 1)
    local real a = Atan2(GetUnitY(u) - y, GetUnitX(u) - x)
    if i < 0 then
        return
    endif
    call Pz_Modelo(i, m, x, y, a, 120., e)
    set Pz_V[i] = 27.
    set Pz_NT[i] = 60
    set Pz_R[i] = 50.
    set Pz_D[i] = d
    set Pz_Ob[i] = u
endfunction

// --- Lanzamientos del Tauren: Pod_HX/HY héroe, Pod_PX/PY punto, Pod_PA ángulo, Pod_PL distancia, Pod_PB daño base ---
function Pod_LanzarA takes integer p, integer w returns nothing
    local integer i
    local integer n
    local real b = Pod_PB
    local unit h = Game_Hero[p]
    if w == 0 then
        call Pod_Bala(p, 0, "Abilities\\Weapons\\AncientProtectorMissile\\AncientProtectorMissile.mdl", 0.9, 60., 32., 28, 50., 3. * b)
    elseif w == 1 then
        set n = 0
        loop
            exitwhen n > 2
            set i = Pz_Nuevo(p, 1, 4)
            if i >= 0 then
                call Pz_Modelo(i, "Abilities\\Weapons\\SpiritOfVengeanceMissile\\SpiritOfVengeanceMissile.mdl", Pod_HX, Pod_HY, 0., 90., 1.3)
                set Pz_H[i] = 2.0944 * I2R(n)
                set Pz_V[i] = 0.12
                set Pz_R[i] = 200.
                set Pz_NT[i] = 200
                set Pz_D[i] = 2. * b
                if n == 0 then
                    set Pz_F[i] = 1
                    set Pz_Ob[i] = h
                    call SetUnitVertexColor(h, 255, 255, 255, 110)
                endif
            endif
            set n = n + 1
        endloop
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Orc\\AncestralSpirit\\AncestralSpiritCaster.mdl", Pod_HX, Pod_HY))
    elseif w == 2 then
        call Pod_Bala(p, 2, "Abilities\\Weapons\\FarseerMissile\\FarseerMissile.mdl", 1.2, 60., 35., 26, 45., 3. * b)
    elseif w == 3 then
        set i = Pz_Nuevo(p, 3, 9)
        if i >= 0 then
            set Pz_X[i] = Pod_HX
            set Pz_Y[i] = Pod_HY
            set Pz_A[i] = Pod_PA
            set Pz_U[i] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'dumi', Pod_HX, Pod_HY, Pod_PA * bj_RADTODEG)
            set Pz_U2[i] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'dumi', Pod_HX, Pod_HY, Pod_PA * bj_RADTODEG)
            call SetUnitFlyHeight(Pz_U[i], 0., 0.)
            call SetUnitFlyHeight(Pz_U2[i], 0., 0.)
            call Esc_Pon(Pz_U[i], 1.3, 1.3, 1.3)
            call Esc_Pon(Pz_U2[i], 1.3, 1.3, 1.3)
            set Pz_E[i] = AddSpecialEffectTarget("units\\orc\\StasisTotem\\StasisTotem.mdl", Pz_U[i], "origin")
            set Pz_E2[i] = AddSpecialEffectTarget("units\\orc\\StasisTotem\\StasisTotem.mdl", Pz_U2[i], "origin")
            set Pz_L[i] = AddLightningEx("CLPB", true, Pod_HX, Pod_HY, Cop_Z(Pod_HX, Pod_HY) + 90., Pod_HX, Pod_HY, Cop_Z(Pod_HX, Pod_HY) + 90.)
            set Pz_V[i] = 14.
            set Pz_NT[i] = 60
            set Pz_R[i] = 50.
            set Pz_D[i] = 10. * b
            set Pz_G[i] = CreateGroup()
        endif
    elseif w == 4 then
        call Pod_Salto(p, Pod_HX, Pod_HY, Pod_PA, 3, 3. * b)
    elseif w == 5 then
        set i = Pod_Bala(p, 5, "Abilities\\Weapons\\AncientProtectorMissile\\AncientProtectorMissile.mdl", 2.6, 40., 20., 50, 110., 9. * b)
        if i >= 0 then
            set Pz_G[i] = CreateGroup()
        endif
    elseif w == 6 then
        set i = Pod_Bala(p, 6, "Abilities\\Weapons\\GlaiveMissile\\GlaiveMissile.mdl", 1.5, 60., 34., 30, 70., 3. * b)
        if i >= 0 then
            set Pz_G[i] = CreateGroup()
        endif
    elseif w == 7 then
        set i = Pz_Nuevo(p, 7, 3)
        if i >= 0 then
            set Pz_Ob[i] = h
            set Pz_E[i] = AddSpecialEffectTarget("Abilities\\Spells\\NightElf\\Barkskin\\BarkSkinTarget.mdl", h, "chest")
            call BM_Add(h, 0, 20)
            set Pz_NT[i] = 267
        endif
        set n = 0
        loop
            exitwhen n > 3
            set i = Pz_Nuevo(p, 7, 4)
            if i >= 0 then
                call Pz_Modelo(i, "Abilities\\Weapons\\RockBoltMissile\\RockBoltMissile.mdl", Pod_HX, Pod_HY, 0., 70., 1.5)
                set Pz_H[i] = 1.5708 * I2R(n)
                set Pz_V[i] = 0.15
                set Pz_R[i] = 130.
                set Pz_NT[i] = 267
                set Pz_D[i] = 2. * b
            endif
            set n = n + 1
        endloop
    endif
    set h = null
endfunction

function Pod_LanzarB takes integer p, integer w returns nothing
    local integer i
    local real b = Pod_PB
    if w == 8 then
        if Pod_Primero(p, Pod_PX, Pod_PY, 600.) then
            set Pod_Tmp = Pod_Blanco
        else
            set Pod_Tmp = null
        endif
        set i = Pod_Bala(p, 8, "Units\\Creeps\\WarEagle\\WarEagle.mdl", 0.45, 110., 26., 60, 50., 3. * b)
        if i >= 0 then
            set Pz_A[i] = Pod_PA + 0.6
            set Pz_Ob[i] = Pod_Tmp
        endif
        set i = Pod_Bala(p, 8, "Units\\Creeps\\WarEagle\\WarEagle.mdl", 0.45, 110., 26., 60, 50., 3. * b)
        if i >= 0 then
            set Pz_A[i] = Pod_PA - 0.6
            set Pz_Ob[i] = Pod_Tmp
        endif
        set Pod_Tmp = null
    elseif w == 9 then
        set i = Pz_Nuevo(p, 9, 4)
        if i >= 0 then
            call Pz_Modelo(i, "Units\\Creeps\\WarEagle\\WarEagle.mdl", Pod_HX, Pod_HY, 0., 200., 0.8)
            set Pz_V[i] = 0.07
            set Pz_R[i] = 140.
            set Pz_NT[i] = 333
            set Pz_D[i] = 2.5 * b
        endif
    elseif w == 10 then
        call Pod_Bala(p, 10, "Abilities\\Weapons\\LichMissile\\LichMissile.mdl", 1.3, 60., 38., 26, 45., 3. * b)
    elseif w == 11 then
        set i = Pz_Nuevo(p, 11, 5)
        if i >= 0 then
            set Pz_U[i] = CreateUnit(Player(p), 'hCp0', Pod_HX, Pod_HY, Pod_PA * bj_RADTODEG)
            call SetUnitVertexColor(Pz_U[i], 150, 220, 255, 170)
            call SetUnitPathing(Pz_U[i], false)
            call SetUnitAnimation(Pz_U[i], "walk")
            call SetUnitTimeScale(Pz_U[i], 2.5)
            set Pz_E[i] = AddSpecialEffectTarget("Abilities\\Spells\\Undead\\FrostArmor\\FrostArmorTarget.mdl", Pz_U[i], "chest")
            set Pz_X[i] = Pod_HX
            set Pz_Y[i] = Pod_HY
            set Pz_A[i] = Pod_PA
            set Pz_V[i] = 30.
            set Pz_NT[i] = 30
            set Pz_R[i] = 120.
            set Pz_D[i] = 9. * b
            set Pz_G[i] = CreateGroup()
        endif
    elseif w == 12 then
        set i = Pod_Bala(p, 12, "Abilities\\Spells\\NightElf\\Cyclone\\CycloneTarget.mdl", 0.6, 0., 24., 32, 90., 2.5 * b)
        if i >= 0 then
            set Pz_G[i] = CreateGroup()
        endif
    elseif w == 13 then
        call Pod_Punto(0., 900.)
        set i = Pz_Nuevo(p, 13, 3)
        if i >= 0 then
            call Pz_Modelo(i, "Abilities\\Spells\\Other\\Tornado\\TornadoElemental.mdl", Pod_PX, Pod_PY, 0., 0., 1.)
            set Pz_NT[i] = 200
            set Pz_R[i] = 180.
            set Pz_D[i] = 1.5 * b
        endif
    elseif w == 14 then
        call Pod_Punto(60., 450.)
        set Cop_Fac = 1.
        set Cop_AFac = 1.
        call Cop_Fisura(p, Pod_HX, Pod_HY, Pod_PX, Pod_PY, 1.2 * b)
        set Pod_Seg = true
        set Pod_SX2 = Pod_PX
        set Pod_SY2 = Pod_PY
        call Pod_Golpe(p, 14, null, Pod_PA, Pod_HX, Pod_HY, 90., 3. * b)
        call s__RapidPair_dash(Game_Pair[p], Pod_PX, Pod_PY)
        call Cop_Arrancar()
    elseif w == 15 then
        call Pod_Punto(250., 900.)
        set i = Pz_Nuevo(p, 15, 2)
        if i >= 0 then
            set Pz_U[i] = CreateUnit(Player(p), 'hCp0', Pod_HX, Pod_HY, Pod_PA * bj_RADTODEG)
            call Esc_Pon(Pz_U[i], 1.8, 1.8, 1.8)
            call SetUnitVertexColor(Pz_U[i], 140, 210, 255, 170)
            call SetUnitPathing(Pz_U[i], false)
            if UnitAddAbility(Pz_U[i], 'Amrf') then
                call UnitRemoveAbility(Pz_U[i], 'Amrf')
            endif
            call SetUnitAnimation(Pz_U[i], "attack slam")
            set Pz_X[i] = Pod_HX
            set Pz_Y[i] = Pod_HY
            set Pz_A[i] = Pod_PA
            set Pz_Z[i] = 0.
            set Pz_SX[i] = Pod_HX
            set Pz_SY[i] = Pod_HY
            set Pz_TX[i] = Pod_PX
            set Pz_TY[i] = Pod_PY
            set Pz_NT[i] = 22
            set Pz_H[i] = 250.
            set Pz_R[i] = 380.
            set Pz_D[i] = 12. * b
        endif
    endif
endfunction

function Pod_LanzarC takes integer p, integer w returns nothing
    local integer i
    local integer n
    local real b = Pod_PB
    local real a
    if w == 16 then
        set i = Pz_Nuevo(p, 16, 6)
        if i >= 0 then
            call Pz_Modelo(i, "Abilities\\Weapons\\RexxarMissile\\RexxarMissile.mdl", Pod_HX, Pod_HY, Pod_PA, 60., 1.3)
            set Pz_V[i] = 30.
            set Pz_NT[i] = 22
            set Pz_R[i] = 70.
            set Pz_D[i] = 3. * b
            set Pz_G[i] = CreateGroup()
        endif
    elseif w == 17 then
        call Pod_Punto(0., 900.)
        set i = Pz_Nuevo(p, 17, 3)
        if i >= 0 then
            set Pz_X[i] = Pod_PX
            set Pz_Y[i] = Pod_PY
            set Pz_NT[i] = 133
            set Pz_R[i] = 320.
            set Pz_D[i] = b
        endif
        set n = 0
        loop
            exitwhen n > 9
            set a = 0.6283 * I2R(n)
            call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\NightElf\\EntanglingRoots\\EntanglingRootsTarget.mdl", Pod_PX + 300. * Cos(a), Pod_PY + 300. * Sin(a)))
            set n = n + 1
        endloop
        set Pod_tAtu = 2.5
        set Pod_tRaiz = true
        call Pod_Golpe(p, 17, null, 0., Pod_PX, Pod_PY, 320., 4. * b)
        set Pod_tRaiz = false
    elseif w == 18 then
        set i = Pz_Nuevo(p, 18, 7)
        if i >= 0 then
            set a = Pod_PA + bj_PI / 2.
            set Pz_X[i] = Pod_HX + 80. * Cos(a)
            set Pz_Y[i] = Pod_HY + 80. * Sin(a)
            set Pz_U[i] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'osw1', Pz_X[i], Pz_Y[i], Pod_PA * bj_RADTODEG)
            call UnitAddAbility(Pz_U[i], 'Aloc')
            call UnitRemoveAbility(Pz_U[i], 'Aatk')
            call SetUnitPathing(Pz_U[i], false)
            call SetUnitVertexColor(Pz_U[i], 170, 220, 255, 210)
            set Pz_NT[i] = 200
            set Pz_D[i] = 2.5 * b
            call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Orc\\FeralSpirit\\feralspirittarget.mdl", Pz_X[i], Pz_Y[i]))
        endif
    elseif w == 19 then
        call Pod_Punto(0., 600.)
        set i = Pz_Nuevo(p, 19, 3)
        if i >= 0 then
            call Pz_Modelo(i, "units\\orc\\HealingWard\\HealingWard.mdl", Pod_PX, Pod_PY, 0., 0., 1.2)
            set Pz_NT[i] = 267
            set Pz_R[i] = 450.
        endif
    elseif w == 20 then
        call Pod_Bala(p, 20, "Abilities\\Spells\\NightElf\\EntanglingRoots\\EntanglingRootsTarget.mdl", 0.5, 0., 30., 27, 55., 3. * b)
    elseif w == 21 then
        call Pod_Punto(0., 900.)
        set i = Pz_Nuevo(p, 21, 3)
        if i >= 0 then
            call Pz_Modelo(i, "Abilities\\Spells\\NightElf\\Tranquility\\TranquilityTarget.mdl", Pod_PX, Pod_PY, 0., 0., 1.5)
            set Pz_NT[i] = 233
            set Pz_R[i] = 500.
            set Pz_D[i] = 0.6 * b
        endif
    elseif w == 22 then
        set i = Pz_Nuevo(p, 22, 1)
        if i >= 0 then
            set Pz_X[i] = Pod_HX
            set Pz_Y[i] = Pod_HY
            set Pz_A[i] = Pod_PA
            set Pz_V[i] = 45.
            set Pz_NT[i] = 18
            set Pz_R[i] = 75.
            set Pz_D[i] = 3.5 * b
            set Pz_G[i] = CreateGroup()
        endif
    elseif w == 23 then
        call Pod_Punto(0., 900.)
        set i = Pz_Nuevo(p, 23, 3)
        if i >= 0 then
            set Pz_X[i] = Pod_PX
            set Pz_Y[i] = Pod_PY
            set Pz_NT[i] = 133
            set Pz_R[i] = 380.
            set Pz_D[i] = 3. * b
        endif
    endif
endfunction

function Pod_Lanzar takes integer p, integer k, boolean c, real px, real py returns nothing
    local unit h = Game_Hero[p]
    local integer w = k * 2
    if c then
        set w = w + 1
    endif
    set Pod_HX = GetUnitX(h)
    set Pod_HY = GetUnitY(h)
    set Pod_PX = px
    set Pod_PY = py
    set Pod_PA = Atan2(py - Pod_HY, px - Pod_HX)
    set Pod_PL = SquareRoot((px - Pod_HX) * (px - Pod_HX) + (py - Pod_HY) * (py - Pod_HY))
    if Pod_PL < 8. then
        set Pod_PA = GetUnitFacing(h) * bj_DEGTORAD
        set Pod_PL = 600.
        set Pod_PX = Pod_HX + 600. * Cos(Pod_PA)
        set Pod_PY = Pod_HY + 600. * Sin(Pod_PA)
    endif
    set Pod_PB = Pod_B(p)
    call SetUnitFacing(h, Pod_PA * bj_RADTODEG)
    if w <= 7 then
        call Pod_LanzarA(p, w)
    elseif w <= 15 then
        call Pod_LanzarB(p, w)
    else
        call Pod_LanzarC(p, w)
    endif
    set h = null
endfunction

// --- Tics de las piezas: true para quitarla ---
// Choque o final de una bala; u es el blanco (null al acabar el recorrido). true: se quita.
function Pod_Impacto takes integer i, unit u returns boolean
    local integer p = Pz_P[i]
    local integer w = Pz_W[i]
    local integer j
    local integer n
    local real x = Pz_X[i]
    local real y = Pz_Y[i]
    if u != null then
        set x = GetUnitX(u)
        set y = GetUnitY(u)
    endif
    if w == 0 then
        call DestroyEffect(AddSpecialEffect("Abilities\\Weapons\\AncientProtectorMissile\\AncientProtectorMissile.mdl", x, y))
        call Pod_Golpe(p, 0, null, Pz_A[i], x, y, 170., Pz_D[i])
        set j = Pz_Nuevo(p, 0, 3)
        if j >= 0 then
            set Pz_X[j] = x
            set Pz_Y[j] = y
            set Pz_NT[j] = 100
            set Pz_R[j] = 170.
            set Pz_D[j] = Pz_D[i] / 6.
        endif
        call Cop_Anillo(x, y, 170., 8)
    elseif w == 2 then
        if u != null then
            call Pod_Golpe(p, 2, null, Pz_A[i], x, y, 60., Pz_D[i])
            call Cop_Cadena(p, u, 4, Pz_D[i] * 0.8)
            call Cop_Arrancar()
        endif
    elseif w == 5 then
        set n = -2
        loop
            exitwhen n > 2
            call Pod_Salto(p, x, y, Pz_A[i] + 0.5 * I2R(n), 1, Pz_D[i] / 3.)
            set n = n + 1
        endloop
    elseif w == 10 then
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Undead\\FrostNova\\FrostNovaTarget.mdl", x, y))
        call Pod_Golpe(p, 10, null, Pz_A[i], x, y, 90., Pz_D[i])
    elseif w == 20 then
        if u != null then
            call Pod_Golpe(p, 20, null, Pz_A[i], x, y, 40., Pz_D[i])
            if GetWidgetLife(u) > 0.405 and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetUnitState(u, UNIT_STATE_MAX_LIFE) < 6000. then
                set Pz_F[i] = 1
                set Pz_Ob[i] = u
                set Pz_K[i] = 0
                return false
            endif
        endif
    elseif u != null then
        call Pod_Golpe(p, w, null, Pz_A[i], x, y, Pz_R[i], Pz_D[i])
    endif
    return true
endfunction

// Raíces que arrastran: lleva al enemigo hasta el héroe.
function Pod_Arrastre takes integer i returns boolean
    local integer p = Pz_P[i]
    local unit u = Pz_Ob[i]
    local unit h = Game_Hero[p]
    local real dx
    local real dy
    local real d
    local real x
    local real y
    set Pz_K[i] = Pz_K[i] + 1
    if u == null or GetWidgetLife(u) <= 0.405 or GetUnitTypeId(u) == 0 or not UnitAlive(h) then
        set u = null
        set h = null
        return true
    endif
    set dx = GetUnitX(h) - Pz_X[i]
    set dy = GetUnitY(h) - Pz_Y[i]
    set d = SquareRoot(dx * dx + dy * dy)
    if d < 130. or Pz_K[i] > 45 then
        call Cop_Aturdir(u, 0.8)
        call Pod_Golpe(p, 20, null, Pz_A[i], GetUnitX(u), GetUnitY(u), 60., Pz_D[i] * 0.6)
        call Cop_Arrancar()
        set u = null
        set h = null
        return true
    endif
    set x = Pz_X[i] + dx / d * 26.
    set y = Pz_Y[i] + dy / d * 26.
    set Pz_X[i] = x
    set Pz_Y[i] = y
    call SetUnitX(Pz_U[i], x)
    call SetUnitY(Pz_U[i], y)
    if IsUnitType(u, UNIT_TYPE_FLYING) or IsTerrainWalkable(x, y) then
        call SetUnitX(u, x)
        call SetUnitY(u, y)
    endif
    if ModuloInteger(Pz_K[i], 3) == 0 then
        call DestroyEffect(AddSpecialEffect("Objects\\Spawnmodels\\Undead\\ImpaleTargetDust\\ImpaleTargetDust.mdl", x, y))
    endif
    set u = null
    set h = null
    return false
endfunction

// Tipo 1: bala recta (guiada si es de halcón); con grupo atraviesa, sin grupo choca con el primero.
function Pod_TBala takes integer i returns boolean
    local integer p = Pz_P[i]
    local integer w = Pz_W[i]
    local real x
    local real y
    local real e
    if w == 20 and Pz_F[i] == 1 then
        return Pod_Arrastre(i)
    endif
    if w == 8 then
        if Pz_Ob[i] != null and (GetWidgetLife(Pz_Ob[i]) <= 0.405 or GetUnitTypeId(Pz_Ob[i]) == 0) then
            set Pz_Ob[i] = null
        endif
        if Pz_Ob[i] == null and ModuloInteger(Pz_K[i], 8) == 0 and Pod_Primero(p, Pz_X[i], Pz_Y[i], 500.) then
            set Pz_Ob[i] = Pod_Blanco
        endif
        if Pz_Ob[i] != null then
            set e = Atan2(GetUnitY(Pz_Ob[i]) - Pz_Y[i], GetUnitX(Pz_Ob[i]) - Pz_X[i]) - Pz_A[i]
            loop
                exitwhen e <= bj_PI
                set e = e - 2. * bj_PI
            endloop
            loop
                exitwhen e >= - bj_PI
                set e = e + 2. * bj_PI
            endloop
            set Pz_A[i] = Pz_A[i] + RMaxBJ(-0.2, RMinBJ(0.2, e))
        endif
        call SetUnitFacing(Pz_U[i], Pz_A[i] * bj_RADTODEG)
    endif
    set x = Pz_X[i] + Pz_V[i] * Cos(Pz_A[i])
    set y = Pz_Y[i] + Pz_V[i] * Sin(Pz_A[i])
    set Pz_K[i] = Pz_K[i] + 1
    if not Cop_Dentro(x, y) or (w == 5 and IsTerrainPathable(x, y, PATHING_TYPE_WALKABILITY)) then
        return Pod_Impacto(i, null)
    endif
    set Pz_X[i] = x
    set Pz_Y[i] = y
    if Pz_U[i] != null then
        call SetUnitX(Pz_U[i], x)
        call SetUnitY(Pz_U[i], y)
    endif
    if w == 22 then
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Undead\\Impale\\ImpaleMissTarget.mdl", x, y))
    elseif (w == 20 or w == 12) and ModuloInteger(Pz_K[i], 3) == 0 then
        call DestroyEffect(AddSpecialEffect("Objects\\Spawnmodels\\Undead\\ImpaleTargetDust\\ImpaleTargetDust.mdl", x, y))
    endif
    if Pz_G[i] != null then
        call Pod_Golpe(p, w, Pz_G[i], Pz_A[i], x, y, Pz_R[i], Pz_D[i])
    elseif Pod_Primero(p, x, y, Pz_R[i]) then
        set Pod_Tmp = Pod_Blanco
        if Pod_Impacto(i, Pod_Tmp) then
            set Pod_Tmp = null
            return true
        endif
        set Pod_Tmp = null
        return false
    endif
    if Pz_K[i] >= Pz_NT[i] then
        if w == 0 or w == 5 or w == 10 then
            return Pod_Impacto(i, null)
        endif
        return true
    endif
    return false
endfunction

// Tipo 2: vuelo en arco (roca saltarina; copia gigante del salto).
function Pod_TArco takes integer i returns boolean
    local integer p = Pz_P[i]
    local integer n
    local real t
    local real a
    set Pz_K[i] = Pz_K[i] + 1
    set t = I2R(Pz_K[i]) / I2R(Pz_NT[i])
    if t > 1. then
        set t = 1.
    endif
    set Pz_X[i] = Pz_SX[i] + (Pz_TX[i] - Pz_SX[i]) * t
    set Pz_Y[i] = Pz_SY[i] + (Pz_TY[i] - Pz_SY[i]) * t
    call SetUnitX(Pz_U[i], Pz_X[i])
    call SetUnitY(Pz_U[i], Pz_Y[i])
    call SetUnitFlyHeight(Pz_U[i], Pz_Z[i] + 4. * Pz_H[i] * t * (1. - t), 0.)
    if t < 1. then
        return false
    endif
    if Pz_W[i] == 15 then
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Orc\\WarStomp\\WarStompCaster.mdl", Pz_X[i], Pz_Y[i]))
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\Thunderclap\\ThunderClapCaster.mdl", Pz_X[i], Pz_Y[i]))
        call Pod_Golpe(p, 15, null, Pz_A[i], Pz_X[i], Pz_Y[i], Pz_R[i], Pz_D[i])
        call Cop_Temblor(Pz_X[i], Pz_Y[i], 1500., 7., 0.6)
        set Cop_Fac = 1.
        set Cop_AFac = 1.
        set n = 0
        loop
            exitwhen n > 2
            set a = Pz_A[i] + 2.0944 * I2R(n)
            call Cop_Fisura(p, Pz_X[i] + 60. * Cos(a), Pz_Y[i] + 60. * Sin(a), Pz_X[i] + 420. * Cos(a), Pz_Y[i] + 420. * Sin(a), Pz_D[i] / 10.)
            set n = n + 1
        endloop
        call Cop_Arrancar()
        return true
    endif
    call DestroyEffect(AddSpecialEffect("Objects\\Spawnmodels\\Undead\\ImpaleTargetDust\\ImpaleTargetDust.mdl", Pz_X[i], Pz_Y[i]))
    call Pod_Golpe(p, 4, null, Pz_A[i], Pz_X[i], Pz_Y[i], Pz_R[i], Pz_D[i])
    if Pz_F[i] > 0 then
        set Pz_F[i] = Pz_F[i] - 1
        set Pz_SX[i] = Pz_X[i]
        set Pz_SY[i] = Pz_Y[i]
        set Pz_TX[i] = Pz_X[i] + 350. * Cos(Pz_A[i])
        set Pz_TY[i] = Pz_Y[i] + 350. * Sin(Pz_A[i])
        if Cop_Dentro(Pz_TX[i], Pz_TY[i]) then
            set Pz_K[i] = 0
            return false
        endif
    endif
    return true
endfunction

// Tipo 3: zona fija (lodo, armadura, tornado, raíces, tótem sanador, calma, lluvia de magma).
function Pod_TZona takes integer i returns boolean
    local integer p = Pz_P[i]
    local integer w = Pz_W[i]
    local integer k
    local integer j
    local real a
    local real r
    set Pz_K[i] = Pz_K[i] + 1
    set k = Pz_K[i]
    if w == 0 then
        if ModuloInteger(k, 15) == 1 then
            call Pod_Golpe(p, 0, null, 0., Pz_X[i], Pz_Y[i], Pz_R[i], Pz_D[i])
            call Cop_Anillo(Pz_X[i], Pz_Y[i], Pz_R[i], 6)
        endif
    elseif w == 13 then
        call Cop_Atraer(p, Pz_X[i], Pz_Y[i], 500., 7., 70.)
        if ModuloInteger(k, 10) == 0 then
            call Pod_Golpe(p, 13, null, 0., Pz_X[i], Pz_Y[i], Pz_R[i], Pz_D[i])
        endif
    elseif w == 17 then
        if ModuloInteger(k, 17) == 0 then
            set Pod_tAtu = 1.
            call Pod_Golpe(p, 17, null, 0., Pz_X[i], Pz_Y[i], Pz_R[i], Pz_D[i])
        endif
    elseif w == 19 then
        if ModuloInteger(k, 17) == 0 then
            set j = 0
            loop
                exitwhen j > 7
                if UnitAlive(Game_Hero[j]) and IsUnitInRangeXY(Game_Hero[j], Pz_X[i], Pz_Y[i], Pz_R[i]) then
                    call SetWidgetLife(Game_Hero[j], GetWidgetLife(Game_Hero[j]) + 0.03 * GetUnitState(Game_Hero[j], UNIT_STATE_MAX_LIFE))
                    if ModuloInteger(k, 34) == 0 then
                        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Human\\Heal\\HealTarget.mdl", Game_Hero[j], "origin"))
                    endif
                endif
                set j = j + 1
            endloop
            call Cop_FrenarArea(p, Pz_X[i], Pz_Y[i], Pz_R[i], 0.7)
            call Cop_Arrancar()
        endif
    elseif w == 21 then
        if ModuloInteger(k, 10) == 0 then
            call Cop_FrenarArea(p, Pz_X[i], Pz_Y[i], Pz_R[i], 0.5)
            call Pod_Golpe(p, 21, null, 0., Pz_X[i], Pz_Y[i], Pz_R[i], Pz_D[i])
            call Cop_Arrancar()
        endif
    elseif w == 23 then
        if ModuloInteger(k, 6) == 0 then
            set j = Pz_Nuevo(p, 23, 8)
            if j >= 0 then
                set a = GetRandomReal(0., 2. * bj_PI)
                set r = Pz_R[i] * SquareRoot(GetRandomReal(0., 1.))
                call Pz_Modelo(j, "Abilities\\Weapons\\DemolisherFireMissile\\DemolisherFireMissile.mdl", Pz_X[i] + r * Cos(a), Pz_Y[i] + r * Sin(a), - bj_PI / 2., 700., 1.4)
                set Pz_D[j] = Pz_D[i]
            endif
        endif
    endif
    return k >= Pz_NT[i]
endfunction

// Tipo 4: órbita alrededor del héroe (velo, armadura, halcón guardián).
function Pod_TOrbita takes integer i returns boolean
    local integer p = Pz_P[i]
    local integer w = Pz_W[i]
    local unit h = Game_Hero[p]
    local real hx
    local real hy
    set Pz_K[i] = Pz_K[i] + 1
    if not UnitAlive(h) then
        set h = null
        return true
    endif
    set hx = GetUnitX(h)
    set hy = GetUnitY(h)
    set Pz_H[i] = Pz_H[i] + Pz_V[i]
    set Pz_X[i] = hx + Pz_R[i] * Cos(Pz_H[i])
    set Pz_Y[i] = hy + Pz_R[i] * Sin(Pz_H[i])
    call SetUnitX(Pz_U[i], Pz_X[i])
    call SetUnitY(Pz_U[i], Pz_Y[i])
    if w == 1 then
        if ModuloInteger(Pz_K[i], 10) == 0 then
            call Pod_Golpe(p, 1, null, 0., Pz_X[i], Pz_Y[i], 110., Pz_D[i])
            if Pz_F[i] == 1 then
                call Cop_FrenarArea(p, hx, hy, 400., 1.)
                call Cop_Arrancar()
            endif
        endif
    elseif w == 7 then
        if ModuloInteger(Pz_K[i], 8) == 0 then
            call Pod_Golpe(p, 7, null, 0., Pz_X[i], Pz_Y[i], 80., Pz_D[i])
        endif
    elseif w == 9 then
        call SetUnitFacing(Pz_U[i], (Pz_H[i] + bj_PI / 2.) * bj_RADTODEG)
        if ModuloInteger(Pz_K[i], 20) == 0 and Pod_Primero(p, hx, hy, 800.) then
            call Pod_Halcon(p, "Abilities\\Weapons\\SpiritOfVengeanceMissile\\SpiritOfVengeanceMissile.mdl", Pz_X[i], Pz_Y[i], Pod_Blanco, 0.9, Pz_D[i])
        endif
    endif
    set h = null
    return Pz_K[i] >= Pz_NT[i]
endfunction

// Tipo 5: la copia de la Embestida helada.
function Pod_TCopia takes integer i returns boolean
    local integer p = Pz_P[i]
    local real x = Pz_X[i] + Pz_V[i] * Cos(Pz_A[i])
    local real y = Pz_Y[i] + Pz_V[i] * Sin(Pz_A[i])
    set Pz_K[i] = Pz_K[i] + 1
    if Pz_K[i] > Pz_NT[i] or not Cop_Dentro(x, y) or IsTerrainPathable(x, y, PATHING_TYPE_WALKABILITY) then
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Undead\\FrostNova\\FrostNovaTarget.mdl", Pz_X[i], Pz_Y[i]))
        call Pod_Golpe(p, 11, null, Pz_A[i], Pz_X[i], Pz_Y[i], 260., Pz_D[i] * 0.55)
        return true
    endif
    set Pz_X[i] = x
    set Pz_Y[i] = y
    call SetUnitX(Pz_U[i], x)
    call SetUnitY(Pz_U[i], y)
    call Pod_Golpe(p, 11, Pz_G[i], Pz_A[i], x, y, Pz_R[i], Pz_D[i])
    return false
endfunction

// Tipo 6: hacha que va y vuelve al héroe (golpea otra vez a la vuelta).
function Pod_TRetorno takes integer i returns boolean
    local integer p = Pz_P[i]
    local unit h = Game_Hero[p]
    local real dx
    local real dy
    local real d
    set Pz_K[i] = Pz_K[i] + 1
    if Pz_F[i] == 0 then
        set dx = Pz_X[i] + Pz_V[i] * Cos(Pz_A[i])
        set dy = Pz_Y[i] + Pz_V[i] * Sin(Pz_A[i])
        if Pz_K[i] >= Pz_NT[i] or not Cop_Dentro(dx, dy) then
            set Pz_F[i] = 1
            call GroupClear(Pz_G[i])
        else
            set Pz_X[i] = dx
            set Pz_Y[i] = dy
        endif
    else
        if not UnitAlive(h) then
            set h = null
            return true
        endif
        set dx = GetUnitX(h) - Pz_X[i]
        set dy = GetUnitY(h) - Pz_Y[i]
        set d = SquareRoot(dx * dx + dy * dy)
        if d < 60. or Pz_K[i] > 90 then
            set h = null
            return true
        endif
        set Pz_A[i] = Atan2(dy, dx)
        set Pz_X[i] = Pz_X[i] + dx / d * 34.
        set Pz_Y[i] = Pz_Y[i] + dy / d * 34.
    endif
    call SetUnitX(Pz_U[i], Pz_X[i])
    call SetUnitY(Pz_U[i], Pz_Y[i])
    call Pod_Golpe(p, 16, Pz_G[i], Pz_A[i], Pz_X[i], Pz_Y[i], Pz_R[i], Pz_D[i])
    set h = null
    return false
endfunction

// Tipo 7: lobo espiritual que muerde al enemigo más cercano al héroe (o le sigue).
function Pod_TLobo takes integer i returns boolean
    local integer p = Pz_P[i]
    local unit h = Game_Hero[p]
    local unit u = Pz_U[i]
    local real tx
    local real ty
    local real dx
    local real dy
    local real d
    set Pz_K[i] = Pz_K[i] + 1
    if Pz_K[i] >= Pz_NT[i] or not UnitAlive(h) then
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Orc\\FeralSpirit\\feralspiritdone.mdl", Pz_X[i], Pz_Y[i]))
        set h = null
        set u = null
        return true
    endif
    if Pz_F[i] > 0 then
        set Pz_F[i] = Pz_F[i] - 1
    endif
    if Pz_Ob[i] != null and (GetWidgetLife(Pz_Ob[i]) <= 0.405 or GetUnitTypeId(Pz_Ob[i]) == 0) then
        set Pz_Ob[i] = null
    endif
    if Pz_Ob[i] == null or ModuloInteger(Pz_K[i], 15) == 0 then
        if Pod_Primero(p, GetUnitX(h), GetUnitY(h), 800.) then
            set Pz_Ob[i] = Pod_Blanco
        else
            set Pz_Ob[i] = null
        endif
    endif
    if Pz_Ob[i] != null then
        set tx = GetUnitX(Pz_Ob[i])
        set ty = GetUnitY(Pz_Ob[i])
    else
        set tx = GetUnitX(h)
        set ty = GetUnitY(h)
    endif
    set dx = tx - Pz_X[i]
    set dy = ty - Pz_Y[i]
    set d = SquareRoot(dx * dx + dy * dy)
    if d > 1. then
        call SetUnitFacing(u, Atan2(dy, dx) * bj_RADTODEG)
    endif
    if Pz_Ob[i] != null and d < 75. then
        if Pz_F[i] <= 0 then
            call UnitDamageTarget(Cop_Fuente(p), Pz_Ob[i], Her_Dano(p, Pz_D[i]), false, false, Dano_Ataque(6), Dano_TipoArma, null)
            call Barras_Golpe(Cop_Fuente(p), Pz_Ob[i])
            call SetUnitAnimation(u, "attack")
            set Pz_H[i] = 2.
            set Pz_F[i] = 20
        endif
    elseif Pz_Ob[i] != null or d > 160. then
        set Pz_X[i] = Pz_X[i] + dx / d * RMinBJ(17., d)
        set Pz_Y[i] = Pz_Y[i] + dy / d * RMinBJ(17., d)
        call SetUnitX(u, Pz_X[i])
        call SetUnitY(u, Pz_Y[i])
        if Pz_H[i] != 1. and Pz_F[i] <= 8 then
            call SetUnitAnimation(u, "walk")
            set Pz_H[i] = 1.
        endif
    elseif Pz_H[i] != 0. and Pz_F[i] <= 8 then
        call SetUnitAnimation(u, "stand")
        set Pz_H[i] = 0.
    endif
    set h = null
    set u = null
    return false
endfunction

// Tipo 8: roca de magma que cae.
function Pod_TCaida takes integer i returns boolean
    local real z
    set Pz_K[i] = Pz_K[i] + 1
    set z = 700. - 35. * I2R(Pz_K[i])
    if z <= 0. then
        call DestroyEffect(AddSpecialEffect("Abilities\\Weapons\\DemolisherFireMissile\\DemolisherFireMissile.mdl", Pz_X[i], Pz_Y[i]))
        call Pod_Golpe(Pz_P[i], 23, null, 0., Pz_X[i], Pz_Y[i], 130., Pz_D[i])
        return true
    endif
    call SetUnitFlyHeight(Pz_U[i], z, 0.)
    return false
endfunction

// Tipo 9: cerca de dos tótems con un rayo entre ellos que avanza.
function Pod_TPared takes integer i returns boolean
    local integer p = Pz_P[i]
    local real x = Pz_X[i] + Pz_V[i] * Cos(Pz_A[i])
    local real y = Pz_Y[i] + Pz_V[i] * Sin(Pz_A[i])
    local real c = 160. * Cos(Pz_A[i] + bj_PI / 2.)
    local real s = 160. * Sin(Pz_A[i] + bj_PI / 2.)
    local real t
    set Pz_K[i] = Pz_K[i] + 1
    if Pz_K[i] > Pz_NT[i] or not Cop_Dentro(x + c, y + s) or not Cop_Dentro(x - c, y - s) then
        return true
    endif
    set Pz_X[i] = x
    set Pz_Y[i] = y
    call SetUnitX(Pz_U[i], x + c)
    call SetUnitY(Pz_U[i], y + s)
    call SetUnitX(Pz_U2[i], x - c)
    call SetUnitY(Pz_U2[i], y - s)
    call MoveLightningEx(Pz_L[i], true, x + c, y + s, Cop_Z(x + c, y + s) + 90., x - c, y - s, Cop_Z(x - c, y - s) + 90.)
    if ModuloInteger(Pz_K[i], 5) == 0 then
        set t = GetRandomReal(-1., 1.)
        call DestroyEffect(AddSpecialEffect("Abilities\\Weapons\\Bolt\\BoltImpact.mdl", x + t * c, y + t * s))
    endif
    set Pod_Seg = true
    set Pod_SX2 = x - c
    set Pod_SY2 = y - s
    call Pod_Golpe(p, 3, Pz_G[i], Pz_A[i], x + c, y + s, Pz_R[i], Pz_D[i])
    return false
endfunction

function Pod_Piezas takes nothing returns nothing
    local integer i = Pz_N - 1
    local integer t
    local boolean q
    loop
        exitwhen i < 0
        set t = Pz_T[i]
        if t == 1 then
            set q = Pod_TBala(i)
        elseif t == 2 then
            set q = Pod_TArco(i)
        elseif t == 3 then
            set q = Pod_TZona(i)
        elseif t == 4 then
            set q = Pod_TOrbita(i)
        elseif t == 5 then
            set q = Pod_TCopia(i)
        elseif t == 6 then
            set q = Pod_TRetorno(i)
        elseif t == 7 then
            set q = Pod_TLobo(i)
        elseif t == 8 then
            set q = Pod_TCaida(i)
        elseif t == 9 then
            set q = Pod_TPared(i)
        else
            set q = true
        endif
        if q then
            call Pz_Quitar(i)
        endif
        set i = i - 1
    endloop
endfunction

// --- Carga, botones y estado por jugador ---
function Pod_Perder takes integer p returns nothing
    set Pod_Est[p] = 0
    set Pod_Car[p] = 0.
    if Pod_Fx[p] != null then
        call DestroyEffect(Pod_Fx[p])
        set Pod_Fx[p] = null
    endif
    set Pod_Sucio[p] = true
endfunction

function Pod_Lista takes integer p returns nothing
    set Pod_Est[p] = 2
    if Pod_Fx[p] != null then
        call DestroyEffect(Pod_Fx[p])
    endif
    set Pod_Fx[p] = AddSpecialEffectTarget("Abilities\\Spells\\Orc\\LightningShield\\LightningShieldTarget.mdl", Game_Hero[p], "origin")
    call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Items\\AIma\\AImaTarget.mdl", Game_Hero[p], "origin"))
    // Leon: al llenarse la carga se corta el disparo rápido (el movimiento artificial de la ráfaga).
    if Game_Pair[p] != 0 then
        call s__RapidPair_finish(Game_Pair[p], false)
    endif
    set Pod_Sucio[p] = true
endfunction

// Cambia una habilidad del controlador c: quita la vieja y pone la nueva (0 = ninguna).
function Pod_Cambiar takes unit c, integer viejo, integer nuevo returns nothing
    if viejo == nuevo then
        return
    endif
    if viejo != 0 then
        call UnitRemoveAbility(c, viejo)
    endif
    if nuevo != 0 then
        call UnitAddAbility(c, nuevo)
    endif
endfunction

function Pod_Refrescar takes integer p returns nothing
    local unit c = Game_Ctrl[p]
    local integer q = 0
    local integer s
    local integer id
    if GetUnitTypeId(c) == 0 then
        set c = null
        return
    endif
    set id = 'Arp1'
    if Pod_Est[p] == 2 then
        set id = 'Arpc'
    endif
    call Pod_Cambiar(c, Pod_BotA[p], id)
    set Pod_BotA[p] = id
    if Pod_EsTauren(p) then
        loop
            exitwhen q > 3
            set s = Pod_Sec[p] * 4 + q
            set id = 0
            if s < Pod_N[p] then
                set id = 'Psa0' + Pod_Slot[p * 12 + s] * 256 + q
            endif
            call Pod_Cambiar(c, Pod_BotQ[p * 4 + q], id)
            set Pod_BotQ[p * 4 + q] = id
            set q = q + 1
        endloop
        set id = 0
        if Pod_Sel[p] >= 0 then
            set id = 'PFNa' + Pod_Sel[p]
            if Pod_Est[p] == 2 and Pod_Mejora[p] then
                set id = 'PFCa' + Pod_Sel[p]
            endif
        endif
        call Pod_Cambiar(c, Pod_BotF[p], id)
        set Pod_BotF[p] = id
    endif
    set c = null
endfunction

// Game_Cuerpo: controlador nuevo (al empezar, al revivir sin vidas o con -pj). Sin carga.
function Pod_Botones takes integer p returns nothing
    local integer q = 0
    if p < 0 or p > 7 then
        return
    endif
    if Pod_Fx[p] != null then
        call DestroyEffect(Pod_Fx[p])
        set Pod_Fx[p] = null
    endif
    set Pod_Est[p] = 0
    set Pod_Car[p] = 0.
    set Pod_BotA[p] = 'Arp1'
    set Pod_BotF[p] = 0
    loop
        exitwhen q > 3
        set Pod_BotQ[p * 4 + q] = 0
        set q = q + 1
    endloop
    call UnitAddAbility(Game_Ctrl[p], 'PoT0')
    if Pod_EsTauren(p) then
        call UnitAddAbility(Game_Ctrl[p], 'PoG0')
    endif
    set Pod_Sucio[p] = false
    call Pod_Refrescar(p)
endfunction

function Pod_Jugadores takes nothing returns nothing
    local integer p = 0
    loop
        exitwhen p > 7
        if Pod_Est[p] > 0 then
            if not UnitAlive(Game_Hero[p]) or Game_Pair[p] == 0 or s__RapidPair_down[Game_Pair[p]] then
                call Pod_Perder(p)
            elseif Pod_Est[p] == 1 then
                set Pod_Car[p] = Pod_Car[p] + 0.03
                if Pod_Car[p] >= 2.5 then
                    call Pod_Lista(p)
                endif
            endif
        endif
        // +1 de maná por segundo más (0,5 de siempre) para los poderes.
        if Pod_N[p] > 0 and Pod_EsTauren(p) and UnitAlive(Game_Hero[p]) then
            call Man_Dar(p, 0.03, 0)
        endif
        if Pod_Sucio[p] then
            set Pod_Sucio[p] = false
            call Pod_Refrescar(p)
        endif
        set p = p + 1
    endloop
endfunction

function Pod_Tick takes nothing returns nothing
    call ExecuteFunc("Pod_Piezas")
    call ExecuteFunc("Pod_Jugadores")
endfunction

function Pod_Ctrl takes nothing returns integer
    local unit c = GetTriggerUnit()
    local integer p = GetPlayerId(GetOwningPlayer(c))
    if p < 0 or p > 7 or c != Game_Ctrl[p] then
        set c = null
        return -1
    endif
    set c = null
    return p
endfunction

function Pod_Puede takes integer p returns boolean
    local integer this = Game_Pair[p]
    return this != 0 and not s__RapidPair_down[this] and UnitAlive(Game_Hero[p]) and not IsUnitPaused(Game_Hero[p])
endfunction

// T: empieza la carga.
function Pod_Cargar takes nothing returns nothing
    local integer p = Pod_Ctrl()
    if p < 0 or not UnitAlive(Game_Hero[p]) or Pod_Est[p] != 0 then
        return
    endif
    set Pod_Est[p] = 1
    set Pod_Car[p] = 0.
    set Pod_Fx[p] = AddSpecialEffectTarget("Abilities\\Spells\\Orc\\Purge\\PurgeBuffTarget.mdl", Game_Hero[p], "origin")
endfunction

// Disparo cargado: Firebolt Major del color del jugador, atraviesa (radio 70), ×20 del disparo (×30 con la mejora).
function Pod_Disparo takes integer p, real tx, real ty returns nothing
    local unit a = Game_Hero[p]
    local integer this = Game_Pair[p]
    local integer w = Arm_W(p)
    local integer m
    local real ang = Atan2(ty - GetUnitY(a), tx - GetUnitX(a))
    local real mul = 20.
    local real e = 2.2
    if Pod_Mejora[p] then
        set mul = 30.
        set e = 2.8
    endif
    call SetUnitFacing(a, ang * bj_RADTODEG)
    set Arm_Alcance = s__RapidBolt_RANGE
    call Arm_Bala(2, ModuloInteger(w, 7) + 1)
    set Arm_BalaLigera = ""
    set Arm_BalaModelo = "war3mapImported\\FireboltJ" + I2S(p) + ".mdx"
    set Arm_BalaRadio = 70.
    set Arm_BalaVel = 1100.
    set m = s__RapidBolt_shootFamily(a, GetUnitX(a) + 1000. * Cos(ang), GetUnitY(a) + 1000. * Sin(ang), s__RapidPair_color(this), s__RapidPair_family[this])
    set Arm_Alcance = s__RapidBolt_RANGE
    set Arm_BalaModelo = ""
    set Arm_BalaZ = s__RapidBolt_HEIGHT
    set Arm_BalaArco = 0.
    set Arm_BalaVel = 1200.
    set Bala_Dano[m] = Arm_Dano[w] * mul
    set Bala_Tipo[m] = Arm_Tipo[w]
    set Bala_Crit[m] = 0.
    set Bala_Area[m] = 0.
    set Pb_Mot[m] = true
    call SetUnitPathing(s__Missile_dummy[m], true)
    set Bala_Perfora[m] = 99
    set Bala_Grupo[m] = CreateGroup()
    call s__Missile__set_scale(m, e)
    set a = null
endfunction

// A cargada ('Arpc'): un uso.
function Pod_ACargada takes nothing returns nothing
    local integer p = Pod_Ctrl()
    if p < 0 then
        return
    endif
    if Pod_Est[p] != 2 then
        set Pod_Sucio[p] = true
        return
    endif
    if not Pod_Puede(p) then
        return
    endif
    call Pod_Disparo(p, GetSpellTargetX(), GetSpellTargetY())
    call Pod_Perder(p)
endfunction

// F normal.
function Pod_FNormal takes nothing returns nothing
    local integer p = Pod_Ctrl()
    if p < 0 or not Pod_Puede(p) then
        return
    endif
    call Pod_Lanzar(p, GetSpellAbilityId() - 'PFNa', false, GetSpellTargetX(), GetSpellTargetY())
endfunction

// F cargada: gasta la carga.
function Pod_FCargada takes nothing returns nothing
    local integer p = Pod_Ctrl()
    local boolean c
    if p < 0 or not Pod_Puede(p) then
        return
    endif
    set c = Pod_Est[p] == 2
    if c then
        call Pod_Perder(p)
    endif
    call Pod_Lanzar(p, GetSpellAbilityId() - 'PFCa', c, GetSpellTargetX(), GetSpellTargetY())
endfunction

// Q W E R: el poder que lanza F.
function Pod_Elegir takes nothing returns nothing
    local integer p = Pod_Ctrl()
    if p < 0 then
        return
    endif
    set Pod_Sel[p] = (GetSpellAbilityId() - 'Psa0') / 256
    set Pod_Sucio[p] = true
endfunction

// G: siguiente sección con algún poder.
function Pod_Seccion takes nothing returns nothing
    local integer p = Pod_Ctrl()
    local integer s
    if p < 0 then
        return
    endif
    set s = ModuloInteger(Pod_Sec[p] + 1, 3)
    if s * 4 >= Pod_N[p] then
        set s = 0
    endif
    if s != Pod_Sec[p] then
        set Pod_Sec[p] = s
        set Pod_Sucio[p] = true
    endif
endfunction

function Pod_Aprender takes integer p, integer k returns boolean
    if p < 0 or p > 7 or k < 0 or k > 11 or Pod_Tiene[p * 12 + k] or Pod_N[p] >= 12 then
        return false
    endif
    set Pod_Tiene[p * 12 + k] = true
    set Pod_Slot[p * 12 + Pod_N[p]] = k
    set Pod_N[p] = Pod_N[p] + 1
    if Pod_Sel[p] < 0 then
        set Pod_Sel[p] = k
    endif
    set Pod_Sucio[p] = true
    return true
endfunction

// Men_Volver: el mapa e (0-12, sin Zandalari) da su poder; la Misión Secreta cumplida, la mejora de carga.
function Pod_Premio takes integer e returns nothing
    local integer k = e
    local integer p = 0
    if e < 0 or e > 12 or e == 8 then
        return
    endif
    if e > 8 then
        set k = e - 1
    endif
    loop
        exitwhen p > 7
        if Game_On[p] then
            if Pod_Aprender(p, k) and Pod_EsTauren(p) then
                call Chat_Aviso(Player(p), 12., "|cffffcc00Nuevo poder:|r " + Pod_Nom[k * 2] + " (cargado: " + Pod_Nom[k * 2 + 1] + "). Q W E R elige, F lanza, G cambia de sección.")
            endif
            if Mis_LargaRes == 1 and not Pod_Mejora[p] then
                set Pod_Mejora[p] = true
                set Pod_Sucio[p] = true
                call Chat_Aviso(Player(p), 12., "|cffffcc00Mejora de carga:|r el disparo cargado (A) hace ×30 y, con la carga llena, F lanza la versión cargada del poder.")
            endif
        endif
        set p = p + 1
    endloop
endfunction

// -poderes: los 12 poderes y la mejora de carga para quien lo escribe (prueba).
function Pod_Chat takes nothing returns nothing
    local integer p = GetPlayerId(GetTriggerPlayer())
    local integer k = 0
    if p < 0 or p > 7 then
        return
    endif
    loop
        exitwhen k > 11
        call Pod_Aprender(p, k)
        set k = k + 1
    endloop
    set Pod_Mejora[p] = true
    set Pod_Sucio[p] = true
    call Chat_Aviso(Player(p), 10., "-poderes: los 12 poderes y la mejora de carga. T carga, A/F cargadas, Q W E R elige, G sección.")
endfunction

function Pod_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local integer k = 0
    set Pod_Enum = CreateGroup()
    loop
        exitwhen k > 11
        set Pod_Sel[k] = -1
        call RegisterSpellEffectEvent('PFNa' + k, function Pod_FNormal)
        call RegisterSpellEffectEvent('PFCa' + k, function Pod_FCargada)
        call RegisterSpellEffectEvent('Psa0' + k * 256, function Pod_Elegir)
        call RegisterSpellEffectEvent('Psa1' + k * 256, function Pod_Elegir)
        call RegisterSpellEffectEvent('Psa2' + k * 256, function Pod_Elegir)
        call RegisterSpellEffectEvent('Psa3' + k * 256, function Pod_Elegir)
        set k = k + 1
    endloop
    call RegisterSpellEffectEvent('PoT0', function Pod_Cargar)
    call RegisterSpellEffectEvent('PoG0', function Pod_Seccion)
    call RegisterSpellEffectEvent('Arpc', function Pod_ACargada)
    set k = 0
    loop
        exitwhen k > 7
        call TriggerRegisterPlayerChatEvent(t, Player(k), "-poderes", true)
        set k = k + 1
    endloop
    call TriggerAddAction(t, function Pod_Chat)
    set t = null
    set Pod_Nom[0] = "Bola de lodo"
    set Pod_Nom[1] = "Velo de espíritus"
    set Pod_Nom[2] = "Chispa de tótem"
    set Pod_Nom[3] = "Cerca de tótems"
    set Pod_Nom[4] = "Roca saltarina"
    set Pod_Nom[5] = "Peñasco rodante"
    set Pod_Nom[6] = "Disco de piedra"
    set Pod_Nom[7] = "Armadura de piedra"
    set Pod_Nom[8] = "Halcones espirituales"
    set Pod_Nom[9] = "Halcón guardián"
    set Pod_Nom[10] = "Lanza de hielo"
    set Pod_Nom[11] = "Embestida helada"
    set Pod_Nom[12] = "Torbellino de la estepa"
    set Pod_Nom[13] = "Tornado ancestral"
    set Pod_Nom[14] = "Paso de fisura"
    set Pod_Nom[15] = "Salto del terremoto"
    set Pod_Nom[16] = "Hacha espiritual"
    set Pod_Nom[17] = "Raíces enredadoras"
    set Pod_Nom[18] = "Lobo espiritual"
    set Pod_Nom[19] = "Tótem sanador"
    set Pod_Nom[20] = "Raíces que arrastran"
    set Pod_Nom[21] = "Calma ancestral"
    set Pod_Nom[22] = "Grieta"
    set Pod_Nom[23] = "Lluvia de magma"
    set Pod_Reloj = CreateTimer()
    call TimerStart(Pod_Reloj, 0.03, true, function Pod_Tick)
endfunction

