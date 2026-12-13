#!/usr/bin/env python3
"""v35y (11/12/2026), sobre v35x. Leon:
- Torre: jefes en orden de dos en dos: tramo 1 wave 1 Chupetín y Sideral, wave 2 Faraón y Gahela; tramo 2 El Turry y
  Pio Chicken, Sideral bebasaurio y Susana; tramo 3 Pedro Castillo y Cuy Mágico, Spectrum 3XE y Nadacash; tramo 4
  LoconM17 y Toleshy, Colosus Naga y Jefe Centauro; tramo 5 Coloso del Mar y Boss, Mala'gaShai e Illidan demonio.
  Los diez primeros son los 'zjD' (minijefes con voz) y los diez últimos los 'zjT'.
- Vida de los jefes de la Torre según su tramo, igual en sus dos waves (la del w3u iba por su número); la vida Evo de
  los jefes, como mucho +10 % (era hasta +22 % con la carta de vida en la wave 2).
- Los comunes de la wave salen antes que los refuerzos de los jefes (antes los huecos nuevos de refuerzos ganaban el
  reparto, llenaban el tope y los comunes esperaban a que muriera el jefe). Portales y llamadas dejan sitio a los
  comunes que faltan por salir.
- Portales de la Torre: siempre 8 (5 de la Torre, uno por nivel con los tipos que estrena, y 3 de mapas jugados al
  azar, distintos), fijos durante la wave,
  3 enemigos cada uno cada 8 s con el tope.
- Prueba (--torre): al abrir el menú cuenta los 8 mapas como superados (Etapa_Hechas 8), entra solo en la Torre y al
  empezar la wave 1 sube todas las mejoras de la tienda (como -poderes) a cada jugador.
Uso: v35y.py IN.j OUT.j [--torre]
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
torre = sys.argv[3:] == ['--torre']
assert 'v35x:' in src and 'v35y' not in src and len(sys.argv) in (3, 4) and (len(sys.argv) == 3 or torre)


def r(a, b, n=1):
    global src
    a = a.encode('utf-8').decode('latin-1')
    b = b.encode('utf-8').decode('latin-1')
    assert src.count(a) == n, (src.count(a), a[:120])
    src = src.replace(a, b)


# ---- orden de los jefes de la Torre
orden = [2, 7, 3, 1, 4, 5, 8, 6, 0, 9, 5, 6, 7, 8, 2, 0, 4, 1, 3, 9]
r('''    if Esc_Elegido == 13 then
        set w = i / 2
        if ModuloInteger(i, 2) == 0 then
            return ( w / 2 ) * 2 + ModuloInteger(w, 2)
        endif
        return ( w / 2 ) * 2 + 1 - ModuloInteger(w, 2)
    endif''', '''    if Esc_Elegido == 13 then
        // v35y: de dos en dos por wave (Leon); los 10 primeros 'zjD', los 10 últimos 'zjT' (Jefe_Nuevo).
        set w = IMaxBJ(0, IMinBJ(19, i))
        return S2I(SubString("''' + ''.join(map(str, orden)) + '''", w, w + 1))
    endif''')
r('''function Jefe_Nuevo takes integer w returns boolean
    return Esc_Elegido == 13 and ( ( ModuloInteger(w, 2) == 1 and w < 8 ) or w == 8 )''',
  '''function Jefe_Nuevo takes integer w returns boolean
    // v35y: las waves 6-10 de la Torre (tramo 3 wave 2 en adelante).
    return Esc_Elegido == 13 and w >= 5''')

# ---- vida de los jefes de la Torre por tramo
r('''function DevJefe_Aparece takes nothing returns nothing
    local integer p= 0''', '''// v35y: Torre: vida del jefe la de su tramo, igual en sus dos waves (el w3u la sube con su número k: 11226 + 419,5 por
// cada par). Conserva la proporción de los jugadores (Rdjv).
function Jefe_VidaTorre takes unit u returns nothing
    local integer id = GetUnitTypeId(u)
    local integer k = - 1
    local real b
    local real hp = GetUnitState(u, UNIT_STATE_MAX_LIFE)
    local real d
    if id >= 'zjD0' and id <= 'zjD9' then
        set k = id - 'zjD0'
    elseif id >= 'zjT0' and id <= 'zjT9' then
        set k = id - 'zjT0'
    endif
    if k < 0 or hp <= 0. then
        return
    endif
    set b = 11226. + 419.5 * ( k / 2 )
    set d = ( 11226. + 419.5 * ( ( Ola_W() - 1 ) / 2 ) - b ) * hp / b
    if d >= 1. then
        call BM_VidaMax(u, R2I(d + 0.5))
    elseif d <= - 1. then
        call BM_VidaMax(u, - R2I(- d + 0.5))
    else
        return
    endif
    call SetWidgetLife(u, GetUnitState(u, UNIT_STATE_MAX_LIFE))
endfunction

function DevJefe_Aparece takes nothing returns nothing
    local integer p= 0''')
r('''    set u=GetWaveEventUnit()
    // v27e Rush: el de k impar (2w - 1) es el jefe B (refuerzos); el de k par, el A (élites).''',
  '''    set u=GetWaveEventUnit()
    if Esc_Elegido == 13 then
        call Jefe_VidaTorre(u)
    endif
    // v27e Rush: el de k impar (2w - 1) es el jefe B (refuerzos); el de k par, el A (élites).''')
r('''    if vida > 0. then
        // v30m: sobre la vida base (Bono_Base), no sobre la que ya subieron otras mejoras.''', '''    // v35y: en los jefes, como mucho +10 % (Leon: que no escale mucho en la wave 2).
    if g == 0 and vida > 0.1 then
        set vida = 0.1
    endif
    if vida > 0. then
        // v30m: sobre la vida base (Bono_Base), no sobre la que ya subieron otras mejoras.''')

# ---- reparto: los comunes antes que los refuerzos
r('''            local integer maxPrio= 0
            local real f
            local real bestF= 0.''', '''            local integer maxPrio= 0
            local integer pr
            local integer gr
            local real f
            local real bestF= 0.''')
r('''                    set f=I2R(s__WaveSlot_remaining[s]) / I2R(IMaxBJ(1, s__WaveSlot_total[s]))
                    if best == 0 or s__WaveSlot_priority[s] > maxPrio or ( s__WaveSlot_priority[s] == maxPrio and f > bestF ) then
                        set best=s
                        set maxPrio=s__WaveSlot_priority[s]''', '''                    set f=I2R(s__WaveSlot_remaining[s]) / I2R(IMaxBJ(1, s__WaveSlot_total[s]))
                    // v35y: los refuerzos de los jefes (800-899, 1100-1299 de prioridad 1) tras los comunes.
                    set pr=s__WaveSlot_priority[s]
                    set gr=s__WaveSlot_slotGroupId[s]
                    if pr == 1 and ( ( gr >= 800 and gr < 900 ) or ( gr >= 1100 and gr < 1300 ) ) then
                        set pr=0
                    endif
                    if best == 0 or pr > maxPrio or ( pr == maxPrio and f > bestF ) then
                        set best=s
                        set maxPrio=pr''')
r('''function Por_Sacar takes integer i returns nothing''', '''// v35y: comunes de la wave w que faltan por salir (grupos 700-799 y 980-989).
function Ola_PendC takes integer w returns integer
    local integer i = 0
    local integer n = 0
    local integer s
    local integer g
    if w == 0 then
        return 0
    endif
    loop
        exitwhen i >= s__Wave_slotCount[w]
        set s = s___Wave_slots[s__Wave_slots[w] + i]
        set g = s__WaveSlot_slotGroupId[s]
        if not s__WaveSlot_isBoss[s] and ( ( g >= 700 and g < 800 ) or ( g >= 980 and g < 990 ) ) then
            set n = n + IMaxBJ(0, s__WaveSlot_remaining[s])
        endif
        set i = i + 1
    endloop
    return n
endfunction

function Por_Sacar takes integer i returns nothing''')
r('''        exitwhen DevWave_Limite > 0 and s__Wave_activeOnMap[Ronda_Wave] >= DevWave_Limite
        set o = DevWave_Dueno(Ronda_Wave)''', '''        // v35y: dejando sitio a los comunes que faltan.
        exitwhen DevWave_Limite > 0 and s__Wave_activeOnMap[Ronda_Wave] + Ola_PendC(Ronda_Wave) >= DevWave_Limite
        set o = DevWave_Dueno(Ronda_Wave)''')
r('''    if s__Wave_activeOnMap[w] >= 140 or ( DevWave_Limite > 0 and s__Wave_activeOnMap[w] >= DevWave_Limite ) then
        return
    endif
    set o = DevWave_Dueno(w)''', '''    if s__Wave_activeOnMap[w] >= 140 or ( DevWave_Limite > 0 and s__Wave_activeOnMap[w] + Ola_PendC(w) >= DevWave_Limite ) then
        return
    endif
    set o = DevWave_Dueno(w)''')

# ---- portales de la Torre: 8 (5 de la Torre, 3 de mapas jugados), 3 enemigos cada 8 s
r('''function Ptl_Abrir takes nothing returns nothing
    local integer n = IMinBJ(7, 3 + Tramo)
    local integer intentos = 0''', '''// v35y: escenario del portal i: 0-4 la Torre; 5-7 mapas jugados al azar, distintos (las celdas encendidas del menú).
function Ptl_EscDe takes integer i returns integer
    local integer c
    local integer n = 0
    local integer k
    local integer j
    local boolean ok
    local integer array l
    if i < 5 then
        return 13
    endif
    set c = 0
    loop
        exitwhen c > 11
        if not Men_Off[c] and Men_Jugado[Men_Esc[c]] then
            set ok = true
            set j = 5
            loop
                exitwhen j >= i
                if Ptl_Esc[j] == Men_Esc[c] then
                    set ok = false
                endif
                set j = j + 1
            endloop
            if ok then
                set l[n] = Men_Esc[c]
                set n = n + 1
            endif
        endif
        set c = c + 1
    endloop
    if n == 0 then
        return 13
    endif
    set k = GetRandomInt(0, n - 1)
    return l[k]
endfunction

function Ptl_Abrir takes nothing returns nothing
    local integer n = 8
    local integer intentos = 0''')
r('''function Ptl_Abrir takes nothing returns nothing
    local integer n = 8''', '''// v35y: los portales 0-4 son los 5 niveles de la Torre (Leon): Pueblo, Bosque, Hielo, Laberinto y Santuario, cada
// uno con los tipos que estrena (0-3, 4-5, 6-7, 8-9; el Santuario todos).
function Ptl_Nom takes integer i returns string
    if i == 0 then
        return "Torre: Pueblo"
    elseif i == 1 then
        return "Torre: Bosque"
    elseif i == 2 then
        return "Torre: Hielo"
    elseif i == 3 then
        return "Torre: Laberinto"
    endif
    return "Torre: Santuario"
endfunction

function Ptl_Tipo takes integer i returns integer
    if i >= 5 or Ptl_Esc[i] != 13 or i == 4 then
        return GetRandomInt(0, 9)
    elseif i == 0 then
        return GetRandomInt(0, 3)
    endif
    return 2 + 2 * i + GetRandomInt(0, 1)
endfunction

function Ptl_Abrir takes nothing returns nothing
    local integer n = 8''')
r('''            call SetTextTagText(Ptl_Tt[Ptl_N], "|cffffcc00" + Esc_Nom[e] + "|r", 0.022)
            call SetTextTagPos(Ptl_Tt[Ptl_N], x - 4.5 * StringLength(Esc_Nom[e]), y, 260.)''', '''            if Ptl_N < 5 then
                call SetTextTagText(Ptl_Tt[Ptl_N], "|cffffcc00" + Ptl_Nom(Ptl_N) + "|r", 0.022)
                call SetTextTagPos(Ptl_Tt[Ptl_N], x - 4.5 * StringLength(Ptl_Nom(Ptl_N)), y, 260.)
            else
                call SetTextTagText(Ptl_Tt[Ptl_N], "|cffffcc00" + Esc_Nom[e] + "|r", 0.022)
                call SetTextTagPos(Ptl_Tt[Ptl_N], x - 4.5 * StringLength(Esc_Nom[e]), y, 260.)
            endif''')
r('''    set Raza = Raza_DeEsc(Ptl_Esc[i])
    set k = GetRandomInt(0, 9)''', '''    set Raza = Raza_DeEsc(Ptl_Esc[i])
    set k = Ptl_Tipo(i)''')
r('''        exitwhen Ptl_N >= n or intentos > 80''','''        exitwhen Ptl_N >= n or intentos > 160''')
r('''        if ok or intentos > 60 then
            loop
                set e = GetRandomInt(0, 12)
                exitwhen e != 8
            endloop''', '''        if ok or intentos > 120 then
            set e = Ptl_EscDe(Ptl_N)''')
r('''    if Ptl_N == 0 or Ptl_K >= 10 then
        set Ptl_K = 0
        call Ptl_Abrir()
        return
    endif
    loop
        exitwhen i >= Ptl_N
        call Ptl_Sacar(i)
        set i = i + 1
    endloop''', '''    // v35y: los 8 portales quedan fijos toda la wave; 3 enemigos de cada uno.
    if Ptl_N == 0 then
        set Ptl_K = 0
        call Ptl_Abrir()
        return
    endif
    loop
        exitwhen i >= Ptl_N * 3
        call Ptl_Sacar(i / 3)
        set i = i + 1
    endloop''')
r('''    call TimerStart(Ptl_Reloj, 2., true, function Ptl_Tic)''', '''    call TimerStart(Ptl_Reloj, 8., true, function Ptl_Tic)''')

# ---- prueba de la Torre
r('''boolean Prueba_TiendaHecha = false
''', '''boolean Prueba_TiendaHecha = false
// v35y: prueba de la Torre (variante -torre).
boolean Prueba_Torre = ''' + ('true' if torre else 'false') + '''
boolean Prueba_TorreMenu = false
boolean Prueba_TorreHecha = false
''')
r('''function Men_Mostrar takes nothing returns nothing
    local integer i = 0
    local integer k
    local integer j
    local real s
    call Men_Datos()''', '''function Men_Mostrar takes nothing returns nothing
    local integer i = 0
    local integer k
    local integer j
    local real s
    call Men_Datos()
    // v35y: prueba de la Torre: los 8 mapas superados.
    if Prueba_Torre and not Prueba_TorreMenu then
        loop
            exitwhen i > 11
            set Men_Jugado[Men_Esc[i]] = true
            set i = i + 1
        endloop
        set i = 0
        set Men_Hechos = 12
        set Etapa_Hechas = 8
    endif''')
r('''function Men_ApFin takes nothing returns nothing''', '''// v35y: prueba de la Torre: entra sola al acabar la aparición del menú.
function Men_PruebaTorre takes nothing returns nothing
    call DestroyTimer(GetExpiredTimer())
    if Men_On then
        call Men_Elegir(13)
    endif
endfunction

function Men_ApFin takes nothing returns nothing''')
r('''    call Men_LisTx()
    call TimerStart(Men_RelojT, 1., true, function Men_Tic)
endfunction''', '''    call Men_LisTx()
    call TimerStart(Men_RelojT, 1., true, function Men_Tic)
    if Prueba_Torre and not Prueba_TorreMenu then
        set Prueba_TorreMenu = true
        call TimerStart(CreateTimer(), 1.5, false, function Men_PruebaTorre)
    endif
endfunction''')
r('''        // v33j: prueba de tienda: en vez de la wave 1, el descanso entre mapas (v34l: directo al mapa siguiente).''',
  '''        // v35y: prueba de la Torre: todas las mejoras de la tienda a cada jugador (como -poderes).
        if Prueba_Torre and not Prueba_TorreHecha and Esc_Elegido == 13 then
            set Prueba_TorreHecha = true
            set Tnd_JP = 0
            loop
                exitwhen Tnd_JP > 7
                if Game_On[Tnd_JP] and GetUnitTypeId(Game_Hero[Tnd_JP]) != 0 then
                    call ExecuteFunc("Tnd_Todo")
                endif
                set Tnd_JP = Tnd_JP + 1
            endloop
        endif
        // v33j: prueba de tienda: en vez de la wave 1, el descanso entre mapas (v34l: directo al mapa siguiente).''')

a = ' v35x: anillo de 8, tienda para 8 mapas, muros en Hielo y Laberinto, portales a la mitad y con tope.'
r(a, a + ' v35y: jefes de la Torre de dos en dos, vida por tramo, comunes antes que refuerzos, 8 portales.')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v35y' + ('-torre' if torre else '') + ': cambio de bytes', len(src.encode('latin-1')) - len(Path(sys.argv[1]).read_bytes()))
