#!/usr/bin/env python3
"""v25j (26/11/2026), sobre el j de v25i: el héroe conserva sus mejoras de cuerpo al revivir sin vidas.

Revisión estática pedida para cerrar el plan de Rush (Rush_HerSubir con el héroe muerto). Fallo encontrado, que viene
de v24l y también afecta al modo normal: sin vidas, Rev_Tic → Game_Volver borra el héroe y Game_Cuerpo crea una
unidad nueva. La vida máxima (Vitalidad y las malditas que la restan), la armadura de Defensa, la regeneración (BonusMod
tipo 2) y la Evasión iban en la unidad vieja y se perdían. Zancada ya se conservaba (Her_Zancada). Con Reencarnación la
unidad es la misma y no pasaba.
- Se lleva la cuenta por jugador de lo que las mejoras ponen en el cuerpo: Her_CVida, Her_CArm, Her_CReg (Her_Evasion
  ya existía). Se suman donde se aplican: Her_Aplicar (21/105, 28, 36), Her_SubirCarta (21/105, 121, 122) y
  Car_HerAplicar (121, 122).
- Game_Cuerpo, al final, vuelve a poner esas cuentas en la unidad nueva y la deja con la vida llena. En la primera
  aparición las cuentas valen 0; con -pj también se conservan. El controlador sigue a la vida máxima con Ctrl_Vida.
- Lo que Rush_HerSubir aplique con el héroe muerto queda en la cuenta y llega al cuerpo nuevo.
Uso: v25j.py ENTRADA.j SALIDA.j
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


def en_funcion(nombre, viejo, nuevo):
    """Cambia viejo (una sola vez) dentro del cuerpo de la función nombre."""
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    i = src.index('\nfunction ' + nombre + ' takes')
    j = src.index('\nendfunction', i)
    cuerpo = src[i:j]
    assert cuerpo.count(viejo) == 1, (nombre, cuerpo.count(viejo), viejo[:120])
    src = src[:i] + cuerpo.replace(viejo, nuevo) + src[j:]


# --- Globales ---
cambia('boolean Rush_Modo = true\n', '''boolean Rush_Modo = true
// v25j: lo que las mejoras ponen en el cuerpo del héroe, para el cuerpo nuevo al revivir sin vidas.
integer array Her_CVida
integer array Her_CArm
integer array Her_CReg
''')

# --- Cuentas ---
en_funcion('Her_Aplicar', '''        call BM_VidaMax(u, v)
        call SetWidgetLife(u, GetWidgetLife(u) + v)''', '''        call BM_VidaMax(u, v)
        set Her_CVida[p] = Her_CVida[p] + v
        call SetWidgetLife(u, GetWidgetLife(u) + v)''')
en_funcion('Her_Aplicar', '''        call BM_VidaMax(u, - R2I(hp * 0.25 + 0.5))''', '''        call BM_VidaMax(u, - R2I(hp * 0.25 + 0.5))
        set Her_CVida[p] = Her_CVida[p] - R2I(hp * 0.25 + 0.5)''')
en_funcion('Her_Aplicar', '''        call BM_VidaMax(u, - R2I(hp * 0.2 + 0.5))''', '''        call BM_VidaMax(u, - R2I(hp * 0.2 + 0.5))
        set Her_CVida[p] = Her_CVida[p] - R2I(hp * 0.2 + 0.5)''')
en_funcion('Her_SubirCarta', '''            call BM_VidaMax(u, d)''', '''            call BM_VidaMax(u, d)
            set Her_CVida[p] = Her_CVida[p] + d''')
en_funcion('Her_SubirCarta', '''            call BM_Add(u, 2, d)''', '''            call BM_Add(u, 2, d)
            set Her_CReg[p] = Her_CReg[p] + d''')
en_funcion('Her_SubirCarta', '''            call BM_Add(u, 0, d)''', '''            call BM_Add(u, 0, d)
            set Her_CArm[p] = Her_CArm[p] + d''')
en_funcion('Car_HerAplicar', '''            call BM_Add(u, 2, v)''', '''            call BM_Add(u, 2, v)
            set Her_CReg[p] = Her_CReg[p] + v''')
en_funcion('Car_HerAplicar', '''            call BM_Add(u, 0, v)''', '''            call BM_Add(u, 0, v)
            set Her_CArm[p] = Her_CArm[p] + v''')

# --- Cuerpo nuevo ---
cambia('''    call SetPlayerAbilityAvailable(Player(p), 'Aw0A', false)
endfunction''', '''    call SetPlayerAbilityAvailable(Player(p), 'Aw0A', false)
    // v25j: las mejoras de cuerpo pasan a la unidad nueva (al revivir sin vidas y con -pj); 0 en la primera.
    if Her_CVida[p] != 0 then
        call BM_VidaMax(Game_Hero[p], Her_CVida[p])
    endif
    if Her_CArm[p] != 0 then
        call BM_Add(Game_Hero[p], 0, Her_CArm[p])
    endif
    if Her_CReg[p] != 0 then
        call BM_Add(Game_Hero[p], 2, Her_CReg[p])
    endif
    if Her_Evasion[p] >= 5 then
        call UnitAddAbility(Game_Hero[p], 'SpE0' + Her_Evasion[p] / 5 - 1)
        call UnitMakeAbilityPermanent(Game_Hero[p], true, 'SpE0' + Her_Evasion[p] / 5 - 1)
    endif
    call SetWidgetLife(Game_Hero[p], GetUnitState(Game_Hero[p], UNIT_STATE_MAX_LIFE))
endfunction''')

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v25j: mejoras de cuerpo al revivir sin vidas')
