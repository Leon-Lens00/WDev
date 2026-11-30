#!/usr/bin/env python3
"""v24j (25/11/2026), sobre v24i: lore de Slendytubbies: The Devil Among Us y una raza fija por escenario (plan
docs/planes/devmission-rework-v24f.md, punto 4).

- Raza por escenario (Raza_DeEsc): Swamped Temple (0) nagas = raza 5, la Ciudadela (1) peruanos = raza 6, Gold Port
  (2, también la intro original) humanos = raza 0. Antes, GetRandomInt(0, 4) en main. Se fija en main y al abrir la
  partida (Title_Partida), ya con el escenario votado.
- Razas 5 y 6 (objetos_v24j.py): rangos de RazaE_K/RazaC_K/RazaJ_K hasta 7 × 256; nombre, plural del tipo 4, máscara
  de distancia, barras, círculo de impacto (la colisión de su ranura de pattack), IA (carrera, salto, prisa) y medidas de
  la presentación del jefe (jefe_pres_v24j.py; los jefes peruanos 2..10 con las de pattack de v23i).
- La precarga calienta las tres razas de los escenarios (la raza se conoce tras la votación).
- Diálogo de llegada: un guion de 42 mensajes (dialogo_v24j/guion_v24j.py, DialogueData de tools/story.mjs desde una
  copia), 14 por escenario; Dlg_Abrir abre los del escenario elegido (Dlg_Desde .. Dlg_Hasta - 1). Siguen Cairne a la
  izquierda ('dca0', como v24e) y el Tauren a la derecha.
Uso: v24j.py ENTRADA.j SALIDA.j MEDIDAS_JSON RAZAS_JSON DIALOGUEDATA.j DIALOGUEPROJECTION.j
"""
import json
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
medidas = json.loads(Path(sys.argv[3]).read_text())
razas = json.loads(Path(sys.argv[4]).read_text())
gen = Path(sys.argv[5]).read_text('utf-8')
proj = Path(sys.argv[6]).read_text('utf-8')
U = lambda s: s.encode('utf-8').decode('latin-1')
POR_ESC = 14


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:120])
    src = src.replace(viejo, nuevo)


def sub1(t, a, b):
    assert t.count(a) == 1, a
    return t.replace(a, b)


# --- DialogueData generado -> JASS plano, con Cairne a la izquierda (como v24e.py) ---
gen = sub1(gen, " constant integer DIALOGUE_LEFT_TYPE = 'dpa0'\n", " constant integer DIALOGUE_LEFT_TYPE = 'dca0'\n")
gen = sub1(gen, ' constant integer DIALOGUE_LEFT_TALK = 3\n', ' constant integer DIALOGUE_LEFT_TALK = 1\n')
gen = sub1(gen, ' constant integer DIALOGUE_LEFT_IDLE_COUNT = 3\n', ' constant integer DIALOGUE_LEFT_IDLE_COUNT = 1\n')
gen = sub1(gen, ''' set DialogueLeftIdle[0] = 0
 set DialogueLeftIdleDuration[0] = 3.333000
 set DialogueLeftIdle[1] = 1
 set DialogueLeftIdleDuration[1] = 10.000000
 set DialogueLeftIdle[2] = 2
 set DialogueLeftIdleDuration[2] = 5.200000
''', ''' set DialogueLeftIdle[0] = 0
 set DialogueLeftIdleDuration[0] = 12.000000
''')
gen = sub1(gen, ' constant integer DIALOGUE_COUNT = 42\n', ' constant integer DIALOGUE_COUNT = 42\n')
a = gen.index('globals\n')
b = gen.index('endglobals\n', a)
glob = gen[a + len('globals\n'):b]
assert 'private' not in glob
glob = '\n'.join(l.strip() for l in glob.splitlines()) + '\n'
a = gen.index('function DialogueText takes')
b = gen.index('private function Init takes')
funcs = gen[a:b]
cargas = re.findall(r'^private function (Load\d+) takes nothing returns nothing$', funcs, re.M)
assert cargas == ['Load%d' % i for i in range(len(cargas))], cargas
funcs = re.sub(r'^private function (Load\d+) ', r'function DialogueData___\1 ', funcs, flags=re.M)
assert 'private' not in funcs
init = 'function DialogueData___Init takes nothing returns nothing\n' + ''.join(
    ' call ExecuteFunc("DialogueData___%s")\n' % c for c in cargas) + 'endfunction\n'
pa = proj.index('globals\n')
pb = proj.index('endglobals\n', pa)
for l in proj[pa + 8:pb].strip().splitlines():
    nom, val = l.strip().split(' = ')
    assert U(nom + '= ' + val.replace('-', '- ')) in src, l
# Cursor global de todos los mensajes: los arrays JASS llegan a 8191.
assert max(int(x) for x in re.findall(r'set DialogueBody0\[(\d+)\]', funcs)) < 8191

a = src.index('//globals from DialogueData:\nconstant boolean LIBRARY_DialogueData=true\n')
a = src.index('\n', src.index('\n', a) + 1) + 1
b = src.index('//endglobals from DialogueData\n')
assert U('constant integer DIALOGUE_COUNT = 14\n') in src[a:b]
src = src[:a] + U(glob) + src[b:]
a = src.index('function DialogueText takes integer slot, integer cursor returns string\n')
b = src.index('function DialogueData___Init takes nothing returns nothing\n')
b = src.index('endfunction\n', b) + len('endfunction\n')
src = src[:a] + U(funcs + init) + src[b:]
assert src.count('function DialogueText takes') == 1

# --- El diálogo del escenario ---
cambia('''boolean Dlg_Espera= false
''', '''boolean Dlg_Espera= false
// v24j: mensajes del diálogo abierto (14 por escenario: Swamped 0-13, la Ciudadela 14-27, Gold Port 28-41).
integer Dlg_Desde= 0
integer Dlg_Hasta= 42
''')
cambia('''    set ConversationUI___Page=0
    set ConversationUI___Paused=false
''', '''    set ConversationUI___Page=Dlg_Desde
    set ConversationUI___Paused=false
''')
cambia('''    set ConversationUI___Cursor=DialogueStart[0]
    call ConversationUI___BeginPage()
''', '''    set ConversationUI___Cursor=DialogueStart[Dlg_Desde]
    call ConversationUI___BeginPage()
''')
cambia('    elseif ConversationUI___Page + 1 < DIALOGUE_COUNT then\n',
       '    elseif ConversationUI___Page + 1 < Dlg_Hasta then\n')
cambia('''function Dlg_Abrir takes nothing returns nothing
    call DestroyTimer(GetExpiredTimer())
    call ConversationOpen()
''', f'''function Dlg_Abrir takes nothing returns nothing
    call DestroyTimer(GetExpiredTimer())
    // v24j: el del escenario elegido.
    set Dlg_Desde = IMinBJ(2, IMaxBJ(0, Esc_Elegido)) * {POR_ESC}
    set Dlg_Hasta = Dlg_Desde + {POR_ESC}
    call ConversationOpen()
''')
assert U('DIALOGUE_COUNT = 42') in src and 3 * POR_ESC == 42

# --- Raza por escenario ---
cambia('''function Raza_Nombre takes nothing returns string
''', '''// v24j: raza de cada escenario: Swamped Temple nagas (5), la Ciudadela peruanos (6), Gold Port humanos (0).
function Raza_DeEsc takes integer e returns integer
    if e == 0 then
        return 5
    elseif e == 1 then
        return 6
    endif
    return 0
endfunction

function Raza_Nombre takes nothing returns string
''')
cambia('''    // v23j: una raza por partida.
    set Raza = GetRandomInt(0, 4)
''', '''    // v23j: una raza por partida; v24j: la del escenario (Title_Partida la vuelve a fijar tras la votación).
    set Raza = Raza_DeEsc(Esc_Elegido)
''')
cambia('''    local integer e = Esc_Elegido
    // v24c: puntos de oleada, tienda, munición, límites e inicio del escenario elegido.
''', '''    local integer e = Esc_Elegido
    // v24j: la raza del escenario elegido.
    set Raza = Raza_DeEsc(Esc_Elegido)
    // v24c: puntos de oleada, tienda, munición, límites e inicio del escenario elegido.
''')
cambia('d >= 0 and d < 5 * 256 and', 'd >= 0 and d < 7 * 256 and', 3)

r5, r6 = razas['razas']['5'], razas['razas']['6']
assert r6['mascara'] == (1 << 2) | (1 << 4) | (1 << 5) | (1 << 7) == 180
cambia('''    elseif Raza == 3 then
        return "Orcos"
    endif
''', f'''    elseif Raza == 3 then
        return "Orcos"
    elseif Raza == 5 then
        return "{r5['nombre']}"
    elseif Raza == 6 then
        return "{r6['nombre']}"
    endif
''')
cambia('''    elseif Raza == 3 then
        return "Los Curanderos"
    endif
''', f'''    elseif Raza == 3 then
        return "Los Curanderos"
    elseif Raza == 5 then
        return "{r5['plural4']}"
    elseif Raza == 6 then
        return "{r6['plural4']}"
    endif
''')
cambia('''    elseif Raza == 4 then
        set m = 996
    endif
''', f'''    elseif Raza == 4 then
        set m = 996
    elseif Raza == 5 then
        set m = {r5['mascara']}
    elseif Raza == 6 then
        set m = {r6['mascara']}
    endif
''')

# Barras: las nagas con su altura; los peruanos, las de su tipo de pattack (Sup_Barra).
i = src.index('function Raza_Barras takes nothing returns nothing\n')
assert src.index('function Sup_Barra takes integer id returns real\n') < i
f = src.index('endfunction\n', i)
barras = ''.join(f"    call SaveReal(Barras_HT, 1, '{rid}', {float(v)})\n" for rid, v in razas['barras'].items())
assert len(razas['barras']) == 29 and all(rid[2] == '5' for rid in razas['barras'])
barras += '    // v24j: los peruanos, como su tipo de pattack.\n' + ''.join(
    f"    call SaveReal(Barras_HT, 1, '{rid}', Sup_Barra('{slot}'))\n" for rid, slot in razas['copias'])
assert len(razas['copias']) == 29
src = src[:f] + U(barras) + src[f:]

# Círculo de impacto (v23j): selección del tipo y colisión de su ranura; los peruanos, los de su ranura.
reg = dict((a, (b, c)) for a, b, c in re.findall(
    r"call s__UnitHitShape_register\('(\w{4})' , ([\d.]+) , ([\d.]+)\)", src))
nuevos = ''.join(f"        call s__UnitHitShape_register('{rid}' , {sel} , {reg[slot][1]})\n"
                 for rid, (sel, slot) in razas['golpe'].items())
nuevos += ''.join(f"        call s__UnitHitShape_register('{rid}' , {reg[slot][0]} , {reg[slot][1]})\n"
                  for rid, slot in razas['copias'])
assert len(razas['golpe']) == 29
ult = "        call s__UnitHitShape_register('zj49' , "
i = src.index(ult)
f = src.index('\n', i) + 1
src = src[:f] + '        // v24j: nagas y peruanos.\n' + nuevos + src[f:]

# IA de las razas: carrera, salto y prisa, también 5 y 6.
cambia('''    // v23j: las cinco razas: carrera en élites, salto en jefes, prisa con poca vida en los tipos 6, 8 y 9.
    set k = 0
    loop
        exitwhen k > 49
''', '''    // v23j: las cinco razas: carrera en élites, salto en jefes, prisa con poca vida en los tipos 6, 8 y 9.
    // v24j: y las nagas (5) y los peruanos (6).
    set k = 0
    loop
        exitwhen k > 69
''')

# Presentación del jefe: medidas de las razas 5 y 6 (N = tipo + 1; 1 = la élite del tipo 0).
PATTACK = {2: (1.2209, -20.7, 709.8), 3: (0.9364, 33.3, 695.8), 4: (0.8451, -16.1, 711.1), 5: (0.7440, 62.0, 604.0),
           6: (0.5378, 3.8, 708.7), 7: (0.5663, 27.0, 529.8), 8: (1.8365, -25.5, 718.0), 9: (0.8678, -23.0, 711.1),
           10: (0.4873, 1.4, 683.9)}
med = {5: {k + 1: (medidas[f'5{k}']['escala'], medidas[f'5{k}']['ox'], medidas[f'5{k}']['oy']) for k in range(10)},
       6: {1: (medidas['60']['escala'], medidas['60']['ox'], medidas['60']['oy']), **PATTACK}}
txt = ''
for r in (5, 6):
    txt += f'    elseif JefePres_Raza == {r} then\n'
    for n in range(1, 11):
        e, ox, oy = med[r][n]
        txt += (f'        set JefePres_Escala[{n}] = {e:.4f}\n        set JefePres_OX[{n}] = {ox:.1f}\n'
                f'        set JefePres_OY[{n}] = {oy:.1f}\n')
i = src.index('function JefePres_Medidas takes nothing returns nothing\n')
f = src.index('endfunction\n', i)
cuerpo = src[i:f]
assert cuerpo.count('    elseif JefePres_Raza == 4 then\n') == 1 and cuerpo.endswith('    endif\n')
src = src[:f - len('    endif\n')] + txt + src[f - len('    endif\n'):]

# Precarga: las tres razas de los escenarios.
cambia('''function Precarga_Todo takes nothing returns nothing
    local integer i = 1
''', '''function Precarga_Todo takes nothing returns nothing
    local integer i = 1
    local integer e = 0
''')
cambia('''    // Tipos de las oleadas: normales, élites y jefes.
    set i = 0
    loop
        exitwhen i > 9
        call RemoveUnit(CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), DevWave_TipoN(i), x, y, 0.))
        call RemoveUnit(CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'ze00' + Raza * 256 + i, x, y, 0.))
        if i >= 2 then
            call RemoveUnit(CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), DevJefe_Tipo(i), x, y, 0.))
        endif
        set i = i + 1
    endloop
    call RemoveUnit(CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), DevJefe_Tipo(10), x, y, 0.))
''', '''    // Tipos de las oleadas: normales, élites y jefes. v24j: de las tres razas de los escenarios.
    loop
        exitwhen e > 2
        set Raza = Raza_DeEsc(e)
        set i = 0
        loop
            exitwhen i > 9
            call RemoveUnit(CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), DevWave_TipoN(i), x, y, 0.))
            call RemoveUnit(CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'ze00' + Raza * 256 + i, x, y, 0.))
            if i >= 2 then
                call RemoveUnit(CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), DevJefe_Tipo(i), x, y, 0.))
            endif
            set i = i + 1
        endloop
        call RemoveUnit(CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), DevJefe_Tipo(10), x, y, 0.))
        set e = e + 1
    endloop
    set Raza = Raza_DeEsc(Esc_Elegido)
''')
cambia('''    // v23j: los de la raza de la partida.
    set i = 1
    loop
        exitwhen i > 9
        call RemoveUnit(JefePres_Dummy('uidb', 'YN00' + Raza * 256 + i, 100., 100., 300., 270.))
        call RemoveUnit(CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'yp00' + Raza * 256 + i, x, y, 0.))
        call RemoveUnit(CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'yk00' + Raza * 256 + i, x, y, 0.))
        call RemoveUnit(CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'yi00' + Raza * 256 + i, x, y, 0.))
        set i = i + 1
    endloop
''', '''    // v23j: los de la raza de la partida. v24j: de las tres razas, también la élite-jefe (0).
    set e = 0
    loop
        exitwhen e > 2
        set Raza = Raza_DeEsc(e)
        set i = 0
        loop
            exitwhen i > 9
            call RemoveUnit(JefePres_Dummy('uidb', 'YN00' + Raza * 256 + i, 100., 100., 300., 270.))
            call RemoveUnit(CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'yp00' + Raza * 256 + i, x, y, 0.))
            call RemoveUnit(CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'yk00' + Raza * 256 + i, x, y, 0.))
            call RemoveUnit(CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'yi00' + Raza * 256 + i, x, y, 0.))
            set i = i + 1
        endloop
        set e = e + 1
    endloop
    set Raza = Raza_DeEsc(Esc_Elegido)
''')
assert U('set Raza = GetRandomInt') not in src

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v24j:', len(cargas), 'bloques de diálogo; razas 5 y 6; máscaras', r5['mascara'], r6['mascara'])
