#!/usr/bin/env python3
"""v32c (05/12/2026): rework de interfaz, paso 3 (informe de Codex fuera de la interfaz). Sobre v32b.
- Barras de enemigos: sólo se mueve el modelo que corresponde (común/élite o jefe); el alfa se aplica sólo al cambiar
  (caché local, sólo visual).
- Arm_Latido: salta jugadores sin partida ni efecto de recarga.
- Mis_Tic2 (zona): fuera la búsqueda de enemigos que sólo se hacía con un héroe dentro y no se usaba.
- Lob_PasoEstampida: una búsqueda por paso alrededor del anillo en lugar de una por lobo; mismo filtro y mismo radio
  por lobo, mismo conjunto de mordidos.
Uso: v32c.py ENTRADA.j SALIDA.j
"""
import sys
src = open(sys.argv[1], encoding='latin-1').read()
def cambia(v, n, veces=1):
    global src
    assert src.count(v) == veces, (src.count(v), v[:120])
    src = src.replace(v, n)
src = src.replace('globals\n', 'globals\n    // v32c\n    integer array BarA_U\n    integer array BarA_J\n', 1)

# Barras.
cambia('''function Barras_Poner takes unit b, unit u, real z, boolean ver returns nothing
''', '''// v32c: alfa de una barra de enemigo sólo al cambiar (c = alfa + 1 guardado; 0 = sin saber).
function Barras_Alfa takes unit b, integer c, boolean ver returns integer
    local integer a = 0
    if ver and not UI_OffLocal then
        set a = 255
    endif
    if c != a + 1 then
        call SetUnitVertexColor(b, 255, 255, 255, a)
    endif
    return a + 1
endfunction

function Barras_Poner takes unit b, unit u, real z, boolean ver returns nothing
''')
cambia('''                call Barras_Poner(Barras_BU[i], u, z, n < 202 and Barras_Visible(u))
                call Barras_Poner(Barras_BJ[i], u, z, n >= 202 and Barras_Visible(u))''', '''                // v32c: sólo se mueve el modelo que se ve; el otro queda transparente.
                if n >= 202 then
                    call SetUnitX(Barras_BJ[i], GetUnitX(u))
                    call SetUnitY(Barras_BJ[i], GetUnitY(u))
                    call SetUnitFlyHeight(Barras_BJ[i], z, 0.)
                    set BarA_J[i] = Barras_Alfa(Barras_BJ[i], BarA_J[i], Barras_Visible(u))
                    set BarA_U[i] = Barras_Alfa(Barras_BU[i], BarA_U[i], false)
                else
                    call SetUnitX(Barras_BU[i], GetUnitX(u))
                    call SetUnitY(Barras_BU[i], GetUnitY(u))
                    call SetUnitFlyHeight(Barras_BU[i], z, 0.)
                    set BarA_U[i] = Barras_Alfa(Barras_BU[i], BarA_U[i], Barras_Visible(u))
                    set BarA_J[i] = Barras_Alfa(Barras_BJ[i], BarA_J[i], false)
                endif''')
cambia('''    if Barras_BU[i] != null then
        call SetUnitVertexColor(Barras_BU[i], 255, 255, 255, 0)
        call SetUnitVertexColor(Barras_BJ[i], 255, 255, 255, 0)
    endif''', '''    if Barras_BU[i] != null then
        call SetUnitVertexColor(Barras_BU[i], 255, 255, 255, 0)
        call SetUnitVertexColor(Barras_BJ[i], 255, 255, 255, 0)
        set BarA_U[i] = 1
        set BarA_J[i] = 1
    endif''')

# Arm_Latido: jugadores ausentes.
cambia('''            if Rush_Modo then
                set c=0''', '''            // v32c: sin partida ni efecto de recarga no hay nada que hacer.
            if Game_On[p] or Arm_CadFx[p] != null or Arm_Fin[p] > 0. then
            if Rush_Modo then
                set c=0''')
cambia('''            elseif Arm_CadFx[p] != null then
                call DestroyEffect(Arm_CadFx[p])
                set Arm_CadFx[p]=null
            endif
            set p=p + 1
        endloop
    endfunction''', '''            elseif Arm_CadFx[p] != null then
                call DestroyEffect(Arm_CadFx[p])
                set Arm_CadFx[p]=null
            endif
            endif
            set p=p + 1
        endloop
    endfunction''')

# Mis_Tic2: búsqueda sin uso.
cambia('''                set enemigo = false
                if dentro then
                    call GroupEnumUnitsInRange(Mis_G, Obj_X[i], Obj_Y[i], 300., null)
                    loop
                        set e = FirstOfGroup(Mis_G)
                        exitwhen e == null
                        call GroupRemoveUnit(Mis_G, e)
                        set k = GetPlayerId(GetOwningPlayer(e))
                        if k >= WAVE_DEFAULT_OWNER_MIN and k <= WAVE_DEFAULT_OWNER_MAX and UnitAlive(e) then
                            set enemigo = true
                        endif
                    endloop
                endif''', '''                // v32c: la búsqueda de enemigos sólo corría con un héroe dentro, y ahí no se usa.
                set enemigo = false''')

# Estampida de Lob.
cambia('''    call GroupClear(Lob_GS)
    loop
        exitwhen j >= n
        set a = Ink_S[i] + 6.2832 * I2R(j) / I2R(n)
        set x = Lob_CX(Ink_X2[i] + e * Cos(a))
        set y = Lob_CY(Ink_Y2[i] + e * Sin(a))
        call SetUnitX(Ink_SU[i * 16 + j], x)
        call SetUnitY(Ink_SU[i * 16 + j], y)
        if ModuloInteger(k, 2) == 0 then
            call Ink_Tocan(p, x, y, 300. * Ink_AFac[i])
            loop
                set u = FirstOfGroup(Ink_Grupo)
                exitwhen u == null
                call GroupRemoveUnit(Ink_Grupo, u)
                if not IsUnitInGroup(u, Ink_G[i]) then
                    call GroupAddUnit(Ink_G[i], u)
                    call GroupAddUnit(Lob_GS, u)
                endif
            endloop
        endif
        set j = j + 1
    endloop''', '''    call GroupClear(Lob_GS)
    loop
        exitwhen j >= n
        set a = Ink_S[i] + 6.2832 * I2R(j) / I2R(n)
        set x = Lob_CX(Ink_X2[i] + e * Cos(a))
        set y = Lob_CY(Ink_Y2[i] + e * Sin(a))
        call SetUnitX(Ink_SU[i * 16 + j], x)
        call SetUnitY(Ink_SU[i * 16 + j], y)
        set Lob_EX[j] = x
        set Lob_EY[j] = y
        set j = j + 1
    endloop
    // v32c: una búsqueda alrededor del anillo (centro recortado igual que los lobos: ninguno queda más lejos que e) y la
    // prueba de cada lobo sobre los candidatos; antes, una búsqueda por lobo.
    if ModuloInteger(k, 2) == 0 then
        call Lob_EstTocan(i, p, n, e, 300. * Ink_AFac[i])
    endif''')
cambia('function Lob_PasoEstampida takes integer i returns boolean\n', '''function Lob_EstTocan takes integer i, integer p, integer n, real e, real r returns nothing
    local unit src = Cop_Fuente(p)
    local player o = Player(p)
    local boolean antes = s__GroundCollision_shaped
    local unit u
    local integer j
    local real dx
    local real dy
    if Cop_Enum == null then
        set Cop_Enum = CreateGroup()
    endif
    set s__GroundCollision_shaped = true
    call GroupEnumUnitsInRange(Cop_Enum, Lob_CX(Ink_X2[i]), Lob_CY(Ink_Y2[i]), e + r + 128., null)
    loop
        set u = FirstOfGroup(Cop_Enum)
        exitwhen u == null
        call GroupRemoveUnit(Cop_Enum, u)
        if not IsUnitInGroup(u, Ink_G[i]) and s__GroundCollision_isTarget(u, src, o) then
            set j = 0
            loop
                exitwhen j >= n
                if s__GroundCollision_touches(u, Lob_EX[j], Lob_EY[j], r) then
                    call GroupAddUnit(Ink_G[i], u)
                    call GroupAddUnit(Lob_GS, u)
                    set j = n
                endif
                set j = j + 1
            endloop
        endif
    endloop
    set s__GroundCollision_shaped = antes
    set src = null
    set o = null
endfunction

function Lob_PasoEstampida takes integer i returns boolean
''')
src = src.replace('globals\n', 'globals\n    real array Lob_EX\n    real array Lob_EY\n', 1)
open(sys.argv[2], 'w', encoding='latin-1', newline='').write(src)
print('v32c ok')
