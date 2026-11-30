# v27e C: sobrecarga en lugar de munición (Rush), cuchillo x2,5, Refrigeración y cartas «Recomendado».
# Sobrecarga por arma (p * 7 + c): 13 s × (1 + Refrigeración) de fuego seguido hasta el máximo; se enfría en 12 s
# (Leon 28/11, antes 3,5); al llegar al máximo queda bloqueada hasta volver a 0. Calor por disparo =
# Arm_IntJ × (1 / (13 (1 + m)) + 1 / 12), con el enfriamiento corriendo siempre. La caja verde lo deja a la mitad.
# El cuchillo (c 5) no tiene sobrecarga.

cambia('integer array Arm_BalasUI\n', '''integer array Arm_BalasUI
// v27e: sobrecarga (Rush): calor 0..1 por arma, bloqueo hasta 0, Refrigeración; barra y marco del HUD.
real array Sob_Calor
boolean array Sob_Bloq
real array Sob_Mej
unit array Sob_Barra
unit array Sob_Marco
integer array Sob_Visto
''')

cambia('''        return not Luz_Castigo[p] and ( Arm_Cat[p] == 5 or ( Arm_Clip[p * 7 + Arm_Cat[p]] > 0 and ( Arm_Cat[p] != 0 or Calor_Vivos < 24 ) ) )''',
       '''        // v27e Rush: sin bloqueo de sobrecarga en lugar de balas.
        if Rush_Modo then
            return not Luz_Castigo[p] and ( Arm_Cat[p] == 5 or ( not Sob_Bloq[p * 7 + Arm_Cat[p]] and ( Arm_Cat[p] != 0 or Calor_Vivos < 24 ) ) )
        endif
        return not Luz_Castigo[p] and ( Arm_Cat[p] == 5 or ( Arm_Clip[p * 7 + Arm_Cat[p]] > 0 and ( Arm_Cat[p] != 0 or Calor_Vivos < 24 ) ) )''')

cambia('''        if c == 5 then
            call Arm_Golpe(this , w)
            return
        endif
        set Arm_Clip[p * 7 + c]=Arm_Clip[p * 7 + c] - 1''', '''        if c == 5 then
            call Arm_Golpe(this , w)
            return
        endif
        if Rush_Modo then
            // v27e: calor en lugar de bala.
            set Sob_Calor[p * 7 + c]=Sob_Calor[p * 7 + c] + Arm_IntJ(p, w) * ( 1. / ( 13. * ( 1. + Sob_Mej[p * 7 + c] ) ) + 1. / 12. )
            if Sob_Calor[p * 7 + c] >= 1. then
                set Sob_Calor[p * 7 + c]=1.
                set Sob_Bloq[p * 7 + c]=true
            endif
        else
            set Arm_Clip[p * 7 + c]=Arm_Clip[p * 7 + c] - 1
        endif''')

# Cuchillo x2,5 en todos sus tiers (Leon 28/11).
cambia('''                    call UnitDamageTarget(a, u, Arm_Calibrar(p , Her_Dano(p , Arm_Dano[w])), false, false, Dano_Ataque(Arm_Tipo[w]), Dano_TipoArma, null)''',
       '''                    // v27e Rush: cuchillo x2,5 (Leon).
                    if Rush_Modo then
                        call UnitDamageTarget(a, u, 2.5 * Arm_Calibrar(p , Her_Dano(p , Arm_Dano[w])), false, false, Dano_Ataque(Arm_Tipo[w]), Dano_TipoArma, null)
                    else
                        call UnitDamageTarget(a, u, Arm_Calibrar(p , Her_Dano(p , Arm_Dano[w])), false, false, Dano_Ataque(Arm_Tipo[w]), Dano_TipoArma, null)
                    endif''')

# Sin recarga en Rush: el botón da error y el latido enfría en lugar de recargar.
cambia('''        if Arm_Cat[p] == 5 or Arm_Rva[i] <= 0 then
            call Arm_Error(p)''', '''        if Arm_Cat[p] == 5 or Arm_Rva[i] <= 0 or Rush_Modo then
            call Arm_Error(p)''')
cambia('''        local real time= (TimerGetElapsed(s__RapidPair_clock))
        loop
            exitwhen p > 11
            if Arm_Fin[p] > 0. and time >= Arm_Fin[p] then''', '''        local real time= (TimerGetElapsed(s__RapidPair_clock))
        local integer c
        loop
            exitwhen p > 11
            // v27e Rush: cada arma se enfría en 12 s del máximo a 0; bloqueada hasta llegar a 0.
            if Rush_Modo then
                set c=0
                loop
                    exitwhen c > 6
                    set i=p * 7 + c
                    if Sob_Calor[i] > 0. then
                        set Sob_Calor[i]=Sob_Calor[i] - 0.05 / 12.
                        if Sob_Calor[i] <= 0. then
                            set Sob_Calor[i]=0.
                            set Sob_Bloq[i]=false
                        endif
                    endif
                    set c=c + 1
                endloop
                set Arm_Fin[p]=0.
            endif
            if Arm_Fin[p] > 0. and time >= Arm_Fin[p] then''')
cambia('''            if Arm_Fin[p] <= 0. and Game_Pair[p] != 0 and Arm_Cat[p] != 5 and Arm_Tier[i] > 0 and Arm_Clip[i] <= 0 and Arm_Rva[i] > 0 then''',
       '''            if Rush_Modo then
                // v27e: sin recargas.
            elseif Arm_Fin[p] <= 0. and Game_Pair[p] != 0 and Arm_Cat[p] != 5 and Arm_Tier[i] > 0 and Arm_Clip[i] <= 0 and Arm_Rva[i] > 0 then''')

# Caja verde: en Rush, vida llena y la sobrecarga a la mitad.
cambia('''    set Arm_Fin[p]=0.
    set Recarga_Usada[p * 100 + z]=true''', '''    set Arm_Fin[p]=0.
    if Rush_Modo then
        set c=0
        loop
            exitwhen c > 6
            set Sob_Calor[p * 7 + c]=Sob_Calor[p * 7 + c] * 0.5
            set c=c + 1
        endloop
        if Game_Hero[p] != null and UnitAlive(Game_Hero[p]) then
            call SetWidgetLife(Game_Hero[p], GetUnitState(Game_Hero[p], UNIT_STATE_MAX_LIFE))
        endif
    endif
    set Recarga_Usada[p * 100 + z]=true''')

# Carta 152: Refrigeración (+1..7 % por tier del tiempo hasta el máximo), en lugar de Cargador extra.
cambia('''        else
            set Arm_BMag[i] = Arm_BMag[i] + f
            set Arm_BRes[i] = Arm_BRes[i] + f''', '''        elseif Rush_Modo then
            // v27e: Refrigeración.
            set Sob_Mej[i] = Sob_Mej[i] + 0.01 * I2R(q + 1)
            set Rush_ACart[i] = Rush_ACart[i] + 0.01 * I2R(q + 1)
        else
            set Arm_BMag[i] = Arm_BMag[i] + f
            set Arm_BRes[i] = Arm_BRes[i] + f''')
cambia('''        return "|cffff7070Arma · acumulable|r|n+" + I2S(v) + " % de cargador y|nreserva (+1 bala) de|n" + n + "."''',
       '''        // v27e: Refrigeración.
        if Rush_Modo then
            return "|cffff7070Arma · acumulable|r|n+" + I2S(q + 1) + " % de tiempo hasta|nla sobrecarga de|n" + n + "."
        endif
        return "|cffff7070Arma · acumulable|r|n+" + I2S(v) + " % de cargador y|nreserva (+1 bala) de|n" + n + "."''')
cambia('''                set s = s + "|n+" + Info_Pc(Rush_ACart[p * 7 + i]) + " % de cargador"''',
       '''                set s = s + "|n+" + Info_Pc(Rush_ACart[p * 7 + i]) + " % de refrigeración"''')
cambia('''    set Cua_Nom[152] = "Cargador extra"''', '''    // v27e: Refrigeración (antes Cargador extra; en Rush la munición es sobrecarga).
    set Cua_Nom[152] = "Refrigeración"''')

# HUD: barra de sobrecarga (como la de batería, amarilla; roja bloqueada) donde iba «55/550».
cambia('''    set Arm_BalasUI[p] = s__UIText_createEx(Player(p), 0., 0., 1.)
''', '''    set Arm_BalasUI[p] = s__UIText_createEx(Player(p), 0., 0., 1.)
    // v27e: marco y barra de sobrecarga.
    set Sob_Marco[p] = HealthBars__Dummy('uidb', p)
    call UnitAddAbility(Sob_Marco[p], s__Interface_LOCUST_ID)
    call UnitRemoveAbility(Sob_Marco[p], s__Interface_LOCUST_ID)
    call Arm_Foto(Sob_Marco[p], 165., 20., 'DS0E')
    set Sob_Barra[p] = HealthBars__Dummy('uidb', p)
    call UnitAddAbility(Sob_Barra[p], s__Interface_LOCUST_ID)
    call UnitRemoveAbility(Sob_Barra[p], s__Interface_LOCUST_ID)
    call Arm_Foto(Sob_Barra[p], 156.6, 21.2, 'DS0F')
    set Sob_Visto[p] = - 1
''')
antes_funcion('Arm_Hud', '''// v27e: barra de sobrecarga del arma actual (Rush), en la fila de las balas.
function Sob_Hud takes integer p, integer cam, boolean shown returns nothing
    local integer i = p * 7 + Arm_Cat[p]
    local integer pct = R2I(Sob_Calor[i] * 100. + 0.5)
    local integer clave = pct * 2
    local integer a = 0
    local boolean ver = shown and Rush_Modo and Arm_Cat[p] != 5
    call Hud_Ver(Sob_Marco[p], ver)
    call Hud_Ver(Sob_Barra[p], ver and pct > 0)
    if not ver then
        return
    endif
    if Sob_Bloq[i] then
        set clave = clave + 1
    endif
    if clave != Sob_Visto[p] then
        set Sob_Visto[p] = clave
        if GetLocalPlayer() == Player(p) then
            set a = 255
        endif
        if Sob_Bloq[i] then
            call SetUnitVertexColor(Sob_Barra[p], 255, 60, 40, a)
        else
            call SetUnitVertexColor(Sob_Barra[p], 255, 210, 80, a)
        endif
        call Bat_Ancho(Sob_Barra[p], RMaxBJ(1., 1.566 * pct), 21.2)
    endif
    call HealthBars__Place(Sob_Marco[p], cam, 230., 211., 400.)
    if pct > 0 then
        call HealthBars__Place(Sob_Barra[p], cam, 151.7 + 0.783 * pct, 211., 385.)
    endif
endfunction
''')
cambia('''        call Dash_Hud(p)
        call Bat_Hud(p, cam)''', '''        call Dash_Hud(p)
        call Bat_Hud(p, cam)
        call Sob_Hud(p, cam, shown)''')
cambia('''    call s__UIText_show(Arm_BalasUI[p], shown, cam)
    // v19w: dash por cargas bajo el arma.''', '''    call s__UIText_show(Arm_BalasUI[p], shown and not Rush_Modo, cam)
    if not shown then
        call Sob_Hud(p, cam, false)
    endif
    // v19w: dash por cargas bajo el arma.''')

# Cartas: «Recomendado» en la(s) de tier más alto de la mano.
antes_funcion('Cua_VerPintar', '''// v27e Rush: «Recomendado» en amarillo en la carta (o cartas) de tier más alto de la mano de n.
function Cua_Recom takes integer p, integer c, integer n returns string
    local integer i = 0
    local integer m = - 1
    if not Rush_Modo then
        return ""
    endif
    loop
        exitwhen i >= n
        set m = IMaxBJ(m, Her_Cal[Her_K(p, i)])
        set i = i + 1
    endloop
    if Her_Cal[Her_K(p, c)] >= m then
        return "|n|cffffff00Recomendado|r"
    endif
    return ""
endfunction
''')
cambia('''                call Cua_Izq(p, Cua_TD[c], Her_Des(p, c) + Car_NivTxt(p, c), Cua_PX(s) - 126, 559, 0.022)''',
       '''                call Cua_Izq(p, Cua_TD[c], Her_Des(p, c) + Car_NivTxt(p, c) + Cua_Recom(p, c, n), Cua_PX(s) - 126, 559, 0.022)''')

# Cartas (pulls y mejoras al azar): el tipo de arma en lugar del modelo (Leon 28/11: «Rifle», no «FN SCAR»).
cambia('string array Cat_Nombre\n', '''string array Cat_Nombre
// v27e: tipo de arma en singular, para las cartas.
string array Cat_Uno
''')
cambia('''    set Cat_Nombre[6] = "Explosivos"
''', '''    set Cat_Nombre[6] = "Explosivos"
    set Cat_Uno[0] = "Lanzamisiles"
    set Cat_Uno[1] = "Subfusil"
    set Cat_Uno[2] = "Rifle"
    set Cat_Uno[3] = "Francotirador"
    set Cat_Uno[4] = "Escopeta"
    set Cat_Uno[5] = "Cuchillo"
    set Cat_Uno[6] = "Granada"
''')
cambia('''    return Her_Etiqueta(x) + Arm_TierTexto(t) + " " + Arm_Nombre[e * 7 + t - 1] + "|n(" + Cat_Nombre[e] + ")."''',
       '''    return Her_Etiqueta(x) + Arm_TierTexto(t) + " " + Cat_Uno[e] + "."''')
cambia('''            set n = Arm_Nombre[e * 7 + IMaxBJ(1, Arm_Tier[p * 7 + e]) - 1]''', '''            set n = Cat_Uno[e]''')
cambia('''            set s = Arm_TierTexto(t) + " " + Arm_Nombre[i * 7 + t - 1]''', '''            set s = Arm_TierTexto(t) + " " + Cat_Uno[i]''')
cambia('''        set Cua_Resumen[p] = Cua_Resumen[p] + Arm_TierTexto(Arm_Tier[p * 7 + e]) + " " + Arm_Nombre[e * 7 + Arm_Tier[p * 7 + e] - 1]''',
       '''        set Cua_Resumen[p] = Cua_Resumen[p] + Arm_TierTexto(Arm_Tier[p * 7 + e]) + " " + Cat_Uno[e]''')
