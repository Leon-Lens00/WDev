#!/usr/bin/env python3
"""v27s (30/11/2026), sobre v27r. Sin BonusMod ni mejoras: vida fija por tipo en el w3u y jefes por jugadores con la
mejora 'Rdjv' (objetos_v27s.py). Plan: Proyect/docs/planes/devmission-v27s-sin-bonusmod-actualizaciones.md.

Leon: "retiraremos el bonus mod, junto con el ya no habra bonificaciones, ya no habra nada de mejoras"; "ya no habra
mejoras de enemigos, retiraremos todas las mutaciones"; "que se queden las elites con un x10 ahora de vida respecto al
comun"; "el pull ... ahora que sea que aplique a todas las habilidades"; "los pulls al terminar la wave si, seran 5";
"el tiempo de sobrecarga base sera de 7 segundos"; "la elite que sale como jefe en la wave 1 conviertelo a boss";
"los elites ya no dejaran esa runa que sube en 1 la vida"; "las armas como habilidades suben normalmente de tier entre
mapas, con la diferencia que ya no sube de danio, las habilidades se mejoran en area u otros, en caso no tengan unas
habilidades hay que agregarles".
- Enemigos: sin mutaciones (Cua_Activa siempre 0), sin súper élite, Mut_Aparece vacía (ni BonusMod ni vida por mapa,
  tanda o jugadores), élites sin las 'ALh*' de vida. Jefes: DevJefe_Mejora investiga 'Rdjv' (+35 % por nivel) en los
  dueños 8-13 con jugadores - 1 niveles.
- Jefe de la wave 1: el tipo 'zj' r 0 (nuevo en el w3u), con salto, barra y precarga como los demás.
- Héroe: sin las cartas automáticas al cambiar de mapa (Rush_HerSubir), sin premio del jefe, sin Refuerzo de mejoras
  del golem y sin runas de vida de las élites (sólo sueltan las de curación).
- Pulls: 5 de armas y 5 de técnicas (MVP +1). Armas: daño 1-7 % o refrigeración 1-7 %, a todas. Técnicas: daño 1-7 %
  o área 2-14 %, a todas (también a las que lleguen después).
- Daño fijo: cada tier de arma con el daño de la T1 de su categoría; técnicas con la curva de la T1 (sin +30 % por
  nivel Rush ni +15 % del Disparo encantado). Siguen subiendo los demás parámetros del tier.
- Técnicas que con el tier sólo subían el daño: Embestida espiritual, Marca ancestral, Grieta ancestral y Twilight's
  Eve, +10 % de área por tier; Espíritus guardianes, 3 a 6 espíritus (uno más cada 2 tiers).
- Sobrecarga: 7 s de fuego continuo (antes 13).
- Pantalla final: sólo "Tus mejoras" (armas, arma nueva y técnicas); sin las páginas de mutaciones.
Uso: v27s.py ENTRADA_V27R.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')
def funcion(nombre):
    m = re.search(r'^( *)function ' + re.escape(nombre) + r' takes[^\n]*\n', src, re.M)
    assert m, nombre
    fin = src.index('\n' + m.group(1) + 'endfunction\n', m.end()) + len(m.group(1)) + len('endfunction\n') + 1
    return src[m.start():fin]


def cambia_en(nombre, viejo, nuevo):
    global src
    f = funcion(nombre)
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(f) == 1 and f.count(viejo) == 1, (nombre, f.count(viejo), viejo[:120])
    src = src.replace(f, f.replace(viejo, nuevo))


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:200])
    src = src.replace(viejo, nuevo)


def antes_funcion(nombre, texto):
    global src
    f = funcion(nombre)
    assert src.count(f) == 1
    src = src.replace(f, U(texto) + f)




def reemplaza_funcion(nombre, texto):
    global src
    f = funcion(nombre)
    assert src.count(f) == 1
    src = src.replace(f, U(texto))


assert 'v27s' not in src
# --- Mutaciones: ninguna activa (Cua_Activa sólo la escriben Mut_Subir y Mut_Purgar). ---
cambia_en('Mut_Subir', '''    set Cua_Activa[x] = Mut_Val(Mut_Nivel[x])
    set Cua_ActN = Cua_ActN + 1
''', '''    // v27s: sin mutaciones (Leon): el nivel sube, pero no se activa nada.
    set Cua_Activa[x] = 0
''')
cambia_en('Mut_Purgar', '''    set Cua_Activa[x] = Mut_Val(Mut_Nivel[x])
''', '''    // v27s: sin mutaciones.
    set Cua_Activa[x] = 0
''')
reemplaza_funcion('Mut_Aparece', '''// v27s: sin mutaciones ni BonusMod en los enemigos (Leon): la vida es la del w3u, la misma en todos los mapas, y la de
// los jefes sube por jugadores con la mejora 'Rdjv' (DevJefe_Mejora). Antes: mutaciones, vida por tanda, por mapa
// (Vida_TierF), -30 % de los jefes Rush y Jefe_JugF, todo con BM_VidaMax/BM_Add.
function Mut_Aparece takes nothing returns nothing
endfunction
''')
# Súper élite: no sale.
cambia_en('Sup_Tick', '''    local integer n
    if not Ronda_Activa or Ronda_Descanso then
''', '''    local integer n
    // v27s: sin mejoras de élite (Leon).
    if true or not Ronda_Activa or Ronda_Descanso then
''')
# Élites: sin la vida de las 'ALh*' ni la súper élite (la vida sale del w3u).
f = funcion('DevFuego_Aparece')
a = f.index(U('        // v18e: 35 % de la vida del jefe'))
b = f.index('            call TimerStart(Sup_Reloj, 0.5, false, function Sup_Tick)\n        endif\n', a)
b += len('            call TimerStart(Sup_Reloj, 0.5, false, function Sup_Tick)\n        endif\n')
src = src.replace(f, f[:a] + U('        // v27s: la vida de la élite es la del w3u (10 × la de su común; Leon), sin las \'ALh*\' ni la súper élite.\n') + f[b:])

# --- Jefe de la wave 1: tipo jefe propio 'zj' r 0. ---
cambia_en('DevJefe_Id', '''        if k <= 0 then
            return 'ze00' + Raza * 256
        endif
''', '''        // v27s: el de la wave 1 (k 0) es un jefe 'zj' r 0, ya no su élite (Leon).
        if k < 0 then
            set k = 0
        endif
''')
cambia_en('RazaJ_K', '''d - (d / 256) * 256 >= 1 and''', '''d - (d / 256) * 256 >= 0 and''')
cambia('''        if k - (k / 10) * 10 >= 1 then
            call WaveAIEnableTeleport('zj00' ''', '''        // v27s: también el jefe k 0.
        if k - (k / 10) * 10 >= 0 then
            call WaveAIEnableTeleport('zj00' ''')
cambia('''    set k=2
    loop
        exitwhen k > 10
        call WaveAIEnableTeleport(DevJefe_Tipo(k)''', '''    // v27s: desde el jefe k 0 (DevJefe_Tipo(1)).
    set k=1
    loop
        exitwhen k > 10
        call WaveAIEnableTeleport(DevJefe_Tipo(k)''')
cambia_en('Precarga_Todo', '''            if i >= 2 then
                call RemoveUnit(CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), DevJefe_Tipo(i)''', '''            if i >= 1 then
                call RemoveUnit(CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), DevJefe_Tipo(i)''')
# Vida por jugadores: la mejora, una vez y sin bajar (rhpo +35 % de la base por nivel).
reemplaza_funcion('DevJefe_Mejora', '''    // v27s: +35 % de vida de los jefes por jugador de más con la mejora 'Rdjv' (rhpo 0,35 por nivel, 7 niveles) en los
    // dueños enemigos 8-13; sólo sube (Leon). Jefe_JugVida queda para los textos.
    function DevJefe_Mejora takes integer jug returns nothing
        local integer i = 8
        set Jefe_JugVida = IMaxBJ(Jefe_JugVida, jug)
        loop
            exitwhen i > 13
            if GetPlayerTechCount(Player(i), 'Rdjv', true) < IMinBJ(7, Jefe_JugVida - 1) then
                call SetPlayerTechResearched(Player(i), 'Rdjv', IMinBJ(7, Jefe_JugVida - 1))
            endif
            set i = i + 1
        endloop
    endfunction
''')

# --- Héroe: sin mejoras. ---
cambia_en('Etapa_Subir', '''                call Rush_TecSubir(p)
                call Rush_HerSubir(p)
''', '''                call Rush_TecSubir(p)
                // v27s: sin cartas del héroe al cambiar de mapa (Leon).
''')
cambia_en('Etapa_Subir', '''    if Rush_Modo then
        call Rush_Mutaciones()
''', '''    // v27s: sin mutaciones.
    if Rush_Modo then
''')
cambia_en('Premio_Dar', '''    if Rush_Modo then
        return
    endif
''', '''    // v27s: tampoco fuera de Rush (Leon).
    if true then
        return
    endif
''')
cambia_en('Ref_Empezar', '''    if not Rush_Modo or not Ronda_Activa or Ronda_Descanso then
''', '''    // v27s: sin Refuerzo de mejoras del golem (Leon).
    if true or not Rush_Modo or not Ronda_Activa or Ronda_Descanso then
''')
cambia_en('Cur_Muere', '''        call Cur_Soltar(GetUnitX(u) + 120. * Cos((a + 90. * k) * bj_DEGTORAD), GetUnitY(u) + 120. * Sin((a + 90. * k) * bj_DEGTORAD), ModuloInteger(k, 2))
''', '''        // v27s: sólo las de curación; sin la runa de +1 de vida máxima (Leon).
        if ModuloInteger(k, 2) == 0 then
            call Cur_Soltar(GetUnitX(u) + 120. * Cos((a + 90. * k) * bj_DEGTORAD), GetUnitY(u) + 120. * Sin((a + 90. * k) * bj_DEGTORAD), 0)
        endif
''')

# --- Pulls: 5 + 5, a todas las armas / técnicas. ---
cambia_en('Rush_Manos', '''    set ArmC_Quedan[p] = 3 + m
''', '''    // v27s: 5 de armas y 5 de técnicas (antes 3 y 3; Leon).
    set ArmC_Quedan[p] = 5 + m
''')
cambia_en('Rush_Manos', '''    set Her_Extra[p] = 1 + m
''', '''    set Her_Extra[p] = 3 + m
''')
cambia_en('Rush_ArmCartas', '''            if c != 5 and GetRandomInt(1, 100) <= 50 then
''', '''            // v27s: valen para todas las armas: también refrigeración con el cuchillo en la carta.
            if GetRandomInt(1, 100) <= 50 then
''')
reemplaza_funcion('Rush_Efecto', '''// v27s: cada carta vale para todas las armas o todas las técnicas y se acumula (Leon): daño de armas 1-7 %,
// refrigeración 1-7 %, daño de técnicas 1-7 % y área de técnicas 2-14 % (q 0-6, el tier de la carta). En técnicas, las
// 160 casillas del jugador (40-199), así cuentan también las que lleguen después.
function Rush_Efecto takes integer p, integer x, integer e, integer q returns nothing
    local real f = 0.01 * I2R(q + 1)
    local integer i
    if x == 153 or x == 154 then
        set i = p * 200 + 40
        loop
            exitwhen i >= p * 200 + 200
            if x == 153 then
                set Rush_TDano[i] = Rush_TDano[i] + f
            else
                set Rush_TArea[i] = Rush_TArea[i] + 2. * f
            endif
            set i = i + 1
        endloop
    elseif x == 151 or Rush_Modo then
        set i = p * 7
        loop
            exitwhen i > p * 7 + 6
            if x == 151 then
                set Arm_Calibre[i] = Arm_Calibre[i] + f
                set Rush_ADano[i] = Rush_ADano[i] + f
            else
                set Sob_Mej[i] = Sob_Mej[i] + f
                set Rush_ACart[i] = Rush_ACart[i] + f
            endif
            set i = i + 1
        endloop
    elseif e >= 0 and e <= 6 then
        set f = 0.02 * I2R(q + 1)
        set i = p * 7 + e
        set Arm_BMag[i] = Arm_BMag[i] + f
        set Arm_BRes[i] = Arm_BRes[i] + f
        set Arm_NMag[i] = Arm_NMag[i] + 1
        set Rush_ACart[i] = Rush_ACart[i] + f
        if Arm_Tier[i] > 0 then
            set Arm_Clip[i] = Arm_MagJ(p, e * 7 + Arm_Tier[i] - 1)
            set Arm_Rva[i] = Arm_ResJ(p, e * 7 + Arm_Tier[i] - 1)
        endif
    endif
endfunction
''')
reemplaza_funcion('Rush_CarDes', '''// v27s: textos de las cartas, para todas las armas o técnicas.
function Rush_CarDes takes integer p, integer x, integer e, integer q returns string
    local integer v = q + 1
    if x == 151 then
        return "|cffff7070Armas · acumulable|r|n+" + I2S(v) + " % de daño de|ntodas tus armas."
    elseif x == 152 then
        if Rush_Modo then
            return "|cffff7070Armas · acumulable|r|n+" + I2S(v) + " % de tiempo hasta|nla sobrecarga de|ntodas tus armas."
        endif
        return "|cffff7070Arma · acumulable|r|n+" + I2S(2 * v) + " % de cargador y|nreserva (+1 bala)."
    elseif x == 153 then
        return "|cffb4dcffTécnicas · acumulable|r|n+" + I2S(v) + " % de daño de|ntodas tus técnicas."
    endif
    return "|cffb4dcffTécnicas · acumulable|r|n+" + I2S(2 * v) + " % de área de|ntodas tus técnicas."
endfunction
''')

# --- Sobrecarga 7 s. ---
cambia('''Arm_IntJ(p, w) * ( 1. / ( 13. * ( 1. + Sob_Mej[p * 7 + c] ) ) + 1. / 12. )''',
       '''Arm_IntJ(p, w) * ( 1. / ( 7. * ( 1. + Sob_Mej[p * 7 + c] ) ) + 1. / 12. )''')

# --- Daño fijo por tier. ---
cambia_en('Arm_Datos', '''    set Arm_Dano[34] = 1476.
endfunction
''', '''    set Arm_Dano[34] = 1476.
    // v27s: todas las tiers con el daño de la T1 de su categoría; el tier sube cadencia, cargador y lo demás (Leon).
    set i = 0
    loop
        exitwhen i > 48
        set Arm_Dano[i] = Arm_Dano[i - ModuloInteger(i, 7)]
        set i = i + 1
    endloop
endfunction
''')
cambia_en('Tec_Init', '''    set Tec_Curva[7] = 1.25
''', '''    set Tec_Curva[7] = 1.25
    // v27s: las técnicas no suben de daño con el tier (Leon): toda la curva en la T1.
    set Tec_Curva[2] = .25
    set Tec_Curva[3] = .25
    set Tec_Curva[4] = .25
    set Tec_Curva[5] = .25
    set Tec_Curva[6] = .25
    set Tec_Curva[7] = .25
''')
reemplaza_funcion('Rush_Fac', '''// v27s: sólo las cartas de daño (sin el +30 % por nivel Rush; Leon).
function Rush_Fac takes integer p, integer x returns real
    return 1. + Rush_TDano[p * 200 + x]
endfunction
''')
cambia_en('Enc_Onda', '''        set d=d * ( 1. + 0.15 * I2R(t - 1) ) + 300. * Tec_Curva[t]
''', '''        // v27s: sin el +15 % por tier (sigue el radio y el aturdimiento).
        set d=d + 300. * Tec_Curva[t]
''')
cambia_en('Tec_FacAb', '''            set Cop_AFac = 1. + Rush_TArea[p * 200 + x]
''', '''            set Cop_AFac = 1. + Rush_TArea[p * 200 + x]
            // v27s: las que con el tier sólo subían el daño, +10 % de área por tier (Leon: "en caso no tengan ... hay
            // que agregarles"): Embestida espiritual, Marca ancestral, Grieta ancestral y Twilight's Eve.
            if x == 65 or x == 71 or x == 72 or x == 105 then
                set Cop_AFac = Cop_AFac * (1. + 0.1 * I2R(IMinBJ(7, IMaxBJ(1, Tec_Niv[p * 200 + x])) - 1))
            endif
''')
cambia_en('Cop_Guardianes', '''    local real a = GetUnitFacing(h) * bj_DEGTORAD
''', '''    local real a = GetUnitFacing(h) * bj_DEGTORAD
    // v27s: 3 espíritus en T1 y uno más cada 2 tiers (6 en T7), repartidos en círculo.
    local integer n = 3 + (IMinBJ(7, IMaxBJ(1, Tec_Niv[p * 200 + 76])) - 1) / 2
''')
cambia_en('Cop_Guardianes', '''        exitwhen k > 2
''', '''        exitwhen k >= n
''')
cambia_en('Cop_Guardianes', '''a + k * 2.0944)''', '''a + k * 6.2832 / I2R(n))''')

# --- Pantalla final: sólo la del jugador. ---
cambia_en('Info_Ir', '''    set Info_Paso[p] = 0
''', '''    // v27s: sin las páginas de mutaciones (jefe, élites y comunes): directo a "Tus mejoras".
    set Info_Paso[p] = 3
''')
cambia_en('Rush_Manos', '''    set Info_Paso[p] = 0
''', '''    set Info_Paso[p] = 3
''')
cambia_en('Info_Titulo', '''    return "Tus mejoras (4/4)"
''', '''    return "Tus mejoras"
''')

var = ''
mm = re.search(r'call Reg\("inicio v27r-([a-z0-9-]+)"\)', src)
if mm:
    var = mm.group(1)
    cambia('call Reg("inicio v27r-%s")' % var, 'call Reg("inicio v27s-%s")' % var)
for x, y in (('call PreloadGenEnd("lat\\\\v27r-1.txt")', 'call PreloadGenEnd("lat\\\\v27s-1.txt")'),
             ('"lat\\\\v27r-lan-j"', '"lat\\\\v27s-lan-j"'),
             ('"lat\\\\v27r-registro-j"', '"lat\\\\v27s-registro-j"')):
    assert src.count(x) <= 1, x
    src = src.replace(x, y)
if var:
    # Registro: vida al salir cada jefe y nivel de 'Rdjv' de su dueño.
    cambia_en('DevJefe_Aparece', '''    set u=GetWaveEventUnit()
''', '''    set u=GetWaveEventUnit()
    call Reg("jefe sale tipo=" + I2S(GetUnitTypeId(u)) + " vida=" + I2S(R2I(GetUnitState(u, UNIT_STATE_MAX_LIFE))) + " rdjv=" + I2S(GetPlayerTechCount(GetOwningPlayer(u), 'Rdjv', true)) + " jug=" + I2S(Jefe_JugVida))
''')
assert 'v27r-' not in re.sub(r'//[^\n]*', '', src), 'quedan nombres v27r'
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v27s: sin BonusMod ni mejoras', var and '(registro %s)' % var)
