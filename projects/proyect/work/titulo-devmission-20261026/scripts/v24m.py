#!/usr/bin/env python3
"""v24m (25/11/2026), sobre v24l: lo que vio Leon al jugar v24l (docs/planes/devmission-v24m.md).

- Mejoras del héroe: las dos manos del descanso se reparten a la vez; al elegir en la primera, la segunda podía
  ofrecer el nivel 2 de la carta recién tomada. Al abrir un paso, una carta de la baraja del héroe con más nivel que
  la más baja disponible se cambia por otra del nivel más bajo (Her_AlDia). Armas se reparte de nuevo tras cada
  elección y las mutaciones suben al final de la votación: ahí no pasa.
- Vitalidad: +25/35/50/70/90 de vida por calidad (antes 150/220/320/450/600; vida base 90).
- Al ganar una oleada: +1 elección de Armas y un pull "Victoria" de mejoras del héroe.
- Resultado de Mutación Evo: vuelve la mutación sorpresa (icono y descripción), marcada "Sorpresa".
- Sonidos del diálogo del vídeo nuevo de Leon (sonidos_dialogo_v24m.py): duraciones 605 y 400 ms.
Uso: v24m.py ENTRADA.j SALIDA.j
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


# ---------------------------------------------------------------- 1. nivel de las cartas del héroe
cambia('''// v22u: ¿x es una mutación?''', '''// v24m: ¿x sale de la baraja del héroe (Her_Pool, con las cartas del dash)?
function Her_DePool takes integer x returns boolean
    local integer c = 0
    if x == 25 or x == 78 or x == 79 then
        return true
    endif
    loop
        exitwhen c > 15
        if Her_Pool[c] == x then
            return true
        endif
        set c = c + 1
    endloop
    return false
endfunction

// v24m: nivel más bajo entre las cartas de la baraja del héroe que p aún puede tomar (99 si ninguna).
function Her_MinNivel takes integer p returns integer
    local integer m = 99
    local integer c = 0
    local integer x
    loop
        exitwhen c > 15
        set x = Her_Pool[c]
        if x == 24 then
            if Car_Disp(p, 24, -1) then
                set m = IMinBJ(m, Car_Nivel(p, 24, -1))
            endif
            set x = 25
        endif
        if x != 81 and Car_Disp(p, x, -1) then
            set m = IMinBJ(m, Car_Nivel(p, x, -1))
        endif
        set c = c + 1
    endloop
    return m
endfunction

// v22u: ¿x es una mutación?''')

cambia('''        elseif not Car_Disp(p, x, Her_Tipo[k + i]) then
            // v22r: carta que llegó al máximo después de repartirse.
            set mal = true
        endif''', '''        elseif not Car_Disp(p, x, Her_Tipo[k + i]) then
            // v22r: carta que llegó al máximo después de repartirse.
            set mal = true
        elseif Her_DePool(x) and Car_Nivel(p, x, -1) > Her_MinNivel(p) then
            // v24m: repartida antes de subir de nivel (la otra mano del descanso): su nivel siguiente espera a que
            // queden pocas del nivel más bajo.
            set mal = true
        endif''')

cambia('''            else
                set x = Car_Heroe(p, k, 4)
                set Cua_HCand[k + i] = x
                set Her_Tipo[k + i] = Arm_TipoAzar(p, x)
                if minq >= 0 then''', '''            else
                // v24m: sin repetir ninguna de las 5 de la mano.
                set x = Car_Heroe(p, k, 5)
                set Cua_HCand[k + i] = x
                set Her_Tipo[k + i] = Arm_TipoAzar(p, x)
                if minq >= 0 then''')

# ---------------------------------------------------------------- 2. Vitalidad
cambia('''    set Her_Tabla[105] = 150
    set Her_Tabla[106] = 220
    set Her_Tabla[107] = 320
    set Her_Tabla[108] = 450
    set Her_Tabla[109] = 600
''', '''    // v24m: Vitalidad 25-90 (antes 150-600; Leon: +320 con 90 de vida base era demasiado).
    set Her_Tabla[105] = 25
    set Her_Tabla[106] = 35
    set Her_Tabla[107] = 50
    set Her_Tabla[108] = 70
    set Her_Tabla[109] = 90
''')

# ---------------------------------------------------------------- 3. pulls por ganar la oleada
cambia('''            set ArmC_Total[p] = ArmC_Quedan[p]
''', '''            // v24m: +1 por ganar la oleada.
            set ArmC_Quedan[p] = ArmC_Quedan[p] + 1
            set ArmC_Total[p] = ArmC_Quedan[p]
''')

cambia('''                set Her_ExMin[p * 8 + Her_Extra[p]] = ln[j]
                set Her_Extra[p] = Her_Extra[p] + 1
                set j = j + 1
            endloop
''', '''                set Her_ExMin[p * 8 + Her_Extra[p]] = ln[j]
                set Her_Extra[p] = Her_Extra[p] + 1
                set j = j + 1
            endloop
            // v24m: pull de mejoras del héroe por ganar la oleada.
            if Her_Extra[p] < 5 then
                set Her_ExMin[p * 8 + Her_Extra[p]] = 0
                set Her_ExTipo[p * 8 + Her_Extra[p]] = 8
                call Her_CartasExtra(p, p * 50 + (2 + Her_Extra[p]) * 5, 0)
                call Rara_Poner(p, p * 50 + (2 + Her_Extra[p]) * 5, 0)
                set Her_Extra[p] = Her_Extra[p] + 1
            endif
''')

cambia('''        return "Mejora del héroe (guardada)"
''', '''        return "Mejora del héroe (guardada)"
    elseif x == 8 then
        return "Victoria"
''')

# ---------------------------------------------------------------- 4. sorpresa en el resultado
cambia('''    if Cua_Gana[3 + k] >= 0 and not Cua_MuestraOn then
        set s = s + "|n|n" + Mut_TierCol(''', '''    // v24m: la sorpresa también en el resultado (v24l la ocultaba), marcada.
    if Cua_Gana[3 + k] >= 0 then
        set s = s + "|n|n|cffffcc00Sorpresa|r · " + Mut_TierCol(''')
cambia('''shown and Cua_Gana[3 + k] >= 0 and not Cua_MuestraOn)''', '''shown and Cua_Gana[3 + k] >= 0)''')
assert U('and not Cua_MuestraOn') not in src

# ---------------------------------------------------------------- 5. sonidos del diálogo
cambia('''call SetSoundDuration(Dlg_SndAbrir, 1021)''', '''call SetSoundDuration(Dlg_SndAbrir, 605)''')
cambia('''call SetSoundDuration(Dlg_SndEscribir, 2000)''', '''call SetSoundDuration(Dlg_SndEscribir, 400)''')

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v24m: niveles del héroe, Vitalidad, pulls de victoria, sorpresa en el resultado, sonidos del diálogo')
