# v27e E: técnicas de Tauren y Cairne (plan 31-35) y limpieza de Cop_*. El tick de las copias es 0,03 s.
# Tauren.mdx (War3.mpq 1.27b, leído con mdxext.py): «Attack Slam» 113333-114600 = 1,267 s. El instante del golpe no
# está en el MDX que leemos: se toma al 60 % (0,76 s); queda por comprobar en el juego.

# Limpieza: Cop_Log sin uso, Cop_Nombre sin llamadas, el if vacío de Cop_Quitar y el factor de área al compactar.
if src.count('Cop_Log') == 1:
    cambia('string Cop_Log = ""\n', '')
f = funcion('Cop_Nombre')
cambia_crudo(f + '\n', '')
cambia('''    if Cop_T[i] != 7 and Cop_T[i] != 8 then
    endif
''', '')
cambia('''    set Cop_Mul[i] = Cop_Mul[j]
    set Cop_SX[i] = Cop_SX[j]''', '''    set Cop_Mul[i] = Cop_Mul[j]
    // v27e: también el de área (antes se quedaba el de la pieza quitada).
    set Cop_AMul[i] = Cop_AMul[j]
    set Cop_SX[i] = Cop_SX[j]''')

# 31. Grieta de Cairne a 1500 y ralentiza mientras se abre; Embestida del Tauren hasta 1500.
cambia('''        set Cop_Rest[i] = 900.
        set Cop_TX[i] = Cop_HX + 900. * Cos(Cop_LA)
        set Cop_TY[i] = Cop_HY + 900. * Sin(Cop_LA)''', '''        // v27e: 1500 (antes 900).
        set Cop_Rest[i] = 1500.
        set Cop_TX[i] = Cop_HX + 1500. * Cos(Cop_LA)
        set Cop_TY[i] = Cop_HY + 1500. * Sin(Cop_LA)''')
cambia('''    if Cop_K[i] <= 24 and ModuloInteger(Cop_K[i], 2) == 0 then
        set s = Cop_K[i] / 2''', '''    // v27e: quien entra en la grieta mientras se abre queda ralentizado (cada 0,15 s, 1 s).
    if Cop_K[i] < 50 and ModuloInteger(Cop_K[i], 5) == 0 then
        call Cop_Opc()
        set Cop_oSeg = true
        set Cop_oX2 = Cop_TX[i]
        set Cop_oY2 = Cop_TY[i]
        set Cop_oFre = 1.
        call Cop_Area(Cop_P[i], null, Cop_A[i], Cop_SX[i], Cop_SY[i], 150., 0.)
        call Cop_Opc()
    endif
    if Cop_K[i] <= 24 and ModuloInteger(Cop_K[i], 2) == 0 then
        set s = Cop_K[i] / 2''')
cambia('''        set Cop_Rest[i] = RMinBJ(1000., RMaxBJ(350., Cop_LD))''', '''        // v27e: hasta 1500 (antes 1000).
        set Cop_Rest[i] = RMinBJ(1500., RMaxBJ(350., Cop_LD))''')

# Piezas nuevas: 18 tótem del trueno que gira (Cairne R), 19 Tauren que salta al centro (Tauren R),
# 20 copia del Tauren que bota (Tauren E).
antes_funcion('Cop_Tick', '''// v27e: el Tauren de la copia vuela (Amrf) y su golpe cae al final del vuelo de n pasos.
function Cop_Volador takes unit u returns nothing
    call UnitAddAbility(u, 'Amrf')
    call UnitRemoveAbility(u, 'Amrf')
endfunction

function Cop_GolpeAl takes integer i, integer n returns nothing
    call SetUnitTimeScale(Cop_U[i], RMaxBJ(0.2, 0.76 / (0.03 * I2R(IMaxBJ(1, n)))))
    call SetUnitAnimation(Cop_U[i], "attack slam")
endfunction

// 18 Tótem del trueno de la R de Cairne: gira alrededor de (SX, SY) a radio H (ángulo en TX, V por paso) NT pasos;
// D a quien atraviesa (una vez por segundo) y rayos cada 0,5 s como el de la W.
function Cop_T18 takes integer i returns nothing
    local real x
    local real y
    set Cop_TX[i] = Cop_TX[i] + Cop_V[i]
    set x = Cop_SX[i] + Cop_H[i] * Cos(Cop_TX[i])
    set y = Cop_SY[i] + Cop_H[i] * Sin(Cop_TX[i])
    if Cop_K[i] > Cop_NT[i] then
        call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Human\\\\Thunderclap\\\\ThunderClapCaster.mdl", Cop_X[i], Cop_Y[i]))
        call Cop_Quitar(i)
        return
    endif
    if Cop_Dentro(x, y) then
        set Cop_X[i] = x
        set Cop_Y[i] = y
        call SetUnitX(Cop_U[i], x)
        call SetUnitY(Cop_U[i], y)
    endif
    if ModuloInteger(Cop_K[i], 33) == 0 then
        call GroupClear(Cop_G[i])
    endif
    call Cop_Opc()
    set Cop_oEmp = 40.
    call Cop_Sumar(i, Cop_Area(Cop_P[i], Cop_G[i], 0., Cop_X[i], Cop_Y[i], 160., Cop_D[i]))
    if ModuloInteger(Cop_K[i], 17) == 0 then
        call Cop_Rayos(i, 2 + (IMinBJ(7, IMaxBJ(1, Tec_Niv[Cop_P[i] * 200 + 70])) - 1) / 2)
    endif
endfunction

// 19 Tauren grande de la R del Tauren: espera Gen pasos, salta en arco al centro (TX, TY) en NT pasos; al caer D en
// radio V, aturde 1 s y se desvanece.
function Cop_T19 takes integer i returns nothing
    if Cop_Fase[i] == 0 then
        if Cop_K[i] >= Cop_Gen[i] then
            set Cop_Fase[i] = 1
            set Cop_K[i] = 0
            call Cop_GolpeAl(i, Cop_NT[i])
        endif
    elseif Cop_Vuelo(i) then
        call SetUnitFlyHeight(Cop_U[i], 0., 0.)
        call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Orc\\\\WarStomp\\\\WarStompCaster.mdl", Cop_X[i], Cop_Y[i]))
        call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Human\\\\Thunderclap\\\\ThunderClapCaster.mdl", Cop_X[i], Cop_Y[i]))
        call Cop_Anillo(Cop_X[i], Cop_Y[i], Cop_V[i] - 40., 10)
        call Cop_Opc()
        set Cop_oAtu = 1.
        set Cop_oEmp = 80.
        call Cop_Sumar(i, Cop_Area(Cop_P[i], null, 0., Cop_X[i], Cop_Y[i], Cop_V[i], Cop_D[i]))
        call Cop_Opc()
        set Cop_Fase[i] = 99
        set Cop_K[i] = 0
    endif
endfunction

// 20 Copia del Tauren de la E: bota como la roca (3 botes más), con el golpe al tocar el suelo; en cada bote pisotón,
// D en radio V y aturde 0,5 s + 0,05 por tier.
function Cop_T20 takes integer i returns nothing
    if Cop_Vuelo(i) then
        call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Orc\\\\WarStomp\\\\WarStompCaster.mdl", Cop_X[i], Cop_Y[i]))
        call Cop_Opc()
        call Cop_Anillo(Cop_X[i], Cop_Y[i], Cop_V[i] - 40., 10)
        set Cop_oAtu = 0.5 + 0.05 * I2R(IMinBJ(7, IMaxBJ(1, Tec_Niv[Cop_P[i] * 200 + 68])))
        call Cop_Sumar(i, Cop_Area(Cop_P[i], null, 0., Cop_X[i], Cop_Y[i], Cop_V[i], Cop_D[i]))
        call Cop_Opc()
        set Cop_Rest[i] = RMaxBJ(150., Cop_Rest[i] * 0.6)
        set Cop_SX[i] = Cop_X[i]
        set Cop_SY[i] = Cop_Y[i]
        set Cop_TX[i] = Cop_X[i] + Cop_Rest[i] * Cos(Cop_A[i])
        set Cop_TY[i] = Cop_Y[i] + Cop_Rest[i] * Sin(Cop_A[i])
        if Cop_Gen[i] >= 3 or not Cop_Dentro(Cop_TX[i], Cop_TY[i]) then
            call SetUnitFlyHeight(Cop_U[i], 0., 0.)
            set Cop_Fase[i] = 99
            set Cop_K[i] = 0
        else
            set Cop_Gen[i] = Cop_Gen[i] + 1
            set Cop_D[i] = Cop_D[i] * 0.8
            set Cop_NT[i] = IMaxBJ(8, R2I(Cop_NT[i] * 0.75))
            set Cop_H[i] = Cop_H[i] * 0.6
            set Cop_K[i] = 0
            call Cop_GolpeAl(i, Cop_NT[i])
        endif
    endif
endfunction
''')
cambia('''            elseif t == 17 then
                call Cop_T17(i)
            else''', '''            elseif t == 17 then
                call Cop_T17(i)
            elseif t == 18 then
                call Cop_T18(i)
            elseif t == 19 then
                call Cop_T19(i)
            elseif t == 20 then
                call Cop_T20(i)
            else''')

# 33. E del Tauren: la copia del Tauren bota (la pasiva sigue lanzando la roca).
tras_funcion('Cop_RocaHacer', '''// v27e: la E del Tauren lanza una copia suya que bota; la pasiva sigue con la roca (Cop_RocaHacer).
function Cop_TaurenBota takes integer p returns nothing
    local integer i
    local integer t
    if p < 0 then
        return
    endif
    set t = IMinBJ(7, IMaxBJ(1, Tec_Niv[p * 200 + 68]))
    call Cop_Punto(150., 1000.)
    set i = Cop_Nuevo(p, 20)
    if i >= 0 then
        call Cop_Unidad(i, 'hCp0', Cop_HX, Cop_HY, Cop_LA)
        call Cop_Volador(Cop_U[i])
        set Cop_SX[i] = Cop_HX
        set Cop_SY[i] = Cop_HY
        set Cop_TX[i] = Cop_PX
        set Cop_TY[i] = Cop_PY
        set Cop_NT[i] = 30 - 2 * t
        set Cop_H[i] = 350.
        set Cop_D[i] = 300.
        set Cop_Rest[i] = Cop_LD
        set Cop_V[i] = 250. + 50. * I2R(t)
        call Cop_GolpeAl(i, Cop_NT[i])
    endif
    call Cop_Arrancar()
endfunction
''')
cambia('''function Cop_Roca takes nothing returns nothing
    call Cop_RocaHacer(Cop_Inicio())''', '''function Cop_Roca takes nothing returns nothing
    call Cop_TaurenBota(Cop_Inicio())''')

# 34. R del Tauren: daño y aturdimiento en el centro, y 4 Taurens grandes que saltan al centro uno tras otro.
sustituye_funcion('Cop_Bombardeo', '''function Cop_Bombardeo takes nothing returns nothing
    local integer p = Cop_Inicio()
    local integer i
    local integer k = 0
    local integer t
    local real r
    local real a
    local real x
    local real y
    if p < 0 then
        return
    endif
    // v27e: en lugar del Bombardeo (Leon). Radios y daños suben con el tier (y el factor de la técnica).
    set t = IMinBJ(7, IMaxBJ(1, Tec_Niv[p * 200 + 63]))
    call Cop_Punto(0., 900.)
    set Bom_Golpes[p] = 0
    set Bom_Total[p] = 0.
    call Cop_Gesto(p, 'hCp0', "attack slam", 40)
    call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Orc\\\\WarStomp\\\\WarStompCaster.mdl", Cop_PX, Cop_PY))
    call Cop_Opc()
    set Cop_oAtu = 1.
    call Cop_Area(p, null, 0., Cop_PX, Cop_PY, 300. + 25. * I2R(t), 500.)
    call Cop_Opc()
    // Más lejos del centro que los tótems de Cairne (250 + la mitad de su anillo).
    set r = 700. + 50. * I2R(t)
    loop
        exitwhen k >= 4
        set a = Cop_LA + bj_PI / 4. + I2R(k) * bj_PI / 2.
        set x = Cop_PX + r * Cos(a)
        set y = Cop_PY + r * Sin(a)
        if not Cop_Dentro(x, y) then
            set x = Cop_PX + 300. * Cos(a)
            set y = Cop_PY + 300. * Sin(a)
        endif
        set i = Cop_Nuevo(p, 19)
        if i >= 0 then
            call Cop_Unidad(i, 'hCp0', x, y, a + bj_PI)
            call SetUnitScale(Cop_U[i], 2.2, 2.2, 2.2)
            call Cop_Volador(Cop_U[i])
            call SetUnitAnimation(Cop_U[i], "stand ready")
            call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Orc\\\\AncestralSpirit\\\\AncestralSpiritCaster.mdl", x, y))
            set Cop_SX[i] = x
            set Cop_SY[i] = y
            set Cop_TX[i] = Cop_PX
            set Cop_TY[i] = Cop_PY
            set Cop_NT[i] = 22
            set Cop_H[i] = 450.
            // Uno tras otro: el primero a los 0,6 s, luego cada 0,45 s.
            set Cop_Gen[i] = 20 + 15 * k
            set Cop_D[i] = 900.
            set Cop_V[i] = 350. + 25. * I2R(t)
        endif
        set k = k + 1
    endloop
    call Cop_Arrancar()
endfunction''')

# 32. R de Cairne: 4 tótems del trueno grandes que giran alrededor del punto (arriba, abajo, izquierda, derecha).
f = funcion('Cop_Estampida')
viejo = f[f.index(U('    set i = Cop_Nuevo(p, 15)')):f.index(U('    call Cop_Replica(p, Cop_HX, Cop_HY)'))]
cambia_crudo(viejo, U('''    // v27e: 4 tótems del trueno grandes que giran (antes la Estampida circular), 8 s, una vuelta cada 4 s.
    set k = 0
    loop
        exitwhen k >= 4
        set i = Cop_Nuevo(p, 18)
        if i >= 0 then
            set Cop_SX[i] = Cop_PX
            set Cop_SY[i] = Cop_PY
            set Cop_H[i] = 250. + w / 2.
            set Cop_TX[i] = I2R(k) * bj_PI / 2.
            set Cop_V[i] = 2. * bj_PI / 133.
            set Cop_NT[i] = 267
            set Cop_D[i] = 250.
            set Cop_G[i] = CreateGroup()
            call Cop_Proyectil(i, "units\\\\orc\\\\HealingWard\\\\HealingWard.mdl", Cop_PX + Cop_H[i] * Cos(Cop_TX[i]), Cop_PY + Cop_H[i] * Sin(Cop_TX[i]), 0., 0.)
            call SetUnitScale(Cop_U[i], 2.2, 2.2, 2.2)
            call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Human\\\\Thunderclap\\\\ThunderClapCaster.mdl", Cop_X[i], Cop_Y[i]))
        endif
        set k = k + 1
    endloop
'''))
cambia('''function Cop_Estampida takes nothing returns nothing
    local integer p = Cop_Inicio()
    local integer i
    local integer t''', '''function Cop_Estampida takes nothing returns nothing
    local integer p = Cop_Inicio()
    local integer i
    local integer k
    local integer t''')

# 35. Pasiva del Tauren con la curva de tier: daño propio 300 × curva y aturde 0,3 s + 0,05 por tier.
cambia('''        local real r= 300. + 25. * I2R(t - 1)
        set d=d * ( 1. + 0.15 * I2R(t - 1) )''', '''        local real r= 300. + 25. * I2R(t - 1)
        // v27e: daño propio 300 × curva del tier (como Réplica) sobre el de la bala, y aturde (Enc_Aturdir).
        set d=d * ( 1. + 0.15 * I2R(t - 1) ) + 300. * Tec_Curva[t]
        set Enc_AtuS=0.3 + 0.05 * I2R(t)
        if Enc_Atu == null then
            set Enc_Atu=CreateGroup()
        endif''')
cambia('''                set Arm_DeArma = true
                call UnitDamageTarget(caster, u, d, false, false, Dano_Ataque(tipo), Dano_TipoArma, null)
                set Arm_DeArma = false
                call Barras_Golpe(caster, u)
            endif
        endloop
        set s__GroundCollision_shaped=antes''', '''                set Arm_DeArma = true
                call UnitDamageTarget(caster, u, d, false, false, Dano_Ataque(tipo), Dano_TipoArma, null)
                set Arm_DeArma = false
                call Barras_Golpe(caster, u)
                if GetWidgetLife(u) > 0.405 then
                    call GroupAddUnit(Enc_Atu, u)
                endif
            endif
        endloop
        set s__GroundCollision_shaped=antes
        call ExecuteFunc("Enc_Aturdir")''')
tras_funcion('Cop_Arrancar', '''// v27e: aturde a los que tocó la onda de la pasiva del Tauren (Enc_Onda, que va antes en el script).
function Enc_Aturdir takes nothing returns nothing
    local unit u
    loop
        set u = FirstOfGroup(Enc_Atu)
        exitwhen u == null
        call GroupRemoveUnit(Enc_Atu, u)
        call Cop_Aturdir(u, Enc_AtuS)
    endloop
    call Cop_Arrancar()
endfunction
''')
cambia('integer array Por_Jug\n', '''integer array Por_Jug
group Enc_Atu = null
real Enc_AtuS = 0.
''')
