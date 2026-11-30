#!/usr/bin/env python3
"""v26s (27/11/2026), sobre v26r: memoria de la música, presentación del jefe sin crear 38 piezas por jugador y registro
del jefe.

Leon (partida de 4 jugadores con v26r-jugadores protegida): cierre "No hay suficientes recursos de memoria ...
CAnimObjStatus" en el mapa 3, tras el Caballero; la barra del Atracador mur'gul (tanda 2, mapa 1) se llena y se va sin
bajar y el HUD no pasa a "Batería 100%" (el jefe no sale o muere en < 0,2 s); tirón fuerte en la presentación.
1. Música: antes los 17 temas y Heat Capacity se creaban al inicio (CreateSound) y quedaban cargados toda la partida.
   Ahora cada tema se crea al empezar (Ronda_TemaCrear) y se destruye al pararse (StopSound con kill). Los Preload de
   los mp3 siguen (sólo calientan la caché; evitan que el primer StartSound tras crearlo falle).
2. Presentación: fondo, franja, WARNING, 5 rayos y 28 ráfagas (36 piezas con cambio de textura por jugador) se creaban
   y borraban en cada presentación: 144 con 4 jugadores en el mismo instante, más nombre, jefe y barra. Ahora se crean
   una vez (JefePres_Crear, también al abrir cada diálogo de llegada: JefePres_Preparar) y entre presentaciones quedan
   ocultas; sólo el nombre y el modelo del jefe se crean cada vez (2 por jugador).
3. Registro del jefe (sólo en las variantes con registro): puerta del jefe por motivo, presentación, barra (llena y
   fuera con su causa), aparición (vida, posición), golpes de los primeros 3 s y los grandes, muerte con el asesino, y
   pérdida sin evento de muerte. --registro añade el registro (por jugador) a una variante sin él (-jugadores).
Uso: v26s.py ENTRADA_V26R.j SALIDA.j [--registro]   (normal, intro-original, prueba, lan, jugadores)
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
REGISTRO = '--registro' in sys.argv[3:]
assert '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


# ---------------------------------------------------------------- 1. música
cambia('sound Dlg_Tema = null\n', '''sound Dlg_Tema = null
// v26s: número del tema que suena (0 ninguno) y tema recién creado.
integer Ronda_TemaN = 0
sound Ronda_TemaNuevo = null
''')
i = src.index('function Ronda_Temas takes nothing returns nothing\n')
f = src.index('\nendfunction\n', i) + len('\nendfunction\n')
viejo = src[i:f]
assert viejo.count('CreateSound(') == 18 and 'set Dlg_Tema = CreateSound(' in viejo, viejo.count('CreateSound(')
assert len(re.findall(r'SetSoundVolume\([^,]+, 84\)', viejo)) == 18 and viejo.count(', 1.07)') == 18
src = src[:i] + U('''function Ronda_Temas takes nothing returns nothing
    // v26s: los temas ya no se crean aquí (los 18 quedaban cargados toda la partida); Ronda_TemaCrear al sonar.
    set Ronda_TemaN = 0
endfunction

// v26s: tema i (1..17; 0 Heat Capacity, el del diálogo), con el tono, canal y volumen de siempre (1,07, 0 y 84).
function Ronda_TemaCrear takes integer i returns sound
    local string f = "war3mapImported\\\\DialogoTema.mp3"
    if i > 0 then
        set f = "war3mapImported\\\\OleadaTema" + I2S(i) + ".mp3"
    endif
    set Ronda_TemaNuevo = CreateSound(f, true, false, false, 12700, 12700, "")
    call SetSoundPitch(Ronda_TemaNuevo, 1.07)
    call SetSoundChannel(Ronda_TemaNuevo, 0)
    call SetSoundVolume(Ronda_TemaNuevo, 84)
    return Ronda_TemaNuevo
endfunction
''') + src[f:]
cambia('''function Ronda_TemaEmpezar takes nothing returns nothing
    // v24q: tema por oleada total (1..6).
    set Ronda_TemaActual = Ronda_Tema[Ola_N]
    // v25n Rush: la oleada n (una por mapa) con el tema 2n - 1 y, desde la tanda 6, el 2n.
    // v26p: por la posición del mapa en el viaje (Ronda_TemaIndice), con los temas 11-17.
    if Rush_Modo then
        set Ronda_TemaActual = Ronda_Tema[Ronda_TemaIndice()]
    endif
    call StartSound(Ronda_TemaActual)
endfunction
''', '''function Ronda_TemaEmpezar takes nothing returns nothing
    // v24q: tema por oleada total (1..6).
    local integer i = Ola_N
    // v25n Rush: la oleada n (una por mapa) con el tema 2n - 1 y, desde la tanda 6, el 2n.
    // v26p: por la posición del mapa en el viaje (Ronda_TemaIndice), con los temas 11-17.
    if Rush_Modo then
        set i = Ronda_TemaIndice()
    endif
    // v26s: se crea al empezar; el que sonara se destruye.
    if Ronda_TemaActual != null then
        call StopSound(Ronda_TemaActual, true, false)
        set Ronda_TemaActual = null
    endif
    set Ronda_TemaN = 0
    if i >= 1 and i <= 17 then
        set Ronda_TemaN = i
        set Ronda_TemaActual = Ronda_TemaCrear(i)
        call StartSound(Ronda_TemaActual)
    endif
endfunction
''')
cambia('''    if Ronda_TemaActual != null then
        call StopSound(Ronda_TemaActual, false, false)
        set Ronda_TemaActual = null
    endif
''', '''    if Ronda_TemaActual != null then
        // v26s: parado y destruido (se crea otra vez al volver a sonar).
        call StopSound(Ronda_TemaActual, true, false)
        set Ronda_TemaActual = null
    endif
    set Ronda_TemaN = 0
''')
cambia('if Ronda_TemaActual == null or Ronda_TemaActual != Ronda_Tema[Ronda_TemaIndice()] then',
       'if Ronda_TemaActual == null or Ronda_TemaN != Ronda_TemaIndice() then')
cambia('''    if Dlg_Tema != null then
        call StopSound(Dlg_Tema, false, false)
    endif
''', '''    if Dlg_Tema != null then
        // v26s: parado y destruido.
        call StopSound(Dlg_Tema, true, false)
        set Dlg_Tema = null
    endif
''')
cambia('''    if not Dlg_Epi and Dlg_Tema != null then
        call Ronda_TemaParar()
        call StartSound(Dlg_Tema)
    endif
''', '''    // v26s: creado aquí y destruido en Dlg_Fin.
    if not Dlg_Epi then
        call Ronda_TemaParar()
        if Dlg_Tema != null then
            call StopSound(Dlg_Tema, true, false)
        endif
        set Dlg_Tema = Ronda_TemaCrear(0)
        call StartSound(Dlg_Tema)
    endif
    // v26s: piezas de la presentación del jefe, mientras se habla (no en el primer jefe).
    call ExecuteFunc("JefePres_Preparar")
''')
assert 'Ronda_Tema[' not in src.replace(U('sound array Ronda_Tema'), ''), 'queda un uso de Ronda_Tema[]'

# ---------------------------------------------------------------- 2. presentación
cambia('function JefePres_Frena takes real u returns real\n', '''// v26s: piezas fijas de la presentación de un jugador (fondo, franja, WARNING, 5 rayos y 28 ráfagas), creadas una sola
// vez y ocultas entre presentaciones; antes se creaban y borraban las 36 en cada presentación.
function JefePres_Crear takes integer p returns nothing
    local integer b = p * 48
    local integer k = 0
    if JefePres_Pieza[b] != null then
        return
    endif
    set JefePres_Pieza[b] = JefePres_Dummy('uidb', 'DP00', 2000., 900., 380., 270.)
    set JefePres_Pieza[b + 1] = JefePres_Dummy('uidg', 'DP02', 1210., 110., 222., 270.)
    set JefePres_Pieza[b + 2] = JefePres_Dummy('uidb', 'DP03', 848., 106., 200., 270.)
    loop
        exitwhen k >= 5
        set JefePres_Pieza[b + 5 + k] = JefePres_Dummy('uidg', 'DP04' + k, 420., 840., 215., 270.)
        set k = k + 1
    endloop
    set k = 0
    loop
        exitwhen k >= 28
        set JefePres_Pieza[b + 10 + k] = JefePres_Dummy('uidg', 'DP01', 1000., 100., 376., 270.)
        set k = k + 1
    endloop
    set k = 0
    loop
        exitwhen k >= 38
        if k != 3 and k != 4 then
            call ShowUnit(JefePres_Pieza[b + k], false)
        endif
        set k = k + 1
    endloop
endfunction

// v26s: al abrir cada diálogo de llegada (ExecuteFunc: hilo propio), para quien aún no las tenga.
function JefePres_Preparar takes nothing returns nothing
    local integer p = 0
    loop
        exitwhen p > 11
        if HealthBars__Bound[p] then
            call JefePres_Crear(p)
        endif
        set p = p + 1
    endloop
endfunction

// v26s: pieza fija a la vista, transparente y con su proporción (la animación la fija JefePres_Foto).
function JefePres_Mostrar takes unit u, real wpx, real hpx, real depth returns nothing
    call ShowUnit(u, true)
    call SetUnitVertexColor(u, 0, 0, 0, 0)
    call JefePres_Foto(u, wpx, hpx, depth)
endfunction

function JefePres_Frena takes real u returns real
''')
cambia('''            set b = p * 48
            set JefePres_Pieza[b] = JefePres_Dummy('uidb', 'DP00', 2000., 900., 380., 270.)
            set JefePres_Pieza[b + 1] = JefePres_Dummy('uidg', 'DP02', 1210., 110., 222., 270.)
            set JefePres_Pieza[b + 2] = JefePres_Dummy('uidb', 'DP03', 848., 106., 200., 270.)
            set JefePres_Pieza[b + 3] = JefePres_Dummy('uidb', nombre, 960., 120., 200., 270.)
''', '''            set b = p * 48
            // v26s: las piezas fijas ya existen (JefePres_Crear); sólo el nombre y el jefe se crean aquí.
            call JefePres_Crear(p)
            call JefePres_Mostrar(JefePres_Pieza[b], 2000., 900., 380.)
            call JefePres_Mostrar(JefePres_Pieza[b + 1], 1210., 110., 222.)
            call JefePres_Mostrar(JefePres_Pieza[b + 2], 848., 106., 200.)
            set JefePres_Pieza[b + 3] = JefePres_Dummy('uidb', nombre, 960., 120., 200., 270.)
''')
cambia('''                set JefePres_Pieza[b + 5 + k] = JefePres_Dummy('uidg', 'DP04' + k, 420., 840., 215., 270.)
                set k = k + 1
            endloop
            set k = 0
            loop
                exitwhen k >= 28
                set JefePres_Pieza[b + 10 + k] = JefePres_Dummy('uidg', 'DP01', JefePres_RL[k], JefePres_RL[k] / 10., 376., 270.)
''', '''                call JefePres_Mostrar(JefePres_Pieza[b + 5 + k], 420., 840., 215.)
                set k = k + 1
            endloop
            set k = 0
            loop
                exitwhen k >= 28
                call JefePres_Mostrar(JefePres_Pieza[b + 10 + k], JefePres_RL[k], JefePres_RL[k] / 10., 376.)
''')
cambia('''        if JefePres_Pieza[i] != null then
            call RemoveUnit(JefePres_Pieza[i])
            set JefePres_Pieza[i] = null
        endif
        set i = i + 1
    endloop
    set JefePres_Activa = false
''', '''        if JefePres_Pieza[i] != null then
            // v26s: el nombre (3) y el jefe (4) se borran; las fijas se ocultan para la siguiente.
            if ModuloInteger(i, 48) == 3 or ModuloInteger(i, 48) == 4 then
                call RemoveUnit(JefePres_Pieza[i])
                set JefePres_Pieza[i] = null
            else
                call SetUnitVertexColor(JefePres_Pieza[i], 0, 0, 0, 0)
                call ShowUnit(JefePres_Pieza[i], false)
            endif
        endif
        set i = i + 1
    endloop
    set JefePres_Activa = false
''')

# ---------------------------------------------------------------- 3. registro
var = ''
if 'call Reg("inicio v26r-prueba")' in src:
    assert not REGISTRO
    cambia('call PreloadGenEnd("lat\\\\v26r-1.txt")', 'call PreloadGenEnd("lat\\\\v26s-1.txt")')
    cambia('call Reg("inicio v26r-prueba")', 'call Reg("inicio v26s-prueba")')
    var = '(prueba)'
elif 'call Reg("inicio v26r-lan")' in src:
    assert not REGISTRO
    cambia('"lat\\\\v26r-lan-j"', '"lat\\\\v26s-lan-j"')
    cambia('call Reg("inicio v26r-lan")', 'call Reg("inicio v26s-lan")')
    var = '(lan)'
elif REGISTRO:
    assert 'function Reg takes string s returns nothing' not in src
    # Como el de la -lan (un archivo por jugador), con tope de 1500 líneas; aquí sólo escribe lo del jefe.
    cambia('sound Ronda_TemaNuevo = null\n', '''sound Ronda_TemaNuevo = null
// v26s-registro: registro del jefe.
string array Reg_L
integer Reg_N = 0
boolean Reg_Sucio = false
timer Reg_Reloj = null
''')
    cambia('function Bolsa_Poner takes integer p, integer cam returns nothing\n', '''// v26s-registro: registro (lat\\v26s-registro-j<jugador>.txt), copiado de la -lan.
function Reg takes string s returns nothing
    if Reg_N < 1500 and Reg_Reloj != null then
        set Reg_L[Reg_N] = R2SW(TimerGetElapsed(Reg_Reloj), 1, 1) + " " + s
        set Reg_N = Reg_N + 1
        set Reg_Sucio = true
    endif
endfunction

function Reg_B takes boolean b returns string
    if b then
        return "1"
    endif
    return "0"
endfunction

function Reg_Volcar takes nothing returns nothing
    local integer i = 0
    if not Reg_Sucio then
        return
    endif
    set Reg_Sucio = false
    call PreloadGenClear()
    call PreloadGenStart()
    loop
        exitwhen i >= Reg_N
        call Preload(Reg_L[i])
        set i = i + 1
    endloop
    call PreloadGenEnd("lat\\\\v26s-registro-j" + I2S(GetPlayerId(GetLocalPlayer())) + ".txt")
endfunction

function Reg_Init takes nothing returns nothing
    set Reg_Reloj = CreateTimer()
    call TimerStart(Reg_Reloj, 100000., false, null)
    call TimerStart(CreateTimer(), 2., true, function Reg_Volcar)
    call Reg("inicio v26s-jugadores-registro")
endfunction

function Bolsa_Poner takes integer p, integer cam returns nothing
''')
    cambia('    call ExecuteFunc("Pj_Init")\n', '    call ExecuteFunc("Pj_Init")\n    call ExecuteFunc("Reg_Init")\n')
    # Las líneas del jefe que ya tenía la -prueba.
    cambia('''        set Jefe_Mover = false
        call SetUnitPosition(DevJefe, Jefe_X, Jefe_Y)
''', '''        set Jefe_Mover = false
        call Reg("jefe movido a la bolsa " + I2S(R2I(Jefe_X)) + "," + I2S(R2I(Jefe_Y)))
        call SetUnitPosition(DevJefe, Jefe_X, Jefe_Y)
''')
    cambia('''    if Rush_Modo and g == 0 then
        call BM_VidaMax(u, - R2I(GetUnitState(u, UNIT_STATE_MAX_LIFE) * 0.3 + 0.5))
        call SetWidgetLife(u, GetUnitState(u, UNIT_STATE_MAX_LIFE))
''', '''    if Rush_Modo and g == 0 then
        call Reg("jefe vida antes " + I2S(R2I(GetUnitState(u, UNIT_STATE_MAX_LIFE))) + " id " + I2S(id))
        call BM_VidaMax(u, - R2I(GetUnitState(u, UNIT_STATE_MAX_LIFE) * 0.3 + 0.5))
        call SetWidgetLife(u, GetUnitState(u, UNIT_STATE_MAX_LIFE))
        call Reg("jefe vida despues " + I2S(R2I(GetUnitState(u, UNIT_STATE_MAX_LIFE))) + " tanda " + I2S(Rush_Tanda()))
''')
    cambia('''            set Jefe_Y = GetUnitY(Jefe_Bolsa)
            set Jefe_Bolsa = null
''', '''            set Jefe_Y = GetUnitY(Jefe_Bolsa)
            call Reg("jefe suelto cogida=" + Reg_B(cogida) + " en=" + I2S(R2I(Jefe_X)) + "," + I2S(R2I(Jefe_Y)))
            set Jefe_Bolsa = null
''')
    cambia('''            set Jefe_Espera = true
        endif
    endif
endfunction
''', '''            set Jefe_Espera = true
            call Reg("jefe espera bolsa en=" + I2S(R2I(GetUnitX(u))) + "," + I2S(R2I(GetUnitY(u))))
        endif
    endif
endfunction
''')
    var = '(jugadores-registro)'
else:
    assert 'function Reg takes string s returns nothing' not in src

if var:
    # Trazas nuevas del jefe, en todas las variantes con registro.
    cambia('function Bolsa_Poner takes integer p, integer cam returns nothing\n', '''// v26s: puerta del jefe que toca, por motivo (1 fase aún sin su mitad, 2 bolsa del anterior, 3 presentación, 4 abierta),
// sólo al cambiar.
function JefeReg_Puerta takes integer m, integer gate returns nothing
    if m != Jefe_RegMotivo then
        set Jefe_RegMotivo = m
        call Reg("puerta jefe motivo=" + I2S(m) + " gate=" + I2S(gate) + " pend=" + I2S(Jefe_Pend) + " libre=" + Reg_B(Jefe_Libre) + " espera=" + Reg_B(Jefe_Espera) + " lista=" + Reg_B(JefePres_Lista) + " pres=" + Reg_B(JefePres_Activa) + " barra=" + I2S(JefeBarra_Estado))
    endif
endfunction

function JefeReg_Unidad takes unit u returns string
    if u == null then
        return "ninguna"
    endif
    return GetUnitName(u) + " id=" + I2S(GetUnitTypeId(u)) + " dueño=" + I2S(GetPlayerId(GetOwningPlayer(u)))
endfunction

function Bolsa_Poner takes integer p, integer cam returns nothing
''')
    cambia('boolean JefePres_Lista= false\n', '''boolean JefePres_Lista= false
// v26s: registro del jefe (último motivo de su puerta y salida).
integer Jefe_RegMotivo = -1
real Jefe_RegT0 = 0.
''')
    cambia('''                if not ( Jefe_Libre and s__WaveSlot_killGate[s] == Jefe_Pend ) then
                    return false
                endif
''', '''                if not ( Jefe_Libre and s__WaveSlot_killGate[s] == Jefe_Pend ) then
                    if s__WaveSlot_killGate[s] == Jefe_Pend then
                        call JefeReg_Puerta(1, s__WaveSlot_killGate[s])
                    endif
                    return false
                endif
''')
    cambia('''            if s__WaveSlot_isBoss[s] and Jefe_Espera then
                return false
            endif
            if s__WaveSlot_isBoss[s] and not JefePres_Lista then
''', '''            if s__WaveSlot_isBoss[s] and Jefe_Espera then
                call JefeReg_Puerta(2, s__WaveSlot_killGate[s])
                return false
            endif
            if s__WaveSlot_isBoss[s] and not JefePres_Lista then
                call JefeReg_Puerta(3, s__WaveSlot_killGate[s])
''')
    cambia('''                return false
            endif
            return true
        endfunction
        // v14i: el bot con menos vivas''', '''                return false
            endif
            if s__WaveSlot_isBoss[s] then
                call JefeReg_Puerta(4, s__WaveSlot_killGate[s])
            endif
            return true
        endfunction
        // v14i: el bot con menos vivas''')
    cambia('''    set JefePres_EsDemo = false
    call JefePres_Iniciar()
endfunction
''', '''    set JefePres_EsDemo = false
    call Reg("pres empieza N=" + I2S(JefePres_N) + " raza=" + I2S(JefePres_Raza) + " pend=" + I2S(Jefe_Pend))
    call JefePres_Iniciar()
endfunction
''')
    cambia('''    if JefeBarra_Estado == 1 and t >= 2.80 then
        set JefeBarra_Estado = 2
''', '''    if JefeBarra_Estado == 1 and t >= 2.80 then
        set JefeBarra_Estado = 2
        call Reg("barra llena demo=" + Reg_B(JefeBarra_Demo) + " vivo=" + Reg_B(vivo) + " jefe=" + JefeReg_Unidad(DevJefe))
''')
    cambia('''            set JefeBarra_Estado = 3
            set JefeBarra_T0 = t
''', '''            set JefeBarra_Estado = 3
            set JefeBarra_T0 = t
            call Reg("barra fuera demo=" + Reg_B(JefeBarra_Demo) + " visto=" + Reg_B(JefeBarra_Visto) + " vivo=" + Reg_B(vivo) + " lista=" + Reg_B(JefePres_Lista) + " t=" + R2SW(t, 1, 2))
''')
    cambia('''    call DevJefe_Limpiar()
    set DevJefe=GetWaveEventUnit()
''', '''    call DevJefe_Limpiar()
    set DevJefe=GetWaveEventUnit()
    set Jefe_RegT0 = TimerGetElapsed(Reg_Reloj)
    set Jefe_RegMotivo = -1
    call Reg("jefe aparece " + JefeReg_Unidad(DevJefe) + " vida=" + I2S(R2I(GetWidgetLife(DevJefe))) + "/" + I2S(R2I(GetUnitState(DevJefe, UNIT_STATE_MAX_LIFE))) + " en=" + I2S(R2I(GetUnitX(DevJefe))) + "," + I2S(R2I(GetUnitY(DevJefe))) + " jug=" + I2S(DevWave_Jug))
''')
    cambia('''    if DevJefe != null and GetWaveEventUnit() == DevJefe then
        // v25d: premio del jefe (4 mejoras al azar por jugador).
''', '''    if DevJefe != null and GetWaveEventUnit() == DevJefe then
        call Reg("jefe muere tras " + R2SW(TimerGetElapsed(Reg_Reloj) - Jefe_RegT0, 1, 2) + " s max=" + I2S(R2I(GetUnitState(DevJefe, UNIT_STATE_MAX_LIFE))) + " asesino=" + JefeReg_Unidad(GetWaveEventKiller()) + " pend=" + I2S(Jefe_Pend))
        // v25d: premio del jefe (4 mejoras al azar por jugador).
''')
    cambia('''    if not DevJefe_Vivo() then
        call DevJefe_Limpiar()
    endif
endfunction
''', '''    if not DevJefe_Vivo() then
        if DevJefe != null then
            call Reg("jefe perdido sin muerte tipo=" + I2S(GetUnitTypeId(DevJefe)) + " vida=" + R2SW(GetWidgetLife(DevJefe), 1, 1))
        endif
        call DevJefe_Limpiar()
    endif
endfunction
''')
    cambia('''        set JefePres_Lista=false
        loop
''', '''        set JefePres_Lista=false
        call Reg("oleada nueva: jefes pend=" + I2S(n - k) + " k0=" + I2S(k))
        loop
''')
    cambia('''            if GetTriggerUnit() == DevJefe and not Arm_DeArma then
''', '''            // v26s: golpes al jefe en sus 3 primeros segundos y los de más de un 20 % de su vida.
            if GetTriggerUnit() == DevJefe and (TimerGetElapsed(Reg_Reloj) - Jefe_RegT0 < 3. or GetEventDamage() > 0.2 * GetUnitState(DevJefe, UNIT_STATE_MAX_LIFE)) then
                call Reg("golpe jefe " + R2SW(GetEventDamage(), 1, 0) + " vida=" + I2S(R2I(GetWidgetLife(DevJefe))) + " arma=" + Reg_B(Arm_DeArma) + " de " + JefeReg_Unidad(s))
            endif
            if GetTriggerUnit() == DevJefe and not Arm_DeArma then
''')
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v26s: música al sonar, presentación reutilizada', var)
