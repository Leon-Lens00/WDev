#!/usr/bin/env python3
"""v29r (01/12/2026), sobre v29q. Leon jugó v29q: "la ulti no invocaba nada, y se quedaban unos efectos de araniazos
siguiendo al personaje sin desaparecer".

- R: la copia de caza volvía a los 0,24 s (Ink_Nueva deja Ink_S = 1, que en la caza significa volver; venía de la
  Cacería de v29e). Con presa empieza en 0; sin presa cerca busca también alrededor de Lob (1200). Luna a 380 (a 750
  quedaba fuera de la cámara) y ×3, con destello MassTeleport; lobos ×1 y más opacos.
- Frenesí (los zarpazos que siguen a Lob): baja 1 por segundo tras 5 s sin ganarlo.
Sólo -prueba: registro lat\\v29r-1.txt (además: si la copia caza y cuántos lobos salen en la luna).
Uso: v29r.py ENTRADA_V29Q.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')
assert 'v29q' in src and 'v29r' not in src and 'Lob_Caza' in src
PRUEBA = 'function Reg takes string s returns nothing' in src


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:200])
    src = src.replace(viejo, nuevo)


def funcion(nombre):
    m = re.search(r'^( *)function ' + re.escape(nombre) + r' takes[^\n]*\n', src, re.M)
    assert m, nombre
    fin = src.index('\n' + m.group(1) + 'endfunction\n', m.end() - 1) + len(m.group(1)) + len('endfunction\n') + 1
    return src[m.start():fin]


def cambia_en(nombre, viejo, nuevo, veces=1):
    global src
    f = funcion(nombre)
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(f) == 1 and f.count(viejo) == veces, (nombre, f.count(viejo), viejo[:120])
    src = src.replace(f, f.replace(viejo, nuevo))


def antes_funcion(nombre, texto):
    global src
    f = funcion(nombre)
    assert src.count(f) == 1
    src = src.replace(f, U(texto) + '\n' + f)


def pon(nombre, nuevo):
    global src
    f = funcion(nombre)
    assert src.count(f) == 1 and nuevo.startswith('function ' + nombre + ' takes') and nuevo.endswith('endfunction\n')
    src = src.replace(f, U(nuevo))


def quita(nombre, comentario):
    """Quita la función y su comentario de cabecera (texto exacto)."""
    global src
    f = funcion(nombre)
    bloque = U(comentario) + f + '\n'
    assert src.count(bloque) == 1, nombre
    src = src.replace(bloque, '')



REG = (lambda s: '    call Reg(' + s + ')\n') if PRUEBA else (lambda s: '')

# 1) La copia de caza volvía enseguida: Ink_Nueva deja Ink_S en 1 ("vuelve"); con presa debe ser 0.
cambia_en('Lob_Caza', '''    else
        call GroupAddUnit(Ink_G[i], Sld_Ult)
''', '''    else
        // v29r: con presa, caza (Ink_Nueva deja Ink_S en 1, que es volver: la copia desaparecía a los 0,24 s).
        set Ink_S[i] = 0.
        call GroupAddUnit(Ink_G[i], Sld_Ult)
''')
cambia_en('Lob_Caza', '''        call SetUnitFacing(Ink_U[i], Atan2(Ink_Y[i] - hy, Ink_X[i] - hx) * bj_RADTODEG)
    endif
''', '''        call SetUnitFacing(Ink_U[i], Atan2(Ink_Y[i] - hy, Ink_X[i] - hx) * bj_RADTODEG)
    endif
''' + REG('"lob caza vuelve=" + R2S(Ink_S[i]) + " n=" + I2S(n) + " Ink_N=" + I2S(Ink_N)'))
# Sin presa cerca de la copia, también busca alrededor de Lob (1200) antes de volver.
cambia_en('Lob_PasoCaza',
          'if IAbsBJ(Ink_Fase[i]) >= R2I(Ink_A[i]) or Lob_Presa(i, Ink_X2[i], Ink_Y2[i], 900. * Ink_AFac[i]) == null then',
          'if IAbsBJ(Ink_Fase[i]) >= R2I(Ink_A[i]) or ( Lob_Presa(i, Ink_X2[i], Ink_Y2[i], 900. * Ink_AFac[i]) == null and '
          'Lob_Presa(i, GetUnitX(Game_Hero[Ink_P[i]]), GetUnitY(Game_Hero[Ink_P[i]]), 1200. * Ink_AFac[i]) == null ) then')

# 2) Luna más baja (a 750 quedaba fuera de la cámara) y más grande, con destello al aparecer; lobos más visibles.
cambia_en('Lob_BotR', 'call SetUnitFlyHeight(Ink_U[i], 750., 0.)', 'call SetUnitFlyHeight(Ink_U[i], 380., 0.)')
cambia_en('Lob_BotR', '''        call SetUnitVertexColor(Ink_U[i], 255, 40, 40, 255)
    endif
''', '''        call SetUnitVertexColor(Ink_U[i], 255, 40, 40, 255)
        call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Human\\\\MassTeleport\\\\MassTeleportTarget.mdl", Cop_PX, Cop_PY))
    endif
''')
cambia_en('Lob_BotR', '    local integer j = 0\n', '    local integer j = 0\n    local integer n = 0\n')
cambia_en('Lob_BotR', '''        call Lob_Lobo(p, Cop_HX + 100. * Cos(a), Cop_HY + 100. * Sin(a), s, 0)
''', '''        if Lob_Lobo(p, Cop_HX + 100. * Cos(a), Cop_HY + 100. * Sin(a), s, 0) >= 0 then
            set n = n + 1
        endif
''')
cambia_en('Lob_BotR', '''        set j = j + 1
    endloop
    call Ink_Arrancar()
''', '''        set j = j + 1
    endloop
''' + REG('"lob luna lobos=" + I2S(n) + " luna=" + I2S(i)') + '''    call Ink_Arrancar()
''')
cambia_en('Lob_PasoLuna', '        set e = 2.2 * I2R(k) / 30.\n', '        set e = 3. * I2R(k) / 30.\n')
cambia_en('Lob_Lobo', "0.8, 1.3, 255, 60, 60, 0)", "1., 1.3, 255, 60, 60, 0)")
cambia_en('Lob_Lobo', 'call SetUnitVertexColor(Ink_U[i], 255, 60, 60, 150)', 'call SetUnitVertexColor(Ink_U[i], 255, 60, 60, 200)')

# 3) Frenesí: baja 1 por segundo tras 5 s sin ganarlo (antes nunca bajaba: los zarpazos seguían siempre a Lob).
cambia('integer array Lob_ManN\n', 'integer array Lob_ManN\n// v29r: última vez que Lob ganó Frenesí.\nreal array Lob_FreT\n')
cambia_en('Lob_Muerte', '                set Lob_Fre[p] = Lob_Fre[p] + 1\n',
          '                set Lob_Fre[p] = Lob_Fre[p] + 1\n                set Lob_FreT[p] = ahora\n')
cambia_en('Lob_Tick', '''            set Lob_Fre[p] = 0
        endif
''', '''            set Lob_Fre[p] = 0
        endif
        if Lob_Fre[p] > 0 and Lsg_K == 0 and ahora - Lob_FreT[p] > 5. then
            set Lob_Fre[p] = Lob_Fre[p] - 1
        endif
''')
cambia('// Cada paso de Ink_Tick: sangrado cada 33 pasos (~1 s) y zarpazos del Frenesí en órbita.\n',
       '// Cada paso de Ink_Tick: sangrado cada 33 pasos (~1 s) y zarpazos del Frenesí en órbita (v29r: el Frenesí baja\n'
       '// 1 por segundo tras 5 s sin ganarlo).\n')

if PRUEBA:
    cambia('call PreloadGenEnd("lat\\\\v29q-1.txt")', 'call PreloadGenEnd("lat\\\\v29r-1.txt")')
    cambia('call Reg("inicio v29q-prueba")', 'call Reg("inicio v29r-prueba")')

src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v29r listo', 'prueba' if PRUEBA else 'normal')
