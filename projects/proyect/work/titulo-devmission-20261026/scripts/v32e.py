#!/usr/bin/env python3
"""v32e (05/12/2026): interfaz con menos piezas, parte sin modelos nuevos. Sobre v32d.
- Panel de vida del héroe fuera (vale la barra nativa); en su esquina, arma en texto:
  tipo + tier + sobrecarga `IIIIIIIIIIIIIIIIIIII` de colores; debajo dash y luz en texto. Sin iconos ni barras.
- Jefes: sin barra, icono ni nombre; su vida en texto bajo la wave. La wave ya no se corre a la izquierda.
- Rachas sólo con texttags (sin caja, marco ni icono).
- Indicadores: uno por misión (el objetivo más cercano fuera de pantalla, con margen para no saltar) y uno de
  muestras Evo.
- Mejoras de enemigo: 4 por wave, una por grupo (daño, parámetros, habilidades, conducta).
Uso: v32e.py ENTRADA.j SALIDA.j
"""
import re, sys
src = open(sys.argv[1], encoding='latin-1').read()
def cambia(v, n, veces=1):
    global src
    assert src.count(v) == veces, (src.count(v), v[:140])
    src = src.replace(v, n)
def funcion(nombre, nuevo):
    global src
    m = re.search(r'^function ' + nombre + r' takes.*?^endfunction\r?\n', src, re.M | re.S)
    assert m, nombre
    src = src[:m.start()] + nuevo.strip('\n') + '\n' + src[m.end():]
src = src.replace('globals\n', '''globals
    // v32e
    integer array Res_Sel
    integer array Mst_Sel
''', 1)

# --- Panel de vida del héroe fuera.
cambia('''            set shown=HealthBars__Visible and GetUnitTypeId(HealthBars__Heroes[p]) != 0 and not Shop_Open[p]
            call Hud_Ver(HealthBars__HeroBars[p], shown)''', '''            // v32e: sin panel de vida (vale la barra nativa); en su esquina va el arma en texto.
            set shown=false
            call Hud_Ver(HealthBars__HeroBars[p], shown)''')
cambia('''            if JefeBarra_Pieza[p] == null then
                call s__UIText_show(HealthBars__EnemyValues[p],shown , cam)
            endif''', '''            if JefeBarra_Pieza[p] == null then
                call s__UIText_show(HealthBars__EnemyValues[p],shown and HealthBars__EnemyBars[p] != null , cam)
            endif''')

# --- Arma, sobrecarga, dash y luz en texto.

src = src.replace('function Arm_TextoX takes integer ui, string s, real size, real x, real y returns nothing', '''// v32e: barra de texto con n de t palitos llenos en color col; el resto gris.
function Arm_Barras takes integer n, integer t, string col returns string
    local string s = col
    local integer i = 0
    loop
        exitwhen i >= t
        if i == n then
            set s = s + "|r|cff4a4a4a"
        endif
        set s = s + "I"
        set i = i + 1
    endloop
    return s + "|r"
endfunction

function Arm_TextoX takes integer ui, string s, real size, real x, real y returns nothing''', 1)
funcion('Arm_Hud', '''
function Arm_Hud takes integer p, integer cam returns nothing
    local boolean shown = HealthBars__Visible and GetUnitTypeId(HealthBars__Heroes[p]) != 0 and not Shop_Open[p]
    local integer c = Arm_Cat[p]
    local integer i = p * 7 + c
    local integer n = 0
    local integer clave
    local string s
    if Arm_Icono[p] == null then
        return
    endif
    // v32e: sin iconos ni barras; arma, dash y luz en texto en la esquina del antiguo panel de vida.
    call Hud_Ver(Arm_Icono[p], false)
    call Hud_Ver(Arm_Blindaje[p], false)
    call Hud_Ver(Bat_Barra[p], false)
    call Hud_Ver(Sob_Marco[p], false)
    call Hud_Ver(Sob_Barra[p], false)
    call Hud_Ver(Dash_Ico[p], false)
    call s__UIText_show(Dash_RecUI[p], false, cam)
    call s__UIText_show(Arm_BalasUI[p], false, cam)
    call s__UIText_show(Bat_UI[p], shown, cam)
    call s__UIText_show(Arm_NombreUI[p], shown, cam)
    call s__UIText_show(Dash_CargaUI[p], shown, cam)
    if not shown then
        return
    endif
    call Dash_Hud(p)
    call Bat_Hud(p, cam)
    if Rush_Modo and c != 5 then
        set n = R2I(Sob_Calor[i] * 20. + 0.5)
        set clave = ((c * 8 + Arm_Tier[i]) * 32 + n) * 2
        if Sob_Bloq[i] then
            set clave = clave + 1
        endif
    else
        set clave = - ((c * 8 + Arm_Tier[i]) * 1000000 + Arm_Clip[i] * 1000 + Arm_Rva[i]) - 1
        if Arm_Fin[p] > 0 then
            set clave = - 2000000000 + R2I((Arm_Fin[p] - TimerGetElapsed(s__RapidPair_clock)) * 10.)
        endif
    endif
    if clave == Arm_Clave[p] then
        return
    endif
    set Arm_Clave[p] = clave
    set s = Cat_Uno[c] + " " + Arm_TierTexto(Arm_Tier[i])
    if c == 5 then
        set s = s
    elseif Rush_Modo then
        if Sob_Bloq[i] then
            set s = s + "  " + Arm_Barras(n, 20, "|cffff3c28")
        else
            set s = s + "  " + Arm_Barras(n, 20, "|cffffd250")
        endif
    elseif Arm_Fin[p] > 0 then
        set s = s + "  Recargando " + R2SW(RMaxBJ(0., Arm_Fin[p] - TimerGetElapsed(s__RapidPair_clock)), 1, 1)
    else
        set s = s + "  " + I2S(Arm_Clip[i]) + "/" + I2S(Arm_Rva[i])
    endif
    call Arm_TextoX(Arm_NombreUI[p], s, 0.015, 40., 58.)
endfunction''')
funcion('Dash_Hud', '''
function Dash_Hud takes integer p returns nothing
    local integer n = Dash_Max(p) - Dash_Gastadas[p]
    local integer clave = n * 1000 + R2I(Dash_Rec[p] * 10. + 0.999)
    local string s
    if Dash_Gastadas[p] <= 0 then
        set clave = n * 1000
    endif
    if clave == Dash_Clave[p] then
        return
    endif
    set Dash_Clave[p] = clave
    // v32e: dash en texto (sin icono).
    if n <= 0 then
        set s = "|cff8c8c8cDash x0|r"
    else
        set s = "Dash |cff80e0ffx" + I2S(n) + "|r"
    endif
    if Dash_Gastadas[p] > 0 then
        set s = s + "  |cffb0b0b0" + R2SW(RMaxBJ(0., Dash_Rec[p]), 1, 1) + " s|r"
    endif
    call Arm_TextoX(Dash_CargaUI[p], s, 0.012, 40., 86.)
endfunction''')
funcion('Bat_Hud', '''
function Bat_Hud takes integer p, integer cam returns nothing
    local integer pct = Bat_Pct(p)
    local integer modo = 0
    local integer clave
    local boolean rojo = pct <= 10
    local string s
    if not Bat_Limitada[p] then
        set modo = 2
        set rojo = false
        if Luz_Jefe then
            set modo = 1
            set rojo = Bat_T[p] <= 10.
        endif
    endif
    set clave = modo * 1000000 + pct * 1000 + Bat_Cargas[p]
    if rojo then
        set clave = - clave - 1
    endif
    if clave == Bat_Visto[p] then
        return
    endif
    set Bat_Visto[p] = clave
    // v32e: luz en texto con palitos (sin barra).
    if modo == 2 then
        set s = "Luz |cffffd250ilimitada|r"
    elseif rojo then
        set s = "Luz " + I2S(pct) + "%  " + Arm_Barras((pct + 5) / 10, 10, "|cffff3c28")
    else
        set s = "Luz " + I2S(pct) + "%  " + Arm_Barras((pct + 5) / 10, 10, "|cffffd250")
    endif
    call Arm_TextoX(Bat_UI[p], s, 0.012, 40., 110.)
endfunction''')

# --- Jefes: sin barra, icono ni nombre; vida en texto bajo la wave.
funcion('JefeBarra_Poner', '''
function JefeBarra_Poner takes integer p, integer cam returns nothing
    local integer pct = 0
    local integer pb = 0
    local string label
    local boolean vis
    if JefeBarra_Pieza[p] == null then
        return
    endif
    // v32e: sin barras, iconos ni nombres de jefe; su vida en texto bajo la wave.
    call Hud_Ver(JefeBarra_Pieza[p], false)
    call Hud_Ver(JefeBarra_Nombre[p], false)
    if JefeBarra_PiezaB[p] != null then
        call Hud_Ver(JefeBarra_PiezaB[p], false)
        call Hud_Ver(JefeBarra_NombreB[p], false)
        call s__UIText_show(JefeBarra_TxB[p], false, cam)
    endif
    set vis = HealthBars__Visible and not Shop_Open[p] and JefeBarra_Estado == 2 and JefeBarra_Visto
    if vis then
        if Jefe_UVivo(DevJefe) then
            set pct = HealthBars__Percent(DevJefe)
        endif
        set label = "|cffff6060Jefe|r " + I2S(pct) + "%"
        if JefeBarra_PiezaB[p] != null then
            if Jefe_UVivo(DevJefeB) then
                set pb = HealthBars__Percent(DevJefeB)
            endif
            set label = "|cffff6060Jefes|r " + I2S(pct) + "%  " + I2S(pb) + "%"
        endif
        if label != JefeBarra_Txt[p] then
            set JefeBarra_Txt[p] = label
            call JefeTx_Texto(HealthBars__EnemyValues[p], s__UIText_text[HealthBars__EnemyValues[p]], label, 0.015)
            call s__UIText_setPosition(HealthBars__EnemyValues[p], (1890. - I2R(StringLength(label) - 10) * 0.015 * 470. - 960.) / 728., (420. - 128.) / 390.)
        endif
    endif
    call s__UIText_show(HealthBars__EnemyValues[p], vis, cam)
endfunction''')
cambia('''        if JefeBarra_Estado != 0 then
            set xr = 1545.
        endif
''', '''        // v32e: sin barras de jefe, la wave se queda en su esquina.
''')

# --- Rachas sólo con texto.
cambia('''        call Hud_Ver(Racha_Caja[v], vis)
        call Hud_Ver(Racha_Marco[v], vis)''', '''        // v32e: rachas sólo con texto (sin caja, marco ni icono).
        call Hud_Ver(Racha_Caja[v], false)
        call Hud_Ver(Racha_Marco[v], false)''')
cambia('''                call ShowUnit(Racha_Cara[v * 2], true)
                call Racha_Foto(Racha_Cara[v * 2], 46., 46., Racha_CIco[k])
''', '')
for l in ('            call HealthBars__Place(Racha_Caja[v] , cam , cx , y , 400. + d)\n',
          '            call HealthBars__Place(Racha_Cara[v * 2] , cam , cx + 170.6 , y , 398. + d - 14. * I2R(ModuloInteger(Racha_CHueco[k], 2)))\n',
          '            call HealthBars__Place(Racha_Marco[v] , cam , cx + 170.6 , y , 390. + d - 14. * I2R(ModuloInteger(Racha_CHueco[k], 2)))\n'):
    cambia(l, '')

# --- Indicadores: uno, el objetivo más cercano fuera de pantalla.
funcion('Res_Poner', '''
function Res_XY takes integer i returns nothing
    set Mis_PX = Obj_X[i]
    set Mis_PY = Obj_Y[i]
    if Obj_U[i] != null then
        set Mis_PX = GetUnitX(Obj_U[i])
        set Mis_PY = GetUnitY(Obj_U[i])
    endif
endfunction

// v32e: un solo localizador: el objetivo más cercano al héroe que no se ve; si el más cercano está en pantalla
// pasa al siguiente. Margen (×0,7 en distancia²) para no saltar entre dos casi a la misma distancia.
function Res_Poner takes integer p, integer cam returns nothing
    local integer i
    local integer b = -1
    local integer t = 0
    local real hx = GetUnitX(Game_Hero[p])
    local real hy = GetUnitY(Game_Hero[p])
    local real d
    local real bd = 0.
    local boolean array ex
    local boolean ok = false
    local unit u
    if Obj_Ico[p * 6] == null then
        return
    endif
    if ( Mis_Tipo == 1 or Mis_Tipo == 4 or Mis_Tipo == 5 or Mis_Tipo == 6 ) and Mis_Estado == 0 and Ronda_Activa and HealthBars__Visible and Game_On[p] and not Shop_Open[p] and not Cua_Open[p] and Punt_T < 0. then
        loop
            exitwhen ok or t >= 4
            set b = -1
            set i = 0
            loop
                exitwhen i >= Obj_N
                if Obj_On[i] and not ex[i] then
                    call Res_XY(i)
                    set d = (Mis_PX - hx) * (Mis_PX - hx) + (Mis_PY - hy) * (Mis_PY - hy)
                    if i == Res_Sel[p] then
                        set d = d * 0.7
                    endif
                    if b < 0 or d < bd then
                        set b = i
                        set bd = d
                    endif
                endif
                set i = i + 1
            endloop
            exitwhen b < 0
            call Res_XY(b)
            call Mis_Proy(cam, Mis_PX, Mis_PY)
            if Mis_Fuera then
                set ok = true
            else
                set ex[b] = true
            endif
            set t = t + 1
        endloop
    endif
    set u = Obj_Ico[p * 6]
    if ok then
        set Res_Sel[p] = b
        call HealthBars__Place(u, cam, Mis_PX, Mis_PY, 330.)
        call HealthBars__Place(Obj_Esf[p * 6], cam, Mis_PX, Mis_PY, 331.)
        if IsUnitHidden(u) then
            call ShowUnit(u, true)
            call ShowUnit(Obj_Esf[p * 6], true)
            call SetUnitAnimation(Obj_Esf[p * 6], "birth")
            call QueueUnitAnimation(Obj_Esf[p * 6], "stand")
        endif
        if Obj_IcoK[p * 6] != Obj_IcoTex[p] then
            set Obj_IcoK[p * 6] = Obj_IcoTex[p]
            call UserInterface_ApplySkin(u, Obj_IcoTex[p])
        endif
    else
        set Res_Sel[p] = -1
        if not IsUnitHidden(u) then
            call ShowUnit(u, false)
            call ShowUnit(Obj_Esf[p * 6], false)
        endif
    endif
    set i = 1
    loop
        exitwhen i > 4
        if not IsUnitHidden(Obj_Ico[p * 6 + i]) then
            call ShowUnit(Obj_Ico[p * 6 + i], false)
            call ShowUnit(Obj_Esf[p * 6 + i], false)
        endif
        set i = i + 1
    endloop
    set u = null
endfunction''')
funcion('Mst_Poner', '''
// v32e: un solo localizador de muestras Evo: la más cercana que no se ve (mismo criterio que Res_Poner).
function Mst_Poner takes integer p, integer cam returns nothing
    local integer i
    local integer b = -1
    local integer t = 0
    local integer a8 = 0
    local real hx = GetUnitX(Game_Hero[p])
    local real hy = GetUnitY(Game_Hero[p])
    local real d
    local real bd = 0.
    local boolean array ex
    local boolean ok = false
    local unit u
    if Mue_Ico[p * 6] == null then
        return
    endif
    if GetLocalPlayer() == Player(p) then
        set a8 = 255
    endif
    if Bolsa_N > 0 and Ronda_Activa and HealthBars__Visible and Game_On[p] and GetUnitTypeId(Game_Hero[p]) != 0 and not Shop_Open[p] and not Cua_Open[p] and Punt_T < 0. then
        loop
            exitwhen ok or t >= 4
            set b = -1
            set i = 0
            loop
                exitwhen i >= Bolsa_N
                if Bolsa_U[i] != null and Bolsa_K[i] >= 0 and not ex[i] then
                    set d = (GetUnitX(Bolsa_U[i]) - hx) * (GetUnitX(Bolsa_U[i]) - hx) + (GetUnitY(Bolsa_U[i]) - hy) * (GetUnitY(Bolsa_U[i]) - hy)
                    if i == Mst_Sel[p] then
                        set d = d * 0.7
                    endif
                    if b < 0 or d < bd then
                        set b = i
                        set bd = d
                    endif
                endif
                set i = i + 1
            endloop
            exitwhen b < 0
            call Mis_Proy(cam, GetUnitX(Bolsa_U[b]), GetUnitY(Bolsa_U[b]))
            if Mis_Fuera then
                set ok = true
            else
                set ex[b] = true
            endif
            set t = t + 1
        endloop
    endif
    set u = Mue_Ico[p * 6]
    if ok then
        set Mst_Sel[p] = b
        if Mue_IcoK[p * 6] != Bolsa_K[b] then
            set Mue_IcoK[p * 6] = Bolsa_K[b]
            if Bolsa_K[b] == 1 then
                call Ico_Skin(u, 'DMBA')
                call SetUnitVertexColor(Mue_Esf[p * 6], 120, 255, 120, a8)
            else
                call Ico_Skin(u, 'DMB9')
                call SetUnitVertexColor(Mue_Esf[p * 6], 120, 180, 255, a8)
            endif
        endif
        call HealthBars__Place(u, cam, Mis_PX, Mis_PY, 330.)
        call HealthBars__Place(Mue_Esf[p * 6], cam, Mis_PX, Mis_PY, 331.)
        if IsUnitHidden(u) then
            call ShowUnit(u, true)
            call ShowUnit(Mue_Esf[p * 6], true)
            call SetUnitAnimation(Mue_Esf[p * 6], "birth")
            call QueueUnitAnimation(Mue_Esf[p * 6], "stand")
        endif
    else
        set Mst_Sel[p] = -1
        if not IsUnitHidden(u) then
            call ShowUnit(u, false)
            call ShowUnit(Mue_Esf[p * 6], false)
        endif
    endif
    set i = 1
    loop
        exitwhen i > 4
        if not IsUnitHidden(Mue_Ico[p * 6 + i]) then
            call ShowUnit(Mue_Ico[p * 6 + i], false)
            call ShowUnit(Mue_Esf[p * 6 + i], false)
        endif
        set i = i + 1
    endloop
    set u = null
endfunction''')

# --- 4 mejoras de enemigo: una por grupo.
cambia('''    call Evo_Elegir(0, 6, 2)
    call Evo_Elegir(6, 5, 2)
    call Evo_Elegir(11, 7, 2)
    call Evo_ElegirC()''', '''    // v32e: 4 cartas, una por grupo (Leon: se leen mejor).
    call Evo_Elegir(0, 6, 1)
    call Evo_Elegir(6, 5, 1)
    call Evo_Elegir(11, 7, 1)
    set Evo_Carta[Evo_N] = GetRandomInt(18, 40)
    set Evo_N = Evo_N + 1''')
open(sys.argv[2], 'w', encoding='latin-1', newline='').write(src)
print('v32e ok')
