#!/usr/bin/env python3
"""v23m (24/11/2026): igual que v23l (que no cargaba por el w3u, ver objetos_v23l.py); registros lat\\v23m-.

v23l: volumen, cartas de Mutación Evo por destinatario, élites al 20 % del jefe y bonos sobre la base.

Leon tras v23k: "hace falta subir mas el volumen de los audios, bajar un 10% a la musica y 35% a los rayos"; "mejorar
la arquitectura de los resultados ... que muestre lo que es a Boss elite y normales"; "la vida de los elites baja a 20%
de boss"; "las bonificaciones de vida ... deben ir en base a la vida base, no una bonificacion que se aumente junto a
otra"; "los ataques tambien reducir y verificar su amplificacion" (elegido: daño de élite como su vida, 0,20 / 0,35).

- Voces de los peruchos a volumen 127 (y −11 LUFS en peruchos_v23l.py).
- Músicas de oleada niveladas (musica_v23l.py): todas a volumen 58 (= 64 × 0,9); antes 48-64 según el tema.
- Truenos de la tormenta (los rayos del cielo) 95 → 62 (−35 %).
- Resultado de Mutación Evo: debajo del nombre de cada mutación, a quién afecta (jefe, élites, comunes, todos...).
- Élites: vida extra hasta el 20 % del jefe de la ronda (antes 35 %); daño base de élite para los bonos 1,5 → 1,5 ×
  0,20 / 0,35 del común (el w3u baja igual en objetos_v23l.py).
- Vida: cada bono se calcula sobre la vida base de la unidad (la que tiene al salir: w3u, jugadores y vida de élite),
  guardada la primera vez en Bono_HT. Antes Super élite multiplicaba la vida y Mutación Evo sumaba sobre esa vida ya
  multiplicada; los comunes recibían sus mutaciones sobre la vida doble (2 f + 1, ahora f + 1).
  El daño ya se sumaba sobre el daño base del tipo (Sup_Base / Mut_DanoBase): sin cambio.
- Prueba: cada élite y jefe que sale anota vida base y vida final en el registro de bolsas.
Uso: v23l.py ENTRADA.j SALIDA.j [prueba]
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
prueba = len(sys.argv) > 3 and sys.argv[3] == 'prueba'
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')
F_ELITE = 0.20 / 0.35


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:120])
    src = src.replace(viejo, nuevo)


# --- volumen ---
cambia('    call SetSoundVolume(Peru_H[i], 120)\n', '    call SetSoundVolume(Peru_H[i], 127)\n')
for i, v in enumerate((63, 64, 64, 48, 59, 64, 64, 64, 64, 64), 1):
    cambia(f'    call SetSoundVolume(Ronda_Tema[{i}], {v})\n',
           f'    call SetSoundVolume(Ronda_Tema[{i}], 58)\n' if i > 1 else
           '    // v23l: temas nivelados (musica_v23l.py) y un 10 % más bajos: todos a 58 (antes 48-64).\n'
           f'    call SetSoundVolume(Ronda_Tema[{i}], 58)\n')
cambia('''            call SetSoundVolume(s, 95)
            call SetSoundPitch(s, GetRandomReal(0.9, 1.1))
''', '''            // v23l: truenos un 35 % más bajos (95 → 62).
            call SetSoundVolume(s, 62)
            call SetSoundPitch(s, GetRandomReal(0.9, 1.1))
''')

# --- a quién afecta cada mutación ---
JEFE, ELJ, ELI, COM, TODOS, OLEADA = ('|cffff6060Jefe|r', '|cffffa040Élites y jefe|r', '|cffffa040Élites|r',
                                      '|cff80ff80Comunes|r', '|cff80d0ffTodos|r', '|cff80d0ffToda la oleada|r')
PARA = {0: JEFE, 1: JEFE, 2: JEFE, 3: JEFE, 4: ELI, 5: COM, 6: ELJ, 7: ELJ, 8: TODOS, 9: TODOS,
        10: '|cff80d0ffLos 3 tipos más viejos|r', 11: OLEADA, 12: OLEADA, 13: ELJ, 14: '|cff80d0ffLos de distancia|r',
        15: '|cff80d0ffUn tipo|r', 16: OLEADA, 17: TODOS, 136: TODOS, 137: TODOS, 138: TODOS,
        139: '|cff80d0ffCuerpo a cuerpo|r', 140: TODOS, 141: TODOS, 148: ELJ, 149: ELJ}
for x in (130, 131, 132, 142, 143, 144, 145, 146, 147):
    PARA[x] = JEFE
for x in (133, 134, 135):
    PARA[x] = ELJ
assert sorted(PARA) == list(range(18)) + list(range(130, 150))
ramas = ''.join(f'    {"if" if n == 0 else "elseif"} x == {x} then\n        return "{PARA[x]}"\n'
                for n, x in enumerate(sorted(PARA)))
assert ramas.count('elseif') <= 90
cambia('''function Mut_GanaDes takes integer k returns string
    local string s = ""
    // v23g: cada descripción con el nombre de su mutación delante.
    if Cua_Gana[k] >= 0 then
        set s = "|cffffcc00" + Cua_Nom[Cua_Gana[k]] + "|r|n" + Cua_Des[Cua_Gana[k]]
    endif
    if Cua_Gana[3 + k] >= 0 then
        set s = s + "|n|n|cffffcc00" + Cua_Nom[Cua_Gana[3 + k]] + "|r|n" + Cua_Des[Cua_Gana[3 + k]]
    endif
''', f'''// v23l: a quién afecta la mutación x (renglón de color debajo de su nombre en el resultado).
function Mut_Para takes integer x returns string
{ramas}    endif
    return ""
endfunction

function Mut_GanaDes takes integer k returns string
    local string s = ""
    // v23g: cada descripción con el nombre de su mutación delante. v23l: y debajo, a quién afecta.
    if Cua_Gana[k] >= 0 then
        set s = "|cffffcc00" + Cua_Nom[Cua_Gana[k]] + "|r|n" + Mut_Para(Cua_Gana[k]) + "|n" + Cua_Des[Cua_Gana[k]]
    endif
    if Cua_Gana[3 + k] >= 0 then
        set s = s + "|n|n|cffffcc00" + Cua_Nom[Cua_Gana[3 + k]] + "|r|n" + Mut_Para(Cua_Gana[3 + k]) + "|n" + Cua_Des[Cua_Gana[3 + k]]
    endif
''')

# --- élites al 20 % del jefe ---
cambia('''        set n=R2I(( 0.35 * ( 400. + 1200. * Ronda_Numero ) - 320. ) / 10. + 0.5)
''', '''        // v23l: 20 % del jefe (Leon); con la base 320 del w3u, desde la ronda 1 (400 de 1600).
        set n=R2I(( 0.20 * ( 400. + 1200. * Ronda_Numero ) - 320. ) / 10. + 0.5)
''')
cambia('''        return 1.5 * Sup_Base(Sup_Comun(RazaE_K(id)))
''', f'''        // v23l: daño de élite como su vida (× 0,20 / 0,35; objetos_v23l.py).
        return {1.5 * F_ELITE:.4f} * Sup_Base(Sup_Comun(RazaE_K(id)))
''')

# --- bonos de vida sobre la base ---
cambia('hashtable DevFuego_HT= InitHashtable()\n', '''hashtable DevFuego_HT= InitHashtable()
// v23l: vida base de cada unidad de oleada (la de antes del primer bono).
hashtable Bono_HT= InitHashtable()
''')
cambia('''// v18d: da a la élite u las mejoras vigentes (Sup_Act)''', '''// v23l: vida base de u: la máxima la primera vez que se pide (antes de cualquier bono); los bonos de vida se calculan
// sobre ella y se suman, sin multiplicarse entre sí.
function Bono_Base takes unit u returns real
    local integer h = GetHandleId(u)
    if not HaveSavedReal(Bono_HT, h, 0) then
        call SaveReal(Bono_HT, h, 0, GetUnitState(u, UNIT_STATE_MAX_LIFE))
    endif
    return LoadReal(Bono_HT, h, 0)
endfunction

// v18d: da a la élite u las mejoras vigentes (Sup_Act)''')
cambia('''    set hp = GetUnitState(u, UNIT_STATE_MAX_LIFE)
    set vida = GetWidgetLife(u)
    set v = R2I(hp * (Sup_M[i] - 1.) + 0.5)
''', '''    set hp = GetUnitState(u, UNIT_STATE_MAX_LIFE)
    set vida = GetWidgetLife(u)
    // v23l: sobre la vida base, no sobre la que ya trae bonos.
    set v = R2I(Bono_Base(u) * (Sup_M[i] - 1.) + 0.5)
''')
cambia('''// v18x: Mutación Evo. Suma f × vida máxima (BonusMod) y deja la vida llena (la unidad acaba de salir).
function Mut_Vida takes unit u, real f returns nothing
    if f > 0. then
        call BM_VidaMax(u, R2I(GetUnitState(u, UNIT_STATE_MAX_LIFE) * f + 0.5))
''', '''// v23l: al morir o retirarse, fuera su base (el id del handle se reutiliza).
function Bono_Muere takes nothing returns nothing
    call FlushChildHashtable(Bono_HT, GetHandleId(GetWaveEventUnit()))
endfunction

// v18x: Mutación Evo. Suma f × vida máxima (BonusMod) y deja la vida llena (la unidad acaba de salir).
// v23l: f × vida base (Bono_Base), no la máxima que ya trae Super élite.
function Mut_Vida takes unit u, real f returns nothing
    if f > 0. then
        call BM_VidaMax(u, R2I(Bono_Base(u) * f + 0.5))
''')
cambia('''    // v23h: los comunes, el doble de vida; sus mutaciones de vida sobre esa vida doble.
    if g == 2 then
        set f = 2. * f + 1.
    endif
''', '''    // v23h: los comunes, el doble de vida. v23l: sus mutaciones sobre la vida base, no sobre la doble (antes 2 f + 1).
    if g == 2 then
        set f = f + 1.
    endif
''')
cambia('    call RegisterWaveDeathEvent(function Peru_Muere)\n', '''    call RegisterWaveDeathEvent(function Peru_Muere)
    // v23l: vida base de los bonos.
    call RegisterWaveDeathEvent(function Bono_Muere)
''')

if prueba:
    n = src.count('lat\\\\v23k-')
    assert n > 0
    cambia('lat\\\\v23k-', 'lat\\\\v23m-', n)
    if 'v23k-don.txt' in src:
        cambia('v23k-don.txt', 'v23m-don.txt', src.count('v23k-don.txt'))
    # Élites y jefes: vida base y final al salir (después de todos los bonos de salida).
    cambia('''    call Mut_Velocidad(u, v)
    set u = null
endfunction
''', '''    call Mut_Velocidad(u, v)
    if g < 2 then
        set Bono_Ult = u
        set Bono_UltG = g
        call ExecuteFunc("Bono_Anotar")
    endif
    set u = null
endfunction
''')
    cambia('hashtable Bono_HT= InitHashtable()\n', 'hashtable Bono_HT= InitHashtable()\nunit Bono_Ult= null\ninteger Bono_UltG= 0\n')
    cambia('// v23k-prueba: cada voz de los peruchos que suena.\n', '''// v23l-prueba: vida base y final de cada élite y jefe al salir.
function Bono_Anotar takes nothing returns nothing
    local string t = "elite"
    if Bono_UltG == 0 then
        set t = "jefe"
    endif
    call Bolsa_Anotar("vida " + t + " ronda " + I2S(Ronda_Numero) + " base " + I2S(R2I(Bono_Base(Bono_Ult))) + " final " + I2S(R2I(GetUnitState(Bono_Ult, UNIT_STATE_MAX_LIFE))))
endfunction

// v23k-prueba: cada voz de los peruchos que suena.
''')

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v23m', 'prueba' if prueba else 'normal')
