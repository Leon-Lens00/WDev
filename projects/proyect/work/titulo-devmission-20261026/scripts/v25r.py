#!/usr/bin/env python3
"""v25r (26/11/2026), sobre v25q: raza 7, demonios de Village Protectors (plan devmission-village-protectors.md).

Leon aprobó el reparto de las 10 tandas (común nuevo, élite y jefe de VP por tanda). Objetos: objetos_v25r.py;
presentación de los jefes: jefe_pres_v25r.py. Aquí, como v24j.py para las nagas:
- Rangos de RazaE_K/RazaC_K/RazaJ_K hasta 8 × 256; nombre, plural del tipo 4 y máscara de distancia de la raza 7.
- Común, élite y jefe tienen su propio ataque: máscaras de distancia de élites y jefes (Raza_DistanciaE/J; en las
  demás razas, la del tipo) y su perfil de IA al crear élites y jefes (DevWave_PerfilE/J).
- Barras, círculo de impacto (colisión de la ranura), IA de carrera/salto/prisa y medidas de la presentación.
El escenario de VP (cuarto) se conecta cuando Leon ponga los puntos; de momento ninguna partida normal usa la raza 7.
Uso: v25r.py ENTRADA.j SALIDA.j MEDIDAS_JSON RAZAS_JSON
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
U = lambda s: s.encode('utf-8').decode('latin-1')
r7 = razas['razas']['7']


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:120])
    src = src.replace(viejo, nuevo)


cambia('d >= 0 and d < 7 * 256 and', 'd >= 0 and d < 8 * 256 and', 3)
cambia('''    elseif Raza == 6 then
        return "Peruanos"
    endif
''', f'''    elseif Raza == 6 then
        return "Peruanos"
    elseif Raza == 7 then
        return "{r7['nombre']}"
    endif
''')
cambia('''    elseif Raza == 6 then
        return "Los Negromancers"
    endif
''', f'''    elseif Raza == 6 then
        return "Los Negromancers"
    elseif Raza == 7 then
        return "{r7['plural4']}"
    endif
''')
cambia('''    elseif Raza == 6 then
        set m = 180
    endif
''', f'''    elseif Raza == 6 then
        set m = 180
    elseif Raza == 7 then
        set m = {r7['mascara']}
    endif
''')
# Máscaras de élites y jefes: un bit por tipo, como Raza_Distancia.
i = src.index('function Raza_Distancia takes integer k returns boolean\n')
f = src.index('endfunction\n', i) + len('endfunction\n')
nuevas = ''
for suf, m in (('E', r7['mascaraE']), ('J', r7['mascaraJ'])):
    nuevas += f'''
// v25r: ataque a distancia {'de la élite' if suf == 'E' else 'del jefe'} del tipo k: en los demonios (7) tiene su propio ataque; en las demás razas, el del tipo.
function Raza_Distancia{suf} takes integer k returns boolean
    local integer m = {m}
    local integer i = 0
    if Raza != 7 then
        return Raza_Distancia(k)
    endif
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
'''
src = src[:f] + U(nuevas) + src[f:]
cambia('''    function DevWave_PerfilN takes integer k returns integer
        if Raza_Distancia(k) then
            return AI_PROFILE_RANGED
        endif
        return AI_PROFILE_MELEE
    endfunction
''', '''    function DevWave_PerfilN takes integer k returns integer
        if Raza_Distancia(k) then
            return AI_PROFILE_RANGED
        endif
        return AI_PROFILE_MELEE
    endfunction
    // v25r: perfil de la élite y del jefe del tipo k (el jefe del tipo 0 es su élite).
    function DevWave_PerfilE takes integer k returns integer
        if Raza_DistanciaE(k) then
            return AI_PROFILE_RANGED
        endif
        return AI_PROFILE_MELEE
    endfunction
    function DevWave_PerfilJ takes integer k returns integer
        if k <= 0 then
            return DevWave_PerfilE(0)
        endif
        if Raza_DistanciaJ(k) then
            return AI_PROFILE_RANGED
        endif
        return AI_PROFILE_MELEE
    endfunction
''')
cambia("call WaveAddSlotExByPlayer(w , DevJefe_Id(k) , 1 , false , 1 , 2 , 2 , n - k , true , Player(WAVE_DEFAULT_OWNER_MIN) , DevWave_Perfil[k] , 0 , 0 , 1.)",
       "call WaveAddSlotExByPlayer(w , DevJefe_Id(k) , 1 , false , 1 , 2 , 2 , n - k , true , Player(WAVE_DEFAULT_OWNER_MIN) , DevWave_PerfilJ(k) , 0 , 0 , 1.)")
cambia("'ze00' + Raza * 256 + k , c , false , 9999 , 2 , 17 , - 1 , false , Player(WAVE_DEFAULT_OWNER_MIN) , DevWave_Perfil[k] , 0 , 0 , 1.)",
       "'ze00' + Raza * 256 + k , c , false , 9999 , 2 , 17 , - 1 , false , Player(WAVE_DEFAULT_OWNER_MIN) , DevWave_PerfilE(k) , 0 , 0 , 1.)", 2)
# Barras.
i = src.index('function Raza_Barras takes nothing returns nothing\n')
f = src.index('endfunction\n', i)
assert len(razas['barras']) == 29 and all(rid[2] == '7' for rid in razas['barras'])
src = src[:f] + U('    // v25r: los demonios (7).\n' + ''.join(
    f"    call SaveReal(Barras_HT, 1, '{rid}', {float(v)})\n" for rid, v in razas['barras'].items())) + src[f:]
# Círculo de impacto: selección del aspecto y colisión de su ranura.
reg = dict((a, (b, c)) for a, b, c in re.findall(
    r"call s__UnitHitShape_register\('(\w{4})' , ([\d.]+) , ([\d.]+)\)", src))
ult = "        call s__UnitHitShape_register('zj69' , "
i = src.index(ult)
f = src.index('\n', i) + 1
src = src[:f] + '        // v25r: los demonios.\n' + ''.join(
    f"        call s__UnitHitShape_register('{rid}' , {sel} , {reg[slot][1]})\n"
    for rid, (sel, slot) in razas['golpe'].items()) + src[f:]
cambia('''    // v24j: y las nagas (5) y los peruanos (6).
    set k = 0
    loop
        exitwhen k > 69
''', '''    // v24j: y las nagas (5) y los peruanos (6). v25r: y los demonios (7).
    set k = 0
    loop
        exitwhen k > 79
''')
# Presentación del jefe: medidas de la raza 7 (N = tipo + 1; 1 = la élite del tipo 0).
txt = '    elseif JefePres_Raza == 7 then\n'
for n in range(1, 11):
    m = medidas[f'7{n - 1}']
    txt += (f"        set JefePres_Escala[{n}] = {m['escala']:.4f}\n        set JefePres_OX[{n}] = {m['ox']:.1f}\n"
            f"        set JefePres_OY[{n}] = {m['oy']:.1f}\n")
i = src.index('function JefePres_Medidas takes nothing returns nothing\n')
f = src.index('endfunction\n', i)
cuerpo = src[i:f]
assert cuerpo.count('    elseif JefePres_Raza == 6 then\n') == 1 and cuerpo.endswith('    endif\n')
src = src[:f - len('    endif\n')] + txt + src[f - len('    endif\n'):]
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v25r: raza 7; máscaras', r7['mascara'], r7['mascaraE'], r7['mascaraJ'])
