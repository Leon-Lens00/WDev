# v27e D: presentación y barra con los dos jefes de la wave (Rush), y precarga de sus piezas por ticks.
# A = JefePres_N (2w - 1), B = A + 1. En la presentación el segundo nombre va debajo del primero, en morado; el modelo
# del jefe A se corre a la derecha y el B queda a su izquierda, más pequeño (×0,8). Dos barras apiladas a la derecha.

cambia('string array JefeBarra_Txt\n', '''string array JefeBarra_Txt
// v27e: barra, nombre y porcentaje del jefe B.
unit array JefeBarra_PiezaB
unit array JefeBarra_NombreB
integer array JefeBarra_PctB
integer array JefeBarra_TxB
integer JefePres_Paso = 0
timer JefePres_PreReloj = null
''')

tras_funcion('JefePres_Alfa', '''// v27e: con tinte (nombre del jefe B en morado).
function JefePres_AlfaC takes integer p, unit u, integer r, integer g, integer b, integer a returns nothing
    if GetLocalPlayer() == Player(p) then
        call SetUnitVertexColor(u, r, g, b, a)
    endif
endfunction

// v27e: jefe vivo (DevJefe_Vivo va más abajo).
function Jefe_UVivo takes unit u returns boolean
    return u != null and GetUnitTypeId(u) != 0 and GetWidgetLife(u) > 0.405
endfunction

// v27e Rush: hay jefe B en la presentación (el A no es el último).
function JefePres_HayB takes nothing returns boolean
    return Rush_Modo and JefePres_N < 10
endfunction
''')

# Presentación.
cambia('''            set JefePres_Pieza[b + 4] = JefePres_Dummy(id, 0, 0., 0., 0., 0.)
            call SetUnitScale(JefePres_Pieza[b + 4], JefePres_Escala[JefePres_N], JefePres_Escala[JefePres_N], JefePres_Escala[JefePres_N])''',
       '''            set JefePres_Pieza[b + 4] = JefePres_Dummy(id, 0, 0., 0., 0., 0.)
            call SetUnitScale(JefePres_Pieza[b + 4], JefePres_Escala[JefePres_N], JefePres_Escala[JefePres_N], JefePres_Escala[JefePres_N])
            // v27e: nombre y modelo del jefe B.
            if JefePres_HayB() then
                set JefePres_Pieza[b + 5] = JefePres_Dummy('uidb', nombre + 1, 960., 120., 200., 270.)
                set JefePres_Pieza[b + 6] = JefePres_Dummy(id + 1, 0, 0., 0., 0., 0.)
                call SetUnitScale(JefePres_Pieza[b + 6], 0.8 * JefePres_Escala[JefePres_N + 1], 0.8 * JefePres_Escala[JefePres_N + 1], 0.8 * JefePres_Escala[JefePres_N + 1])
            endif''')
cambia('''            if JefePres_Pieza[p * 48 + 4] != null then
                call SetUnitAnimation(JefePres_Pieza[p * 48 + 4], anim)
                call QueueUnitAnimation(JefePres_Pieza[p * 48 + 4], "stand")
            endif''', '''            if JefePres_Pieza[p * 48 + 4] != null then
                call SetUnitAnimation(JefePres_Pieza[p * 48 + 4], anim)
                call QueueUnitAnimation(JefePres_Pieza[p * 48 + 4], "stand")
            endif
            if JefePres_Pieza[p * 48 + 6] != null then
                call SetUnitAnimation(JefePres_Pieza[p * 48 + 6], anim)
                call QueueUnitAnimation(JefePres_Pieza[p * 48 + 6], "stand")
            endif''')
cambia('''    call HealthBars__Place(JefePres_Pieza[b + 3], cam, x, 418., 200.)
    set a = 0
    if t >= 0.50 and t < 3.28 then
        set a = 255
    endif
    call JefePres_Alfa(p, JefePres_Pieza[b + 3], a, false)''', '''    call HealthBars__Place(JefePres_Pieza[b + 3], cam, x, 418., 200.)
    set a = 0
    if t >= 0.50 and t < 3.28 then
        set a = 255
    endif
    call JefePres_Alfa(p, JefePres_Pieza[b + 3], a, false)
    // v27e: el nombre del jefe B debajo, en morado.
    if JefePres_Pieza[b + 5] != null then
        call HealthBars__Place(JefePres_Pieza[b + 5], cam, x, 523., 200.)
        call JefePres_AlfaC(p, JefePres_Pieza[b + 5], 190, 110, 255, a)
    endif''')
cambia('''    call HealthBars__Place(JefePres_Pieza[b + 4], cam, x + JefePres_OX[JefePres_N], JefePres_OY[JefePres_N], 260.)
    call JefePres_Alfa(p, JefePres_Pieza[b + 4], a, false)''', '''    // v27e: con jefe B, el A se corre 120 a la derecha y el B queda a su izquierda, más pequeño.
    if JefePres_Pieza[b + 6] != null then
        call HealthBars__Place(JefePres_Pieza[b + 4], cam, x + 120. + JefePres_OX[JefePres_N], JefePres_OY[JefePres_N], 260.)
        call HealthBars__Place(JefePres_Pieza[b + 6], cam, x - 330. + 0.8 * JefePres_OX[JefePres_N + 1], 430. + (JefePres_OY[JefePres_N + 1] - 430.) * 0.8, 262.)
        call JefePres_Alfa(p, JefePres_Pieza[b + 6], a, false)
    else
        call HealthBars__Place(JefePres_Pieza[b + 4], cam, x + JefePres_OX[JefePres_N], JefePres_OY[JefePres_N], 260.)
    endif
    call JefePres_Alfa(p, JefePres_Pieza[b + 4], a, false)''')

# Barras.
cambia('''        if JefeBarra_Nombre[p] != null then
            call RemoveUnit(JefeBarra_Nombre[p])
            set JefeBarra_Nombre[p] = null
        endif
        set p = p + 1
    endloop
    set JefeBarra_Estado = 0''', '''        if JefeBarra_Nombre[p] != null then
            call RemoveUnit(JefeBarra_Nombre[p])
            set JefeBarra_Nombre[p] = null
        endif
        // v27e: las del jefe B.
        if JefeBarra_PiezaB[p] != null then
            call RemoveUnit(JefeBarra_PiezaB[p])
            set JefeBarra_PiezaB[p] = null
        endif
        if JefeBarra_NombreB[p] != null then
            call RemoveUnit(JefeBarra_NombreB[p])
            set JefeBarra_NombreB[p] = null
        endif
        if JefeBarra_TxB[p] != 0 then
            call s__UIText_destroy(JefeBarra_TxB[p])
            set JefeBarra_TxB[p] = 0
        endif
        set p = p + 1
    endloop
    set JefeBarra_Estado = 0''')
cambia('''            call SetUnitAnimationByIndex(JefeBarra_Pieza[p], 0)
            set JefeBarra_Pct[p] = 0
            set JefeBarra_Txt[p] = ""''', '''            call SetUnitAnimationByIndex(JefeBarra_Pieza[p], 0)
            set JefeBarra_Pct[p] = 0
            set JefeBarra_Txt[p] = ""
            if JefePres_HayB() then
                set JefeBarra_PiezaB[p] = HealthBars__Dummy(id + 1, p)
                call ShowUnit(JefeBarra_PiezaB[p], false)
                set JefeBarra_NombreB[p] = JefePres_Dummy('uidb', nombre + 1, 384., 48., 390., 270.)
                call JefePres_AlfaC(p, JefeBarra_NombreB[p], 190, 110, 255, 255)
                call ShowUnit(JefeBarra_NombreB[p], false)
                call SetUnitAnimationByIndex(JefeBarra_PiezaB[p], 0)
                set JefeBarra_PctB[p] = - 1
                set JefeBarra_TxB[p] = s__UIText_createEx(Player(p), 0., 0., 1.)
                call SetTextTagPermanent(s__UIText_text[JefeBarra_TxB[p]], true)
                call JefeTx_Color(JefeBarra_TxB[p], s__UIText_text[JefeBarra_TxB[p]], 255, 255, 255)
            endif''')
cambia('''    set vivo = DevJefe != null and GetUnitTypeId(DevJefe) != 0 and GetWidgetLife(DevJefe) > 0.405
    if JefeBarra_Estado == 1 and t >= 2.80 then''', '''    set vivo = DevJefe != null and GetUnitTypeId(DevJefe) != 0 and GetWidgetLife(DevJefe) > 0.405
    // v27e: la barra sigue mientras viva uno de los dos.
    set vivo = vivo or Jefe_UVivo(DevJefeB)
    if JefeBarra_Estado == 1 and t >= 2.80 then''')
cambia('''    if JefeBarra_Estado >= 2 and JefeBarra_Visto then
        set pct = HealthBars__Percent(DevJefe)
    endif''', '''    if JefeBarra_Estado >= 2 and JefeBarra_Visto then
        // v27e: 0 si ya murió (con el otro vivo).
        if Jefe_UVivo(DevJefe) then
            set pct = HealthBars__Percent(DevJefe)
        else
            set pct = 0
        endif
    endif''')
cambia('''    call s__UIText_show(HealthBars__EnemyValues[p], vis and label != "", cam)
    set u = null
endfunction''', '''    call s__UIText_show(HealthBars__EnemyValues[p], vis and label != "", cam)
    // v27e: barra del jefe B, 180 más abajo.
    set u = JefeBarra_PiezaB[p]
    if u != null then
        set pct = 100
        if JefeBarra_Estado == 1 then
            set pct = R2I(100. * RMaxBJ(0., RMinBJ(1., (t - 0.30) / 2.50)))
        elseif JefeBarra_Estado >= 2 and JefeBarra_Visto then
            set pct = 0
            if Jefe_UVivo(DevJefeB) then
                set pct = HealthBars__Percent(DevJefeB)
            endif
        endif
        call HealthBars__Place(u, cam, 1358.4 + dx, 228.6, 400.)
        call Hud_Ver(u, vis)
        call HealthBars__Place(JefeBarra_NombreB[p], cam, 1563. + dx, 350., 390.)
        call Hud_Ver(JefeBarra_NombreB[p], vis)
        if pct != JefeBarra_PctB[p] then
            set JefeBarra_PctB[p] = pct
            call SetUnitAnimationByIndex(u, pct)
            call JefeTx_Texto(JefeBarra_TxB[p], s__UIText_text[JefeBarra_TxB[p]], I2S(pct) + "%", 0.017)
        endif
        call s__UIText_setPosition(JefeBarra_TxB[p], (1870.8 + dx - I2R(StringLength(I2S(pct) + "%")) * 4.5 - 960.) / 728., (420. - 339.) / 390.)
        call s__UIText_show(JefeBarra_TxB[p], vis, cam)
    endif
    set u = null
endfunction''')

# Precarga por ticks de los modelos de los dos jefes de la wave que viene (uno cada 0,2 s), para que su
# presentación no dé tirón. Desde Ola_Siguiente y al empezar el mapa.
antes_funcion('JefePres_Empezar', '''function JefePres_PreTic takes nothing returns nothing
    local integer n = IMinBJ(10, IMaxBJ(1, JefePres_Ronda))
    local integer id
    local unit u
    if JefePres_Paso >= 4 or n + JefePres_Paso / 2 > 10 then
        call PauseTimer(JefePres_PreReloj)
        return
    endif
    if ModuloInteger(JefePres_Paso, 2) == 0 then
        set id = 'yp00' + JefePres_Raza * 256 + n - 1 + JefePres_Paso / 2
    else
        set id = 'yk00' + JefePres_Raza * 256 + n - 1 + JefePres_Paso / 2
    endif
    set u = JefePres_Dummy(id, 0, 0., 0., 0., 0.)
    call ShowUnit(u, false)
    call RemoveUnit(u)
    set u = null
    set JefePres_Paso = JefePres_Paso + 1
endfunction

function JefePres_Precargar takes nothing returns nothing
    if not Rush_Modo then
        return
    endif
    set JefePres_Paso = 0
    if JefePres_PreReloj == null then
        set JefePres_PreReloj = CreateTimer()
    endif
    call TimerStart(JefePres_PreReloj, 0.2, true, function JefePres_PreTic)
endfunction
''')
cambia('''    call Recarga_Ronda()
    call DevWave_Start(Ronda_Numero)''', '''    call Recarga_Ronda()
    call DevWave_Start(Ronda_Numero)
    call ExecuteFunc("JefePres_Precargar")''')
