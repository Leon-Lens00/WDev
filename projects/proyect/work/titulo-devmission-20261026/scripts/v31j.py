#!/usr/bin/env python3
"""v31j (05/12/2026), sobre v31i: barras de vida sobre las unidades como modelo (diseño C, barras_v31j.py).
- Enemigos: una pieza 'ubrc' por barra (40, antes 16 texttags), creadas al empezar; la secuencia b<s> elige vida y clase
  (0 común, 1 élite, 2 jefe: RazaE_K/RazaJ_K y los dos jefes). Sigue a su unidad cada 0,05 s como el texttag; se ve
  sólo donde el texttag se veía (Barras_Visible, alfa local).
- Héroes: barra de la clase 3 (sin símbolo) bajo el texttag, que ahora lleva sólo el nombre.
- Los 16 texttags de enemigos ya no se crean.
Uso: v31j.py ENTRADA_V31I.j SALIDA.j"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v31i:' in src and 'v31j:' not in src and 'Lan_Reg' not in src
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


def funcion(nombre):
    m = re.search(r'^ *function ' + nombre + r' takes.*?^ *endfunction\n', src, re.S | re.M)
    assert m, nombre
    return m.group(0)


def cambia_en(nombre, viejo, nuevo, veces=1):
    global src
    f = funcion(nombre)
    viejo, nuevo = U(viejo), U(nuevo)
    assert f.count(viejo) == veces, (nombre, f.count(viejo), viejo[:160])
    src = src.replace(f, f.replace(viejo, nuevo))


def antes_de(nombre, codigo):
    global src
    f = funcion(nombre)
    src = src.replace(f, U(codigo.lstrip('\n')) + '\n' + f)


cambia('hashtable Barras_HT= InitHashtable()\n', '''hashtable Barras_HT= InitHashtable()
// v31j: barras como modelo (BarraC, 'ubrc'): pieza por barra de enemigo y por héroe.
unit array Barras_BU
unit array Barras_HB
''')
cambia('''    // v30r: 16 (antes 24): son texttags en todos los clientes.
    return 16''', '''    // v30r: 16 (antes 24): son texttags en todos los clientes. v31j: 40, ya no son texttags (modelo BarraC).
    return 40''')

antes_de('Barras_Libre', '''
// v31j: pieza de barra (modelo BarraC, orientación 0: el plano mira a la cámara de juego). Se crea en todos los clientes;
// sólo el alfa es local.
function Barras_Pieza takes nothing returns unit
    local unit u = CreateUnit(CAMERA_DUMMY_PLAYER, 'ubrc', 0., 0., 0.)
    call UnitAddAbility(u, s__Interface_DESTROYER_FORM_ID)
    call UnitRemoveAbility(u, s__Interface_DESTROYER_FORM_ID)
    call UnitAddAbility(u, s__Interface_LOCUST_ID)
    call UnitRemoveAbility(u, s__Interface_LOCUST_ID)
    call SetUnitInvulnerable(u, true)
    call SetUnitBlendTime(u, 0.)
    call SetUnitVertexColor(u, 255, 255, 255, 0)
    call SetUnitAnimationByIndex(u, 100)
    set bj_lastCreatedUnit = u
    set u = null
    return bj_lastCreatedUnit
endfunction

// v31j: 0 común, 1 élite, 2 jefe (fila de secuencias de BarraC).
function Barras_Clase takes unit u returns integer
    local integer id = GetUnitTypeId(u)
    if u == DevJefe or u == DevJefeB or RazaJ_K(id) >= 0 then
        return 2
    elseif RazaE_K(id) >= 0 then
        return 1
    endif
    return 0
endfunction

// v31j: coloca la pieza sobre la unidad y la enseña sólo a quien deba verla.
function Barras_Poner takes unit b, unit u, real z, boolean ver returns nothing
    call SetUnitX(b, GetUnitX(u))
    call SetUnitY(b, GetUnitY(u))
    call SetUnitFlyHeight(b, z, 0.)
    if ver then
        call SetUnitVertexColor(b, 255, 255, 255, 255)
    else
        call SetUnitVertexColor(b, 255, 255, 255, 0)
    endif
endfunction
''')
cambia_en('Barras_Libre', '''    call SetTextTagVisibility(Barras_Tag[i], false)
''', '''    if Barras_BU[i] != null then
        call SetUnitVertexColor(Barras_BU[i], 255, 255, 255, 0)
    endif
''')
cambia_en('Barras_Enemigos', '''                set n = Barras_Porcentaje(u)
                if n != Barras_Pct[i] then
                    set Barras_Pct[i] = n
                    call JefeTx_Texto(7100 + i, Barras_Tag[i], Barras_Txt[n], 0.017)
                endif
                call SetTextTagPos(Barras_Tag[i], GetUnitX(u) - 28., GetUnitY(u), 150. + LoadReal(Barras_HT, 1, GetUnitTypeId(u)) + GetUnitFlyHeight(u))
                call SetTextTagVisibility(Barras_Tag[i], Barras_Visible(u))
''', '''                // v31j: modelo BarraC (secuencia clase * 101 + vida) en lugar del texttag.
                set n = Barras_Clase(u) * 101 + IMinBJ(100, Barras_Porcentaje(u))
                if n != Barras_Pct[i] then
                    set Barras_Pct[i] = n
                    call SetUnitAnimationByIndex(Barras_BU[i], n)
                endif
                call Barras_Poner(Barras_BU[i], u, 130. + LoadReal(Barras_HT, 1, GetUnitTypeId(u)) + GetUnitFlyHeight(u), Barras_Visible(u))
''')
cambia_en('Barras_Init', '''        set Barras_Tag[i] = Barras_Nuevo()
        set Barras_Pct[i] = -1
''', '''        // v31j: piezas BarraC en lugar de texttags.
        set Barras_BU[i] = Barras_Pieza()
        set Barras_Pct[i] = -1
''')
cambia_en('Barras_Heroes', '''                if e > 100 then
                    call JefeTx_Texto(7000 + p, Barras_Heroe[p], Barras_Nombre(p), 0.018)
                else
                    call JefeTx_Texto(7000 + p, Barras_Heroe[p], Barras_Nombre(p) + "\\n" + Barras_Txt[e] + "  |cffff5064Vidas " + I2S(IMaxBJ(0, Vidas_Actual[p])) + "|r", 0.018)
                endif
''', '''                // v31j: el texttag lleva sólo el nombre; la barra es el modelo BarraC (clase 3).
                call JefeTx_Texto(7000 + p, Barras_Heroe[p], Barras_Nombre(p), 0.018)
                if Barras_HB[p] == null then
                    set Barras_HB[p] = Barras_Pieza()
                endif
                if e <= 100 then
                    call SetUnitAnimationByIndex(Barras_HB[p], 303 + e)
                endif
''')
cambia_en('Barras_Heroes', '''            call SetTextTagPos(Barras_Heroe[p], GetUnitX(u) - 42., GetUnitY(u), 230. + GetUnitFlyHeight(u))
''', '''            call SetTextTagPos(Barras_Heroe[p], GetUnitX(u) - 42., GetUnitY(u), 262. + GetUnitFlyHeight(u))
''')
cambia_en('Barras_Heroes', '''            call SetTextTagVisibility(Barras_Heroe[p], Barras_Visible(u) and not Ola_PremioOn and not Mis_Previa())
''', '''            call SetTextTagVisibility(Barras_Heroe[p], Barras_Visible(u) and not Ola_PremioOn and not Mis_Previa())
            // v31j: barra BarraC bajo el nombre.
            if Barras_HB[p] != null then
                call Barras_Poner(Barras_HB[p], u, 205. + GetUnitFlyHeight(u), e <= 100 and Barras_Visible(u) and not Ola_PremioOn and not Mis_Previa())
            endif
''')
cambia_en('Barras_Heroes', '''            set Barras_HeroeEstado[p] = -1
            call SetTextTagVisibility(Barras_Heroe[p], false)
''', '''            set Barras_HeroeEstado[p] = -1
            call SetTextTagVisibility(Barras_Heroe[p], false)
            if Barras_HB[p] != null then
                call SetUnitVertexColor(Barras_HB[p], 255, 255, 255, 0)
            endif
''')
src = src.replace('globals\n', 'globals\n// v31j: barras de vida como modelo BarraC.\n', 1)
out = src.replace('\n', '\r\n') if crlf else src
Path(sys.argv[2]).write_bytes(out.encode('latin-1'))
print('v31j listo')
