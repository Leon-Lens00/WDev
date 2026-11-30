#!/usr/bin/env python3
"""v25m (26/11/2026), sobre el j de v25l: armas de inicio, munición y cajas con el jefe, y Refuerzo de mejoras.

Leon (26/11):
- "de base tendremos las armas subfusil y rifle SCAR al inicio mapa 1": subfusil y rifle (categorías 1 y 2) al tier
  del mapa desde el principio (antes sólo el subfusil). Cuerpo a cuerpo igual que antes.
- "las armas ahora sólo se refrescan en cada boss derrotado": fuera la munición llena al salir el jefe y al acabar la
  oleada; queda la de su muerte (v25k). Al revivir sigue llenándose (ArmC_Llenar).
- "las cajas verdes deben estar todas activas desde el comienzo como también regenerarse en cada derrota de jefe":
  Recarga_Ronda enciende todas (antes 2 más por oleada) y se llama también al morir cada jefe (verdes otra vez).
- Refuerzo de mejoras: al coger el cofre del jefe (su bolsa), 75 s con el golem abajo y un aviso azul eléctrico
  parpadeando ("REFUERZO DE MEJORAS" / "Acércate a la tienda · N s"). Con ESC junto al golem no se abre la tienda: el
  panel del premio (v25d) da 4 mejoras al azar, 2 de Armas (Potencia o Cargador extra de un arma que tiene) y 2 de
  técnicas (daño o área), con su tier por suerte, como las cartas de la tienda de fin de mapa. Una vez por jugador y
  cofre. Al acabar el tiempo el golem sube; si la oleada acaba antes, se queda para la tienda.
Uso: v25m.py ENTRADA.j SALIDA.j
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
    global src
    ini, fin = U(ini), U(fin)
    assert src.count(ini) == 1, ini[:80]
    i = src.index(ini)
    j = src.index(fin, i)
    src = src[:i] + U(nuevo) + src[j:]


# --- Globales ---
cambia('boolean Rush_Modo = true\n', '''boolean Rush_Modo = true
// v25m: Refuerzo de mejoras (golem 75 s tras coger el cofre del jefe).
boolean Ref_On = false
integer Ref_Resta = 0
timer Ref_Reloj = null
boolean array Ref_Dado
integer array Ref_UI
integer array Ref_UI2
string Premio_Tit = "¡Jefe derrotado! Recompensas"
''')

# --- Armas de inicio: subfusil y rifle ---
cambia('''            set Arm_Tier[p * 7 + 5]=1
            set Arm_Cat[p]=1
        endif''', '''            set Arm_Tier[p * 7 + 5]=1
            set Arm_Cat[p]=1
        endif
        // v25m: también el rifle desde el principio (Leon).
        if Arm_Tier[p * 7 + 2] == 0 then
            set Arm_Tier[p * 7 + 2]=1
            set Arm_Clip[p * 7 + 2]=Arm_Mag[14]
            set Arm_Rva[p * 7 + 2]=Arm_Res[14]
        endif''')

# --- Munición sólo al morir el jefe ---
cambia('''    call Luz_JefeEmpieza()
    call ExecuteFunc("ArmC_Municion")
''', '''    call Luz_JefeEmpieza()
    // v25m: sin munición al salir el jefe (sólo al morir).
''')
cambia('''        // v21c: sin Frm_Fin (las transformaciones por muertes están quitadas).
        call ExecuteFunc("ArmC_Municion")
''', '''        // v21c: sin Frm_Fin (las transformaciones por muertes están quitadas).
        // v25m: sin munición al acabar la oleada (sólo al morir cada jefe).
''')

# --- Cajas verdes: todas encendidas y otra vez verdes al morir el jefe ---
tramo_cambia('''// Al empezar cada oleada: 2 zonas más al azar y todas verdes otra vez.
function Recarga_Ronda takes nothing returns nothing''', '''    set z=0
    loop
        exitwhen z >= Esc_RecN[Esc_Elegido]
        set p=0''', '''// Al empezar cada oleada: 2 zonas más al azar y todas verdes otra vez.
// v25m: todas encendidas; también al morir cada jefe (DevJefe_Muere).
function Recarga_Ronda takes nothing returns nothing
    local integer z
    local integer p
    set z=0
    loop
        exitwhen z >= Esc_RecN[Esc_Elegido]
        set Recarga_On[z]=true
        set z=z + 1
    endloop
''')
cambia('''        // v25k: munición llena en todas las armas al derrotar al jefe.
        call ExecuteFunc("ArmC_Municion")
''', '''        // v25k: munición llena en todas las armas al derrotar al jefe.
        call ExecuteFunc("ArmC_Municion")
        // v25m: cajas verdes otra vez.
        call Recarga_Ronda()
''')

# --- Refuerzo: corte, cercanía y aviso (antes del HUD) ---
cambia('''function DevTienda_Cerca takes integer p returns boolean
''', '''// v25m: fin del Refuerzo (sin mover el golem).
function Ref_Cortar takes nothing returns nothing
    set Ref_On = false
    if Ref_Reloj != null then
        call PauseTimer(Ref_Reloj)
    endif
endfunction

// v25m: junto al golem durante el Refuerzo y sin haberlo cogido.
function Ref_Cerca takes integer p returns boolean
    return Ref_On and not Ref_Dado[p] and DevTienda_Estado == 2 and UnitAlive(Game_Hero[p]) and IsUnitInRange(Game_Hero[p], Shop_Golem, 300.)
endfunction

function DevTienda_Cerca takes integer p returns boolean
''')
cambia('''        elseif DevTienda_Cerca(p) then
            set k=1''', '''        elseif DevTienda_Cerca(p) or Ref_Cerca(p) then
            set k=1''')
cambia('''function Aviso_Hud takes integer p, integer cam returns nothing
''', '''// v25m: aviso del Refuerzo: título azul eléctrico parpadeando (4 veces por segundo) y la indicación con los segundos,
// encima del aviso de luz. Se oculta a quien ya cogió sus mejoras.
function Ref_Hud takes integer p, integer cam returns nothing
    local boolean v
    if Ref_UI[p] == 0 then
        return
    endif
    set v = Ref_On and not Ref_Dado[p] and HealthBars__Visible and Game_On[p] and not Shop_Open[p]
    call s__UIText_show(Ref_UI[p], v and ModuloInteger(R2I(TimerGetElapsed(s__RapidPair_clock) * 4.), 2) == 0, cam)
    call s__UIText_show(Ref_UI2[p], v, cam)
    if v then
        call Punt_Pos(Ref_UI[p], 960. - 19. * 0.036 * 310., 230., 0.036)
        call Punt_Pos(Ref_UI2[p], 960. - 27. * 0.026 * 235., 282., 0.026)
    endif
endfunction

function Aviso_Hud takes integer p, integer cam returns nothing
''')
cambia('''            call Aviso_Hud(p , cam)
''', '''            call Aviso_Hud(p , cam)
            call Ref_Hud(p , cam)
''')
cambia('''"¡Jefe derrotado! Recompensas", 0.028)''', '''Premio_Tit, 0.028)''')

# --- Refuerzo: mejoras, reloj y comienzo (tras el premio) ---
cambia('''function Premio_Dar takes nothing returns nothing
''', '''// v25m: 4 mejoras del Refuerzo para Premio_P: 2 de Armas y 2 de técnicas, sacadas como las manos de la tienda de
// Rush (Rush_ArmCartas, Rush_TecCartas) en los huecos de Armas; el panel del premio las enseña. La mano se restaura.
function RefP_Jug takes nothing returns nothing
    local integer p = Premio_P
    local integer k0 = p * 50 + 45
    local integer c = 0
    local integer array gx
    local integer array gt
    local integer array gq
    local boolean esp
    local integer espn
    local integer modo
    if not Game_On[p] or Game_Hero[p] == null or not HealthBars__Bound[p] then
        return
    endif
    loop
        exitwhen c > 4
        set gx[c] = Cua_HCand[k0 + c]
        set gt[c] = Her_Tipo[k0 + c]
        set gq[c] = Her_Cal[k0 + c]
        set c = c + 1
    endloop
    set esp = ArmC_Esp[p]
    set espn = ArmC_EspN[p]
    set modo = Cua_Modo[p]
    set Cua_Modo[p] = 3
    call Rush_ArmCartas(p)
    call Premio_Uno(p, 0, 0)
    call Premio_Uno(p, 1, 1)
    call Rush_TecCartas(p, k0)
    call Premio_Uno(p, 2, 0)
    call Premio_Uno(p, 3, 1)
    set c = 0
    loop
        exitwhen c > 4
        set Cua_HCand[k0 + c] = gx[c]
        set Her_Tipo[k0 + c] = gt[c]
        set Her_Cal[k0 + c] = gq[c]
        set c = c + 1
    endloop
    set ArmC_Esp[p] = esp
    set ArmC_EspN[p] = espn
    set Cua_Modo[p] = modo
    set Premio_Tit = "Refuerzo de mejoras"
    set Premio_T[p] = 0.
    set Premio_Ver[p] = Premio_Ver[p] + 1
    set Premio_On[p] = true
endfunction

// v25m: ESC junto al golem durante el Refuerzo.
function Ref_Dar takes integer p returns nothing
    set Ref_Dado[p] = true
    call Son_Ui(p, Son_TiendaSnd, 127)
    set Premio_P = p
    call ExecuteFunc("RefP_Jug")
endfunction

function Ref_Textos takes nothing returns nothing
    local integer p = 0
    loop
        exitwhen p > 11
        if Ref_UI2[p] != 0 then
            call JefeTx_Texto(Ref_UI2[p], s__UIText_text[Ref_UI2[p]], "Acércate a la tienda · " + I2S(Ref_Resta) + " s", 0.026)
        endif
        set p = p + 1
    endloop
endfunction

function Ref_Tick takes nothing returns nothing
    set Ref_Resta = Ref_Resta - 1
    if Ref_Resta <= 0 then
        call Ref_Cortar()
        if not Ronda_Descanso then
            call DevTienda_Subir()
        endif
        return
    endif
    call Ref_Textos()
endfunction

// v25m: al coger el cofre del jefe (Bolsa_Tick, por nombre): 75 s con el golem abajo y el aviso (textos en común).
function Ref_Empezar takes nothing returns nothing
    local integer p = 0
    if not Rush_Modo or not Ronda_Activa or Ronda_Descanso then
        return
    endif
    set Ref_On = true
    set Ref_Resta = 75
    loop
        exitwhen p > 11
        set Ref_Dado[p] = false
        if Game_On[p] and Ref_UI[p] == 0 then
            set Ref_UI[p] = s__UIText_createEx(Player(p), 0., 0., 1.)
            call SetTextTagPermanent(s__UIText_text[Ref_UI[p]], true)
            call JefeTx_Texto(Ref_UI[p], s__UIText_text[Ref_UI[p]], "REFUERZO DE MEJORAS", 0.036)
            call JefeTx_Color(Ref_UI[p], s__UIText_text[Ref_UI[p]], 40, 200, 255)
            set Ref_UI2[p] = s__UIText_createEx(Player(p), 0., 0., 1.)
            call SetTextTagPermanent(s__UIText_text[Ref_UI2[p]], true)
            call JefeTx_Color(Ref_UI2[p], s__UIText_text[Ref_UI2[p]], 170, 230, 255)
        endif
        set p = p + 1
    endloop
    call Ref_Textos()
    call DevTienda_Bajar()
    if Ref_Reloj == null then
        set Ref_Reloj = CreateTimer()
    endif
    call TimerStart(Ref_Reloj, 1., true, function Ref_Tick)
endfunction

function Premio_Dar takes nothing returns nothing
''')

# --- Enganches ---
cambia('''            set Jefe_Bolsa = null
            call Fase_Siguiente()''', '''            set Jefe_Bolsa = null
            // v25m: cofre cogido: Refuerzo de mejoras.
            if cogida then
                call ExecuteFunc("Ref_Empezar")
            endif
            call Fase_Siguiente()''')
cambia('''    elseif DevTienda_Cerca(p) then
        call Shop_Abrir(p)
    endif''', '''    elseif Ref_Cerca(p) then
        call Ref_Dar(p)
    elseif DevTienda_Cerca(p) then
        call Shop_Abrir(p)
    endif''')
cambia('''    call DevTienda_Subir()
    call Recarga_Ronda()''', '''    call Ref_Cortar()
    call DevTienda_Subir()
    call Recarga_Ronda()''')
cambia('''    call TimerStart(Ronda_Reloj, 1., true, function Ronda_Cuenta)
    call DevTienda_Bajar()
endfunction''', '''    call TimerStart(Ronda_Reloj, 1., true, function Ronda_Cuenta)
    // v25m: el Refuerzo acaba; el golem se queda para la tienda.
    call Ref_Cortar()
    call DevTienda_Bajar()
endfunction''')

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v25m: armas de inicio, munición y cajas con el jefe, Refuerzo de mejoras')
