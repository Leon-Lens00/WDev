#!/usr/bin/env python3
"""v34s (09/12/2026), sobre v34r (y v34r-8). Leon: «la R de todos lo vamos de nerfear para que esté a nivel de la QWE,
obviamente cargado recupera con era la R clásica, todos que tengan un tiempo ahora de 8 ... Ya sería con otras
habilidades para que el CD no choque y el 45 siga en pie / Ahora los poderes normales también consumirán mana ... al
salir los jefes ya no daran mana ni tampoco al matarlos, los elite no soltaran curación también, ahora será por
probabilidad como megaman x ... podría costar 5 de mana las normales, y 50 la cargada, y reserva total del 100 de
mana ... ala QWER Que se note algo nuevo, obviamente en la cargada también llegarían esos adicionales». Por partes:
sistema y Tauren.
- Versiones cargadas aparte: 36 habilidades 'TC' + personaje (a-i) + tecla (0-3), en el mismo hueco y tecla, con las
  órdenes de los antiguos botones de poderes (rainoffire, earthquake, volcano, starfall). Con la carga llena, recarga
  cargada lista (45 s, por script) y 50 de maná, el botón de la técnica pasa a su versión cargada (Tec_Botones).
- Técnicas normales: recarga 8 s y 5 de maná (w3a). La R normal de los demás personajes, ×0,4 de daño; las Q W E
  cargadas, ×2,5 con todas las formas; la R cargada, la R clásica entera con sus formas y los clones.
- Maná: sin maná al salir los jefes ni por bajas. Gotas al azar al matar (Man_Baja): vida pequeña (10 %) o grande
  (30 %), maná pequeño (10) o grande (30); comunes 10 %, élites 36 %, jefes nada. Las élites ya no curaban (v33o).
- Tauren: niveles que añaden mecánica (Cop_Lv por pieza, Tec_PLv al lanzar: nivel y +10 si es cargada) en lugar de
  las formas genéricas; Disparo encantado vuelve dentro de la Q (el espíritu desde el nivel 3).
  Q: 1 carga y golpe; 2 arrastra y lanza por el aire; 3 fisura; 4 dos cargas a los lados (60 %).
     Cargada «Estampida de espíritus»: Tauren gigante (220 a 700), golpe final 400 a 900 que aturde 2 s y cruz de
     4 fisuras.
  W: 1 tótem que cae y pisa; 2 tres fisuras; 3 ralentiza y pisa más rápido; 4 vuelve a ti golpeando.
     Cargado «Tótem ancestral»: más grande, 6 s atrayendo a 650 y pisando cada segundo; al final estalla (600 a 500)
     y hace estallar tus fisuras.
  E: 1 un salto; 2 tres botes; 3 fisura por bote; 4 cuatro ondas al final.
     Cargado «Salto del cielo»: salto altísimo que cae como un meteoro (450 a 1600) con anillo de rocas, 4 botes que
     persiguen al enemigo más cercano con rocas en cada uno.
  R: 1 estallan tus fisuras y golpe central; 2 dos espíritus; 3 cuatro; 4 suben y vuelven a caer. Sin terremoto.
     Cargada: el Terremoto ancestral clásico entero.
Uso: v34s.py ENTRADA_V34R.j SALIDA.j [--prueba8]
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v34r:' in src and 'v34s:' not in src
prueba8 = sys.argv[3:] == ['--prueba8']
assert sys.argv[3:] in ([], ['--prueba8'])
assert ('v34h-8 (prueba)' in src) == prueba8
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
src0 = src
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1, crudo=False):
    global src
    if not crudo:
        viejo = U(viejo)
    nuevo = U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


def funcion(nombre):
    m = re.search(r'\nfunction ' + nombre + r' takes [^\n]*\n.*?\nendfunction\n', src, re.S)
    assert m and src.count('\nfunction ' + nombre + ' takes') == 1, nombre
    return m.group(0)[1:]


def sustituye(nombre, nuevo):
    cambia(funcion(nombre), nuevo, crudo=True)


def ed(nombre, pares):
    """Cambia trozos (texto normal) dentro de la función nombre; cada viejo, una vez."""
    global src
    f = funcion(nombre)
    f2 = f
    for viejo, nuevo in pares:
        assert f2.count(U(viejo)) == 1, (nombre, viejo[:80])
        f2 = rp(f2, U(viejo), U(nuevo))
    assert src.count(f) == 1
    src = src.replace(f, f2)


def rp(a, viejo, nuevo):
    assert a.count(U(viejo)) == 1, viejo[:80]
    return a.replace(U(viejo), U(nuevo))


def pon(f, f2):
    global src
    assert src.count(f) == 1
    src = src.replace(f, f2)


def antes_de(nombre, nuevo):
    viejo = funcion(nombre)
    cambia(viejo, nuevo + '\n' + viejo.encode('latin-1').decode('utf-8'), crudo=True)


# Normal y cargada por personaje (orden de Pod_Pj) y tecla.
NORM = ['ATb1', 'ATb2', 'ATb3', 'ATb4', 'ACb1', 'ACb5', 'ACb3', 'ACb4', 'AIq1', 'AIq2', 'AIq5', 'AIq4',
        'AFq1', 'AFq2', 'AFq3', 'AFq4', 'AVq1', 'AVq2', 'AVq3', 'AVq4', 'ASq1', 'ASq2', 'ASq3', 'ASq4',
        'ALq1', 'ALq2', 'ALq3', 'ALq4', 'AYq1', 'AYq2', 'AYq3', 'AYq4', 'AKq1', 'AKq2', 'AKq3', 'AKq4']
CARG = ['TC' + 'abcdefghi'[i // 4] + str(i % 4) for i in range(36)]
for a in NORM:
    assert f"call RegisterSpellEffectEvent('{a}', function Tec_Lanzar)" in src, a
for a in CARG:
    assert f"'{a}'" not in src, a

# --- Globales ---
cambia('boolean Pod_FOn = false\n', '''boolean Pod_FOn = false
// v34s: técnica normal (Tec_CA), cargada (Tec_CB) y su índice x (Tec_CX) por personaje × 4 + tecla; recarga de la
// cargada (Tec_CdC, por jugador × 4 + tecla), botón cargado a la vista (Tec_CVis), repasar botones (Tec_CSuc).
integer array Tec_CA
integer array Tec_CB
integer array Tec_CX
real array Tec_CdC
boolean array Tec_CVis
boolean array Tec_CSuc
// v34s: nivel de la técnica que se lanza (+10 si es cargada), copiado a cada pieza (Cop_Lv); 0 fuera de las técnicas.
integer Tec_PLv = 0
integer array Cop_Lv
// v34s: gota de vida o maná por soltar (Man_Baja -> Gota_Soltar).
real Gota_X = 0.
real Gota_Y = 0.
integer Gota_T = 0
''')

# --- Piezas: nivel de la técnica ---
ed('Cop_Nuevo', [('    set Cop_AMul[i] = Cop_AFac\n    return i\n',
                  '    set Cop_AMul[i] = Cop_AFac\n    set Cop_Lv[i] = Tec_PLv\n    return i\n')])
cambia('    set Cop_AMul[i] = Cop_AMul[j]\n', '    set Cop_AMul[i] = Cop_AMul[j]\n    set Cop_Lv[i] = Cop_Lv[j]\n')

# --- Maná: sin jefes ni bajas; gotas ---
cambia('''    // v29y: +30 de maná a todos al salir cada jefe.
    call Man_Todos(30., 3)
''', '''    // v29y: +30 de maná a todos al salir cada jefe. v34s: ya no (Leon).
''')
sustituye('Man_Baja', '''// v34s: sin maná por bajas (Leon: los jefes no dan maná). Al matar, a veces una gota como en Mega Man X: vida
// pequeña (2) o grande (3), maná pequeño (4) o grande (5). Comunes 10 %, élites 36 %, jefes nada.
function Man_Baja takes integer k, unit u returns nothing
    local integer id = GetUnitTypeId(u)
    local integer r = GetRandomInt(1, 100)
    local integer t = 0
    if (DevJefe != null and u == DevJefe) or (DevJefeB != null and u == DevJefeB) or RazaJ_K(id) >= 0 or u == Jefe_Elite then
        return
    endif
    if RazaE_K(id) >= 0 then
        if r <= 12 then
            set t = 2
        elseif r <= 24 then
            set t = 4
        elseif r <= 30 then
            set t = 3
        elseif r <= 36 then
            set t = 5
        endif
    elseif r <= 4 then
        set t = 2
    elseif r <= 8 then
        set t = 4
    elseif r == 9 then
        set t = 3
    elseif r == 10 then
        set t = 5
    endif
    if t > 0 then
        set Gota_X = GetUnitX(u)
        set Gota_Y = GetUnitY(u)
        set Gota_T = t
        call ExecuteFunc("Gota_Soltar")
    endif
endfunction
''')
antes_de('Cur_Coger', '''// v34s: gota t (2-5) cogida por p; false si no la aprovecha (vida o maná llenos).
function Gota_Coger takes integer t, integer p returns boolean
    local unit u
    local real m
    if t <= 3 then
        set u = Game_Hero[p]
        // v30i: Sin aliento: no puede coger curaciones.
        if Mal_Q[p * 20 + 10] > 0 then
            set u = null
            return false
        endif
        set m = GetUnitState(u, UNIT_STATE_MAX_LIFE)
        if GetWidgetLife(u) >= m - 0.5 then
            set u = null
            return false
        endif
        if t == 2 then
            call SetWidgetLife(u, RMinBJ(m, GetWidgetLife(u) + 0.1 * m))
        else
            call SetWidgetLife(u, RMinBJ(m, GetWidgetLife(u) + 0.3 * m))
        endif
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\\\Spells\\\\Items\\\\AIhe\\\\AIheTarget.mdl", u, "origin"))
    else
        set u = Game_Ctrl[p]
        if GetUnitTypeId(u) == 0 then
            set u = null
            return false
        endif
        set m = GetUnitState(u, UNIT_STATE_MAX_MANA)
        if GetUnitState(u, UNIT_STATE_MANA) >= m - 0.5 then
            set u = null
            return false
        endif
        if t == 4 then
            call SetUnitState(u, UNIT_STATE_MANA, GetUnitState(u, UNIT_STATE_MANA) + 10.)
        else
            call SetUnitState(u, UNIT_STATE_MANA, GetUnitState(u, UNIT_STATE_MANA) + 30.)
        endif
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\\\Spells\\\\Items\\\\AIma\\\\AImaTarget.mdl", Game_Hero[p], "origin"))
    endif
    call Son_Ui(p, Son_CajaSnd, 127)
    set u = null
    return true
endfunction
''')
cambia('''    local boolean falta = false
    if Cur_Tipo[i] == 0 then
        // v30i: Sin aliento: no puede coger curaciones.''', '''    local boolean falta = false
    // v34s: gotas de vida y maná.
    if Cur_Tipo[i] >= 2 then
        set h = null
        set c = null
        return Gota_Coger(Cur_Tipo[i], p)
    endif
    if Cur_Tipo[i] == 0 then
        // v30i: Sin aliento: no puede coger curaciones.''')
cambia('''    if tipo == 0 then
        set Cur_U[Cur_N] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'nbv0', x, y, GetRandomReal(0., 360.))''',
       '''    // v34s: las gotas (2-5) son el mismo pote: verde la vida, azul el maná; grandes 3 y 5.
    if tipo == 0 or tipo >= 2 then
        set Cur_U[Cur_N] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'nbv0', x, y, GetRandomReal(0., 360.))''')
cambia('''    set Cur_Tipo[Cur_N] = tipo
    // v24l: 10 s (antes 30).''', '''    set Cur_Tipo[Cur_N] = tipo
    if tipo >= 4 then
        call SetUnitVertexColor(Cur_U[Cur_N], 90, 150, 255, 255)
    endif
    if tipo == 3 or tipo == 5 then
        call SetUnitScale(Cur_U[Cur_N], 1.9, 1.9, 1.9)
    elseif tipo >= 2 then
        call SetUnitScale(Cur_U[Cur_N], 1., 1., 1.)
    endif
    // v24l: 10 s (antes 30).''')
antes_de('Cur_Anotar', '''// v34s: desde Man_Baja (definida antes que Cur_Soltar).
function Gota_Soltar takes nothing returns nothing
    call Cur_Soltar(Gota_X, Gota_Y, Gota_T)
endfunction
''')

# --- Disparo encantado dentro de la Q del Tauren ---
cambia('''    // v33o: sin pasivas de los personajes al impactar.
    if Tec_Sin then''', '''    // v33o: sin pasivas de los personajes al impactar. v34s: salvo el Disparo encantado del Tauren con su Q.
    if Tec_Sin and not (t == 'h005' and Tec_Niv[p * 200 + 65] > 0) then''')
cambia('        if ahora >= Prc_Roca[p] and Cop_N < 190 then\n',
       '        // v34s: el espíritu, desde el nivel 3 de la Q.\n'
       '        if ahora >= Prc_Roca[p] and Cop_N < 190 and Tec_Niv[p * 200 + 65] >= 3 then\n')

# --- Tauren: piezas por nivel ---
antes_de('Cop_T1__0', '''// v34s: enemigo más cercano a (x, y) en r (null si no hay).
function Tau_Cerca takes integer p, real x, real y, real r returns unit
    local unit src = Cop_Fuente(p)
    local player o = Player(p)
    local unit u
    local real dx
    local real dy
    local real d
    local real mejor = r * r + 1.
    set Tau_U = null
    if Cop_Enum == null then
        set Cop_Enum = CreateGroup()
    endif
    call GroupEnumUnitsInRange(Cop_Enum, x, y, r, null)
    loop
        set u = FirstOfGroup(Cop_Enum)
        exitwhen u == null
        call GroupRemoveUnit(Cop_Enum, u)
        if s__GroundCollision_isTarget(u, src, o) then
            set dx = GetUnitX(u) - x
            set dy = GetUnitY(u) - y
            set d = dx * dx + dy * dy
            if d > 3600. and d < mejor then
                set mejor = d
                set Tau_U = u
            endif
        endif
    endloop
    set src = null
    set o = null
    return Tau_U
endfunction

// v34s: n rocas que caen en anillo de radio r alrededor de la pieza i (d de daño cada una, como las del terremoto).
function Tau_Rocas takes integer i, integer n, real r, real d returns nothing
    local integer k = 0
    local integer j
    local real a = GetRandomReal(0., 2. * bj_PI)
    local real x
    local real y
    loop
        exitwhen k >= n or Cop_N >= 185
        set x = Cop_X[i] + r * Cos(a)
        set y = Cop_Y[i] + r * Sin(a)
        if Cop_Dentro(x, y) then
            set j = Cop_Nuevo(Cop_P[i], 25)
            if j >= 0 then
                call Cop_Proyectil(j, "Abilities\\\\Weapons\\\\AncientProtectorMissile\\\\AncientProtectorMissile.mdl", x, y, a, 900.)
                call Esc_Pon(Cop_U[j], 1.8, 1.8, 1.8)
                call SetUnitFlyHeight(Cop_U[j], 0., 900. / 0.45)
                set Cop_NT[j] = 15
                set Cop_D[j] = d
            endif
        endif
        set a = a + 2. * bj_PI / I2R(n)
        set k = k + 1
    endloop
endfunction
''')
cambia('integer Tec_PLv = 0\n', 'integer Tec_PLv = 0\nunit Tau_U = null\n')

sustituye('Cop_T1__0', '''// 1 Embestida (v19c): amago 7 pasos, carga 33 por paso atacando (300 a 140, una vez), golpe al paso 12 (500 a 260).
// v34s: por nivel (Cop_Lv): 2 arrastra y lanza por el aire, 3 fisura. Cargada (Estampida de espíritus): 700 a 220,
// golpe final 900 a 400 que aturde 2 s y cruz de 4 fisuras (150 por segundo).
function Cop_T1__0 takes integer i returns nothing
    local real s
    local real a
    local integer k
    local integer lv = ModuloInteger(Cop_Lv[i], 10)
    local boolean cg = Cop_Lv[i] >= 10
    if lv == 0 then
        set lv = 4
    endif
    if Cop_Fase[i] == 0 then
        if Cop_K[i] >= 7 then
            set Cop_Fase[i] = 1
            set Cop_K[i] = 0
            call SetUnitTimeScale(Cop_U[i], 1.5)
            call SetUnitAnimation(Cop_U[i], "attack")
        endif
    elseif Cop_Fase[i] == 1 then
        set s = RMinBJ(33., Cop_Rest[i])
        if s <= 0. or not Cop_Avanzar(i, s, true) then
            set Cop_Fase[i] = 2
            set Cop_K[i] = 0
            call SetUnitTimeScale(Cop_U[i], 1.5)
            call SetUnitAnimation(Cop_U[i], "attack slam")
            if cg then
                call Cop_Fisura(Cop_P[i], Cop_SX[i], Cop_SY[i], Cop_X[i], Cop_Y[i], 150.)
            elseif lv >= 3 then
                call Cop_Fisura(Cop_P[i], Cop_SX[i], Cop_SY[i], Cop_X[i], Cop_Y[i], 80.)
            endif
        else
            set Cop_Rest[i] = Cop_Rest[i] - s
            if ModuloInteger(Cop_K[i], 27) == 0 then
                call SetUnitAnimation(Cop_U[i], "attack")
            endif
            call Cop_Opc()
            if lv >= 2 then
                set Cop_oAire = 300.
            endif
            if cg then
                call Cop_Sumar(i, Cop_Area(Cop_P[i], Cop_G[i], Cop_A[i], Cop_X[i], Cop_Y[i], 220., 700.))
            else
                call Cop_Sumar(i, Cop_Area(Cop_P[i], Cop_G[i], Cop_A[i], Cop_X[i], Cop_Y[i], 140., 300.))
            endif
            call Cop_Opc()
            if lv >= 2 then
                set Arr_X = Cop_X[i]
                set Arr_Y = Cop_Y[i]
                set Arr_A = Cop_A[i]
                call ForGroup(Cop_G[i], function Cop_Arrastrar)
            endif
            if ModuloInteger(Cop_K[i], 3) == 0 then
                call DestroyEffect(AddSpecialEffect("Objects\\\\Spawnmodels\\\\Undead\\\\ImpaleTargetDust\\\\ImpaleTargetDust.mdl", Cop_X[i], Cop_Y[i]))
            endif
        endif
    elseif Cop_K[i] == 12 then
        set Cop_TX[i] = Cop_X[i] + 120. * Cos(Cop_A[i])
        set Cop_TY[i] = Cop_Y[i] + 120. * Sin(Cop_A[i])
        call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Orc\\\\WarStomp\\\\WarStompCaster.mdl", Cop_TX[i], Cop_TY[i]))
        call Cop_Opc()
        set Cop_oEmp = 150.
        set Cop_oAire = 300.
        if cg then
            set Cop_oAtu = 2.
            call Cop_Sumar(i, Cop_Area(Cop_P[i], null, Cop_A[i], Cop_TX[i], Cop_TY[i], 400., 900.))
            call Cop_Opc()
            call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Human\\\\Thunderclap\\\\ThunderClapCaster.mdl", Cop_TX[i], Cop_TY[i]))
            call Cop_Anillo(Cop_TX[i], Cop_TY[i], 380., 12)
            call Cop_Temblor(Cop_TX[i], Cop_TY[i], 1400., 6., 0.5)
            set k = 0
            loop
                exitwhen k >= 4
                set a = Cop_A[i] + I2R(k) * bj_PI / 2.
                call Cop_Fisura(Cop_P[i], Cop_TX[i] + 80. * Cos(a), Cop_TY[i] + 80. * Sin(a), Cop_TX[i] + 550. * Cos(a), Cop_TY[i] + 550. * Sin(a), 150.)
                set k = k + 1
            endloop
        else
            // v23f: aturde 1 s.
            set Cop_oAtu = 1.
            call Cop_Sumar(i, Cop_Area(Cop_P[i], null, Cop_A[i], Cop_TX[i], Cop_TY[i], 260., 500.))
            call Cop_Opc()
        endif
    elseif Cop_K[i] >= 30 then
        call SetUnitTimeScale(Cop_U[i], 1.)
        set Cop_Fase[i] = 99
        set Cop_K[i] = 0
    endif
endfunction
''')

sustituye('Cop_T2__0', '''// 2 Tótem arrojado: vuelo 0,5 s, cae (250 a 200, aturde 1 s) y pisa 4 s (120 a 300, aturde 0,5 s).
// v34s: por nivel (Cop_Lv): 2 tres fisuras de 450, 3 ralentiza a 300 y pisa cada 35 pasos (antes 50), 4 vuelve al
// héroe golpeando (200 a 120). Cargado (Tótem ancestral): 6 s atrayendo a 650 y pisando cada segundo (120 a 350);
// al final estalla (500 a 600, aturde 1,5 s, por el aire) y hace estallar las fisuras del jugador.
function Cop_T2__0 takes integer i returns nothing
    local unit h = Game_Hero[Cop_P[i]]
    local real dx
    local real dy
    local real d
    local real a
    local integer k
    local integer lv = ModuloInteger(Cop_Lv[i], 10)
    local boolean cg = Cop_Lv[i] >= 10
    if lv == 0 then
        set lv = 4
    endif
    if Cop_Fase[i] == 0 then
        if Cop_Vuelo(i) then
            call SetUnitFlyHeight(Cop_U[i], 0., 0.)
            call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Human\\\\Thunderclap\\\\ThunderClapCaster.mdl", Cop_X[i], Cop_Y[i]))
            call Cop_Opc()
            set Cop_oAtu = 1.
            call Cop_Sumar(i, Cop_Area(Cop_P[i], null, 0., Cop_X[i], Cop_Y[i], 200., 250.))
            call Cop_Opc()
            if lv >= 2 then
                set a = GetRandomReal(0., 2. * bj_PI)
                set k = 0
                loop
                    exitwhen k >= 3
                    call Cop_Fisura(Cop_P[i], Cop_X[i] + 80. * Cos(a), Cop_Y[i] + 80. * Sin(a), Cop_X[i] + 450. * Cos(a), Cop_Y[i] + 450. * Sin(a), 50.)
                    set a = a + 2. * bj_PI / 3.
                    set k = k + 1
                endloop
            endif
            set Cop_Fase[i] = 1
            set Cop_K[i] = 0
        endif
    elseif Cop_Fase[i] == 1 then
        if lv >= 3 and ModuloInteger(Cop_K[i], 17) == 0 then
            call Cop_Opc()
            set Cop_oFre = 1.2
            call Cop_Area(Cop_P[i], null, 0., Cop_X[i], Cop_Y[i], 300., 0.)
            call Cop_Opc()
        endif
        if cg then
            if Cop_K[i] > 0 and ModuloInteger(Cop_K[i], 33) == 0 then
                call Cop_Atraer(Cop_P[i], Cop_X[i], Cop_Y[i], 650. * Cop_AMul[i], 140., 90.)
                call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Orc\\\\WarStomp\\\\WarStompCaster.mdl", Cop_X[i], Cop_Y[i]))
                call Cop_Anillo(Cop_X[i], Cop_Y[i], 330., 10)
                call Cop_Opc()
                set Cop_oAtu = 0.5
                call Cop_Sumar(i, Cop_Area(Cop_P[i], null, 0., Cop_X[i], Cop_Y[i], 350., 120.))
                call Cop_Opc()
            endif
            if Cop_K[i] >= 200 then
                call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Orc\\\\WarStomp\\\\WarStompCaster.mdl", Cop_X[i], Cop_Y[i]))
                call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Human\\\\Thunderclap\\\\ThunderClapCaster.mdl", Cop_X[i], Cop_Y[i]))
                call Cop_Anillo(Cop_X[i], Cop_Y[i], 570., 16)
                call Cop_Temblor(Cop_X[i], Cop_Y[i], 1600., 7., 0.6)
                call Cop_Opc()
                set Cop_oAtu = 1.5
                set Cop_oEmp = 120.
                set Cop_oAire = 300.
                call Cop_Sumar(i, Cop_Area(Cop_P[i], null, 0., Cop_X[i], Cop_Y[i], 600., 500.))
                call Cop_Opc()
                call Cop_Erupcion(Cop_P[i])
                set Cop_Fase[i] = 99
                set Cop_K[i] = 0
            endif
        else
            if lv >= 3 then
                set k = 35
            else
                set k = 50
            endif
            if Cop_K[i] > 0 and ModuloInteger(Cop_K[i], k) == 0 then
                call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Orc\\\\WarStomp\\\\WarStompCaster.mdl", Cop_X[i], Cop_Y[i]))
                call Cop_Opc()
                set Cop_oAtu = 0.5
                call Cop_Sumar(i, Cop_Area(Cop_P[i], null, 0., Cop_X[i], Cop_Y[i], 300., 120.))
                call Cop_Opc()
            endif
            if Cop_K[i] >= 133 then
                set Cop_K[i] = 0
                if lv >= 4 then
                    set Cop_Fase[i] = 2
                    call SetUnitFlyHeight(Cop_U[i], 80., 0.)
                else
                    set Cop_Fase[i] = 99
                endif
            endif
        endif
    else
        set dx = GetUnitX(h) - Cop_X[i]
        set dy = GetUnitY(h) - Cop_Y[i]
        set d = SquareRoot(dx * dx + dy * dy)
        if d < 60. or Cop_K[i] >= 90 or not UnitAlive(h) then
            call Cop_Quitar(i)
        else
            set Cop_A[i] = Atan2(dy, dx)
            call Cop_Avanzar(i, RMinBJ(40., d), false)
            call Cop_Opc()
            call Cop_Sumar(i, Cop_Area(Cop_P[i], Cop_G[i], Cop_A[i], Cop_X[i], Cop_Y[i], 120., 200.))
        endif
    endif
    set h = null
endfunction
''')

sustituye('Cop_T20__0', '''// 20 Copia del Tauren de la E: salta y pisa al caer (D en radio V, aturde 0,5 s + 0,05 por nivel).
// v34s: por nivel (Cop_Lv): 2 tres botes (×0,6 de distancia, ×0,8 de daño), 3 fisura por bote, 4 cuatro ondas en
// cruz al final (240 a 150). Cargado (Salto del cielo): cae como un meteoro (1600 a 450, aturde 1,5 s, anillo de 6
// rocas), luego 4 botes hacia el enemigo más cercano (a 800), cada uno con 4 rocas.
function Cop_T20__0 takes integer i returns nothing
    local integer k
    local integer j
    local integer lv = ModuloInteger(Cop_Lv[i], 10)
    local boolean cg = Cop_Lv[i] >= 10
    local integer nb = 0
    local unit u
    if lv == 0 then
        set lv = 4
    endif
    if cg then
        set nb = 4
    elseif lv >= 2 then
        set nb = 3
    endif
    if Cop_Vuelo(i) then
        if Cop_Gen[i] > 0 and lv >= 3 then
            if cg then
                call Cop_Fisura(Cop_P[i], Cop_SX[i], Cop_SY[i], Cop_X[i], Cop_Y[i], 120.)
            else
                call Cop_Fisura(Cop_P[i], Cop_SX[i], Cop_SY[i], Cop_X[i], Cop_Y[i], 60.)
            endif
        endif
        call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Orc\\\\WarStomp\\\\WarStompCaster.mdl", Cop_X[i], Cop_Y[i]))
        call Cop_Opc()
        if cg and Cop_Gen[i] == 0 then
            call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Human\\\\Thunderclap\\\\ThunderClapCaster.mdl", Cop_X[i], Cop_Y[i]))
            call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Demon\\\\RainOfFire\\\\RainOfFireTarget.mdl", Cop_X[i], Cop_Y[i]))
            call Cop_Anillo(Cop_X[i], Cop_Y[i], 420., 16)
            call Cop_Temblor(Cop_X[i], Cop_Y[i], 1600., 8., 0.6)
            set Cop_oAtu = 1.5
            set Cop_oAire = 300.
            call Cop_Sumar(i, Cop_Area(Cop_P[i], null, 0., Cop_X[i], Cop_Y[i], 450., 1600.))
            call Cop_Opc()
            call Tau_Rocas(i, 6, 300., 300.)
        else
            call Cop_Anillo(Cop_X[i], Cop_Y[i], Cop_V[i] - 40., 10)
            set Cop_oAtu = 0.5 + 0.05 * I2R(lv)
            call Cop_Sumar(i, Cop_Area(Cop_P[i], null, 0., Cop_X[i], Cop_Y[i], Cop_V[i], Cop_D[i]))
            call Cop_Opc()
            if cg then
                call Tau_Rocas(i, 4, 220., 300.)
            endif
        endif
        set Cop_Rest[i] = RMaxBJ(150., Cop_Rest[i] * 0.6)
        set Cop_SX[i] = Cop_X[i]
        set Cop_SY[i] = Cop_Y[i]
        if cg then
            set Cop_Rest[i] = 400.
            set u = Tau_Cerca(Cop_P[i], Cop_X[i], Cop_Y[i], 800.)
            if u != null then
                set Cop_A[i] = Atan2(GetUnitY(u) - Cop_Y[i], GetUnitX(u) - Cop_X[i])
                set Cop_Rest[i] = SquareRoot((GetUnitX(u) - Cop_X[i]) * (GetUnitX(u) - Cop_X[i]) + (GetUnitY(u) - Cop_Y[i]) * (GetUnitY(u) - Cop_Y[i]))
            endif
            set u = null
        endif
        set Cop_TX[i] = Cop_X[i] + Cop_Rest[i] * Cos(Cop_A[i])
        set Cop_TY[i] = Cop_Y[i] + Cop_Rest[i] * Sin(Cop_A[i])
        if Cop_Gen[i] >= nb or not Cop_Dentro(Cop_TX[i], Cop_TY[i]) then
            call SetUnitFlyHeight(Cop_U[i], 0., 0.)
            if lv >= 4 then
                set k = 0
                loop
                    exitwhen k >= 4
                    set j = Cop_Nuevo(Cop_P[i], 23)
                    if j >= 0 then
                        call Cop_Proyectil(j, "Abilities\\\\Spells\\\\Orc\\\\Shockwave\\\\ShockwaveMissile.mdl", Cop_X[i], Cop_Y[i], Cop_A[i] + I2R(k) * bj_PI / 2., 30.)
                        set Cop_SX[j] = Cop_X[i]
                        set Cop_SY[j] = Cop_Y[i]
                        set Cop_NT[j] = 25
                        set Cop_D[j] = 240.
                        if cg then
                            set Cop_D[j] = 400.
                        endif
                        set Cop_V[j] = 60.
                        set Cop_G[j] = CreateGroup()
                    endif
                    set k = k + 1
                endloop
            endif
            set Cop_Fase[i] = 99
            set Cop_K[i] = 0
        else
            set Cop_Gen[i] = Cop_Gen[i] + 1
            if cg then
                set Cop_NT[i] = 16
                set Cop_H[i] = 300.
            else
                set Cop_D[i] = Cop_D[i] * 0.8
                set Cop_NT[i] = IMaxBJ(8, R2I(Cop_NT[i] * 0.75))
                set Cop_H[i] = Cop_H[i] * 0.6
            endif
            set Cop_K[i] = 0
            call Cop_GolpeAl(i, Cop_NT[i])
        endif
    endif
endfunction
''')

sustituye('Cop_Embestida', '''// v34s: nivel 4, dos cargas más a ±20° (nivel 3, 60 % del daño); cargada, la principal es un Tauren gigante.
function Cop_Embestida takes nothing returns nothing
    local integer p = Cop_Inicio()
    local integer i
    local integer k = 0
    local integer pl = Tec_PLv
    local integer lv = ModuloInteger(Tec_PLv, 10)
    local real f = Cop_Fac
    local real a
    if p < 0 then
        return
    endif
    if lv == 0 then
        set lv = 4
    endif
    loop
        exitwhen k > 2
        if k == 0 or lv >= 4 then
            set a = Cop_LA
            if k == 1 then
                set a = Cop_LA + 0.35
                set Tec_PLv = 3
                set Cop_Fac = f * 0.6
            elseif k == 2 then
                set a = Cop_LA - 0.35
            endif
            set i = Cop_Nuevo(p, 1)
            if i >= 0 then
                call Cop_Unidad(i, 'hCp0', Cop_HX, Cop_HY, a)
                // v29w: origen de la fisura.
                set Cop_SX[i] = Cop_HX
                set Cop_SY[i] = Cop_HY
                call SetUnitAnimation(Cop_U[i], "stand ready")
                // v27e: hasta 1500 (antes 1000).
                set Cop_Rest[i] = RMinBJ(1500., RMaxBJ(350., Cop_LD))
                set Cop_G[i] = CreateGroup()
                if k == 0 and pl >= 10 then
                    call Esc_Pon(Cop_U[i], 2.4, 2.4, 2.4)
                    call SetUnitVertexColor(Cop_U[i], 120, 255, 180, 190)
                    call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Orc\\\\AncestralSpirit\\\\AncestralSpiritCaster.mdl", Cop_HX, Cop_HY))
                endif
            endif
        endif
        set k = k + 1
    endloop
    set Tec_PLv = pl
    set Cop_Fac = f
    call Cop_Arrancar()
endfunction
''')

ed('Cop_Totem', [('''        call Esc_Pon(Cop_U[i], 2.2, 2.2, 2.2)
''', '''        call Esc_Pon(Cop_U[i], 2.2, 2.2, 2.2)
        // v34s: el cargado, más grande.
        if Tec_PLv >= 10 then
            call Esc_Pon(Cop_U[i], 3.6, 3.6, 3.6)
            call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Orc\\\\AncestralSpirit\\\\AncestralSpiritCaster.mdl", Cop_HX, Cop_HY))
        endif
''')])

ed('Cop_TaurenBota', [('''        set Cop_V[i] = 250. + 50. * I2R(t)
        call Cop_GolpeAl(i, Cop_NT[i])''', '''        set Cop_V[i] = 250. + 50. * I2R(t)
        // v34s: el cargado salta altísimo y cae como un meteoro; sus botes hacen 500.
        if Tec_PLv >= 10 then
            set Cop_NT[i] = 40
            set Cop_H[i] = 1400.
            set Cop_D[i] = 500.
            set Cop_V[i] = 300.
            call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Orc\\\\AncestralSpirit\\\\AncestralSpiritCaster.mdl", Cop_HX, Cop_HY))
        endif
        call Cop_GolpeAl(i, Cop_NT[i])''')])

f = funcion('Cop_Bombardeo')
f2 = rp(f, '''    local integer n = 0
    if p < 0 then
        return
    endif''', '''    local integer n = 0
    local integer pl = Tec_PLv
    local boolean cg = Tec_PLv == 0 or Tec_PLv >= 10
    local integer lv = ModuloInteger(Tec_PLv, 10)
    local integer ns = 4
    if p < 0 then
        return
    endif
    // v34s: la normal sin terremoto: 1 fisuras y golpe central, 2 dos espíritus, 3 cuatro, 4 suben y vuelven a caer.
    // La cargada es el Terremoto ancestral entero.
    if not cg then
        if lv <= 1 then
            set ns = 0
        elseif lv == 2 then
            set ns = 2
        endif
    endif''')
f2 = rp(f2, '''    call Cop_Opc()
    set Cop_oAtu = 1.
    call Cop_Area(p, null, 0., Cop_PX, Cop_PY, 300. + 25. * I2R(t), 500.)
    call Cop_Opc()''', '''    call Cop_Opc()
    set Cop_oAtu = 1.
    if cg then
        call Cop_Area(p, null, 0., Cop_PX, Cop_PY, 300. + 25. * I2R(t), 500.)
    else
        call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Human\\\\Thunderclap\\\\ThunderClapCaster.mdl", Cop_PX, Cop_PY))
        call Cop_Anillo(Cop_PX, Cop_PY, 330., 12)
        call Cop_Area(p, null, 0., Cop_PX, Cop_PY, 350., 900.)
    endif
    call Cop_Opc()''')
f2 = rp(f2, '''    loop
        exitwhen k >= 4
        set a = Cop_LA + bj_PI / 4. + I2R(k) * bj_PI / 2.''', '''    loop
        exitwhen k >= 4
        set a = Cop_LA + bj_PI / 4. + I2R(k) * bj_PI / 2.
        if ns == 0 or (ns == 2 and ModuloInteger(k, 2) == 1) then
            set a = 0.
        else''')
f2 = rp(f2, '''            set Cop_Rest[i] = I2R(213 - 10 * k)
        endif
        set k = k + 1
    endloop''', '''            set Cop_Rest[i] = I2R(213 - 10 * k)
            if not cg and lv < 4 then
                set Cop_Rest[i] = 0.
            endif
        endif
        endif
        set k = k + 1
    endloop''')
f2 = rp(f2, '''    set i = Cop_Nuevo(p, 24)
    if i >= 0 then''', '''    set i = -1
    if cg then
        set i = Cop_Nuevo(p, 24)
    endif
    if i >= 0 then''')
assert f2.count('v34s') == 1 and 'set i = -1' in f2 and 'if not cg and lv < 4' in f2 and 'ns == 0 or' in f2 and '350., 900.' in f2
pon(f, f2)

# --- Tec_Aplicar: repasar los botones cargados ---
f = funcion('Tec_Aplicar')
assert f.endswith('        set x = x + 1\n    endloop\nendfunction\n')
cambia(f, (f[:-len('endfunction\n')] + '    // v34s: Tec_Botones vuelve a poner normal o cargada.\n    set Tec_CSuc[p] = true\nendfunction\n')
       .encode('latin-1').decode('utf-8'), crudo=True)

# --- Textos de las mejoras ---
TAU = {0: ['arrastra y lanza por el aire a los que embiste',
           'deja una fisura en su camino y el Disparo encantado suma un espíritu',
           'dos cargas más a los lados'],
       1: ['abre 3 fisuras al caer', 'ralentiza alrededor y pisa más rápido', 'al terminar vuelve a ti golpeando'],
       2: ['bota 3 veces', 'cada bote deja una fisura', 'el último bote abre 4 ondas en cruz'],
       3: ['llegan 2 espíritus', 'llegan 4 espíritus', 'los espíritus suben y vuelven a caer juntos']}
tt = []
for k in range(4):
    tt.append(f'        {"if" if k == 0 else "elseif"} k == {k} then')
    for j in range(3):
        tt.append(f'            {"if" if j == 0 else "elseif"} j == {j} then\n                return "{TAU[k][j]}"')
    tt.append('            endif')
antes_de('Tec_Ganar', '''// v34s: texto de la mejora j (0-2: niveles 2-4) de la técnica x en la tecla k. El Tauren, mecánicas propias.
function Tec_MejTxt takes integer x, integer j, integer k returns string
    if x >= 63 and x <= 69 then
''' + '\n'.join(tt) + '''
        endif
    endif
    return Tec_ModTxt(Tec_Mod[x * 3 + j], k)
endfunction
''')
cambia(' Con la carga llena (T), Q W E R salen cargadas: todas sus mejoras y +50 % de daño; la R cargada trae clones que lanzan tu Q, W y E.',
       ' Con la carga llena (T), Q W E R cambian a su versión cargada: 50 de maná y su propia recarga de 45 s.')
cambia('Tec_ModTxt(Tec_Mod[x * 3 + i / 4], k)', 'Tec_MejTxt(x, i / 4, k)')

# --- Botones normal / cargada ---
antes_de('Pod_Jugadores', '''// v34s: en cada tecla, la versión cargada si la carga está llena, su recarga de 45 s pasó y hay 50 de maná; si no,
// la normal. Sólo toca los botones al cambiar (o con Tec_CSuc tras Tec_Aplicar).
function Tec_Botones takes integer p returns nothing
    local integer c = Pod_Pj(p)
    local integer k = 0
    local integer x
    local integer na
    local integer ca
    local boolean v
    local boolean todo = Tec_CSuc[p]
    local real t
    local unit u = Game_Ctrl[p]
    if c < 0 or GetUnitTypeId(u) == 0 then
        set u = null
        return
    endif
    set Tec_CSuc[p] = false
    set t = TimerGetElapsed(s__RapidPair_clock)
    loop
        exitwhen k > 3
        set na = Tec_CA[c * 4 + k]
        set ca = Tec_CB[c * 4 + k]
        set x = Tec_CX[c * 4 + k]
        set v = x >= 0 and Tec_Niv[p * 200 + x] > 0 and Pod_Est[p] == 2 and t >= Tec_CdC[p * 4 + k] and GetUnitState(u, UNIT_STATE_MANA) >= 50. and UnitAlive(Game_Hero[p])
        if todo or v != Tec_CVis[p * 4 + k] then
            set Tec_CVis[p * 4 + k] = v
            if v and GetUnitAbilityLevel(u, ca) == 0 then
                call UnitAddAbility(u, ca)
            endif
            call SetPlayerAbilityAvailable(Player(p), ca, v)
            if x >= 0 and Tec_Niv[p * 200 + x] > 0 then
                call SetPlayerAbilityAvailable(Player(p), na, not v)
            endif
        endif
        set k = k + 1
    endloop
    set u = null
endfunction
''')
cambia('''        if Pod_Sucio[p] then
            set Pod_Sucio[p] = false
            call Pod_Refrescar(p)
        endif''', '''        if Pod_Sucio[p] then
            set Pod_Sucio[p] = false
            call Pod_Refrescar(p)
        endif
        if Tec_Apr[p] > 0 then
            call Tec_Botones(p)
        endif''')

# --- Tec_Lanzar ---
f = funcion('Tec_Lanzar')
f2 = rp(f, '''    local integer xi = Tec_XDe(a)
''', '''    local integer xi
    local integer ci = -1
''')
f2 = rp(f2, '''    local boolean carga
''', '''    local boolean carga = false
''')
f2 = rp(f2, '''    if p < 0 or p > 7 or c != Game_Ctrl[p] or xi < 0 then''', '''    // v34s: las cargadas son otras habilidades (Tec_CB): lanzan la normal con todo.
    set j = 0
    loop
        exitwhen j >= 36 or ci >= 0
        if Tec_CB[j] == a then
            set ci = j
        endif
        set j = j + 1
    endloop
    set j = 2
    if ci >= 0 then
        set carga = true
        set a = Tec_CA[ci]
    endif
    set xi = Tec_XDe(a)
    if p < 0 or p > 7 or c != Game_Ctrl[p] or xi < 0 then''')
f2 = rp(f2, '''    set carga = Pod_Est[p] == 2 and Pod_Puede(p)
    if carga then
        call Pod_Perder(p)
        set n = 4
        set m = 1.5
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\\\Spells\\\\Items\\\\AIma\\\\AImaTarget.mdl", Game_Hero[p], "origin"))
    endif''', '''    if carga then
        call Pod_Perder(p)
        set Tec_CdC[p * 4 + k] = TimerGetElapsed(s__RapidPair_clock) + 45.
        set n = 4
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\\\Spells\\\\Items\\\\AIma\\\\AImaTarget.mdl", Game_Hero[p], "origin"))
    endif
    // v34s: el Tauren lleva sus mejoras dentro de cada técnica (nivel en Tec_PLv, +10 la cargada).
    if xi >= 63 and xi <= 69 then
        set Tec_PLv = IMaxBJ(1, n)
        if carga then
            set Tec_PLv = Tec_PLv + 10
        endif
        call Tec_Uno(p, a, x, y, b, 1., 1., false, 0., 0.)
        set Tec_PLv = 0
        set b = null
        return
    endif
    // v34s: R normal ×0,4; Q W E cargadas ×2,5; R cargada, la clásica.
    if carga and k != 3 then
        set m = 2.5
    elseif not carga and k == 3 then
        set m = 0.4
    endif''')
assert f2.count('v34s') == 3, f2.count('v34s')
pon(f, f2)

# --- Tec_ModIni: tablas de las cargadas y sus eventos ---
mi = []
for i, (a, b) in enumerate(zip(NORM, CARG)):
    mi.append(f"    set Tec_CA[{i}] = '{a}'\n    set Tec_CB[{i}] = '{b}'\n    set Tec_CX[{i}] = Tec_XDe('{a}')\n"
              f"    call RegisterSpellEffectEvent('{b}', function Tec_Lanzar)")
cambia('''    set Cua_Nom[68] = "Salto sísmico"
    set Tec_Reloj = CreateTimer()''', '''    set Cua_Nom[68] = "Salto sísmico"
    // v34s: versiones cargadas (mismo hueco y tecla; 45 s y 50 de maná).
''' + '\n'.join(mi) + '''
    set Tec_Reloj = CreateTimer()''')

src = src.replace(U('// v34o: botones de los poderes (T carga; el Tauren, G, Q W E R y F). v34r: sólo T y A cargada.'),
                  U('// v34o: botones de los poderes (T carga; el Tauren, G, Q W E R y F). v34r: sólo T y A cargada. '
                    'v34s: Q W E R cargadas aparte.'))
assert 'v34s:' in src
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('cargadas', len(CARG), 'cambio de bytes', len(src) - len(src0))
