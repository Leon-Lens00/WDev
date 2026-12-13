#!/usr/bin/env python3
"""v35r (09/12/2026), sobre v35q (y v35q-8, -pistas, -lan). Leon («aplica»): en la Torre, cada tramo saca la pareja de
memes en una wave y dos jefes de TD Dark Citadel v1.6d en la otra ('zjT0'-'zjT9', objetos_v35r.py):
- Jefe_Nuevo(w): waves con jefes nuevos = la segunda de los tramos 0-3 y la primera del tramo 4 (el Cuy sigue cerrando).
- Jefe_IdK(k): id del hueco k (Jefe_K), 'zjT' en esas waves; lo usan los huecos de la wave y Tramo_Rehacer.
- Raza_KDe acepta 'zjT' (r 36): RazaJ_K da su k, así cuentan como jefes (barra, inmunidad, bolsa, Evo, muerte).
- Presentación: nombre y modelo del 'zjT' (JefePres_Base), sin voz de meme; icono 'yiT' del indicador; escalas,
  teletransporte, altura de barra y precarga.
Uso: v35r.py IN.j OUT.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v35q:' in src and 'v35r' not in src and len(sys.argv) == 3


def r(a, b, n=1):
    global src
    a = a.encode('utf-8').decode('latin-1')
    b = b.encode('utf-8').decode('latin-1')
    assert src.count(a) == n, (src.count(a), a[:120])
    src = src.replace(a, b)


MDL = ['units\\\\creeps\\\\CentaurKhan\\\\CentaurKhan.mdl', 'units\\\\demon\\\\ChaosHellscream\\\\ChaosHellscream.mdl',
       'units\\\\naga\\\\NagaRoyalGuard\\\\NagaRoyalGuard.mdl', 'units\\\\creeps\\\\CentaurKhan\\\\CentaurKhan.mdl',
       'Units\\\\Creeps\\\\SeaGiantGreen\\\\SeaGiantGreen.mdl'] + ['units\\\\creeps\\\\VoidWalker\\\\VoidWalker.mdl'] * 4 + [
       'units\\\\nightelf\\\\EvilIllidan\\\\IllidanEvil.mdl']
ESC = [3.2, 3.0, 3.0, 3.6, 3.0, 2.8, 3.0, 3.3, 3.6, 3.0]

# 1) Global de la presentación.
r('boolean JefePres_EsDemo= false\n', 'boolean JefePres_EsDemo= false\nboolean JefePres_T= false\n')

# 2) Qué waves de la Torre traen los jefes nuevos.
a = '''    return ModuloInteger(Jefe_Cod(Raza) / d, 10)
endfunction
'''
r(a, a + '''
// v35r: Torre, wave w (desde 0) con los jefes de Dark Citadel ('zjT'): la segunda de los tramos 0-3 y la primera del 4.
function Jefe_Nuevo takes integer w returns boolean
    return Esc_Elegido == 13 and ( ( ModuloInteger(w, 2) == 1 and w < 8 ) or w == 8 )
endfunction
''')

# 3) Id del hueco k.
r('DevJefe_Id(Jefe_K(k))', 'Jefe_IdK(k)', 2)
a = '''        return 'zj00' + Raza_Off(Raza) + k
    endfunction
'''
r(a, a + '''    // v35r: el del hueco k de las waves (Jefe_K); 'zjT' en las waves nuevas de la Torre (Jefe_Nuevo).
    function Jefe_IdK takes integer k returns integer
        if Jefe_Nuevo(k / Jefe_NJ()) then
            return 'zjT0' + Jefe_K(k)
        endif
        return DevJefe_Id(Jefe_K(k))
    endfunction
''')

# 4) RazaJ_K reconoce 'zjT'.
r('''    if r <= 9 or ( r >= 17 and r <= 20 ) then
        return k''', '''    // v35r: y los jefes nuevos de la Torre ('zjT', r 36).
    if r <= 9 or ( r >= 17 and r <= 20 ) or r == 36 then
        return k''')

# 5) Presentación.
r('''function JefePres_Nom takes integer k returns string
    local string s = GetObjectName('zj00' + Raza_Off(JefePres_Raza) + k)''', '''// v35r: primer id de los jefes que presenta ('zjT0' en las waves nuevas de la Torre).
function JefePres_Base takes nothing returns integer
    if JefePres_T then
        return 'zjT0'
    endif
    return 'zj00' + Raza_Off(JefePres_Raza)
endfunction

function JefePres_Nom takes integer k returns string
    local string s = GetObjectName(JefePres_Base() + k)''')
r("    local integer id = 'zj00' + Raza_Off(JefePres_Raza) + JefePres_N - 1\n",
  "    local integer id = JefePres_Base() + JefePres_N - 1\n")
r('''        // v32w: la voz de entrada del jefe que manda la wave (Sideral bebasaurio usa la de Sideral).
        if Esc_Elegido == 13 then''', '''        // v32w: la voz de entrada del jefe que manda la wave (Sideral bebasaurio usa la de Sideral).
        // v35r: los jefes nuevos no tienen voz.
        set JefePres_T = Jefe_Nuevo(Ola_W() - 1)
        if Esc_Elegido == 13 and not JefePres_T then''')
r('''    call JefeBarra_Entrar(JefePres_EsDemo)
    set JefePres_EsDemo = false
endfunction''', '''    call JefeBarra_Entrar(JefePres_EsDemo)
    set JefePres_EsDemo = false
    // v35r: la siguiente presentación (o la demo) vuelve a los de la raza salvo que Jefe_Nuevo diga otra cosa.
    set JefePres_T = false
endfunction''')
a = '        call SaveStr(JefePres_MdlHT, \'zjD9\', 0, "war3mapImported\\\\CuyMagico.mdx")\n'
r(a, a + ''.join('        call SaveStr(JefePres_MdlHT, \'zjT%d\', 0, "%s")\n' % (k, m) for k, m in enumerate(MDL)))

# 6) Escalas de los jefes y de sus iconos.
a = "    call SaveReal(UI_HT, 3, 'zjD9', 6.07)\n"
r(a, a + ''.join("    call SaveReal(UI_HT, 3, 'zjT%d', %s)\n" % (k, e) for k, e in enumerate(ESC)))
a = "    call SaveReal(UI_HT, 3, 'yiD9', 0.5)\n"
r(a, a + ''.join("    call SaveReal(UI_HT, 3, 'yiT%d', 0.5)\n" % k for k in range(10)))

# 7) Icono del indicador.
a = "    set icono='yi00' + Raza_Off(JefePres_Raza) + IMaxBJ(0, RazaJ_K(GetUnitTypeId(u)))\n"
r(a, a + '''    // v35r: los jefes nuevos de la Torre, con su icono 'yiT'.
    if GetUnitTypeId(u) >= 'zjT0' and GetUnitTypeId(u) <= 'zjT9' then
        set icono='yiT0' + GetUnitTypeId(u) - 'zjT0'
    endif
''')

# 8) Teletransporte y altura de barra.
a = '''        call WaveAIEnableTeleport(DevJefe_Tipo(k), 150., 0., 15., 25., "Abilities\\\\Spells\\\\NightElf\\\\Blink\\\\BlinkCaster.mdl")
        call SaveReal(Barras_HT, 1, DevJefe_Tipo(k), Sup_Barra(DevJefe_Tipo(k)))
        set k=k + 1
    endloop
'''
r(a, a + '''    // v35r: y los jefes nuevos de la Torre.
    set k=0
    loop
        exitwhen k > 9
        call WaveAIEnableTeleport('zjT0' + k, 150., 0., 15., 25., "Abilities\\\\Spells\\\\NightElf\\\\Blink\\\\BlinkCaster.mdl")
        call SaveReal(Barras_HT, 1, 'zjT0' + k, Sup_Barra('zjT0' + k))
        set k=k + 1
    endloop
''')

# 9) Precarga.
a = '''        call RemoveUnit(CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), DevJefe_Tipo(10), x, y, 0.))
        set e = e + 1
    endloop
'''
r(a, a + '''    // v35r: jefes nuevos de la Torre y sus iconos.
    set i = 0
    loop
        exitwhen i > 9
        call RemoveUnit(CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'zjT0' + i, x, y, 0.))
        call RemoveUnit(CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'yiT0' + i, x, y, 0.))
        set i = i + 1
    endloop
''')

a = ' v35q: música 105, supervivientes por tramo, menú 120 s, LISTO 3 veces, jefes inmunes, portales en la Torre, jefes a la mitad.'
r(a, a + ' v35r: Torre con 10 jefes de Dark Citadel en una wave de cada tramo.')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v35r: cambio de bytes', len(src.encode('latin-1')) - len(Path(sys.argv[1]).read_bytes()))
