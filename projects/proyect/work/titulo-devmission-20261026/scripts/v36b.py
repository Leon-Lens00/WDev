#!/usr/bin/env python3
"""v36b (11/12/2026), sobre v36a (y v36a-torre). Leon: la Torre con 3 waves por nivel.
- Torre: 15 waves (5 niveles de 3). En los niveles 1-4, las waves 1 y 2 traen los jefes de la wave que se quitó a cada
  mapa (2 por mapa, en el orden del viaje): Ciudadela/VP, Costa/Grom, Bosque del Anciano/Santuario, Overcraft/Altar.
  VP aporta Flesh Golem y Vulcanus. La wave 3 de cada nivel, 2 jefes meme: Chupetín y Sideral, Faraón y Gahela,
  El Turry y Pio Chicken, Sideral bebasaurio y Susana. Nivel 5: Tío Quispe y Manifestante lanzapiedras, Caníbal
  Torres y Hulk ('zjT0', 'zjT2', 'zjT1', 'zjT3'; objetos_v36b.py), y cierran Pedro Castillo y el Cuy Mágico.
- Tramo nuevo cada 3 waves. Tipos de la Torre por nivel: 4, 6, 8 y 10 (niveles 4 y 5).
- Comunes con el modelo de un jefe meme ('zb'/'zx'), desde la wave de ese jefe (no cuentan los jefes de mapa).
- Vida de los jefes de la Torre igual por nivel: 11226 + 419,5 por nivel (también los de mapa).
- Presentación, nombre e icono con la raza de cada wave; voz meme sólo en las waves meme; Caníbal Torres con la voz
  de muerte de Aníbal.
Uso: v36b.py IN.j OUT.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v36a:' in src and 'v36b' not in src and len(sys.argv) == 3


def r(a, b, n=1):
    global src
    a = a.encode('utf-8').decode('latin-1')
    b = b.encode('utf-8').decode('latin-1')
    assert src.count(a) == n, (src.count(a), a[:120])
    src = src.replace(a, b)


# Waves de la Torre.
r('''    if Esc_Elegido == 13 then
        return 10
    elseif Esc_Elegido == 3 then
        return 3''', '''    // v36b: la Torre, 15 (5 niveles de 3).
    if Esc_Elegido == 13 then
        return 15
    elseif Esc_Elegido == 3 then
        return 3''')
r('''IntegerTertiaryOp(Esc_Elegido == 13, 10, IntegerTertiaryOp(Esc_Elegido == 3 or Esc_Elegido == 10, 3, 2))''',
  '''IntegerTertiaryOp(Esc_Elegido == 13, 15, IntegerTertiaryOp(Esc_Elegido == 3, 3, IntegerTertiaryOp(Esc_Elegido == 10, 2, 1)))''')
r('''        return a == 3 and Tramo < 4 and r >= 4 * Tramo + 5''', '''        // v36b: cada 3 waves (al pasar a las waves 4, 7, 10 y 13: r = 7, 13, 19, 25).
        return a == 3 and Tramo < 4 and r >= 6 * Tramo + 7''')
r('''        if Ola_Max() > 3 then
            set m = IMinBJ(Ronda_Numero, IMinBJ(10, Ola_W() + 2))
        endif''', '''        if Ola_Max() > 3 then
            // v36b: por nivel, 4, 6, 8 y 10.
            set m = IMinBJ(Ronda_Numero, IMinBJ(10, 4 + 2 * ( ( Ola_W() - 1 ) / 3 )))
        endif''')

# Raza de los jefes de cada wave.
r('''// v32w: índice 1..3 de la misión de la wave''', '''// v36b: Torre, raza de los jefes de la wave w (desde 0): las waves 1 y 2 de los niveles 1-4, la de un mapa
// (Ciudadela, VP, Costa, Grom, Bosque del Anciano, Santuario, Overcraft, Altar); la 3 y el nivel 5, memes (13).
function Torre_RazaW takes integer w returns integer
    local integer t = w / 3
    local integer p = w - t * 3
    if Esc_Elegido != 13 then
        return Raza
    endif
    if p == 2 or t >= 4 then
        return 13
    endif
    set p = 2 * t + p
    if p == 0 then
        return 6
    elseif p == 1 then
        return 7
    elseif p == 2 then
        return 1
    elseif p == 3 then
        return 3
    elseif p == 4 then
        return 10
    elseif p == 5 then
        return 12
    elseif p == 6 then
        return 9
    endif
    return 4
endfunction

// v32w: índice 1..3 de la misión de la wave''')
r('''        // v35y: de dos en dos por wave (Leon); los 10 primeros 'zjD', los 10 últimos 'zjT' (Jefe_Nuevo).
        set w = IMaxBJ(0, IMinBJ(19, i))
        return S2I(SubString("27314586095678204139", w, w + 1))''', '''        // v35y: de dos en dos por wave (Leon); los 10 primeros 'zjD', los 10 últimos 'zjT' (Jefe_Nuevo).
        // v36b: 15 waves de 2; k de la raza de su wave (Torre_RazaW).
        set w = IMaxBJ(0, IMinBJ(29, i))
        return S2I(SubString("780927686831768945683886021309", w, w + 1))''')
r('''    // v35y: las waves 6-10 de la Torre (tramo 3 wave 2 en adelante).
    return Esc_Elegido == 13 and w >= 5''', '''    // v35y: las waves 6-10 de la Torre (tramo 3 wave 2 en adelante).
    // v36b: las waves 1 y 2 del nivel 5 (Tío Quispe, Manifestante lanzapiedras, Caníbal Torres, Hulk).
    return Esc_Elegido == 13 and ( w == 12 or w == 13 )''')
r('''        exitwhen i >= Jefe_NJ() * Ola_W()
        if Jefe_K(i) == k then
            return true
        endif''', '''        exitwhen i >= Jefe_NJ() * Ola_W()
        // v36b: en la Torre sólo los jefes meme 'zjD' (los de mapa y los 'zjT' no traen copias).
        if Jefe_K(i) == k and ( Esc_Elegido != 13 or ( Torre_RazaW(i / 2) == 13 and not Jefe_Nuevo(i / 2) ) ) then
            return true
        endif''')
r('''    function Jefe_IdK takes integer k returns integer
        if Jefe_Nuevo(k / Jefe_NJ()) then
            return 'zjT0' + Jefe_K(k)
        endif''', '''    function Jefe_IdK takes integer k returns integer
        if Jefe_Nuevo(k / Jefe_NJ()) then
            return 'zjT0' + Jefe_K(k)
        endif
        // v36b: Torre, el jefe de la raza de su wave.
        if Esc_Elegido == 13 then
            return 'zj00' + Raza_Off(Torre_RazaW(k / Jefe_NJ())) + Jefe_K(k)
        endif''')

# Presentación con la raza de la wave.
r('''function JefePres_Medidas takes nothing returns nothing
''', '''function JefePres_Medidas takes nothing returns nothing
    // v36b: Torre, la raza de los jefes de la wave.
    if Esc_Elegido == 13 then
        set JefePres_Raza = Torre_RazaW(Ola_W() - 1)
    endif
''')
r('''function JefePres_Base takes nothing returns integer
    if JefePres_T then''', '''function JefePres_Base takes nothing returns integer
    if Esc_Elegido == 13 then
        set JefePres_Raza = Torre_RazaW(Ola_W() - 1)
    endif
    if JefePres_T then''')
r('''function JefePres_Precargar takes nothing returns nothing
    set JefePres_Paso = 0''', '''function JefePres_Precargar takes nothing returns nothing
    set JefePres_Paso = 0
    if Esc_Elegido == 13 then
        set JefePres_Raza = Torre_RazaW(Ola_W() - 1)
    endif''')
r('''        if Esc_Elegido == 13 and not JefePres_T then
            if JefePres_N - 1 == 8 then''', '''        // v36b: sólo en las waves meme.
        if Esc_Elegido == 13 and not JefePres_T and Torre_RazaW(Ola_W() - 1) == 13 then
            if JefePres_N - 1 == 8 then''')
for k, (s, ox, oy) in enumerate([(0.7254, 22.6, 705.2), (1.444, 83.2, 707.4), (1.0412, 89.8, 711.4), (0.7962, -12.1, 711.0)]):
    viejo = [('0.8687', '100.0', '709.7'), ('0.5711', '126.0', '709.7'), ('0.426', '105.6', '598.1'), ('0.8687', '100.0', '709.7')][k]
    n = k + 1
    r('''        set JefePres_Escala[%d] = %s
        set JefePres_OX[%d] = %s
        set JefePres_OY[%d] = %s
        set JefePres_Escala[%d] = ''' % (n, viejo[0], n, viejo[1], n, viejo[2], n + 1),
      '''        set JefePres_Escala[%d] = %s
        set JefePres_OX[%d] = %s
        set JefePres_OY[%d] = %s
        set JefePres_Escala[%d] = ''' % (n, s, n, ox, n, oy, n + 1))
for k, (viejo, nuevo) in enumerate([('units\\\\creeps\\\\CentaurKhan\\\\CentaurKhan.mdl', 'war3mapImported\\\\TioQuispe.mdx'),
                                   ('units\\\\demon\\\\ChaosHellscream\\\\ChaosHellscream.mdl', 'war3mapImported\\\\AnibalTorres.mdx'),
                                   ('units\\\\naga\\\\NagaRoyalGuard\\\\NagaRoyalGuard.mdl', 'war3mapImported\\\\Manifestante.mdx'),
                                   ('units\\\\creeps\\\\CentaurKhan\\\\CentaurKhan.mdl', 'war3mapImported\\\\Hulk.mdx')]):
    r('''call SaveStr(JefePres_MdlHT, 'zjT%d', 0, "%s")''' % (k, viejo), '''call SaveStr(JefePres_MdlHT, 'zjT%d', 0, "%s")''' % (k, nuevo))
for k, (viejo, nuevo) in enumerate([('3.2', '4.0'), ('3.0', '7.5'), ('3.0', '5.5'), ('3.6', '4.5')]):
    r("    call SaveReal(UI_HT, 3, 'zjT%d', %s)\n" % (k, viejo), "    call SaveReal(UI_HT, 3, 'zjT%d', %s)\n" % (k, nuevo))

# Icono del indicador por el id del jefe (la raza de su wave).
r('''    if GetUnitTypeId(u) >= 'zjT0' and GetUnitTypeId(u) <= 'zjT9' then
        set icono='yiT0' + GetUnitTypeId(u) - 'zjT0'
    endif''', '''    if GetUnitTypeId(u) >= 'zjT0' and GetUnitTypeId(u) <= 'zjT9' then
        set icono='yiT0' + GetUnitTypeId(u) - 'zjT0'
    // v36b: Torre, el de la raza del jefe ('yi' r k de su 'zj' r k).
    elseif Esc_Elegido == 13 and RazaJ_K(GetUnitTypeId(u)) >= 0 and GetUnitTypeId(u) >= 'zj00' and GetUnitTypeId(u) < 'zk00' then
        set icono='yi00' + GetUnitTypeId(u) - 'zj00'
    endif''')

# Vida por nivel.
VB = [('zj67', 7699), ('zj68', 7957), ('zj70', 6923), ('zj79', 7957), ('zj16', 7699), ('zj18', 7957), ('zj36', 7699),
      ('zj38', 7957), ('zjA7', 7699), ('zjA6', 7699), ('zjC8', 7957), ('zjC9', 7957), ('zj96', 7699), ('zj98', 7957),
      ('zj43', 7181), ('zj48', 7957)]
tabla = ''.join('''    elseif id == '%s' then
        set b = %d.
''' % x for x in VB)
r('''    if id >= 'zjD0' and id <= 'zjD9' then
        set k = id - 'zjD0'
    elseif id >= 'zjT0' and id <= 'zjT9' then
        set k = id - 'zjT0'
    endif
    if k < 0 or hp <= 0. then
        return
    endif
    set b = 11226. + 419.5 * ( k / 2 )
    set d = ( 11226. + 419.5 * ( ( Ola_W() - 1 ) / 2 ) - b ) * hp / b''', '''    // v36b: vida por nivel (3 waves); también los jefes de mapa (b, su vida del w3u).
    set b = 0.
    if id >= 'zjD0' and id <= 'zjD9' then
        set k = id - 'zjD0'
    elseif id >= 'zjT0' and id <= 'zjT9' then
        set k = id - 'zjT0'
''' + tabla + '''    endif
    if k >= 0 then
        set b = 11226. + 419.5 * ( k / 2 )
    endif
    if b <= 0. or hp <= 0. then
        return
    endif
    set d = ( 11226. + 419.5 * ( ( Ola_W() - 1 ) / 3 ) - b ) * hp / b''')

# Caníbal Torres: voz de muerte de Aníbal.
r('''    if id >= 'zjD0' and id <= 'zjD8' then
        call Torre_Voz(10 + IMinBJ(7, id - 'zjD0'))
    elseif id == 'zeD1' and GetRandomInt(1, 3) == 1 then''', '''    if id >= 'zjD0' and id <= 'zjD8' then
        call Torre_Voz(10 + IMinBJ(7, id - 'zjD0'))
    // v36b: el jefe Caníbal Torres, siempre.
    elseif id == 'zjT1' then
        call Torre_Voz(20)
    elseif id == 'zeD1' and GetRandomInt(1, 3) == 1 then''')

a = ' v36a: 1 wave por mapa (VP 3, Santuario 2).'
r(a, a + ' v36b: Torre de 15 waves con jefes de los mapas y memes.')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v36b: cambio de bytes', len(src.encode('latin-1')) - len(Path(sys.argv[1]).read_bytes()))
