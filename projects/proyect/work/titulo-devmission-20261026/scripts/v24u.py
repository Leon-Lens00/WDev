#!/usr/bin/env python3
"""v24u (26/11/2026), sobre el j de v24t: oleadas por fases, munición llena con cada jefe, 60 s de compra y panel
de resultado de la Mutación Evo con estructura.

Pedido de Leon del 26/11:
- Oleadas: la oleada ya no trae todos los tipos de golpe ni el jefe-élite del tipo 0. Empieza con las unidades de la
  oleada antigua k0 (k0 = 1 en la 1.ª del mapa: sólo el tipo 0; 5 en la 2.ª: tipos 0-4). Al matarlas sale el jefe k0
  y, con él, su refuerzo de entrada: las unidades de la oleada antigua k + 1 (tipos 0..k, las suyas incluidas).
  Cada jefe siguiente sale al coger la bolsa del anterior (v24t) con su propio refuerzo. DevWave_NTipos y la élite
  por muertes siguen a la fase (tipos 0..k).
- Al salir cada jefe, munición llena en todas las armas (ArmC_Municion).
- Descanso (compra) de 45 s a 60 s.
- Panel de resultado: por mutación, número, nombre con el color de su nivel y el nivel, y debajo qué hace (la
  descripción de su nivel, partida a ~34 bytes por renglón); un renglón vacío entre mutaciones. 1-3 en un texto y 4-5
  en otro (Mut_DT2), calculados una vez por muestra (Mut_Textos); caja de descripciones más alta (400 en vez de 250).
Uso: v24u.py ENTRADA.j SALIDA.j
"""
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


def tramo(ini, fin):
    """Texto desde ini (incluido) hasta fin (excluido), únicos."""
    ini, fin = U(ini), U(fin)
    assert src.count(ini) == 1 and src.count(fin) == 1, (ini[:80], fin[:80])
    i = src.index(ini)
    j = src.index(fin, i)
    return src[i:j]


# --- Globales ---
cambia('boolean Jefe_Libre = false\n', '''boolean Jefe_Libre = false
// v24u: textos del panel de resultado (1-3 y 4-5 de cada grupo) y sus renglones.
string array Mut_TxA
string array Mut_TxB
integer array Mut_LnA
integer array Mut_LnB
integer array Mut_DT2
''')

# --- Descanso 60 s ---
cambia('constant integer Ronda_DESCANSO = 45', 'constant integer Ronda_DESCANSO = 60')

# --- Oleadas por fases ---
viejo = tramo('        set DevWave_NTipos=n\n', '        // v23h: a la mitad (antes 5 ')
src = src.replace(viejo, U('''        // v24u: primero las unidades de la oleada antigua k0; las demás entran con cada jefe (DevWave_Entrada).
        set DevWave_NTipos=k0
        loop
            exitwhen k >= n
            set DevWave_Tipo[k]=DevWave_TipoN(k)
            set DevWave_Perfil[k]=DevWave_PerfilN(k)
            set k=k + 1
        endloop
        set DevWave_Total=DevWave_Entrada(w , k0)
'''))
cambia('''    function DevWave_Slots takes integer w,integer n returns nothing
        local integer k= 0
''', '''    // v24u: unidades de la oleada antigua m (tipos 0..m-1, con el reparto de DevWave_Slots) en los grupos 700 + k;
    // devuelve cuántas. Al empezar (m = k0) y en la entrada de cada jefe (m = su tipo + 1).
    function DevWave_Entrada takes integer w,integer m returns integer
        local integer k= 0
        local integer sb= 0
        local integer tb
        local integer r
        local integer b
        local integer a
        local integer t= 0
        local real f
        local integer array cuota
        local integer array resto
        set f=1. + ( DevWave_Jug - 1 ) * IMaxBJ(0, IMinBJ(200, DevWave_PCT_BASE)) / 100.
        loop
            exitwhen k >= m
            set sb=sb + DevWave_Base(m , k)
            set k=k + 1
        endloop
        set tb=R2I(sb * f + 0.5)
        set r=tb
        set k=0
        loop
            exitwhen k >= m
            set cuota[k]=tb * DevWave_Base(m , k) / sb
            set resto[k]=tb * DevWave_Base(m , k) - cuota[k] * sb
            set r=r - cuota[k]
            set k=k + 1
        endloop
        loop
            exitwhen r <= 0
            set b=0
            set k=1
            loop
                exitwhen k >= m
                if resto[k] > resto[b] then
                    set b=k
                endif
                set k=k + 1
            endloop
            set cuota[b]=cuota[b] + 1
            set resto[b]=- 1
            set r=r - 1
        endloop
        set k=0
        loop
            exitwhen k >= m
            set a=Mut_Cantidad(( 6 * DevWave_Jug + cuota[k] + 1 ) / 2)
            set t=t + a
            call WaveUpsertSlotExByPlayer(w , 700 + k , DevWave_Tipo[k] , a , false , 9999 , 1 , 99 , - 1 , false , Player(WAVE_DEFAULT_OWNER_MIN) , DevWave_Perfil[k] , 0 , 0 , 1.)
            set k=k + 1
        endloop
        return t
    endfunction

    function DevWave_Slots takes integer w,integer n returns nothing
        local integer k= 0
        local integer k0= IMaxBJ(1, n - Ronda_Paso)
''')
cambia('        set DevWave_EliteE=n - 1\n', '        set DevWave_EliteE=k0 - 1\n')
cambia('        set k=IMaxBJ(0, n - Ronda_Paso)\n        set Jefe_Pend=n - k\n', '        // v24u: sin jefe-élite del tipo 0: jefes k0..n - 1.\n        set k=k0\n        set Jefe_Pend=n - k\n')
cambia('''    set Jefe_Libre = false
    // v24q: donde estaba la bolsa del jefe anterior.''', '''    // v24u: refuerzo de entrada (oleada antigua del jefe: tipos 0..k) y munición llena.
    if Ronda_Wave != 0 and s__Wave_isOperational(Ronda_Wave) then
        set DevWave_NTipos = IMinBJ(Ronda_Numero, IMaxBJ(1, JefePres_Ronda))
        set DevWave_EliteE = DevWave_NTipos - 1
        set DevWave_Total = DevWave_Total + DevWave_Entrada(Ronda_Wave, DevWave_NTipos)
    endif
    call ExecuteFunc("ArmC_Municion")
    set Jefe_Libre = false
    // v24q: donde estaba la bolsa del jefe anterior.''')

# --- Panel de resultado ---
cambia('function Mut_NomTam takes integer k returns real', '''// v24u: parte s en renglones de hasta "ancho" bytes por los espacios (y los |n que traiga), unidos por sep.
function Mut_Envolver takes string s, integer ancho, string sep returns string
    local string r = ""
    local string linea = ""
    local string w
    local integer i = 0
    local integer ini = 0
    local integer paso
    local integer l = StringLength(s)
    local boolean corte
    loop
        exitwhen i > l
        set corte = i == l
        set paso = 1
        if not corte then
            if SubString(s, i, i + 1) == " " then
                set corte = true
            elseif i < l - 1 and SubString(s, i, i + 2) == "|n" then
                set corte = true
                set paso = 2
            endif
        endif
        if corte then
            if i > ini then
                set w = SubString(s, ini, i)
                if linea == "" then
                    set linea = w
                elseif StringLength(linea) + 1 + StringLength(w) <= ancho then
                    set linea = linea + " " + w
                else
                    if r != "" then
                        set r = r + sep
                    endif
                    set r = r + linea
                    set linea = w
                endif
            endif
            set i = i + paso
            set ini = i
        else
            set i = i + 1
        endif
    endloop
    if linea != "" then
        if r != "" then
            set r = r + sep
        endif
        set r = r + linea
    endif
    return r
endfunction

// v24u: una mutación del panel: número y nombre con el color de su nivel, el nivel y debajo qué hace.
function Mut_Texto takes integer x, integer i returns string
    local string d
    if Mut_Es(x) then
        set d = Mut_DesN(x, Mut_Nivel[x])
    else
        set d = Cua_Des[x]
    endif
    return Mut_TierCol(Mut_Nivel[x]) + I2S(i + 1) + ". " + Cua_Nom[x] + "|r|cff8c93a8  ·  Nivel " + I2S(Mut_Nivel[x]) + "|r|n|cffd2d6e2" + Mut_Envolver(d, 34, "|r|n|cffd2d6e2") + "|r"
endfunction

// v24u: textos del panel (una vez por muestra, igual en todos los clientes).
function Mut_Textos takes nothing returns nothing
    local integer k = 0
    local integer i
    local string s
    loop
        exitwhen k > 2
        set Mut_TxA[k] = ""
        set Mut_TxB[k] = ""
        set i = 0
        loop
            exitwhen i >= Mut_GN[k] or i > 4
            set s = Mut_Texto(Mut_G5[k * 5 + i], i)
            if i < 3 then
                if i > 0 then
                    set Mut_TxA[k] = Mut_TxA[k] + "|n|n"
                endif
                set Mut_TxA[k] = Mut_TxA[k] + s
            else
                if i > 3 then
                    set Mut_TxB[k] = Mut_TxB[k] + "|n|n"
                endif
                set Mut_TxB[k] = Mut_TxB[k] + s
            endif
            set i = i + 1
        endloop
        set Mut_LnA[k] = Mut_Lineas(Mut_TxA[k])
        set Mut_LnB[k] = Mut_Lineas(Mut_TxB[k])
        set k = k + 1
    endloop
endfunction

function Mut_NomTam takes integer k returns real''')
cambia("set Mut_Caja[p * 3 + k] = Punt_Pieza(p, 270. * 412. / 400., 250. * 412. / 400., 'DS1W')",
       "set Mut_Caja[p * 3 + k] = Punt_Pieza(p, 270. * 412. / 400., 400. * 412. / 400., 'DS1W')")
cambia('''        set Mut_DT[p * 3 + k] = 0
        set Mut_Ico[p * 3 + k]''', '''        set Mut_DT[p * 3 + k] = 0
        set Mut_DT2[p * 3 + k] = 0
        set Mut_Ico[p * 3 + k]''')
cambia('''            if Mut_DT[p * 3 + k] != 0 then
                call JefeTx_Texto(Mut_DT[p * 3 + k], s__UIText_text[Mut_DT[p * 3 + k]], Mut_GanaDes(k), 0.0145)
            endif''', '''            if Mut_DT[p * 3 + k] != 0 then
                call JefeTx_Texto(Mut_DT[p * 3 + k], s__UIText_text[Mut_DT[p * 3 + k]], Mut_TxA[k], 0.0135)
            endif
            if Mut_DT2[p * 3 + k] != 0 then
                call JefeTx_Texto(Mut_DT2[p * 3 + k], s__UIText_text[Mut_DT2[p * 3 + k]], Mut_TxB[k], 0.0135)
            endif''')
cambia('''        if Mut_DT[p * 3 + k] != 0 then
            call s__UIText_show(Mut_DT[p * 3 + k], txt, cam)
        endif''', '''        if Mut_DT[p * 3 + k] != 0 then
            call s__UIText_show(Mut_DT[p * 3 + k], txt, cam)
        endif
        if Mut_DT2[p * 3 + k] != 0 then
            call s__UIText_show(Mut_DT2[p * 3 + k], txt and Mut_TxB[k] != "", cam)
        endif''')
cambia('        call HealthBars__Place(Mut_Caja[p * 3 + k], cam, cx, 660. + dy, 412.)',
       '        // v24u: caja de 400 con el borde de arriba donde estaba (531).\n        call HealthBars__Place(Mut_Caja[p * 3 + k], cam, cx, 735. + dy, 412.)')
cambia('''            call Punt_Pos(Mut_DT[p * 3 + k], cx - 118., 565. + 15. * (Mut_Lineas(Mut_GanaDes(k)) - 1) + dy, 0.0145)
        endif''', '''            // v24u: renglones de 14 px a 0,0135; 4-5 tras un renglón vacío.
            call Punt_Pos(Mut_DT[p * 3 + k], cx - 118., 565. + 14. * (Mut_LnA[k] - 1) + dy, 0.0135)
        endif
        if Mut_DT2[p * 3 + k] != 0 then
            call Punt_Pos(Mut_DT2[p * 3 + k], cx - 118., 565. + 14. * (Mut_LnA[k] + 1) + 14. * (Mut_LnB[k] - 1) + dy, 0.0135)
        endif''')
cambia('''        if Mut_DT[p] != 0 then
            call s__UIText_destroy(Mut_DT[p])
            set Mut_DT[p] = 0
        endif''', '''        if Mut_DT[p] != 0 then
            call s__UIText_destroy(Mut_DT[p])
            set Mut_DT[p] = 0
        endif
        if Mut_DT2[p] != 0 then
            call s__UIText_destroy(Mut_DT2[p])
            set Mut_DT2[p] = 0
        endif''')
cambia('''                    call JefeTx_Color(Mut_DT[p * 3 + k], s__UIText_text[Mut_DT[p * 3 + k]], 225, 228, 240)
                endif''', '''                    call JefeTx_Color(Mut_DT[p * 3 + k], s__UIText_text[Mut_DT[p * 3 + k]], 225, 228, 240)
                endif
                if Mut_DT2[p * 3 + k] == 0 then
                    set Mut_DT2[p * 3 + k] = s__UIText_createEx(Player(p), 0., 0., 1.)
                    call SetTextTagPermanent(s__UIText_text[Mut_DT2[p * 3 + k]], true)
                    call JefeTx_Color(Mut_DT2[p * 3 + k], s__UIText_text[Mut_DT2[p * 3 + k]], 225, 228, 240)
                endif''')
cambia('    set Mut_Ver = Mut_Ver + 1\n    set Mut_T = 0.\n', '    call Mut_Textos()\n    set Mut_Ver = Mut_Ver + 1\n    set Mut_T = 0.\n')

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v24u: oleadas por fases, munición con el jefe, 60 s, panel')
