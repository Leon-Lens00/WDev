#!/usr/bin/env python3
"""v25f (26/11/2026), sobre el j de v25e: Rush Mode, fase 1 (plan Proyect/docs/planes/devmission-rush-mode.md).

Pedido de Leon del 26/11:
- Rush Mode es un modo aparte y el predeterminado (Rush_Modo = true; con false sigue el modo de v25e).
- Un mapa = una oleada de 10 tandas seguidas (Ronda_Paso 10, Ronda_Numero 10), sin la pausa de la mitad.
- Jefes con -30 % de vida.
- Mutaciones sólo para su categoría: lo de comunes ya no da el 35 % a élites y jefe, ni lo de élites el 50 % al jefe.
  Espinas, Estallido y Último aliento también. Textos corregidos (Mut_DesRush).
- Al terminar el mapa N, todas las mutaciones quedan en nivel N (Rush_Mutaciones); sin sorteo ni panel de la
  Mutación Evo (Cua_MuestraEmpezar salta directo a Cua_MuestraFin).
- Las técnicas con tiers suben solas al tier del mapa (Rush_TecSubir), como las armas (Arm_AlDia).
- Resultados de la oleada (MVP) un 50 % más rápidos: Punt_T avanza 0,015 por tic (antes 0,01).
- Con 10 tandas Ronda_Numero vale 10 todo el mapa: la vida de élites, Corona y las explosiones usan la tanda en curso
  (Rush_Tanda, 1..10) para no salir con la fuerza de la tanda 10 desde el principio.
Uso: v25f.py ENTRADA.j SALIDA.j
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


# --- Globales ---
cambia('integer Etapa_Hechas = 0\n', '''integer Etapa_Hechas = 0
// v25f: Rush Mode (predeterminado): 10 tandas por mapa, mutaciones y tiers automáticos por mapa.
boolean Rush_Modo = true
''')

# --- Tanda en curso y textos de Rush ---
cambia('function Mut_DesN takes integer x, integer n returns string\n    local integer ai = Mut_Val(IMaxBJ(1, n))\n    local real a = ai\n',
r'''// v25f Rush: la "ronda" de la tanda en curso (1..10); fuera de Rush, la de la oleada.
function Rush_Tanda takes nothing returns integer
    if Rush_Modo then
        return IMaxBJ(1, IMinBJ(Ronda_Numero, DevWave_NTipos))
    endif
    return Ronda_Numero
endfunction

// v25f Rush: textos de las mutaciones que ahora sólo valen para su categoría ("" = el texto de siempre).
function Mut_DesRush takes integer x, real a, integer ai returns string
    if x == 6 then
        return "Las élites ganan|n" + Mut_Cnt(IMaxBJ(1, R2I(0.25 * a + 0.5)), "pasiva", "pasivas") + " de súper élite."
    elseif x == 7 then
        return "Al morir, las élites|nsueltan una explosión de|n" + I2S(R2I((30. + 15. * Rush_Tanda()) * a)) + " de daño."
    elseif x == 8 then
        return "Los comunes tienen|n+" + Mut_Pc(12.5 * a) + " % de vida."
    elseif x == 9 then
        return "Los comunes corren un " + Mut_Pc(10. * a) + " % más;|nla oleada sale antes y los|nprimeros corren +" + Mut_Pc(15. * a) + " %."
    elseif x == 13 then
        return "Los comunes devuelven " + I2S(2 * ai) + " %;|ntipos 3, 9 y 10: +" + I2S(R2I(1.5 * a + 0.5)) + " arm."
    elseif x == 17 then
        return "Los comunes recuperan " + Mut_Pc(0.25 * a) + " %|nde vida por segundo tras|n3 s sin recibir daño."
    elseif x == 133 then
        return "Las élites: +" + Mut_Pc(10. * a) + " %|nde vida y +" + I2S(R2I(0.5 * a + 0.5)) + " de armadura."
    elseif x == 134 then
        return "Las élites: +" + Mut_Pc(7.5 * a) + " %|nde daño, +" + I2S(R2I(5. * a + 0.5)) + " % de ataque|ny de carrera."
    elseif x == 135 then
        return "Las élites corren y|natacan un " + I2S(R2I(5. * a + 0.5)) + " % más."
    elseif x == 136 then
        return "Los comunes tienen|n+" + I2S(R2I(a + 0.5)) + " de armadura."
    elseif x == 137 then
        return "Los comunes hacen|nun " + Mut_Pc(10. * a) + " % más de daño."
    elseif x == 138 then
        return "Los comunes atacan un " + I2S(R2I(7.5 * a + 0.5)) + " %|nmás rápido; los de distancia,|n+" + I2S(R2I(12.5 * a + 0.5)) + " % más."
    elseif x == 139 then
        return "Comunes cuerpo a cuerpo:|n+" + Mut_Pc(17.5 * a) + " % de vida y +" + Mut_Pc(5. * a) + " % carrera."
    elseif x == 140 then
        return "Pasados 30 s, los comunes|ntienen +" + Mut_Pc(15. * a) + " % vida y +" + Mut_Pc(10. * a) + " % daño."
    elseif x == 141 then
        return "El " + I2S(10 * ai) + " % de los comunes|nexplota al morir."
    elseif x == 148 then
        return "Las élites tienen|n+" + I2S(R2I(0.5 * a + 0.5)) + " de armadura."
    elseif x == 149 then
        return "Las élites recuperan " + Mut_Pc(0.125 * a) + " %|nde vida por segundo tras|n3 s sin recibir daño."
    endif
    return ""
endfunction

function Mut_DesN takes integer x, integer n returns string
    local integer ai = Mut_Val(IMaxBJ(1, n))
    local real a = ai
    local string r
    if Rush_Modo then
        set r = Mut_DesRush(x, a, ai)
        if r != "" then
            return r
        endif
    endif
''')

# --- La tanda en curso en vez de la ronda 10 ---
cambia('set n=R2I(( 0.20 * ( 400. + 1200. * Ronda_Numero ) - 320. ) / 10. + 0.5)',
       'set n=R2I(( 0.20 * ( 400. + 1200. * Rush_Tanda() ) - 320. ) / 10. + 0.5)')
cambia('set n=R2I(( 0.50 * ( 400. + 1200. * Ronda_Numero ) * IMaxBJ(1, DevWave_Jug) - 320. ) / 10. + 0.5)',
       'set n=R2I(( 0.50 * ( 400. + 1200. * Rush_Tanda() ) * IMaxBJ(1, DevWave_Jug) - 320. ) / 10. + 0.5)')
cambia('call BM_Add(u, 1, R2I(Sup_Valor(0, Ronda_Numero) * n * 0.25 + 0.5))',
       'call BM_Add(u, 1, R2I(Sup_Valor(0, Rush_Tanda()) * n * 0.25 + 0.5))')
cambia('set dano = (8. + 4. * Ronda_Numero) * Cua_Activa[141]', 'set dano = (8. + 4. * Rush_Tanda()) * Cua_Activa[141]')
cambia('set dano = (30. + 15. * Ronda_Numero) * Cua_Activa[7]', 'set dano = (30. + 15. * Rush_Tanda()) * Cua_Activa[7]')

# --- Mutaciones sólo en su categoría ---
cambia('''    if g <= 1 then
        if Cua_Activa[133] > 0 then''', '''    // v25f Rush: lo de élites, sólo en élites.
    if g == 1 or (g == 0 and not Rush_Modo) then
        if Cua_Activa[133] > 0 then''')
cambia('''        // v19u: Espinas (v23f: también el jefe).
        if Cua_Activa[13] > 0 then''', '''        // v19u: Espinas (v23f: también el jefe). v25f Rush: en los comunes (más abajo).
        if Cua_Activa[13] > 0 and not Rush_Modo then''')
cambia('''    if Cua_Activa[8] > 0 then
        set Mut_Cuenta[8] = Mut_Cuenta[8] + 1''', '''    // v25f Rush: lo de comunes, sólo en comunes.
    if g == 2 or not Rush_Modo then
    if Cua_Activa[8] > 0 then
        set Mut_Cuenta[8] = Mut_Cuenta[8] + 1''')
cambia('''    // v23g: lo de comunes, al 35 % en élites y jefe.
''', '''    // v25f Rush: Espinas en los comunes.
    if Rush_Modo and g == 2 and Cua_Activa[13] > 0 then
        if Esp_Tr == null then
            set Esp_Tr = CreateTrigger()
            call TriggerAddAction(Esp_Tr, function Esp_Dano)
        endif
        call TriggerRegisterUnitEvent(Esp_Tr, u, EVENT_UNIT_DAMAGED)
        set Esp_N = Esp_N + 1
    endif
    endif
    // v23g: lo de comunes, al 35 % en élites y jefe.
''')
cambia('Cua_Activa[141] > 0 and (Mut_Comun(id) >= 0 or DevFuego_Tipo(id) >= 0) and',
       'Cua_Activa[141] > 0 and (Mut_Comun(id) >= 0 or (DevFuego_Tipo(id) >= 0 and not Rush_Modo)) and')
cambia('    if WaveEventIsRetired or u == null or Cua_Activa[7] <= 0 or DevFuego_Tipo(id) < 0 then',
       '    if WaveEventIsRetired or u == null or Cua_Activa[7] <= 0 or DevFuego_Tipo(id) < 0 or (Rush_Modo and RazaE_K(id) < 0) then')

# --- Jefes -30 % de vida ---
cambia('''    if d > 0. then
        call BM_Add(u, 1, R2I(Mut_DanoBase(id) * d + 0.5))''', '''    // v25f Rush: jefes con -30 % de vida (Leon).
    if Rush_Modo and g == 0 then
        call BM_VidaMax(u, - R2I(GetUnitState(u, UNIT_STATE_MAX_LIFE) * 0.3 + 0.5))
        call SetWidgetLife(u, GetUnitState(u, UNIT_STATE_MAX_LIFE))
    endif
    if d > 0. then
        call BM_Add(u, 1, R2I(Mut_DanoBase(id) * d + 0.5))''')

# --- 10 tandas por mapa ---
cambia('''function Ronda_Lanzar takes nothing returns nothing
    local integer o
    local integer p = 0
''', '''function Ronda_Lanzar takes nothing returns nothing
    local integer o
    local integer p = 0
    // v25f Rush: una oleada de 10 tandas por mapa (10 jefes).
    if Rush_Modo then
        set Ronda_Paso = 10
        set Ronda_Numero = 10
    endif
''')
cambia('''    // v24q: 2 oleadas por mapa.
    set Ronda_Paso = 5
    set Ronda_Numero = 5
''', '''    // v24q: 2 oleadas por mapa. v25f Rush: una de 10 tandas.
    set Ronda_Paso = 5
    set Ronda_Numero = 5
    if Rush_Modo then
        set Ronda_Paso = 10
        set Ronda_Numero = 10
    endif
''')

# --- Mutaciones y técnicas al nivel del mapa ---
cambia('''// v24q: al cerrar un mapa (Ronda_AlTerminar): tiers de todas las armas y mutaciones de nivel 1.
''', '''// v25f Rush: al terminar el mapa N, todas las mutaciones en nivel N (Leon).
function Rush_Mutaciones takes nothing returns nothing
    local integer i = 0
    local integer x
    loop
        exitwhen i > 29
        set x = Mut_V[i]
        loop
            exitwhen Mut_Nivel[x] >= IMinBJ(7, Etapa_Hechas)
            call Mut_Subir(x)
        endloop
        set i = i + 1
    endloop
endfunction

// v25f Rush: las técnicas con tiers suben solas al tier del mapa (T2 al empezar el mapa 2), como las armas.
function Rush_TecSubir takes integer p returns nothing
    local integer x
    local integer t = Etapa_Hechas + 1
    call Tec_Rango(p)
    set x = Tec_A
    loop
        exitwhen x >= Tec_A + Tec_N
        if Tec_T6[x] > 0. and Tec_Niv[p * 200 + x] > 0 and Tec_Niv[p * 200 + x] < IMinBJ(Tec_Max[x], t) then
            set Tec_Niv[p * 200 + x] = IMinBJ(Tec_Max[x], t)
        endif
        set x = x + 1
    endloop
    call Tec_Aplicar(p)
endfunction

// v24q: al cerrar un mapa (Ronda_AlTerminar): tiers de todas las armas y mutaciones de nivel 1.
''')
cambia('''            set Her_CartasT1 = Her_SubirT1(p)
        endif''', '''            set Her_CartasT1 = Her_SubirT1(p)
            if Rush_Modo then
                call Rush_TecSubir(p)
            endif
        endif''')
cambia('''    loop
        exitwhen x > 150
        if Mut_Es(x) and Mut_Nivel[x] == 1 then''', '''    if Rush_Modo then
        call Rush_Mutaciones()
        return
    endif
    loop
        exitwhen x > 150
        if Mut_Es(x) and Mut_Nivel[x] == 1 then''')

# --- Sin panel de la Mutación Evo ---
cambia('''    local sound snd
    call Cua_Recuento()''', '''    local sound snd
    // v25f Rush: sin votación ni resultados de la Mutación Evo (las mutaciones suben solas por mapa).
    if Rush_Modo then
        call Cua_MuestraFin()
        return
    endif
    call Cua_Recuento()''')

# --- Resultados un 50 % más rápidos ---
cambia('''    call Mvp_Tick()
    set Punt_T = Punt_T + 0.01
''', '''    call Mvp_Tick()
    // v25f Rush: el recuento y el MVP, un 50 % más rápidos.
    if Rush_Modo then
        set Punt_T = Punt_T + 0.015
    else
        set Punt_T = Punt_T + 0.01
    endif
''')

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v25f: Rush Mode fase 1')
