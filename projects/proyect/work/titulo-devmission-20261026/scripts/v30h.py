#!/usr/bin/env python3
"""v30h (03/12/2026), sobre v30g.

- Zombi «Peruano» en el tipo k9 de la raza 6 (Ciudadela) y en ntrd/ne09/nj0A de pattack (objetos en
  peruano_v30h.py): altura de la barra (Sup_Barra), círculo de selección (UnitHitShape) y presentación del jefe
  (JefePres_Medidas raza 6, ranura 10) con las medidas del modelo nuevo.
- Cartas 151 (daño de armas) y 153 (daño de técnicas): +0,1 % a +0,7 % (antes +1 % a +7 %). Sobrecarga (152) y área
  (154) siguen en enteros. Info_Pc muestra decimales.
- Rachas: 13 escalas de racha y 10 de multibaja con grupos de sonidos; sale uno al azar con su texto (KillZone 5.7c,
  Dev Us 0.76a y los de Dota). Fresh Meat con la primera élite de cada wave. Al caer el héroe: RompeRacha/RompeCombo,
  risa e insulto (una sola pareja si caen varios en 2 s) y, al empezar la cuenta de revivir, RageQuit sólo para él.
  Let's get it on al empezar cada wave; latido local por debajo del 25 % de vida.
- Luz del jefe en los dos jefes (antes sólo el A, o el B si el A había muerto).
- Chat propio: los mensajes de los jugadores se borran (ClearTextMessages) y se dibujan al centro abajo, 5 filas de hasta
  3 renglones, el nuevo abajo; 10 s cada uno. Los avisos del mapa (Vidas, Has revivido, Purga...) van al mismo panel.
  Los comandos que empiezan por «-» no se dibujan. Sin HUD (menús, diálogo) el chat sigue siendo el normal.
Uso: v30h.py ENTRADA_V30G.j SALIDA.j DURACIONES.tsv
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v30g:' in src and 'Chat_Agregar' not in src
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
DUR = {}
for linea in Path(sys.argv[3]).read_text('utf-8').splitlines():
    a, b, _ = linea.split('\t')
    DUR[a] = float(b)
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


def f(nombre):
    """Ruta JASS y duración de un sonido importado."""
    if nombre in DUR:
        return 'war3mapImported\\\\' + nombre, DUR[nombre]
    dota = {'spree': 2.46, 'dominate': 1.88, 'mega': 2.69, 'unstop': 2.09, 'wicked': 2.69, 'monster': 3.42,
            'godlike': 1.88, 'holy': 2.40, 'double': 2.09, 'triple': 1.99, 'ultra': 2.66, 'rampage': 2.04}
    return f'war3mapImported\\\\announcer_kill_{nombre}_01.mp3', dota[nombre]


# ---------------------------------------------------------------- zombi Peruano
cambia('''    elseif id == 'ntrd' then
        return 112.0''', '''    elseif id == 'ntrd' then
        // v30h: zombi Peruano (antes gigante de la montaña).
        return 111.0''')
cambia('''    elseif id == 'nj0A' then
        return 739.0''', '''    elseif id == 'nj0A' then
        return 738.0''')
for c, e, j in (("'ntrd'", "'ne09'", "'nj0A'"), ("'zc69'", "'ze69'", "'zj69'")):
    cambia(f"call s__UnitHitShape_register({c} , 3.0 , 64.0)", f"call s__UnitHitShape_register({c} , 2.035 , 64.0)")
    cambia(f"call s__UnitHitShape_register({e} , 4.8 , 115.2)", f"call s__UnitHitShape_register({e} , 3.256 , 115.2)")
    cambia(f"call s__UnitHitShape_register({j} , 11.13 , 172.8)", f"call s__UnitHitShape_register({j} , 7.548 , 172.8)")
cambia('''        set JefePres_Escala[10] = 0.4873
        set JefePres_OX[10] = 1.4
        set JefePres_OY[10] = 683.9
    elseif JefePres_Raza == 7 then''', '''        // v30h: zombi Peruano (PresRaza69.mdx, peruano_v30h.py).
        set JefePres_Escala[10] = 1.1684
        set JefePres_OX[10] = -28.1
        set JefePres_OY[10] = 716.5
    elseif JefePres_Raza == 7 then''')

# ---------------------------------------------------------------- décimas en 151 y 153
cambia('''function Rush_Efecto takes integer p, integer x, integer e, integer q returns nothing
    local real f = 0.01 * I2R(q + 1)
    local integer i
''', '''function Rush_Efecto takes integer p, integer x, integer e, integer q returns nothing
    local real f = 0.01 * I2R(q + 1)
    local integer i
    // v30h: daño de armas y de técnicas en décimas (+0,1 % a +0,7 %).
    if x == 151 or x == 153 then
        set f = 0.001 * I2R(q + 1)
    endif
''')
cambia('''        return "|cffff7070Armas · acumulable|r|n+" + I2S(v) + " % de daño de|ntodas tus armas."''',
       '''        return "|cffff7070Armas · acumulable|r|n+" + Mut_Pc(0.1 * I2R(v)) + " % de daño de|ntodas tus armas."''')
cambia('''        return "|cffb4dcffTécnicas · acumulable|r|n+" + I2S(v) + " % de daño de|ntodas tus técnicas."''',
       '''        return "|cffb4dcffTécnicas · acumulable|r|n+" + Mut_Pc(0.1 * I2R(v)) + " % de daño de|ntodas tus técnicas."''')
cambia('''function Info_Pc takes real f returns string
    return I2S(R2I(f * 100. + 0.5))
endfunction''', '''// v30h: con decimales (daño en décimas desde v30h).
function Info_Pc takes real f returns string
    return Mut_Pc(f * 100.)
endfunction''')

# ---------------------------------------------------------------- globales
cambia('integer Racha_PrimeraRonda= 0\n', '''integer Racha_PrimeraRonda= 0
// v30h: grupos de sonidos por escala (racha t: índices t*2+o; multibaja t: 40+t*2+o), Fresh Meat por wave.
integer array Racha_Opc
integer Racha_OlaId = 0
integer Racha_FrescaOla = 0
// v30h: sonidos al caer el héroe (risa, insulto, RageQuit local), uno tras otro.
string array Mue_Son
real array Mue_Dur
integer array Mue_Para
integer Mue_N = 0
real Mue_Espera = 0.
real Mue_Ultima = -10.
string array Mue_Risa
real array Mue_RisaD
string array Mue_Ins
real array Mue_InsD
real array Lat_T
// v30h: chat propio (anillo de 16 mensajes; 5 filas por jugador).
string array Chat_Tx
integer array Chat_Lin
integer array Chat_Para
real array Chat_Fin
integer Chat_Sig = 0
integer Chat_Ver = 0
integer Chat_NLin = 1
integer array Chat_UI
integer array Chat_Fila
boolean array Chat_VShow
integer array Chat_Visto
boolean array Chat_Ok
trigger Chat_Tr = null
timer Chat_Reloj = null
''')

# ---------------------------------------------------------------- rachas: escalas al azar
cambia('''    // v19y: umbrales de Racha_TierUmbral (40 ... 600); tras el último, cada 100. v23h: a la mitad (20 ... 300, 50).
    set t = 8
    loop
        exitwhen t == 0 or Racha_N[p] >= Racha_TierUmbral[t]
        set t = t - 1
    endloop
    if t > Racha_Tier[p] or ( t == 8 and Racha_N[p] >= Racha_TierN[p] + 50 ) then''',
       '''    // v19y: umbrales de Racha_TierUmbral (40 ... 600); tras el último, cada 100. v23h: a la mitad (20 ... 300, 50).
    // v30h: 13 escalas (10 ... 550) y, tras la última, cada 100; cada escala con un grupo de sonidos al azar.
    set t = 13
    loop
        exitwhen t == 0 or Racha_N[p] >= Racha_TierUmbral[t]
        set t = t - 1
    endloop
    if t > Racha_Tier[p] or ( t == 13 and Racha_N[p] >= Racha_TierN[p] + 100 ) then''')
cambia('''        call Racha_Poner("|cffffff00" + Racha_Nombre[t] + "|r (" + I2S(Racha_N[p]) + ")", Racha_Son[t], Racha_Dur[t], p, 2)''',
       '''        set o = t * 2 + GetRandomInt(0, Racha_Opc[t] - 1)
        call Racha_Poner("|cffffff00" + Racha_Nombre[o] + "|r (" + I2S(Racha_N[p]) + ")", Racha_Son[o], Racha_Dur[o], p, 2)''')
cambia('''    set Racha_MultiFin[p] = ahora + 3.
    set t = 4
    loop
        exitwhen t == 0 or Racha_Multi[p] >= Racha_MultiUmbral[t]
        set t = t - 1
    endloop
    if t > Racha_MultiTier[p] or ( t == 4 and Racha_Multi[p] >= Racha_MultiN[p] + 8 ) then''',
       '''    set Racha_MultiFin[p] = ahora + 3.
    // v30h: 10 escalas (8 ... 125) y, tras la última, cada 15.
    set t = 10
    loop
        exitwhen t == 0 or Racha_Multi[p] >= Racha_MultiUmbral[t]
        set t = t - 1
    endloop
    if t > Racha_MultiTier[p] or ( t == 10 and Racha_Multi[p] >= Racha_MultiN[p] + 15 ) then''')
cambia('''        call Racha_Poner("|cff66ccff" + Racha_Nombre[10 + t] + "|r (" + I2S(Racha_Multi[p]) + ")", Racha_Son[10 + t], Racha_Dur[10 + t], p, 3)''',
       '''        set o = 40 + t * 2 + GetRandomInt(0, Racha_Opc[20 + t] - 1)
        call Racha_Poner("|cff66ccff" + Racha_Nombre[o] + "|r (" + I2S(Racha_Multi[p]) + ")", Racha_Son[o], Racha_Dur[o], p, 3)''')
cambia('''function Racha_Muerte takes integer p returns nothing
    local integer t
''', '''function Racha_Muerte takes integer p returns nothing
    local integer t
    local integer o
''')

# Al caer: RompeRacha, RompeCombo, risa e insulto; Fresh Meat; cola de sonidos de muerte; chat.
cambia('''// El personaje de p cayó: pierde la racha y el multikill.
function Racha_Romper takes integer p returns nothing
    if Racha_N[p] >= 20 then
        call Racha_Poner("|cffff6666perdió su racha|r (" + I2S(Racha_N[p]) + ")", "war3mapImported\\\\RDK_RompeRacha.mp3", 1.64, p, 4)
    endif
''', '''// v30h: un sonido de la cola de muerte (para -1 todos, o sólo el jugador para). Empieza 1 s después si estaba vacía.
function Mue_Poner takes string son, real dur, integer para returns nothing
    if Mue_N >= 12 then
        return
    endif
    if Mue_N == 0 and Mue_Espera < 1. then
        set Mue_Espera = 1.
    endif
    set Mue_Son[Mue_N] = son
    set Mue_Dur[Mue_N] = dur
    set Mue_Para[Mue_N] = para
    set Mue_N = Mue_N + 1
endfunction

// v30h: desde Racha_Paso (0,05 s, igual en todos los clientes); sólo el sonido es local.
function Mue_Paso takes nothing returns nothing
    local integer i = 0
    if Mue_Espera > 0. then
        set Mue_Espera = Mue_Espera - 0.05
    elseif Mue_N > 0 then
        if Mue_Para[0] < 0 or GetLocalPlayer() == Player(Mue_Para[0]) then
            call Racha_Sonar(Mue_Son[0])
        endif
        set Mue_Espera = Mue_Dur[0] + 0.2
        set Mue_N = Mue_N - 1
        loop
            exitwhen i >= Mue_N
            set Mue_Son[i] = Mue_Son[i + 1]
            set Mue_Dur[i] = Mue_Dur[i + 1]
            set Mue_Para[i] = Mue_Para[i + 1]
            set i = i + 1
        endloop
    endif
endfunction

// v30h: Fresh Meat con la primera élite que cae en cada wave (desde Mvp_Muerte).
function Racha_Fresca takes integer p returns nothing
    if Ronda_Activa and not Ronda_Descanso and Racha_OlaId != Racha_FrescaOla then
        set Racha_FrescaOla = Racha_OlaId
        call Racha_Poner("|cffff9933FRESH MEAT|r (primera élite)", "war3mapImported\\\\KZ_FreshMeat.mp3", ''' + f"{DUR['KZ_FreshMeat.mp3']:.2f}" + ''', p, 1)
    endif
endfunction

// El personaje de p cayó: pierde la racha y el multikill.
// v30h: también sin vidas (RapidPair_tick); combo roto, risa e insulto (una pareja si caen varios en 2 s).
function Racha_Romper takes integer p returns nothing
    local real ahora = TimerGetElapsed(s__RapidPair_clock)
    if Racha_N[p] >= 20 then
        call Racha_Poner("|cffff6666perdió su racha|r (" + I2S(Racha_N[p]) + ")", "war3mapImported\\\\RDK_RompeRacha.mp3", 1.64, p, 4)
    endif
    if ahora <= Racha_MultiFin[p] and Racha_Multi[p] >= 50 then
        call Racha_Poner("|cffff6666rompió su combo|r (" + I2S(Racha_Multi[p]) + ")", "war3mapImported\\\\RDK_RompeCombo2.mp3", ''' + f"{DUR['RDK_RompeCombo2.mp3']:.2f}" + ''', p, 4)
    elseif ahora <= Racha_MultiFin[p] and Racha_Multi[p] >= 8 then
        call Racha_Poner("|cffff6666rompió su combo|r (" + I2S(Racha_Multi[p]) + ")", "war3mapImported\\\\RDK_RompeCombo1.mp3", ''' + f"{DUR['RDK_RompeCombo1.mp3']:.2f}" + ''', p, 4)
    endif
    if ahora - Mue_Ultima >= 2. then
        set Mue_Ultima = ahora
        set Mue_Espera = RMaxBJ(Mue_Espera, 1.)
        call Mue_Poner(Mue_Risa[GetRandomInt(0, 4)], 0., -1)
        set Mue_Dur[Mue_N - 1] = Mue_RisaD[0]
        call Mue_Poner(Mue_Ins[GetRandomInt(0, 9)], 0., -1)
    endif
''')
# La duración de cada risa/insulto va con su archivo: se buscan por nombre en Mue_Poner. Más simple: elegir el índice.
cambia('''        call Mue_Poner(Mue_Risa[GetRandomInt(0, 4)], 0., -1)
        set Mue_Dur[Mue_N - 1] = Mue_RisaD[0]
        call Mue_Poner(Mue_Ins[GetRandomInt(0, 9)], 0., -1)
''', '''        set k = GetRandomInt(0, 4)
        call Mue_Poner(Mue_Risa[k], Mue_RisaD[k], -1)
        set k = GetRandomInt(0, 9)
        call Mue_Poner(Mue_Ins[k], Mue_InsD[k], -1)
''')
cambia('''function Racha_Romper takes integer p returns nothing
    local real ahora = TimerGetElapsed(s__RapidPair_clock)
''', '''function Racha_Romper takes integer p returns nothing
    local real ahora = TimerGetElapsed(s__RapidPair_clock)
    local integer k
''')

# ---------------------------------------------------------------- chat propio (después de Racha_Romper)
CHAT = r'''
// v30h: chat propio. ¿c es un carácter ASCII imprimible? (para no cortar una letra con tilde en dos).
function Chat_Ascii takes string c returns boolean
    local string a = " !\"#$%&'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_`abcdefghijklmnopqrstuvwxyz{}~"
    local integer i = 0
    loop
        exitwhen i >= 94
        if SubString(a, i, i + 1) == c then
            return true
        endif
        set i = i + 1
    endloop
    return false
endfunction

// Parte s en renglones de hasta ancho caracteres (el primero empieza en la columna col), con |n entre ellos; como mucho
// 3 renglones, y si no cabe termina en «...». Los códigos |c y |r no ocupan. Deja el número de renglones en Chat_NLin.
function Chat_Partir takes string s, integer ancho, integer col returns string
    local integer l = StringLength(s)
    local integer i = 0
    local integer ini = 0
    local integer esp = -1
    local integer c
    local string r = ""
    set Chat_NLin = 1
    loop
        exitwhen i >= l
        if SubString(s, i, i + 2) == "|c" or SubString(s, i, i + 2) == "|C" then
            set i = i + 10
        elseif SubString(s, i, i + 2) == "|r" then
            set i = i + 2
        elseif SubString(s, i, i + 2) == "|n" then
            if Chat_NLin == 3 then
                set r = r + SubString(s, ini, i) + "..."
                set ini = l
                set i = l
            else
                set Chat_NLin = Chat_NLin + 1
                set col = 0
                set esp = -1
                set i = i + 2
            endif
        else
            if SubString(s, i, i + 1) == " " then
                set esp = i
            endif
            set col = col + 1
            if col > ancho then
                if Chat_NLin == 3 then
                    set c = i
                    loop
                        exitwhen c <= ini + 1 or Chat_Ascii(SubString(s, c, c + 1))
                        set c = c - 1
                    endloop
                    set r = r + SubString(s, ini, c) + "..."
                    set ini = l
                    set i = l
                else
                    if esp > ini then
                        set r = r + SubString(s, ini, esp) + "|n"
                        set col = i - esp
                        set ini = esp + 1
                    else
                        set c = i
                        loop
                            exitwhen c <= ini + 1 or Chat_Ascii(SubString(s, c, c + 1))
                            set c = c - 1
                        endloop
                        set r = r + SubString(s, ini, c) + "|n"
                        set col = i - c + 1
                        set ini = c
                    endif
                    set esp = -1
                    set Chat_NLin = Chat_NLin + 1
                    set i = i + 1
                endif
            else
                set i = i + 1
            endif
        endif
    endloop
    if ini < l then
        set r = r + SubString(s, ini, l)
    endif
    return r
endfunction

// Un mensaje en el anillo (para -1 todos, o sólo el jugador para), dur segundos. Igual en todos los clientes.
function Chat_Agregar takes integer para, string pre, string s, real dur returns nothing
    local integer i = Chat_Sig
    set Chat_Tx[i] = pre + Chat_Partir(s, 46, Racha_Largo(pre))
    set Chat_Lin[i] = Chat_NLin
    set Chat_Para[i] = para
    set Chat_Fin[i] = dur
    set Chat_Sig = ModuloInteger(i + 1, 16)
    set Chat_Ver = Chat_Ver + 1
endfunction

// Avisos del mapa: al panel si se ve el HUD; si no, como antes.
function Chat_Aviso takes player pl, real dur, string s returns nothing
    if HealthBars__Visible then
        call Chat_Agregar(GetPlayerId(pl), "", s, RMaxBJ(dur, 4.))
    else
        call DisplayTimedTextToPlayer(pl, 0., 0., dur, s)
    endif
endfunction

function Chat_AvisoTodos takes real dur, string s returns nothing
    if HealthBars__Visible then
        call Chat_Agregar(-1, "", s, RMaxBJ(dur, 4.))
    else
        call DisplayTimedTextToForce(GetPlayersAll(), dur, s)
    endif
endfunction

function Chat_Limpiar takes nothing returns nothing
    call ClearTextMessages()
endfunction

// Mensaje de un jugador: fuera el texto del juego (ahora y en el siguiente cuadro) y al panel con su nombre.
function Chat_Evento takes nothing returns nothing
    local string s = GetEventPlayerChatString()
    local integer p = GetPlayerId(GetTriggerPlayer())
    if not HealthBars__Visible then
        return
    endif
    call ClearTextMessages()
    call TimerStart(Chat_Reloj, 0., false, function Chat_Limpiar)
    if StringLength(s) == 0 or SubString(s, 0, 1) == "-" then
        return
    endif
    call Chat_Agregar(-1, Racha_NombreJ(p) + ": ", s, 10.)
endfunction

// Desde Racha_Paso: caducan los mensajes.
function Chat_Paso takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i > 15
        if Chat_Fin[i] > 0. then
            set Chat_Fin[i] = Chat_Fin[i] - 0.05
            if Chat_Fin[i] <= 0. then
                set Chat_Ver = Chat_Ver + 1
            endif
        endif
        set i = i + 1
    endloop
endfunction

function Chat_Init takes nothing returns nothing
    local integer i = 0
    set Chat_Tr = CreateTrigger()
    set Chat_Reloj = CreateTimer()
    loop
        exitwhen i > 11
        call TriggerRegisterPlayerChatEvent(Chat_Tr, Player(i), "", false)
        set i = i + 1
    endloop
    call TriggerAddAction(Chat_Tr, function Chat_Evento)
endfunction
'''
cambia('''function Racha_Texto takes integer ui,string s,real size,real y returns nothing''',
       CHAT.lstrip('\n') + '''
function Racha_Texto takes integer ui,string s,real size,real y returns nothing''')

# Panel por jugador, en el repaso del HUD (después de Racha_Hud, que define Racha_TTCrear/TTQuitar antes).
CHAT_HUD = r'''
// v30h: las 5 filas del chat de p: el mensaje más nuevo abajo (Y 690) y los anteriores encima; cada renglón 20 px.
function Chat_Hud takes integer p, integer cam returns nothing
    local integer k = 0
    local integer i
    local integer n = 0
    local integer v
    local real y = 690.
    local boolean vis
    if not Chat_Ok[p] then
        return
    endif
    if Chat_Visto[p] != Chat_Ver then
        set Chat_Visto[p] = Chat_Ver
        set i = 1
        loop
            exitwhen i > 16 or n > 4
            set v = ModuloInteger(Chat_Sig - i + 16, 16)
            if Chat_Fin[v] > 0. and ( Chat_Para[v] < 0 or Chat_Para[v] == p ) then
                set Chat_Fila[p * 5 + n] = v
                set n = n + 1
            endif
            set i = i + 1
        endloop
        loop
            exitwhen n > 4
            set Chat_Fila[p * 5 + n] = -1
            set n = n + 1
        endloop
        // Texto nuevo en cada fila visible (al volver a verse se pone de nuevo).
        loop
            exitwhen k > 4
            set Chat_VShow[p * 5 + k] = false
            call s__UIText_show(Chat_UI[p * 5 + k], false, cam)
            call Racha_TTQuitar(Chat_UI[p * 5 + k])
            set k = k + 1
        endloop
        set k = 0
    endif
    loop
        exitwhen k > 4
        set v = Chat_Fila[p * 5 + k]
        set vis = HealthBars__Visible and v >= 0
        if vis and not Chat_VShow[p * 5 + k] then
            set Chat_VShow[p * 5 + k] = true
            call Racha_TTCrear(p, Chat_UI[p * 5 + k])
            call JefeTx_Texto(Chat_UI[p * 5 + k], s__UIText_text[Chat_UI[p * 5 + k]], Chat_Tx[v], 0.018)
        elseif not vis and Chat_VShow[p * 5 + k] then
            set Chat_VShow[p * 5 + k] = false
            call s__UIText_show(Chat_UI[p * 5 + k], false, cam)
            call Racha_TTQuitar(Chat_UI[p * 5 + k])
        endif
        if vis then
            // Como Punt_Pos (más abajo en el script): el bloque crece hacia arriba desde su último renglón.
            call s__UIText_setPosition(Chat_UI[p * 5 + k], (750. - 960.) / 728., (420. - (y - 150. * 0.018)) / 390.)
            call s__UIText_show(Chat_UI[p * 5 + k], true, cam)
            set y = y - 20. * I2R(Chat_Lin[v]) - 6.
        endif
        set k = k + 1
    endloop
endfunction
'''
cambia('''// Al entrar p en la partida.
function Racha_Alta takes integer p returns nothing''', CHAT_HUD.lstrip('\n') + '''
// v30h: una entrada de la tabla de rachas (i: racha t*2+o, multibaja 40+t*2+o).
function Racha_Fijar takes integer i, string nom, string son, real dur returns nothing
    set Racha_Nombre[i] = nom
    set Racha_Son[i] = son
    set Racha_Dur[i] = dur
endfunction

// Al entrar p en la partida.
function Racha_Alta takes integer p returns nothing''')
cambia('''            call Racha_Hud(p , cam)
''', '''            call Racha_Hud(p , cam)
            call Chat_Hud(p , cam)
''')

# Tablas nuevas en Racha_Alta.
RACHA = [
    (10, [('Sed de sangre', 'KZ_Bloodlust.mp3')]),
    (20, [('Killing Spree', 'spree'), ('Matanza', 'KZ_KillingSpree.mp3')]),
    (45, [('Dominating', 'dominate'), ('Dominación', 'KZ_Domination.mp3')]),
    (60, [('Asesino en serie', 'KZ_SerialKiller.mp3'), ('Killer Status', 'RDK_Domina1.mp3')]),
    (75, [('Mega Kill', 'mega'), ('Awesome!', 'RDK_Domina2.mp3')]),
    (110, [('Unstoppable', 'unstop'), ('Imparable', 'KZ_Unstoppable.mp3')]),
    (150, [('Wicked Sick', 'wicked'), ('Enfermo malvado', 'KZ_WickedSick.mp3')]),
    (195, [('Monster Kill', 'monster'), ('What a Monster!', 'RDK_Domina3.mp3')]),
    (245, [('Godlike', 'godlike'), ('GODLIKE', 'RDK_Domina6.mp3')]),
    (300, [('Beyond Godlike', 'holy'), ('Legendario', 'KZ_Legendary.mp3')]),
    (360, [('Masacre', 'KZ_Masacre.mp3'), ('Baño de sangre', 'KZ_BloodBath.mp3')]),
    (450, [('EXTREME!', 'RDK_Domina4.mp3'), ('INSANE!', 'RDK_Domina5.mp3')]),
    (550, [('Aniquilación', 'KZ_Annihilation.mp3'), ('Genocidio', 'KZ_Genocide.mp3')]),
]
MULTI = [
    (8, [('Double Kill', 'double'), ('Doble Kill', 'KZ_DobleKill.mp3')]),
    (11, [('Triple Kill', 'triple'), ('Triple Kill', 'KZ_TripleKill.mp3')]),
    (14, [('Quad Kill', 'KZ_QuadKill.mp3')]),
    (18, [('Penta Kill', 'KZ_Pentakill.mp3')]),
    (23, [('Ultra Kill', 'ultra'), ('Monster Kill', 'KZ_MonsterKill.mp3')]),
    (35, [('Rampage', 'rampage'), ('Rampage', 'KZ_Rampage.mp3')]),
    (50, [('BRUTAL COMBO!', 'RDK_DotaA2.mp3')]),
    (70, [('EXTREME COMBO!', 'RDK_DotaA3.mp3')]),
    (95, [('ULTRA COMBO!', 'RDK_DotaA4.mp3')]),
    (125, [('¡Ha dominado a todos!', 'RDK_DotaA5.mp3')]),
]
RISAS = ['KZ_HAHA.mp3', 'KZ_RisaPelotuda.mp3', 'KZ_Uhaha.mp3', 'KZ_Putazo.mp3', 'KZ_GarchandoAll.mp3']
INSULTOS = ['KZ_Imbecil.mp3', 'KZ_Sabandija.mp3', 'KZ_LCL.mp3', 'KZ_LP.mp3', 'KZ_Sape.mp3', 'KZ_Vela.mp3', 'KZ_Yea.mp3',
            'KZ_AymiDios.mp3', 'KZ_Besame.mp3', 'KZ_LaputaQuetePario.mp3']
OTROS = ['KZ_FreshMeat.mp3', 'KZ_RageQuit.mp3', 'KZ_HeartBeat.mp3', 'KZ_LetsGetItOn.mp3', 'RDK_RompeCombo1.mp3',
         'RDK_RompeCombo2.mp3']
tabla = ['        // v30h: 13 escalas de racha y 10 de multibaja, cada una con su grupo (KillZone 5.7c, Dev Us 0.76a, Dota).']
for t, (umb, ops) in enumerate(RACHA, 1):
    tabla.append(f'        set Racha_TierUmbral[{t}] = {umb}')
    tabla.append(f'        set Racha_Opc[{t}] = {len(ops)}')
    for o, (nom, son) in enumerate(ops):
        ruta, d = f(son)
        tabla.append(f'        call Racha_Fijar({t * 2 + o}, "{nom}", "{ruta}", {d:.2f})')
for t, (umb, ops) in enumerate(MULTI, 1):
    tabla.append(f'        set Racha_MultiUmbral[{t}] = {umb}')
    tabla.append(f'        set Racha_Opc[{20 + t}] = {len(ops)}')
    for o, (nom, son) in enumerate(ops):
        ruta, d = f(son)
        tabla.append(f'        call Racha_Fijar({40 + t * 2 + o}, "{nom}", "{ruta}", {d:.2f})')
for i, s in enumerate(RISAS):
    ruta, d = f(s)
    tabla.append(f'        set Mue_Risa[{i}] = "{ruta}"')
    tabla.append(f'        set Mue_RisaD[{i}] = {d:.2f}')
for i, s in enumerate(INSULTOS):
    ruta, d = f(s)
    tabla.append(f'        set Mue_Ins[{i}] = "{ruta}"')
    tabla.append(f'        set Mue_InsD[{i}] = {d:.2f}')
tabla = '\n'.join(tabla) + '\n'
viejo = src[src.index(U('        set Racha_Nombre[1] = "Killing Spree"\n')):src.index(U('        set Racha_TierUmbral[8] = 300\n'))
            + len('        set Racha_TierUmbral[8] = 300\n')]
assert viejo.count('set Racha_Nombre[') == 12 and viejo.count('Racha_TierUmbral[') == 8
src = src.replace(viejo, U(tabla))
registro = ['        set i = 2', '        loop', '            exitwhen i > 61',
            '            if Racha_Son[i] != null and Racha_Son[i] != "" then',
            '                call Racha_Registrar(Racha_Son[i])', '            endif', '            set i = i + 1',
            '        endloop', '        set i = 0', '        loop', '            exitwhen i > 9',
            '            if i <= 4 then', '                call Racha_Registrar(Mue_Risa[i])', '            endif',
            '            call Racha_Registrar(Mue_Ins[i])', '            set i = i + 1', '        endloop']
for s in OTROS:
    registro.append(f'        call Racha_Registrar("{f(s)[0]}")')
registro.append('        call Chat_Init()')
cambia('''        set i = 1
        loop
            exitwhen i > 14
            if i <= 8 or i >= 11 then
                call Racha_Registrar(Racha_Son[i])
            endif
            set i = i + 1
        endloop
''', '\n'.join(registro) + '\n')
# 5 textos del chat por jugador, con las tarjetas de racha.
cambia('''        set Racha_UIOk[p] = true
        set Racha_VerVisto[p] = -1
''', '''        set Racha_UIOk[p] = true
        set Racha_VerVisto[p] = -1
        // v30h: las 5 filas del chat (sin texttag hasta que se vean).
        set i = 0
        loop
            exitwhen i > 4
            set Chat_UI[p * 5 + i] = s__UIText_createEx(Player(p) , 0. , 0. , 1.)
            call Racha_TTQuitar(Chat_UI[p * 5 + i])
            set Chat_Fila[p * 5 + i] = -1
            set Chat_VShow[p * 5 + i] = false
            set i = i + 1
        endloop
        set Chat_Visto[p] = -1
        set Chat_Ok[p] = true
''')

# Paso común (0,05 s): cola de muerte, chat y latido.
cambia('''    set Racha_Pasos = Racha_Pasos + 1
    if ModuloInteger(Racha_Pasos, 10) == 0 then
        call Racha_Pintar()
    endif
endfunction''', '''    set Racha_Pasos = Racha_Pasos + 1
    if ModuloInteger(Racha_Pasos, 10) == 0 then
        call Racha_Pintar()
    endif
    // v30h: sonidos de muerte, chat y latido por debajo del 25 % de vida (sólo lo oye el dueño).
    call Mue_Paso()
    call Chat_Paso()
    set i = 0
    loop
        exitwhen i > 11
        if Game_On[i] and UnitAlive(Game_Hero[i]) and GetWidgetLife(Game_Hero[i]) < 0.25 * GetUnitState(Game_Hero[i], UNIT_STATE_MAX_LIFE) then
            set Lat_T[i] = Lat_T[i] - 0.05
            if Lat_T[i] <= 0. then
                set Lat_T[i] = ''' + f"{DUR['KZ_HeartBeat.mp3']:.2f}" + '''
                if GetLocalPlayer() == Player(i) then
                    call Racha_Sonar("war3mapImported\\\\KZ_HeartBeat.mp3")
                endif
            endif
        else
            set Lat_T[i] = 0.
        endif
        set i = i + 1
    endloop
endfunction''')
# Mue_Paso y Chat_Paso van antes de Racha_Paso: se mueven ahí (Racha_Paso está antes que Racha_Romper).
i_paso = src.index('function Racha_Paso takes nothing returns nothing')
bloque_ini = src.index(U('// v30h: un sonido de la cola de muerte'))
bloque_fin = src.index(U('// v30h: Fresh Meat con la primera élite'))
mue = src[bloque_ini:bloque_fin]
src = src[:bloque_ini] + src[bloque_fin:]
i_paso = src.index('function Racha_Paso takes nothing returns nothing')
src = src[:i_paso] + mue + src[i_paso:]
ch_ini = src.index(U('// Desde Racha_Paso: caducan los mensajes.'))
ch_fin = src.index('function Chat_Init takes nothing returns nothing')
chp = src[ch_ini:ch_fin]
src = src[:ch_ini] + src[ch_fin:]
i_paso = src.index('function Racha_Paso takes nothing returns nothing')
src = src[:i_paso] + chp + src[i_paso:]
# Racha_Sonar está antes que Racha_Paso (Mue_Paso la usa): comprobarlo.
assert src.index('function Racha_Sonar takes') < src.index('function Mue_Paso takes')

# Sin vidas: también rompe la racha y suenan risa e insulto.
cambia('''                    set s__RapidPair_down[this]=false
                    call Vidas_Retirar(GetPlayerId(GetOwningPlayer(s__RapidPair_actor[this])))''',
       '''                    set s__RapidPair_down[this]=false
                    // v30h: también al caer sin vidas (racha, combo, risa e insulto).
                    call Racha_Romper(GetPlayerId(GetOwningPlayer(s__RapidPair_actor[this])))
                    call Vidas_Retirar(GetPlayerId(GetOwningPlayer(s__RapidPair_actor[this])))''')
# RageQuit al empezar la cuenta de revivir, sólo para él.
cambia('''    call SetTextTagText(Rev_Tx[p], "Revive en 30", 0.024)''', '''    // v30h: RageQuit sólo para quien espera revivir.
    call Mue_Poner("war3mapImported\\\\KZ_RageQuit.mp3", ''' + f"{DUR['KZ_RageQuit.mp3']:.2f}" + ''', p)
    call SetTextTagText(Rev_Tx[p], "Revive en 30", 0.024)''')
# Fresh Meat.
cambia('''    if RazaE_K(id) >= 0 and u != Jefe_Elite then
        set Mvp_Elites[k] = Mvp_Elites[k] + 1''', '''    if RazaE_K(id) >= 0 and u != Jefe_Elite then
        set Mvp_Elites[k] = Mvp_Elites[k] + 1
        // v30h: Fresh Meat con la primera élite de la wave.
        call Racha_Fresca(k)''')
# Let's get it on y número de wave (Fresh Meat).
cambia('''    set Ronda_Descanso = false
    set Ronda_Activa = true
    call Ref_Cortar()''', '''    set Ronda_Descanso = false
    set Ronda_Activa = true
    // v30h: empieza la wave.
    set Racha_OlaId = Racha_OlaId + 1
    call Racha_Sonar("war3mapImported\\\\KZ_LetsGetItOn.mp3")
    call Ref_Cortar()''')
cambia('''function Ola_Seguir takes nothing returns nothing
    set Jefe_Pend = Jefe_Pend - 2''', '''function Ola_Seguir takes nothing returns nothing
    // v30h: empieza la wave siguiente.
    set Racha_OlaId = Racha_OlaId + 1
    call Racha_Sonar("war3mapImported\\\\KZ_LetsGetItOn.mp3")
    set Jefe_Pend = Jefe_Pend - 2''')

# ---------------------------------------------------------------- luz en los dos jefes (Leon, 03/12)
cambia('integer Luz_JefeN = -2\n', '''integer Luz_JefeN = -2
// v30h: segunda luz, en el jefe B mientras viven los dos (la primera va en el A).
effect Luz_JefeFxB = null
unit Luz_JefeUB = null
integer Luz_JefeNB = -2
''')
cambia('''function Luz_JefeQuitar takes nothing returns nothing
    if Luz_JefeFx != null then
        call DestroyEffect(Luz_JefeFx)
        set Luz_JefeFx = null
    endif
    set Luz_JefeN = -2
endfunction''', '''function Luz_JefeQuitar takes nothing returns nothing
    if Luz_JefeFx != null then
        call DestroyEffect(Luz_JefeFx)
        set Luz_JefeFx = null
    endif
    set Luz_JefeN = -2
    if Luz_JefeFxB != null then
        call DestroyEffect(Luz_JefeFxB)
        set Luz_JefeFxB = null
    endif
    set Luz_JefeNB = -2
endfunction''')
cambia('''    if Luz_JefeU != null and Luz_JefeFx != null and j != null then
        call SetUnitX(Luz_JefeU, GetUnitX(j))
        call SetUnitY(Luz_JefeU, GetUnitY(j))
    endif
    set j = null''', '''    if Luz_JefeU != null and Luz_JefeFx != null and j != null then
        call SetUnitX(Luz_JefeU, GetUnitX(j))
        call SetUnitY(Luz_JefeU, GetUnitY(j))
    endif
    // v30h: la segunda luz sigue al B.
    if Luz_JefeUB != null and Luz_JefeFxB != null and DevJefeB_Vivo() then
        call SetUnitX(Luz_JefeUB, GetUnitX(DevJefeB))
        call SetUnitY(Luz_JefeUB, GetUnitY(DevJefeB))
    endif
    set j = null''')
cambia('''            set Luz_JefeFx = AddSpecialEffectTarget("war3mapImported\\\\BatLuz" + I2S(n) + ".mdx", Luz_JefeU, "origin")
        endif
    endif
    set j = null
endfunction''', '''            set Luz_JefeFx = AddSpecialEffectTarget("war3mapImported\\\\BatLuz" + I2S(n) + ".mdx", Luz_JefeU, "origin")
        endif
    endif
    // v30h: con los dos jefes vivos, el B lleva también la luz (la misma intensidad).
    if j == DevJefe and DevJefeB_Vivo() then
        if Luz_JefeUB == null then
            set s__UnitDex_Enabled = false
            set Luz_JefeUB = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'dumi', GetUnitX(DevJefeB), GetUnitY(DevJefeB), 0.)
            set s__UnitDex_Enabled = true
            call PauseUnit(Luz_JefeUB, true)
            call SetUnitFlyHeight(Luz_JefeUB, 0., 0.)
        endif
        call SetUnitX(Luz_JefeUB, GetUnitX(DevJefeB))
        call SetUnitY(Luz_JefeUB, GetUnitY(DevJefeB))
        if n != Luz_JefeNB then
            if Luz_JefeFxB != null then
                call DestroyEffect(Luz_JefeFxB)
                set Luz_JefeFxB = null
            endif
            set Luz_JefeNB = n
            if n >= 0 then
                set Luz_JefeFxB = AddSpecialEffectTarget("war3mapImported\\\\BatLuz" + I2S(n) + ".mdx", Luz_JefeUB, "origin")
            endif
        endif
    elseif Luz_JefeFxB != null then
        call DestroyEffect(Luz_JefeFxB)
        set Luz_JefeFxB = null
        set Luz_JefeNB = -2
    endif
    set j = null
endfunction''')

# ---------------------------------------------------------------- avisos del mapa al panel
AVISOS = ['Calib_Comando', 's__RapidPair_fall', 'Bat_Recargar', 'Lig_Comando', 'Rev_Tic', 'Pj_Aviso', 'Ronda_Lanzar',
          'Tramo_Entrar', 'Tramo_Esperar', 'Mut_Purgar', 'Ivan_Comando']
lineas = src.split('\n')
hechos = 0
for nombre in AVISOS:
    ini = next(i for i, l in enumerate(lineas) if re.match(r'\s*function ' + re.escape(nombre) + r' takes', l))
    fin = next(i for i in range(ini, len(lineas)) if re.match(r'\s*endfunction', lineas[i]))
    local = 0
    for i in range(ini, fin):
        l = lineas[i]
        if 'GetLocalPlayer()' in l and re.match(r'\s*if ', l):
            local = 1
            continue
        if local:
            if re.match(r'\s*if ', l):
                local += 1
            elif re.match(r'\s*endif', l):
                local -= 1
            continue
        m = re.match(r'(\s*)call DisplayTimedTextToPlayer\((.+?), 0\.?, 0\.?, ([0-9.]+), (.*)\)$', l)
        if m:
            lineas[i] = f'{m.group(1)}call Chat_Aviso({m.group(2)}, {m.group(3)}, {m.group(4)})'
            hechos += 1
            continue
        m = re.match(r'(\s*)call DisplayTimedTextToForce\(GetPlayersAll\(\), ([0-9.]+), (.*)\)$', l)
        if m:
            lineas[i] = f'{m.group(1)}call Chat_AvisoTodos({m.group(2)}, {m.group(3)})'
            hechos += 1
src = '\n'.join(lineas)
assert hechos == 14, hechos
out = src.replace('\n', '\r\n') if crlf else src
Path(sys.argv[2]).write_bytes(out.encode('latin-1'))
print('v30h listo')
