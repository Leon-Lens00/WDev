#!/usr/bin/env python3
"""v27e (28/11/2026), sobre v27d. Plan: Proyect/docs/planes/devmission-v27e-waves-jefes-sobrecarga.md (Leon: "adelante
con la integracion completa"). Todo en Rush (Rush_Modo); el modo normal conserva lo de antes.

A. Waves: 5 por mapa (cada una junta los tipos de dos tandas antiguas), -35 % de unidades, vida de los comunes x2,5,
   +15 % por jugador de más; los dos jefes de la wave salen juntos al limpiarla y, muertos los dos, empieza sola la
   siguiente (sin cofre). Jefe A llama élites (3 + jugadores) y jefe B refuerzos (15 + jugadores), cada 30-35 s, la
   primera a la mitad. Cajas en cada wave, saliendo poco a poco, y curan del todo. Segundo tema con los jefes de la
   wave 3. Voz del final con cada jefe; fuera la voz 0 («¡Música, música!»). Fuera Espinas y las curaciones por
   segundo del jugador (Vampirismo, Regeneración, Segundo aliento). Runa +1.
B. Portales de los jefes (portales_v27e en este mismo archivo).
C. Sobrecarga en lugar de munición.
D. Cartas «Recomendado».
E. Presentación y barra con dos jefes.
F. Técnicas de Tauren y Cairne; limpieza de Cop_*.
Uso: v27e.py ENTRADA_V27D.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:200])
    src = src.replace(viejo, nuevo)


def cambia_crudo(viejo, nuevo):
    """Como cambia, con textos ya sacados del j (latin-1)."""
    global src
    assert src.count(viejo) == 1, src.count(viejo)
    src = src.replace(viejo, nuevo)


def funcion(nombre):
    """Texto de 'function nombre takes ... endfunction' (con su sangría)."""
    m = re.search(r'^( *)function ' + re.escape(nombre) + r' takes[^\n]*\n', src, re.M)
    assert m, nombre
    fin = src.index('\n' + m.group(1) + 'endfunction\n', m.end()) + len(m.group(1)) + len('endfunction\n') + 1
    return src[m.start():fin]


def tras_funcion(nombre, texto):
    global src
    f = funcion(nombre)
    assert src.count(f) == 1
    src = src.replace(f, f + '\n' + U(texto))


def antes_funcion(nombre, texto):
    global src
    f = funcion(nombre)
    assert src.count(f) == 1
    src = src.replace(f, U(texto) + '\n' + f)


def sustituye_funcion(nombre, texto):
    global src
    f = funcion(nombre)
    assert src.count(f) == 1
    src = src.replace(f, U(texto))


# ---------------------------------------------------------------------------------------------------------------- A
cambia('boolean Jefe_Libre = false\n', '''boolean Jefe_Libre = false
// v27e: segundo jefe de la wave (refuerzos), sus piezas y relojes; jefes muertos de la wave.
unit DevJefeB = null
effect DevJefeB_Fx = null
timer DevJefeB_Reloj = null
timer DevJefeB_Carga = null
unit array DevJefeB_Icono
unit array DevJefeB_Esfera
integer DevJefeB_Llamadas = 0
integer Ola_JefesMuertos = 0
unit DevWave_JefeDe = null
''')

# Wave actual del mapa (1..5) y tanda de la vida de sus jefes.
tras_funcion('Rush_Tanda', '''// v27e Rush: wave del mapa (1..5); sus jefes son los k 2w-2 (A) y 2w-1 (B), JefePres_Ronda = 2w-1.
function Ola_W takes nothing returns integer
    return IMinBJ(5, IMaxBJ(1, (JefePres_Ronda + 1) / 2))
endfunction

// v27e: tanda de la vida de los jefes: la wave + 5 en Rush (w1 = tanda 6 ... w5 = tanda 10).
function Jefe_TandaV takes nothing returns integer
    if Rush_Modo then
        return Ola_W() + 5
    endif
    return Rush_Tanda()
endfunction
''')

# Sorteo: en Rush los dos tipos nuevos de la wave se reparten el 35 %.
cambia('''            if m == 1 then
                set k=0
            elseif GetRandomInt(1, 100) <= 35 then
                set k=m - 1
            else
                set k=GetRandomInt(0, m - 2)
            endif
''', '''            if m == 1 then
                set k=0
            elseif Rush_Modo and m <= 2 then
                set k=GetRandomInt(0, m - 1)
            elseif Rush_Modo then
                // v27e: los dos tipos nuevos de la wave (m - 2 y m - 1) se reparten el 35 %.
                if GetRandomInt(1, 100) <= 35 then
                    set k=m - 1 - GetRandomInt(0, 1)
                else
                    set k=GetRandomInt(0, m - 3)
                endif
            elseif GetRandomInt(1, 100) <= 35 then
                set k=m - 1
            else
                set k=GetRandomInt(0, m - 2)
            endif
''')

cambia('''        set t=IMaxBJ(1, R2I(1.6875 * ( 4 + 2 * m ) * ( 1. + 0.25 * ( DevWave_Jug - 1 ) ) * ( 1. + RMinBJ(1., 0.2 * Cua_Activa[11]) ) + 0.5))
        call DevWave_Sorteo(m , t)
        // v25c: tope por fase, (8 + 0,5 × tanda de 1 jugador) × (1 + 0,25 (J − 1)), máximo 90.
        set DevWave_Limite=IMinBJ(R2I(( 8. + 0.5 * R2I(1.6875 * ( 4 + 2 * m ) + 0.5) ) * ( 1. + 0.25 * ( DevWave_Jug - 1 ) ) + 0.5), 90)
''', '''        // v27e Rush: la wave (m = 2w tipos) junta las tandas 2w - 1 y 2w, un 35 % menos; +15 % por jugador de más.
        if Rush_Modo then
            set t=IMaxBJ(1, R2I(0.65 * 1.6875 * ( 6 + 4 * m ) * ( 1. + 0.15 * ( DevWave_Jug - 1 ) ) * ( 1. + RMinBJ(1., 0.2 * Cua_Activa[11]) ) + 0.5))
        else
            set t=IMaxBJ(1, R2I(1.6875 * ( 4 + 2 * m ) * ( 1. + 0.25 * ( DevWave_Jug - 1 ) ) * ( 1. + RMinBJ(1., 0.2 * Cua_Activa[11]) ) + 0.5))
        endif
        call DevWave_Sorteo(m , t)
        // v25c: tope por fase, (8 + 0,5 × tanda de 1 jugador) × (1 + 0,25 (J − 1)), máximo 90.
        if Rush_Modo then
            set DevWave_Limite=IMinBJ(R2I(( 8. + 0.5 * R2I(0.65 * 1.6875 * ( 6 + 4 * m ) + 0.5) ) * ( 1. + 0.15 * ( DevWave_Jug - 1 ) ) + 0.5), 90)
        else
            set DevWave_Limite=IMinBJ(R2I(( 8. + 0.5 * R2I(1.6875 * ( 4 + 2 * m ) + 0.5) ) * ( 1. + 0.25 * ( DevWave_Jug - 1 ) ) + 0.5), 90)
        endif
''')

cambia('''        set DevWave_NTipos=k0 + 1
        loop
            exitwhen k >= n
            set DevWave_Tipo[k]=DevWave_TipoN(k)
            set DevWave_Perfil[k]=DevWave_PerfilN(k)
            set k=k + 1
        endloop
        set DevWave_Total=DevWave_Entrada(w , k0 + 1)
''', '''        set DevWave_NTipos=k0 + 1
        // v27e Rush: la wave 1 trae los tipos 0 y 1.
        if Rush_Modo then
            set DevWave_NTipos=IMinBJ(n, k0 + 2)
        endif
        loop
            exitwhen k >= n
            set DevWave_Tipo[k]=DevWave_TipoN(k)
            set DevWave_Perfil[k]=DevWave_PerfilN(k)
            set k=k + 1
        endloop
        set DevWave_Total=DevWave_Entrada(w , DevWave_NTipos)
''')
cambia('''        set DevWave_EliteE=k0
        set DevWave_ColaI=0
''', '''        set DevWave_EliteE=k0
        if Rush_Modo then
            set DevWave_EliteE=DevWave_NTipos - 1
        endif
        set DevWave_ColaI=0
''')
cambia('''    function DevWave_Start takes integer n returns nothing
        local integer i= 0''', '''    function DevWave_Start takes integer n returns nothing
        local integer i= 0
        local real ritmo= 0.25''')
cambia('''        set w=s__Wave_create(40 , 15 , 0.25 / ( 1. + 0.25 * ( DevWave_Jug - 1 ) ) / ( 1 + Cua_Activa[9] ) , n , Ronda_TOTAL)''',
       '''        // v27e Rush: goteo +15 % por jugador de más (antes +25 %).
        if Rush_Modo then
            set ritmo=0.15
        endif
        set w=s__Wave_create(40 , 15 , 0.25 / ( 1. + ritmo * ( DevWave_Jug - 1 ) ) / ( 1 + Cua_Activa[9] ) , n , Ronda_TOTAL)''')

# Puerta de los jefes: en Rush salen los dos de la wave cuando no queda ningún común suyo (vivo o por salir).
antes_funcion('s__Wave_killGatePassed', '''        // v27e: ¿quedan comunes de la wave (grupos 700 + k) vivos o por salir?
        function Ola_Limpia takes integer this returns boolean
            local integer i= 0
            local integer s
            loop
                exitwhen i >= s__Wave_slotCount[this]
                set s=s___Wave_slots[s__Wave_slots[this]+i]
                if s != 0 and s__WaveSlot_slotGroupId[s] >= 700 and s__WaveSlot_slotGroupId[s] < 800 and ( s__WaveSlot_remaining[s] > 0 or s__WaveSlot_active[s] > 0 ) then
                    return false
                endif
                set i=i + 1
            endloop
            return true
        endfunction''')
cambia('''            if s__WaveSlot_isBoss[s] then
                if not ( Jefe_Libre and s__WaveSlot_killGate[s] == Jefe_Pend ) then
''', '''            if s__WaveSlot_isBoss[s] then
                // v27e Rush: los dos jefes de la wave (Jefe_Pend y Jefe_Pend - 1) al no quedar comunes.
                if Rush_Modo and not Jefe_Libre and ( s__WaveSlot_killGate[s] == Jefe_Pend or s__WaveSlot_killGate[s] == Jefe_Pend - 1 ) and Ola_Limpia(this) then
                    set Jefe_Libre=true
                endif
                if not ( Jefe_Libre and ( s__WaveSlot_killGate[s] == Jefe_Pend or ( Rush_Modo and s__WaveSlot_killGate[s] == Jefe_Pend - 1 ) ) ) then
''')
cambia('''            if Fase_Muertos * 2 > Fase_Total then
''', '''            // v27e Rush: todas (antes la mitad).
            if Fase_Muertos * 2 > Fase_Total and ( not Rush_Modo or Fase_Muertos >= Fase_Total ) then
''')

# Punto de salida de las llamadas: B (800 + k) y las élites de A (1100 + k).
cambia('''            set DevWave_DesdeJefe=s__WaveSlot_slotGroupId[s] >= 800 and s__WaveSlot_slotGroupId[s] < 900 and DevJefe != null and GetUnitTypeId(DevJefe) != 0 and GetWidgetLife(DevJefe) > 0.405 and not IsUnitHidden(DevJefe)
            if DevWave_DesdeJefe then
                set s__Wave_spawnX[this]=GetUnitX(DevJefe)
                set s__Wave_spawnY[this]=GetUnitY(DevJefe)''', '''            // v27e Rush: los refuerzos (800 + k) salen del jefe B y las élites llamadas (1100 + k) del A.
            set DevWave_JefeDe=DevJefe
            if Rush_Modo and s__WaveSlot_slotGroupId[s] < 900 then
                set DevWave_JefeDe=DevJefeB
            endif
            set DevWave_DesdeJefe=( ( s__WaveSlot_slotGroupId[s] >= 800 and s__WaveSlot_slotGroupId[s] < 900 ) or ( s__WaveSlot_slotGroupId[s] >= 1100 and s__WaveSlot_slotGroupId[s] < 1200 ) ) and DevWave_JefeDe != null and GetUnitTypeId(DevWave_JefeDe) != 0 and GetWidgetLife(DevWave_JefeDe) > 0.405 and not IsUnitHidden(DevWave_JefeDe)
            if DevWave_DesdeJefe then
                set s__Wave_spawnX[this]=GetUnitX(DevWave_JefeDe)
                set s__Wave_spawnY[this]=GetUnitY(DevWave_JefeDe)''')

# Las élites llamadas por el jefe A no gastan la cola de élites previstas.
cambia('''        elseif DevWave_ColaI < DevWave_ColaF then
            set p=DevWave_ColaP[DevWave_ColaI]''', '''        elseif DevWave_ColaI < DevWave_ColaF and LoadInteger(DevWave_HT, GetHandleId(u), 3) < 1100 then
            set p=DevWave_ColaP[DevWave_ColaI]''')
# Vida del jefe-élite de la wave 1: la de los jefes (tanda w + 5).
cambia('''        if IsWaveEventBoss() then
            set n=R2I(( 0.50 * ( 400. + 1200. * Rush_Tanda() ) * IMaxBJ(1, DevWave_Jug) - 320. ) / 10. + 0.5)
        endif''', '''        if IsWaveEventBoss() then
            set n=R2I(( 0.50 * ( 400. + 1200. * Rush_Tanda() ) * IMaxBJ(1, DevWave_Jug) - 320. ) / 10. + 0.5)
            // v27e Rush: la élite que sale como jefe A de la wave 1, con la vida de un jefe (2000 + 169 (t - 2), t = w + 5).
            if Rush_Modo then
                set n=R2I(( ( 2000. + 169. * ( Jefe_TandaV() - 2 ) ) * IMaxBJ(1, Jefe_JugVida) - 320. ) / 10. + 0.5)
            endif
        endif''')

# Vida de comunes (x2,5) y de los refuerzos (la misma para todos), y de los jefes (tanda w + 5).
tras_funcion('Vida_Comun', '''// v27e: vida base del común u del tipo k: en Rush x2,5 (1,25 × Vida_Comun; antes 0,5). Los refuerzos del jefe B
// (grupos 800 + k) y los de los portales (Por_Creando), todos la misma: la del tipo más duro de la wave.
function Vida_ComunR takes unit u, integer k returns real
    local integer g = LoadInteger(DevWave_HT, GetHandleId(u), 3)
    local integer w
    if not Rush_Modo then
        return 0.5 * Vida_Comun(k)
    endif
    if Por_Creando or ( g >= 800 and g < 900 ) then
        set w = Ola_W()
        return 1.25 * RMaxBJ(Vida_Comun(2 * w - 2), Vida_Comun(2 * w - 1))
    endif
    return 1.25 * Vida_Comun(k)
endfunction
''')
cambia('''        call BM_VidaMax(u, R2I(GetUnitState(u, UNIT_STATE_MAX_LIFE) * (0.5 * Vida_Comun(k) / Bono_Base(u) - 1.) + 0.5))
        call SetWidgetLife(u, GetUnitState(u, UNIT_STATE_MAX_LIFE))
    elseif g == 0 and RazaJ_K(id) >= 0 and Rush_Tanda() >= 2 then
        call BM_VidaMax(u, R2I(GetUnitState(u, UNIT_STATE_MAX_LIFE) * ((2000. + 169. * (Rush_Tanda() - 2)) / (400. + 1200. * Rush_Tanda()) - 1.) + 0.5))''',
       '''        call BM_VidaMax(u, R2I(GetUnitState(u, UNIT_STATE_MAX_LIFE) * (Vida_ComunR(u, k) / Bono_Base(u) - 1.) + 0.5))
        call SetWidgetLife(u, GetUnitState(u, UNIT_STATE_MAX_LIFE))
    elseif g == 0 and RazaJ_K(id) >= 0 and Jefe_TandaV() >= 2 then
        // v27e: base del w3u del jefe k, 400 + 1200 (k + 1) (antes con la tanda, que era la misma).
        call BM_VidaMax(u, R2I(GetUnitState(u, UNIT_STATE_MAX_LIFE) * ((2000. + 169. * (Jefe_TandaV() - 2)) / (400. + 1200. * (RazaJ_K(id) + 1)) - 1.) + 0.5))''')
# Unidades de portal de otra raza: tipo k de su raza.
cambia('''    local integer k = Mut_Comun(id)
    local integer g = 2
''', '''    local integer k = Mut_Comun(id)
    local integer g = 2
''')
cambia('''    elseif k < 0 then
        set u = null
        return
    endif
    // Jefe.''', '''    elseif k < 0 and Por_Creando then
        // v27e: unidad de portal de otro mapa: su tipo en su raza.
        set k = Por_K
    elseif k < 0 then
        set u = null
        return
    endif
    // Jefe.''')

# Sin cofre del jefe en Rush.
cambia('''    elseif RazaJ_K(id) >= 0 or u == Jefe_Elite then
        // v24l: cada jefe, 1 bolsa (antes 3).''', '''    elseif not Rush_Modo and ( RazaJ_K(id) >= 0 or u == Jefe_Elite ) then
        // v27e: en Rush el jefe ya no deja cofre; la wave siguiente empieza sola (Ola_Siguiente).
        // v24l: cada jefe, 1 bolsa (antes 3).''')

# Fase siguiente: en Rush los tipos de la wave y sin el segundo tema (sale con los jefes de la wave 3).
cambia('''    set m = IMinBJ(Ronda_Numero, IMaxBJ(1, JefePres_Ronda))
    set DevWave_NTipos = m''', '''    set m = IMinBJ(Ronda_Numero, IMaxBJ(1, JefePres_Ronda))
    // v27e Rush: la wave w trae los tipos 0..2w - 1.
    if Rush_Modo then
        set m = IMinBJ(Ronda_Numero, 2 * Ola_W())
    endif
    set DevWave_NTipos = m''')
cambia('''    if Rush_Modo and m >= 6 and not Rush_TemaB then''', '''    // v27e: en Rush lo pone DevJefe_Aparece con los jefes de la wave 3.
    if not Rush_Modo and m >= 6 and not Rush_TemaB then''')
tras_funcion('Fase_Siguiente', '''// v27e Rush: muertos los dos jefes de la wave, la siguiente (en Village Protectors, tras cruzar de tramo al acabar
// las waves 2 y 3). Desde DevJefe_Muere por nombre.
function Ola_Siguiente takes nothing returns nothing
    set Ola_JefesMuertos = 0
    if Jefe_Pend <= 2 then
        set Jefe_Pend = 0
        return
    endif
    set Jefe_Pend = Jefe_Pend - 2
    set JefePres_Ronda = JefePres_Ronda + 2
    set JefePres_Lista = false
    set Jefe_Libre = false
    call Recarga_Ronda()
    call ExecuteFunc("JefePres_Precargar")
    if Esc_Elegido == 3 and ( ( Tramo == 0 and JefePres_Ronda >= 4 ) or ( Tramo == 1 and JefePres_Ronda >= 7 ) ) then
        set Jefe_Espera = true
        set Tramo_Cogida = false
        call ExecuteFunc("Tramo_Esperar")
    else
        call Fase_Siguiente()
    endif
endfunction
''')

# Cajas: en Rush cada wave, saliendo poco a poco (todas en la 5); curan del todo.
cambia('''function Recarga_Ronda takes nothing returns nothing
    local integer z
    local integer p
    set z=0
    loop
        exitwhen z >= Esc_RecN[Esc_Elegido]
        set Recarga_On[z]=true
        set z=z + 1
    endloop''', '''function Recarga_Ronda takes nothing returns nothing
    local integer z
    local integer p
    // v27e Rush: en la wave w, las primeras ceil(N w / 5) cajas (todas en la 5).
    local integer n = Esc_RecN[Esc_Elegido]
    if Rush_Modo then
        set n = IMaxBJ(1, (Esc_RecN[Esc_Elegido] * Ola_W() + 4) / 5)
    endif
    set z=0
    loop
        exitwhen z >= Esc_RecN[Esc_Elegido]
        set Recarga_On[z]=z < n
        set z=z + 1
    endloop''')
cambia('''    call DevTienda_Subir()
    call Recarga_Ronda()
    call DevWave_Start(Ronda_Numero)''', '''    call DevTienda_Subir()
    // v27e: la wave 1 (las cajas cuentan con ella).
    set JefePres_Ronda = 1
    set Ola_JefesMuertos = 0
    set DevJefeB_Llamadas = 0
    call Recarga_Ronda()
    call DevWave_Start(Ronda_Numero)''')

# Voz del final: con cada jefe (DevJefe_Muere), no al acabar la oleada.
cambia('''        // v23n: la última muerte de la oleada siempre suelta una voz.
        call Peru_Final()''', '''        // v23n: la última muerte de la oleada siempre suelta una voz. v27e Rush: con cada jefe (DevJefe_Muere).
        if not Rush_Modo then
            call Peru_Final()
        endif''')
# Fuera la voz 0 («¡Música, música!»): ni su sonido ni su duración ni su texto; el sorteo va de 1 a Peru_N - 1.
cambia('    set Peru_Dur[0] = 5.00\n', '')
cambia('    set Peru_Txt[0] = "¡Música, música!"\n', '    // v27e: sin la voz 0 («¡Música, música!»; Leon).\n')
cambia('''    loop
        exitwhen i >= Peru_N
        if i < 9 then
            set Peru_H[i] = CreateSound("war3mapImported\\\\PeruVoz0"''', '''    set i = 1
    loop
        exitwhen i >= Peru_N
        if i < 9 then
            set Peru_H[i] = CreateSound("war3mapImported\\\\PeruVoz0"''')
cambia('''    if Peru_Ult < 0 then
        set i = GetRandomInt(0, Peru_N - 1)
    else
        set i = GetRandomInt(0, Peru_N - 2)
        if i >= Peru_Ult then
            set i = i + 1
        endif
    endif''', '''    // v27e: de 1 a Peru_N - 1 (sin la voz 0).
    if Peru_Ult < 1 then
        set i = GetRandomInt(1, Peru_N - 1)
    else
        set i = GetRandomInt(1, Peru_N - 2)
        if i >= Peru_Ult then
            set i = i + 1
        endif
    endif''')

# Fuera Espinas en Rush (mutación automática 13).
cambia('''        set x = Mut_V[i]
        loop
            exitwhen Mut_Nivel[x] >= IMinBJ(7, Etapa_Hechas)
            call Mut_Subir(x)
        endloop''', '''        set x = Mut_V[i]
        loop
            // v27e: sin Espinas (Leon).
            exitwhen x == 13
            exitwhen Mut_Nivel[x] >= IMinBJ(7, Etapa_Hechas)
            call Mut_Subir(x)
        endloop''')

# Fuera las curaciones por segundo del jugador en Rush: Vampirismo, Regeneración y Segundo aliento pasan a Filo,
# Golpe de suerte e Imán en las mejoras automáticas; y por si quedara alguna, sin efecto.
cambia('''    elseif j == 2 then
        return 121
    elseif j == 3 then
        return 122
    elseif j == 4 then
        return 123
    elseif j == 5 then
        return 125
    endif
    return 126''', '''    elseif j == 2 then
        // v27e: sin curaciones por segundo (Leon): Filo, Golpe de suerte e Imán en lugar de Regeneración,
        // Vampirismo y Segundo aliento.
        return 20
    elseif j == 3 then
        return 122
    elseif j == 4 then
        return 23
    elseif j == 5 then
        return 19
    endif
    return 126''')
cambia('''function Car_HerDes takes integer x, integer v returns string
    if x == 121 then''', '''function Car_HerDes takes integer x, integer v returns string
    // v27e: las que sustituyen a las curaciones en Rush.
    if x == 20 then
        return "+" + I2S(v) + " % de daño de|ntus armas."
    elseif x == 23 then
        return "+" + I2S(v) + " % de probabilidad|nde crítico."
    elseif x == 19 then
        return "+" + I2S(v) + " de radio para coger|nbolsas, cajas y runas."
    endif
    if x == 121 then''')
cambia('''        if Vamp_Reg[p] > 0. and UnitAlive(Game_Hero[p]) then''', '''        if Vamp_Reg[p] > 0. and UnitAlive(Game_Hero[p]) and not Rush_Modo then''')
cambia('''        if Her_CuraK[p] > 0 and UnitAlive(Game_Hero[p]) then''', '''        if Her_CuraK[p] > 0 and UnitAlive(Game_Hero[p]) and not Rush_Modo then''')
cambia('''                if Her_Robo[k] > 0. and UnitAlive(Game_Hero[k]) then''', '''                if Her_Robo[k] > 0. and UnitAlive(Game_Hero[k]) and not Rush_Modo then''')

# Runa de las élites: +1 de vida máxima (antes +2).
cambia('''        call BM_VidaMax(h, 2)
        set Her_CVida[p] = Her_CVida[p] + 2
        call SetWidgetLife(h, GetWidgetLife(h) + 2.)''', '''        // v27e: +1 (antes +2; Leon).
        call BM_VidaMax(h, 1)
        set Her_CVida[p] = Her_CVida[p] + 1
        call SetWidgetLife(h, GetWidgetLife(h) + 1.)''')

# ---- Jefes A y B.
cambia('''function DevJefe_Limpiar takes nothing returns nothing
    local integer p= 0
    if DevJefe_Fx != null then''', '''function DevJefe_Limpiar takes nothing returns nothing
    local integer p= 0
    // v27e: sus portales se van con él.
    call ExecuteFunc("Por_QuitarA")
    if DevJefe_Fx != null then''')
cambia('''    if DevJefe_Reloj != null then
        call PauseTimer(DevJefe_Reloj)
        call PauseTimer(DevJefe_Carga)
        call PauseTimer(DevJefe_Mira)
    endif''', '''    // v27e: DevJefe_Mira sigue mientras viva el otro jefe (lo para DevJefe_Mirar).
    if DevJefe_Reloj != null then
        call PauseTimer(DevJefe_Reloj)
        call PauseTimer(DevJefe_Carga)
        call PauseTimer(DevJefe_Portal)
    endif''')
tras_funcion('DevJefe_Vivo', '''function DevJefeB_Limpiar takes nothing returns nothing
    local integer p= 0
    call ExecuteFunc("Por_QuitarB")
    if DevJefeB_Fx != null then
        call DestroyEffect(DevJefeB_Fx)
        set DevJefeB_Fx=null
    endif
    if DevJefeB != null and GetUnitTypeId(DevJefeB) != 0 then
        call PauseUnit(DevJefeB, false)
    endif
    set DevJefeB=null
    if DevJefeB_Reloj != null then
        call PauseTimer(DevJefeB_Reloj)
        call PauseTimer(DevJefeB_Carga)
        call PauseTimer(DevJefeB_Portal)
    endif
    loop
        exitwhen p > 11
        if DevJefeB_Icono[p] != null then
            call RemoveUnit(DevJefeB_Icono[p])
            call RemoveUnit(DevJefeB_Esfera[p])
            set DevJefeB_Icono[p]=null
            set DevJefeB_Esfera[p]=null
        endif
        set p=p + 1
    endloop
endfunction

function DevJefeB_Vivo takes nothing returns boolean
    return DevJefeB != null and GetUnitTypeId(DevJefeB) != 0 and GetWidgetLife(DevJefeB) > 0.405
endfunction

// v27e: el jefe vivo que lleva la luz (A, o B si A ya murió).
function DevJefe_Luz takes nothing returns unit
    if DevJefe_Vivo() then
        return DevJefe
    elseif DevJefeB_Vivo() then
        return DevJefeB
    endif
    return null
endfunction
''')

# Jefe A en Rush: élites surtidas de la wave y anteriores (tipos 0..NTipos - 1), 3 + jugadores, desde él.
cambia('''    // v14zl: la primera llamada trae la élite del tipo nuevo de la ronda, una por jugador.
    if DevJefe_Llamadas == 1 then
        call DevWave_Elite(DevWave_NTipos - 1)
    endif''', '''    // v27e Rush: 3 élites + 1 por jugador, surtidas de la wave y de las anteriores del mapa (grupos 1100 + k).
    if Rush_Modo then
        call Sorteo_Elites(3 + IMaxBJ(1, DevWave_Jug))
        set d=null
        return
    endif
    // v14zl: la primera llamada trae la élite del tipo nuevo de la ronda, una por jugador.
    if DevJefe_Llamadas == 1 then
        call DevWave_Elite(DevWave_NTipos - 1)
    endif''')
antes_funcion('DevJefe_Aplicar', '''// v27e: c élites al azar de los tipos 0..NTipos - 1 (los de la wave y anteriores), desde el jefe A.
function Sorteo_Elites takes integer c returns nothing
    local integer i = 0
    local integer k
    local integer array n
    loop
        exitwhen i >= 10
        set n[i] = 0
        set i = i + 1
    endloop
    set i = 0
    loop
        exitwhen i >= c
        set k = GetRandomInt(0, IMaxBJ(0, DevWave_NTipos - 1))
        set n[k] = n[k] + 1
        set i = i + 1
    endloop
    set k = 0
    loop
        exitwhen k >= 10
        if n[k] > 0 then
            call WaveUpsertSlotExByPlayer(Ronda_Wave , 1100 + k , 'ze00' + Raza * 256 + k , n[k] , false , 9999 , 2 , 17 , - 1 , false , Player(WAVE_DEFAULT_OWNER_MIN) , DevWave_PerfilE(k) , 0 , 0 , 1.)
        endif
        set k = k + 1
    endloop
endfunction
''')
cambia('''    // v25a: cada 20-25 s (antes 41,5-51,5). v26x: cada 25-30 s (Leon).
    call TimerStart(DevJefe_Reloj, 1.5 + GetRandomReal(23.5, 28.5), false, function DevJefe_Llamar)''',
       '''    // v25a: cada 20-25 s (antes 41,5-51,5). v26x: cada 25-30 s (Leon). v27e Rush: 30-35 s.
    if Rush_Modo then
        call TimerStart(DevJefe_Reloj, 1.5 + GetRandomReal(28.5, 33.5), false, function DevJefe_Llamar)
    else
        call TimerStart(DevJefe_Reloj, 1.5 + GetRandomReal(23.5, 28.5), false, function DevJefe_Llamar)
    endif''')
cambia('''    call SetTextTagText(t, "llamando refuerzos", 0.020)
    call SetTextTagPosUnit(t, DevJefe, 120.)''', '''    // v27e Rush: el A llama élites.
    if Rush_Modo then
        call SetTextTagText(t, "llamando élites", 0.020)
    else
        call SetTextTagText(t, "llamando refuerzos", 0.020)
    endif
    call SetTextTagPosUnit(t, DevJefe, 120.)''')

# Jefe B: refuerzos (15 + jugadores) de los tipos de la wave, más duros (Vida_ComunR), desde él.
tras_funcion('DevJefe_Llamar', '''// v27e: llamada del jefe B: 15 comunes + 1 por jugador, tipos sorteados de la wave (grupos 800 + k).
function DevJefeB_Aplicar takes nothing returns nothing
    local integer k
    local integer e
    if DevJefeB_Fx != null then
        call DestroyEffect(DevJefeB_Fx)
        set DevJefeB_Fx=null
    endif
    if not DevJefeB_Vivo() then
        return
    endif
    call PauseUnit(DevJefeB, false)
    if Ronda_Wave == 0 or not s__Wave_isOperational(Ronda_Wave) then
        return
    endif
    call DestroyEffect(AddSpecialEffectTarget("Abilities\\\\Spells\\\\Human\\\\Resurrect\\\\ResurrectTarget.mdl", DevJefeB, "origin"))
    set DevJefeB_Llamadas=DevJefeB_Llamadas + 1
    call DevWave_Sorteo(DevWave_NTipos , 15 + IMaxBJ(1, DevWave_Jug))
    set k=0
    loop
        exitwhen k >= DevWave_NTipos
        set e=DevWave_Sort[k]
        if e > 0 then
            call WaveUpsertSlotExByPlayer(Ronda_Wave , 800 + k , DevWave_Tipo[k] , e , false , 9999 , 1 , 1 , - 1 , false , Player(WAVE_DEFAULT_OWNER_MIN) , DevWave_Perfil[k] , 0 , 0 , 1.)
        endif
        set k=k + 1
    endloop
endfunction

function DevJefeB_Llamar takes nothing returns nothing
    local texttag t
    local string anim= "attack"
    local integer id
    if not DevJefeB_Vivo() or Ronda_Wave == 0 or not s__Wave_isOperational(Ronda_Wave) then
        return
    endif
    set id=GetUnitTypeId(DevJefeB)
    if id == 'nj05' or id == 'nj06' or id == 'nj08' then
        set anim="spell"
    endif
    call IssueImmediateOrder(DevJefeB, "stop")
    call SetUnitAnimation(DevJefeB, anim)
    call QueueUnitAnimation(DevJefeB, "stand")
    call PauseUnit(DevJefeB, true)
    set DevJefeB_Fx=AddSpecialEffectTarget("war3mapImported\\\\Bondage Blue SD.mdx", DevJefeB, "origin")
    set t=CreateTextTag()
    call SetTextTagText(t, "llamando refuerzos", 0.020)
    call SetTextTagPosUnit(t, DevJefeB, 120.)
    call SetTextTagVelocity(t, 0., 0.0125)
    call SetTextTagPermanent(t, false)
    call SetTextTagLifespan(t, 3.)
    call SetTextTagFadepoint(t, 2.25)
    call TimerStart(DevJefeB_Carga, 1.5, false, function DevJefeB_Aplicar)
    call TimerStart(DevJefeB_Reloj, 1.5 + GetRandomReal(28.5, 33.5), false, function DevJefeB_Llamar)
    set t=null
endfunction
''')

# DevJefe_Mirar: también el B; el reloj se para cuando no queda ninguno.
cambia('''    // v24w: la pieza de la luz sigue al jefe.
    if Luz_JefeU != null and Luz_JefeFx != null and DevJefe_Vivo() then
        call SetUnitX(Luz_JefeU, GetUnitX(DevJefe))
        call SetUnitY(Luz_JefeU, GetUnitY(DevJefe))
    endif''', '''    local unit j = DevJefe_Luz()
    // v24w: la pieza de la luz sigue al jefe. v27e: al A, o al B si el A murió.
    if Luz_JefeU != null and Luz_JefeFx != null and j != null then
        call SetUnitX(Luz_JefeU, GetUnitX(j))
        call SetUnitY(Luz_JefeU, GetUnitY(j))
    endif
    set j = null
    if DevJefeB != null and not DevJefeB_Vivo() then
        call DevJefeB_Limpiar()
    endif''')
f = funcion('DevJefe_Mirar')
assert f.count('    if not DevJefe_Vivo() then\n') == 1 and f.endswith('endfunction\n')
cambia_crudo(f, f.replace('    if not DevJefe_Vivo() then\n', '    if DevJefe != null and not DevJefe_Vivo() then\n')[:-len('endfunction\n')] + '''    // v27e: el reloj sigue mientras quede alguno de los dos jefes.
    if DevJefe == null and DevJefeB == null then
        call PauseTimer(DevJefe_Mira)
    endif
endfunction
''')

sustituye_funcion('DevJefe_Aparece', '''function DevJefe_Aparece takes nothing returns nothing
    local integer p= 0
    local integer icono
    local unit u
    local boolean b
    if not IsWaveEventBoss() then
        return
    endif
    set u=GetWaveEventUnit()
    // v27e Rush: el de k impar (2w - 1) es el jefe B (refuerzos); el de k par, el A (élites).
    set b=Rush_Modo and ModuloInteger(DevFuego_Tipo(GetUnitTypeId(u)), 2) == 1
    // v23j: icono 'yi' r k del jefe 'zj' r k (también la élite del tipo 0, 'yi' r 0).
    set icono='yi00' + JefePres_Raza * 256 + IMaxBJ(0, DevFuego_Tipo(GetUnitTypeId(u)))
    if b then
        call DevJefeB_Limpiar()
        set DevJefeB=u
    else
        call DevJefe_Limpiar()
        set DevJefe=u
    endif
    // v24v: sin refuerzo de entrada (la fase entra con la bolsa); empieza a gastarse la batería; munición llena.
    // v27e: una vez por wave (el primero de los dos).
    if not Luz_Jefe then
        call Luz_JefeEmpieza()
    endif
    // v25m: sin munición al salir el jefe (sólo al morir).
    set Jefe_Libre = false
    // v24q: donde estaba la bolsa del jefe anterior.
    if Jefe_Mover then
        set Jefe_Mover = false
        call SetUnitPosition(u, Jefe_X, Jefe_Y)
    endif
    // v27e Rush: segundo tema con los jefes de la wave 3.
    if Rush_Modo and Ola_W() >= 3 and not Rush_TemaB then
        set Rush_TemaB = true
        if Ronda_TemaActual == null or Ronda_TemaN != Ronda_TemaIndice() then
            call Ronda_TemaParar()
            call Ronda_TemaEmpezar()
        endif
    endif
    // v22w: Segundo aliento al salir el jefe. v27e: en Rush no (sin curaciones por segundo).
    loop
        exitwhen p > 11 or Rush_Modo
        if Game_On[p] and Her_Aliento[p] > 0. then
            set Ali_Fin[p] = TimerGetElapsed(s__RapidPair_clock) + Her_Aliento[p]
            if Ali_Reloj == null then
                set Ali_Reloj = CreateTimer()
            endif
            call TimerStart(Ali_Reloj, 0.5, true, function Ali_Tic)
        endif
        set p = p + 1
    endloop
    set p = 0
    loop
        exitwhen p > 11
        if HealthBars__Bound[p] then
            // La esfera del tablero de estrategia, plana y rubí ('ubj0', esfera_v14g.py), de 60 px a distancia 397: escala
            // 60 × (0,544 / 718,19) × 397 / (2 × 78,54), como Boss_Fx. Sin partículas: el alfa local la oculta.
            if b then
                set DevJefeB_Icono[p]=HealthBars__Dummy(icono , p)
                call ShowUnit(DevJefeB_Icono[p], false)
                set DevJefeB_Esfera[p]=HealthBars__Dummy('ubj0' , p)
                call UnitAddAbility(DevJefeB_Esfera[p], s__Interface_LOCUST_ID)
                call UnitRemoveAbility(DevJefeB_Esfera[p], s__Interface_LOCUST_ID)
                call SetUnitScale(DevJefeB_Esfera[p], 60. * ( 0.544 / 718.18930543 ) * 397. / ( 2. * 78.54 ), 60. * ( 0.544 / 718.18930543 ) * 397. / ( 2. * 78.54 ), 60. * ( 0.544 / 718.18930543 ) * 397. / ( 2. * 78.54 ))
                call ShowUnit(DevJefeB_Esfera[p], false)
            else
                set DevJefe_Icono[p]=HealthBars__Dummy(icono , p)
                call ShowUnit(DevJefe_Icono[p], false)
                set DevJefe_Esfera[p]=HealthBars__Dummy('ubj0' , p)
                call UnitAddAbility(DevJefe_Esfera[p], s__Interface_LOCUST_ID)
                call UnitRemoveAbility(DevJefe_Esfera[p], s__Interface_LOCUST_ID)
                call SetUnitScale(DevJefe_Esfera[p], 60. * ( 0.544 / 718.18930543 ) * 397. / ( 2. * 78.54 ), 60. * ( 0.544 / 718.18930543 ) * 397. / ( 2. * 78.54 ), 60. * ( 0.544 / 718.18930543 ) * 397. / ( 2. * 78.54 ))
                call ShowUnit(DevJefe_Esfera[p], false)
            endif
        endif
        set p=p + 1
    endloop
    // v27e Rush: primera llamada y primer portal a la mitad de su intervalo (30-35 s y 20-25 s).
    if b then
        call TimerStart(DevJefeB_Reloj, GetRandomReal(15., 17.5), false, function DevJefeB_Llamar)
        call TimerStart(DevJefeB_Portal, GetRandomReal(10., 12.5), false, function Por_LanzarB)
    elseif Rush_Modo then
        call TimerStart(DevJefe_Reloj, GetRandomReal(15., 17.5), false, function DevJefe_Llamar)
        call TimerStart(DevJefe_Portal, GetRandomReal(10., 12.5), false, function Por_LanzarA)
    else
        call TimerStart(DevJefe_Reloj, GetRandomReal(15., 20.), false, function DevJefe_Llamar)
    endif
    call TimerStart(DevJefe_Mira, 0.03, true, function DevJefe_Mirar)
    set u=null
endfunction''')

sustituye_funcion('DevJefe_Muere', '''function DevJefe_Muere takes nothing returns nothing
    local unit u= GetWaveEventUnit()
    local boolean a= DevJefe != null and u == DevJefe
    local boolean b= DevJefeB != null and u == DevJefeB
    if not a and not b then
        set u=null
        return
    endif
    // v25d: premio del jefe (4 mejoras al azar por jugador).
    call ExecuteFunc("Premio_Dar")
    if Rush_Modo then
        // v27e: la voz del final de la wave suena con cada jefe, sobre él.
        set Peru_X = GetUnitX(u)
        set Peru_Y = GetUnitY(u)
        call Peru_Final()
        if a then
            call DevJefe_Limpiar()
        else
            call DevJefeB_Limpiar()
        endif
        // v27e: muertos los dos, batería llena y la wave siguiente (sin cofre).
        set Ola_JefesMuertos = Ola_JefesMuertos + 1
        if Ola_JefesMuertos >= 2 then
            call Luz_JefeFin()
            call ExecuteFunc("Ola_Siguiente")
        endif
        set u=null
        return
    endif
    // v25k: munición llena en todas las armas al derrotar al jefe. v25y: ya no; sólo las cajas.
    // v25m: cajas verdes otra vez.
    // v26n: sólo al empezar las tandas 2, 4, 6 y 8 (muere el jefe de la 1, 3, 5 o 7).
    if ModuloInteger(JefePres_Ronda, 2) == 1 and JefePres_Ronda <= 7 then
        call Recarga_Ronda()
    endif
    call DevJefe_Limpiar()
    // v24v: batería llena e ilimitada.
    call Luz_JefeFin()
    // v24i: si queda otro jefe, su presentación (la puerta del siguiente se abre con esta muerte).
    if Jefe_Pend > 1 then
        set Jefe_Pend = Jefe_Pend - 1
        set JefePres_Ronda = JefePres_Ronda + 1
        set JefePres_Lista = false
    else
        set Jefe_Pend = 0
    endif
    set u=null
endfunction''')

# Icono de borde del jefe B (como DevJefe_Poner).
f = funcion('DevJefe_Poner')
tras_funcion('DevJefe_Poner', f.replace('function DevJefe_Poner', 'function DevJefeB_Poner').replace('DevJefe', 'DevJefeB').replace('DevJefeB_Poner takes', 'DevJefeB_Poner takes'))
cambia('''            call DevJefe_Poner(p , cam)
''', '''            call DevJefe_Poner(p , cam)
            call DevJefeB_Poner(p , cam)
''')

# Luz y castigo: el jefe más cercano de los dos; la luz con DevJefe_Luz.
cambia('''    local boolean vivo = Luz_Jefe and DevJefe != null and GetUnitTypeId(DevJefe) != 0 and GetWidgetLife(DevJefe) > 0.405
    loop''', '''    local unit j = DevJefe_Luz()
    local boolean vivo = Luz_Jefe and j != null
    local real d2
    loop''')
cambia('''                set dx = GetUnitX(Game_Hero[p]) - GetUnitX(DevJefe)
                set dy = GetUnitY(Game_Hero[p]) - GetUnitY(DevJefe)
                set lejos = dx * dx + dy * dy > 2500. * 2500.''', '''                set dx = GetUnitX(Game_Hero[p]) - GetUnitX(j)
                set dy = GetUnitY(Game_Hero[p]) - GetUnitY(j)
                set lejos = dx * dx + dy * dy > 2500. * 2500.
                // v27e: lejos de los dos jefes.
                if lejos and DevJefeB_Vivo() then
                    set dx = GetUnitX(Game_Hero[p]) - GetUnitX(DevJefeB)
                    set dy = GetUnitY(Game_Hero[p]) - GetUnitY(DevJefeB)
                    set lejos = dx * dx + dy * dy > 2500. * 2500.
                endif''')
cambia('''    if not vivo then
        if Luz_JefeFx != null then
            call Luz_JefeQuitar()
        endif
        return
    endif
    if Luz_JefeU != null then
        call SetUnitX(Luz_JefeU, GetUnitX(DevJefe))
        call SetUnitY(Luz_JefeU, GetUnitY(DevJefe))
    endif''', '''    if not vivo then
        if Luz_JefeFx != null then
            call Luz_JefeQuitar()
        endif
        set j = null
        return
    endif
    if Luz_JefeU != null then
        call SetUnitX(Luz_JefeU, GetUnitX(j))
        call SetUnitY(Luz_JefeU, GetUnitY(j))
    endif''')
cambia('''                set Luz_JefeU = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'dumi', GetUnitX(DevJefe), GetUnitY(DevJefe), 0.)''',
       '''                set Luz_JefeU = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'dumi', GetUnitX(j), GetUnitY(j), 0.)''')
cambia('''            call SetUnitX(Luz_JefeU, GetUnitX(DevJefe))
            call SetUnitY(Luz_JefeU, GetUnitY(DevJefe))
            set Luz_JefeFx = AddSpecialEffectTarget(''', '''            call SetUnitX(Luz_JefeU, GetUnitX(j))
            call SetUnitY(Luz_JefeU, GetUnitY(j))
            set Luz_JefeFx = AddSpecialEffectTarget(''')
f = funcion('Luz_JefePaso')
cambia_crudo(f, f.replace('''            set Luz_JefeFx = AddSpecialEffectTarget("war3mapImported\\\\BatLuz" + I2S(n) + ".mdx", Luz_JefeU, "origin")
        endif
    endif
endfunction''', '''            set Luz_JefeFx = AddSpecialEffectTarget("war3mapImported\\\\BatLuz" + I2S(n) + ".mdx", Luz_JefeU, "origin")
        endif
    endif
    set j = null
endfunction'''))
# El jefe B también resiste el daño de las técnicas.
cambia('''            if GetTriggerUnit() == DevJefe and not Arm_DeArma then''', '''            if ( GetTriggerUnit() == DevJefe or ( DevJefeB != null and GetTriggerUnit() == DevJefeB ) ) and not Arm_DeArma then''')
cambia('''    elseif (DevJefe != null and u == DevJefe) or RazaJ_K(id) >= 0 or u == Jefe_Elite then''',
       '''    elseif (DevJefe != null and u == DevJefe) or (DevJefeB != null and u == DevJefeB) or RazaJ_K(id) >= 0 or u == Jefe_Elite then''', 2)
cambia('''    set DevJefe_Reloj = CreateTimer()
    set DevJefe_Carga = CreateTimer()
    set DevJefe_Mira = CreateTimer()''', '''    set DevJefe_Reloj = CreateTimer()
    set DevJefe_Carga = CreateTimer()
    set DevJefe_Mira = CreateTimer()
    set DevJefeB_Reloj = CreateTimer()
    set DevJefeB_Carga = CreateTimer()
    set DevJefe_Portal = CreateTimer()
    set DevJefeB_Portal = CreateTimer()''')

for _parte in ('v27e_b.py', 'v27e_c.py', 'v27e_d.py', 'v27e_e.py'):
    exec(compile(Path(__file__).with_name(_parte).read_text(encoding='utf-8'), _parte, 'exec'))

var = ''
mm = re.search(r'call Reg\("inicio v27d-([a-z0-9-]+)"\)', src)
if mm:
    var = mm.group(1)
    cambia('call Reg("inicio v27d-%s")' % var, 'call Reg("inicio v27e-%s")' % var)
for x, y in (('call PreloadGenEnd("lat\\\\v27d-1.txt")', 'call PreloadGenEnd("lat\\\\v27e-1.txt")'),
             ('"lat\\\\v27d-lan-j"', '"lat\\\\v27e-lan-j"'),
             ('"lat\\\\v27d-registro-j"', '"lat\\\\v27e-registro-j"')):
    assert src.count(x) <= 1, x
    src = src.replace(x, y)
assert 'v27d' not in re.sub(r'//[^\n]*', '', src), 'quedan nombres v27d'
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v27e: waves, dos jefes, portales, sobrecarga, cartas, presentación y técnicas', var and '(registro %s)' % var)
