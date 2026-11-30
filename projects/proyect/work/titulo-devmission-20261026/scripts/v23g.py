#!/usr/bin/env python3
"""v23g (23/11/2026): parte del j de los cambios de Leon tras jugar v23f.

Leon: "mejor, hay que corregir la arquitectura de vista de los resultados con 2 mejoras, en el nombre de barra de vida
del jefe hay que mandarlo un poco mas arriba, mas cerca a la barra / la mejoras de unidades normales, para elite y boss
solo ira un 35%, de elite, para boss ira 50% ... ahora los pulls siempre seran los mismos, hasta las que se ganen en el
mvp rachas y otras fuente, la rareza a ganar sera en base a la suerte ahora, la compra de barajas de bajo media y alta
se cambiara a solo 2. comprar baraja de armas y la otra de habilidades, con la economia de cada wave debe solo alcanzar
para comprar 2 pull ... hay que reducir los danios de pegue". Elegido después: enemigos -50 %, oro fijo por wave.

1. Resultado de la votación: cada descripción lleva delante el nombre de su mutación (en dorado) y el bloque se coloca
   según su número de renglones (el texttag crece hacia arriba desde su último renglón): en v23f el texto subía hasta el
   cuadro de los iconos.
2. Nombre del jefe bajo la barra: de y 192 a 170.
3. Mutaciones fuera de su categoría: las de comunes valen el 35 % en élites y jefe; las de élite, el 50 % en el jefe
   (vida, daño, velocidad, armadura, ataque, regeneración, pasivas al azar y las explosiones al morir).
4. Pulls: First blood, MVP, rachas y las barajas compradas son el mismo pull: calidad por suerte (Her_TiraCalBruto, sin
   mínimo) y la misma probabilidad de carta rara (Rara_Poner con 0). Al refrescar, igual.
5. Compra: dos botones, "Baraja de armas" (bajo Armas: una elección más de Armas, hasta 8) y "Baraja de habilidades"
   (bajo Habilidades: un paso más del héroe, hasta 5 extra), 100 de oro cada una. La cola de pulls de v20z queda sin uso.
6. Economía: 200 de oro al ganar cada wave (2 barajas); sin oro por baja ni en las bolsas (siguen dando +1 de suerte
   cada 5); 0 de oro al empezar. Botín, Codicia y Bolsa doble dejan de salir (sólo daban oro de bolsas).
7. Sup_Base: medias nuevas del daño de los comunes (objetos_v23g.py: -50 %).
Uso: v23g.py ENTRADA.j SALIDA.j MEDIAS.json [prueba]
"""
import json
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
medias = json.loads(Path(sys.argv[3]).read_text())
prueba = len(sys.argv) > 4 and sys.argv[4] == 'prueba'
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


def funcion(nombre, nuevo):
    """Sustituye la función entera."""
    global src
    i = src.index(f'\nfunction {nombre} takes') + 1
    assert src.count(f'\nfunction {nombre} takes') == 1, nombre
    fin = src.index('\nendfunction\n', i) + len('\nendfunction\n')
    src = src[:i] + U(nuevo.strip('\n') + '\n') + src[fin:]


# --- 1) Resultado de la votación ---
funcion('Mut_GanaDes', '''
function Mut_GanaDes takes integer k returns string
    local string s = ""
    // v23g: cada descripción con el nombre de su mutación delante.
    if Cua_Gana[k] >= 0 then
        set s = "|cffffcc00" + Cua_Nom[Cua_Gana[k]] + "|r|n" + Cua_Des[Cua_Gana[k]]
    endif
    if Cua_Gana[3 + k] >= 0 then
        set s = s + "|n|n|cffffcc00" + Cua_Nom[Cua_Gana[3 + k]] + "|r|n" + Cua_Des[Cua_Gana[3 + k]]
    endif
    return s
endfunction

// v23g: renglones de un texto (|n).
function Mut_Lineas takes string s returns integer
    local integer n = 1
    local integer i = 0
    local integer l = StringLength(s)
    loop
        exitwhen i >= l - 1
        if SubString(s, i, i + 2) == "|n" then
            set n = n + 1
        endif
        set i = i + 1
    endloop
    return n
endfunction
''')
cambia('''            call Punt_Pos(Mut_DT[p * 3 + k], cx - 118., 560. + dy, 0.0145)
''', '''            // v23g: el texttag crece hacia arriba desde su último renglón (15 px a 0,0145): el primero queda en 565.
            call Punt_Pos(Mut_DT[p * 3 + k], cx - 118., 565. + 15. * (Mut_Lineas(Mut_GanaDes(k)) - 1) + dy, 0.0145)
''')

# --- 2) Nombre del jefe más cerca de la barra ---
cambia('        call HealthBars__Place(JefeBarra_Nombre[p], cam, 1563. + dx, 192., 390.)\n',
       '        // v23g: más cerca de la barra (antes 192).\n'
       '        call HealthBars__Place(JefeBarra_Nombre[p], cam, 1563. + dx, 170., 390.)\n')

# --- 3) Mutaciones al 35 % / 50 % fuera de su categoría ---
cambia('''    local real reg = 0.
    local real t = TimerGetElapsed(s__RapidPair_clock) - Mut_Inicio
''', '''    local real reg = 0.
    local real t = TimerGetElapsed(s__RapidPair_clock) - Mut_Inicio
    // v23g: lo sumado antes de cada bloque, para dejar lo de otra categoría al 35 % (comunes) o al 50 % (élites).
    local real sf
    local real sd
    local real sv
    local real sr
    local integer sa
    local integer st
    local real fac
''')
cambia('''    // Élites (también el jefe).
    if g <= 1 then
''', '''    // Élites (también el jefe, v23g: al 50 %).
    set sf = f
    set sd = d
    set sv = v
    set sr = reg
    set sa = arm
    set st = ata
    if g <= 1 then
''')
cambia('''        set n = Cua_Activa[6]
        if n > 0 then
            set Mut_Cuenta[6] = Mut_Cuenta[6] + 1
''', '''        set n = Cua_Activa[6]
        // v23g: en el jefe, la mitad de pasivas (al menos una).
        if g == 0 and n > 0 then
            set n = IMaxBJ(1, n / 2)
        endif
        if n > 0 then
            set Mut_Cuenta[6] = Mut_Cuenta[6] + 1
''')
ESCALA = '''    if g != {g} then
        set fac = {f}
        set f = sf + (f - sf) * fac
        set d = sd + (d - sd) * fac
        set v = sv + (v - sv) * fac
        set reg = sr + (reg - sr) * fac
        set arm = sa + R2I((arm - sa) * fac + 0.5)
        set ata = st + R2I((ata - st) * fac + 0.5)
    endif
'''
cambia('''    // Comunes (también élites y jefe). Promoción''', '''    // v23g: lo de élite, al 50 % en el jefe.
''' + ESCALA.format(g=1, f='0.5') + '''    set sf = f
    set sd = d
    set sv = v
    set sr = reg
    set sa = arm
    set st = ata
    // Comunes (también élites y jefe, v23g: al 35 %). Promoción''')
cambia('''    // Todo junto: vida primero (la regeneración va con la vida ya ajustada).
''', '''    // v23g: lo de comunes, al 35 % en élites y jefe.
''' + ESCALA.format(g=2, f='0.35') + '''    // Todo junto: vida primero (la regeneración va con la vida ya ajustada).
''')
cambia('''        set dano = (8. + 4. * Ronda_Numero) * Cua_Activa[141]
''', '''        set dano = (8. + 4. * Ronda_Numero) * Cua_Activa[141]
        // v23g: mutación de comunes: 35 % en élites y jefe.
        if Mut_Comun(id) < 0 then
            set dano = dano * 0.35
        endif
''')
cambia('''    set dano = (30. + 15. * Ronda_Numero) * Cua_Activa[7]
''', '''    set dano = (30. + 15. * Ronda_Numero) * Cua_Activa[7]
    // v23g: mutación de élites: 50 % en el jefe.
    if id < 'ne00' or id > 'ne09' then
        set dano = dano * 0.5
    endif
''')

# --- 4) Pulls iguales, calidad por suerte ---
cambia('''                set Her_ExMin[p * 8 + Her_Extra[p]] = 2
                set Her_ExTipo[p * 8 + Her_Extra[p]] = 1
                call Her_CartasExtra(p, p * 40 + (2 + Her_Extra[p]) * 5, 2)
''', '''                // v23g: el mismo pull que los demás (calidad por suerte).
                set Her_ExMin[p * 8 + Her_Extra[p]] = 0
                set Her_ExTipo[p * 8 + Her_Extra[p]] = 1
                call Her_CartasExtra(p, p * 40 + (2 + Her_Extra[p]) * 5, 0)
                call Rara_Poner(p, p * 40 + (2 + Her_Extra[p]) * 5, 0)
''')
cambia('''                set Her_ExMin[p * 8 + Her_Extra[p]] = GetRandomInt(2, 3)
                set Her_ExTipo[p * 8 + Her_Extra[p]] = 2
                call Her_CartasExtra(p, p * 40 + (2 + Her_Extra[p]) * 5, Her_ExMin[p * 8 + Her_Extra[p]])
''', '''                // v23g: el mismo pull que los demás (calidad por suerte).
                set Her_ExMin[p * 8 + Her_Extra[p]] = 0
                set Her_ExTipo[p * 8 + Her_Extra[p]] = 2
                call Her_CartasExtra(p, p * 40 + (2 + Her_Extra[p]) * 5, 0)
                call Rara_Poner(p, p * 40 + (2 + Her_Extra[p]) * 5, 0)
''')
cambia('''                set Her_ExMin[p * 8 + Her_Extra[p]] = q
                set Her_ExTipo[p * 8 + Her_Extra[p]] = 0
                call Her_CartasExtra(p, p * 40 + (2 + Her_Extra[p]) * 5, q)
                call Rara_Poner(p, p * 40 + (2 + Her_Extra[p]) * 5, q)
''', '''                // v23g: el mismo pull que los demás (calidad por suerte; q ya no cuenta).
                set Her_ExMin[p * 8 + Her_Extra[p]] = 0
                set Her_ExTipo[p * 8 + Her_Extra[p]] = 0
                call Her_CartasExtra(p, p * 40 + (2 + Her_Extra[p]) * 5, 0)
                call Rara_Poner(p, p * 40 + (2 + Her_Extra[p]) * 5, 0)
''')
cambia('''        if Her_ExTipo[p * 8 + Cua_Paso[p] - 5] == 0 then
            call Rara_Poner(p, Her_K(p, 0), Her_ExMin[p * 8 + Cua_Paso[p] - 5])
        endif
''', '''        // v23g: todos los pulls extra con la misma carta rara posible.
        call Rara_Poner(p, Her_K(p, 0), 0)
''')
funcion('Her_PasoNom', '''
function Her_PasoNom takes integer p returns string
    local integer k = Cua_Paso[p] - 3
    local integer x
    if k < 2 then
        return "Mejora del héroe (" + I2S(k + 1) + "/2)"
    endif
    set x = Her_ExTipo[p * 8 + k - 2]
    // v23g: sin calidad mínima en el nombre; 7 = baraja de habilidades comprada (3-5, pulls de v20z, ya no salen).
    if x == 7 or (x >= 3 and x <= 5) then
        return "Baraja de habilidades"
    elseif x == 6 then
        return "Mejora del héroe (guardada)"
    elseif x == 1 then
        return "First blood"
    elseif x == 2 then
        return "MVP"
    endif
    return "Pull de racha"
endfunction
''')

# --- 5) Dos barajas ---
funcion('HerC_Precio', '''
// v23g: las dos barajas (0 armas, 2 habilidades) cuestan lo mismo; 1 (debajo de Mutación Evo) no existe.
function HerC_Precio takes integer r returns integer
    return 100
endfunction

// v23g: p puede comprar la baraja c (oro y sitio: Armas hasta 8 elecciones, héroe hasta 5 pasos extra).
function HerC_Puede takes integer p, integer c returns boolean
    if GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD) < HerC_Precio(c) then
        return false
    elseif c == 0 then
        return ArmC_Quedan[p] < 8
    elseif c == 2 then
        return Her_Extra[p] < 5
    endif
    return false
endfunction
''')
funcion('HerC_Plano', '''
function HerC_Plano takes integer r returns string
    if r == 0 then
        return "Baraja de armas - " + I2S(HerC_Precio(r))
    endif
    return "Baraja de habilidades - " + I2S(HerC_Precio(r))
endfunction
''')
funcion('HerC_Texto', '''
function HerC_Texto takes integer r returns string
    if r == 0 then
        return "|cffffb050Baraja de armas|r - |cffffcc00" + I2S(HerC_Precio(r)) + "|r"
    endif
    return "|cff78f08cBaraja de habilidades|r - |cffffcc00" + I2S(HerC_Precio(r)) + "|r"
endfunction
''')
cambia('''        if ver and inicio and Her_Ok then
            set a = 255
            if HerC_N[p] >= 5 or GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD) < HerC_Precio(c) then
''', '''        // v23g: sólo dos barajas, bajo Armas (0) y bajo Habilidades (2).
        if ver and inicio and Her_Ok and c != 1 then
            set a = 255
            if not HerC_Puede(p, c) then
''')
funcion('HerC_Comprar', '''
// v23g: compra de una baraja (código común, desde el clic sincronizado): 0 = una elección más de Armas, 2 = un paso más
// del héroe con un pull como los demás (calidad por suerte). 1 no es un botón.
function HerC_Comprar takes integer p, integer r returns nothing
    local integer v = HerC_Precio(r)
    local integer oro = GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD)
    local integer k
    if r == 1 then
        return
    endif
    if not Her_Ok or not HerC_Puede(p, r) then
        call UI_Error(p)
        return
    endif
    call UI_Click(p)
    call SetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD, oro - v)
    call Oro_Dar(p, R2I(v * Her_Reembolso[p]))
    if r == 0 then
        if ArmC_Quedan[p] <= 0 then
            set ArmC_Quedan[p] = 1
            set ArmC_Total[p] = 1
            call ArmC_Cartas(p)
        else
            set ArmC_Quedan[p] = ArmC_Quedan[p] + 1
            set ArmC_Total[p] = ArmC_Total[p] + 1
        endif
    else
        set k = p * 40 + (2 + Her_Extra[p]) * 5
        set Her_ExTipo[p * 8 + Her_Extra[p]] = 7
        set Her_ExMin[p * 8 + Her_Extra[p]] = 0
        call Her_CartasExtra(p, k, 0)
        call Rara_Poner(p, k, 0)
        set Her_Extra[p] = Her_Extra[p] + 1
        call Her_AlDia(p)
    endif
    set Cop_Log = "baraja compra j" + I2S(p) + " tipo " + I2S(r) + " precio " + I2S(v) + " armas " + I2S(ArmC_Quedan[p]) + " extra " + I2S(Her_Extra[p]) + " paso " + I2S(Cua_Paso[p]) + " oro " + I2S(GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD))
    call ExecuteFunc("Cop_Anotar")
    call Cua_Pintar(p)
    call Cua_Ver(p)
endfunction
''')

# --- 6) Economía ---
cambia('''            call Oro_Dar(k, GetRandomInt(1, 3))
''', '''            // v23g: sin oro por baja (oro fijo por wave).
''')
cambia('''    call Oro_Dar(p, Bolsa_Oro[i])
    set Punt_Cogidas = Punt_Cogidas + 1
''', '''    // v23g: las bolsas ya no dan oro (oro fijo por wave); siguen contando para la suerte.
    set Punt_Cogidas = Punt_Cogidas + 1
''')
cambia('''        call SetTextTagText(t, "+" + I2S(Bolsa_Oro[i]), 0.024)
''', '''        // v23g: progreso hacia el +1 de suerte.
        call SetTextTagText(t, "Bolsa " + I2S(ModuloInteger(Punt_BolsasJ[p] - 1, 5) + 1) + "/5", 0.024)
''')
cambia('''                // v20w: oro fijo al ganar la wave.
                call Oro_Dar(p, 100)
''', '''                // v20w: oro fijo al ganar la wave. v23g: 200, dos barajas.
                call Oro_Dar(p, 200)
''')
cambia('''    call Mut_HudCrear(p)
    call SetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD, 150)
''', '''    call Mut_HudCrear(p)
    // v23g: sin oro al empezar; la primera wave da para dos barajas.
    call SetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD, 0)
''')
cambia('''function Car_Disp takes integer p, integer x, integer e returns boolean
''', '''function Car_Disp takes integer p, integer x, integer e returns boolean
    // v23g: Botín, Codicia y Bolsa doble sólo daban oro de bolsas, que ya no dan oro.
    if x == 26 or x == 34 or x == 38 then
        return false
    endif
''')

# --- 7) Sup_Base con el daño nuevo ---
i = src.index('function Sup_Base takes integer id returns real\n')
fin = src.index('\nendfunction\n', i)
cuerpo = src[i:fin]
for rid, viejo in [("'nmcf' or id == 'nlpr'", '10.5'), ("'ntrh'", '6.5'), ("'nmtw'", '14.5'), ("'nmsn'", '8.5'),
                   ("'nlds'", '9.5'), ("'nmmu'", '15.'), ("'nnsw'", '7.5'), ("'ntrg'", '19.'), ("'ntrd'", '32.5')]:
    a = f"id == {rid} then\n        return {viejo}\n"
    assert cuerpo.count(a) == 1, a
    k = rid.split("'")[1]
    if k == 'nmcf':
        assert medias['nmcf'] == medias['nlpr']
    cuerpo = cuerpo.replace(a, f"id == {rid} then\n        return {repr(float(medias[k]))}\n")
src = src[:i] + cuerpo.replace('function Sup_Base takes integer id returns real\n',
                               'function Sup_Base takes integer id returns real\n'
                               '    // v23g: medias del daño nuevo (objetos_v23g.py, -50 %).\n', 1) + src[fin:]

if prueba:
    n = src.count('lat\\\\v23f-')
    assert n > 0
    cambia('lat\\\\v23f-', 'lat\\\\v23g-', n)
    if 'v23f-don.txt' in src:
        cambia('v23f-don.txt', 'v23g-don.txt', src.count('v23f-don.txt'))
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v23g', 'prueba' if prueba else 'normal')
