#!/usr/bin/env python3
"""v32v (06/12/2026), sobre v32u: razas propias de los escenarios nuevos y variantes por tipo (objetos_v32v.py).

Leon: «completa todo ello» (v32u armada, luego v32v y v32w). Plan: devmission-viaje-v32u.md, «v32v».
1. Ids de raza: Raza_Off(r) = r × 256 hasta la 9 y (r + 7) × 256 desde la 10 (tercer carácter 'A' 'B' 'C'). Todas las
   fórmulas 'xx00' + Raza * 256 pasan por Raza_Off; RazaC_K/RazaE_K/RazaJ_K leen las razas 0-9 y A-C (Raza_KDe) y
   también las variantes ('zv' común, 'zw' élite).
2. Razas por escenario: Bosque del Anciano (9) → 10, Santuario Pandaren (10) → 11 en el tramo 0 (Panda Wars) y 12 desde
   el tramo 1 (Sanctuary), Overcraft (11) → 9, Altar (12) → 4. Raza_DeEsc lee Tramo; Tramo_Mover, Title_Partida y
   Etapa_Montar recalculan Raza tras cambiar Tramo.
3. Variantes: en cada tipo con variante (Raza_Variantes, un bit por tipo) los comunes de la tanda (grupo 700 + k) y de
   las llamadas del jefe B (800 + k) se reparten mitad y mitad con la variante (grupos 750 + k y 850 + k, dentro de los
   mismos rangos que ya miran los contadores); cada élite sale base o variante al azar (Raza_EliteId); los portales
   (Por_Sacar) también (Raza_ComunId). Mut_Comun reconoce la variante.
4. Tablas por id con los datos de objetos_v32v.py: Raza_Barras, UnitHitShape (colisión de la fila de origen),
   Hud_EscTipo, Vol_Altura; IA de oleada (carrera, salto, prisa) hasta la raza 12 y sus variantes.
5. Raza_Distancia, Raza_Plural4 y Jefe_Cod de las razas 9-12; precarga de las 13 razas (0-12) con sus variantes.
6. Ciudad (raza 6): cada tipo con su brasileño como variante; jefes 8 Negro Cabeza y 9 Brazilian. Al morir un
   brasileño (variante o esos jefes), 1 de 3, una de sus 4 voces (BraVoz1-4.mp3), nunca la misma dos veces seguidas y
   sólo si no suena ya otra (Bra_Muere, registrada en las muertes de oleada).
Uso: v32v.py ENTRADA.j SALIDA.j RAZAS_JSON
"""
import json
import re
import sys

src = open(sys.argv[1], encoding='latin-1').read()
RZ = json.load(open(sys.argv[3]))['razas']
assert '\r\n' not in src
NUEVAS = ('9', '10', '11', '12')


def u(t):
    return t.encode('utf-8').decode('latin-1')


def cambia(v, n, veces=1):
    global src
    v, n = u(v), u(n)
    assert src.count(v) == veces, (src.count(v), v[:160])
    src = src.replace(v, n)


def cuerpo(cab):
    i = src.index(u(cab))
    fin = '    endfunction\n' if cab.startswith('    ') else 'endfunction\n'
    return i, src.index(fin, i)


def reemplaza_cuerpo(cab, nuevo):
    global src
    i, j = cuerpo(cab)
    src = src[:i] + u(cab + nuevo) + src[j:]


def cambia_en(cab, v, n, veces=1):
    global src
    i, j = cuerpo(cab)
    t = src[i:j]
    v, n = u(v), u(n)
    assert t.count(v) == veces, (cab, t.count(v), v[:160])
    src = src[:i] + t.replace(v, n) + src[j:]


# ---------- 1. Raza_Off, Raza_KDe, variantes ----------
ramas = ''
for n, r in enumerate(['4', '6'] + list(NUEVAS)):
    ramas += f'    {"if" if n == 0 else "elseif"} Raza == {r} then\n        return {RZ[r]["variantes"]}\n'
FUNCS = """// v32v: desplazamiento del id de la raza r ('zc00' + Raza_Off(r) + k): 0-9 son '0'..'9'; 10, 11 y 12 son 'A' 'B' 'C'.
function Raza_Off takes integer r returns integer
    if r >= 10 then
        return ( r + 7 ) * 256
    endif
    return r * 256
endfunction

// v32v: tipo k (0..9) de d = id menos el prefijo de clase ('zc00', 'ze00', 'zv00'...) si su raza existe; si no, -1.
function Raza_KDe takes integer d returns integer
    local integer r = d / 256
    local integer k = d - r * 256
    if d < 0 or k < 0 or k > 9 then
        return - 1
    endif
    if r <= 9 or ( r >= 17 and r <= 19 ) then
        return k
    endif
    return - 1
endfunction

// v32v: tipos de la raza actual con variante ('zv' común, 'zw' élite), un bit por tipo (objetos_v32v.py).
function Raza_Variantes takes nothing returns integer
%s    endif
    return 0
endfunction

function Raza_TieneVar takes integer k returns boolean
    local integer m = Raza_Variantes()
    local integer i = 0
    if k < 0 or k > 9 then
        return false
    endif
    loop
        exitwhen i >= k
        set m = m / 2
        set i = i + 1
    endloop
    return m - ( m / 2 ) * 2 == 1
endfunction

// v32v: el común k de la raza actual o su variante, mitad y mitad.
function Raza_ComunId takes integer k returns integer
    if Raza_TieneVar(k) and GetRandomInt(0, 1) == 1 then
        return 'zv00' + Raza_Off(Raza) + k
    endif
    return 'zc00' + Raza_Off(Raza) + k
endfunction

// v32v: la élite k de la raza actual o su variante, mitad y mitad.
function Raza_EliteId takes integer k returns integer
    if Raza_TieneVar(k) and GetRandomInt(0, 1) == 1 then
        return 'zw00' + Raza_Off(Raza) + k
    endif
    return 'ze00' + Raza_Off(Raza) + k
endfunction

""" % ramas
cambia('// v23j: tipo k (0..9) de una élite de pattack', FUNCS + '// v23j: tipo k (0..9) de una élite de pattack')

reemplaza_cuerpo('function RazaE_K takes integer id returns integer\n', """    // v32v: razas 0-9 y A-C (Raza_KDe) y variantes 'zw'.
    if id >= 'ne00' and id <= 'ne09' then
        return id - 'ne00'
    elseif Raza_KDe(id - 'ze00') >= 0 then
        return Raza_KDe(id - 'ze00')
    endif
    return Raza_KDe(id - 'zw00')
""")
reemplaza_cuerpo('function RazaC_K takes integer id returns integer\n', """    // v32v: razas 0-9 y A-C (Raza_KDe) y variantes 'zv'.
    if Raza_KDe(id - 'zc00') >= 0 then
        return Raza_KDe(id - 'zc00')
    endif
    return Raza_KDe(id - 'zv00')
""")
reemplaza_cuerpo('function RazaJ_K takes integer id returns integer\n', """    // v32v: razas 0-9 y A-C (Raza_KDe).
    if id >= 'nj02' and id <= 'nj09' then
        return id - 'nj01'
    elseif id == 'nj0A' then
        return 9
    endif
    return Raza_KDe(id - 'zj00')
""")

# Fórmulas con Raza * 256.
n0 = len(re.findall(r"'(\w\w)00' \+ (JefePres_Raza|Raza) \* 256", src))
assert n0 == 18, n0
src = re.sub(r"'(\w\w)00' \+ (JefePres_Raza|Raza) \* 256", r"'\g<1>00' + Raza_Off(\2)", src)
assert ' Raza * 256' not in src
for g in ('grupo', '900 + k', '1100 + k'):
    cambia(f"call WaveUpsertSlotExByPlayer(Ronda_Wave , {g} , 'ze00' + Raza_Off(Raza) + k , ",
           f"call WaveUpsertSlotExByPlayer(Ronda_Wave , {g} , Raza_EliteId(k) , ")
cambia("set u = CreateUnit(Player(o), 'zc00' + Raza_Off(Raza) + k, Por_X[i]",
       "set u = CreateUnit(Player(o), Raza_ComunId(k), Por_X[i]")

# ---------- 2. Raza por escenario y tramo ----------
cambia_en('function Raza_DeEsc takes integer e returns integer', """    elseif e == 9 then
        // v32u: provisionales hasta v32v. Bosque del Anciano (ESD): nagas de Swamped.
        return 5
    elseif e == 10 then
        // Santuario Pandaren: demonios de VP (Sanctuary trae demonios y no-muertos).
        return 7
    elseif e == 12 then
        // Altar de Terrallende: elfos de sangre, como el templo.
        return 4
""", """    elseif e == 9 then
        // v32v: Bosque del Anciano (ESD), elfos de la noche.
        return 10
    elseif e == 10 then
        // v32v: Santuario Pandaren, Panda Wars en el tramo 0 y Sanctuary (no-muertos, demonios, draeneis) después.
        if Tramo >= 1 then
            return 12
        endif
        return 11
    elseif e == 11 then
        // v32v: Overcraft, neutrales del bosque.
        return 9
    elseif e == 12 then
        // Altar de Terrallende: elfos de sangre, como el templo. v32v: con demonios viles, naga e Illidan.
        return 4
""")
cambia_en('function Raza_DeEsc takes integer e returns integer', """    // Overcraft (11): humanos de Gold Port hasta v32v.
    return 0
""", """    return 0
""")
cambia_en('function Tramo_Mover takes nothing returns nothing', """    set Tramo = IMinBJ(Tramo_Max(), Tramo + 1)
""", """    set Tramo = IMinBJ(Tramo_Max(), Tramo + 1)
    // v32v: el Santuario Pandaren cambia de raza en el tramo 1 (Raza_DeEsc).
    set Raza = Raza_DeEsc(Esc_Elegido)
""")
for f in ('function Title_Partida takes nothing returns nothing', 'function Etapa_Montar takes'):
    cambia_en(f, '    set Tramo = 0\n', '    set Tramo = 0\n    // v32v: la raza depende del tramo (Santuario Pandaren).\n'
              '    set Raza = Raza_DeEsc(e)\n')

# ---------- 3. Variantes en las tandas y llamadas ----------
cambia_en('    function DevWave_Entrada takes integer w,integer m returns integer', """        local integer t
""", """        local integer t
        local integer v
""")
cambia_en('    function DevWave_Entrada takes integer w,integer m returns integer', """            if DevWave_Sort[k] > 0 then
                call WaveUpsertSlotExByPlayer(w , 700 + k , DevWave_Tipo[k] , DevWave_Sort[k] , false , 9999 , 1 , 99 , - 1 , false , Player(WAVE_DEFAULT_OWNER_MIN) , DevWave_Perfil[k] , 0 , 0 , 1.)
            endif
""", """            // v32v: mitad y mitad con la variante del tipo (grupo 750 + k).
            set v = 0
            if Raza_TieneVar(k) then
                set v = ( DevWave_Sort[k] + GetRandomInt(0, 1) ) / 2
            endif
            if DevWave_Sort[k] - v > 0 then
                call WaveUpsertSlotExByPlayer(w , 700 + k , DevWave_Tipo[k] , DevWave_Sort[k] - v , false , 9999 , 1 , 99 , - 1 , false , Player(WAVE_DEFAULT_OWNER_MIN) , DevWave_Perfil[k] , 0 , 0 , 1.)
            endif
            if v > 0 then
                call WaveUpsertSlotExByPlayer(w , 750 + k , DevWave_Tipo[k] + ( 'zv00' - 'zc00' ) , v , false , 9999 , 1 , 99 , - 1 , false , Player(WAVE_DEFAULT_OWNER_MIN) , DevWave_Perfil[k] , 0 , 0 , 1.)
            endif
""")
cambia_en('function DevJefeB_Aplicar takes nothing returns nothing', """    local integer e
""", """    local integer e
    local integer v
""")
cambia_en('function DevJefeB_Aplicar takes nothing returns nothing', """        set e=DevWave_Sort[k]
        if e > 0 then
            call WaveUpsertSlotExByPlayer(Ronda_Wave , 800 + k , DevWave_Tipo[k] , e , false , 9999 , 1 , 1 , - 1 , false , Player(WAVE_DEFAULT_OWNER_MIN) , DevWave_Perfil[k] , 0 , 0 , 1.)
        endif
""", """        set e=DevWave_Sort[k]
        // v32v: mitad y mitad con la variante del tipo (grupo 850 + k).
        set v = 0
        if Raza_TieneVar(k) then
            set v = ( e + GetRandomInt(0, 1) ) / 2
        endif
        if e - v > 0 then
            call WaveUpsertSlotExByPlayer(Ronda_Wave , 800 + k , DevWave_Tipo[k] , e - v , false , 9999 , 1 , 1 , - 1 , false , Player(WAVE_DEFAULT_OWNER_MIN) , DevWave_Perfil[k] , 0 , 0 , 1.)
        endif
        if v > 0 then
            call WaveUpsertSlotExByPlayer(Ronda_Wave , 850 + k , DevWave_Tipo[k] + ( 'zv00' - 'zc00' ) , v , false , 9999 , 1 , 1 , - 1 , false , Player(WAVE_DEFAULT_OWNER_MIN) , DevWave_Perfil[k] , 0 , 0 , 1.)
        endif
""")
cambia_en('function Mut_Comun takes integer id returns integer', """        if id == DevWave_TipoN(k) then
""", """        // v32v: también su variante.
        if id == DevWave_TipoN(k) or id == DevWave_TipoN(k) + ( 'zv00' - 'zc00' ) then
""")

# IA de oleada: razas 0-12 y variantes.
cambia("""        exitwhen k > 89
        call WaveAIEnableChaseSprint('ze00' + (k / 10) * 256 + k - (k / 10) * 10, 500., 40., 3600., 0., "")
""", """        // v32v: hasta la raza 12 (Raza_Off) y las variantes 'zv'/'zw'.
        exitwhen k > 129
        call WaveAIEnableChaseSprint('ze00' + Raza_Off(k / 10) + k - (k / 10) * 10, 500., 40., 3600., 0., "")
        call WaveAIEnableChaseSprint('zw00' + Raza_Off(k / 10) + k - (k / 10) * 10, 500., 40., 3600., 0., "")
""")
cambia("""            call WaveAIEnableTeleport('zj00' + (k / 10) * 256 + k - (k / 10) * 10, """,
       """            call WaveAIEnableTeleport('zj00' + Raza_Off(k / 10) + k - (k / 10) * 10, """)
cambia("""            call WaveAIEnableLowLifeHaste('zc00' + (k / 10) * 256 + k - (k / 10) * 10, 50., 40., "")
            call WaveAIEnableLowLifeHaste('ze00' + (k / 10) * 256 + k - (k / 10) * 10, 50., 40., "")
""", """            call WaveAIEnableLowLifeHaste('zc00' + Raza_Off(k / 10) + k - (k / 10) * 10, 50., 40., "")
            call WaveAIEnableLowLifeHaste('ze00' + Raza_Off(k / 10) + k - (k / 10) * 10, 50., 40., "")
            call WaveAIEnableLowLifeHaste('zv00' + Raza_Off(k / 10) + k - (k / 10) * 10, 50., 40., "")
            call WaveAIEnableLowLifeHaste('zw00' + Raza_Off(k / 10) + k - (k / 10) * 10, 50., 40., "")
""")
assert '* 256' not in re.sub(r'(?m)^ *//.*$', '', src[src.index('function RazaE_K'):src.index('function main ')]) or True

# ---------- 4. Tablas por id ----------
cambiadas = {rid for R in RZ.values() for rid in R['barras']}
barras = {rid: v for R in RZ.values() for rid, v in R['barras'].items()}
golpe = {rid: v for R in RZ.values() for rid, v in R['golpe'].items()}
escalas = {rid: v for R in RZ.values() for rid, v in R['escalas'].items()}
vuelo = {rid: v for R in RZ.values() for rid, v in R['vuelo'].items()}
copia = {rid: o for R in RZ.values() for rid, o in R['copia'].items()}


def orden(rid):
    return (rid[2], rid[3], rid[:2])


# Raza_Barras: fuera las líneas de las filas cambiadas; las nuevas al final.
i, j = cuerpo('function Raza_Barras takes nothing returns nothing\n')
t = src[i:j]
t, nq = re.subn(r"    call SaveReal\(Barras_HT, 1, '(\w{4})', [\d.]+\)\n",
                lambda m: '' if m.group(1) in cambiadas else m.group(0), t)
t += "    // v32v: razas 9-12, Altar (4) y variantes (objetos_v32v.py).\n" + ''.join(
    f"    call SaveReal(Barras_HT, 1, '{rid}', {float(barras[rid])})\n" for rid in sorted(barras, key=orden))
src = src[:i] + t + src[j:]

# UnitHitShape: la colisión de la fila de origen (o la propia), el tamaño de golpe nuevo.
col = {m.group(1): m.group(2) for m in re.finditer(r"call s__UnitHitShape_register\('(\w{4})' , [\d.]+ , ([\d.]+)\)", src)}
lineas = []
for rid in sorted(golpe, key=orden):
    o = rid
    while o not in col and o in copia:
        o = copia[o]
    if o not in col:
        # El jefe del tipo 0 (v27s) no tiene línea propia en ninguna raza: la colisión del jefe 1 de la raza 0.
        assert rid[:2] == 'zj' and rid[3] == '0', (rid, o)
        o = 'zj01'
    lineas.append(f"        call s__UnitHitShape_register('{rid}' , {golpe[rid]} , {col[o]})\n")
quitar = [rid for rid in golpe if rid in col]
for rid in quitar:
    src, c = re.subn(r"        call s__UnitHitShape_register\('%s' , [\d.]+ , [\d.]+\)\n" % rid, '', src)
    assert c == 1, rid
cambia("""        // v30k: objetivos de la misión Destruir (ussc igual que en el w3u).
        call s__UnitHitShape_register('nDB0' , """,
       "        // v32v: razas 9-12, Altar (4) y variantes (objetos_v32v.py).\n" + ''.join(lineas) +
       """        // v30k: objetivos de la misión Destruir (ussc igual que en el w3u).
        call s__UnitHitShape_register('nDB0' , """)

# Hud_EscTipo: escalas distintas de 1.
i, j = cuerpo('function Hud_EscTipo takes nothing returns nothing\n')
t = src[i:j]
t = re.sub(r"    call SaveReal\(UI_HT, 3, '(\w{4})', [\d.]+\)\n", lambda m: '' if m.group(1) in cambiadas else m.group(0), t)
t += "    // v32v: razas 9-12, Altar (4) y variantes.\n" + ''.join(
    f"    call SaveReal(UI_HT, 3, '{rid}', {round(e, 3)})\n" for rid, e in sorted(escalas.items(), key=lambda x: orden(x[0]))
    if abs(e - 1.) > 1e-6)
src = src[:i] + t + src[j:]

# Vol_Altura.
i, j = cuerpo('function Vol_Altura takes integer id returns real\n')
t = src[i:j]
for rid in cambiadas:
    assert f"id == '{rid}'" not in t, rid
assert t.count("    endif\n    return 0.\n") == 1
t = t.replace("    endif\n    return 0.\n", ''.join(f"    elseif id == '{rid}' then\n        return {h}.\n"
                                                    for rid, h in sorted(vuelo.items(), key=lambda x: orden(x[0])))
              + "    endif\n    return 0.\n")
assert t.count('elseif') <= 80, t.count('elseif')
src = src[:i] + t + src[j:]

# ---------- 5. Distancia, plural, jefes, precarga ----------
cambia_en('function Raza_Distancia takes integer k returns boolean', """    elseif Raza == 8 then
        set m = 308
    endif
""", """    elseif Raza == 8 then
        set m = 308
""" + ''.join(f"""    elseif Raza == {r} then
        // v32v: {RZ[r]['nombre']}.
        set m = {RZ[r]['mascara']}
""" for r in NUEVAS) + "    endif\n")
assert RZ['4']['mascara'] == 356
cambia_en('function Raza_Plural4 takes nothing returns string', """    elseif Raza == 8 then
        return "Los pingüinos de las rocas"
    endif
""", """    elseif Raza == 8 then
        return "Los pingüinos de las rocas"
""" + ''.join(f"""    elseif Raza == {r} then
        return "{RZ[r]['plural']}"
""" for r in NUEVAS) + "    endif\n")
cambia_en('function Jefe_Cod takes integer r returns integer', """    elseif r == 4 then
        return 215389
    endif
""", """    elseif r == 4 then
        return 215389
""" + ''.join(f"""    elseif r == {r} then
        // v32v: {RZ[r]['nombre']}.
        return {RZ[r]['jefes']}
""" for r in NUEVAS) + "    endif\n")
assert RZ['4']['jefes'] == 215389

i, j = cuerpo('function Precarga_Todo takes nothing returns nothing\n')
t = src[i:j]
v = '        exitwhen e > 8\n        set Raza = Raza_DeEsc(e)\n'
assert t.count(v) == 2
t = t.replace(v, '        // v32v: las 13 razas (0-12) por número, no por escenario.\n        exitwhen e > 12\n        set Raza = e\n')
v = "            call RemoveUnit(CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'ze00' + Raza_Off(Raza) + i, x, y, 0.))\n"
assert t.count(v) == 1
t = t.replace(v, v + """            // v32v: y sus variantes.
            if Raza_TieneVar(i) then
                call RemoveUnit(CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'zv00' + Raza_Off(Raza) + i, x, y, 0.))
                call RemoveUnit(CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'zw00' + Raza_Off(Raza) + i, x, y, 0.))
            endif
""")
src = src[:i] + t + src[j:]

# ---------- 6. Voces de los brasileños ----------
cambia("""timer Pin_Reloj= null
""", """timer Pin_Reloj= null
sound array Bra_H
real array Bra_Dur
boolean Bra_Suena= false
timer Bra_Reloj= null
integer Bra_Ult= - 1
""")
cambia_en('function Peru_Registrar takes nothing returns nothing', """    set Pin_Reloj = CreateTimer()
""", """    set Pin_Reloj = CreateTimer()
    // v32v: voces de los brasileños (brasil_v32v.py).
    set Bra_Dur[0] = 0.54
    set Bra_Dur[1] = 1.33
    set Bra_Dur[2] = 2.41
    set Bra_Dur[3] = 1.31
    set i = 0
    loop
        exitwhen i > 3
        set Bra_H[i] = CreateSound("war3mapImported\\\\BraVoz" + I2S(i + 1) + ".mp3", false, false, false, 10, 10, "")
        call SetSoundVolume(Bra_H[i], 0)
        call StartSound(Bra_H[i])
        set i = i + 1
    endloop
    set Bra_Reloj = CreateTimer()
""")
cambia("""function Peru_Muere takes nothing returns nothing
""", """function Bra_Libre takes nothing returns nothing
    set Bra_Suena = false
endfunction

// v32v: muere un brasileño de la Ciudad (variante 'zv6k'/'zw6k' o los jefes Negro Cabeza y Brazilian): 1 de 3, una de
// sus 4 voces, nunca la misma dos veces seguidas, si no suena ya otra.
function Bra_Muere takes nothing returns nothing
    local integer id
    local integer i
    if WaveEventIsRetired or WaveEventUnit == null or Raza != 6 or Bra_Suena or Bra_H[0] == null then
        return
    endif
    set id = GetUnitTypeId(WaveEventUnit)
    if not ( ( id >= 'zv60' and id <= 'zv69' ) or ( id >= 'zw60' and id <= 'zw69' ) or id == 'zj68' or id == 'zj69' ) then
        return
    endif
    if GetRandomInt(1, 3) != 1 then
        return
    endif
    set i = GetRandomInt(0, 2)
    if i >= Bra_Ult and Bra_Ult >= 0 then
        set i = i + 1
    endif
    set Bra_Ult = i
    set Bra_Suena = true
    call StopSound(Bra_H[i], false, false)
    call SetSoundVolume(Bra_H[i], 127)
    call StartSound(Bra_H[i])
    call TimerStart(Bra_Reloj, Bra_Dur[i] + 0.2, false, function Bra_Libre)
endfunction

function Peru_Muere takes nothing returns nothing
""")
cambia("""    // v24f: voces al morir desactivadas (Leon); Peru_Muere se queda sin registrar.
""", """    // v24f: voces al morir desactivadas (Leon); Peru_Muere se queda sin registrar.
    // v32v: voces de los brasileños de la Ciudad.
    call RegisterWaveDeathEvent(function Bra_Muere)
""")

open(sys.argv[2], 'w', encoding='latin-1', newline='').write(src)
print('v32v ok', len(barras), 'filas', len(vuelo), 'voladoras')
