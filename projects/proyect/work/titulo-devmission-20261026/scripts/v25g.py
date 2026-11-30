#!/usr/bin/env python3
"""v25g (26/11/2026), sobre el j de v25f: Rush Mode, fases 2, 3 y 4.

Pedido de Leon del 26/11 (plan Proyect/docs/planes/devmission-rush-mode.md):
- Fase 2. Al abrir la tienda en Rush, cuatro pantallas antes de las cartas (Cua_Modo 5): mejoras del jefe, de las
  élites, de los comunes y del jugador, cada una con todas sus mejoras y su texto, y "Entendido" abajo en el centro
  (trackable 51, el botón de compra del medio que ya no se usa). Esc cierra la tienda; al volver se sigue donde quedó.
- Fase 3. Tienda Rush: 3 selecciones de Armas y 3 de Habilidades por mapa (+1 de cada al MVP), manos de 5 cartas:
  Potencia (151, daño de un arma tuya), Cargador extra (152, cargador y reserva, +1 bala mínimo; no cuerpo a cuerpo),
  Poder (153, daño de una técnica tuya) y Amplitud (154, área de una técnica tuya). Acumulables sin tope, T1..T7 por
  suerte (Her_TiraCalBruto: suerte, Trébol y estrellas de la oleada): +2, 4, 6, 8, 10, 12 y 14 %.
  Botones de comprar pulls en gris y sin efecto. El premio del jefe (v25d) no se da en Rush.
  Arma nueva al azar al cerrar el mapa, ya al tier del mapa.
- Fase 4. Mejoras del jugador automáticas por mapa (Vitalidad, Zancada, Regeneración, Defensa, Vampirismo, Segundo
  aliento y Trébol): nivel N al cerrar el mapa N, hasta 7. Técnicas con tiers hasta T7 (Tec_Curva[7] 1,25); las que
  no tienen tiers suben de nivel Rush (+30 % de daño por nivel donde el daño pasa por Gk_TDano o Tec_FacAb).
Cobertura de técnicas: el daño extra pasa por Gk_TDano y Tec_FacAb; el área por Fz_Area y Cop_Area. Las técnicas
GUI de D.O.N con su propio GroupEnumUnitsInRange no cambian de área.
Uso: v25g.py ENTRADA.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


def antes(ancla, nuevo):
    """Inserta nuevo justo antes de ancla (única)."""
    cambia(ancla, nuevo + ancla)


# --- Globales ---
cambia('boolean Rush_Modo = true\n', '''boolean Rush_Modo = true
// v25g Rush: bonificaciones de técnicas (p * 200 + x), nivel Rush de las técnicas sin tiers, MVP de la oleada,
// pantallas informativas, arma nueva (categoría + 1), bonificaciones de armas (p * 7 + e), niveles de mejoras.
real array Rush_TDano
real array Rush_TArea
integer array Rush_TNiv
boolean array Rush_MVP
boolean array Info_Visto
integer array Info_Paso
string array Info_E
integer array Info_EL
integer Info_N = 0
integer array Rush_ArmNueva
real array Rush_ADano
real array Rush_ACart
integer array Rush_HerQ
real Cop_AFac = 1.
real array Cop_AMul
''')

# --- Fase 4: técnicas hasta T7 ---
cambia('    set Tec_Curva[6] = 1.\n', '''    set Tec_Curva[6] = 1.
    // v25g Rush: T7 (el último salto, +0,25).
    set Tec_Curva[7] = 1.25
''')
n6 = src.count('IMinBJ(6, IMaxBJ(1, Tec_Niv') + src.count('IMinBJ(6,IMaxBJ(1,Tec_Niv')
assert n6 == 10, n6
src = src.replace('IMinBJ(6, IMaxBJ(1, Tec_Niv', 'IMinBJ(7, IMaxBJ(1, Tec_Niv').replace('IMinBJ(6,IMaxBJ(1,Tec_Niv', 'IMinBJ(7,IMaxBJ(1,Tec_Niv')

# --- Daño y área de las técnicas ---
antes('function Gk_TDano takes unit u, integer x, real total returns real\n', '''// v25g Rush: factor de daño de la técnica x de p: cartas Poder y nivel Rush de las técnicas sin tiers.
function Rush_Fac takes integer p, integer x returns real
    local integer k = p * 200 + x
    return (1. + Rush_TDano[k]) * (1. + 0.3 * IMaxBJ(0, Rush_TNiv[k] - 1))
endfunction

''')
cambia('        return total * Tec_Curva[t] * (1. + Frm_DANO * I2R(Frm_Nivel(p)))\n',
       '        return total * Tec_Curva[t] * (1. + Frm_DANO * I2R(Frm_Nivel(p))) * Rush_Fac(p, x)\n')
cambia('''function Tec_FacAb takes integer p, integer a returns real
    local integer x = 63
''', '''function Tec_FacAb takes integer p, integer a returns real
    local integer x = 63
    // v25g Rush: también deja el factor de área de la técnica (Cop_AFac), que la copia guarda con el de daño.
    set Cop_AFac = 1.
''')
cambia('''        if Tec_Puente[x] == a then
            if Tec_T6[x] > 0. and Tec_Base[x] > 0. then
                return Tec_T6[x] / Tec_Base[x] * Tec_Curva[IMinBJ(7, IMaxBJ(1, Tec_Niv[p * 200 + x]))]
            endif
            return 1. + 0.3 * IMaxBJ(0, Tec_Niv[p * 200 + x] - 1)''', '''        if Tec_Puente[x] == a then
            set Cop_AFac = 1. + Rush_TArea[p * 200 + x]
            if Tec_T6[x] > 0. and Tec_Base[x] > 0. then
                return Tec_T6[x] / Tec_Base[x] * Tec_Curva[IMinBJ(7, IMaxBJ(1, Tec_Niv[p * 200 + x]))] * Rush_Fac(p, x)
            endif
            return (1. + 0.3 * IMaxBJ(0, Tec_Niv[p * 200 + x] - 1)) * Rush_Fac(p, x)''')
cambia('    set Cop_Mul[i] = Cop_Fac\n', '    set Cop_Mul[i] = Cop_Fac\n    set Cop_AMul[i] = Cop_AFac\n')
cambia('            set Cop_Fac = Cop_Mul[i]\n', '            set Cop_Fac = Cop_Mul[i]\n            set Cop_AFac = Cop_AMul[i]\n')
n1 = len(re.findall(r'\n([ \t]*)set Cop_Fac = 1\.\n', src))
assert n1 >= 3, n1
src = re.sub(r'\n([ \t]*)set Cop_Fac = 1\.\n', r'\n\1set Cop_Fac = 1.\n\1set Cop_AFac = 1.\n', src)
cambia('''    if Cop_oSeg then
        set dx = Cop_oX2 - x
''', '''    // v25g Rush: área de la técnica (cartas Amplitud).
    set r = r * Cop_AFac
    set er = r
    if Cop_oSeg then
        set dx = Cop_oX2 - x
''')
cambia('''function Fz_Area takes unit src, real x, real y, real r, real d, group no, integer s, integer tec returns nothing
    local group g = CreateGroup()
    local unit u
    if src == null or GetUnitTypeId(src) == 0 then
        call DestroyGroup(g)
        set g = null
        return
    endif
''', '''function Fz_Area takes unit src, real x, real y, real r, real d, group no, integer s, integer tec returns nothing
    local group g = CreateGroup()
    local unit u
    if src == null or GetUnitTypeId(src) == 0 then
        call DestroyGroup(g)
        set g = null
        return
    endif
    // v25g Rush: área de la técnica tec (cartas Amplitud).
    if tec >= 40 and tec < 200 and GetPlayerId(GetOwningPlayer(src)) < 12 then
        set r = r * (1. + Rush_TArea[GetPlayerId(GetOwningPlayer(src)) * 200 + tec])
    endif
''')

# --- Fase 3: cartas de la tienda Rush ---
cambia('''    set Cua_Tex[108] = 'DC04'
''', '''    set Cua_Tex[108] = 'DC04'
    // v25g Rush: bonificaciones infinitas de la tienda (el icono es el de la categoría o el de la técnica).
    set Cua_Nom[151] = "Potencia"
    set Cua_Nom[152] = "Cargador extra"
    set Cua_Nom[153] = "Poder"
    set Cua_Nom[154] = "Amplitud"
    set Cua_Tex[151] = 'DC04'
    set Cua_Tex[152] = 'DC04'
    set Cua_Tex[153] = 'DC04'
    set Cua_Tex[154] = 'DC04'
''')

antes('function Her_Cartas takes integer p, integer k, boolean garantia returns nothing\n', '''// v25g Rush: mano de 5 cartas de Habilidades en k: Poder (153) o Amplitud (154) de una técnica aprendida, T1..T7.
function Rush_TecCartas takes integer p, integer k returns nothing
    local integer array l
    local integer n = 0
    local integer i = 0
    local integer x
    local integer r = Pj_Fila(GetUnitTypeId(Game_Hero[p]))
    if r >= 0 then
        set x = Pj_TecA[r]
        loop
            exitwhen x >= Pj_TecA[r] + Pj_TecN[r]
            // 58 es la otra cara de 59 (Naruto): una sola carta.
            if Tec_Niv[p * 200 + x] > 0 and x != 58 then
                set l[n] = x
                set n = n + 1
            endif
            set x = x + 1
        endloop
    endif
    loop
        exitwhen i > 4
        set Cua_HCand[k + i] = 153
        if GetRandomInt(1, 100) <= 50 then
            set Cua_HCand[k + i] = 154
        endif
        set Her_Tipo[k + i] = -1
        if n > 0 then
            set Her_Tipo[k + i] = l[GetRandomInt(0, n - 1)]
        endif
        set Her_Cal[k + i] = Her_TiraCalBruto(p)
        set i = i + 1
    endloop
endfunction

// v25g Rush: mano de 5 cartas de Armas: Potencia (151) o Cargador extra (152, no cuerpo a cuerpo) de un arma que
// tiene, T1..T7 por suerte.
function Rush_ArmCartas takes integer p returns nothing
    local integer array l
    local integer n = 0
    local integer c = 0
    local integer i = 0
    local integer k
    set ArmC_Esp[p] = false
    loop
        exitwhen c > 6
        if Arm_Tier[p * 7 + c] > 0 then
            set l[n] = c
            set n = n + 1
        endif
        set c = c + 1
    endloop
    loop
        exitwhen i > 4
        set k = p * 50 + 45 + i
        set Cua_HCand[k] = 151
        set Her_Tipo[k] = -1
        if n > 0 then
            set c = l[GetRandomInt(0, n - 1)]
            set Her_Tipo[k] = c
            if c != 5 and GetRandomInt(1, 100) <= 50 then
                set Cua_HCand[k] = 152
            endif
        endif
        set Her_Cal[k] = Her_TiraCalBruto(p)
        set i = i + 1
    endloop
    set Cop_Log = "rush armas j" + I2S(p) + ": " + I2S(Cua_HCand[p * 50 + 45]) + "/" + I2S(Her_Tipo[p * 50 + 45]) + "/T" + I2S(Her_Cal[p * 50 + 45] + 1) + " " + I2S(Cua_HCand[p * 50 + 46]) + "/" + I2S(Her_Tipo[p * 50 + 46]) + "/T" + I2S(Her_Cal[p * 50 + 46] + 1) + " quedan " + I2S(ArmC_Quedan[p])
    call ExecuteFunc("Cop_Anotar")
endfunction

''')
cambia('''function Her_Cartas takes integer p, integer k, boolean garantia returns nothing
    local integer i = 0
    local integer j
    local integer x
    local boolean rep
''', '''function Her_Cartas takes integer p, integer k, boolean garantia returns nothing
    local integer i = 0
    local integer j
    local integer x
    local boolean rep
    if Rush_Modo then
        call Rush_TecCartas(p, k)
        return
    endif
''')
cambia('''    local boolean alta = Her_Alta
    call Her_Cartas(p, k, false)
''', '''    local boolean alta = Her_Alta
    if Rush_Modo then
        call Rush_TecCartas(p, k)
        return
    endif
    call Her_Cartas(p, k, false)
''')
cambia('''function Rara_Poner takes integer p, integer k, integer minq returns nothing
    local integer x = Rara_Carta(p)
''', '''function Rara_Poner takes integer p, integer k, integer minq returns nothing
    local integer x = Rara_Carta(p)
    if Rush_Modo then
        return
    endif
''')
cambia('''function ArmC_Cartas takes integer p returns nothing
    local integer array lx
    local integer array lt
    local integer array u
    local integer array w
    local integer n = 0
    local integer nu = 0
    local integer nw = 0
    local integer i = 0
    local integer j
    local integer c = 0
    local integer t
    local integer su = -1
    local integer sw = -1
    local integer x
''', '''function ArmC_Cartas takes integer p returns nothing
    local integer array lx
    local integer array lt
    local integer array u
    local integer array w
    local integer n = 0
    local integer nu = 0
    local integer nw = 0
    local integer i = 0
    local integer j
    local integer c = 0
    local integer t
    local integer su = -1
    local integer sw = -1
    local integer x
    if Rush_Modo then
        call Rush_ArmCartas(p)
        return
    endif
''')

# Efecto de las cartas (código común, desde el clic sincronizado).
antes('function Car_HerAplicar takes integer p, integer x, integer v returns nothing\n', '''// v25g Rush: efecto de la carta x (151-154) de calidad q sobre el arma e o la técnica e de p: +2 % por tier.
function Rush_Efecto takes integer p, integer x, integer e, integer q returns nothing
    local real f = 0.02 * I2R(q + 1)
    local integer i
    if x == 153 or x == 154 then
        if e >= 40 and e < 200 then
            if x == 153 then
                set Rush_TDano[p * 200 + e] = Rush_TDano[p * 200 + e] + f
            else
                set Rush_TArea[p * 200 + e] = Rush_TArea[p * 200 + e] + f
            endif
        endif
    elseif e >= 0 and e <= 6 then
        set i = p * 7 + e
        if x == 151 then
            set Arm_Calibre[i] = Arm_Calibre[i] + f
            set Rush_ADano[i] = Rush_ADano[i] + f
        else
            set Arm_BMag[i] = Arm_BMag[i] + f
            set Arm_BRes[i] = Arm_BRes[i] + f
            set Arm_NMag[i] = Arm_NMag[i] + 1
            set Rush_ACart[i] = Rush_ACart[i] + f
            if Arm_Tier[i] > 0 then
                set Arm_Clip[i] = Arm_MagJ(p, e * 7 + Arm_Tier[i] - 1)
                set Arm_Rva[i] = Arm_ResJ(p, e * 7 + Arm_Tier[i] - 1)
            endif
        endif
    endif
    set Cop_Log = "rush carta j" + I2S(p) + " x" + I2S(x) + " e" + I2S(e) + " T" + I2S(q + 1) + " +" + I2S(2 * (q + 1)) + "%"
    call ExecuteFunc("Cop_Anotar")
endfunction

''')
cambia('''    local real hp
    call Car_Contar(p, x, Her_TipoSel)
''', '''    local real hp
    if x >= 151 and x <= 154 then
        call Rush_Efecto(p, x, Her_TipoSel, q)
        set u = null
        return
    endif
    call Car_Contar(p, x, Her_TipoSel)
''')
cambia('''function ArmC_Efecto takes integer p, integer x, integer e, integer q returns nothing
    if x == 86 or x == 87 then''', '''function ArmC_Efecto takes integer p, integer x, integer e, integer q returns nothing
    if x >= 151 and x <= 154 then
        call Rush_Efecto(p, x, e, q)
        return
    endif
    if x == 86 or x == 87 then''')
cambia('''function Pan_Registrar takes integer p, integer x, integer q returns nothing
    local integer i = Pan_HN[p]
    local real cx = Title_CX
''', '''function Pan_Registrar takes integer p, integer x, integer q returns nothing
    local integer i = Pan_HN[p]
    local real cx = Title_CX
    // v25g Rush: las bonificaciones se ven en la pantalla del jugador, no en el panel.
    if x >= 151 and x <= 154 then
        return
    endif
''')

# Textos e iconos de las cartas.
antes('function Her_Nombre takes integer p, integer c returns string\n', '''// v25g Rush: descripción de las cartas 151-154 (arma o técnica e, calidad q).
function Rush_CarDes takes integer p, integer x, integer e, integer q returns string
    local integer v = 2 * (q + 1)
    local string n = "?"
    if x == 151 or x == 152 then
        if e >= 0 and e <= 6 then
            set n = Arm_Nombre[e * 7 + IMaxBJ(1, Arm_Tier[p * 7 + e]) - 1]
        endif
        if x == 151 then
            return "|cffff7070Arma · acumulable|r|n+" + I2S(v) + " % de daño de|n" + n + "."
        endif
        return "|cffff7070Arma · acumulable|r|n+" + I2S(v) + " % de cargador y|nreserva (+1 bala) de|n" + n + "."
    endif
    if e >= 0 then
        set n = Cua_Nom[e]
    endif
    if x == 153 then
        return "|cffb4dcffTécnica · acumulable|r|n+" + I2S(v) + " % de daño de|n" + n + "."
    endif
    return "|cffb4dcffTécnica · acumulable|r|n+" + I2S(v) + " % de área de|n" + n + "."
endfunction

''')
cambia('''    set x = Cua_HCand[Her_K(p, c)]
    set Her_TipoTxt = Cat_Nombre[IMaxBJ(0, Her_Tipo[Her_K(p, c)])]
''', '''    set x = Cua_HCand[Her_K(p, c)]
    if x >= 151 and x <= 154 then
        return Rush_CarDes(p, x, Her_Tipo[Her_K(p, c)], Her_Cal[Her_K(p, c)])
    endif
    set Her_TipoTxt = Cat_Nombre[IMaxBJ(0, Her_Tipo[Her_K(p, c)])]
''')
cambia('''        if Cua_EsCarta(p) and (Cua_Item(p, c) == 86 or Cua_Item(p, c) == 87) then
            set tex = Cat_Tex[IMaxBJ(0, IMinBJ(6, Her_Tipo[IntegerTertiaryOp(Cua_Modo[p] == 3, p * 50 + 45 + c, p * 50 + (Cua_Paso[p] - 3) * 5 + c)]))]
        endif
''', '''        if Cua_EsCarta(p) and (Cua_Item(p, c) == 86 or Cua_Item(p, c) == 87 or Cua_Item(p, c) == 151 or Cua_Item(p, c) == 152) then
            set tex = Cat_Tex[IMaxBJ(0, IMinBJ(6, Her_Tipo[IntegerTertiaryOp(Cua_Modo[p] == 3, p * 50 + 45 + c, p * 50 + (Cua_Paso[p] - 3) * 5 + c)]))]
        endif
        // v25g Rush: Poder y Amplitud con el icono de su técnica.
        if Cua_EsCarta(p) and (Cua_Item(p, c) == 153 or Cua_Item(p, c) == 154) then
            set s = Her_Tipo[IntegerTertiaryOp(Cua_Modo[p] == 3, p * 50 + 45 + c, p * 50 + (Cua_Paso[p] - 3) * 5 + c)]
            if s >= 0 and Cua_Tex[IMaxBJ(0, s)] != 0 then
                set tex = Cua_Tex[s]
            endif
            set s = p * 9 + Cua_Slot(n, c)
        endif
''')
cambia('''    if Cua_Paso[p] >= Her_FinDe(p) and Cua_Modo[p] == 1 then
        return
    endif
    // v19l''', '''    if (Cua_Paso[p] >= Her_FinDe(p) and Cua_Modo[p] == 1) or Cua_Modo[p] == 5 then
        return
    endif
    // v19l''')
cambia('''    local integer k = Cua_Paso[p] - 3
    local integer x
    if k < 2 then''', '''    local integer k = Cua_Paso[p] - 3
    local integer x
    // v25g Rush: 3 selecciones de Habilidades (+1 al MVP).
    if Rush_Modo then
        return "Habilidades (" + I2S(k + 1) + "/" + I2S(2 + Her_Extra[p]) + ")"
    endif
    if k < 2 then''')

# Manos de la tienda Rush al empezar el descanso.
antes('function Her_Sortear takes nothing returns nothing\n', '''// v25g Rush: 3 selecciones de Armas y 3 de Habilidades (+1 de cada al MVP), sin pulls guardados, de first blood,
// de victoria ni de racha; pantallas informativas sin ver.
function Rush_Manos takes integer p returns nothing
    local integer m = 0
    local integer j = 0
    if Rush_MVP[p] then
        set m = 1
    endif
    set ArmC_Esp[p] = false
    set ArmC_Comp[p] = false
    set ArmC_Quedan[p] = 3 + m
    set ArmC_Total[p] = ArmC_Quedan[p]
    call Rush_ArmCartas(p)
    set Her_Extra[p] = 1 + m
    loop
        exitwhen j >= 2 + Her_Extra[p]
        call Rush_TecCartas(p, p * 50 + j * 5)
        if j >= 2 then
            set Her_ExTipo[p * 8 + j - 2] = 9
            set Her_ExMin[p * 8 + j - 2] = 0
        endif
        set j = j + 1
    endloop
    set Info_Visto[p] = false
    set Info_Paso[p] = 0
    set Cop_Log = "rush manos j" + I2S(p) + " armas " + I2S(ArmC_Quedan[p]) + " habilidades " + I2S(2 + Her_Extra[p]) + " mvp " + I2S(m) + " paso " + I2S(Cua_Paso[p]) + " fin " + I2S(5 + Her_Extra[p])
    call ExecuteFunc("Cop_Anotar")
endfunction

''')
cambia('''            set Her_MVP[p] = false
            set q = 1
''', '''            set Rush_MVP[p] = Her_MVP[p]
            set Her_MVP[p] = false
            set q = 1
''')
cambia('''            set Her_PullLog = Her_PullLog + "; j" + I2S(p) + " guardados "''', '''            if Rush_Modo then
                call Rush_Manos(p)
            endif
            set Her_PullLog = Her_PullLog + "; j" + I2S(p) + " guardados "''')

# Botones de compra en gris y sin efecto; sin premio del jefe.
cambia('''            if not HerC_Puede(p, c) then
                set ic = 110''', '''            if Rush_Modo or not HerC_Puede(p, c) then
                set ic = 110''')
cambia('''function Premio_Dar takes nothing returns nothing
    local integer p = 0
''', '''function Premio_Dar takes nothing returns nothing
    local integer p = 0
    // v25g Rush: sin premio del jefe (las mejoras llegan en la tienda al cerrar el mapa).
    if Rush_Modo then
        return
    endif
''')

# --- Fase 4: mejoras del jugador, arma nueva y técnicas al cerrar el mapa ---
antes('function Etapa_Subir takes nothing returns nothing\n', '''// v25g Rush: al cerrar el mapa N, las 7 mejoras del jugador en nivel N (calidad N - 1, hasta 7). Sólo la diferencia
// si ya la tenía (Her_SubirCarta). No van al panel, así que Her_SubirT1 no las toca.
function Rush_HerSubir takes integer p returns nothing
    local integer j = 0
    local integer x
    local integer a
    local integer q = IMaxBJ(0, IMinBJ(6, Etapa_Hechas - 1))
    loop
        exitwhen j > 6
        set x = Rush_HerXDe(j)
        set a = Rush_HerQ[p * 8 + j]
        if a == 0 then
            set Her_TipoSel = -1
            call Her_Aplicar(p, x, q)
        elseif a - 1 < q then
            call Her_SubirCarta(p, x, Her_Valor(x, a - 1), Her_Valor(x, q), -1)
        endif
        set Rush_HerQ[p * 8 + j] = IMaxBJ(a, q + 1)
        set j = j + 1
    endloop
    set Cop_Log = "rush heroe j" + I2S(p) + " nivel " + I2S(q + 1) + " vida " + I2S(R2I(GetUnitState(Game_Hero[p], UNIT_STATE_MAX_LIFE))) + " vel " + I2S(R2I(GetUnitMoveSpeed(Game_Hero[p]))) + " trebol " + I2S(Her_Trebol[p])
    call ExecuteFunc("Cop_Anotar")
endfunction

// v25g Rush: arma nueva al azar entre las que no tiene, al tier del mapa.
function Rush_ArmNuevaDar takes integer p returns nothing
    local integer array l
    local integer n = 0
    local integer c = 0
    set Rush_ArmNueva[p] = 0
    loop
        exitwhen c > 6
        if Arm_Tier[p * 7 + c] <= 0 then
            set l[n] = c
            set n = n + 1
        endif
        set c = c + 1
    endloop
    if n > 0 then
        set c = l[GetRandomInt(0, n - 1)]
        call ArmC_Subir(p, c)
        call Arm_AlDia(p, c)
        set Rush_ArmNueva[p] = c + 1
        set Cop_Log = "rush arma nueva j" + I2S(p) + " cat " + I2S(c) + " tier " + I2S(Arm_Tier[p * 7 + c])
        call ExecuteFunc("Cop_Anotar")
    endif
endfunction

''')
cambia('                call Rush_TecSubir(p)\n', '''                call Rush_TecSubir(p)
                call Rush_HerSubir(p)
                call Rush_ArmNuevaDar(p)
''')
cambia('''        if Tec_T6[x] > 0. and Tec_Niv[p * 200 + x] > 0 and Tec_Niv[p * 200 + x] < IMinBJ(Tec_Max[x], t) then
            set Tec_Niv[p * 200 + x] = IMinBJ(Tec_Max[x], t)
''', '''        // v25g: hasta T7; las que no tienen tiers suben su nivel Rush (+30 % de daño por nivel).
        if Tec_T6[x] > 0. and Tec_Max[x] >= 6 and Tec_Niv[p * 200 + x] > 0 and Tec_Niv[p * 200 + x] < IMinBJ(7, t) then
            set Tec_Niv[p * 200 + x] = IMinBJ(7, t)
        elseif (Tec_T6[x] <= 0. or Tec_Max[x] < 6) and Tec_Niv[p * 200 + x] > 0 then
            set Rush_TNiv[p * 200 + x] = IMinBJ(7, t)
''')

# --- Fase 2: pantallas informativas (Cua_Modo 5) ---
antes('function Cua_Ver takes integer p returns nothing\n', r'''// v25g Rush: mejora automática j (0..6) del jugador.
function Rush_HerXDe takes integer j returns integer
    if j == 0 then
        return 21
    elseif j == 1 then
        return 22
    elseif j == 2 then
        return 121
    elseif j == 3 then
        return 122
    elseif j == 4 then
        return 123
    elseif j == 5 then
        return 125
    endif
    return 126
endfunction

// v25g Rush: renglones de s (1 + saltos |n).
function Info_Lineas takes string s returns integer
    local integer i = 0
    local integer n = 1
    local integer m = StringLength(s) - 1
    loop
        exitwhen i >= m
        if SubString(s, i, i + 2) == "|n" then
            set n = n + 1
            set i = i + 1
        endif
        set i = i + 1
    endloop
    return n
endfunction

function Info_Add takes string s returns nothing
    if Info_N < 60 then
        set Info_E[Info_N] = s
        set Info_EL[Info_N] = Info_Lineas(s)
        set Info_N = Info_N + 1
    endif
endfunction

function Info_Pc takes real f returns string
    return I2S(R2I(f * 100. + 0.5))
endfunction

// v25g Rush: entradas de la pantalla k de p (0 jefe, 1 élites, 2 comunes, 3 jugador). Sólo texto (cliente local).
function Info_Llenar takes integer p, integer k returns nothing
    local integer a = 0
    local integer b = 8
    local integer i
    local integer x
    local integer n
    local integer q
    local integer t
    local integer r
    local string s
    set Info_N = 0
    if k < 3 then
        if k == 1 then
            set a = 9
            set b = 15
        elseif k == 2 then
            set a = 16
            set b = 29
        endif
        set i = a
        loop
            exitwhen i > b
            set x = Mut_V[i]
            set n = Mut_Nivel[x]
            if n > 0 then
                call Info_Add(Mut_TierCol(n) + Cua_Nom[x] + " · Nivel " + I2S(n) + "|r|n" + Mut_DesN(x, n))
            endif
            set i = i + 1
        endloop
        if Info_N == 0 then
            call Info_Add("Todavía sin mejoras.")
        endif
        return
    endif
    call Info_Add("|cffffd27fMEJORAS DEL HÉROE|r")
    set i = 0
    loop
        exitwhen i > 6
        set x = Rush_HerXDe(i)
        set q = Rush_HerQ[p * 8 + i]
        if q > 0 then
            set n = Her_Valor(x, q - 1)
            if x == 21 then
                set s = "+" + I2S(n) + " de vida máxima."
            elseif x == 22 then
                set s = "+" + I2S(n) + " de velocidad|nde movimiento."
            else
                set s = Car_HerDes(x, n)
            endif
            call Info_Add(Mut_TierCol(q) + Cua_Nom[x] + " · Nivel " + I2S(q) + "|r|n" + s)
        endif
        set i = i + 1
    endloop
    call Info_Add("|cffff7070ARMAS|r")
    set i = 0
    loop
        exitwhen i > 6
        set t = Arm_Tier[p * 7 + i]
        if t > 0 then
            set s = Arm_TierTexto(t) + " " + Arm_Nombre[i * 7 + t - 1]
            if Rush_ArmNueva[p] == i + 1 then
                set s = s + " |cffffd23c(nueva)|r"
            endif
            set s = s + "|n|cffb4b4b4" + Cat_Nombre[i] + "|r"
            if Rush_ADano[p * 7 + i] > 0. then
                set s = s + "|n+" + Info_Pc(Rush_ADano[p * 7 + i]) + " % de daño"
            endif
            if Rush_ACart[p * 7 + i] > 0. then
                set s = s + "|n+" + Info_Pc(Rush_ACart[p * 7 + i]) + " % de cargador"
            endif
            call Info_Add(s)
        endif
        set i = i + 1
    endloop
    call Info_Add("|cffb4dcffTÉCNICAS|r")
    set r = Pj_Fila(GetUnitTypeId(Game_Hero[p]))
    if r >= 0 then
        set x = Pj_TecA[r]
        loop
            exitwhen x >= Pj_TecA[r] + Pj_TecN[r]
            set n = Tec_Niv[p * 200 + x]
            if n > 0 and x != 58 then
                if Tec_T6[x] > 0. and Tec_Max[x] >= 6 then
                    set s = Cua_Nom[x] + " · " + Arm_TierTexto(n)
                else
                    set s = Cua_Nom[x] + " · Nivel " + I2S(IMaxBJ(n, Rush_TNiv[p * 200 + x]))
                endif
                if Rush_TDano[p * 200 + x] > 0. then
                    set s = s + "|n+" + Info_Pc(Rush_TDano[p * 200 + x]) + " % de daño"
                endif
                if Rush_TArea[p * 200 + x] > 0. then
                    set s = s + "|n+" + Info_Pc(Rush_TArea[p * 200 + x]) + " % de área"
                endif
                call Info_Add(s)
            endif
            set x = x + 1
        endloop
    endif
endfunction

function Info_Tag takes integer k returns texttag
    if k < 5 then
        return Cua_TN[k]
    endif
    return Cua_TD[k - 5]
endfunction

// v25g Rush: bloque k (0..7) de la pantalla: 4 columnas de 2 bloques, anclados abajo (el texto crece hacia arriba).
function Info_Bloque takes integer p, integer k, string s, integer l returns nothing
    local texttag t = Info_Tag(k)
    local real px = 150. + 440. * I2R(k / 2)
    local real top = 145. + 300. * I2R(ModuloInteger(k, 2))
    if t != null then
        call Cua_Izq(p, t, s, px, top + 20. * I2R(l - 1), 0.019)
        call SetTextTagColor(t, 235, 240, 245, 255)
        call SetTextTagVisibility(t, true)
    endif
    set t = null
endfunction

function Info_Titulo takes integer k returns string
    if k == 0 then
        return "Mejoras del jefe (1/4)"
    elseif k == 1 then
        return "Mejoras de las élites (2/4)"
    elseif k == 2 then
        return "Mejoras de los comunes (3/4)"
    endif
    return "Tus mejoras (4/4)"
endfunction

// v25g Rush: pinta la pantalla informativa de p (sólo en su cliente; Cua_Ver ya filtra).
function Info_Ver takes integer p returns nothing
    local integer k = 0
    local integer i = 0
    local integer l = 0
    local string s = ""
    local integer r = 200
    local integer g = 35
    local integer b = 50
    if Info_Paso[p] == 1 then
        set r = 230
        set g = 120
        set b = 40
    elseif Info_Paso[p] == 2 then
        set r = 70
        set g = 205
        set b = 95
    elseif Info_Paso[p] >= 3 then
        set r = 60
        set g = 120
        set b = 215
    endif
    call SetUnitVertexColor(Cua_CabP, 255, 255, 255, 255)
    call Cua_AroVer(Cua_CabA, true, 255, r, g, b)
    call Cua_Centro(p, Cua_TCab, Info_Titulo(Info_Paso[p]), 960, 77, 0.027)
    call SetTextTagColor(Cua_TCab, 250, 246, 238, 255)
    call SetTextTagVisibility(Cua_TCab, true)
    if Cua_TMut != null then
        call SetTextTagVisibility(Cua_TMut, false)
    endif
    call Info_Llenar(p, Info_Paso[p])
    loop
        exitwhen i >= Info_N or k > 7
        if l > 0 and l + 1 + Info_EL[i] > 11 then
            call Info_Bloque(p, k, s, l)
            set k = k + 1
            set s = ""
            set l = 0
        endif
        if l > 0 then
            set s = s + "|n|n"
            set l = l + 1
        endif
        set s = s + Info_E[i]
        set l = l + Info_EL[i]
        set i = i + 1
    endloop
    if l > 0 and k <= 7 then
        call Info_Bloque(p, k, s, l)
        set k = k + 1
    endif
    loop
        exitwhen k > 9
        if Info_Tag(k) != null then
            call SetTextTagVisibility(Info_Tag(k), false)
        endif
        set k = k + 1
    endloop
    // Entendido: el botón de compra del medio (Cua_PX(4), y 795, trackable 51).
    call SetUnitVertexColor(Cua_CompBt[1], 255, 255, 255, 255)
    if Cua_TCompra[1] != null then
        call SetTextTagText(Cua_TCompra[1], "Entendido", 0.02)
        call SetTextTagColor(Cua_TCompra[1], 235, 240, 245, 255)
        call Cua_At(Cua_TCompra[1], Cua_PX(4), 774, 0.02, StringLength("Entendido") * 0.02 * 470.)
        call SetTextTagVisibility(Cua_TCompra[1], true)
    endif
endfunction

''')
cambia('''    if Cua_TCab == null or not ver then
        return
    endif
''', '''    // v25g Rush: pantallas informativas antes de la tienda.
    if Cua_Modo[p] == 5 and Cua_Open[p] and Cua_TCab != null then
        call Info_Ver(p)
        return
    endif
    if Cua_TCab == null or not ver then
        return
    endif
''')
cambia('''    set Cua_Open[p] = true
        set Cua_Modo[p] = 0
        call Cua_Pintar(p)
        call Shop_Camara(p)''', '''    set Cua_Open[p] = true
        set Cua_Modo[p] = 0
        // v25g Rush: primero las pantallas informativas (jefe, élites, comunes y jugador).
        if Rush_Modo and not Info_Visto[p] then
            set Cua_Modo[p] = 5
        endif
        call Cua_Pintar(p)
        call Shop_Camara(p)''')
cambia('''    if not Cua_Listo or (Cua_Open[p] and Cua_Modo[p] == 0) then
        call Shop_Cerrar(p)''', '''    if not Cua_Listo or (Cua_Open[p] and (Cua_Modo[p] == 0 or Cua_Modo[p] == 5)) then
        call Shop_Cerrar(p)''')
cambia('''    if Cua_Modo[p] == 2 then
        return
    endif
    if Cua_Modo[p] == 0 then
        call Cua_InicioClic(p, s)''', '''    if Cua_Modo[p] == 2 or Cua_Modo[p] == 5 then
        return
    endif
    if Cua_Modo[p] == 0 then
        call Cua_InicioClic(p, s)''')
antes('function Shop_Clic takes nothing returns nothing\n', '''// v25g Rush: Entendido: la pantalla siguiente; tras la del jugador, la tienda (pantalla de inicio).
function Info_Siguiente takes integer p returns nothing
    call UI_Click(p)
    set Info_Paso[p] = Info_Paso[p] + 1
    set Cop_Log = "rush info j" + I2S(p) + " paso " + I2S(Info_Paso[p])
    call ExecuteFunc("Cop_Anotar")
    if Info_Paso[p] > 3 then
        set Info_Visto[p] = true
        set Cua_Modo[p] = 0
        call Cua_Pintar(p)
    endif
    call Cua_Ver(p)
endfunction

''')
cambia('''    local integer k = LoadInteger(Shop_HT, h, 1)
    if k >= 60 then''', '''    local integer k = LoadInteger(Shop_HT, h, 1)
    // v25g Rush: en las pantallas informativas sólo cuenta Entendido.
    if Cua_Open[p] and Cua_Modo[p] == 5 then
        if k == 51 then
            call Info_Siguiente(p)
        endif
        return
    endif
    if k >= 60 then''')
cambia('''        if Cua_Open[p] and Cua_Modo[p] == 0 and Cua_Fla[p] == 0 then
            call HerC_Comprar(p, k - 50)''', '''        if Cua_Open[p] and Cua_Modo[p] == 0 and Cua_Fla[p] == 0 and not Rush_Modo then
            call HerC_Comprar(p, k - 50)''')

# Her_AlDia cambiaría Poder/Amplitud por cartas disponibles del pool viejo: fuera en Rush.
cambia('''    local integer minq = -1
    local boolean mal
    if Cua_Paso[p] < 4 or Cua_Paso[p] >= Her_FinDe(p) then''', '''    local integer minq = -1
    local boolean mal
    if Rush_Modo then
        return
    endif
    if Cua_Paso[p] < 4 or Cua_Paso[p] >= Her_FinDe(p) then''')

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v25g: Rush fases 2-4 (pantallas, tienda 3+3, mejoras y técnicas a 7)')
