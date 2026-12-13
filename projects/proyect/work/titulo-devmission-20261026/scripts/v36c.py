#!/usr/bin/env python3
"""v36c (11/12/2026), sobre v36b (y v36b-torre). Leon: más variedad en la Torre con los memes de TD Dark Citadel
(objetos_v36c.py).
- Torre (raza 13): variante 'zv'/'zw' también en los tipos 1, 2, 5, 6 y 8 (Raza_Variantes 511); segunda variante
  'zu'/'zy' en los tipos 0, 1, 3, 4, 6 y 7 (Torre_Var2): cada vez que sale la variante, mitad y mitad entre las dos.
- RazaC_K/RazaE_K/Mut_Comun, IA (carrera de élites, prisa con poca vida), precarga, escala del HUD, forma de golpe y
  altura de barra para los 22 objetos nuevos.
Uso: v36c.py IN.j OUT.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v36b:' in src and 'v36c' not in src and len(sys.argv) == 3


def r(a, b, n=1):
    global src
    a = a.encode('utf-8').decode('latin-1')
    b = b.encode('utf-8').decode('latin-1')
    assert src.count(a) == n, (src.count(a), a[:120])
    src = src.replace(a, b)


r('''    elseif Raza == 13 then
        // v32w: Torre AAA.
        return 153''', '''    elseif Raza == 13 then
        // v32w: Torre AAA. v36c: y los memes de Dark Citadel en los tipos 1, 2, 5, 6 y 8.
        return 511''')
r('''// v32v: el común k de la raza actual o su variante, mitad y mitad.
function Raza_ComunId takes integer k returns integer
    if Raza_TieneVar(k) and GetRandomInt(0, 1) == 1 then
        return 'zv00' + Raza_Off(Raza) + k
    endif''', '''// v36c: Torre, segunda variante 'zu'/'zy' (memes de Dark Citadel) de los tipos 0, 1, 3, 4, 6 y 7.
function Torre_Var2 takes integer k returns boolean
    return Raza == 13 and ( k == 0 or k == 1 or k == 3 or k == 4 or k == 6 or k == 7 )
endfunction

// v36c: variante del común c ('zc' r k): la 'zv', o en la Torre mitad y mitad con la 'zu' si la tiene.
function Raza_VarId takes integer c returns integer
    if Torre_Var2(ModuloInteger(c - 'zc00', 256)) and GetRandomInt(0, 1) == 1 then
        return c + ( 'zu00' - 'zc00' )
    endif
    return c + ( 'zv00' - 'zc00' )
endfunction

// v32v: el común k de la raza actual o su variante, mitad y mitad.
function Raza_ComunId takes integer k returns integer
    if Raza_TieneVar(k) and GetRandomInt(0, 1) == 1 then
        return Raza_VarId('zc00' + Raza_Off(Raza) + k)
    endif''')
r('''    if Raza_TieneVar(k) and GetRandomInt(0, 1) == 1 then
        return 'zw00' + Raza_Off(Raza) + k
    endif''', '''    if Raza_TieneVar(k) and GetRandomInt(0, 1) == 1 then
        // v36c: o la 'zy' de la Torre.
        if Torre_Var2(k) and GetRandomInt(0, 1) == 1 then
            return 'zy00' + Raza_Off(Raza) + k
        endif
        return 'zw00' + Raza_Off(Raza) + k
    endif''')
r('''    elseif Raza_KDe(id - 'zw00') >= 0 then
        return Raza_KDe(id - 'zw00')
    endif''', '''    elseif Raza_KDe(id - 'zw00') >= 0 then
        return Raza_KDe(id - 'zw00')
    // v36c: y la segunda variante de la Torre.
    elseif Raza_KDe(id - 'zy00') >= 0 then
        return Raza_KDe(id - 'zy00')
    endif''')
r('''    elseif Raza_KDe(id - 'zv00') >= 0 then
        return Raza_KDe(id - 'zv00')
    endif''', '''    elseif Raza_KDe(id - 'zv00') >= 0 then
        return Raza_KDe(id - 'zv00')
    // v36c: y la segunda variante de la Torre.
    elseif Raza_KDe(id - 'zu00') >= 0 then
        return Raza_KDe(id - 'zu00')
    endif''')
r("DevWave_Tipo[k] + ( 'zv00' - 'zc00' )", "Raza_VarId(DevWave_Tipo[k])", 4)
r("if id == DevWave_TipoN(k) or id == DevWave_TipoN(k) + ( 'zv00' - 'zc00' ) or",
  "if id == DevWave_TipoN(k) or id == DevWave_TipoN(k) + ( 'zv00' - 'zc00' ) or id == DevWave_TipoN(k) + ( 'zu00' - 'zc00' ) or")
r('''        call WaveAIEnableChaseSprint('zx00' + Raza_Off(k / 10) + k - (k / 10) * 10, 500., 40., 3600., 0., "")
''', '''        call WaveAIEnableChaseSprint('zx00' + Raza_Off(k / 10) + k - (k / 10) * 10, 500., 40., 3600., 0., "")
        // v36c: y la segunda variante de la Torre.
        if k / 10 == 13 then
            call WaveAIEnableChaseSprint('zy00' + Raza_Off(13) + k - 130, 500., 40., 3600., 0., "")
            if k == 136 then
                call WaveAIEnableLowLifeHaste('zuD6', 50., 40., "")
                call WaveAIEnableLowLifeHaste('zyD6', 50., 40., "")
            endif
        endif
''')
r('''                call RemoveUnit(CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'zw00' + Raza_Off(Raza) + i, x, y, 0.))
            endif''', '''                call RemoveUnit(CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'zw00' + Raza_Off(Raza) + i, x, y, 0.))
            endif
            // v36c: y la segunda variante de la Torre.
            if Torre_Var2(i) then
                call RemoveUnit(CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'zu00' + Raza_Off(Raza) + i, x, y, 0.))
                call RemoveUnit(CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'zy00' + Raza_Off(Raza) + i, x, y, 0.))
            endif''')

# Tablas por id: escala del HUD (= escala del w3u), forma de golpe (radio del común/élite del tipo) y altura de barra
# (alto del modelo × escala − 120).
MEMES = [('zv', 'zw', 1, 1.49, 93.9), ('zv', 'zw', 2, 0.74, 188.4), ('zv', 'zw', 5, 2.2, 45.5),
         ('zv', 'zw', 6, 1.09, 129.0), ('zv', 'zw', 8, 1.18, 118.6), ('zu', 'zy', 0, 1.32, 105.9),
         ('zu', 'zy', 1, 0.9, 156.3), ('zu', 'zy', 3, 1.33, 105.2), ('zu', 'zy', 4, 1.6, 69.4),
         ('zu', 'zy', 6, 1.3, 108.1), ('zu', 'zy', 7, 1.13, 123.8)]
radio = {m.group(1): m.group(2) for m in re.finditer(r"s__UnitHitShape_register\('(z[ce]D\d)' , [\d.]+ , ([\d.]+)\)", src)}
hud, golpe, bar = [], [], []
for pc, pe, k, esc, alto in MEMES:
    for pref, plant, e in ((pc, 'zc', esc), (pe, 'ze', round(esc * 1.6, 3))):
        i = '%sD%d' % (pref, k)
        assert "UI_HT, 3, '%s'" % i not in src, i
        hud.append("    call SaveReal(UI_HT, 3, '%s', %s)\n" % (i, e))
        golpe.append("        call s__UnitHitShape_register('%s' , %s , %s)\n" % (i, e, radio['%sD%d' % (plant, k)]))
        bar.append("    call SaveReal(Barras_HT, 1, '%s', %.1f)\n" % (i, max(0., round(alto * e - 120.))))
a = "    call SaveReal(UI_HT, 3, 'zjT9', 3.0)\n"
r(a, a + "    // v36c: memes de Dark Citadel en la Torre.\n" + ''.join(hud))
a = "        call s__UnitHitShape_register('zwD7' , 1.6 , 40.0)\n"
r(a, a + ''.join(golpe))
a = "    call SaveReal(Barras_HT, 1, 'zwD7', 100.0)\n"
r(a, a + ''.join(bar))

a = ' v36b: Torre de 15 waves con jefes de los mapas y memes.'
r(a, a + ' v36c: memes de Dark Citadel como variantes en la Torre.')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v36c: cambio de bytes', len(src.encode('latin-1')) - len(Path(sys.argv[1]).read_bytes()))
