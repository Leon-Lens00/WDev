#!/usr/bin/env python3
"""v28l (30/11/2026), sobre v28k. Leon: "llevas como se hizo los portraits que están en el apartado de selección de hero,
cairne y Tauren tiene su portrait con animación stand y hablar, necesitamos eso para Iván y Phoenix, esos portrait están
ajustados para que no sobresalgan del cuadro".
- Retratos de Ivan y del Fénix (RetratoIvan.mdx, RetratoFenix.mdx, retrato_v28l.cjs) con reposo (secuencia 0) y habla
  (secuencia 1), como Cairne. Hero_Idle los vuelve a reposo; Hero_Say pone habla en el de la celda elegida.
- Voces del Fénix en la selección (9-11; Ivan ya tenía 6-8): PhoenixWhat1, PhoenixYes3, PhoenixYes1 (War3xlocal.mpq,
  duración medida de los wav). Hero_StopVoices llega hasta 11.
Uso: v28l.py ENTRADA_V28K.j SALIDA.j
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


def cambia_en(nombre, viejo, nuevo, veces=1):
    global src
    f = funcion(nombre)
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(f) == 1 and f.count(viejo) == veces, (nombre, f.count(viejo), viejo[:120])
    src = src.replace(f, f.replace(viejo, nuevo))


assert 'PhoenixWhat1' not in src
cambia_en('UI_Sounds', '''    call Hero_NewVoice(8, "Units\\\\Human\\\\Kael\\\\KaelYes1.wav", 915)
''', '''    call Hero_NewVoice(8, "Units\\\\Human\\\\Kael\\\\KaelYes1.wav", 915)
    // v28l: Fénix (duración medida de los wav de War3xlocal.mpq).
    call Hero_NewVoice(9, "Units\\\\Human\\\\Phoenix\\\\PhoenixWhat1.wav", 3065)
    call Hero_NewVoice(10, "Units\\\\Human\\\\Phoenix\\\\PhoenixYes3.wav", 2299)
    call Hero_NewVoice(11, "Units\\\\Human\\\\Phoenix\\\\PhoenixYes1.wav", 1553)
''')
cambia_en('Hero_StopVoices', '        exitwhen i > 8\n', '        exitwhen i > 11\n')
cambia_en('Hero_Idle', '''    call SetUnitAnimationByIndex(Hero_Cairne, 0)
''', '''    call SetUnitAnimationByIndex(Hero_Cairne, 0)
    // v28l: retratos animados de Ivan y el Fénix (0 reposo, 1 habla).
    call SetUnitAnimationByIndex(Hero_Ret[2], 0)
    call SetUnitAnimationByIndex(Hero_Ret[3], 0)
''')
cambia_en('Hero_Say', '''        else
            call SetUnitAnimationByIndex(Hero_Cairne, 1)
        endif
''', '''        elseif Hero_Choice[p] == 1 then
            call SetUnitAnimationByIndex(Hero_Cairne, 1)
        elseif Hero_Choice[p] == 2 or Hero_Choice[p] == 3 then
            call SetUnitAnimationByIndex(Hero_Ret[Hero_Choice[p]], 1)
        endif
''')
assert src.index(U('function Ret_Crear')) < src.index(U('function Hero_Idle')) or 'unit array Hero_Ret' in src
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v28l: j listo')
