// v34p: poderes de Cairne ('h006'). w = 24 + poder × 2 (+1 cargado). Piezas propias de tipo 10-20 (Pod_TCairne);
// las balas rectas usan el tipo 1 del Tauren y el lancero dispara con Pod_Halcon.

// El enemigo vivo más cercano a (x, y) a r que no esté en g, en Pod_Blanco.
function PodC_Primero takes integer p, real x, real y, real r, group g returns boolean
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
        if GetWidgetLife(u) > 0.405 and not IsUnitInGroup(u, g) and s__GroundCollision_isTarget(u, src, o) and s__GroundCollision_touches(u, x, y, r) then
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

// Unidad de adorno con animación (kodo, caminante espiritual): neutral, sin selección ni ataque.
function PodC_Bicho takes integer i, integer id, real x, real y, real a, integer r, integer g, integer b, integer al returns nothing
    set Pz_U[i] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), id, x, y, a * bj_RADTODEG)
    call UnitAddAbility(Pz_U[i], 'Aloc')
    call UnitRemoveAbility(Pz_U[i], 'Aatk')
    call SetUnitPathing(Pz_U[i], false)
    call SetUnitVertexColor(Pz_U[i], r, g, b, al)
    set Pz_X[i] = x
    set Pz_Y[i] = y
    set Pz_A[i] = a
endfunction

// Vuelo en arco (tipo 13) desde el héroe hasta (Pod_PX, Pod_PY).
function PodC_Arco takes integer p, integer w, string m, real e, real h, real r, real d returns integer
    local integer i = Pz_Nuevo(p, w, 13)
    if i < 0 then
        return -1
    endif
    if m != "" then
        call Pz_Modelo(i, m, Pod_HX, Pod_HY, Pod_PA, 60., e)
    endif
    set Pz_A[i] = Pod_PA
    set Pz_SX[i] = Pod_HX
    set Pz_SY[i] = Pod_HY
    set Pz_TX[i] = Pod_PX
    set Pz_TY[i] = Pod_PY
    set Pz_NT[i] = IMaxBJ(10, R2I(SquareRoot((Pod_PX - Pod_HX) * (Pod_PX - Pod_HX) + (Pod_PY - Pod_HY) * (Pod_PY - Pod_HY)) / 32.))
    set Pz_H[i] = h
    set Pz_R[i] = r
    set Pz_D[i] = d
    return i
endfunction

function PodC_Zona takes integer p, integer w, real x, real y, integer nt, real r, real d returns integer
    local integer i = Pz_Nuevo(p, w, 11)
    if i >= 0 then
        set Pz_X[i] = x
        set Pz_Y[i] = y
        set Pz_NT[i] = nt
        set Pz_R[i] = r
        set Pz_D[i] = d
    endif
    return i
endfunction

function PodC_Aura takes integer p, integer w, integer nt, real d returns integer
    local integer i = Pz_Nuevo(p, w, 16)
    if i >= 0 then
        set Pz_Ob[i] = Game_Hero[p]
        set Pz_NT[i] = nt
        set Pz_D[i] = d
    endif
    return i
endfunction

// --- Lanzamientos de Cairne (poderes 0-5) ---
function PodC_LanzarA takes integer p, integer w returns nothing
    local integer i
    local integer n
    local real b = Pod_PB
    local real c
    local real s
    local unit h = Game_Hero[p]
    if w == 24 then
        // Pisotón de barro: una onda que crece hasta 420 y frena.
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Orc\\WarStomp\\WarStompCaster.mdl", Pod_HX, Pod_HY))
        set i = Pz_Nuevo(p, 24, 10)
        if i >= 0 then
            set Pz_X[i] = Pod_HX
            set Pz_Y[i] = Pod_HY
            set Pz_NT[i] = 15
            set Pz_D[i] = 3. * b
            set Pz_G[i] = CreateGroup()
        endif
    elseif w == 25 then
        // Polvareda: nube de 6 s que daña, frena y aparta.
        call Pod_Punto(0., 700.)
        set i = PodC_Zona(p, 25, Pod_PX, Pod_PY, 200, 400., 0.8 * b)
        if i >= 0 then
            call Pz_Modelo(i, "Abilities\\Spells\\Human\\CloudOfFog\\CloudOfFog.mdl", Pod_PX, Pod_PY, 0., 0., 1.6)
        endif
    elseif w == 26 then
        // Golpe de trueno.
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\ThunderClap\\ThunderClapCaster.mdl", Pod_HX, Pod_HY))
        call Pod_Golpe(p, 26, null, 0., Pod_HX, Pod_HY, 340., 3. * b)
        call Cop_Arrancar()
    elseif w == 27 then
        // Dos muros de truenos: dos rayos paralelos que crecen 900 desde Cairne.
        set n = -1
        loop
            exitwhen n > 1
            set i = Pz_Nuevo(p, 27, 12)
            if i >= 0 then
                set Pz_H[i] = 170. * I2R(n)
                set Pz_A[i] = Pod_PA
                set Pz_SX[i] = Pod_HX
                set Pz_SY[i] = Pod_HY
                set Pz_X[i] = Pod_HX
                set Pz_Y[i] = Pod_HY
                set c = Pz_H[i] * Cos(Pod_PA + bj_PI / 2.)
                set s = Pz_H[i] * Sin(Pod_PA + bj_PI / 2.)
                set Pz_L[i] = AddLightningEx("CLPB", true, Pod_HX + c, Pod_HY + s, Cop_Z(Pod_HX + c, Pod_HY + s) + 70., Pod_HX + c, Pod_HY + s, Cop_Z(Pod_HX + c, Pod_HY + s) + 70.)
                set Pz_V[i] = 32.
                set Pz_NT[i] = 28
                set Pz_D[i] = 8. * b
                set Pz_G[i] = CreateGroup()
            endif
            set n = n + 2
        endloop
    elseif w == 28 then
        // Piedra de guerra: en arco hasta el punto.
        call Pod_Punto(150., 900.)
        call PodC_Arco(p, 28, "Abilities\\Weapons\\catapult\\catapultmissile.mdl", 1.4, 260., 200., 4. * b)
    elseif w == 29 then
        // Tótem gigante: se desliza 1000 llevándose a los enemigos y acaba con un pisotón.
        set i = Pz_Nuevo(p, 29, 14)
        if i >= 0 then
            call Pz_Modelo(i, "units\\orc\\StasisTotem\\StasisTotem.mdl", Pod_HX + 60. * Cos(Pod_PA), Pod_HY + 60. * Sin(Pod_PA), Pod_PA, 0., 2.8)
            set Pz_V[i] = 22.
            set Pz_NT[i] = 45
            set Pz_R[i] = 130.
            set Pz_D[i] = b
            set Pz_H[i] = 5. * b
        endif
    elseif w == 30 then
        // Escudo lanzado: rebota hasta en 5 enemigos.
        set i = Pz_Nuevo(p, 30, 15)
        if i >= 0 then
            call Pz_Modelo(i, "Abilities\\Weapons\\WardenMissile\\WardenMissile.mdl", Pod_HX + 40. * Cos(Pod_PA), Pod_HY + 40. * Sin(Pod_PA), Pod_PA, 70., 1.6)
            set Pz_V[i] = 30.
            set Pz_NT[i] = 30
            set Pz_F[i] = 5
            set Pz_D[i] = 3. * b
            set Pz_G[i] = CreateGroup()
        endif
    elseif w == 31 then
        // Guardia del jefe: 8 s con +15 de armadura; cada 0,45 s aparta y aturde a quien se acerca.
        set i = PodC_Aura(p, 31, 267, 1.5 * b)
        if i >= 0 then
            call BM_Add(h, 0, 15)
            set Pz_H[i] = 15.
            set Pz_E[i] = AddSpecialEffectTarget("Abilities\\Spells\\Orc\\CommandAura\\CommandAura.mdl", h, "origin")
        endif
    elseif w == 32 then
        // Jabalinas: tres en abanico que atraviesan.
        set n = -1
        loop
            exitwhen n > 1
            set i = Pod_Bala(p, 32, "Abilities\\Weapons\\Arrow\\ArrowMissile.mdl", 2.2, 70., 36., 25, 55., 2.5 * b)
            if i >= 0 then
                set Pz_A[i] = Pod_PA + 0.18 * I2R(n)
                call SetUnitFacing(Pz_U[i], Pz_A[i] * bj_RADTODEG)
                set Pz_G[i] = CreateGroup()
            endif
            set n = n + 1
        endloop
    elseif w == 33 then
        // Lancero espíritu: 10 s detrás de Cairne lanzando jabalinas guiadas.
        set i = Pz_Nuevo(p, 33, 17)
        if i >= 0 then
            call PodC_Bicho(i, 'ospw', Pod_HX - 100. * Cos(Pod_PA), Pod_HY - 100. * Sin(Pod_PA), Pod_PA, 170, 220, 255, 180)
            set Pz_NT[i] = 333
            set Pz_D[i] = 2.5 * b
            call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Orc\\FeralSpirit\\feralspirittarget.mdl", Pz_X[i], Pz_Y[i]))
        endif
    elseif w == 34 then
        // Pisotón helado.
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Undead\\FrostNova\\FrostNovaTarget.mdl", Pod_HX, Pod_HY))
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Orc\\WarStomp\\WarStompCaster.mdl", Pod_HX, Pod_HY))
        call Pod_Golpe(p, 34, null, 0., Pod_HX, Pod_HY, 300., 3. * b)
        call Cop_Arrancar()
    elseif w == 35 then
        // Kodo de hielo: embiste 1000 dejando hielo que frena.
        set i = Pz_Nuevo(p, 35, 18)
        if i >= 0 then
            call PodC_Bicho(i, 'okod', Pod_HX, Pod_HY, Pod_PA, 150, 220, 255, 210)
            call SetUnitTimeScale(Pz_U[i], 2.)
            call SetUnitAnimation(Pz_U[i], "walk")
            set Pz_E[i] = AddSpecialEffectTarget("Abilities\\Spells\\Undead\\FrostArmor\\FrostArmorTarget.mdl", Pz_U[i], "chest")
            set Pz_V[i] = 28.
            set Pz_NT[i] = 36
            set Pz_R[i] = 130.
            set Pz_D[i] = 7. * b
            set Pz_G[i] = CreateGroup()
        endif
    endif
    set h = null
endfunction

// --- Lanzamientos de Cairne (poderes 6-11) ---
function PodC_LanzarB takes integer p, integer w returns nothing
    local integer i
    local integer n
    local real b = Pod_PB
    local real a
    if w == 36 then
        // Nube de estampida: cinco bestias en carriles que atraviesan y empujan.
        set n = -2
        loop
            exitwhen n > 2
            set i = Pod_Bala(p, 36, "Abilities\\Spells\\Other\\Stampede\\StampedeMissile.mdl", 1., 0., 30., 26, 60., 1.2 * b)
            if i >= 0 then
                set a = Pod_PA + bj_PI / 2.
                set Pz_X[i] = Pz_X[i] + 70. * I2R(n) * Cos(a)
                set Pz_Y[i] = Pz_Y[i] + 70. * I2R(n) * Sin(a)
                call SetUnitX(Pz_U[i], Pz_X[i])
                call SetUnitY(Pz_U[i], Pz_Y[i])
                set Pz_G[i] = CreateGroup()
            endif
            set n = n + 1
        endloop
    elseif w == 37 then
        // Remolino de kodos: seis kodos giran 5 s a 260 del punto y atraen a los enemigos al anillo.
        call Pod_Punto(0., 800.)
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Other\\HowlOfTerror\\HowlCaster.mdl", Pod_PX, Pod_PY))
        set n = 0
        loop
            exitwhen n > 5
            set i = Pz_Nuevo(p, 37, 19)
            if i >= 0 then
                set a = 1.0472 * I2R(n)
                call PodC_Bicho(i, 'okod', Pod_PX + 260. * Cos(a), Pod_PY + 260. * Sin(a), a + bj_PI / 2., 160, 210, 255, 170)
                call SetUnitTimeScale(Pz_U[i], 2.)
                call SetUnitAnimation(Pz_U[i], "walk")
                set Pz_SX[i] = Pod_PX
                set Pz_SY[i] = Pod_PY
                set Pz_H[i] = a
                set Pz_R[i] = 260.
                set Pz_V[i] = 0.07
                set Pz_NT[i] = 167
                set Pz_D[i] = b
                if n == 0 then
                    set Pz_F[i] = 1
                endif
            endif
            set n = n + 1
        endloop
    elseif w == 38 then
        // Carga ancestral: dash que aparta y aturde a los del camino.
        call Pod_Punto(60., 450.)
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Orc\\Bloodlust\\BloodlustTarget.mdl", Game_Hero[p], "chest"))
        set n = 1
        loop
            exitwhen n > 4
            call DestroyEffect(AddSpecialEffect("Objects\\Spawnmodels\\Undead\\ImpaleTargetDust\\ImpaleTargetDust.mdl", Pod_HX + (Pod_PX - Pod_HX) * 0.25 * I2R(n), Pod_HY + (Pod_PY - Pod_HY) * 0.25 * I2R(n)))
            set n = n + 1
        endloop
        set Pod_Seg = true
        set Pod_SX2 = Pod_PX
        set Pod_SY2 = Pod_PY
        call Pod_Golpe(p, 38, null, Pod_PA, Pod_HX, Pod_HY, 110., 3. * b)
        call s__RapidPair_dash(Game_Pair[p], Pod_PX, Pod_PY)
        call Cop_Arrancar()
    elseif w == 39 then
        // Salto con pisotón: una copia de Cairne salta al punto, aturde, levanta y hace temblar.
        call Pod_Punto(250., 900.)
        set i = PodC_Arco(p, 39, "", 1., 280., 400., 10. * b)
        if i >= 0 then
            set Pz_NT[i] = 22
            set Pz_Z[i] = 0.
            set Pz_U[i] = CreateUnit(Player(p), 'hCp1', Pod_HX, Pod_HY, Pod_PA * bj_RADTODEG)
            call Esc_Pon(Pz_U[i], 1.6, 1.6, 1.6)
            call SetUnitVertexColor(Pz_U[i], 255, 220, 160, 190)
            call SetUnitPathing(Pz_U[i], false)
            if UnitAddAbility(Pz_U[i], 'Amrf') then
                call UnitRemoveAbility(Pz_U[i], 'Amrf')
            endif
            call SetUnitAnimation(Pz_U[i], "attack slam")
        endif
    elseif w == 40 then
        // Hacha arrojadiza: tres en abanico, cada una al primero que toca.
        set n = -1
        loop
            exitwhen n > 1
            set i = Pod_Bala(p, 40, "Abilities\\Weapons\\Axe\\AxeMissile.mdl", 1.4, 60., 34., 22, 50., 2.5 * b)
            if i >= 0 then
                set Pz_A[i] = Pod_PA + 0.25 * I2R(n)
                call SetUnitFacing(Pz_U[i], Pz_A[i] * bj_RADTODEG)
            endif
            set n = n + 1
        endloop
    elseif w == 41 then
        // Redes: una red en arco; al caer atrapa 3 s a 300 y la zona sigue atrapando 4 s.
        call Pod_Punto(150., 800.)
        call PodC_Arco(p, 41, "Abilities\\Spells\\Orc\\Ensnare\\ensnareMissile.mdl", 1.8, 200., 300., 2. * b)
    elseif w == 42 then
        // Kodo de guerra: 6 s, va al enemigo más cercano y pisotea.
        set i = Pz_Nuevo(p, 42, 20)
        if i >= 0 then
            set a = Pod_PA + bj_PI / 2.
            call PodC_Bicho(i, 'okod', Pod_HX + 90. * Cos(a), Pod_HY + 90. * Sin(a), Pod_PA, 255, 235, 200, 230)
            set Pz_NT[i] = 200
            set Pz_D[i] = 2. * b
            call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Orc\\FeralSpirit\\feralspirittarget.mdl", Pz_X[i], Pz_Y[i]))
        endif
    elseif w == 43 then
        // Tambores que curan: 8 s, cada 0,9 s curan 4 % a los héroes a 500 y frenan a los enemigos a 350.
        call PodC_Aura(p, 43, 267, b)
    elseif w == 44 then
        // Grito que atrae.
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\NightElf\\BattleRoar\\RoarCaster.mdl", Pod_HX, Pod_HY))
        call Pod_Golpe(p, 44, null, 0., Pod_HX, Pod_HY, 500., 2. * b)
        call PodC_Zona(p, 44, Pod_HX, Pod_HY, 20, 500., 0.)
        call Cop_Arrancar()
    elseif w == 45 then
        // Desafío lento: 7 s, los enemigos a 450 van hacia Cairne a la mitad de velocidad y reciben daño.
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Other\\HowlOfTerror\\HowlCaster.mdl", Pod_HX, Pod_HY))
        call PodC_Aura(p, 45, 233, 0.6 * b)
    elseif w == 46 then
        // Onda de choque en línea.
        set i = Pod_Bala(p, 46, "Abilities\\Spells\\Orc\\Shockwave\\ShockwaveMissile.mdl", 1., 0., 40., 22, 90., 3.5 * b)
        if i >= 0 then
            set Pz_G[i] = CreateGroup()
        endif
    elseif w == 47 then
        // Tormenta de rayos: 5 s, un rayo cada 0,18 s sobre un enemigo a 450 del punto.
        call Pod_Punto(0., 900.)
        set i = PodC_Zona(p, 47, Pod_PX, Pod_PY, 167, 450., 2. * b)
        if i >= 0 then
            call Pz_Modelo(i, "Abilities\\Spells\\Human\\CloudOfFog\\CloudOfFog.mdl", Pod_PX, Pod_PY, 0., 0., 2.)
        endif
    endif
endfunction

function Pod_LanzarCairne takes integer p, integer w returns nothing
    if w <= 35 then
        call PodC_LanzarA(p, w)
    else
        call PodC_LanzarB(p, w)
    endif
endfunction

// --- Tics de las piezas de Cairne (true: se quita) ---
// Tipo 10: onda que crece (pisotón de barro).
function PodC_TOnda takes integer i returns boolean
    set Pz_K[i] = Pz_K[i] + 1
    set Pz_R[i] = 28. * I2R(Pz_K[i])
    if ModuloInteger(Pz_K[i], 2) == 0 then
        call Cop_Anillo(Pz_X[i], Pz_Y[i], Pz_R[i], 8)
    endif
    if Pod_Golpe(Pz_P[i], 24, Pz_G[i], 0., Pz_X[i], Pz_Y[i], Pz_R[i], Pz_D[i]) > 0 then
        call Cop_Arrancar()
    endif
    return Pz_K[i] >= Pz_NT[i]
endfunction

// Tipo 11: zona fija (polvareda, hielo del kodo, redes, grito, tormenta).
function PodC_TZona takes integer i returns boolean
    local integer p = Pz_P[i]
    local integer w = Pz_W[i]
    local integer k
    local real a
    local real r
    local real x
    local real y
    set Pz_K[i] = Pz_K[i] + 1
    set k = Pz_K[i]
    if w == 25 then
        if ModuloInteger(k, 10) == 0 then
            call Pod_Golpe(p, 25, null, 0., Pz_X[i], Pz_Y[i], Pz_R[i], Pz_D[i])
            call Cop_FrenarArea(p, Pz_X[i], Pz_Y[i], Pz_R[i], 0.5)
            call Cop_Arrancar()
            set a = GetRandomReal(0., 2. * bj_PI)
            set r = Pz_R[i] * GetRandomReal(0.2, 0.9)
            call DestroyEffect(AddSpecialEffect("Objects\\Spawnmodels\\Undead\\ImpaleTargetDust\\ImpaleTargetDust.mdl", Pz_X[i] + r * Cos(a), Pz_Y[i] + r * Sin(a)))
        endif
    elseif w == 35 then
        if ModuloInteger(k, 10) == 0 then
            call Cop_FrenarArea(p, Pz_X[i], Pz_Y[i], Pz_R[i], 0.6)
            call Cop_Arrancar()
        endif
    elseif w == 41 then
        if ModuloInteger(k, 33) == 0 then
            set Pod_tAtu = 1.1
            call Pod_Golpe(p, 41, null, 0., Pz_X[i], Pz_Y[i], Pz_R[i], Pz_D[i])
        endif
    elseif w == 44 then
        call Cop_Atraer(p, Pz_X[i], Pz_Y[i], Pz_R[i], 12., 120.)
    elseif w == 47 then
        if ModuloInteger(k, 6) == 0 then
            set a = GetRandomReal(0., 2. * bj_PI)
            set r = Pz_R[i] * SquareRoot(GetRandomReal(0., 1.))
            set x = Pz_X[i] + r * Cos(a)
            set y = Pz_Y[i] + r * Sin(a)
            if Pod_Primero(p, x, y, 250.) and IsUnitInRangeXY(Pod_Blanco, Pz_X[i], Pz_Y[i], Pz_R[i] + 60.) then
                set x = GetUnitX(Pod_Blanco)
                set y = GetUnitY(Pod_Blanco)
            endif
            call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Other\\Monsoon\\MonsoonBoltTarget.mdl", x, y))
            call Pod_Golpe(p, 47, null, 0., x, y, 120., Pz_D[i])
        endif
    endif
    return k >= Pz_NT[i]
endfunction

// Tipo 12: muro de trueno que crece desde la base (desplazado Pz_H a un lado).
function PodC_TMuro takes integer i returns boolean
    local real c = Pz_H[i] * Cos(Pz_A[i] + bj_PI / 2.)
    local real s = Pz_H[i] * Sin(Pz_A[i] + bj_PI / 2.)
    local real bx = Pz_SX[i] + c
    local real by = Pz_SY[i] + s
    local real nx
    local real ny
    set Pz_K[i] = Pz_K[i] + 1
    if Pz_K[i] > Pz_NT[i] + 10 then
        return true
    endif
    if Pz_K[i] <= Pz_NT[i] then
        set nx = Pz_X[i] + Pz_V[i] * Cos(Pz_A[i])
        set ny = Pz_Y[i] + Pz_V[i] * Sin(Pz_A[i])
        if Cop_Dentro(nx + c, ny + s) then
            set Pz_X[i] = nx
            set Pz_Y[i] = ny
        else
            set Pz_NT[i] = Pz_K[i]
        endif
    endif
    set nx = Pz_X[i] + c
    set ny = Pz_Y[i] + s
    call MoveLightningEx(Pz_L[i], true, bx, by, Cop_Z(bx, by) + 70., nx, ny, Cop_Z(nx, ny) + 70.)
    if ModuloInteger(Pz_K[i], 3) == 0 then
        call DestroyEffect(AddSpecialEffect("Abilities\\Weapons\\Bolt\\BoltImpact.mdl", nx, ny))
    endif
    set Pod_Seg = true
    set Pod_SX2 = nx
    set Pod_SY2 = ny
    call Pod_Golpe(Pz_P[i], 27, Pz_G[i], Pz_A[i], bx, by, 70., Pz_D[i])
    return false
endfunction

// Tipo 13: arco hasta el punto (piedra, copia que salta, red); al caer, su golpe.
function PodC_TArco takes integer i returns boolean
    local integer p = Pz_P[i]
    local integer w = Pz_W[i]
    local integer j
    local real t
    local real x
    local real y
    set Pz_K[i] = Pz_K[i] + 1
    set t = RMinBJ(1., I2R(Pz_K[i]) / I2R(Pz_NT[i]))
    set x = Pz_SX[i] + (Pz_TX[i] - Pz_SX[i]) * t
    set y = Pz_SY[i] + (Pz_TY[i] - Pz_SY[i]) * t
    set Pz_X[i] = x
    set Pz_Y[i] = y
    call SetUnitX(Pz_U[i], x)
    call SetUnitY(Pz_U[i], y)
    call SetUnitFlyHeight(Pz_U[i], Pz_Z[i] + 4. * Pz_H[i] * t * (1. - t), 0.)
    if t < 1. then
        return false
    endif
    if w == 28 then
        call DestroyEffect(AddSpecialEffect("Abilities\\Weapons\\catapult\\catapultmissile.mdl", x, y))
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Orc\\WarStomp\\WarStompCaster.mdl", x, y))
        call Pod_Golpe(p, 28, null, Pz_A[i], x, y, Pz_R[i], Pz_D[i])
    elseif w == 39 then
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Orc\\WarStomp\\WarStompCaster.mdl", x, y))
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\ThunderClap\\ThunderClapCaster.mdl", x, y))
        call Cop_Anillo(x, y, 250., 10)
        call Cop_Anillo(x, y, 400., 14)
        call Pod_Golpe(p, 39, null, Pz_A[i], x, y, Pz_R[i], Pz_D[i])
        call Cop_Temblor(x, y, 1500., 7., 0.6)
    else
        set Pod_tAtu = 3.
        call Pod_Golpe(p, 41, null, Pz_A[i], x, y, Pz_R[i], Pz_D[i])
        set j = PodC_Zona(p, 41, x, y, 133, Pz_R[i], Pz_D[i] * 0.25)
    endif
    call Cop_Arrancar()
    return true
endfunction

// Tipo 14: tótem gigante que se desliza llevándose a los enemigos.
function PodC_TTotem takes integer i returns boolean
    local integer p = Pz_P[i]
    local real x = Pz_X[i] + Pz_V[i] * Cos(Pz_A[i])
    local real y = Pz_Y[i] + Pz_V[i] * Sin(Pz_A[i])
    set Pz_K[i] = Pz_K[i] + 1
    if Pz_K[i] > Pz_NT[i] or not Cop_Dentro(x, y) or IsTerrainPathable(x, y, PATHING_TYPE_WALKABILITY) then
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Orc\\WarStomp\\WarStompCaster.mdl", Pz_X[i], Pz_Y[i]))
        call Cop_Anillo(Pz_X[i], Pz_Y[i], 300., 10)
        call Pod_Golpe(p, 29, null, Pz_A[i], Pz_X[i], Pz_Y[i], 300., Pz_H[i])
        call Cop_Arrancar()
        return true
    endif
    set Pz_X[i] = x
    set Pz_Y[i] = y
    call SetUnitX(Pz_U[i], x)
    call SetUnitY(Pz_U[i], y)
    if ModuloInteger(Pz_K[i], 3) == 0 then
        call DestroyEffect(AddSpecialEffect("Objects\\Spawnmodels\\Undead\\ImpaleTargetDust\\ImpaleTargetDust.mdl", x, y))
        call Pod_Golpe(p, 29, null, Pz_A[i], x, y, Pz_R[i], Pz_D[i])
    endif
    return false
endfunction

// Tipo 15: escudo que rebota de enemigo en enemigo.
function PodC_TEscudo takes integer i returns boolean
    local integer p = Pz_P[i]
    local real x
    local real y
    local real d
    set Pz_K[i] = Pz_K[i] + 1
    if Pz_Ob[i] != null and (GetWidgetLife(Pz_Ob[i]) <= 0.405 or GetUnitTypeId(Pz_Ob[i]) == 0) then
        set Pz_Ob[i] = null
    endif
    if Pz_Ob[i] == null and PodC_Primero(p, Pz_X[i], Pz_Y[i], 450., Pz_G[i]) then
        set Pz_Ob[i] = Pod_Blanco
    endif
    if Pz_Ob[i] != null then
        set Pz_A[i] = Atan2(GetUnitY(Pz_Ob[i]) - Pz_Y[i], GetUnitX(Pz_Ob[i]) - Pz_X[i])
    endif
    set x = Pz_X[i] + Pz_V[i] * Cos(Pz_A[i])
    set y = Pz_Y[i] + Pz_V[i] * Sin(Pz_A[i])
    if Pz_K[i] > Pz_NT[i] or not Cop_Dentro(x, y) then
        return true
    endif
    set Pz_X[i] = x
    set Pz_Y[i] = y
    call SetUnitX(Pz_U[i], x)
    call SetUnitY(Pz_U[i], y)
    if Pz_Ob[i] != null then
        set d = (GetUnitX(Pz_Ob[i]) - x) * (GetUnitX(Pz_Ob[i]) - x) + (GetUnitY(Pz_Ob[i]) - y) * (GetUnitY(Pz_Ob[i]) - y)
        if d < 4900. then
            call Pod_Golpe(p, 30, Pz_G[i], Pz_A[i], GetUnitX(Pz_Ob[i]), GetUnitY(Pz_Ob[i]), 50., Pz_D[i])
            call GroupAddUnit(Pz_G[i], Pz_Ob[i])
            set Pz_Ob[i] = null
            set Pz_F[i] = Pz_F[i] - 1
            if Pz_F[i] <= 0 then
                return true
            endif
            set Pz_NT[i] = Pz_K[i] + 20
        endif
    endif
    return false
endfunction

// Tipo 16: aura que sigue a Cairne (Guardia del jefe, tambores, desafío).
function PodC_TAura takes integer i returns boolean
    local integer p = Pz_P[i]
    local integer w = Pz_W[i]
    local unit h = Pz_Ob[i]
    local integer k
    local integer j
    local real hx
    local real hy
    set Pz_K[i] = Pz_K[i] + 1
    set k = Pz_K[i]
    if k >= Pz_NT[i] or not UnitAlive(h) then
        set h = null
        return true
    endif
    set hx = GetUnitX(h)
    set hy = GetUnitY(h)
    if w == 31 then
        if ModuloInteger(k, 15) == 0 and Pod_Golpe(p, 31, null, 0., hx, hy, 230., Pz_D[i]) > 0 then
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Human\\Defend\\DefendCaster.mdl", h, "chest"))
        endif
    elseif w == 43 then
        if ModuloInteger(k, 30) == 1 then
            call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Orc\\WarDrums\\DrumsCasterHeal.mdl", hx, hy))
            set j = 0
            loop
                exitwhen j > 7
                if UnitAlive(Game_Hero[j]) and IsUnitInRangeXY(Game_Hero[j], hx, hy, 500.) then
                    call SetWidgetLife(Game_Hero[j], GetWidgetLife(Game_Hero[j]) + 0.04 * GetUnitState(Game_Hero[j], UNIT_STATE_MAX_LIFE))
                    call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Orc\\HealingWave\\HealingWaveTarget.mdl", Game_Hero[j], "origin"))
                endif
                set j = j + 1
            endloop
            call Pod_Golpe(p, 43, null, 0., hx, hy, 350., Pz_D[i])
        endif
    elseif w == 45 then
        call Cop_Atraer(p, hx, hy, 600., 3., 180.)
        if ModuloInteger(k, 10) == 0 then
            call Cop_FrenarArea(p, hx, hy, 450., 0.5)
            call Pod_Golpe(p, 45, null, 0., hx, hy, 450., Pz_D[i])
            call Cop_Arrancar()
        endif
        if ModuloInteger(k, 60) == 0 then
            call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\NightElf\\BattleRoar\\RoarCaster.mdl", hx, hy))
        endif
    endif
    set h = null
    return false
endfunction

// Tipo 17: lancero espíritu detrás de Cairne.
function PodC_TLancero takes integer i returns boolean
    local integer p = Pz_P[i]
    local unit h = Game_Hero[p]
    local real fa
    local real tx
    local real ty
    local real dx
    local real dy
    local real d
    set Pz_K[i] = Pz_K[i] + 1
    if Pz_K[i] >= Pz_NT[i] or not UnitAlive(h) then
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Orc\\FeralSpirit\\feralspiritdone.mdl", Pz_X[i], Pz_Y[i]))
        set h = null
        return true
    endif
    if Pz_F[i] > 0 then
        set Pz_F[i] = Pz_F[i] - 1
    endif
    set fa = GetUnitFacing(h) * bj_DEGTORAD
    set tx = GetUnitX(h) - 110. * Cos(fa) + 60. * Cos(fa + bj_PI / 2.)
    set ty = GetUnitY(h) - 110. * Sin(fa) + 60. * Sin(fa + bj_PI / 2.)
    set dx = tx - Pz_X[i]
    set dy = ty - Pz_Y[i]
    set d = SquareRoot(dx * dx + dy * dy)
    if d > 20. then
        set Pz_X[i] = Pz_X[i] + dx / d * RMinBJ(18., d)
        set Pz_Y[i] = Pz_Y[i] + dy / d * RMinBJ(18., d)
        call SetUnitX(Pz_U[i], Pz_X[i])
        call SetUnitY(Pz_U[i], Pz_Y[i])
        if Pz_F[i] <= 0 then
            call SetUnitFacing(Pz_U[i], Atan2(dy, dx) * bj_RADTODEG)
            if Pz_H[i] != 1. then
                call SetUnitAnimation(Pz_U[i], "walk")
                set Pz_H[i] = 1.
            endif
        endif
    elseif Pz_H[i] != 0. and Pz_F[i] <= 0 then
        call SetUnitAnimation(Pz_U[i], "stand")
        set Pz_H[i] = 0.
    endif
    if ModuloInteger(Pz_K[i], 16) == 0 and Pod_Primero(p, GetUnitX(h), GetUnitY(h), 800.) then
        call SetUnitFacing(Pz_U[i], Atan2(GetUnitY(Pod_Blanco) - Pz_Y[i], GetUnitX(Pod_Blanco) - Pz_X[i]) * bj_RADTODEG)
        call SetUnitAnimation(Pz_U[i], "attack")
        set Pz_H[i] = 2.
        set Pz_F[i] = 10
        call Pod_Halcon(p, "Abilities\\Weapons\\Arrow\\ArrowMissile.mdl", Pz_X[i], Pz_Y[i], Pod_Blanco, 2., Pz_D[i])
    endif
    set h = null
    return false
endfunction

// Tipo 18: kodo de hielo que embiste y deja hielo.
function PodC_TKodo takes integer i returns boolean
    local integer p = Pz_P[i]
    local real x = Pz_X[i] + Pz_V[i] * Cos(Pz_A[i])
    local real y = Pz_Y[i] + Pz_V[i] * Sin(Pz_A[i])
    set Pz_K[i] = Pz_K[i] + 1
    if Pz_K[i] > Pz_NT[i] or not Cop_Dentro(x, y) or IsTerrainPathable(x, y, PATHING_TYPE_WALKABILITY) then
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Undead\\FrostNova\\FrostNovaTarget.mdl", Pz_X[i], Pz_Y[i]))
        call Pod_Golpe(p, 34, null, Pz_A[i], Pz_X[i], Pz_Y[i], 300., Pz_D[i] * 0.4)
        call Cop_Arrancar()
        return true
    endif
    set Pz_X[i] = x
    set Pz_Y[i] = y
    call SetUnitX(Pz_U[i], x)
    call SetUnitY(Pz_U[i], y)
    if ModuloInteger(Pz_K[i], 5) == 0 then
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Undead\\FreezingBreath\\FreezingBreathTargetArt.mdl", x, y))
        call PodC_Zona(p, 35, x, y, 50, 110., 0.)
    endif
    call Pod_Golpe(p, 35, Pz_G[i], Pz_A[i], x, y, Pz_R[i], Pz_D[i])
    return false
endfunction

// Tipo 19: kodo del remolino girando alrededor del punto.
function PodC_TRemolino takes integer i returns boolean
    local integer p = Pz_P[i]
    set Pz_K[i] = Pz_K[i] + 1
    if Pz_K[i] >= Pz_NT[i] then
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Orc\\FeralSpirit\\feralspiritdone.mdl", Pz_X[i], Pz_Y[i]))
        return true
    endif
    set Pz_H[i] = Pz_H[i] + Pz_V[i]
    set Pz_X[i] = Pz_SX[i] + Pz_R[i] * Cos(Pz_H[i])
    set Pz_Y[i] = Pz_SY[i] + Pz_R[i] * Sin(Pz_H[i])
    call SetUnitX(Pz_U[i], Pz_X[i])
    call SetUnitY(Pz_U[i], Pz_Y[i])
    call SetUnitFacing(Pz_U[i], (Pz_H[i] + bj_PI / 2.) * bj_RADTODEG)
    if Pz_F[i] == 1 then
        call Cop_Atraer(p, Pz_SX[i], Pz_SY[i], 500., 5., 240.)
    endif
    if Pz_NT[i] - Pz_K[i] < 20 then
        call SetUnitVertexColor(Pz_U[i], 160, 210, 255, 8 * (Pz_NT[i] - Pz_K[i]))
    endif
    if ModuloInteger(Pz_K[i], 6) == 0 and Pod_Golpe(p, 37, null, Pz_H[i] + bj_PI / 2., Pz_X[i], Pz_Y[i], 110., Pz_D[i]) > 0 then
        call DestroyEffect(AddSpecialEffect("Objects\\Spawnmodels\\Undead\\ImpaleTargetDust\\ImpaleTargetDust.mdl", Pz_X[i], Pz_Y[i]))
    endif
    return false
endfunction

// Tipo 20: kodo de guerra que va al enemigo más cercano a Cairne y pisotea.
function PodC_TKodoGuerra takes integer i returns boolean
    local integer p = Pz_P[i]
    local unit h = Game_Hero[p]
    local real tx
    local real ty
    local real dx
    local real dy
    local real d
    set Pz_K[i] = Pz_K[i] + 1
    if Pz_K[i] >= Pz_NT[i] or not UnitAlive(h) then
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Orc\\FeralSpirit\\feralspiritdone.mdl", Pz_X[i], Pz_Y[i]))
        set h = null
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
    if d > 1. and Pz_F[i] <= 15 then
        call SetUnitFacing(Pz_U[i], Atan2(dy, dx) * bj_RADTODEG)
    endif
    if Pz_Ob[i] != null and d < 110. then
        if Pz_F[i] <= 0 then
            call SetUnitAnimation(Pz_U[i], "attack")
            call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Orc\\WarStomp\\WarStompCaster.mdl", Pz_X[i], Pz_Y[i]))
            call Pod_Golpe(p, 42, null, 0., Pz_X[i], Pz_Y[i], 200., Pz_D[i])
            set Pz_H[i] = 2.
            set Pz_F[i] = 30
        endif
    elseif (Pz_Ob[i] != null or d > 170.) and Pz_F[i] <= 15 then
        set Pz_X[i] = Pz_X[i] + dx / d * RMinBJ(16., d)
        set Pz_Y[i] = Pz_Y[i] + dy / d * RMinBJ(16., d)
        call SetUnitX(Pz_U[i], Pz_X[i])
        call SetUnitY(Pz_U[i], Pz_Y[i])
        if Pz_H[i] != 1. then
            call SetUnitAnimation(Pz_U[i], "walk")
            set Pz_H[i] = 1.
        endif
    elseif Pz_H[i] != 0. and Pz_F[i] <= 15 then
        call SetUnitAnimation(Pz_U[i], "stand")
        set Pz_H[i] = 0.
    endif
    set h = null
    return false
endfunction

function Pod_TCairne takes integer i returns boolean
    local integer t = Pz_T[i]
    if t == 10 then
        return PodC_TOnda(i)
    elseif t == 11 then
        return PodC_TZona(i)
    elseif t == 12 then
        return PodC_TMuro(i)
    elseif t == 13 then
        return PodC_TArco(i)
    elseif t == 14 then
        return PodC_TTotem(i)
    elseif t == 15 then
        return PodC_TEscudo(i)
    elseif t == 16 then
        return PodC_TAura(i)
    elseif t == 17 then
        return PodC_TLancero(i)
    elseif t == 18 then
        return PodC_TKodo(i)
    elseif t == 19 then
        return PodC_TRemolino(i)
    elseif t == 20 then
        return PodC_TKodoGuerra(i)
    endif
    return true
endfunction

