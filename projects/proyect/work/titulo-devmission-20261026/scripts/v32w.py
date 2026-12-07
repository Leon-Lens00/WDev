#!/usr/bin/env python3
"""v32w (06/12/2026), sobre v32v: la Torre AAA completa (plan devmission-viaje-v32u.md, «v32w»).

Leon: «completa todo ello»; «sigue con la otrer». Decisiones del plan: 5 tramos de 2 waves (Pueblo → Bosque → Hielo →
Laberinto → Santuario), un minijefe por tramo con su voz de entrada y de muerte, Cuy Mágico y Sideral en los dos últimos.
1. Raza 13 'D' (objetos_v32w.py): memes de Dark Citadel y unidades de la Torre AAA. Raza_DeEsc(13) = 13; Raza_KDe acepta
   'D'; variantes, distancia, plural, IA de oleada y precarga hasta la raza 13; tablas por id (barras, colisión, escala).
2. Puntos (puntos_v32w.py): los 5 tramos con los marcadores de Leon en Viaje-Puntos-v32u-b; tramos 8 y 9 de Tramo_*;
   límites de cámara de la Torre ampliados a los 5 tramos. Los tramos son saltos (Tramo_Mover), como VP y Pandaren.
3. 10 waves en la Torre (Ola_Max): Ola_W, jefes (2 por wave, 20 puertas), tipos por wave (w + 2, hasta 10), misiones
   (se repiten las 3 del plan: Mis_I), fin del mapa y Evo tras la última. Tramo_Max 4; cambia de tramo cada 2 waves.
4. Jefes de la Torre (Jefe_K): el tramo t trae los jefes 2t y 2t + 1; en su primera wave manda el 2t y en la segunda
   el 2t + 1 (el otro le acompaña). Orden: Pedro Castillo y Gahela; Chupetín y Faraón; El Turry y Pio Chicken; Susana
   y Sideral; Sideral bebasaurio y el Cuy Mágico.
5. Voces (memes_v32w.py): al presentar la wave, la entrada del jefe que manda; al morir un jefe de la Torre, su voz de
   muerte (los dos Sideral comparten las suyas; el Cuy no tiene). Aníbal Torres (élite del tipo 1) también al morir,
   1 de 3. Una voz nueva corta la anterior.
6. Avisos al cambiar de tramo con los 5 nombres.
Uso: v32w.py ENTRADA.j SALIDA.j RAZAS_JSON PUNTOS_JSON
"""
import json
import re
import sys

src = open(sys.argv[1], encoding='latin-1').read()
RZ = json.load(open(sys.argv[3]))['razas']
PT = {int(k): v for k, v in json.load(open(sys.argv[4])).items()}
assert '\r\n' not in src
R = RZ['13']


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


def fmt(v):
    return f'{v:.1f}'


# ---------- 1. Raza 13 ----------
cambia('    if r <= 9 or ( r >= 17 and r <= 19 ) then\n', '    // v32w: y la 13 (\'D\', Torre AAA).\n'
       '    if r <= 9 or ( r >= 17 and r <= 20 ) then\n')
cambia_en('function Raza_Variantes takes nothing returns integer', """    elseif Raza == 12 then
        return 925
    endif
""", f"""    elseif Raza == 12 then
        return 925
    elseif Raza == 13 then
        // v32w: Torre AAA.
        return {R['variantes']}
    endif
""")
cambia_en('function Raza_DeEsc takes integer e returns integer', """    elseif e == 13 then
        // Torre AAA: peruanos de la Ciudad.
        return 6
""", """    elseif e == 13 then
        // Torre AAA. v32w: su raza de memes (13).
        return 13
""")
cambia_en('function Raza_Plural4 takes nothing returns string', """    elseif Raza == 12 then
        return "Los discípulos draenianos"
    endif
""", f"""    elseif Raza == 12 then
        return "Los discípulos draenianos"
    elseif Raza == 13 then
        return "{R['plural']}"
    endif
""")
cambia_en('function Raza_Distancia takes integer k returns boolean', """    elseif Raza == 12 then
        // v32v: Sanctuary.
        set m = 340
    endif
""", f"""    elseif Raza == 12 then
        // v32v: Sanctuary.
        set m = 340
    elseif Raza == 13 then
        // v32w: Torre AAA, tipos 2, 4 y 5.
        set m = {R['mascara']}
    endif
""")
assert R['mascara'] == 52
cambia("""        // v32v: hasta la raza 12 (Raza_Off) y las variantes 'zv'/'zw'.
        exitwhen k > 129
""", """        // v32v: hasta la raza 12 (Raza_Off) y las variantes 'zv'/'zw'. v32w: y la 13.
        exitwhen k > 139
""")
cambia("""        exitwhen e > 12
        set Raza = e
""", """        // v32w: y la 13.
        exitwhen e > 13
        set Raza = e
""", 2)

# Tablas por id.
barras, golpe, escalas, copia = R['barras'], R['golpe'], R['escalas'], R['copia']
assert not R['vuelo']


def orden(rid):
    return (rid[2], rid[3], rid[:2])


i, j = cuerpo('function Raza_Barras takes nothing returns nothing\n')
t = src[i:j]
for rid in barras:
    assert f"'{rid}'" not in t, rid
t += "    // v32w: Torre AAA (objetos_v32w.py).\n" + ''.join(
    f"    call SaveReal(Barras_HT, 1, '{rid}', {float(barras[rid])})\n" for rid in sorted(barras, key=orden))
src = src[:i] + t + src[j:]

col = {m.group(1): m.group(2) for m in re.finditer(r"call s__UnitHitShape_register\('(\w{4})' , [\d.]+ , ([\d.]+)\)", src)}
lineas = []
for rid in sorted(golpe, key=orden):
    assert rid not in col, rid
    o = rid
    while o not in col and o in copia:
        o = copia[o]
    if o not in col:
        assert rid[:2] == 'zj' and rid[3] == '0', (rid, o)
        o = 'zj01'
    lineas.append(f"        call s__UnitHitShape_register('{rid}' , {golpe[rid]} , {col[o]})\n")
cambia("""        // v30k: objetivos de la misión Destruir (ussc igual que en el w3u).
        call s__UnitHitShape_register('nDB0' , """,
       "        // v32w: Torre AAA (objetos_v32w.py).\n" + ''.join(lineas) +
       """        // v30k: objetivos de la misión Destruir (ussc igual que en el w3u).
        call s__UnitHitShape_register('nDB0' , """)

i, j = cuerpo('function Hud_EscTipo takes nothing returns nothing\n')
t = src[i:j]
t += "    // v32w: Torre AAA.\n" + ''.join(
    f"    call SaveReal(UI_HT, 3, '{rid}', {round(e, 3)})\n" for rid, e in sorted(escalas.items(), key=lambda x: orden(x[0]))
    if abs(e - 1.) > 1e-6)
src = src[:i] + t + src[j:]

# ---------- 2. Puntos de los 5 tramos ----------
ts = PT[13]['tramos']
assert len(ts) == 5 and [t['zona'] for t in ts] == ['Torre Pueblo', 'Torre Bosque', 'Torre Hielo', 'Torre Laberinto',
                                                     'Torre Santuario'], [t['zona'] for t in ts]
for t in ts:
    assert 0 < len(t['oleada']) <= 100 and t['tienda'] and t['municion'], t['zona']


def cuerpo_puntos(t, sang):
    out = ''.join(f'{sang}set DevWave_MarcaX[{i}] = {fmt(x)}\n{sang}set DevWave_MarcaY[{i}] = {fmt(y)}\n'
                  for i, (x, y) in enumerate(t['oleada']))
    return out + f'{sang}set DevWave_Marcas = {len(t["oleada"])}\n'


def cuerpo_tienda(t, sang):
    out = ''.join(f'{sang}set DevTienda_X[{i}]={fmt(x)}\n{sang}set DevTienda_Y[{i}]={fmt(y)}\n{sang}set DevTienda_F[{i}]={fmt(f)}\n'
                  for i, (x, y, f) in enumerate(t['tienda']))
    out += ''.join(f'{sang}set Recarga_X[{i}]={fmt(x)}\n{sang}set Recarga_Y[{i}]={fmt(y)}\n'
                   for i, (x, y) in enumerate(t['municion']))
    return out + f'{sang}set Esc_TiendaN[13]={len(t["tienda"])}\n{sang}set Esc_RecN[13]={len(t["municion"])}\n'


def por_tramo(f, sang):
    out = ''
    for k, t in enumerate(ts):
        cab = 'if' if k == 0 else 'elseif'
        out += (f'{sang[:-4]}{cab} Tramo == {k} then\n' if k < len(ts) - 1 else f'{sang[:-4]}else\n') + f(t, sang)
    return out + f'{sang[:-4]}endif\n'


zonas = ', '.join(t['zona'] for t in ts)
cab = '    function DevWave_Marcadores13 takes nothing returns nothing\n'
i, j = cuerpo(cab)
src = src[:i] + u(f'    // v32w: Torre AAA, 5 tramos ({zonas}; puntos de Leon, puntos_v32w.py).\n' + cab
                  + por_tramo(cuerpo_puntos, '            ')) + src[j:]
cab = 'function DevTienda_Datos13 takes nothing returns nothing\n'
i, j = cuerpo(cab)
src = src[:i] + u('// v32w: Torre AAA, 5 tramos (puntos_v32w.py).\n' + cab + por_tramo(cuerpo_tienda, '        ')) + src[j:]
for k in range(4):
    src, c = re.subn(r'(    set Esc_Cam\[%d\] = )-?[\d.]+\n' % (52 + k), r'\g<1>%s\n' % fmt(PT[13]['camara'][k]), src)
    assert c == 1, k
d = '    // v32w: Torre, tramos 3 y 4 (Laberinto y Santuario), en Tramo_* 8 y 9.\n'
for k in (3, 4):
    t, b = ts[k], 5 + k
    d += f'    set Tramo_CX[{b}] = {fmt(t["centro"][0])}\n    set Tramo_CY[{b}] = {fmt(t["centro"][1])}\n'
    for p, (x, y) in enumerate(t['inicio']):
        d += f'    set Tramo_SX[{b * 8 + p}] = {fmt(x)}\n    set Tramo_SY[{b * 8 + p}] = {fmt(y)}\n'
    for q in range(4):
        d += f'    set Tramo_Vis[{b * 4 + q}] = {fmt(t["vision"][q])}\n'
# Los tramos 0-2 de la Torre deben seguir siendo los de v32u.
i, j = cuerpo('function Esc_DatosV32u takes nothing returns nothing\n')
t = src[i:j]
for k in range(3):
    b = 5 + k
    assert f'    set Tramo_CX[{b}] = {fmt(ts[k]["centro"][0])}\n' in t, k
    assert f'    set Tramo_SX[{b * 8}] = {fmt(ts[k]["inicio"][0][0])}\n' in t, k
assert 'Tramo_CX[8]' not in t
src = src[:i] + t + u(d) + src[j:]

# ---------- 3. 10 waves en la Torre ----------
cambia("""function Ola_W takes nothing returns integer
    // v30c Rush: 3 waves (JefePres_Ronda 1, 3, 5).
        return IMinBJ(3, IMaxBJ(1, (JefePres_Ronda + 1) / 2))
endfunction
""", """// v32w: waves del mapa: 10 en la Torre (5 tramos de 2), 3 en los demás.
function Ola_Max takes nothing returns integer
    if Esc_Elegido == 13 then
        return 10
    endif
    return 3
endfunction

function Ola_W takes nothing returns integer
    // v30c Rush: 3 waves (JefePres_Ronda 1, 3, 5). v32w: Ola_Max.
        return IMinBJ(Ola_Max(), IMaxBJ(1, (JefePres_Ronda + 1) / 2))
endfunction

// v32w: índice 1..3 de la misión de la wave (Mis_Plan, Mis_Res); en la Torre se repiten las 3 del plan.
function Mis_I takes nothing returns integer
    if Ola_Max() > 3 then
        return ModuloInteger(IMaxBJ(1, Mis_Ola) - 1, 3) + 1
    endif
    return IMinBJ(IMaxBJ(1, Mis_Ola), 3)
endfunction
""")
cambia('set t="Mapa " + I2S(Etapa_Hechas + 1) + " - Wave " + I2S(IMinBJ(3, IMaxBJ(1, (JefePres_Ronda + 1) / 2)))',
       'set t="Mapa " + I2S(Etapa_Hechas + 1) + " - Wave " + I2S(IMinBJ(IntegerTertiaryOp(Esc_Elegido == 13, 10, 3), IMaxBJ(1, (JefePres_Ronda + 1) / 2)))')
cambia_en('function Jefe_K takes integer i returns integer', """    local integer j = 0
""", """    local integer j = 0
    local integer w
    // v32w: Torre, el tramo t trae los jefes 2t y 2t + 1; manda el 2t en su primera wave y el 2t + 1 en la segunda.
    if Esc_Elegido == 13 then
        set w = i / 2
        if ModuloInteger(i, 2) == 0 then
            return ( w / 2 ) * 2 + ModuloInteger(w, 2)
        endif
        return ( w / 2 ) * 2 + 1 - ModuloInteger(w, 2)
    endif
""")
cambia_en('function JefePres_PreTic takes nothing returns nothing', """    if JefePres_Paso >= 4 or n + JefePres_Paso / 2 > 10 then
""", """    // v32w: con las waves de la Torre (Ola_Max), no por la ronda.
    if JefePres_Paso >= 4 or 2 * Ola_W() - 2 + JefePres_Paso / 2 > 2 * Ola_Max() - 1 then
""")
cambia_en('function JefePres_PreTic takes nothing returns nothing',
          'set kk = Jefe_K(IMinBJ(5, 2 * Ola_W() - 2 + JefePres_Paso / 2))',
          'set kk = Jefe_K(IMinBJ(2 * Ola_Max() - 1, 2 * Ola_W() - 2 + JefePres_Paso / 2))')
cambia("""        // v30c Rush: 6 jefes (A y B de las 3 waves, Jefe_K), puertas 6..1.
            set Jefe_Pend=6
            set k=0
            loop
                exitwhen k > 5
                call WaveAddSlotExByPlayer(w , DevJefe_Id(Jefe_K(k)) , 1 , false , 1 , 2 , 2 , 6 - k , true , """,
       """        // v30c Rush: 6 jefes (A y B de las 3 waves, Jefe_K), puertas 6..1. v32w: 2 por wave (Ola_Max).
            set Jefe_Pend=2 * Ola_Max()
            set k=0
            loop
                exitwhen k >= 2 * Ola_Max()
                call WaveAddSlotExByPlayer(w , DevJefe_Id(Jefe_K(k)) , 1 , false , 1 , 2 , 2 , 2 * Ola_Max() - k , true , """)
cambia_en('function Fase_Siguiente takes nothing returns nothing', """        set m = IMinBJ(Ronda_Numero, 3 * Ola_W() + 1)
""", """        set m = IMinBJ(Ronda_Numero, 3 * Ola_W() + 1)
        // v32w: en la Torre, 3 tipos en la wave 1 y uno más por wave, hasta 10.
        if Ola_Max() > 3 then
            set m = IMinBJ(Ronda_Numero, IMinBJ(10, Ola_W() + 2))
        endif
""")
n0 = src.count('IMinBJ(3, Mis_Ola)') + src.count('IMinBJ(3, IMaxBJ(1, Mis_Ola))') + src.count('IMaxBJ(1, IMinBJ(3, Mis_Ola))')
assert n0 == 10, n0
src = src.replace('IMinBJ(3, IMaxBJ(1, Mis_Ola))', 'Mis_I()').replace('IMaxBJ(1, IMinBJ(3, Mis_Ola))', 'Mis_I()')
src = src.replace('IMinBJ(3, Mis_Ola)', 'Mis_I()')
cambia('        if not Esc_Final and Mis_Ola < 3 then\n', '        if not Esc_Final and Mis_Ola < Ola_Max() then\n')
cambia('    if Mis_Ola >= 3 then\n', '    if Mis_Ola >= Ola_Max() then\n', 2)
cambia('    if Esc_Final and Mis_Ola >= 3 then\n', '    if Esc_Final and Mis_Ola >= Ola_Max() then\n')
cambia('    set clave = Mis_Ver * 8 + Mis_Ola * 2\n', '    // v32w: hasta 10 waves.\n    set clave = Mis_Ver * 32 + Mis_Ola * 2\n')
cambia_en('function Tramo_Max takes nothing returns integer', """    if Esc_Elegido == 10 then
        return 1
    endif
""", """    if Esc_Elegido == 10 then
        return 1
    elseif Esc_Elegido == 13 then
        // v32w: Torre, 5 tramos.
        return 4
    endif
""")
reemplaza_cuerpo('function Tramo_Toca takes integer r, integer a, integer b returns boolean\n', """    // v32w: Torre, tramo nuevo cada 2 waves (al pasar a las waves 3, 5, 7 y 9: r = 5, 9, 13, 17); sin bolsa.
    if Esc_Elegido == 13 then
        return a == 3 and Tramo < 4 and r >= 4 * Tramo + 5
    elseif Esc_Elegido == 3 then
        return ( Tramo == 0 and r >= a ) or ( Tramo == 1 and r >= b )
    elseif Esc_Elegido == 10 then
        return Tramo == 0 and r >= a
    endif
    return false
""")

# ---------- 4/5. Voces de los minijefes ----------
VOCES = ['E0', 'M0', 'E1', 'M1', 'E2', 'M2', 'E3', 'M3', 'E4', 'M4', 'E5', 'M5', 'E6', 'M6', 'E7', 'M7', 'E9', 'MA']
cambia("""timer Bra_Reloj= null
""", """timer Bra_Reloj= null
sound array Torre_H
sound Torre_Ult= null
""")
reg = '    // v32w: voces de los minijefes de la Torre (memes_v32w.py); Torre_H[k] entrada, Torre_H[10 + k] muerte.\n'
for v in VOCES:
    idx = (0 if v[0] == 'E' else 10) + (10 if v[1] == 'A' else int(v[1]))
    reg += (f'    set Torre_H[{idx}] = CreateSound("war3mapImported\\\\TorreVoz{v}.mp3", false, false, false, 10, 10, "")\n'
            f'    call SetSoundVolume(Torre_H[{idx}], 0)\n    call StartSound(Torre_H[{idx}])\n')
cambia_en('function Peru_Registrar takes nothing returns nothing', """    set Bra_Reloj = CreateTimer()
""", """    set Bra_Reloj = CreateTimer()
""" + reg)
cambia("""function Bra_Libre takes nothing returns nothing
""", """// v32w: voz de la Torre (Torre_H[i]); corta la anterior.
function Torre_Voz takes integer i returns nothing
    if Esc_Elegido != 13 or Torre_H[i] == null then
        return
    endif
    if Torre_Ult != null then
        call StopSound(Torre_Ult, false, false)
    endif
    set Torre_Ult = Torre_H[i]
    call SetSoundVolume(Torre_H[i], 127)
    call StartSound(Torre_H[i])
endfunction

// v32w: muere un jefe de la Torre ('zjDk'): su voz de muerte (Sideral bebasaurio usa la de Sideral). Aníbal Torres
// (élite del tipo 1, 'zeD1'), 1 de 3.
function Torre_Muere takes nothing returns nothing
    local integer id
    if WaveEventIsRetired or WaveEventUnit == null or Raza != 13 then
        return
    endif
    set id = GetUnitTypeId(WaveEventUnit)
    if id >= 'zjD0' and id <= 'zjD8' then
        call Torre_Voz(10 + IMinBJ(7, id - 'zjD0'))
    elseif id == 'zeD1' and GetRandomInt(1, 3) == 1 then
        call Torre_Voz(20)
    endif
endfunction

function Bra_Libre takes nothing returns nothing
""")
cambia("""    call RegisterWaveDeathEvent(function Bra_Muere)
""", """    call RegisterWaveDeathEvent(function Bra_Muere)
    call RegisterWaveDeathEvent(function Torre_Muere)
""")
cambia_en('function JefePres_Empezar takes nothing returns nothing', """        set JefePres_NB = Jefe_K(2 * Ola_W() - 1) + 1
""", """        set JefePres_NB = Jefe_K(2 * Ola_W() - 1) + 1
        // v32w: la voz de entrada del jefe que manda la wave (Sideral bebasaurio usa la de Sideral).
        if Esc_Elegido == 13 then
            if JefePres_N - 1 == 8 then
                call Torre_Voz(7)
            else
                call Torre_Voz(JefePres_N - 1)
            endif
        endif
""")

# ---------- 6. Avisos de tramo ----------
cambia_en('function Tramo_Entrar takes nothing returns nothing', """    elseif Esc_Elegido == 13 and Tramo == 1 then
        set s = "|cffffcc00Torre: el Bosque.|r"
    elseif Esc_Elegido == 13 then
        set s = "|cffffcc00Torre: el Hielo.|r"
    endif
""", """    elseif Esc_Elegido == 13 and Tramo == 1 then
        set s = "|cffffcc00Torre: el Bosque.|r"
    elseif Esc_Elegido == 13 and Tramo == 2 then
        set s = "|cffffcc00Torre: el Hielo.|r"
    elseif Esc_Elegido == 13 and Tramo == 3 then
        // v32w: los tramos 3 y 4.
        set s = "|cffffcc00Torre: el Laberinto.|r"
    elseif Esc_Elegido == 13 then
        set s = "|cffffcc00Torre: el Santuario, la cima.|r"
    endif
""")
cambia('// v32u: escenarios con tramos (VP 3, Santuario Pandaren 2, Torre 3 hasta v32w).\n',
       '// v32u: escenarios con tramos (VP 3, Santuario Pandaren 2, Torre 5 desde v32w).\n')

open(sys.argv[2], 'w', encoding='latin-1').write(src)
print('v32w ok', len(barras), 'filas', len(lineas), 'colisiones', len(ts), 'tramos')
