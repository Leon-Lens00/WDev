#!/usr/bin/env python3
"""v32r (06/12/2026), sobre v32q: élites y jefes propios por tipo (objetos_v32r.py) en la Arena de Grom (raza 3) y la
arena marina (raza 1), élite 0 de VP (diablillo) y jefe 7 de Gold Port (Caballero dragón).

Leon: "con encajar me referia al terreno pero en unidades u oleadas, aplicale las que vendria mejor a cada terreno".
Sólo datos por fila del nuevo modelo: alto de la barra (Raza_Barras), círculo de impacto (UnitHitShape), escala de la
interfaz (Hud_EscTipo) y altura de vuelo (Vol_Altura: las harpías élite/jefe de Grom y el murciélago élite marino
vuelan; la élite y el jefe 5 marinos dejan de volar). Los jefes 0 (zj10, zj30) no salen en ninguna wave y no tienen
barra ni círculo. El tipo de ataque de cada fila es el del común: las máscaras de distancia no cambian.
Uso: v32r.py ENTRADA.j SALIDA.j RAZAS_JSON
"""
import json
import re
import sys

src = open(sys.argv[1], encoding='latin-1').read()
RZ = json.load(open(sys.argv[3]))
assert '\r\n' not in src
ESC, BAR, GOL, VUE, SIN = RZ['escalas'], RZ['barras'], RZ['golpe'], RZ['vuelo'], set(RZ['sin_vuelo'])
SIN_BARRA = {'zj10', 'zj30'}
assert len(ESC) == 42 and set(VUE) | SIN == set(ESC) and not set(VUE) & SIN


def cuerpo(cab):
    i = src.index(cab)
    return i, src.index('\nendfunction\n', i) + 1


def sub1(t, patron, nuevo, rid):
    t, n = re.subn(patron, nuevo, t)
    assert n == 1, (rid, n, patron)
    return t


# Raza_Barras y UnitHitShape: una línea por fila.
i, j = cuerpo('function Raza_Barras takes nothing returns nothing\n')
t = src[i:j]
for rid in sorted(ESC):
    if rid in SIN_BARRA:
        assert f"'{rid}'" not in t
        continue
    t = sub1(t, r"(call SaveReal\(Barras_HT, 1, '%s', )[\d.]+\)" % rid, rf'\g<1>{float(BAR[rid])})', rid)
src = src[:i] + t + src[j:]
for rid in sorted(ESC):
    if rid in SIN_BARRA:
        assert f"s__UnitHitShape_register('{rid}'" not in src
        continue
    src = sub1(src, r"(call s__UnitHitShape_register\('%s' , )[\d.]+( , [\d.]+\))" % rid,
               rf'\g<1>{GOL[rid]}\g<2>', rid)

# Hud_EscTipo: escala de cada fila (todas ya tenían la suya, distinta de 1).
i, j = cuerpo('function Hud_EscTipo takes nothing returns nothing\n')
t = src[i:j]
for rid in sorted(ESC):
    assert abs(ESC[rid] - 1) > 1e-6, rid
    t = sub1(t, r"(    call SaveReal\(UI_HT, 3, '%s', )[\d.]+\)" % rid, rf'\g<1>{round(ESC[rid], 3)})', rid)
src = src[:i] + t + src[j:]
assert len(re.findall(r"SaveReal\(UI_HT, 3, '(?:%s)'" % '|'.join(ESC), src)) == 42

# Vol_Altura: fuera las filas que cambian, luego las que vuelan.
i, j = cuerpo('function Vol_Altura takes integer id returns real\n')
t = src[i:j]
quitadas = []
for rid in sorted(ESC):
    t, n = re.subn(r"    elseif id == '%s' then\n        return [\d.]+\n" % rid, '', t)
    assert n <= 1
    if n:
        quitadas.append(rid)
assert not re.search(r"if id == '(?:%s)'" % '|'.join(ESC), t), 'una fila cambiada abre el if'
assert sorted(quitadas) == ['ze15', 'ze35', 'zj15', 'zj35'], quitadas
assert t.count("    endif\n    return 0.\n") == 1
t = t.replace("    endif\n    return 0.\n",
              '    // v32r: élites y jefes voladores nuevos (harpías de Grom, murciélago marino).\n'
              .encode('utf-8').decode('latin-1')
              + ''.join(f"    elseif id == '{rid}' then\n        return {h}.\n" for rid, h in sorted(VUE.items()))
              + "    endif\n    return 0.\n")
src = src[:i] + t + src[j:]

open(sys.argv[2], 'w', encoding='latin-1', newline='').write(src)
print('v32r ok')
