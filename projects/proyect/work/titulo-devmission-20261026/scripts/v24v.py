#!/usr/bin/env python3
"""v24v (26/11/2026), sobre el j de v24u: luz por batería con el jefe, fases con el jefe a la mitad, aviso y READY.

Pedido de Leon del 26/11:
- READY más grande (0,29 -> 0,40) y su voz 0,5 s antes (1,15 -> 0,65 s).
- Batería: ilimitada durante la oleada; al salir el jefe, 30 s (Bat_Pilas la alarga) y se apaga por pasos (BatLuz5..0)
  los últimos 10 s. El jefe se ilumina al revés (BatLuz0..5) según el jugador con menos luz: cuanto más pierden, más
  luz tiene él. Al morir el jefe, batería llena e ilimitada. Las del Pacto de sombras (Bat_Limitada) siguen igual.
- Aviso local al empezar a apagarse la luz: "PERDIENDO ILUMINACIÓN" grande, rojo y parpadeando, y debajo "Aproxímate
  al jefe". Sin límite de tiempo (corrección de Leon): se ve mientras esté a más de 1750 del jefe; se va al acercarse o
  al morir el jefe.
- Fases (respuestas de Leon): vuelve el jefe 0 (élite-jefe) en la 1.ª oleada. Fase k = unidades de la oleada antigua
  k + 1 (tipos 0..k); su jefe se presenta y sale cuando ya murió más de la mitad de la fase (Fase_Muertos * 2 >
  Fase_Total, Jefe_Libre). Al coger la bolsa del jefe (o caducar) entra la fase siguiente, no el jefe. El jefe ya no
  trae refuerzo de entrada (v24u) ni sale donde la bolsa; sigue llenando la munición al salir.
Uso: v24v.py ENTRADA.j SALIDA.j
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


def tramo_cambia(ini, fin, nuevo):
    """Sustituye desde ini (incluido) hasta fin (excluido)."""
    global src
    ini, fin = U(ini), U(fin)
    assert src.count(ini) == 1, ini[:80]
    i = src.index(ini)
    j = src.index(fin, i)
    src = src[:i] + U(nuevo) + src[j:]


# --- Globales ---
cambia('integer array Mut_DT2\n', '''integer array Mut_DT2
// v24v: luz del jefe, fases y aviso de luz.
boolean Luz_Jefe = false
effect Luz_JefeFx = null
integer Luz_JefeN = -2
integer Fase_Total = 0
integer Fase_Muertos = 0
real array Aviso_T
boolean array Aviso_Dado
integer array Aviso_UI
integer array Aviso_UI2
''')

# --- READY ---
cambia('''    // v24q: voz 0,75 s antes.
    if Ready_T >= 1.15 and not Ready_Sono then''', '''    // v24q: voz 0,75 s antes. v24v: 0,5 s más.
    if Ready_T >= 0.65 and not Ready_Sono then''')
cambia('''            // Letras de 1024 a ~1000 px de ancho a 395 de distancia.
            call SetUnitScale(u, 0.29, 0.29, 0.29)''', '''            // Letras de 1024 a ~1000 px de ancho a 395 de distancia. v24v: más grande (~1380 px).
            call SetUnitScale(u, 0.40, 0.40, 0.40)''')

# --- Fases ---
cambia('        local integer k0= IMaxBJ(1, n - Ronda_Paso)\n', '        local integer k0= IMaxBJ(0, n - Ronda_Paso)\n')
cambia('''        // v24u: primero las unidades de la oleada antigua k0; las demás entran con cada jefe (DevWave_Entrada).
        set DevWave_NTipos=k0
''', '''        // v24u: primero las unidades de la oleada antigua k0; las demás entran con cada jefe (DevWave_Entrada).
        // v24v: fase k0 = oleada antigua k0 + 1 (tipos 0..k0); su jefe a la mitad.
        set DevWave_NTipos=k0 + 1
''')
cambia('        set DevWave_Total=DevWave_Entrada(w , k0)\n', '''        set DevWave_Total=DevWave_Entrada(w , k0 + 1)
        set Fase_Total=DevWave_Total
        set Fase_Muertos=0
        set Jefe_Libre=false
''')
cambia('        set DevWave_EliteE=k0 - 1\n', '        set DevWave_EliteE=k0\n')
cambia('        // v24u: sin jefe-élite del tipo 0: jefes k0..n - 1.\n', '        // v24u: sin jefe-élite del tipo 0: jefes k0..n - 1. v24v: vuelve (k0 = 0 en la 1.ª).\n')
cambia('''            // v24t: tras la bolsa del jefe anterior, el siguiente no espera a refuerzos ni a la oleada.
            if s__Wave_toKillRemaining[this] > s__WaveSlot_killGate[s] and not ( s__WaveSlot_isBoss[s] and Jefe_Libre and s__WaveSlot_killGate[s] == Jefe_Pend ) then
                return false
            endif''', '''            // v24v: el jefe que toca (killGate == Jefe_Pend) sale a la mitad de su fase (Jefe_Libre); el resto por muertes.
            if s__WaveSlot_isBoss[s] then
                if not ( Jefe_Libre and s__WaveSlot_killGate[s] == Jefe_Pend ) then
                    return false
                endif
            elseif s__Wave_toKillRemaining[this] > s__WaveSlot_killGate[s] then
                return false
            endif''')
# Aparición del jefe: fuera el refuerzo de entrada; batería en marcha.
tramo_cambia('    // v24u: refuerzo de entrada (oleada antigua del jefe: tipos 0..k) y munición llena.\n',
             '    call ExecuteFunc("ArmC_Municion")\n', '''    // v24v: sin refuerzo de entrada (la fase entra con la bolsa); empieza a gastarse la batería; munición llena.
    call Luz_JefeEmpieza()
''')
cambia('''    if DevJefe != null and GetWaveEventUnit() == DevJefe then
        call DevJefe_Limpiar()''', '''    if DevJefe != null and GetWaveEventUnit() == DevJefe then
        call DevJefe_Limpiar()
        // v24v: batería llena e ilimitada.
        call Luz_JefeFin()''')
# Bolsa del jefe (también la de la élite-jefe): entra la fase siguiente.
cambia('''        if RazaJ_K(id) >= 0 and Bolsa_N > k then
            set Jefe_Bolsa = Bolsa_U[Bolsa_N - 1]''', '''        if (RazaJ_K(id) >= 0 or u == Jefe_Elite) and Bolsa_N > k then
            set Jefe_Bolsa = Bolsa_U[Bolsa_N - 1]''')
cambia('''            set Jefe_Mover = true
            set Jefe_Espera = false
            set Jefe_Libre = true
            set Jefe_Bolsa = null''', '''            // v24v: no el jefe sino la fase siguiente (su jefe a la mitad).
            set Jefe_Espera = false
            set Jefe_Bolsa = null
            call Fase_Siguiente()''')
cambia('function Bolsa_Tick takes nothing returns nothing', '''// v24v: tras la bolsa del jefe, las unidades de la oleada antigua del jefe siguiente (k + 1 = JefePres_Ronda).
function Fase_Siguiente takes nothing returns nothing
    local integer m
    set Jefe_Libre = false
    if Jefe_Pend <= 0 or Ronda_Wave == 0 or not s__Wave_isOperational(Ronda_Wave) then
        return
    endif
    set m = IMinBJ(Ronda_Numero, IMaxBJ(1, JefePres_Ronda))
    set DevWave_NTipos = m
    set DevWave_EliteE = m - 1
    set Fase_Total = DevWave_Entrada(Ronda_Wave, m)
    set Fase_Muertos = 0
    set DevWave_Total = DevWave_Total + Fase_Total
endfunction

function Bolsa_Tick takes nothing returns nothing''')
cambia('''        if g >= 700 and g < 800 then
            set DevWave_Muertos=DevWave_Muertos + 1''', '''        if g >= 700 and g < 800 then
            set DevWave_Muertos=DevWave_Muertos + 1
            // v24v: más de la mitad de la fase: su jefe puede salir.
            set Fase_Muertos=Fase_Muertos + 1
            if Fase_Muertos * 2 > Fase_Total then
                set Jefe_Libre=true
            endif''')

# --- Luz del jefe ---
cambia('function DevJefe_Limpiar takes nothing returns nothing', '''// v24v: luz del jefe (BatLuz n en su origen).
function Luz_JefeQuitar takes nothing returns nothing
    if Luz_JefeFx != null then
        call DestroyEffect(Luz_JefeFx)
        set Luz_JefeFx = null
    endif
    set Luz_JefeN = -2
endfunction

// v24v: al salir el jefe: 30 s de batería para todos y el aviso listo (textos creados aquí, en común).
function Luz_JefeEmpieza takes nothing returns nothing
    local integer p = 0
    set Luz_Jefe = true
    call Luz_JefeQuitar()
    loop
        exitwhen p > 11
        set Bat_T[p] = 30.
        set Aviso_Dado[p] = false
        set Aviso_T[p] = 0.
        if Game_On[p] and Aviso_UI[p] == 0 then
            set Aviso_UI[p] = s__UIText_createEx(Player(p), 0., 0., 1.)
            call SetTextTagPermanent(s__UIText_text[Aviso_UI[p]], true)
            call JefeTx_Texto(Aviso_UI[p], s__UIText_text[Aviso_UI[p]], "PERDIENDO ILUMINACIÓN", 0.040)
            call JefeTx_Color(Aviso_UI[p], s__UIText_text[Aviso_UI[p]], 255, 40, 40)
            set Aviso_UI2[p] = s__UIText_createEx(Player(p), 0., 0., 1.)
            call SetTextTagPermanent(s__UIText_text[Aviso_UI2[p]], true)
            call JefeTx_Texto(Aviso_UI2[p], s__UIText_text[Aviso_UI2[p]], "Aproxímate al jefe", 0.026)
            call JefeTx_Color(Aviso_UI2[p], s__UIText_text[Aviso_UI2[p]], 255, 190, 190)
        endif
        set p = p + 1
    endloop
endfunction

// v24v: jefe muerto (o oleada nueva): batería llena e ilimitada, sin luz del jefe ni aviso.
function Luz_JefeFin takes nothing returns nothing
    local integer p = 0
    set Luz_Jefe = false
    call Luz_JefeQuitar()
    loop
        exitwhen p > 11
        set Bat_T[p] = 100.
        set Aviso_T[p] = 0.
        set p = p + 1
    endloop
endfunction

function DevJefe_Limpiar takes nothing returns nothing''')
cambia('''    set Jefe_Espera = false
    set Jefe_Mover = false
    set Jefe_Libre = false
    set Jefe_Bolsa = null
    call Bolsa_Ronda()''', '''    set Jefe_Espera = false
    set Jefe_Mover = false
    set Jefe_Libre = false
    set Jefe_Bolsa = null
    call Luz_JefeFin()
    call Bolsa_Ronda()''')
cambia('''        if Bat_Limitada[p] and Bat_T[p] > 0. and Ronda_Activa''', '''        if (Bat_Limitada[p] or Luz_Jefe) and Bat_T[p] > 0. and Ronda_Activa''')
cambia('''        set p = p + 1
    endloop
endfunction

function Bat_Recargar takes nothing returns nothing''', '''        set p = p + 1
    endloop
    call Luz_JefePaso()
endfunction

function Bat_Recargar takes nothing returns nothing''')
cambia('// v14zf: 0,1 s de batería cada 0,10 s;', '''// v24v: luz del jefe al revés que la del jugador con menos (5 entera -> sin luz el jefe; 4..0 -> 0..4; apagada -> 5)
// y el aviso de cada jugador: desde que empieza a apagarse su luz mientras esté a más de 1750 del jefe vivo, sin
// límite de tiempo (Leon). Común, cada 0,1 s.
function Luz_JefePaso takes nothing returns nothing
    local integer p = 0
    local integer m = 6
    local integer n = -1
    local real dx
    local real dy
    local boolean lejos
    local boolean vivo = Luz_Jefe and DevJefe != null and GetUnitTypeId(DevJefe) != 0 and GetWidgetLife(DevJefe) > 0.405
    loop
        exitwhen p > 11
        set lejos = false
        if Game_On[p] and p != Bot_P and GetUnitTypeId(Game_Hero[p]) != 0 then
            set m = IMinBJ(m, Luz_NivelDe(p))
            if vivo and Bat_T[p] <= 10. then
                set dx = GetUnitX(Game_Hero[p]) - GetUnitX(DevJefe)
                set dy = GetUnitY(Game_Hero[p]) - GetUnitY(DevJefe)
                set lejos = dx * dx + dy * dy > 1750. * 1750.
            endif
        endif
        // Aviso_T cuenta el tiempo mostrado (para el parpadeo); 0 = oculto.
        if lejos then
            set Aviso_T[p] = Aviso_T[p] + 0.1
        else
            set Aviso_T[p] = 0.
        endif
        set p = p + 1
    endloop
    if not vivo then
        if Luz_JefeFx != null then
            call Luz_JefeQuitar()
        endif
        return
    endif
    if m < 0 then
        set n = 5
    elseif m < 5 then
        set n = 4 - m
    endif
    if n != Luz_JefeN then
        if Luz_JefeFx != null then
            call DestroyEffect(Luz_JefeFx)
            set Luz_JefeFx = null
        endif
        set Luz_JefeN = n
        if n >= 0 then
            set Luz_JefeFx = AddSpecialEffectTarget("war3mapImported\\\\BatLuz" + I2S(n) + ".mdx", DevJefe, "origin")
        endif
    endif
endfunction

// v14zf: 0,1 s de batería cada 0,10 s;''')

# --- Aviso en pantalla ---
cambia('function Mut_Hud takes integer p, integer cam returns nothing', '''// v24v: aviso de luz en el centro: título rojo parpadeando (4 veces por segundo) y la indicación debajo.
function Aviso_Hud takes integer p, integer cam returns nothing
    local boolean v
    if Aviso_UI[p] == 0 then
        return
    endif
    set v = Aviso_T[p] > 0. and HealthBars__Visible and Game_On[p] and not Shop_Open[p]
    call s__UIText_show(Aviso_UI[p], v and ModuloInteger(R2I(Aviso_T[p] * 4.), 2) == 0, cam)
    call s__UIText_show(Aviso_UI2[p], v, cam)
    if v then
        call Punt_Pos(Aviso_UI[p], 960. - 22. * 0.040 * 250., 330., 0.040)
        call Punt_Pos(Aviso_UI2[p], 960. - 19. * 0.026 * 235., 385., 0.026)
    endif
endfunction

function Mut_Hud takes integer p, integer cam returns nothing''')
cambia('            call Mut_Hud(p , cam)\n', '            call Mut_Hud(p , cam)\n            call Aviso_Hud(p , cam)\n')

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v24v: luz del jefe, fases a la mitad, aviso, READY')
