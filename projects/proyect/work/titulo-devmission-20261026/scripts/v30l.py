#!/usr/bin/env python3
"""v30l (03/12/2026), sobre v30k. Sólo en el Rush. Ajustes que pidió Leon al ver la v30k:
- Fuego de la tienda (FountainOfSouls) teñido por misión (fuego_colores_v30l.cjs): morado (infección) en el origin
  de los objetivos de Destruir y de la presa de la Caza, azul en los supervivientes, verde en lo que hay que
  proteger y dorado en el centro de las zonas. El texto de cada misión dice su color.
- Indicadores del borde con el icono de su misión: el icono se cambiaba con la pieza oculta y la orden que cambia la
  textura no la cumple una unidad oculta (salía el barril en el rescate). Ico_Skin la muestra un instante. Igual
  en los de cristales/muestras. La esfera del indicador lleva el color de la misión.
- Cuadros de misión: más anchos y más bajos, arriba del todo, para no pisar la barra de vida del héroe; el icono
  dentro del cuadro. Cuadro de la misión larga más compacto. El apartado Evo pasa debajo del héroe, con renglones
  partidos (los texttags se parten solos a ~500 px y se montaban).
- Armas MVP visibles toda la wave bajo la barra de sobrecarga y, debajo, el resumen con la misión de la wave, su
  progreso, la larga y las maldiciones.
- Tarjetas Evo: «+3 / +2 / +1 armadura» (jefe / élite / común) en la baraja y en las de la izquierda (un poco más
  grandes, ×0,8). Sin Caparazón espinoso.
Uso: v30l.py ENTRADA_V30K.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'Mis_Plan' in src and 'Ico_Skin' not in src and 'Lan_Reg' not in src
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
    assert f.count(viejo) == veces, (nombre, f.count(viejo), viejo[:120])
    src = src.replace(f, f.replace(viejo, nuevo))


FX = 'war3mapImported\\\\FountainOfSouls'
# ---- globales
cambia('integer Mis_Tipo = 0\n', '''// v30l: fuego de color de los objetivos (Destruir), de la presa (Caza) y de lo protegido.
effect array Obj_Fx
effect Caz_Fx2 = null
effect Pro_Fx = null
boolean array Mis_MvVis
integer array Mis_MvVisto
integer Mis_Tipo = 0
''')

# ---- fuego por misión
cambia_en('Res_Crear', FX + '.mdx', FX + 'Azul.mdx')
cambia_en('Zon_Crear', FX + '.mdx', FX + 'Oro.mdx')
cambia_en('Bar_Crear', '''            call TriggerRegisterUnitEvent(Mis_Trg, Obj_U[Obj_N], EVENT_UNIT_DEATH)
''', '''            call TriggerRegisterUnitEvent(Mis_Trg, Obj_U[Obj_N], EVENT_UNIT_DEATH)
            set Obj_Fx[Obj_N] = AddSpecialEffectTarget("''' + FX + '''Morado.mdx", Obj_U[Obj_N], "origin")
''')
cambia_en('Pro_Crear', '''    call TriggerRegisterUnitEvent(Mis_Trg, Pro_U, EVENT_UNIT_DEATH)
''', '''    call TriggerRegisterUnitEvent(Mis_Trg, Pro_U, EVENT_UNIT_DEATH)
    set Pro_Fx = AddSpecialEffectTarget("''' + FX + '''Verde.mdx", Pro_U, "origin")
''')
cambia_en('Caz_Crear', '''    set Caz_Fx = AddSpecialEffectTarget("Abilities\\\\Spells\\\\Other\\\\TalkToMe\\\\TalkToMe.mdl", Caz_U, "overhead")
''', '''    set Caz_Fx = AddSpecialEffectTarget("Abilities\\\\Spells\\\\Other\\\\TalkToMe\\\\TalkToMe.mdl", Caz_U, "overhead")
    set Caz_Fx2 = AddSpecialEffectTarget("''' + FX + '''Morado.mdx", Caz_U, "origin")
''')
# Donde se quita el «!» de la presa se quita también su fuego (muerte, huida y limpieza).
n0 = src.count('call DestroyEffect(Caz_Fx)\n')
assert n0 == 3, n0
src = re.sub(r'( *)call DestroyEffect\(Caz_Fx\)\n', lambda m: m.group(0) + m.group(1) + 'call DestroyEffect(Caz_Fx2)\n' + m.group(1) + 'set Caz_Fx2 = null\n', src)
cambia_en('Obj_Limpiar', '''        if Zon_Fx[i] != null then''', '''        if Obj_Fx[i] != null then
            call DestroyEffect(Obj_Fx[i])
            set Obj_Fx[i] = null
        endif
        if Zon_Fx[i] != null then''')
cambia_en('Obj_Limpiar', '''    set Pro_U = null
''', '''    set Pro_U = null
    if Pro_Fx != null then
        call DestroyEffect(Pro_Fx)
        set Pro_Fx = null
    endif
''')
cambia_en('Mis_Muere', '''    elseif u == Pro_U and Pro_U != null then
        set Obj_On[0] = false
''', '''    elseif u == Pro_U and Pro_U != null then
        set Obj_On[0] = false
        if Pro_Fx != null then
            call DestroyEffect(Pro_Fx)
            set Pro_Fx = null
        endif
''')
cambia_en('Mis_Muere', '''            if Obj_U[i] == u and Obj_On[i] then
                set Obj_On[i] = false
''', '''            if Obj_U[i] == u and Obj_On[i] then
                set Obj_On[i] = false
                if Obj_Fx[i] != null then
                    call DestroyEffect(Obj_Fx[i])
                    set Obj_Fx[i] = null
                endif
''')
cambia_en('Mis_Texto', 'por los puntos de los enemigos."', 'por los puntos de los enemigos. Los marca un fuego morado."')
cambia_en('Mis_Texto', '\\nsin enemigos vivos dentro."', '\\nsin enemigos vivos dentro. Las marca un fuego dorado."')
cambia_en('Mis_Texto', '\\nlos enemigos irán a por él."', '\\nlos enemigos irán a por él. Lo marca un fuego verde."')
cambia_en('Mis_Texto', '\\nMátalo antes de 60 s."', '\\nLleva un fuego morado. Mátalo antes de 60 s."')

# ---- iconos de los indicadores: la orden que cambia la textura no la cumple una unidad oculta.
cambia('''// Localizadores de los objetivos de la misión''', '''// v30l: cambia la textura de una pieza aunque esté oculta (se muestra un instante, en el mismo hilo).
function Ico_Skin takes unit u, integer tex returns nothing
    local boolean h = IsUnitHidden(u)
    if h then
        call ShowUnit(u, true)
    endif
    call UserInterface_ApplySkin(u, tex)
    if h then
        call ShowUnit(u, false)
    endif
endfunction

// Color de la esfera del indicador según la misión (como su fuego).
function Mis_EsfColor takes unit u, integer t, integer a8 returns nothing
    if t == 1 then
        call SetUnitVertexColor(u, 90, 160, 255, a8)
    elseif t == 4 or t == 7 then
        call SetUnitVertexColor(u, 190, 90, 255, a8)
    elseif t == 5 then
        call SetUnitVertexColor(u, 255, 210, 60, a8)
    elseif t == 6 then
        call SetUnitVertexColor(u, 90, 255, 110, a8)
    else
        call SetUnitVertexColor(u, 255, 255, 255, a8)
    endif
endfunction

// Localizadores de los objetivos de la misión''')
cambia_en('Mst_Poner', '''                            call UserInterface_ApplySkin(u, 'DMBA')''', '''                            call Ico_Skin(u, 'DMBA')''')
cambia_en('Mst_Poner', '''                            call UserInterface_ApplySkin(u, 'DMB9')''', '''                            call Ico_Skin(u, 'DMB9')''')
cambia_en('Mis_Hud', '''        if Obj_IcoTex[p] != Mis_IcoId(Mis_Tipo) then
            set Obj_IcoTex[p] = Mis_IcoId(Mis_Tipo)
            set k = 0
            loop
                exitwhen k > 4
                call UserInterface_ApplySkin(Obj_Ico[p * 6 + k], Obj_IcoTex[p])
                set k = k + 1
            endloop
        endif''', '''        if GetLocalPlayer() == Player(p) then
            set a8 = 255
        endif
        set Obj_IcoTex[p] = Mis_IcoId(Mis_Tipo)
        set k = 0
        loop
            exitwhen k > 4
            call Ico_Skin(Obj_Ico[p * 6 + k], Obj_IcoTex[p])
            call Mis_EsfColor(Obj_Esf[p * 6 + k], Mis_Tipo, a8)
            set k = k + 1
        endloop''')
cambia_en('Mis_Hud', '''        call SetUnitVertexColor(Caz_Esf[p], 255, 90, 90, a8)''', '''        call SetUnitVertexColor(Caz_Esf[p], 190, 90, 255, a8)''')

# ---- cuadros de misión: arriba, más anchos y más bajos; icono dentro.
cambia_en('Mis_Hud', '''        set Mis_Caja[p] = Punt_Pieza(p, 600. * 412. / 400., 222. * 412. / 400., 'DS1V')''',
          '''        set Mis_Caja[p] = Punt_Pieza(p, 860. * 412. / 400., 160. * 412. / 400., 'DS1V')''')
cambia_en('Mis_Hud', '''        set Mis_Caja2[p] = Punt_Pieza(p, 600. * 412. / 400., 104. * 412. / 400., 'DS1V')''',
          '''        set Mis_Caja2[p] = Punt_Pieza(p, 860. * 412. / 400., 112. * 412. / 400., 'DS1V')''')
# El resumen y las armas MVP también con el cuadro a la vista.
cambia_en('Mis_Hud', '''    set tr = base and Punt_T < 0. and not caja and not Premio_Vis[p] and Ronda_Activa and ( Mis_Tipo != 0 or Mal_Hay(p) )''',
          '''    set tr = base and Punt_T < 0. and not Premio_Vis[p] and Ronda_Activa and ( Mis_Tipo != 0 or Mal_Hay(p) )''')
cambia_en('Mis_Hud', '''    if caja != Mis_Vis[p] then
        set Mis_Vis[p] = caja
        set k = 0
        loop
            exitwhen k > 11''', '''    if caja != Mis_Vis[p] then
        set Mis_Vis[p] = caja
        set k = 0
        loop
            exitwhen k > 5''')
cambia_en('Mis_Hud', '''            call Hud_Ver(Mis_ArmIco[p * 7 + k], caja and Arm_Tier[p * 7 + k] > 0 and Mvp_ListaN[p] > 0)''',
          '''            call Hud_Ver(Mis_ArmIco[p * 7 + k], ( caja or tr ) and Arm_Tier[p * 7 + k] > 0 and Mvp_ListaN[p] > 0)''')
cambia_en('Mis_Hud', '''        set cy = 185. + dy
        if Mis_Visto[p] != Mis_Ver then''', '''        set cy = 128. + dy
        if Mis_Visto[p] != Mis_Ver then''')
cambia_en('Mis_Hud', '''            call Mis_Pon(Mis_TT[p * 12 + 1], nom, 0.021, 255, 230, 120)''', '''            call Mis_Pon(Mis_TT[p * 12 + 1], nom, 0.019, 255, 230, 120)''')
cambia_en('Mis_Hud', '''            call Mis_Pon(Mis_TT[p * 12 + 3], "Misión larga del mapa", 0.019, 140, 210, 255)''',
          '''            call Mis_Pon(Mis_TT[p * 12 + 3], "Misión larga del mapa", 0.017, 140, 210, 255)''')
cambia_en('Mis_Hud', '''            call Mis_Pon(Mis_TT[p * 12 + 4], s + "\\nPremio: 2 mejoras del héroe para el resto del Rush", 0.016, 230, 236, 245)''',
          '''            call Mis_Pon(Mis_TT[p * 12 + 4], s + "\\nPremio: 2 mejoras del héroe para el resto del Rush", 0.015, 230, 236, 245)''')
cambia_en('Mis_Hud', '''            call Mis_Pon(Mis_TT[p * 12 + 5], s, 0.015, 255, 90, 90)
            set k = 0
            loop
                exitwhen k > 5
                set s = ""
                if k < Mvp_ListaN[p] then
                    set c = Mvp_Lista[p * 6 + k]
                    set nom = Arm_Nombre[c * 7 + IMaxBJ(1, Arm_Tier[p * 7 + c]) - 1]
                    if k == 0 then
                        set s = "|cffffcc00MVP +135 %|r\\n" + nom
                    elseif k == 1 then
                        set s = "|cffe8e8e8100 %|r\\n" + nom
                    else
                        set s = "|cffa0a0a050 %|r\\n" + nom
                    endif
                endif
                call Mis_Pon(Mis_TT[p * 12 + 6 + k], s, 0.012, 240, 236, 230)
                set k = k + 1
            endloop
        endif''', '''            call Mis_Pon(Mis_TT[p * 12 + 5], s, 0.014, 255, 90, 90)
        endif''')
cambia_en('Mis_Hud', '''        call HealthBars__Place(Mis_Caja[p], cam, 960., cy, 412.)
        call HealthBars__Place(Mis_Caja2[p], cam, 960., cy + 180., 412.)
        if Mis_Ico[p] != null then
            call HealthBars__Place(Mis_Ico[p], cam, 712., cy - 8., 398.)
        endif
        set k = 0
        loop
            exitwhen k > 11
            call s__UIText_show(Mis_TT[p * 12 + k], true, cam)
            set k = k + 1
        endloop
        call Punt_Pos(Mis_TT[p * 12], 960. - 18. * 0.024 * 235., cy - 78., 0.024)
        call Punt_Pos(Mis_TT[p * 12 + 1], 768., cy - 40., 0.021)
        call Punt_Pos(Mis_TT[p * 12 + 2], 768., cy - 14. + 17., 0.016)
        call Punt_Pos(Mis_TT[p * 12 + 3], 960. - 21. * 0.019 * 235., cy + 148., 0.019)
        call Punt_Pos(Mis_TT[p * 12 + 4], 688., cy + 192., 0.016)
        call Punt_Pos(Mis_TT[p * 12 + 5], 688., cy + 214., 0.015)
        // Armas MVP: bajo la barra de sobrecarga, en filas de 3, con su porcentaje y nombre debajo.
        set n = Mvp_ListaN[p]
        set k = 0
        loop
            exitwhen k >= n
            set c = Mvp_Lista[p * 6 + k]
            set ix = 150. + 100. * ModuloInteger(k, 3)
            set iy = 268. + 88. * (k / 3)
            call HealthBars__Place(Mis_ArmIco[p * 7 + c], cam, ix, iy, 398.)
            set nom = Arm_Nombre[c * 7 + IMaxBJ(1, Arm_Tier[p * 7 + c]) - 1]
            call Punt_Pos(Mis_TT[p * 12 + 6 + k], ix - IMaxBJ(10, StringLength(nom)) * 0.012 * 235., iy + 46., 0.012)
            set k = k + 1
        endloop
    endif''', '''        // v30l: cuadro de la wave de y 51 a 205 y el de la larga de 208 a 316 (la barra del héroe empieza en ~330).
        call HealthBars__Place(Mis_Caja[p], cam, 960., cy, 412.)
        call HealthBars__Place(Mis_Caja2[p], cam, 960., cy + 134., 412.)
        if Mis_Ico[p] != null then
            call HealthBars__Place(Mis_Ico[p], cam, 640., cy + 10., 398.)
        endif
        set k = 0
        loop
            exitwhen k > 5
            call s__UIText_show(Mis_TT[p * 12 + k], true, cam)
            set k = k + 1
        endloop
        call Punt_Pos(Mis_TT[p * 12], 960. - 18. * 0.024 * 235., cy - 38., 0.024)
        call Punt_Pos(Mis_TT[p * 12 + 1], 700., cy - 7., 0.019)
        call Punt_Pos(Mis_TT[p * 12 + 2], 700., cy + 23., 0.016)
        call Punt_Pos(Mis_TT[p * 12 + 3], 960. - 21. * 0.017 * 235., cy + 106., 0.017)
        call Punt_Pos(Mis_TT[p * 12 + 4], 640., cy + 130., 0.015)
        call Punt_Pos(Mis_TT[p * 12 + 5], 640., cy + 170., 0.014)
    endif
    // ---- v30l: armas MVP toda la wave, bajo la barra de sobrecarga, en filas de 3 con su porcentaje y nombre.
    set n = Mvp_ListaN[p]
    set caja = ( caja or tr ) and n > 0
    if caja != Mis_MvVis[p] then
        set Mis_MvVis[p] = caja
        if not caja then
            set k = 6
            loop
                exitwhen k > 11
                call Mis_TxVer(p, Mis_TT[p * 12 + k], false, cam)
                set k = k + 1
            endloop
        endif
        set Mis_MvVisto[p] = -1
    endif
    if caja then
        if Mis_MvVisto[p] != Mis_Ver then
            set Mis_MvVisto[p] = Mis_Ver
            // Sólo los texttags de las armas que hay (los textos son locales: cuentan para este cliente).
            set k = 0
            loop
                exitwhen k > 5
                call Mis_TxVer(p, Mis_TT[p * 12 + 6 + k], k < n, cam)
                if k < n then
                    set c = Mvp_Lista[p * 6 + k]
                    set nom = Arm_Nombre[c * 7 + IMaxBJ(1, Arm_Tier[p * 7 + c]) - 1]
                    if k == 0 then
                        set s = "|cffffcc00MVP +135 %|r\\n" + nom
                    elseif k == 1 then
                        set s = "|cffe8e8e8100 %|r\\n" + nom
                    else
                        set s = "|cffa0a0a050 %|r\\n" + nom
                    endif
                    call Mis_Pon(Mis_TT[p * 12 + 6 + k], s, 0.012, 240, 236, 230)
                endif
                set k = k + 1
            endloop
        endif
        set k = 0
        loop
            exitwhen k >= n
            call s__UIText_show(Mis_TT[p * 12 + 6 + k], true, cam)
            set k = k + 1
        endloop
        set k = 0
        loop
            exitwhen k >= n
            set c = Mvp_Lista[p * 6 + k]
            set ix = 150. + 100. * ModuloInteger(k, 3)
            set iy = 268. + 88. * (k / 3)
            call HealthBars__Place(Mis_ArmIco[p * 7 + c], cam, ix, iy, 398.)
            set nom = Arm_Nombre[c * 7 + IMaxBJ(1, Arm_Tier[p * 7 + c]) - 1]
            call Punt_Pos(Mis_TT[p * 12 + 6 + k], ix - IMaxBJ(10, StringLength(nom)) * 0.012 * 235., iy + 46., 0.012)
            set k = k + 1
        endloop
    endif''')
# Resumen bajo las armas MVP (o donde estaba si no hay).
cambia_en('Mis_Hud', '''            call Punt_Pos(Mis_TrTT[p * 3 + k], 30., 332. + 22. * k, 0.016)''',
          '''            if n > 0 then
                call Punt_Pos(Mis_TrTT[p * 3 + k], 30., 340. + 88. * ( ( n - 1 ) / 3 ) + 22. * k, 0.016)
            else
                call Punt_Pos(Mis_TrTT[p * 3 + k], 30., 300. + 22. * k, 0.016)
            endif''')
cambia_en('Mis_Hud', '''                set s = "Wave " + I2S(Mis_Ola) + ": " + Mis_Nombre(Mis_Tipo) + " " + Mis_ProgTx()''',
          '''                set s = "Misión de la wave " + I2S(Mis_Ola) + ": " + Mis_Nombre(Mis_Tipo) + "  " + Mis_ProgTx()''')
cambia_en('Mis_Hud', '''            set s = "Larga: cristales " + I2S(Mis_LargaProg) + "/" + I2S(Mis_LargaMeta)''',
          '''            set s = "Misión larga: cristales " + I2S(Mis_LargaProg) + "/" + I2S(Mis_LargaMeta)''')

# ---- Evo: sin Caparazón espinoso; valores «+a / +b / +c unidad» (jefe / élite / común); renglones partidos.
cambia_en('Evo_Elegir', '''    local integer x
    loop
        exitwhen i >= n
        set t[i] = a + i
        set i = i + 1
    endloop
    set i = 0''', '''    local integer x = 0
    // v30l: Caparazón espinoso (14) fuera.
    loop
        exitwhen i >= n
        if a + i != 14 then
            set t[x] = a + i
            set x = x + 1
        endif
        set i = i + 1
    endloop
    set n = x
    set i = 0''')
cambia('''function Evo_NumC takes integer c, real v returns string''', '''// v30l: «+6 / +8 / +10 % daño»: jefe / élite / común.
function Evo_Corto takes integer c, real e returns string
    local string s = ""
    local integer g = 0
    if c >= 11 then
        return "jefe y élites"
    endif
    loop
        exitwhen g > 2
        if g > 0 then
            set s = s + " / "
        endif
        if Evo_V[c * 3 + g] * e < 0.5 then
            set s = s + "0"
        else
            set s = s + "+" + I2S(R2I(Evo_V[c * 3 + g] * e + 0.5))
        endif
        set g = g + 1
    endloop
    if c <= 5 then
        return s + " % daño"
    elseif c == 6 then
        return s + " armadura"
    elseif c == 7 then
        return s + " % vida"
    elseif c == 8 then
        return s + " % vel. ataque"
    elseif c == 9 then
        return s + " % velocidad"
    endif
    return s + " vida/s"
endfunction

function Evo_NumC takes integer c, real v returns string''')
cambia_en('Evo_Sortear', '''            set Evo_CCorta[k] = "Jefe y élites"''', '''            set Evo_CCorta[k] = Evo_Corto(c, e)''')
cambia_en('Evo_Sortear', '''            set Evo_CCorta[k] = "J " + Evo_NumC(c, Evo_V[c * 3] * e) + "   É " + Evo_NumC(c, Evo_V[c * 3 + 1] * e) + "   C " + Evo_NumC(c, Evo_V[c * 3 + 2] * e)''',
          '''            set Evo_CCorta[k] = Evo_Corto(c, e)''')
cambia_en('Evo_Sortear', '''        if g == 0 then
            set Evo_Linea[g] = "|cffff6060Jefe:|r " + s''', '''        // v30l: partidos a ~60 caracteres (el texttag se parte solo a ~500 px y montaba renglones).
        if g == 0 then
            set Evo_Linea[g] = "|cffff6060Jefe:|r " + s''')
cambia_en('Evo_Sortear', '''            set Evo_Linea[g] = "|cffffe080Comunes:|r " + s
        endif''', '''            set Evo_Linea[g] = "|cffffe080Comunes:|r " + s
        endif
        set Evo_Linea[g] = Chat_Partir(Evo_Linea[g], 62, 0)''')
cambia_en('Evo_Hud', '''        set Evo_Caja[p] = Punt_Pieza(p, 600. * 412. / 400., 120. * 412. / 400., 'DS1V')''',
          '''        set Evo_Caja[p] = Punt_Pieza(p, 860. * 412. / 400., 170. * 412. / 400., 'DS1V')''')
cambia_en('Evo_Hud', '''    if Evo_Fase[p] != 1 then
        set tam = 0.011
    endif''', '''    if Evo_Fase[p] != 1 then
        set tam = 0.0115
    endif''')
cambia_en('Evo_Hud', '''                if Evo_Fase[p] == 1 then
                    set s = "|cffffcc66" + Evo_Nom[Evo_Carta[m]] + "|r|n" + Evo_CCorta[m]
                else
                    set s = "|cffffcc66" + Evo_Nom[Evo_Carta[m]] + "|r"
                endif''', '''                set s = "|cffffcc66" + Evo_Nom[Evo_Carta[m]] + "|r|n" + Evo_CCorta[m]''')
cambia_en('Evo_Hud', '''        call Mis_Pon(Evo_TT[p * 12 + 8], "Evo de los enemigos · próxima wave", 0.02, 255, 90, 90)
        if Evo_On then
            call Mis_Pon(Evo_TT[p * 12 + 9], "Evo enemiga activa", 0.014, 255, 90, 90)
        else
            call Mis_Pon(Evo_TT[p * 12 + 9], "Evo enemiga · próxima wave", 0.014, 255, 150, 150)
        endif
        call Mis_Pon(Evo_TT[p * 12 + 10], "Evo de los enemigos en esta wave", 0.018, 255, 90, 90)''',
          '''        call Mis_Pon(Evo_TT[p * 12 + 8], "Evo enemiga · próxima wave (jefe / élite / común)", 0.018, 255, 90, 90)
        if Evo_On then
            call Mis_Pon(Evo_TT[p * 12 + 9], "Evo enemiga activa (jefe / élite / común)", 0.014, 255, 90, 90)
        else
            call Mis_Pon(Evo_TT[p * 12 + 9], "Evo enemiga · próxima wave (jefe / élite / común)", 0.014, 255, 150, 150)
        endif
        call Mis_Pon(Evo_TT[p * 12 + 10], "Evo de los enemigos en esta wave", 0.017, 255, 90, 90)''')
cambia_en('Evo_Hud', '''        set x1 = 135. + 232. * ModuloInteger(k, 2) + ox
        set y1 = 640. + 46. * ( k / 2 )''', '''        set x1 = 140. + 258. * ModuloInteger(k, 2) + ox
        set y1 = 638. + 51. * ( k / 2 )''')
cambia_en('Evo_Hud', '''            set f = 1. - 0.28 * t''', '''            set f = 1. - 0.2 * t''')
cambia_en('Evo_Hud', '''            set f = 0.72
''', '''            set f = 0.8
''')
cambia_en('Evo_Hud', '''                    call Punt_Pos(Evo_TT[p * 12 + k], cx - 88. * f, cy - 6., tam)''',
          '''                    call Punt_Pos(Evo_TT[p * 12 + k], cx - 88. * f, cy + 1., tam)''')
cambia_en('Evo_Hud', '''        call Punt_Pos(Evo_TT[p * 12 + 8], 960. - 34. * 0.02 * 235., 545. - 52. - dy, 0.02)''',
          '''        call Punt_Pos(Evo_TT[p * 12 + 8], 960. - 49. * 0.018 * 235., 545. - 52. - dy, 0.018)''')
cambia_en('Evo_Hud', '''        set cy = 185. + dy
        call s__UIText_show(Evo_TT[p * 12 + 10], true, cam)
        call s__UIText_show(Evo_TT[p * 12 + 11], true, cam)
        call HealthBars__Place(Evo_Caja[p], cam, 960., cy + 302., 412.)
        call Punt_Pos(Evo_TT[p * 12 + 10], 960. - 32. * 0.018 * 235., cy + 262., 0.018)
        call Punt_Pos(Evo_TT[p * 12 + 11], 680., cy + 286. + 17. * 2., 0.015)''', '''        // v30l: debajo del héroe (de y 483 a 653), bajando y subiendo con los cuadros de arriba.
        set cy = 128. + dy
        call s__UIText_show(Evo_TT[p * 12 + 10], true, cam)
        call s__UIText_show(Evo_TT[p * 12 + 11], true, cam)
        call HealthBars__Place(Evo_Caja[p], cam, 960., cy + 440., 412.)
        call Punt_Pos(Evo_TT[p * 12 + 10], 960. - 32. * 0.017 * 235., cy + 385., 0.017)
        call Punt_Pos(Evo_TT[p * 12 + 11], 640., cy + 410., 0.015)''')

out = src.replace('\n', '\r\n') if crlf else src
Path(sys.argv[2]).write_bytes(out.encode('latin-1'))
print('v30l listo')
