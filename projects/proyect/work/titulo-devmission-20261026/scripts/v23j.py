#!/usr/bin/env python3
"""v23j (24/11/2026): waves por raza. Una raza por partida (sorteo en main entre humanos, elfos de la noche, no-muertos,
orcos y elfos sanguinarios); la ronda n usa los tipos 0..n-1 de esa raza y el jefe es el gigante del tipo n-1.

Leon: "Es una ronda completa por raza, 10 waves con las unidades de los humanos por ejemplo"; tras v23i: "sale bien,
continua con las razas". Objetos de objetos_v23j.py (ids 'zc' r k, 'ze' r k, 'zj' r k; presentación 'yp', barra
'yk', icono 'yi', nombre 'YN'); medidas de la presentación de jefe_pres_v23j.py.

- DevWave_TipoN, DevJefe_Tipo y las élites de las oleadas leen Raza. Las comprobaciones por rango de rawcode
  ('ne00'..'ne09', 'nj02'..'nj0A') pasan por RazaE_K / RazaJ_K, que aceptan los de pattack y los de las razas.
- Daño medio (Sup_Base) y vida/daño/armadura iguales a los de pattack: cada objeto nuevo copia su ranura.
- IA: carrera en las 50 élites, salto en los 45 jefes, prisa con poca vida en los tipos 6, 8 y 9 (como nmmu, ntrg,
  ntrd); perfil de distancia por raza (alcance >= 300). Mutación Lluvia de flechas: los de distancia de la raza.
- Barras (Barras_HT) y círculo de impacto (UnitHitShape) de cada tipo nuevo; la colisión, la de su ranura.
- Presentación del jefe, barra con icono y nombre por raza y ronda (JefePres_Raza al crear la oleada).
- Red de pesca (mutación 15, tipo 4): el plural del tipo 4 de la raza.
- Prueba: "-raza N" (0-4) cambia la raza desde la oleada siguiente y lo anota; cada oleada anota raza, ronda y tipos en
  el registro de bolsas (lat\\v23j-bolsas.txt).
Uso: v23j.py ENTRADA.j SALIDA.j RAZAS_JSON MEDIDAS_JSON [prueba]
"""
import json
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
datos = json.loads(Path(sys.argv[3]).read_text())
medidas = json.loads(Path(sys.argv[4]).read_text())
prueba = len(sys.argv) > 5 and sys.argv[5] == 'prueba'
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')
N = '\n'


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:120])
    src = src.replace(viejo, nuevo)


def antes(ancla, texto):
    """Inserta texto antes de la línea que empieza con ancla (única)."""
    global src
    a = U(ancla)
    assert src.count(a) == 1, (src.count(a), ancla)
    i = src.index(a)
    src = src[:i] + U(texto) + src[i:]


def funcion(nombre):
    i = src.index(f'function {nombre} takes')
    i = src.rindex('\n', 0, i) + 1
    f = src.index('endfunction\n', i) + len('endfunction\n')
    return i, f


RAZAS = datos['razas']
OBJ = datos['objetos']
assert len(RAZAS) == 5 and len(OBJ) == 145

# 1) Globales.
cambia('integer JefePres_Ronda= 0\n', 'integer JefePres_Ronda= 0\n'
       '// v23j: raza de la partida (0 humanos, 1 elfos de la noche, 2 no-muertos, 3 orcos, 4 elfos sanguinarios) y la\n'
       '// del jefe que se presenta.\ninteger Raza= 0\ninteger JefePres_Raza= 0\n')

# 2) Funciones de raza, antes de Sup_Base.
nombres = ''.join(f'    {"if" if r == 0 else "elseif"} Raza == {r} then\n        return "{x["nombre"]}"\n'
                  for r, x in enumerate(RAZAS[:-1]))
plurales = ''.join(f'    {"if" if r == 0 else "elseif"} Raza == {r} then\n        return "{x["plural4"]}"\n'
                   for r, x in enumerate(RAZAS[:-1]))
mascaras = ''.join(f'    {"if" if r == 0 else "elseif"} Raza == {r} then\n        set m = {x["mascara"]}\n'
                   for r, x in enumerate(RAZAS))
i, _ = funcion('Sup_Base')
i = src.rindex('\n\n', 0, i) + 2
src = src[:i] + U(f'''// v23j: tipo k (0..9) de una élite de pattack ('ne0k') o de una raza ('ze' r k); -1 si no lo es.
function RazaE_K takes integer id returns integer
    local integer d = id - 'ze00'
    if id >= 'ne00' and id <= 'ne09' then
        return id - 'ne00'
    elseif d >= 0 and d < 5 * 256 and d - (d / 256) * 256 <= 9 then
        return d - (d / 256) * 256
    endif
    return - 1
endfunction

// v23j: tipo k (0..9) de un común de raza ('zc' r k); -1 si no lo es.
function RazaC_K takes integer id returns integer
    local integer d = id - 'zc00'
    if d >= 0 and d < 5 * 256 and d - (d / 256) * 256 <= 9 then
        return d - (d / 256) * 256
    endif
    return - 1
endfunction

// v23j: tipo k (1..9) de un jefe de pattack ('nj02'..'nj0A') o de una raza ('zj' r k); -1 si no lo es.
function RazaJ_K takes integer id returns integer
    local integer d = id - 'zj00'
    if id >= 'nj02' and id <= 'nj09' then
        return id - 'nj01'
    elseif id == 'nj0A' then
        return 9
    elseif d >= 0 and d < 5 * 256 and d - (d / 256) * 256 >= 1 and d - (d / 256) * 256 <= 9 then
        return d - (d / 256) * 256
    endif
    return - 1
endfunction

function Raza_Nombre takes nothing returns string
{nombres}    endif
    return "{RAZAS[-1]["nombre"]}"
endfunction

// v23j: plural del tipo 4 de la raza (mutación 15, Red de pesca).
function Raza_Plural4 takes nothing returns string
{plurales}    endif
    return "{RAZAS[-1]["plural4"]}"
endfunction

// v23j: tipos de distancia de la raza, un bit por tipo (objetos_v23j.py: alcance de 300 o más).
function Raza_Distancia takes integer k returns boolean
    local integer m = 0
    local integer i = 0
{mascaras}    endif
    if k < 0 or k > 9 then
        return false
    endif
    loop
        exitwhen i >= k
        set m = m / 2
        set i = i + 1
    endloop
    return m - (m / 2) * 2 == 1
endfunction

''') + src[i:]

# 3) Daño medio: los comunes de raza valen como su ranura; las élites, 1,5 × su común.
cambia('''function Sup_Base takes integer id returns real
''', '''function Sup_Base takes integer id returns real
    local integer k = RazaC_K(id)
''')
cambia('''    if id >= 'ne00' and id <= 'ne09' then
        return 1.5 * Sup_Base(Sup_Comun(id - 'ne00'))
    elseif id == 'nmcf' or id == 'nlpr' then
''', '''    // v23j: los comunes de raza, como el de pattack de su ranura.
    if k >= 0 then
        set id = Sup_Comun(k)
    endif
    if RazaE_K(id) >= 0 then
        return 1.5 * Sup_Base(Sup_Comun(RazaE_K(id)))
    elseif id == 'nmcf' or id == 'nlpr' then
''')

# 4) Rangos de élites y jefes.
cambia("            if id >= 'ne00' and id <= 'ne09' and UnitAlive(u) then\n",
       "            if RazaE_K(id) >= 0 and UnitAlive(u) then\n")
cambia('''    if id >= 'ne00' and id <= 'ne09' then
        return id - 'ne00'
    elseif id >= 'nj02' and id <= 'nj09' then
        return id - 'nj01'
    elseif id == 'nj0A' then
        return 9
    endif
    return - 1
endfunction
''', '''    // v23j: también los de las razas.
    if RazaE_K(id) >= 0 then
        return RazaE_K(id)
    endif
    return RazaJ_K(id)
endfunction
''')
cambia('''    if id >= 'ne00' and id <= 'ne09' then
        if DevWave_ColaI < DevWave_ColaF then
''', '''    if RazaE_K(id) >= 0 then
        if DevWave_ColaI < DevWave_ColaF then
''')
cambia("    if k >= 0 and not (id >= 'ne00' and id <= 'ne09') then\n", "    if k >= 0 and RazaE_K(id) < 0 then\n")
cambia('''    if IsWaveEventBoss() and ((id >= 'nj00' and id <= 'nj09') or id == 'nj0A') then
        set g = 0
        set k = DevFuego_Tipo(id)
    elseif id >= 'ne00' and id <= 'ne09' then
        set g = 1
        set k = id - 'ne00'
''', '''    if IsWaveEventBoss() and RazaJ_K(id) >= 0 then
        set g = 0
        set k = DevFuego_Tipo(id)
    elseif RazaE_K(id) >= 0 then
        set g = 1
        set k = RazaE_K(id)
''')
cambia("    if id < 'ne00' or id > 'ne09' then\n        set dano = dano * 0.5\n",
       "    if RazaE_K(id) < 0 then\n        set dano = dano * 0.5\n")
cambia('''    elseif id >= 'ne00' and id <= 'ne09' then
        call Bolsa_Soltar(GetUnitX(u), GetUnitY(u), 1)
    elseif (id >= 'nj02' and id <= 'nj09') or id == 'nj0A' then
''', '''    elseif RazaE_K(id) >= 0 then
        call Bolsa_Soltar(GetUnitX(u), GetUnitY(u), 1)
    elseif RazaJ_K(id) >= 0 then
''')
cambia("    if WaveEventIsRetired or u == null or id < 'ne00' or id > 'ne09' then\n",
       "    if WaveEventIsRetired or u == null or RazaE_K(id) < 0 then\n")
cambia("and e != DevJefe and not (id >= 'nj00' and id <= 'nj0A') then\n",
       "and e != DevJefe and RazaJ_K(id) < 0 then\n")
cambia("    elseif (DevJefe != null and u == DevJefe) or (id >= 'nj00' and id <= 'nj0A') then\n",
       "    elseif (DevJefe != null and u == DevJefe) or RazaJ_K(id) >= 0 then\n", 2)
cambia("    if id >= 'ne00' and id <= 'ne09' then\n        set Frm_Pts[k] = Frm_Pts[k] + 5\n",
       "    if RazaE_K(id) >= 0 then\n        set Frm_Pts[k] = Frm_Pts[k] + 5\n")
cambia("    if id >= 'ne00' and id <= 'ne09' then\n        set Mvp_Elites[k] = Mvp_Elites[k] + 1\n",
       "    if RazaE_K(id) >= 0 then\n        set Mvp_Elites[k] = Mvp_Elites[k] + 1\n")

# 5) Tipos de la oleada.
cambia('''    function DevJefe_Tipo takes integer n returns integer
        if n == 10 then
            return 'nj0A'
        endif
        return 'nj00' + n
    endfunction
''', '''    // v23j: el gigante del tipo n - 1 de la raza.
    function DevJefe_Tipo takes integer n returns integer
        return 'zj00' + Raza * 256 + n - 1
    endfunction
''')
i = src.index('    function DevWave_TipoN takes integer k returns integer\n')
f = src.index('    endfunction\n', i) + len('    endfunction\n')
assert src[i:f].count("return 'ntrd'") == 1
src = src[:i] + '''    // v23j: el tipo k de la raza de la partida (objetos_v23j.py).
    function DevWave_TipoN takes integer k returns integer
        return 'zc00' + Raza * 256 + k
    endfunction
''' + src[f:]
cambia('''        if k == 2 or k == 4 or k == 5 or k == 7 then
            return AI_PROFILE_RANGED
''', '''        if Raza_Distancia(k) then
            return AI_PROFILE_RANGED
''')
cambia("    if Cua_Activa[14] > 0 and (k == 2 or k == 4 or k == 5 or k == 7) then\n",
       "    if Cua_Activa[14] > 0 and Raza_Distancia(k) then\n")
cambia("    elseif x == 14 and (t == 2 or t == 4 or t == 5 or t == 7) then\n",
       "    elseif x == 14 and Raza_Distancia(t) then\n")
cambia("'ne00' + k , c , false , 9999", "'ze00' + Raza * 256 + k , c , false , 9999", 2)
cambia('            set JefePres_Ronda=n\n', '            set JefePres_Ronda=n\n            set JefePres_Raza=Raza\n')
cambia("    set icono=GetUnitTypeId(DevJefe) - 'nj00' + 'hbj0'\n",
       "    // v23j: icono 'yi' r k del jefe 'zj' r k.\n    set icono=GetUnitTypeId(DevJefe) - 'zj00' + 'yi00'\n")

# 6) Mutación 15 con el plural de la raza.
cambia('    set Cua_Des[15] = "Los Negromancer atacan y|ncorren un 90 % más."\n',
       '    // v23j: el tipo 4 de la raza.\n    set Cua_Des[15] = Raza_Plural4() + " atacan y|ncorren un 90 % más."\n')

# 7) IA y barras de los tipos nuevos.
barras = ''.join(f"    call SaveReal(Barras_HT, 1, '{rid}', {o['barra']:.1f})\n" for rid, o in OBJ.items())
cambia('''    call WaveAIEnableLowLifeHaste('ne09', 50., 40., "")
endfunction
''', '''    call WaveAIEnableLowLifeHaste('ne09', 50., 40., "")
    // v23j: las cinco razas: carrera en élites, salto en jefes, prisa con poca vida en los tipos 6, 8 y 9.
    set k = 0
    loop
        exitwhen k > 49
        call WaveAIEnableChaseSprint('ze00' + (k / 10) * 256 + k - (k / 10) * 10, 500., 40., 3600., 0., "")
        if k - (k / 10) * 10 >= 1 then
            call WaveAIEnableTeleport('zj00' + (k / 10) * 256 + k - (k / 10) * 10, 150., 0., 15., 25., "Abilities\\\\Spells\\\\NightElf\\\\Blink\\\\BlinkCaster.mdl")
        endif
        if k - (k / 10) * 10 == 6 or k - (k / 10) * 10 == 8 or k - (k / 10) * 10 == 9 then
            call WaveAIEnableLowLifeHaste('zc00' + (k / 10) * 256 + k - (k / 10) * 10, 50., 40., "")
            call WaveAIEnableLowLifeHaste('ze00' + (k / 10) * 256 + k - (k / 10) * 10, 50., 40., "")
        endif
        set k = k + 1
    endloop
    call Raza_Barras()
endfunction
''')
antes('// La IA lee la configuración al registrar cada unidad: se fija antes de la primera ronda.\n',
      '// v23j: altura extra de la barra (sobre 150) de los tipos de raza, por encima de su modelo (objetos_v23j.py).\n'
      'function Raza_Barras takes nothing returns nothing\n' + barras + 'endfunction\n\n')

# 8) Círculo de impacto: el de cada tipo nuevo con la colisión de su ranura.
reg = dict((a, b) for a, b in re.findall(r"call s__UnitHitShape_register\('(\w{4})' , [\d.]+ , ([\d.]+)\)", src))
for s in {o['slot'] for o in OBJ.values()}:
    assert s in reg, s
nuevos = ''.join(f"        call s__UnitHitShape_register('{rid}' , {o['ussc']} , {reg[o['slot']]})\n" for rid, o in OBJ.items())
cambia("        call s__UnitHitShape_register('nj0A' , 11.13 , 172.8)\n",
       "        call s__UnitHitShape_register('nj0A' , 11.13 , 172.8)\n"
       "        // v23j: los tipos de raza (objetos_v23j.py), con la colisión de su ranura.\n" + nuevos)

# 9) Presentación del jefe, barra e icono por raza.
med = ''
for r in range(5):
    med += f'    {"if" if r == 0 else "elseif"} JefePres_Raza == {r} then\n'
    for k in range(1, 10):
        d = medidas[f'{r}{k}']
        med += (f'        set JefePres_Escala[{k + 1}] = {d["escala"]:.4f}\n        set JefePres_OX[{k + 1}] = {d["ox"]:.1f}\n'
                f'        set JefePres_OY[{k + 1}] = {d["oy"]:.1f}\n')
med += '    endif\n'
i, f = funcion('JefePres_Medidas')
assert src[i:f].count('set JefePres_Escala[') == 9
src = src[:i] + U('''// v23j: escala y origen en pantalla del jefe de cada ronda y raza (scripts/jefe_pres_v23j.py).
function JefePres_Medidas takes nothing returns nothing
''' + med) + 'endfunction\n' + src[f:]
cambia('''    local integer id = 'hbk0' + JefePres_N
    local integer nombre = 'DPN0' + JefePres_N
    if JefePres_N == 10 then
        set id = 'hbkA'
        set nombre = 'DPNA'
    endif
''', '''    // v23j: barra y nombre del jefe de la raza ('yk' r k, 'YN' r k).
    local integer id = 'yk00' + JefePres_Raza * 256 + JefePres_N - 1
    local integer nombre = 'YN00' + JefePres_Raza * 256 + JefePres_N - 1
''')
cambia('''    local integer id = 'upj0' + JefePres_N
    local integer nombre = 'DPN0' + JefePres_N
    if JefePres_N == 10 then
        set id = 'upjA'
        set nombre = 'DPNA'
    endif
''', '''    // v23j: modelo y nombre del jefe de la raza ('yp' r k, 'YN' r k).
    local integer id = 'yp00' + JefePres_Raza * 256 + JefePres_N - 1
    local integer nombre = 'YN00' + JefePres_Raza * 256 + JefePres_N - 1
''')
cambia('''        if JefePres_N == 8 then
            set anim = "spell"
        endif
''', '''        // v23j: todos los jefes de raza entran con "attack" (el "spell" era del Matias de pattack).
''')

# 10) Precarga: los tipos y la presentación de la raza de la partida.
cambia("        call RemoveUnit(CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'ne00' + i, x, y, 0.))\n",
       "        call RemoveUnit(CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'ze00' + Raza * 256 + i, x, y, 0.))\n")
cambia('''    set i = 2
    loop
        exitwhen i > 10
        if i == 10 then
            call RemoveUnit(JefePres_Dummy('uidb', 'DPNA', 100., 100., 300., 270.))
            call RemoveUnit(CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'upjA', x, y, 0.))
            call RemoveUnit(CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'hbkA', x, y, 0.))
            call RemoveUnit(CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'hbjA', x, y, 0.))
        else
            call RemoveUnit(JefePres_Dummy('uidb', 'DPN0' + i, 100., 100., 300., 270.))
            call RemoveUnit(CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'upj0' + i, x, y, 0.))
            call RemoveUnit(CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'hbk0' + i, x, y, 0.))
            call RemoveUnit(CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'hbj0' + i, x, y, 0.))
        endif
        set i = i + 1
    endloop
''', '''    // v23j: los de la raza de la partida.
    set i = 1
    loop
        exitwhen i > 9
        call RemoveUnit(JefePres_Dummy('uidb', 'YN00' + Raza * 256 + i, 100., 100., 300., 270.))
        call RemoveUnit(CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'yp00' + Raza * 256 + i, x, y, 0.))
        call RemoveUnit(CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'yk00' + Raza * 256 + i, x, y, 0.))
        call RemoveUnit(CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'yi00' + Raza * 256 + i, x, y, 0.))
        set i = i + 1
    endloop
''')

# 11) Sorteo de la raza al empezar, antes de las inicializaciones de las bibliotecas y de los textos de las cartas.
cambia('''    call InitBlizzard()
    call Barras_Init()
''', '''    call InitBlizzard()
    call Barras_Init()
    // v23j: una raza por partida.
    set Raza = GetRandomInt(0, 4)
''')

# Quedan sólo los usos de pattack que no dependen de la raza (Sup_Barra, UnitHitShape, la élite de la precarga de
# habilidades y la animación de los jefes de pattack).
sin_ayudas = src[:src.index('function RazaE_K')] + src[src.index('function Raza_Nombre'):]
resto = [l for l in sin_ayudas.split('\n') if re.search(r"'n[ej]0", l) and 'Sup_Barra' not in l]
for l in resto:
    assert ("s__UnitHitShape_register('n" in l or re.match(r"    (else)?if id == 'n[ej]0\w' then$", l)
            or "'ne00', x, y, 0.)" in l or "id == 'nj05' or id == 'nj06' or id == 'nj08'" in l
            or "'ne00' + k, 500." in l or "('ne0" in l or 'Tut_' in l), l

if prueba:
    n = src.count('lat\\\\v23i-')
    assert n > 0
    cambia('lat\\\\v23i-', 'lat\\\\v23j-', n)
    if 'v23i-don.txt' in src:
        cambia('v23i-don.txt', 'v23j-don.txt', src.count('v23i-don.txt'))
    cambia('        set DevWave_NTipos=n\n', '        set DevWave_NTipos=n\n        call ExecuteFunc("Raza_Anotar")\n')
    antes('// v18x-prueba: "-mut N" suma una vez la mutación N (0-17).\n', '''// v23j-prueba: raza, ronda y tipos de cada oleada.
function Raza_Anotar takes nothing returns nothing
    local string s = "raza " + I2S(Raza) + " " + Raza_Nombre() + " ronda " + I2S(DevWave_NTipos) + " tipos"
    local integer k = 0
    loop
        exitwhen k >= DevWave_NTipos
        set s = s + " " + I2S(DevWave_TipoN(k)) + "/" + I2S('ze00' + Raza * 256 + k)
        if Raza_Distancia(k) then
            set s = s + "d"
        endif
        set k = k + 1
    endloop
    if DevWave_NTipos >= 2 then
        set s = s + " jefe " + I2S(DevJefe_Tipo(DevWave_NTipos))
    endif
    call Bolsa_Anotar(s)
endfunction

// v23j-prueba: "-raza N" (0 humanos, 1 elfos de la noche, 2 no-muertos, 3 orcos, 4 elfos sanguinarios); vale desde
// la oleada siguiente.
function Raza_Comando takes nothing returns nothing
    local string s = GetEventPlayerChatString()
    local string c = SubString(s, 6, 7)
    if StringLength(s) != 7 or SubString(s, 0, 6) != "-raza " or I2S(S2I(c)) != c or S2I(c) > 4 then
        call DisplayTimedTextToPlayer(GetTriggerPlayer(), 0, 0, 6, "-raza N con N de 0 a 4")
        return
    endif
    set Raza = S2I(c)
    set Cua_Des[15] = Raza_Plural4() + " atacan y|ncorren un 90 % más."
    call DisplayTimedTextToPlayer(GetLocalPlayer(), 0, 0, 8, "Raza: " + Raza_Nombre() + " (desde la oleada siguiente)")
    call Bolsa_Anotar("-raza " + I2S(Raza) + " " + Raza_Nombre())
endfunction

''')
    cambia('''    call TriggerAddAction(m, function Tabla_Comando)
    set m = null
''', '''    call TriggerAddAction(m, function Tabla_Comando)
    // v23j-prueba: -raza.
    set m = CreateTrigger()
    set p = 0
    loop
        exitwhen p > 11
        call TriggerRegisterPlayerChatEvent(m, Player(p), "-raza ", false)
        set p = p + 1
    endloop
    call TriggerAddAction(m, function Raza_Comando)
    set m = null
''')

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v23j', 'prueba' if prueba else 'normal', '; razas', [x['nombre'] for x in RAZAS])
