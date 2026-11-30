#!/usr/bin/env python3
"""v26l (27/11/2026), sobre v26k: tienda en orden mejoras -> pantallas informativas, compra de 65 s y pasivas de Tauren
y Cairne con tier.

Leon: "65 segundo de compra? en caso no aumentale" (era 60); "al entrar en la tienda comprara todas sus mejoras, al
terminar de usar la ultima automaticamente la tienda lo llevara a lo que gano los jefes y el jugador [...] y solo saldra
de la tienda al dar acepto a cada una o cuando el tiempo se acabe"; "las habilidades pasivas de cairne y tauren se
mejoran tambien con los tier 2-7?".
- Ronda_DESCANSO 60 -> 65.
- Shop_Abrir (Rush) entra en la pantalla de inicio (mejoras), no en las informativas.
- Cua_Ver (ahora envoltorio de Cua_VerPintar): con la tienda en el inicio, sin mejoras por usar (Armas y Habilidades
  cerradas) y sin oro para otra baraja, pasa sola a las 4 pantallas informativas (Info_Ir). Con oro para una baraja se
  queda en el inicio; Esc/Salir pasa entonces a las informativas.
- Info_Siguiente: el "Entendido" de la 4/4 cierra la tienda.
- Shop_Volver: hasta ver las 4 informativas, Esc/Salir no cierra la tienda (con mejoras por usar, aviso de error).
  El fin del tiempo la cierra como antes (Ronda_Cuenta -> Shop_CerrarTodos).
- Disparo encantado (Tauren, 69): onda de 300 + 25 por tier y daño de la bala × (1 + 0,15 por tier sobre T1).
- Réplica (Cairne, 77): radio 250 + 25 por tier, aturdido 1 s + 0,1 (0,75 + 0,075 en el golpe) por tier y ahora
  daño 300 × Tec_Curva[tier] (75 en T1, 300 en T6, 375 en T7). El tier es Rush_TNiv (sube con el mapa, como las demás).
Sólo cambia el j. En la -prueba deja registro (Reg) de pantallas y de las primeras 20 pasivas.
Uso: v26l.py ENTRADA_V26K.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')
prueba = 'function Reg takes string s returns nothing' in src


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


R = (lambda s: '\n' + s) if prueba else (lambda s: '')

# ---------- 1. 65 s de compra ----------
cambia('constant integer Ronda_DESCANSO = 60\n', '// v26l: 65 s de compra (Leon).\nconstant integer Ronda_DESCANSO = 65\n')
if prueba:
    cambia('integer Ronda_Wave', 'integer Pas_RegN = 0\ninteger Ronda_Wave')

# ---------- 2. Tienda: mejoras primero, luego las informativas ----------
cambia('''        // v25g Rush: primero las pantallas informativas (jefe, élites, comunes y jugador).
        if Rush_Modo and not Info_Visto[p] then
            set Cua_Modo[p] = 5
            call Info_Piezas(p)
        endif
''', '''        // v26l: primero las mejoras; las pantallas informativas vienen al usar la última (Cua_Ver).
''')
cambia('function Cua_Ver takes integer p returns nothing\n', 'function Cua_VerPintar takes integer p returns nothing\n')
cambia('''function Cua_Mostrar takes integer p, boolean on returns nothing
''', '''// v26l: p tiene mejoras por usar (Armas o Habilidades abiertas en la pantalla de inicio).
function Cua_Pendiente takes integer p returns boolean
    return not Cua_InicioCerrado(p, 0) or not Cua_InicioCerrado(p, 2)
endfunction

// v26l: a las pantallas informativas (jefe, élites, comunes y jugador) desde la pantalla de inicio (código común).
function Info_Ir takes integer p returns nothing
    set Cua_Modo[p] = 5
    set Info_Paso[p] = 0
    call Info_Piezas(p)
    call Cua_Pintar(p)''' + R('    call Reg("tienda j" + I2S(p) + " a informativas, quedan " + I2S(Ronda_Resta) + " s")') + '''
endfunction

// v26l: sin mejoras por usar ni oro para otra baraja, la pantalla de inicio pasa sola a las informativas.
function Cua_Ver takes integer p returns nothing
    if Rush_Modo and Cua_Open[p] and Cua_Modo[p] == 0 and not Info_Visto[p] and not Cua_MuestraOn and not Cua_Pendiente(p) and not (Her_Ok and (HerC_Puede(p, 0) or HerC_Puede(p, 2))) then
        call Info_Ir(p)
    endif
    call Cua_VerPintar(p)
endfunction

function Cua_Mostrar takes integer p, boolean on returns nothing
''')
cambia('''    if Info_Paso[p] > 3 then
        set Info_Visto[p] = true
        set Cua_Modo[p] = 0
        call Cua_Pintar(p)
        // v25n: fuera los textos prestados del panel (Pan_Ver pone luego los suyos).
        if GetLocalPlayer() == Player(p) then
            loop
                exitwhen i > 9
                if Pan_TT[i] != null then
                    call SetTextTagVisibility(Pan_TT[i], false)
                endif
                set i = i + 1
            endloop
        endif
''', '''    if Info_Paso[p] > 3 then
        set Info_Visto[p] = true
        set Cua_Modo[p] = 0
        call Cua_Pintar(p)
        // v25n: fuera los textos prestados del panel (Pan_Ver pone luego los suyos).
        if GetLocalPlayer() == Player(p) then
            loop
                exitwhen i > 9
                if Pan_TT[i] != null then
                    call SetTextTagVisibility(Pan_TT[i], false)
                endif
                set i = i + 1
            endloop
        endif
        // v26l: tras la 4/4, fuera de la tienda.
        call Info_Ocultar(p)''' + R('        call Reg("tienda j" + I2S(p) + " informativas vistas, cierra, quedan " + I2S(Ronda_Resta) + " s")') + '''
        call Shop_Cerrar(p)
        return
''')
cambia('''    if not Cua_Listo or (Cua_Open[p] and (Cua_Modo[p] == 0 or Cua_Modo[p] == 5)) then
        call Shop_Cerrar(p)
        return
    endif
''', '''    // v26l: hasta ver las informativas no se sale con Esc/Salir; sin mejoras por usar, Esc/Salir lleva a ellas.
    if Rush_Modo and Cua_Listo and Cua_Open[p] and not Info_Visto[p] and (Cua_Modo[p] == 0 or Cua_Modo[p] == 5) then
        if Cua_Modo[p] == 0 and not Cua_Pendiente(p) then
            call UI_Click(p)
            call Info_Ir(p)
            call Cua_Ver(p)
        else
            call UI_Error(p)
        endif''' + R('        call Reg("tienda j" + I2S(p) + " esc modo " + I2S(Cua_Modo[p]) + " pendiente " + Reg_B(Cua_Pendiente(p)))') + '''
        return
    endif
    if not Cua_Listo or (Cua_Open[p] and (Cua_Modo[p] == 0 or Cua_Modo[p] == 5)) then
        call Shop_Cerrar(p)
        return
    endif
''')

# ---------- 3. Pasivas con tier ----------
cambia('''    function Enc_Onda takes unit caster,player owner,unit target,real d,integer tipo returns nothing
        local real x= GetUnitX(target)
        local real y= GetUnitY(target)
        local boolean antes= s__GroundCollision_shaped
        local unit u
''', '''    function Enc_Onda takes unit caster,player owner,unit target,real d,integer tipo returns nothing
        local real x= GetUnitX(target)
        local real y= GetUnitY(target)
        local boolean antes= s__GroundCollision_shaped
        local unit u
        // v26l: crece con el tier del mapa (Rush_TNiv): +25 de radio y +15 % de daño por tier sobre T1.
        local integer t= IMinBJ(7, IMaxBJ(1, Rush_TNiv[GetPlayerId(owner) * 200 + 69]))
        local real r= 300. + 25. * I2R(t - 1)
        set d=d * ( 1. + 0.15 * I2R(t - 1) )''' + R('''        if Pas_RegN < 20 then
            set Pas_RegN=Pas_RegN + 1
            call Reg("disparo encantado tier " + I2S(t) + " radio " + R2S(r) + " dano " + R2S(d))
        endif''') + '''
''')
cambia('''        call GroupEnumUnitsInRange(Enc_Grupo, x, y, 428., null)
        loop
            set u=FirstOfGroup(Enc_Grupo)
            exitwhen u == null
            call GroupRemoveUnit(Enc_Grupo, u)
            if u != target and s__GroundCollision_isTarget(u , caster , owner) and s__GroundCollision_touches(u , x , y , 300.) then
''', '''        call GroupEnumUnitsInRange(Enc_Grupo, x, y, r + 128., null)
        loop
            set u=FirstOfGroup(Enc_Grupo)
            exitwhen u == null
            call GroupRemoveUnit(Enc_Grupo, u)
            if u != target and s__GroundCollision_isTarget(u , caster , owner) and s__GroundCollision_touches(u , x , y , r) then
''')
cambia('''// Réplica (pasiva de Cairne): aturde 1 s a 250 de Cairne y 0,75 s a 250 del golpe.
function Cop_Replica takes integer p, real x, real y returns nothing
    local unit h = Game_Hero[p]
    if GetUnitTypeId(h) == 'h006' and UnitAlive(h) and Tec_Niv[p * 200 + 77] > 0 then
        call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Orc\\\\WarStomp\\\\WarStompCaster.mdl", GetUnitX(h), GetUnitY(h)))
        call Cop_Opc()
        set Cop_oAtu = 1.
        call Cop_Area(p, null, 0., GetUnitX(h), GetUnitY(h), 250., 0.)
        set Cop_oAtu = 0.75
        call Cop_Area(p, null, 0., x, y, 250., 0.)
        call Cop_Opc()
    endif
    set h = null
endfunction
''', '''// Réplica (pasiva de Cairne): aturde 1 s a 250 de Cairne y 0,75 s a 250 del golpe.
// v26l: con el tier del mapa (Rush_TNiv): +25 de radio, +0,1 s (+0,075 s) por tier y daño 300 × Tec_Curva.
function Cop_Replica takes integer p, real x, real y returns nothing
    local unit h = Game_Hero[p]
    local integer t = IMinBJ(7, IMaxBJ(1, Rush_TNiv[p * 200 + 77]))
    local real r = 250. + 25. * I2R(t - 1)
    local real d = 300. * Tec_Curva[t]
    local real f = Cop_Fac
    if GetUnitTypeId(h) == 'h006' and UnitAlive(h) and Tec_Niv[p * 200 + 77] > 0 then
        call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Orc\\\\WarStomp\\\\WarStompCaster.mdl", GetUnitX(h), GetUnitY(h)))
        set Cop_Fac = 1.
        call Cop_Opc()
        set Cop_oAtu = 1. + 0.1 * I2R(t - 1)
        call Cop_Area(p, null, 0., GetUnitX(h), GetUnitY(h), r, d)
        set Cop_oAtu = 0.75 + 0.075 * I2R(t - 1)
        call Cop_Area(p, null, 0., x, y, r, d)
        call Cop_Opc()
        set Cop_Fac = f''' + R('''        if Pas_RegN < 40 then
            set Pas_RegN = Pas_RegN + 1
            call Reg("replica tier " + I2S(t) + " radio " + R2S(r) + " dano " + R2S(d))
        endif''') + '''
    endif
    set h = null
endfunction
''')
cambia('    set Cua_Des[69] = "Técnica."\n', '    set Cua_Des[69] = "Pasiva: al acertar, onda con el|ndaño de la bala. Crece por tier."\n')
cambia('    set Cua_Des[77] = "Técnica."\n', '    set Cua_Des[77] = "Pasiva: las técnicas aturden y|ndañan alrededor. Crece por tier."\n')

if prueba:
    cambia('call PreloadGenEnd("lat\\\\v26k-1.txt")', 'call PreloadGenEnd("lat\\\\v26l-1.txt")')
    cambia('call Reg("inicio v26k-prueba")', 'call Reg("inicio v26l-prueba")')
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v26l: compra 65 s, tienda mejoras -> informativas, pasivas 69/77 con tier', '(prueba)' if prueba else '')
