#!/usr/bin/env python3
"""v23f (23/11/2026): Mutación Evo sin niveles, dos por grupo, con herencia; parte del j de v23e.

Leon, tras jugar v23d: "la mejoras de jefe ahora ya no seran por niveles, ahora sera de uno solo, como si pikearamos
los 3 niveles de golpe, ahora tendra que elejir 2 de boss 2 de elite y 2 de unidad ... mejoras de unidad beneficiara a
elite y boss, mejora de elite, beneficiara a elite y boss, y la de boss solo que queda con la de boss, ahi iria mejoras
como de vida amplificacion y tema asi".

- Sin niveles: la ganadora entra con Cua_Activa = 3 (los efectos ya escalaban con el nivel: el valor de antes × 3).
  No vuelve a salir; si un grupo se queda sin libres, se ofrecen las activas y ganar una suma otra vez 3 (refuerzo ×2).
  Pacto mutante y Purga también van de 3 en 3.
- Votación: en cada paso (jefe, élites, comunes) cada jugador marca 2 cartas; la primera queda con aro dorado
  (Cua_Primera) y la segunda cierra el paso. Cuentan los dos votos (Cua_Elegido y Cua_Elegido2). Ganan las 2 más
  votadas (empates y sin votos, al azar), en Cua_Gana[k] y Cua_Gana[3 + k].
- Herencia en Mut_Aparece: el jefe recibe las de jefe, élites y comunes; las élites, las de élites y comunes. Quedan
  sólo para comunes las de número de unidades (Promoción, Horda, Pocos pero fuertes). Vida, daño y carrera se suman
  antes de aplicarse (no se multiplican entre grupos). Último aliento y Estallido también en el jefe; Espinas en el jefe.
- 8 mutaciones nuevas: jefe 142-147 (Amplificación, Coraza ancestral, Ira, Paso firme, Gigante, Tirano) y élites
  148-149 (Élite blindada, Élite regenerante). Mut_V pasa a 38 (jefe 0-12, élites 13-21, comunes 22-37).
- Muestra de 8 s: cada columna con los 2 iconos, los 2 nombres y las 2 descripciones (mismos textos flotantes).
Uso: v23f.py ENTRADA.j SALIDA.j [prueba]
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
prueba = len(sys.argv) > 3 and sys.argv[3] == 'prueba'
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


def funcion(nombre, nuevo):
    """Sustituye la función entera (cabecera hasta su endfunction)."""
    global src
    i = src.index(f'\nfunction {nombre} takes') + 1
    assert src.count(f'\nfunction {nombre} takes') == 1, nombre
    fin = src.index('\nendfunction\n', i) + len('\nendfunction\n')
    src = src[:i] + U(nuevo.strip('\n') + '\n') + src[fin:]


# --- globales ---
cambia('integer array Cua_GanaE\n', 'integer array Cua_GanaE\n'
       '// v23f: segundo voto de cada paso, primera carta marcada (c + 1) y segundo icono de la muestra.\n'
       'integer array Cua_Elegido2\ninteger array Cua_Primera\nunit array Mut_Ico2\n')

# --- grupos e ids ---
cambia('''// v22u: ¿x es una mutación? (0-17 y 130-141).
function Mut_Es takes integer x returns boolean
    return (x >= 0 and x <= 17) or (x >= 130 and x <= 141)
endfunction''', '''// v22u: ¿x es una mutación? (0-17 y 130-141). v23f: y 142-149.
function Mut_Es takes integer x returns boolean
    return (x >= 0 and x <= 17) or (x >= 130 and x <= 149)
endfunction''')
cambia('''    if x < 4 or (x >= 130 and x <= 132) then
        return 0
    elseif x < 8 or (x >= 133 and x <= 135) then
        return 1
    endif
    return 2''', '''    // v23f: nuevas de jefe 142-147 y de élites 148-149.
    if x < 4 or (x >= 130 and x <= 132) or (x >= 142 and x <= 147) then
        return 0
    elseif x < 8 or (x >= 133 and x <= 135) or x == 148 or x == 149 then
        return 1
    endif
    return 2''')
cambia('    local integer e = Mut_V[GetRandomInt(0, 29)]\n', '    local integer e = Mut_V[GetRandomInt(0, 37)]\n')
cambia('        set e = Mut_V[GetRandomInt(0, 29)]\n', '        set e = Mut_V[GetRandomInt(0, 37)]\n')
n = src.count(" exitwhen x > 141\n")
assert n == 6, n
src = src.replace(" exitwhen x > 141\n", " exitwhen x > 149\n")
cambia('''        exitwhen i > 141
        // v22u: sólo las mutaciones (0-17 y 130-141).''', '''        exitwhen i > 149
        // v22u: sólo las mutaciones (0-17 y 130-141). v23f: y 142-149.''')

# --- Pacto mutante, Purga y textos de nivel ---
cambia('''        set e = Car_MutLibre()
        set Cua_Activa[e] = Cua_Activa[e] + 1
''', '''        set e = Car_MutLibre()
        // v23f: entera (3) o, si ya estaba, refuerzo.
        set Cua_Activa[e] = Cua_Activa[e] + 3
''')
cambia('''    set Cua_Activa[x] = Cua_Activa[x] - 1
    set Cua_ActN = IMaxBJ(0, Cua_ActN - 1)''', '''    // v23f: sin niveles: fuera entera (o un refuerzo).
    set Cua_Activa[x] = IMaxBJ(0, Cua_Activa[x] - 3)
    set Cua_ActN = IMaxBJ(0, Cua_ActN - 1)''')
cambia('''            if Cua_Activa[x] > 1 then
                set s = s + " |cffffcc00×" + I2S(Cua_Activa[x]) + "|r"
            endif''', '''            // v23f: ×2 sólo con refuerzo (cada mutación entra con 3).
            if Cua_Activa[x] > 3 then
                set s = s + " |cffffcc00×" + I2S(Cua_Activa[x] / 3) + "|r"
            endif''')
cambia('''        if Cua_Activa[x] > 1 then
            set s = s + " ×" + I2S(Cua_Activa[x])''', '''        if Cua_Activa[x] > 3 then
            set s = s + " ×" + I2S(Cua_Activa[x] / 3)''')
funcion('Mut_NivTxt', '''// v22r: nivel de la mutación x. v23f: sin niveles: marca de la primera elegida del paso o aviso de refuerzo.
function Mut_NivTxt takes integer p, integer x returns string
    if not Mut_Es(x) then
        return ""
    elseif Cua_Modo[p] == 1 and Cua_Paso[p] < 3 and Cua_Primera[p] > 0 and Cua_Elegido[p * 12 + Cua_Paso[p]] == x then
        return "|n|cffffd23cElegida · falta otra|r"
    elseif Cua_Activa[x] >= 3 then
        return "|n|cffffcc00Ya activa: refuerzo ×" + I2S(Cua_Activa[x] / 3 + 1) + "|r"
    endif
    return ""
endfunction''')
cambia('''    return Cua_PasoNom[Cua_Paso[p]]
endfunction''', '''    // v23f: dos por paso.
    if Cua_Paso[p] < 3 and Cua_Primera[p] > 0 then
        return Cua_PasoNom[Cua_Paso[p]] + " · falta 1"
    endif
    return Cua_PasoNom[Cua_Paso[p]]
endfunction''')
cambia('''    set Cua_PasoNom[0] = "Mutación Evo · jefe (1/3)"
    set Cua_PasoNom[1] = "Mutación Evo · élite (2/3)"
    set Cua_PasoNom[2] = "Mutación Evo · comunes (3/3)"''', '''    set Cua_PasoNom[0] = "Mutación Evo · jefe, elige 2 (1/3)"
    set Cua_PasoNom[1] = "Mutación Evo · élite, elige 2 (2/3)"
    set Cua_PasoNom[2] = "Mutación Evo · comunes, elige 2 (3/3)"''')

# --- votos ---
funcion('Cua_Votos', '''// v23f: cuentan los dos votos de cada paso; la primera ya cuenta mientras falta la segunda.
function Cua_Votos takes integer k, integer x returns integer
    local integer p = 0
    local integer v = 0
    loop
        exitwhen p > 11
        if Game_On[p] then
            if (Cua_Paso[p] > k or (Cua_Paso[p] == k and Cua_Primera[p] > 0)) and Cua_Elegido[p * 12 + k] == x then
                set v = v + 1
            endif
            if Cua_Paso[p] > k and Cua_Elegido2[p * 12 + k] == x then
                set v = v + 1
            endif
        endif
        set p = p + 1
    endloop
    return v
endfunction''')
cambia('''    set Cua_Elegido[p * 12 + Cua_Paso[p]] = x
    if Cua_Paso[p] >= 3 then
        // v20w:''', '''    // v23f: Mutación Evo: la primera carta del paso sólo se marca; la segunda cierra el paso.
    if Cua_Paso[p] < 3 then
        if Cua_Primera[p] == 0 and Cua_Cnt[Cua_Paso[p]] >= 2 then
            set Cua_Primera[p] = c / 2 + 1
            set Cua_Elegido[p * 12 + Cua_Paso[p]] = x
            call Cua_Ver(p)
            loop
                exitwhen q > 11
                if q != p and Cua_Open[q] and Cua_Modo[q] == 1 and Cua_Paso[q] == Cua_Paso[p] then
                    call Cua_Ver(q)
                endif
                set q = q + 1
            endloop
            return
        endif
        if Cua_Primera[p] == 0 then
            set Cua_Elegido[p * 12 + Cua_Paso[p]] = x
            set Cua_Elegido2[p * 12 + Cua_Paso[p]] = - 1
        else
            set Cua_Elegido2[p * 12 + Cua_Paso[p]] = x
        endif
        set Cua_Primera[p] = 0
    else
        set Cua_Elegido[p * 12 + Cua_Paso[p]] = x
    endif
    if Cua_Paso[p] >= 3 then
        // v20w:''')
cambia('''    set x = Cua_Item(p, c / 2)
    if Cua_Fla[p] > 0 then
        return
    endif''', '''    set x = Cua_Item(p, c / 2)
    if Cua_Fla[p] > 0 then
        return
    endif
    // v23f: la carta ya marcada en este paso no cuenta dos veces.
    if Cua_Modo[p] == 1 and Cua_Paso[p] < 3 and Cua_Primera[p] == c / 2 + 1 then
        return
    endif''')
cambia('''            call Cua_AroVer(Cua_AroA[s], aro > 0, fa, r, g, b)
        endif
        set s = s + 1''', '''            // v23f: aro dorado en la primera carta marcada del paso de Mutación Evo.
            if a > 0 and Cua_Modo[p] == 1 and Cua_Paso[p] < 3 and Cua_Primera[p] == k + 1 then
                call Cua_AroVer(Cua_AroA[s], true, a, 255, 215, 60)
            else
                call Cua_AroVer(Cua_AroA[s], aro > 0, fa, r, g, b)
            endif
        endif
        set s = s + 1''')

# --- sorteo por la lista nueva ---
cambia('''    set Cua_Cnt[0] = IMinBJ(Cua_NE, Cua_Libres(0, 7))
    call Cua_Elegir(0, 7, Cua_Cnt[0], false, 0)
    set Cua_Cnt[1] = IMinBJ(Cua_NE, Cua_Libres(7, 7))
    call Cua_Elegir(7, 7, Cua_Cnt[1], false, 5)
    set Cua_Cnt[2] = IMinBJ(Cua_NE, Cua_Libres(14, 16))
    call Cua_ElegirPeso(14, 16, Cua_Cnt[2], 10)''', '''    // v23f: jefe 0-12, élites 13-21, comunes 22-37. Con menos de 2 libres se ofrecen todas (refuerzo).
    set Cua_Cnt[0] = IMinBJ(Cua_NE, Cua_Libres(0, 13))
    call Cua_Elegir(0, 13, Cua_Cnt[0], false, 0)
    set Cua_Cnt[1] = IMinBJ(Cua_NE, Cua_Libres(13, 9))
    call Cua_Elegir(13, 9, Cua_Cnt[1], false, 5)
    set Cua_Cnt[2] = IMinBJ(Cua_NE, Cua_Libres(22, 16))
    call Cua_ElegirPeso(22, 16, Cua_Cnt[2], 10)''')
cambia('''            set HerS_Desde[p] = IMaxBJ(0, Cua_Paso[p] - 3)
            set Cua_Paso[p] = 0''', '''            set HerS_Desde[p] = IMaxBJ(0, Cua_Paso[p] - 3)
            set Cua_Paso[p] = 0
            set Cua_Primera[p] = 0''')
cambia('''    set Mut_Tope = 3
    if n == 0 then
        set Mut_Tope = 99
        return tam
    endif
    return n''', '''    set Mut_Tope = 3
    // v23f: hacen falta 2 por paso.
    if n < 2 then
        set Mut_Tope = 99
        return tam
    endif
    return n''')

# --- recuento: 2 ganadoras ---
funcion('Cua_Recuento', '''// v23f: ganadora del paso k sin la casilla fuera, en la ranura slot de Cua_Gana (- 1 si no hay). Más votada; empate
// al azar entre las empatadas; sin votos, al azar.
function Cua_GanaUna takes integer k, integer fuera, integer slot returns integer
    local integer c = 0
    local integer m = - 1
    local integer n = 0
    local integer r
    loop
        exitwhen c >= Cua_Cnt[k]
        if c != fuera then
            set m = IMaxBJ(m, Cua_Votos(k, Cua_Cand[k * 5 + c]))
        endif
        set c = c + 1
    endloop
    set Cua_Gana[slot] = - 1
    if m < 0 then
        return - 1
    endif
    set c = 0
    loop
        exitwhen c >= Cua_Cnt[k]
        if c != fuera and Cua_Votos(k, Cua_Cand[k * 5 + c]) == m then
            set n = n + 1
        endif
        set c = c + 1
    endloop
    set r = GetRandomInt(1, n)
    set c = 0
    loop
        if c != fuera and Cua_Votos(k, Cua_Cand[k * 5 + c]) == m then
            set r = r - 1
        endif
        exitwhen r <= 0
        set c = c + 1
    endloop
    set Cua_Gana[slot] = Cua_Cand[k * 5 + c]
    set Cua_GanaV[slot] = m
    set Cua_GanaE[slot] = 0
    if m == 0 then
        set Cua_GanaE[slot] = 2
    elseif n > 1 then
        set Cua_GanaE[slot] = 1
    endif
    return c
endfunction

// v23f: entera de golpe (3); si ya estaba (grupo agotado), refuerzo.
function Mut_Activar takes integer x returns nothing
    if x < 0 then
        return
    endif
    if Cua_Activa[x] < 3 then
        set Cua_Activa[x] = 3
    else
        set Cua_Activa[x] = Cua_Activa[x] + 3
    endif
    set Cua_ActN = Cua_ActN + 1
endfunction

// v18o, fase 8: recuento de Mutación Evo al acabar el descanso (código común). v23f: 2 ganadoras por grupo, la
// primera en Cua_Gana[k] y la segunda en Cua_Gana[3 + k].
function Cua_Recuento takes nothing returns nothing
    local integer k = 0
    local integer c
    loop
        exitwhen k > 2
        set c = Cua_GanaUna(k, - 1, k)
        call Cua_GanaUna(k, c, 3 + k)
        call Mut_Activar(Cua_Gana[k])
        call Mut_Activar(Cua_Gana[3 + k])
        set k = k + 1
    endloop
endfunction''')
cambia('''    local string s = "|cffff5064" + Cua_Nom[Cua_Gana[0]] + "|r, |cffff5064" + Cua_Nom[Cua_Gana[1]] + "|r, |cffff5064" + Cua_Nom[Cua_Gana[2]] + "|r"
''', '''    local string s = Mut_GanaNom(0, "|cffff5064", "|r, ") + "|r, " + Mut_GanaNom(1, "|cffff5064", "|r, ") + "|r, " + Mut_GanaNom(2, "|cffff5064", "|r, ") + "|r"
''')

# --- muestra: 2 iconos, nombres y descripciones por columna ---
cambia('''// v18r: cuadro central de la Mutación Evo (como el de puntuación)''', '''// v23f: nombres (a + nom + sep + a + nom) y descripciones de las ganadoras de la columna k (0 jefe, 1 élites, 2 comunes).
function Mut_GanaNom takes integer k, string a, string sep returns string
    local string s = ""
    if Cua_Gana[k] >= 0 then
        set s = a + Cua_Nom[Cua_Gana[k]]
    endif
    if Cua_Gana[3 + k] >= 0 then
        set s = s + sep + a + Cua_Nom[Cua_Gana[3 + k]]
    endif
    return s
endfunction

function Mut_GanaDes takes integer k returns string
    local string s = ""
    if Cua_Gana[k] >= 0 then
        set s = Cua_Des[Cua_Gana[k]]
    endif
    if Cua_Gana[3 + k] >= 0 then
        set s = s + "|n|n" + Cua_Des[Cua_Gana[3 + k]]
    endif
    return s
endfunction

// v23f: tamaño de letra del nombre doble de la columna k para caber en 250 px (ancho ~ largo × tamaño × 470).
function Mut_NomTam takes integer k returns real
    return RMinBJ(0.018, 250. / (470. * RMaxBJ(1., StringLength(Mut_GanaNom(k, "", " · ")))))
endfunction

// v18r: cuadro central de la Mutación Evo (como el de puntuación)''')
cambia('''        set Mut_Caja[p * 3 + k] = Punt_Pieza(p, 270. * 412. / 400., 130. * 412. / 400., 'DS1W')''',
       '''        // v23f: caja de descripciones más alta (dos descripciones).
        set Mut_Caja[p * 3 + k] = Punt_Pieza(p, 270. * 412. / 400., 250. * 412. / 400., 'DS1W')''')
cambia('''        set Mut_Ico[p * 3 + k] = Punt_Pieza(p, 128. * 398. / 400., 128. * 398. / 400., 'DC00')
        set k = k + 1''', '''        set Mut_Ico[p * 3 + k] = Punt_Pieza(p, 108. * 398. / 400., 108. * 398. / 400., 'DC00')
        set Mut_Ico2[p * 3 + k] = Punt_Pieza(p, 108. * 398. / 400., 108. * 398. / 400., 'DC00')
        set k = k + 1''')
cambia('''            call JefeTx_Texto(Mut_TT[p * 4 + 1 + k], s__UIText_text[Mut_TT[p * 4 + 1 + k]], Cua_Nom[Cua_Gana[k]], 0.02)
            if Mut_DT[p * 3 + k] != 0 then
                call JefeTx_Texto(Mut_DT[p * 3 + k], s__UIText_text[Mut_DT[p * 3 + k]], Cua_Des[Cua_Gana[k]], 0.016)
            endif''', '''            // v23f: las dos ganadoras de la columna.
            call JefeTx_Texto(Mut_TT[p * 4 + 1 + k], s__UIText_text[Mut_TT[p * 4 + 1 + k]], Mut_GanaNom(k, "", " · "), Mut_NomTam(k))
            if Mut_DT[p * 3 + k] != 0 then
                call JefeTx_Texto(Mut_DT[p * 3 + k], s__UIText_text[Mut_DT[p * 3 + k]], Mut_GanaDes(k), 0.0145)
            endif''')
cambia('''        call Hud_Ver(Mut_Ico[p * 3 + k], shown)
''', '''        call Hud_Ver(Mut_Ico[p * 3 + k], shown and Cua_Gana[k] >= 0)
        call Hud_Ver(Mut_Ico2[p * 3 + k], shown and Cua_Gana[3 + k] >= 0)
''')
cambia('''        call HealthBars__Place(Mut_Ico[p * 3 + k], cam, cx, 360. + dy, 398.)
        call HealthBars__Place(Mut_Caja[p * 3 + k], cam, cx, 600. + dy, 412.)
        set s = Cua_Nom[Cua_Gana[k]]
        call Punt_Pos(Mut_TT[p * 4 + 1 + k], cx - StringLength(s) * 0.02 * 235., 478. + dy, 0.02)
        if Mut_DT[p * 3 + k] != 0 then
            call Punt_Pos(Mut_DT[p * 3 + k], cx - 112., 588. + dy, 0.016)
        endif''', '''        // v23f: dos iconos lado a lado, nombre doble y caja con las dos descripciones.
        call HealthBars__Place(Mut_Ico[p * 3 + k], cam, cx - 62., 360. + dy, 398.)
        call HealthBars__Place(Mut_Ico2[p * 3 + k], cam, cx + 62., 360. + dy, 398.)
        call HealthBars__Place(Mut_Caja[p * 3 + k], cam, cx, 660. + dy, 412.)
        set s = Mut_GanaNom(k, "", " · ")
        call Punt_Pos(Mut_TT[p * 4 + 1 + k], cx - StringLength(s) * Mut_NomTam(k) * 235., 478. + dy, Mut_NomTam(k))
        if Mut_DT[p * 3 + k] != 0 then
            call Punt_Pos(Mut_DT[p * 3 + k], cx - 118., 560. + dy, 0.0145)
        endif''')
cambia('''                call RemoveUnit(Mut_Ico[p * 3 + k])
                set Mut_Ico[p * 3 + k] = Punt_Pieza(p, 128. * 398. / 400., 128. * 398. / 400., Cua_Tex[Cua_Gana[k]])''',
       '''                // v23f: los dos iconos de la columna (Cua_Gana[3 + k] puede faltar: - 1).
                call RemoveUnit(Mut_Ico[p * 3 + k])
                call RemoveUnit(Mut_Ico2[p * 3 + k])
                set Mut_Ico[p * 3 + k] = Punt_Pieza(p, 108. * 398. / 400., 108. * 398. / 400., Pan_Tex(IMaxBJ(0, Cua_Gana[k])))
                set Mut_Ico2[p * 3 + k] = Punt_Pieza(p, 108. * 398. / 400., 108. * 398. / 400., Pan_Tex(IMaxBJ(0, Cua_Gana[3 + k])))''')
assert src.index('function Pan_Tex takes') < src.index('function Cua_MuestraEmpezar takes')
assert src.index('function Mut_GanaNom takes') < src.index('function Cua_MuestraFin takes')

# --- efectos: herencia y nuevas ---
cambia('''// v18x: efectos de la Mutación Evo al salir cada unidad de la wave (código común).
function Mut_Aparece takes nothing returns nothing''', '''// v23f: daño medio aproximado para los bonos de daño: comunes y élites, Sup_Base; jefes, 2,5 × el común de su tipo
// (objetos_v14g: ua1b del jefe = 2,5 × el del común).
function Mut_DanoBase takes integer id returns real
    local integer k = DevFuego_Tipo(id)
    if k >= 0 and not (id >= 'ne00' and id <= 'ne09') then
        return 2.5 * Sup_Base(Sup_Comun(k))
    endif
    return Sup_Base(id)
endfunction

// v18x: efectos de la Mutación Evo al salir cada unidad de la wave (código común).
function Mut_Aparece_v23e takes nothing returns nothing''')
assert src.index('function DevFuego_Tipo takes') < src.index('function Mut_DanoBase takes')
funcion('Mut_Aparece_v23e', '''// v23f: Mutación Evo al salir cada unidad (código común). g: 0 jefe, 1 élite, 2 común. El jefe recibe las de jefe,
// élites y comunes; las élites, las de élites y comunes (Leon). Vida, daño, carrera, armadura, ataque y regeneración se
// suman y se aplican al final (antes se aplicaban por separado y sólo a su grupo). Cada mutación entra con nivel 3.
function Mut_Aparece takes nothing returns nothing
    local unit u = GetWaveEventUnit()
    local integer id = GetUnitTypeId(u)
    local integer k = Mut_Comun(id)
    local integer g = 2
    local integer n
    local integer j
    local integer arm = 0
    local integer ata = 0
    local real f = 0.
    local real d = 0.
    local real v = 1.
    local real reg = 0.
    local real t = TimerGetElapsed(s__RapidPair_clock) - Mut_Inicio
    if u == null or not UnitAlive(u) then
        set u = null
        return
    endif
    if IsWaveEventBoss() and ((id >= 'nj00' and id <= 'nj09') or id == 'nj0A') then
        set g = 0
        set k = DevFuego_Tipo(id)
    elseif id >= 'ne00' and id <= 'ne09' then
        set g = 1
        set k = id - 'ne00'
    elseif k < 0 then
        set u = null
        return
    endif
    // Jefe.
    if g == 0 then
        set Mut_Furia = false
        if Cua_Activa[0] > 0 then
            set Mut_Cuenta[0] = Mut_Cuenta[0] + 1
            set f = f + 0.3 * Cua_Activa[0]
        endif
        set n = Cua_Activa[3]
        if n > 0 then
            set Mut_Cuenta[3] = Mut_Cuenta[3] + 1
            set j = 0
            loop
                exitwhen j >= 2 * n
                call UnitAddAbility(u, Sup_PaId[Sup_PaAzar()])
                set j = j + 1
            endloop
            call BM_Add(u, 1, Sup_Valor(0, Ronda_Numero) * n)
            call SaveEffectHandle(DevFuego_HT, GetHandleId(u), 1, AddSpecialEffectTarget("Abilities\\\\Spells\\\\Undead\\\\UnholyFrenzy\\\\UnholyFrenzyTarget.mdl", u, "overhead"))
        endif
        if Cua_Activa[1] > 0 then
            set Mut_Cuenta[1] = Mut_Cuenta[1] + 1
            call Mut_Elites(DevWave_NTipos - 1, 980, 2 * Cua_Activa[1])
        endif
        if Cua_Activa[130] > 0 then
            set Mut_Cuenta[130] = Mut_Cuenta[130] + 1
            set arm = arm + 5 * Cua_Activa[130]
        endif
        if Cua_Activa[131] > 0 then
            set Mut_Cuenta[131] = Mut_Cuenta[131] + 1
            set reg = reg + 0.005 * Cua_Activa[131]
        endif
        if Cua_Activa[132] > 0 then
            set Mut_Cuenta[132] = Mut_Cuenta[132] + 1
            set ata = ata + 20 * Cua_Activa[132]
            set v = v + 0.15 * Cua_Activa[132]
        endif
        // v23f: nuevas (valores a nivel 3).
        if Cua_Activa[142] > 0 then
            set Mut_Cuenta[142] = Mut_Cuenta[142] + 1
            set d = d + 0.2 * Cua_Activa[142]
        endif
        if Cua_Activa[143] > 0 then
            set Mut_Cuenta[143] = Mut_Cuenta[143] + 1
            set arm = arm + 3 * Cua_Activa[143]
            set f = f + 0.1 * Cua_Activa[143]
        endif
        if Cua_Activa[144] > 0 then
            set Mut_Cuenta[144] = Mut_Cuenta[144] + 1
            set ata = ata + 15 * Cua_Activa[144]
        endif
        if Cua_Activa[145] > 0 then
            set Mut_Cuenta[145] = Mut_Cuenta[145] + 1
            set v = v + 0.1 * Cua_Activa[145]
        endif
        if Cua_Activa[146] > 0 then
            set Mut_Cuenta[146] = Mut_Cuenta[146] + 1
            set f = f + 0.15 * Cua_Activa[146]
            set d = d + 0.1 * Cua_Activa[146]
        endif
        if Cua_Activa[147] > 0 then
            set Mut_Cuenta[147] = Mut_Cuenta[147] + 1
            set f = f + 0.2 * Cua_Activa[147] / 3.
            set d = d + 0.2 * Cua_Activa[147] / 3.
            set v = v + 0.2 * Cua_Activa[147] / 3.
            set ata = ata + 20 * Cua_Activa[147] / 3
        endif
    endif
    // Élites (también el jefe).
    if g <= 1 then
        if Cua_Activa[133] > 0 then
            set Mut_Cuenta[133] = Mut_Cuenta[133] + 1
            set f = f + 0.4 * Cua_Activa[133]
        endif
        if Cua_Activa[134] > 0 then
            set Mut_Cuenta[134] = Mut_Cuenta[134] + 1
            set d = d + 0.3 * Cua_Activa[134]
        endif
        if Cua_Activa[135] > 0 then
            set Mut_Cuenta[135] = Mut_Cuenta[135] + 1
            set ata = ata + 20 * Cua_Activa[135]
            set v = v + 0.2 * Cua_Activa[135]
        endif
        if Cua_Activa[148] > 0 then
            set Mut_Cuenta[148] = Mut_Cuenta[148] + 1
            set arm = arm + 2 * Cua_Activa[148]
        endif
        if Cua_Activa[149] > 0 then
            set Mut_Cuenta[149] = Mut_Cuenta[149] + 1
            set reg = reg + 0.005 * Cua_Activa[149]
        endif
        // v19u: Espinas (v23f: también el jefe).
        if Cua_Activa[13] > 0 then
            if Esp_Tr == null then
                set Esp_Tr = CreateTrigger()
                call TriggerAddAction(Esp_Tr, function Esp_Dano)
            endif
            call TriggerRegisterUnitEvent(Esp_Tr, u, EVENT_UNIT_DAMAGED)
            set Esp_N = Esp_N + 1
            set Mut_Cuenta[13] = Mut_Cuenta[13] + 1
        endif
        set n = Cua_Activa[6]
        if n > 0 then
            set Mut_Cuenta[6] = Mut_Cuenta[6] + 1
            set j = 0
            loop
                exitwhen j >= n
                call UnitAddAbility(u, Sup_PaId[Sup_PaAzar()])
                set j = j + 1
            endloop
        endif
    endif
    // Comunes (también élites y jefe). Promoción, Horda y Pocos pero fuertes cambian el número: sólo comunes.
    if g == 2 then
        if Cua_Activa[5] > 0 and GetRandomInt(1, 100) <= 10 * Cua_Activa[5] then
            set Mut_Cuenta[5] = Mut_Cuenta[5] + 1
            set f = f + 2.
            set d = d + 0.5
            if not HaveSavedHandle(DevFuego_HT, GetHandleId(u), 0) then
                call SaveEffectHandle(DevFuego_HT, GetHandleId(u), 0, AddSpecialEffectTarget("war3mapImported\\\\BurningRage" + I2S(k + 1) + ".mdx", u, "overhead"))
            endif
        endif
        if Cua_Activa[12] > 0 then
            set Mut_Cuenta[12] = Mut_Cuenta[12] + 1
            set f = f + Cua_Activa[12]
            set d = d + Cua_Activa[12]
        endif
    endif
    if Cua_Activa[8] > 0 then
        set Mut_Cuenta[8] = Mut_Cuenta[8] + 1
        set f = f + 0.25 * Cua_Activa[8]
    endif
    if Cua_Activa[9] > 0 then
        set Mut_Cuenta[9] = Mut_Cuenta[9] + 1
        set v = v + 0.2 * Cua_Activa[9]
    endif
    if Cua_Activa[10] > 0 and k <= 2 then
        set Mut_Cuenta[10] = Mut_Cuenta[10] + 1
        set f = f + 0.6 * Cua_Activa[10]
        set d = d + 0.5 * Cua_Activa[10]
    endif
    if Cua_Activa[13] > 0 and (k == 2 or k == 8 or k == 9) then
        set Mut_Cuenta[13] = Mut_Cuenta[13] + 1
        set arm = arm + 3 * Cua_Activa[13]
    endif
    if Cua_Activa[14] > 0 and (k == 2 or k == 4 or k == 5 or k == 7) then
        set Mut_Cuenta[14] = Mut_Cuenta[14] + 1
        set ata = ata + 25 * Cua_Activa[14]
    endif
    if Cua_Activa[15] > 0 and k == 4 then
        set Mut_Cuenta[15] = Mut_Cuenta[15] + 1
        set ata = ata + 30 * Cua_Activa[15]
        set v = v + 0.3 * Cua_Activa[15]
    endif
    if Cua_Activa[16] > 0 and t < 10. then
        set Mut_Cuenta[16] = Mut_Cuenta[16] + 1
        set v = v + 0.3 * Cua_Activa[16]
    endif
    if Cua_Activa[136] > 0 then
        set Mut_Cuenta[136] = Mut_Cuenta[136] + 1
        set arm = arm + 2 * Cua_Activa[136]
    endif
    if Cua_Activa[137] > 0 then
        set Mut_Cuenta[137] = Mut_Cuenta[137] + 1
        set d = d + 0.2 * Cua_Activa[137]
    endif
    if Cua_Activa[138] > 0 then
        set Mut_Cuenta[138] = Mut_Cuenta[138] + 1
        set ata = ata + 15 * Cua_Activa[138]
    endif
    if Cua_Activa[139] > 0 and k != 2 and k != 4 and k != 5 and k != 7 then
        set Mut_Cuenta[139] = Mut_Cuenta[139] + 1
        set f = f + 0.35 * Cua_Activa[139]
        set v = v + 0.1 * Cua_Activa[139]
    endif
    if Cua_Activa[140] > 0 and t >= 30. then
        set Mut_Cuenta[140] = Mut_Cuenta[140] + 1
        set f = f + 0.3 * Cua_Activa[140]
        set d = d + 0.2 * Cua_Activa[140]
    endif
    if Cua_Activa[17] > 0 then
        set Mut_Cuenta[17] = Mut_Cuenta[17] + 1
        set reg = reg + 0.01 * Cua_Activa[17]
    endif
    // Todo junto: vida primero (la regeneración va con la vida ya ajustada).
    call Mut_Vida(u, f)
    if d > 0. then
        call BM_Add(u, 1, R2I(Mut_DanoBase(id) * d + 0.5))
    endif
    if arm > 0 then
        call BM_Add(u, 0, arm)
    endif
    if ata > 0 then
        call BM_Add(u, 3, ata)
    endif
    if reg > 0. then
        call BM_Add(u, 2, IMaxBJ(1, R2I(GetUnitState(u, UNIT_STATE_MAX_LIFE) * reg + 0.5)))
    endif
    call Mut_Velocidad(u, v)
    set u = null
endfunction''')
cambia('''    if not WaveEventIsRetired and u != null and Cua_Activa[141] > 0 and Mut_Comun(id) >= 0 and GetRandomInt(1, 100) <= 10 * Cua_Activa[141] then''',
       '''    // v23f: también élites y jefe.
    if not WaveEventIsRetired and u != null and Cua_Activa[141] > 0 and (Mut_Comun(id) >= 0 or DevFuego_Tipo(id) >= 0) and GetRandomInt(1, 100) <= 10 * Cua_Activa[141] then''')
cambia('''    if WaveEventIsRetired or u == null or Cua_Activa[7] <= 0 or id < 'ne00' or id > 'ne09' then''',
       '''    // v23f: Último aliento también en el jefe.
    if WaveEventIsRetired or u == null or Cua_Activa[7] <= 0 or DevFuego_Tipo(id) < 0 then''')

# --- textos (valores enteros, nivel 3) y nuevas ---
DES = {
    0: 'El jefe tiene|n+90 % de vida.',
    1: 'El jefe llega con|n6 élites a su lado.',
    2: 'Con media vida, el jefe|nataca +150 % y corre +90 %.',
    3: 'El jefe gana 6 mejoras|nde súper élite.',
    4: 'Aparecen 3 élites más|npor tipo en la oleada.',
    5: 'El 30 % de los comunes|nse vuelve élite.',
    6: 'Élites y jefe ganan 3|npasivas de súper élite.',
    7: 'Al morir, élites y jefe|nsueltan una explosión.',
    8: 'Comunes, élites y jefe|ntienen +75 % de vida.',
    9: 'Comunes, élites y jefe|ncorren un 60 % más.',
    10: 'Los 3 tipos más viejos:|n+180 % vida, +150 % daño.',
    11: 'La oleada trae|nun 60 % más de unidades.',
    12: 'Un cuarto de unidades,|ncon ×4 de vida y daño.',
    13: 'Élites y jefe devuelven 24 %;|nrondas 3, 9 y 10 +9 arm.',
    14: 'Los de distancia atacan|nun 75 % más rápido.',
    15: 'Los Negromancer atacan y|ncorren un 90 % más.',
    16: 'La oleada sale antes y|nlos primeros corren +90 %.',
    17: 'Todos recuperan|n3 % de vida por segundo.',
    130: 'El jefe tiene|n+15 de armadura.',
    131: 'El jefe recupera|n1,5 % de vida por segundo.',
    132: 'El jefe ataca un 60 %|ny corre un 45 % más.',
    133: 'Élites y jefe tienen|n+120 % de vida.',
    134: 'Élites y jefe hacen|nun 90 % más de daño.',
    135: 'Élites y jefe corren y|natacan un 60 % más.',
    136: 'Todos tienen|n+6 de armadura.',
    137: 'Todos hacen|nun 60 % más de daño.',
    138: 'Todos atacan|nun 45 % más rápido.',
    139: 'Cuerpo a cuerpo: +105 %|nde vida y +30 % carrera.',
    140: 'Pasados 30 s, los que salen|ntienen +90 % vida y +60 % daño.',
    141: 'El 30 % de los enemigos|nexplota al morir.',
}
for x, d in DES.items():
    pat = re.compile(r'(    set Cua_Des\[' + str(x) + r'\] = ")[^"\n]*(")')
    assert len(pat.findall(src)) == 1, x
    src = pat.sub(lambda m: m.group(1) + U(d) + m.group(2), src)
NUEVAS = [(142, 'Amplificación', 'El jefe hace|nun 60 % más de daño.', 'DC04'),
          (143, 'Coraza ancestral', 'El jefe: +9 de armadura|ny +30 % de vida.', 'DC00'),
          (144, 'Ira', 'El jefe ataca|nun 45 % más rápido.', 'DC06'),
          (145, 'Paso firme', 'El jefe corre|nun 30 % más.', 'DC01'),
          (146, 'Gigante', 'El jefe: +45 % de vida|ny +30 % de daño.', 'DC05'),
          (147, 'Tirano', 'El jefe: +20 % de vida, daño,|ncarrera y ataque.', 'DC0E'),
          (148, 'Élite blindada', 'Élites y jefe tienen|n+6 de armadura.', 'DC00'),
          (149, 'Élite regenerante', 'Élites y jefe recuperan|n1,5 % de vida por segundo.', 'DC09')]
txt = ''.join(f'    set Cua_Nom[{x}] = "{nom}"\n    set Cua_Des[{x}] = "{d}"\n    set Cua_Tex[{x}] = \'{t}\'\n'
              for x, nom, d, t in NUEVAS)
V = [0, 1, 2, 3, 130, 131, 132, 142, 143, 144, 145, 146, 147,
     4, 5, 6, 7, 133, 134, 135, 148, 149,
     8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 136, 137, 138, 139, 140, 141]
assert len(V) == 38 and len(set(V)) == 38
i = src.index('    set Mut_V[0] = 0\n')
fin = src.index('    set Mut_V[29] = 141\n') + len('    set Mut_V[29] = 141\n')
assert src[i:fin].count('set Mut_V[') == 30
src = src[:i] + U('    // v23f: 8 nuevas (jefe 142-147, élites 148-149) y lista de 38.\n' + txt) + \
    ''.join(f'    set Mut_V[{k}] = {x}\n' for k, x in enumerate(V)) + src[fin:]
cambia('// v22u: lista virtual de mutaciones para el sorteo (jefe 0-6, élites 7-13, comunes 14-29).',
       '// v22u: lista virtual de mutaciones para el sorteo (jefe 0-6, élites 7-13, comunes 14-29). v23f: jefe 0-12, élites\n'
       '// 13-21, comunes 22-37.')


# --- Tauren (Leon tras v23d: "el ulti no se ejecutaba, la piedra no daba rebote, la Q no hacia recorrida") ---
# Causa: main fija los límites de cámara antiguos (Y hasta 9728) y de ahí sale bj_mapInitialPlayableArea, pero la arena
# de la ciudad está en Y 12288..23040 (el w3i ya llega a 24064). Cop_Dentro era falso en toda la arena: la Embestida no
# avanzaba, la Roca no botaba y el Bombardeo no soltaba piedras. También afectaba a DevWave_Libre (aparición cercana),
# Rs_Paso, Jun_Dentro, Dcp_Lanzar y G2F_WAVE. Se corrige al final de main con el área jugable del w3i (199 × 245
# casillas), después de las inicializaciones (el reciclador de misiles sigue aparcando donde antes).
cambia('    call ExecuteFunc("BM_Init")\nendfunction\n',
       '    call ExecuteFunc("BM_Init")\n'
       '    // v23f: área jugable real del w3i (la arena de la ciudad quedaba fuera, Y > 9728).\n'
       '    set bj_mapInitialPlayableArea = Rect(-13440.0, -7296.0, 12032.0, 24064.0)\nendfunction\n')
# Mejora: el golpe final de la Embestida aturde 1 s y las piedras del Bombardeo ralentizan 1,2 s.
cambia('        set Cop_oEmp = 150.\n'
       '        call Cop_Sumar(i, Cop_Area(Cop_P[i], null, Cop_A[i], Cop_TX[i], Cop_TY[i], 260., 500.))\n',
       '        set Cop_oEmp = 150.\n'
       '        // v23f: aturde 1 s.\n'
       '        set Cop_oAtu = 1.\n'
       '        call Cop_Sumar(i, Cop_Area(Cop_P[i], null, Cop_A[i], Cop_TX[i], Cop_TY[i], 260., 500.))\n')
cambia('        call Cop_Anillo(Cop_X[i], Cop_Y[i], 300., 6)\n'
       '        set Bom_Golpes[p] = Bom_Golpes[p] + Cop_Area(p, null, 0., Cop_X[i], Cop_Y[i], 450., Cop_D[i])\n',
       '        // v23f: ralentiza 1,2 s.\n'
       '        set Cop_oFre = 1.2\n'
       '        call Cop_Anillo(Cop_X[i], Cop_Y[i], 300., 6)\n'
       '        set Bom_Golpes[p] = Bom_Golpes[p] + Cop_Area(p, null, 0., Cop_X[i], Cop_Y[i], 450., Cop_D[i])\n')

if prueba:
    n = src.count('lat\\\\v23e-')
    assert n > 0
    cambia('lat\\\\v23e-', 'lat\\\\v23f-', n)
    if 'v23e-don.txt' in src:
        cambia('v23e-don.txt', 'v23f-don.txt', src.count('v23e-don.txt'))
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v23f', 'prueba' if prueba else 'normal')
