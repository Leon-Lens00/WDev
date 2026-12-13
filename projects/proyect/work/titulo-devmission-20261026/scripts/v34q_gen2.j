// v34q: lanzamientos y piezas del motor genérico (ver v34q_gen.j).

// Adorno con escala (tipo 30): un modelo en (x, y) a altura z que se quita a los nt tics.
function PodG_Fx takes string m, real x, real y, real e, real z, integer nt returns nothing
    local integer i
    if m == "" then
        return
    endif
    if e == 1. and z <= 0. then
        call DestroyEffect(AddSpecialEffect(m, x, y))
        return
    endif
    set i = Pz_Nuevo(0, 0, 30)
    if i >= 0 then
        call Pz_Modelo(i, m, x, y, 0., z, e)
        set Pz_NT[i] = nt
    endif
endfunction

// Golpe de la fila w en (x, y) a r; arranca las listas de las copias.
function PodG_Golpe takes integer p, integer w, group g, real a, real x, real y, real r, real d returns integer
    local integer n = Pod_Golpe(p, w, g, a, x, y, r, d)
    call Cop_Arrancar()
    return n
endfunction

// Bala de la fila w desde (x, y) con dirección a; u: blanco guiado (o null).
function PodG_Bala takes integer p, integer w, real x, real y, real a, unit u returns integer
    local integer i = Pz_Nuevo(p, w, 21)
    if i < 0 then
        return -1
    endif
    call Pz_Modelo(i, Pg_M[w], x, y, a, Pg_Z[w], Pg_E[w])
    set Pz_V[i] = Pg_V[w]
    set Pz_NT[i] = Pg_NT[w]
    set Pz_R[i] = Pg_R[w]
    set Pz_D[i] = Pg_D[w] * Pod_PB
    set Pz_Ob[i] = u
    if PodG_Tiene(w, 1) then
        set Pz_G[i] = CreateGroup()
    endif
    return i
endfunction

function PodG_Balas takes integer p, integer w, real x, real y, real a returns nothing
    local integer n = 0
    local real c
    local real b
    local unit u = null
    if PodG_Tiene(w, 2) and Pod_Primero(p, Pod_PX, Pod_PY, 600.) then
        set u = Pod_Blanco
    endif
    loop
        exitwhen n >= Pg_N[w]
        set c = I2R(n) - I2R(Pg_N[w] - 1) / 2.
        if PodG_Tiene(w, 16384) then
            call PodG_Bala(p, w, x, y, a + 2. * bj_PI * I2R(n) / I2R(Pg_N[w]), u)
        elseif PodG_Tiene(w, 8) then
            set b = a + bj_PI / 2.
            call PodG_Bala(p, w, x + c * Pg_Ex[w] * Cos(b), y + c * Pg_Ex[w] * Sin(b), a, u)
        else
            call PodG_Bala(p, w, x + 40. * Cos(a), y + 40. * Sin(a), a + c * Pg_Ex[w], u)
        endif
        set n = n + 1
    endloop
    set u = null
endfunction

// Zona de la fila w en (x, y).
function PodG_Zona takes integer p, integer w, real x, real y returns integer
    local integer i = Pz_Nuevo(p, w, 23)
    local unit h = Game_Hero[p]
    if i < 0 then
        set h = null
        return -1
    endif
    set Pz_X[i] = x
    set Pz_Y[i] = y
    set Pz_NT[i] = Pg_NT[w]
    set Pz_R[i] = Pg_R[w]
    set Pz_D[i] = Pg_D[w] * Pod_PB
    if PodG_Tiene(w, 32) then
        set Pz_Ob[i] = h
        if Pg_M[w] != "" then
            set Pz_E[i] = AddSpecialEffectTarget(Pg_M[w], h, "origin")
        endif
        if Pg_Arm[w] > 0. then
            call BM_Add(h, 0, R2I(Pg_Arm[w]))
            set Pz_TY[i] = Pg_Arm[w]
        endif
        if PodG_Tiene(w, 64) then
            call SetUnitVertexColor(h, 255, 255, 255, 110)
            set Pz_TX[i] = 1.
        endif
    elseif Pg_M[w] != "" then
        call Pz_Modelo(i, Pg_M[w], x, y, 0., Pg_Z[w], Pg_E[w])
    endif
    set h = null
    return i
endfunction

// Lo que nace de una pieza al chocar o acabar (subpoder s), en (x, y) con dirección a.
function PodG_Nace takes integer p, integer s, real x, real y, real a returns nothing
    local integer t
    if s <= 0 then
        return
    endif
    set t = Pg_T[s]
    set Pod_PX = x
    set Pod_PY = y
    if Pg_Cf[s] != "" then
        call DestroyEffect(AddSpecialEffect(Pg_Cf[s], x, y))
    endif
    if t == 1 then
        call PodG_Balas(p, s, x, y, a)
    elseif t == 3 then
        call PodG_Zona(p, s, x, y)
    elseif t == 4 then
        call PodG_Fx(Pg_M[s], x, y, Pg_E[s], 0., 40)
        call PodG_Golpe(p, s, null, a, x, y, Pg_R[s], Pg_D[s] * Pod_PB)
    endif
endfunction

function PodG_Arcos takes integer p, integer w returns nothing
    local integer n = 0
    local integer i
    local real tx
    local real ty
    local real r
    local real b
    loop
        exitwhen n >= Pg_N[w]
        set tx = Pod_PX
        set ty = Pod_PY
        if n > 0 then
            set b = GetRandomReal(0., 2. * bj_PI)
            set r = Pg_Ex[w] * SquareRoot(GetRandomReal(0., 1.))
            set tx = Pod_PX + r * Cos(b)
            set ty = Pod_PY + r * Sin(b)
            if not Cop_Dentro(tx, ty) then
                set tx = Pod_PX
                set ty = Pod_PY
            endif
        endif
        set i = Pz_Nuevo(p, w, 22)
        if i >= 0 then
            set Pz_A[i] = Pod_PA
            set Pz_SX[i] = Pod_HX
            set Pz_SY[i] = Pod_HY
            set Pz_X[i] = Pod_HX
            set Pz_Y[i] = Pod_HY
            set Pz_TX[i] = tx
            set Pz_TY[i] = ty
            set Pz_NT[i] = IMaxBJ(10, R2I(SquareRoot((tx - Pod_HX) * (tx - Pod_HX) + (ty - Pod_HY) * (ty - Pod_HY)) / Pg_V[w]))
            set Pz_H[i] = Pg_Z[w]
            set Pz_R[i] = Pg_R[w]
            set Pz_D[i] = Pg_D[w] * Pod_PB
            set Pz_F[i] = n * Pg_P[w]
        endif
        set n = n + 1
    endloop
endfunction

// Unidad o modelo de compañero / embestida.
function PodG_Cuerpo takes integer i, integer w, real x, real y, real a returns nothing
    if Pg_U[w] != 0 then
        set Pz_U[i] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), Pg_U[w], x, y, a * bj_RADTODEG)
        call UnitAddAbility(Pz_U[i], 'Aloc')
        call UnitRemoveAbility(Pz_U[i], 'Aatk')
        call UnitRemoveAbility(Pz_U[i], 'Apxf')
        call SetUnitPathing(Pz_U[i], false)
        if Pg_E[w] != 1. then
            call Esc_Pon(Pz_U[i], Pg_E[w], Pg_E[w], Pg_E[w])
        endif
        if not PodG_Tiene(w, 32768) then
            call SetUnitVertexColor(Pz_U[i], 190, 225, 255, 190)
        endif
        if Pg_M[w] != "" then
            set Pz_E[i] = AddSpecialEffectTarget(Pg_M[w], Pz_U[i], "origin")
        endif
        set Pz_X[i] = x
        set Pz_Y[i] = y
        set Pz_A[i] = a
    else
        call Pz_Modelo(i, Pg_M[w], x, y, a, Pg_Z[w], Pg_E[w])
    endif
endfunction

// Rayo (efecto de un instante, tipo 31) de (x1, y1) a (x2, y2).
function PodG_Rayo takes string c, real x1, real y1, real x2, real y2 returns nothing
    local integer i
    if c == "" then
        return
    endif
    set i = Pz_Nuevo(0, 0, 31)
    if i >= 0 then
        set Pz_L[i] = AddLightningEx(c, true, x1, y1, Cop_Z(x1, y1) + 80., x2, y2, Cop_Z(x2, y2) + 60.)
        set Pz_NT[i] = 12
    endif
endfunction

function PodG_LanzarB takes integer p, integer w returns nothing
    local integer t = Pg_T[w]
    local integer i
    local integer n
    local real a
    local real d
    local real x
    local real y
    if t == 7 then
        set i = Pz_Nuevo(p, w, 25)
        if i >= 0 then
            set Pz_X[i] = Pod_HX + 40. * Cos(Pod_PA)
            set Pz_Y[i] = Pod_HY + 40. * Sin(Pod_PA)
            set Pz_A[i] = Pod_PA
            set Pz_V[i] = Pg_V[w]
            set Pz_NT[i] = Pg_NT[w]
            set Pz_R[i] = Pg_R[w]
            set Pz_D[i] = Pg_D[w] * Pod_PB
            set Pz_H[i] = Pg_Ex[w]
            set Pz_G[i] = CreateGroup()
            if Pg_Lc[w] != "" then
                set Pz_L[i] = AddLightningEx(Pg_Lc[w], true, Pz_X[i], Pz_Y[i], 0., Pz_X[i], Pz_Y[i], 0.)
                if Pg_M[w] != "" then
                    set Pz_U[i] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'dumi', Pz_X[i], Pz_Y[i], 0.)
                    set Pz_U2[i] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'dumi', Pz_X[i], Pz_Y[i], 0.)
                    call SetUnitFlyHeight(Pz_U[i], 0., 0.)
                    call SetUnitFlyHeight(Pz_U2[i], 0., 0.)
                    call Esc_Pon(Pz_U[i], Pg_E[w], Pg_E[w], Pg_E[w])
                    call Esc_Pon(Pz_U2[i], Pg_E[w], Pg_E[w], Pg_E[w])
                    set Pz_E[i] = AddSpecialEffectTarget(Pg_M[w], Pz_U[i], "origin")
                    set Pz_E2[i] = AddSpecialEffectTarget(Pg_M[w], Pz_U2[i], "origin")
                endif
            endif
        endif
    elseif t == 8 then
        set n = 0
        loop
            exitwhen n >= Pg_N[w]
            set i = Pz_Nuevo(p, w, 26)
            if i >= 0 then
                set a = Pod_PA + (I2R(n) - I2R(Pg_N[w] - 1) / 2.) * Pg_Ex[w]
                call Pz_Modelo(i, Pg_M[w], Pod_HX + 40. * Cos(a), Pod_HY + 40. * Sin(a), a, Pg_Z[w], Pg_E[w])
                set Pz_V[i] = Pg_V[w]
                set Pz_NT[i] = Pg_NT[w]
                set Pz_R[i] = Pg_R[w]
                set Pz_D[i] = Pg_D[w] * Pod_PB
                set Pz_G[i] = CreateGroup()
            endif
            set n = n + 1
        endloop
    elseif t == 9 then
        set n = 0
        loop
            exitwhen n >= Pg_N[w]
            set i = Pz_Nuevo(p, w, 27)
            if i >= 0 then
                call Pz_Modelo(i, Pg_M[w], Pod_HX, Pod_HY, 0., Pg_Z[w], Pg_E[w])
                set Pz_H[i] = 2. * bj_PI * I2R(n) / I2R(Pg_N[w])
                set Pz_V[i] = Pg_V[w]
                set Pz_R[i] = Pg_Ex[w]
                set Pz_NT[i] = Pg_NT[w]
                set Pz_D[i] = Pg_D[w] * Pod_PB
                if n == 0 then
                    set Pz_Ob[i] = Game_Hero[p]
                    if Pg_Arm[w] > 0. then
                        call BM_Add(Pz_Ob[i], 0, R2I(Pg_Arm[w]))
                        set Pz_TY[i] = Pg_Arm[w]
                    endif
                    if PodG_Tiene(w, 64) then
                        call SetUnitVertexColor(Pz_Ob[i], 255, 255, 255, 110)
                        set Pz_TX[i] = 1.
                    endif
                endif
            endif
            set n = n + 1
        endloop
    elseif t == 10 then
        set i = Pz_Nuevo(p, w, 28)
        if i >= 0 then
            call Pz_Modelo(i, Pg_M[w], Pod_HX + 40. * Cos(Pod_PA), Pod_HY + 40. * Sin(Pod_PA), Pod_PA, Pg_Z[w], Pg_E[w])
            set Pz_V[i] = Pg_V[w]
            set Pz_NT[i] = Pg_NT[w]
            set Pz_F[i] = Pg_N[w]
            set Pz_R[i] = Pg_R[w]
            set Pz_D[i] = Pg_D[w] * Pod_PB
            set Pz_G[i] = CreateGroup()
        endif
    elseif t == 11 then
        set i = Pz_Nuevo(p, w, 29)
        if i >= 0 then
            call PodG_Cuerpo(i, w, Pod_HX, Pod_HY, Pod_PA)
            if Pz_U[i] != null and Pg_U[w] != 0 then
                call SetUnitTimeScale(Pz_U[i], 2.)
                call SetUnitAnimation(Pz_U[i], "walk")
            endif
            set Pz_V[i] = Pg_V[w]
            set Pz_NT[i] = Pg_NT[w]
            set Pz_R[i] = Pg_R[w]
            set Pz_D[i] = Pg_D[w] * Pod_PB
            set Pz_G[i] = CreateGroup()
        endif
    elseif t == 12 then
        set d = Pg_Ex[w]
        loop
            set x = Pod_HX + d * Cos(Pod_PA)
            set y = Pod_HY + d * Sin(Pod_PA)
            exitwhen d < 100. or Cop_Dentro(x, y)
            set d = d * 0.75
        endloop
        set n = 1
        loop
            exitwhen I2R(n) * 110. > d
            call PodG_Fx(Pg_M[w], Pod_HX + I2R(n) * 110. * Cos(Pod_PA), Pod_HY + I2R(n) * 110. * Sin(Pod_PA), Pg_E[w], Pg_Z[w], 30)
            set n = n + 1
        endloop
        call PodG_Rayo(Pg_Lc[w], Pod_HX, Pod_HY, x, y)
        set Pod_Seg = true
        set Pod_SX2 = x
        set Pod_SY2 = y
        call PodG_Golpe(p, w, null, Pod_PA, Pod_HX, Pod_HY, Pg_R[w], Pg_D[w] * Pod_PB)
        call PodG_Nace(p, Pg_Sig[w], x, y, Pod_PA)
    elseif t == 13 then
        if Pod_Primero(p, Pod_PX, Pod_PY, 350.) or Pod_Primero(p, Pod_HX, Pod_HY, 600.) then
            set Pod_Tmp = Pod_Blanco
            call PodG_Rayo(Pg_Lc[w], Pod_HX, Pod_HY, GetUnitX(Pod_Tmp), GetUnitY(Pod_Tmp))
            call PodG_Fx(Pg_Fx[w], GetUnitX(Pod_Tmp), GetUnitY(Pod_Tmp), 1., 0., 30)
            call PodG_Golpe(p, w, null, Pod_PA, GetUnitX(Pod_Tmp), GetUnitY(Pod_Tmp), Pg_R[w], Pg_D[w] * Pod_PB)
            if Pg_N[w] > 0 then
                call Cop_Cadena(p, Pod_Tmp, Pg_N[w], Pg_D[w] * Pod_PB * 0.8)
                call Cop_Arrancar()
            endif
            call PodG_Nace(p, Pg_Sig[w], GetUnitX(Pod_Tmp), GetUnitY(Pod_Tmp), Pod_PA)
            set Pod_Tmp = null
        endif
    endif
endfunction

function Pod_LanzarG takes integer p, integer w returns nothing
    local integer t = Pg_T[w]
    local integer i
    local integer n
    if Pg_Cf[w] != "" then
        call DestroyEffect(AddSpecialEffect(Pg_Cf[w], Pod_HX, Pod_HY))
    endif
    if t == 1 then
        call PodG_Balas(p, w, Pod_HX, Pod_HY, Pod_PA)
    elseif t == 2 then
        call Pod_Punto(Pg_Min[w], Pg_Max[w])
        call PodG_Arcos(p, w)
    elseif t == 3 then
        if PodG_Tiene(w, 16) or PodG_Tiene(w, 32) then
            call PodG_Zona(p, w, Pod_HX, Pod_HY)
        else
            call Pod_Punto(Pg_Min[w], Pg_Max[w])
            call PodG_Zona(p, w, Pod_PX, Pod_PY)
        endif
    elseif t == 4 then
        call PodG_Fx(Pg_M[w], Pod_HX, Pod_HY, Pg_E[w], 0., 40)
        call PodG_Golpe(p, w, null, Pod_PA, Pod_HX, Pod_HY, Pg_R[w], Pg_D[w] * Pod_PB)
        call PodG_Nace(p, Pg_Sig[w], Pod_HX, Pod_HY, Pod_PA)
    elseif t == 5 then
        call Pod_Punto(60., Pg_Max[w])
        set n = 1
        loop
            exitwhen n > 4
            call PodG_Fx(Pg_M[w], Pod_HX + (Pod_PX - Pod_HX) * 0.25 * I2R(n), Pod_HY + (Pod_PY - Pod_HY) * 0.25 * I2R(n), Pg_E[w], 0., 30)
            set n = n + 1
        endloop
        set Pod_Seg = true
        set Pod_SX2 = Pod_PX
        set Pod_SY2 = Pod_PY
        call PodG_Golpe(p, w, null, Pod_PA, Pod_HX, Pod_HY, Pg_R[w], Pg_D[w] * Pod_PB)
        call s__RapidPair_dash(Game_Pair[p], Pod_PX, Pod_PY)
        call PodG_Nace(p, Pg_Sig[w], Pod_PX, Pod_PY, Pod_PA)
    elseif t == 6 then
        set n = 0
        loop
            exitwhen n >= IMaxBJ(1, Pg_N[w])
            set i = Pz_Nuevo(p, w, 24)
            if i >= 0 then
                call PodG_Cuerpo(i, w, Pod_HX - 100. * Cos(Pod_PA + 0.8 * I2R(n)), Pod_HY - 100. * Sin(Pod_PA + 0.8 * I2R(n)), Pod_PA)
                set Pz_NT[i] = Pg_NT[w]
                set Pz_D[i] = Pg_D[w] * Pod_PB
                set Pz_R[i] = Pg_R[w]
                set Pz_H[i] = 2. * bj_PI * I2R(n) / I2R(IMaxBJ(1, Pg_N[w]))
                set Pz_K[i] = n * 5
                set Pz_NT[i] = Pz_NT[i] + n * 5
                call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Orc\\FeralSpirit\\feralspirittarget.mdl", Pz_X[i], Pz_Y[i]))
            endif
            set n = n + 1
        endloop
    else
        call PodG_LanzarB(p, w)
    endif
endfunction

// --- Tics de las piezas genéricas (true: se quita) ---
// Tipo 21: bala (recta, guiada, atraviesa o choca; estalla y hace nacer su subpoder).
function PodG_Impacto takes integer i, real x, real y returns boolean
    local integer p = Pz_P[i]
    local integer w = Pz_W[i]
    local real r = Pz_R[i]
    local group g = Pz_G[i]
    // La explosión final alcanza también a los ya atravesados.
    if PodG_Tiene(w, 4) then
        set r = Pg_X2[w]
        set g = null
    endif
    call PodG_Fx(Pg_Fx[w], x, y, 1., 0., 30)
    call PodG_Golpe(p, w, g, Pz_A[i], x, y, r, Pz_D[i])
    set g = null
    call PodG_Nace(p, Pg_Sig[w], x, y, Pz_A[i])
    return true
endfunction

function PodG_TBala takes integer i returns boolean
    local integer p = Pz_P[i]
    local integer w = Pz_W[i]
    local real x
    local real y
    local real e
    set Pz_K[i] = Pz_K[i] + 1
    if PodG_Tiene(w, 2) then
        if Pz_Ob[i] != null and (GetWidgetLife(Pz_Ob[i]) <= 0.405 or GetUnitTypeId(Pz_Ob[i]) == 0) then
            set Pz_Ob[i] = null
        endif
        if Pz_Ob[i] == null and ModuloInteger(Pz_K[i], 6) == 1 and Pod_Primero(p, Pz_X[i], Pz_Y[i], 500.) then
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
            set Pz_A[i] = Pz_A[i] + RMaxBJ(-0.22, RMinBJ(0.22, e))
            call SetUnitFacing(Pz_U[i], Pz_A[i] * bj_RADTODEG)
        endif
    endif
    set x = Pz_X[i] + Pz_V[i] * Cos(Pz_A[i])
    set y = Pz_Y[i] + Pz_V[i] * Sin(Pz_A[i])
    if not Cop_Dentro(x, y) or Pz_K[i] > Pz_NT[i] then
        if PodG_Tiene(w, 4) or Pg_Sig[w] > 0 then
            return PodG_Impacto(i, Pz_X[i], Pz_Y[i])
        endif
        return true
    endif
    set Pz_X[i] = x
    set Pz_Y[i] = y
    call SetUnitX(Pz_U[i], x)
    call SetUnitY(Pz_U[i], y)
    if Pz_G[i] != null then
        call PodG_Golpe(p, w, Pz_G[i], Pz_A[i], x, y, Pz_R[i], Pz_D[i])
    elseif Pod_Primero(p, x, y, Pz_R[i]) then
        return PodG_Impacto(i, GetUnitX(Pod_Blanco), GetUnitY(Pod_Blanco))
    endif
    return false
endfunction

// Tipo 22: arco (con espera Pz_F para las lluvias); al caer golpea y hace nacer su subpoder.
function PodG_TArco takes integer i returns boolean
    local integer w = Pz_W[i]
    local real t
    if Pz_F[i] > 0 then
        set Pz_F[i] = Pz_F[i] - 1
        return false
    endif
    if Pz_U[i] == null then
        call Pz_Modelo(i, Pg_M[w], Pz_SX[i], Pz_SY[i], Pz_A[i], 60., Pg_E[w])
    endif
    set Pz_K[i] = Pz_K[i] + 1
    set t = RMinBJ(1., I2R(Pz_K[i]) / I2R(Pz_NT[i]))
    set Pz_X[i] = Pz_SX[i] + (Pz_TX[i] - Pz_SX[i]) * t
    set Pz_Y[i] = Pz_SY[i] + (Pz_TY[i] - Pz_SY[i]) * t
    call SetUnitX(Pz_U[i], Pz_X[i])
    call SetUnitY(Pz_U[i], Pz_Y[i])
    call SetUnitFlyHeight(Pz_U[i], 60. + 4. * Pz_H[i] * t * (1. - t), 0.)
    if t < 1. then
        return false
    endif
    call PodG_Fx(Pg_Fx[w], Pz_X[i], Pz_Y[i], 1., 0., 30)
    call PodG_Golpe(Pz_P[i], w, null, Pz_A[i], Pz_X[i], Pz_Y[i], Pz_R[i], Pz_D[i])
    call PodG_Nace(Pz_P[i], Pg_Sig[w], Pz_X[i], Pz_Y[i], Pz_A[i])
    return true
endfunction

// Tipo 23: zona fija o que sigue al héroe (atrae, frena, cura, lluvia de golpes).
function PodG_TZona takes integer i returns boolean
    local integer p = Pz_P[i]
    local integer w = Pz_W[i]
    local integer j
    local real a
    local real r
    local real x
    local real y
    set Pz_K[i] = Pz_K[i] + 1
    if Pz_Ob[i] != null then
        if not UnitAlive(Pz_Ob[i]) then
            return true
        endif
        set Pz_X[i] = GetUnitX(Pz_Ob[i])
        set Pz_Y[i] = GetUnitY(Pz_Ob[i])
    endif
    // Mina (512): espera a un enemigo dentro, estalla y se acaba.
    if PodG_Tiene(w, 512) then
        if Pz_K[i] > 10 and ModuloInteger(Pz_K[i], 3) == 0 and Pod_Primero(p, Pz_X[i], Pz_Y[i], Pz_R[i]) then
            call PodG_Fx(Pg_Fx[w], Pz_X[i], Pz_Y[i], 1., 0., 30)
            call PodG_Golpe(p, w, null, 0., Pz_X[i], Pz_Y[i], Pg_X2[w], Pz_D[i])
            return true
        endif
        return Pz_K[i] >= Pz_NT[i]
    endif
    if Pg_Tira[w] > 0. then
        call Cop_Atraer(p, Pz_X[i], Pz_Y[i], Pz_R[i] + 100., Pg_Tira[w], 70.)
    endif
    if ModuloInteger(Pz_K[i], IMaxBJ(1, Pg_P[w])) == 0 then
        set a = GetRandomReal(0., 2. * bj_PI)
        set r = Pz_R[i] * SquareRoot(GetRandomReal(0., 1.))
        set x = Pz_X[i] + r * Cos(a)
        set y = Pz_Y[i] + r * Sin(a)
        if PodG_Tiene(w, 256) then
            if Pod_Primero(p, x, y, 250.) and IsUnitInRangeXY(Pod_Blanco, Pz_X[i], Pz_Y[i], Pz_R[i] + 60.) then
                set x = GetUnitX(Pod_Blanco)
                set y = GetUnitY(Pod_Blanco)
            endif
            call PodG_Fx(Pg_Fx[w], x, y, 1., 0., 30)
            call PodG_Golpe(p, w, null, a, x, y, Pg_X2[w], Pz_D[i])
        else
            call PodG_Fx(Pg_Fx[w], x, y, 1., 0., 30)
            if Pz_D[i] > 0. or Pg_Ef[w] != 0 then
                call PodG_Golpe(p, w, null, a, Pz_X[i], Pz_Y[i], Pz_R[i], Pz_D[i])
            endif
        endif
        if PodG_Tiene(w, 128) then
            call Cop_FrenarArea(p, Pz_X[i], Pz_Y[i], Pz_R[i], 0.03 * I2R(Pg_P[w]) + 0.3)
            call Cop_Arrancar()
        endif
        if Pg_Cura[w] > 0. then
            set j = 0
            loop
                exitwhen j > 7
                if UnitAlive(Game_Hero[j]) and IsUnitInRangeXY(Game_Hero[j], Pz_X[i], Pz_Y[i], Pz_R[i]) then
                    call SetWidgetLife(Game_Hero[j], GetWidgetLife(Game_Hero[j]) + Pg_Cura[w] * GetUnitState(Game_Hero[j], UNIT_STATE_MAX_LIFE))
                    if ModuloInteger(Pz_K[i], 30) == 0 then
                        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Human\\Heal\\HealTarget.mdl", Game_Hero[j], "origin"))
                    endif
                endif
                set j = j + 1
            endloop
        endif
    endif
    if Pz_K[i] >= Pz_NT[i] then
        call PodG_Nace(p, Pg_Sig[w], Pz_X[i], Pz_Y[i], 0.)
        return true
    endif
    return false
endfunction

// Tipo 24: compañero (sigue o gira alrededor del héroe y dispara su subpoder; o va y golpea si es cuerpo a cuerpo).
function PodG_TComp takes integer i returns boolean
    local integer p = Pz_P[i]
    local integer w = Pz_W[i]
    local unit h = Game_Hero[p]
    local real tx
    local real ty
    local real dx
    local real dy
    local real d
    local real fa
    set Pz_K[i] = Pz_K[i] + 1
    if Pz_K[i] >= Pz_NT[i] or not UnitAlive(h) then
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Orc\\FeralSpirit\\feralspiritdone.mdl", Pz_X[i], Pz_Y[i]))
        set h = null
        return true
    endif
    if Pz_F[i] > 0 then
        set Pz_F[i] = Pz_F[i] - 1
    endif
    if PodG_Tiene(w, 1024) then
        if Pz_Ob[i] != null and (GetWidgetLife(Pz_Ob[i]) <= 0.405 or GetUnitTypeId(Pz_Ob[i]) == 0) then
            set Pz_Ob[i] = null
        endif
        if Pz_Ob[i] == null or ModuloInteger(Pz_K[i], 15) == 0 then
            set Pz_Ob[i] = null
            if Pod_Primero(p, GetUnitX(h), GetUnitY(h), 800.) then
                set Pz_Ob[i] = Pod_Blanco
            endif
        endif
        if Pz_Ob[i] != null then
            set tx = GetUnitX(Pz_Ob[i])
            set ty = GetUnitY(Pz_Ob[i])
        else
            set tx = GetUnitX(h)
            set ty = GetUnitY(h)
        endif
    elseif PodG_Tiene(w, 2048) then
        set Pz_H[i] = Pz_H[i] + 0.06
        set tx = GetUnitX(h) + 130. * Cos(Pz_H[i])
        set ty = GetUnitY(h) + 130. * Sin(Pz_H[i])
    else
        set fa = GetUnitFacing(h) * bj_DEGTORAD + Pz_H[i]
        set tx = GetUnitX(h) - 110. * Cos(fa)
        set ty = GetUnitY(h) - 110. * Sin(fa)
    endif
    set dx = tx - Pz_X[i]
    set dy = ty - Pz_Y[i]
    set d = SquareRoot(dx * dx + dy * dy)
    if PodG_Tiene(w, 1024) and Pz_Ob[i] != null and d < Pz_R[i] * 0.6 then
        if Pz_F[i] <= 0 then
            if Pg_U[w] != 0 then
                call SetUnitAnimation(Pz_U[i], "attack")
            endif
            call PodG_Fx(Pg_Fx[w], Pz_X[i], Pz_Y[i], 1., 0., 30)
            call PodG_Golpe(p, w, null, 0., Pz_X[i], Pz_Y[i], Pz_R[i], Pz_D[i])
            set Pz_F[i] = Pg_P[w]
            set Pz_V[i] = 2.
        endif
    elseif d > 15. and (Pz_F[i] <= 0 or Pg_U[w] == 0 or not PodG_Tiene(w, 1024)) then
        set Pz_X[i] = Pz_X[i] + dx / d * RMinBJ(20., d)
        set Pz_Y[i] = Pz_Y[i] + dy / d * RMinBJ(20., d)
        call SetUnitX(Pz_U[i], Pz_X[i])
        call SetUnitY(Pz_U[i], Pz_Y[i])
        call SetUnitFacing(Pz_U[i], Atan2(dy, dx) * bj_RADTODEG)
        if Pg_U[w] != 0 and Pz_V[i] != 1. then
            call SetUnitAnimation(Pz_U[i], "walk")
            set Pz_V[i] = 1.
        endif
    elseif Pg_U[w] != 0 and Pz_V[i] == 1. then
        call SetUnitAnimation(Pz_U[i], "stand")
        set Pz_V[i] = 0.
    endif
    if not PodG_Tiene(w, 1024) and ModuloInteger(Pz_K[i], IMaxBJ(1, Pg_P[w])) == 0 and Pod_Primero(p, GetUnitX(h), GetUnitY(h), 800.) then
        set Pod_Tmp = Pod_Blanco
        if Pg_U[w] != 0 then
            call SetUnitFacing(Pz_U[i], Atan2(GetUnitY(Pod_Tmp) - Pz_Y[i], GetUnitX(Pod_Tmp) - Pz_X[i]) * bj_RADTODEG)
            call SetUnitAnimation(Pz_U[i], "attack")
            set Pz_V[i] = 2.
        endif
        call PodG_Bala(p, Pg_Sig[w], Pz_X[i], Pz_Y[i], Atan2(GetUnitY(Pod_Tmp) - Pz_Y[i], GetUnitX(Pod_Tmp) - Pz_X[i]), Pod_Tmp)
        set Pod_Tmp = null
    endif
    set h = null
    return false
endfunction

// Tipo 25: muro que avanza (rayo entre dos postes, o efectos a lo largo).
function PodG_TMuro takes integer i returns boolean
    local integer w = Pz_W[i]
    local real x = Pz_X[i] + Pz_V[i] * Cos(Pz_A[i])
    local real y = Pz_Y[i] + Pz_V[i] * Sin(Pz_A[i])
    local real c = Pz_H[i] * Cos(Pz_A[i] + bj_PI / 2.)
    local real s = Pz_H[i] * Sin(Pz_A[i] + bj_PI / 2.)
    local real t
    set Pz_K[i] = Pz_K[i] + 1
    if Pz_K[i] > Pz_NT[i] or not Cop_Dentro(x, y) then
        return true
    endif
    set Pz_X[i] = x
    set Pz_Y[i] = y
    if Pz_L[i] != null then
        call MoveLightningEx(Pz_L[i], true, x + c, y + s, Cop_Z(x + c, y + s) + 80., x - c, y - s, Cop_Z(x - c, y - s) + 80.)
        if Pz_U[i] != null then
            call SetUnitX(Pz_U[i], x + c)
            call SetUnitY(Pz_U[i], y + s)
            call SetUnitX(Pz_U2[i], x - c)
            call SetUnitY(Pz_U2[i], y - s)
        endif
        if ModuloInteger(Pz_K[i], 4) == 0 then
            set t = GetRandomReal(-1., 1.)
            call PodG_Fx(Pg_Fx[w], x + t * c, y + t * s, 1., 0., 30)
        endif
    elseif ModuloInteger(Pz_K[i], 3) == 0 then
        set t = GetRandomReal(-1., 1.)
        call PodG_Fx(Pg_M[w], x + t * c, y + t * s, Pg_E[w], 0., 30)
    endif
    set Pod_Seg = true
    set Pod_SX2 = x - c
    set Pod_SY2 = y - s
    call PodG_Golpe(Pz_P[i], w, Pz_G[i], Pz_A[i], x + c, y + s, Pz_R[i], Pz_D[i])
    return false
endfunction

// Tipo 26: bumerán.
function PodG_TRetorno takes integer i returns boolean
    local unit h = Game_Hero[Pz_P[i]]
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
        if d < 60. or Pz_K[i] > Pz_NT[i] * 3 + 30 then
            set h = null
            return true
        endif
        set Pz_A[i] = Atan2(dy, dx)
        set Pz_X[i] = Pz_X[i] + dx / d * Pz_V[i] * 1.1
        set Pz_Y[i] = Pz_Y[i] + dy / d * Pz_V[i] * 1.1
    endif
    call SetUnitX(Pz_U[i], Pz_X[i])
    call SetUnitY(Pz_U[i], Pz_Y[i])
    call PodG_Golpe(Pz_P[i], Pz_W[i], Pz_G[i], Pz_A[i], Pz_X[i], Pz_Y[i], Pz_R[i], Pz_D[i])
    set h = null
    return false
endfunction

// Tipo 27: órbita alrededor del héroe.
function PodG_TOrbita takes integer i returns boolean
    local integer w = Pz_W[i]
    local unit h = Game_Hero[Pz_P[i]]
    set Pz_K[i] = Pz_K[i] + 1
    if Pz_K[i] >= Pz_NT[i] or not UnitAlive(h) then
        set h = null
        return true
    endif
    set Pz_H[i] = Pz_H[i] + Pz_V[i]
    set Pz_X[i] = GetUnitX(h) + Pz_R[i] * Cos(Pz_H[i])
    set Pz_Y[i] = GetUnitY(h) + Pz_R[i] * Sin(Pz_H[i])
    call SetUnitX(Pz_U[i], Pz_X[i])
    call SetUnitY(Pz_U[i], Pz_Y[i])
    call SetUnitFacing(Pz_U[i], (Pz_H[i] + bj_PI / 2.) * bj_RADTODEG)
    if ModuloInteger(Pz_K[i], IMaxBJ(1, Pg_P[w])) == 0 then
        call PodG_Golpe(Pz_P[i], w, null, Pz_H[i], Pz_X[i], Pz_Y[i], Pg_R[w], Pz_D[i])
        if PodG_Tiene(w, 128) and Pz_Ob[i] != null then
            call Cop_FrenarArea(Pz_P[i], GetUnitX(h), GetUnitY(h), Pz_R[i] + 250., 1.)
            call Cop_Arrancar()
        endif
    endif
    set h = null
    return false
endfunction

// Tipo 28: rebote de enemigo en enemigo.
function PodG_TRebote takes integer i returns boolean
    local integer p = Pz_P[i]
    local real x
    local real y
    local real d
    set Pz_K[i] = Pz_K[i] + 1
    if Pz_Ob[i] != null and (GetWidgetLife(Pz_Ob[i]) <= 0.405 or GetUnitTypeId(Pz_Ob[i]) == 0) then
        set Pz_Ob[i] = null
    endif
    if Pz_Ob[i] == null and PodC_Primero(p, Pz_X[i], Pz_Y[i], 500., Pz_G[i]) then
        set Pz_Ob[i] = Pod_Blanco
    endif
    if Pz_Ob[i] != null then
        set Pz_A[i] = Atan2(GetUnitY(Pz_Ob[i]) - Pz_Y[i], GetUnitX(Pz_Ob[i]) - Pz_X[i])
        call SetUnitFacing(Pz_U[i], Pz_A[i] * bj_RADTODEG)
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
            call PodG_Fx(Pg_Fx[Pz_W[i]], x, y, 1., 0., 30)
            call PodG_Golpe(p, Pz_W[i], Pz_G[i], Pz_A[i], GetUnitX(Pz_Ob[i]), GetUnitY(Pz_Ob[i]), Pz_R[i], Pz_D[i])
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

// Tipo 29: embestida (deja su subpoder detrás cada 5 tics y acaba en un golpe a Pg_X2).
function PodG_TEmbestida takes integer i returns boolean
    local integer p = Pz_P[i]
    local integer w = Pz_W[i]
    local real x = Pz_X[i] + Pz_V[i] * Cos(Pz_A[i])
    local real y = Pz_Y[i] + Pz_V[i] * Sin(Pz_A[i])
    set Pz_K[i] = Pz_K[i] + 1
    if Pz_K[i] > Pz_NT[i] or not Cop_Dentro(x, y) or IsTerrainPathable(x, y, PATHING_TYPE_WALKABILITY) then
        call PodG_Fx(Pg_Fx[w], Pz_X[i], Pz_Y[i], 1., 0., 30)
        if Pg_X2[w] > 0. then
            call PodG_Golpe(p, w, null, Pz_A[i], Pz_X[i], Pz_Y[i], Pg_X2[w], Pz_D[i] * 0.5)
        endif
        return true
    endif
    set Pz_X[i] = x
    set Pz_Y[i] = y
    call SetUnitX(Pz_U[i], x)
    call SetUnitY(Pz_U[i], y)
    if Pg_Sig[w] > 0 and ModuloInteger(Pz_K[i], 5) == 0 then
        call PodG_Nace(p, Pg_Sig[w], x, y, Pz_A[i])
    endif
    call PodG_Golpe(p, w, Pz_G[i], Pz_A[i], x, y, Pz_R[i], Pz_D[i])
    return false
endfunction

function Pod_TGen takes integer i returns boolean
    local integer t = Pz_T[i]
    // Daño base del disparo al lanzar el poder (para lo que nace de la pieza).
    set Pod_PB = Pz_B[i]
    if t == 21 then
        return PodG_TBala(i)
    elseif t == 22 then
        return PodG_TArco(i)
    elseif t == 23 then
        return PodG_TZona(i)
    elseif t == 24 then
        return PodG_TComp(i)
    elseif t == 25 then
        return PodG_TMuro(i)
    elseif t == 26 then
        return PodG_TRetorno(i)
    elseif t == 27 then
        return PodG_TOrbita(i)
    elseif t == 28 then
        return PodG_TRebote(i)
    elseif t == 29 then
        return PodG_TEmbestida(i)
    endif
    // 30 adorno, 31 rayo de un instante: sólo duran.
    set Pz_K[i] = Pz_K[i] + 1
    return Pz_K[i] >= Pz_NT[i]
endfunction

