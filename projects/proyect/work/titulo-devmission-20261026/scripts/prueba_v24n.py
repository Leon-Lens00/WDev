#!/usr/bin/env python3
"""Sólo prueba, v24n-prueba (25/11/2026): registro en CustomMapData/lat/v24n-1.txt.

Leon: el indicador de la bolsa de oro no se ve. El código coincide con el de la tienda y no se encontró la causa
leyéndolo; se registra, una vez por segundo y jugador, la rama de Bolsa_Poner (sin icono / sin bolsa / bolsa en
pantalla o tienda abierta / indicador puesto), bolsas vivas, oleada activa, HUD visible, px/py y si el icono está
oculto, con su posición. También: bolsas soltadas y quitadas, cada oleada lanzada (número, paso, escenario), paso de
escenario, READY (inicio, voz, fin), cargadores de élite y Vampirismo.
El archivo se reescribe cada 2 s si hay notas nuevas (tope 1500 líneas). No va en el mapa normal.
Uso: prueba_v24n.py v24n/war3map.j SALIDA.j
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


def tras(ancla, linea):
    cambia(ancla, ancla + linea)


cambia('''integer Etapa_Hechas = 0
''', '''integer Etapa_Hechas = 0
// v24n-prueba: registro.
string array Reg_L
integer Reg_N = 0
boolean Reg_Sucio = false
timer Reg_Reloj = null
real array Reg_BolsaT
''')

FUNCS = r'''// v24n-prueba: registro (lat\v24n-1.txt).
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
    call PreloadGenEnd("lat\\v24n-1.txt")
endfunction

function Reg_Init takes nothing returns nothing
    set Reg_Reloj = CreateTimer()
    call TimerStart(Reg_Reloj, 100000., false, null)
    call TimerStart(CreateTimer(), 2., true, function Reg_Volcar)
    call Reg("inicio v24n-prueba")
endfunction

// Una vez por segundo y jugador: rama 0 sin icono, 1 sin bolsa, 2 en pantalla o tienda, 3 indicador puesto.
function Reg_Bolsa takes integer p, integer rama, real px, real py, real m returns nothing
    local unit u = Bolsa_Icono[p]
    local string s
    if Reg_Reloj == null or TimerGetElapsed(Reg_Reloj) < Reg_BolsaT[p] then
        set u = null
        return
    endif
    set Reg_BolsaT[p] = TimerGetElapsed(Reg_Reloj) + 1.
    set s = "bolsaHud p=" + I2S(p) + " rama=" + I2S(rama) + " N=" + I2S(Bolsa_N) + " activa=" + Reg_B(Ronda_Activa) + " visible=" + Reg_B(HealthBars__Visible) + " tienda=" + Reg_B(Shop_Open[p]) + " heroe=" + I2S(GetUnitTypeId(Game_Hero[p]))
    set s = s + " dist=" + I2S(R2I(SquareRoot(RMinBJ(m, 1000000000.)))) + " px=" + I2S(R2I(px)) + " py=" + I2S(R2I(py))
    if u != null then
        set s = s + " icono=" + I2S(GetUnitTypeId(u)) + " oculto=" + Reg_B(IsUnitHidden(u)) + " en=" + I2S(R2I(GetUnitX(u))) + "," + I2S(R2I(GetUnitY(u))) + " z=" + I2S(R2I(GetUnitFlyHeight(u))) + " esferaOculta=" + Reg_B(IsUnitHidden(Bolsa_Esfera[p]))
    endif
    call Reg(s)
    set u = null
endfunction

function Bolsa_Poner takes integer p, integer cam returns nothing
'''
cambia('function Bolsa_Poner takes integer p, integer cam returns nothing\n', FUNCS)
cambia('''    if u == null then
        set h = null
        return
    endif
    if Bolsa_N > 0 and Ronda_Activa''', '''    if u == null then
        call Reg_Bolsa(p, 0, 0., 0., m)
        set h = null
        return
    endif
    if Bolsa_N > 0 and Ronda_Activa''')
tras('''    if m >= 1000000000000. then
''', '''        call Reg_Bolsa(p, 1, 0., 0., m)
''')
cambia('''    if Shop_Open[p] or ( px >= 0. and px <= 1920. and py >= 0. and py <= 864. ) then
        if not IsUnitHidden(u) then
            call ShowUnit(u, false)
            call ShowUnit(Bolsa_Esfera[p], false)''', '''    if Shop_Open[p] or ( px >= 0. and px <= 1920. and py >= 0. and py <= 864. ) then
        call Reg_Bolsa(p, 2, px, py, m)
        if not IsUnitHidden(u) then
            call ShowUnit(u, false)
            call ShowUnit(Bolsa_Esfera[p], false)''')
tras('''        call HealthBars__Place(Bolsa_Esfera[p] , cam , 961. + dx * t , 432.323669 + dy * t , 398.)
''', '''        call Reg_Bolsa(p, 3, 961. + dx * t, 432.323669 + dy * t, m)
''')
tras('''    set Punt_Soltadas = Punt_Soltadas + 1
''', '''    call Reg("bolsa suelta tipo=" + I2S(tipo) + " en=" + I2S(R2I(x)) + "," + I2S(R2I(y)) + " N=" + I2S(Bolsa_N + 1))
''')
cambia('''function Bolsa_Quitar takes integer i returns nothing
''', '''function Bolsa_Quitar takes integer i returns nothing
    call Reg("bolsa quitada i=" + I2S(i) + " quedaba=" + I2S(R2I(Bolsa_T[i])) + " N=" + I2S(Bolsa_N - 1))
''')
cambia('''    if Ronda_TemaActual == null then
        call Ronda_TemaEmpezar()
    endif
    call Sup_Ronda()''', '''    call Reg("oleada numero=" + I2S(Ronda_Numero) + " paso=" + I2S(Ronda_Paso) + " esc=" + I2S(Esc_Elegido) + " hechas=" + I2S(Etapa_Hechas) + " final=" + Reg_B(Esc_Final) + " raza=" + I2S(Raza))
    if Ronda_TemaActual == null then
        call Ronda_TemaEmpezar()
    endif
    call Sup_Ronda()''')
tras('''        if Ronda_Numero >= Ronda_TOTAL and not Esc_Final then
            set Etapa_Hechas = Etapa_Hechas + 1
''', '''            call Reg("escenario terminado hechas=" + I2S(Etapa_Hechas))
''')
tras('''    set Ronda_Numero = 4
    call DevWave_Marcadores()
''', '''    call Reg("escenario montado esc=" + I2S(e) + " raza=" + I2S(Raza) + " final=" + Reg_B(Esc_Final))
''')
tras('''    set Ready_Sono = false
''', '''    call Reg("ready inicio")
''')
tras('''        call StartSound(Ready_Snd)
''', '''        call Reg("ready voz")
''')
tras('''        call PauseTimer(Ready_Reloj)
''', '''        call Reg("ready fin primera=" + Reg_B(Ready_Primera))
''')
tras('''            set Mag_Extra[p] = Mag_Extra[p] + 1
''', '''            call Reg("caja elite p=" + I2S(p) + " extra=" + I2S(Mag_Extra[p]))
''')
tras('''    set Esc_Elegido = 0
    set Esc_Final = false
''', '''    call Reg("sin votacion de escenario")
''')
cambia('''    call ExecuteFunc("Pj_Init")
''', '''    call ExecuteFunc("Pj_Init")
    call ExecuteFunc("Reg_Init")
''')

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v24n-prueba: registro lat\\v24n-1.txt')
