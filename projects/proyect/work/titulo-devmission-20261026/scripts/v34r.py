#!/usr/bin/env python3
"""v34r (09/12/2026), sobre v34q (y v34q-8). Leon: «estan algo raros, mejor retiralos y dejemos los poderes clasicos
de QWER ... cualquier stage pasado dejara aprender en orden QWER, al terminarlas las siguientes son mejoras especial
... podremos cargarlas tambien ... en nuetro poder de carga hay que hace mas grande el proyectil ... mas rapido, y
bajar el danio a la mitad, ahora no cancelara el mover artificial ... y ya podria salir disparado junto a los misiles
normales».
- Fuera los poderes estilo Mega Man X: sin G, sin elegir con Q W E R ni F (Pod_FOn falso; su código queda sin uso).
- Vuelven las técnicas clásicas Q W E R de los 9 personajes (Don_Botones sin el corte de Tec_Sin; pasivas y cartas de
  técnicas siguen fuera). Tec_Apr[p] (0-4) técnicas aprendidas y Tec_Mej[p] (0-12) mejoras, por jugador (sirven al
  cambiar de personaje). Cada mapa superado (Pod_Premio) enseña la siguiente en orden Q W E R; luego, mejoras en el
  mismo orden: nivel 2, 3 y 4 de cada una. Cada mejora sube el tier de daño (nivel = tier) y añade una forma
  (Tec_Mod): 1 cono de 3, 2 también hacia atrás, 3 lluvia (2 más alrededor del punto; R 1), 4 eco (se repite al 1 s,
  R 2 s, con 70 % de daño), 5 más grande (+35 % de área, +20 % de daño).
- Todas las técnicas pasan por Tec_Lanzar, que llama a su función original con el blanco sustituido (Tec_Ov en
  Cop_Inicio, Tec_FacAb y la E del Fénix). Con la carga llena (T), Q W E R salen cargadas: todas sus formas y +50 %
  de daño; la R cargada además saca clones que lanzan la Q, W y E aprendidas desde su sitio.
- Disparo cargado (A): mitad de daño (×10, ×15 con la mejora), más grande (escala 3,0/3,6) con el radio de daño igual
  al del modelo (60 × escala: núcleo del FireboltJ, emisor Orange Mid 90 de ancho y partículas de 21), más rápido
  (1600), no corta la ráfaga al llenarse y sale junto al disparo normal.
Uso: v34r.py ENTRADA_V34Q.j SALIDA.j [--prueba8]
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v34q:' in src and 'v34r:' not in src
prueba8 = sys.argv[3:] == ['--prueba8']
assert sys.argv[3:] in ([], ['--prueba8'])
assert ('v34h-8 (prueba)' in src) == prueba8
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1, crudo=False):
    global src
    if not crudo:
        viejo = U(viejo)
    nuevo = U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


def funcion(nombre):
    m = re.search(r'\nfunction ' + nombre + r' takes [^\n]*\n.*?\nendfunction\n', src, re.S)
    assert m and src.count('\nfunction ' + nombre + ' takes') == 1, nombre
    return m.group(0)[1:]


# Técnicas Q W E R: habilidad -> función original.
TEC = [('ATb1', 'Cop_Embestida'), ('ATb2', 'Cop_Totem'), ('ATb3', 'Cop_Roca'), ('ATb4', 'Cop_Bombardeo'),
       ('ACb1', 'Cop_Grieta'), ('ACb5', 'Cop_Trueno'), ('ACb3', 'Cop_Espiritu'), ('ACb4', 'Cop_Estampida'),
       ('AIq1', 'Ivn_QLanzar'), ('AIq2', 'Ivn_WLanzar'), ('AIq5', 'Ivn_Fenix'), ('AIq4', 'Ivn_Ocaso'),
       ('AFq1', 'Fnx_Q'), ('AFq2', 'Fnx_W'), ('AFq3', 'Fnx_EIni'), ('AFq4', 'Fnx_R'),
       ('AVq1', 'Ink_BotQ'), ('AVq2', 'Ink_BotW'), ('AVq3', 'Ink_BotE'), ('AVq4', 'Ink_BotR'),
       ('ASq1', 'Sld_BotQ'), ('ASq2', 'Sld_BotW'), ('ASq3', 'Sld_BotE'), ('ASq4', 'Sld_BotR'),
       ('ALq1', 'Lob_BotQ'), ('ALq2', 'Lob_BotW'), ('ALq3', 'Lob_BotE'), ('ALq4', 'Lob_BotR'),
       ('AYq1', 'Ytx_BotQ'), ('AYq2', 'Ytx_BotW'), ('AYq3', 'Ytx_BotE'), ('AYq4', 'Ytx_BotR'),
       ('AKq1', 'Shi_BotQ'), ('AKq2', 'Shi_BotW'), ('AKq3', 'Shi_BotE'), ('AKq4', 'Shi_BotR')]
assert len({a for a, _ in TEC}) == 36

# Índice de técnica x (Tec_Init) por habilidad, tecla y formas de los niveles 2, 3 y 4.
ini = funcion('Tec_Init')
PUENTE = {int(x): a for x, a in re.findall(r"set Tec_Puente\[(\d+)\] = '(\w{4})'", ini)}
TECLA = {int(x): t for x, t in re.findall(r'set Tec_Tecla\[(\d+)\] = "(\w?)"', ini)}
MAXI = {int(x): int(v) for x, v in re.findall(r'set Tec_Max\[(\d+)\] = (\d+)', ini)}
X = {}
for x, a in PUENTE.items():
    if TECLA.get(x) in ('Q', 'W', 'E', 'R') and MAXI.get(x, 0) > 0:
        assert a not in X, a
        X[a] = x
assert set(X) == {a for a, _ in TEC}, set(X) ^ {a for a, _ in TEC}
FORMAS = {'Q': (1, 2, 4), 'W': (4, 1, 5), 'E': (3, 4, 5), 'R': (5, 4, 3)}
# Alrededor del héroe (cono, atrás o lluvia no tienen sentido): más grande, eco, más grande.
ALREDEDOR = {'AFq2', 'ALq2', 'ALq3'}
MOD = {}
for a, x in X.items():
    MOD[x] = (5, 4, 5) if a in ALREDEDOR else FORMAS[TECLA[x]]

src0 = src

# --- Globales ---
cambia('\nboolean Tec_Sin = true\n', '''
boolean Tec_Sin = true
// v34r: técnicas clásicas por mapas superados, formas de las mejoras y lanzamiento con el blanco sustituido.
integer array Tec_Apr
integer array Tec_Mej
integer array Tec_Mod
boolean Tec_Ov = false
integer Tec_OvP = 0
integer Tec_OvA = 0
real Tec_OvX = 0.
real Tec_OvY = 0.
unit Tec_OvB = null
real Tec_OvMul = 1.
real Tec_OvAre = 1.
boolean Tec_OvHay = false
real Tec_OvHX = 0.
real Tec_OvHY = 0.
boolean Tec_Aviso = false
integer Tec_EcN = 0
integer array Tec_EcP
integer array Tec_EcA
real array Tec_EcX
real array Tec_EcY
real array Tec_EcT
real array Tec_EcM
real array Tec_EcR
integer Tec_ClN = 0
unit array Tec_ClU
real array Tec_ClT
timer Tec_Reloj = null
boolean Pod_FOn = false
''')

# --- Tec_FacAb: multiplicadores del lanzamiento sustituido ---
cambia('function Tec_FacAb takes integer p, integer a returns real\n',
       'function Tec_FacAb0 takes integer p, integer a returns real\n')
fac = funcion('Tec_FacAb0')
cambia(fac, fac.encode('latin-1').decode('utf-8') + '''
// v34r: en un lanzamiento de Tec_Lanzar, daño y área de la forma (más grande, eco, cargada).
function Tec_FacAb takes integer p, integer a returns real
    local real f = Tec_FacAb0(p, a)
    if Tec_Ov then
        set Cop_AFac = Cop_AFac * Tec_OvAre
        return f * Tec_OvMul
    endif
    return f
endfunction
''', crudo=True)

# --- Cop_Inicio con el blanco sustituido ---
cambia(funcion('Cop_Inicio'), crudo=True, nuevo='''function Cop_Inicio takes nothing returns integer
    local unit c = GetTriggerUnit()
    local integer this
    local integer p
    local integer a = 0
    // v34r: Tec_Lanzar sustituye jugador, punto, habilidad y (clones) el origen.
    if Tec_Ov then
        set c = Game_Ctrl[Tec_OvP]
    endif
    set this = s__RapidPair_fromController(c)
    set p = GetPlayerId(GetOwningPlayer(c))
    set c = null
    if this == 0 or s__RapidPair_down[this] or not UnitAlive(Game_Hero[p]) or Cop_N >= 190 then
        return -1
    endif
    set Cop_HX = GetUnitX(Game_Hero[p])
    set Cop_HY = GetUnitY(Game_Hero[p])
    if Tec_Ov then
        if Tec_OvHay then
            set Cop_HX = Tec_OvHX
            set Cop_HY = Tec_OvHY
        endif
        set Cop_PX = Tec_OvX
        set Cop_PY = Tec_OvY
        set a = Tec_OvA
    else
        set Cop_PX = GetSpellTargetX()
        set Cop_PY = GetSpellTargetY()
        set a = GetSpellAbilityId()
    endif
    set Cop_LA = Atan2(Cop_PY - Cop_HY, Cop_PX - Cop_HX)
    set Cop_LD = SquareRoot((Cop_PX - Cop_HX) * (Cop_PX - Cop_HX) + (Cop_PY - Cop_HY) * (Cop_PY - Cop_HY))
    set Cop_Fac = Tec_FacAb(p, a)
    return p
endfunction
''')

# E del Fénix: el blanco sustituido (nulo en copias: busca el más cercano al punto).
cambia('''    set b = GetSpellTargetUnit()
    if b != null then
        set Cop_PX = GetUnitX(b)''', '''    if Tec_Ov then
        set b = Tec_OvB
    else
        set b = GetSpellTargetUnit()
    endif
    if b != null then
        set Cop_PX = GetUnitX(b)''')

# --- Botones de técnicas otra vez (Tec_Aplicar esconde las no aprendidas) ---
cambia('''    // v33o: sin botones de técnicas.
    if Tec_Sin then
        return
    endif
    // v20w:''', '''    // v33o: sin botones de técnicas. v34r: vuelven; Tec_Aplicar esconde las no aprendidas.
    // v20w:''')

# --- Aprender por mapas: Tec_Recalc, Tec_Ganar (antes de Tec_Vigila) ---
TECA = '''// v34r: tecla de la técnica x (0 Q, 1 W, 2 E, 3 R; -1 si no es de Q W E R).
function Tec_Key takes integer x returns integer
    if Tec_Max[x] <= 0 then
        return -1
    elseif Tec_Tecla[x] == "Q" then
        return 0
    elseif Tec_Tecla[x] == "W" then
        return 1
    elseif Tec_Tecla[x] == "E" then
        return 2
    elseif Tec_Tecla[x] == "R" then
        return 3
    endif
    return -1
endfunction

// v34r: técnica x de la tecla k del personaje de p (-1 si no tiene).
function Tec_XTecla takes integer p, integer k returns integer
    local integer x
    call Tec_Rango(p)
    set x = Tec_A
    loop
        exitwhen x >= Tec_A + Tec_N
        if Tec_Key(x) == k then
            return x
        endif
        set x = x + 1
    endloop
    return -1
endfunction

// v34r: técnica x de la habilidad a (-1 si no es una Q W E R).
function Tec_XDe takes integer a returns integer
    local integer x = 40
    loop
        exitwhen x > 166
        if Tec_Puente[x] == a and Tec_Key(x) >= 0 then
            return x
        endif
        set x = x + 1
    endloop
    return -1
endfunction

// v34r: nivel de cada Q W E R según lo aprendido (nivel = tier; 0 sin botón) y botones.
function Tec_Recalc takes integer p returns nothing
    local integer x
    local integer k
    local integer n
    call Tec_Rango(p)
    set x = Tec_A
    loop
        exitwhen x >= Tec_A + Tec_N
        set k = Tec_Key(x)
        if k >= 0 then
            set n = 0
            if Tec_Apr[p] > k then
                set n = IMinBJ(4, 1 + (Tec_Mej[p] - k + 3) / 4)
            endif
            set Tec_Niv[p * 200 + x] = n
        endif
        set x = x + 1
    endloop
    call Tec_Aplicar(p)
endfunction

function Tec_ModTxt takes integer c, integer k returns string
    if c == 1 then
        return "sale 3 veces en cono"
    elseif c == 2 then
        return "sale también hacia atrás"
    elseif c == 3 and k == 3 then
        return "cae otra más cerca del punto"
    elseif c == 3 then
        return "caen 2 más alrededor del punto"
    elseif c == 4 and k == 3 then
        return "eco: se repite a los 2 s con el 70 % del daño"
    elseif c == 4 then
        return "eco: se repite al segundo con el 70 % del daño"
    endif
    return "más grande: +35 % de área y +20 % de daño"
endfunction

// v34r: premio de un mapa superado: la siguiente técnica (Q W E R) y luego sus mejoras en el mismo orden.
function Tec_Ganar takes integer p returns nothing
    local integer i
    local integer k
    local integer x
    local string t = ""
    if Tec_Apr[p] < 4 then
        set Tec_Apr[p] = Tec_Apr[p] + 1
        call Tec_Recalc(p)
        set k = Tec_Apr[p] - 1
        set x = Tec_XTecla(p, k)
        if x >= 0 then
            set t = "|cffffcc00Nueva técnica:|r " + Cua_Nom[x] + " (" + SubString("QWER", k, k + 1) + ")."
            if k == 0 then
                set t = t + " Con la carga llena (T), Q W E R salen cargadas: todas sus mejoras y +50 % de daño; la R cargada trae clones que lanzan tu Q, W y E."
            endif
            call Chat_Aviso(Player(p), 14., t)
        endif
    elseif Tec_Mej[p] < 12 then
        set i = Tec_Mej[p]
        set Tec_Mej[p] = i + 1
        call Tec_Recalc(p)
        set k = ModuloInteger(i, 4)
        set x = Tec_XTecla(p, k)
        if x >= 0 then
            call Chat_Aviso(Player(p), 14., "|cffffcc00Mejora:|r " + Cua_Nom[x] + " (" + SubString("QWER", k, k + 1) + ") nivel " + I2S(2 + i / 4) + ": " + Tec_ModTxt(Tec_Mod[x * 3 + i / 4], k) + ".")
        endif
    endif
endfunction

'''
cambia('\nfunction Tec_Vigila takes nothing returns nothing\n', '\n' + TECA + 'function Tec_Vigila takes nothing returns nothing\n')
emp = funcion('Tec_Empezar')
assert emp.count('    call Tec_Aplicar(p)\nendfunction') == 1
cambia(emp, crudo=True, nuevo=emp.encode('latin-1').decode('utf-8').replace('    call Tec_Aplicar(p)\nendfunction', '    // v34r: niveles según lo aprendido en los mapas.\n    call Tec_Recalc(p)\nendfunction'))

# --- Poderes Mega Man X fuera; carga y disparo cargado ---
cambia('''    // Leon: al llenarse la carga se corta el disparo rápido (el movimiento artificial de la ráfaga).
    if Game_Pair[p] != 0 then
        call s__RapidPair_finish(Game_Pair[p], false)
    endif
''', '''    // v34r: la ráfaga sigue al llenarse la carga (Leon).
''')
cambia('''    call Pod_Cambiar(c, Pod_BotA[p], id)
    set Pod_BotA[p] = id
    if Pod_Pj(p) >= 0 then''', '''    call Pod_Cambiar(c, Pod_BotA[p], id)
    set Pod_BotA[p] = id
    // v34r: sin poderes (G, elegir y F).
    if Pod_FOn and Pod_Pj(p) >= 0 then''')
cambia('''    call UnitAddAbility(Game_Ctrl[p], 'PoT0')
    if Pod_Pj(p) >= 0 then
        call UnitAddAbility(Game_Ctrl[p], 'PoG0')''', '''    call UnitAddAbility(Game_Ctrl[p], 'PoT0')
    if Pod_FOn and Pod_Pj(p) >= 0 then
        call UnitAddAbility(Game_Ctrl[p], 'PoG0')''')
cambia('''        // +1 de maná por segundo más (0,5 de siempre) para los poderes.
        if Pod_N[p] > 0 and''', '''        // +1 de maná por segundo más (0,5 de siempre) para los poderes. v34r: con alguna técnica aprendida.
        if Tec_Apr[p] > 0 and''')
cambia('''// Disparo cargado: Firebolt Major del color del jugador, atraviesa (radio 70), ×20 del disparo (×30 con la mejora).''',
       '''// Disparo cargado: Firebolt Major del color del jugador, atraviesa, ×10 del disparo (×15 con la mejora).
// v34r: mitad de daño, escala 3 (3,6), radio de daño 60 × escala (el del modelo) y 1600 de velocidad.''')
cambia('''    local real mul = 20.
    local real e = 2.2
    if Pod_Mejora[p] then
        set mul = 30.
        set e = 2.8
    endif''', '''    local real mul = 10.
    local real e = 3.
    if Pod_Mejora[p] then
        set mul = 15.
        set e = 3.6
    endif''')
cambia('''    set Arm_BalaRadio = 70.
    set Arm_BalaVel = 1100.''', '''    set Arm_BalaRadio = 60. * e
    set Arm_BalaVel = 1600.''')
cambia('''    call Pod_Disparo(p, GetSpellTargetX(), GetSpellTargetY())
    call Pod_Perder(p)''', '''    call Pod_Disparo(p, GetSpellTargetX(), GetSpellTargetY())
    call Pod_Perder(p)
    // v34r: sale junto al disparo normal (la ráfaga empieza o sigue hacia el punto, como con Arp1).
    if not s__RapidPair_down[Game_Pair[p]] then
        call s__RapidPair_castFamily(Game_Pair[p], GetSpellTargetX(), GetSpellTargetY(), Arm_Familia(Arm_Tier[p * 7 + Arm_Cat[p]]))
    endif''')

cambia(funcion('Pod_Premio'), crudo=True, nuevo='''// Men_Volver: el mapa e (0-12) superado. v34r: la siguiente técnica o mejora (Tec_Ganar); la Misión Secreta
// cumplida, la mejora de carga.
function Pod_Premio takes integer e returns nothing
    local integer p = 0
    if e < 0 or e > 12 then
        return
    endif
    loop
        exitwhen p > 7
        if Game_On[p] then
            call Tec_Ganar(p)
            if Mis_LargaRes == 1 and not Pod_Mejora[p] then
                set Pod_Mejora[p] = true
                set Pod_Sucio[p] = true
                call Chat_Aviso(Player(p), 12., "|cffffcc00Mejora de carga:|r el disparo cargado (A) hace ×15 y es más grande.")
            endif
        endif
        set p = p + 1
    endloop
endfunction
''')
cambia(funcion('Pod_Chat'), crudo=True, nuevo='''// -poderes: las 4 técnicas, sus 12 mejoras y la mejora de carga para quien lo escribe (prueba).
function Pod_Chat takes nothing returns nothing
    local integer p = GetPlayerId(GetTriggerPlayer())
    if p < 0 or p > 7 then
        return
    endif
    set Tec_Apr[p] = 4
    set Tec_Mej[p] = 12
    call Tec_Recalc(p)
    set Pod_Mejora[p] = true
    set Pod_Sucio[p] = true
    call Chat_Aviso(Player(p), 10., "-poderes: Q W E R al nivel 4 con todas sus mejoras y la mejora de carga. T carga; llena, A y Q W E R salen cargadas.")
endfunction
''')

# --- Tec_Lanzar y compañía (antes de Don_Init) ---
llamar = []
for n, (a, f) in enumerate(TEC):
    llamar.append(f"    {'if' if n == 0 else 'elseif'} a == '{a}' then\n        call {f}()")
LLAMAR = '\n'.join(llamar) + '\n    endif\n'
MODINI = []
for x in sorted(MOD):
    for j, c in enumerate(MOD[x]):
        MODINI.append(f'    set Tec_Mod[{x * 3 + j}] = {c}')

LANZ = '''// v34r: función original de la técnica a (con Tec_Ov puesto por Tec_Uno).
function Tec_Llamar takes integer a returns nothing
''' + LLAMAR + '''endfunction

// v34r: un lanzamiento de a para p al punto (x, y) (blanco b), con daño × m y área × r; hay: desde (hx, hy).
function Tec_Uno takes integer p, integer a, real x, real y, unit b, real m, real r, boolean hay, real hx, real hy returns nothing
    if not Cop_Dentro(x, y) then
        return
    endif
    set Tec_Ov = true
    set Tec_OvP = p
    set Tec_OvA = a
    set Tec_OvX = x
    set Tec_OvY = y
    set Tec_OvB = b
    set Tec_OvMul = m
    set Tec_OvAre = r
    set Tec_OvHay = hay
    set Tec_OvHX = hx
    set Tec_OvHY = hy
    call Tec_Llamar(a)
    set Tec_Ov = false
    set Tec_OvB = null
    set Tec_OvHay = false
    set Tec_OvMul = 1.
    set Tec_OvAre = 1.
endfunction

// v34r: ecos pendientes y clones que se van.
function Tec_Paso takes nothing returns nothing
    local real t = TimerGetElapsed(s__RapidPair_clock)
    local integer i = Tec_EcN - 1
    local integer p
    loop
        exitwhen i < 0
        if t >= Tec_EcT[i] then
            set p = Tec_EcP[i]
            if UnitAlive(Game_Hero[p]) and Game_Pair[p] != 0 then
                call Tec_Uno(p, Tec_EcA[i], Tec_EcX[i], Tec_EcY[i], null, Tec_EcM[i], Tec_EcR[i], false, 0., 0.)
            endif
            set Tec_EcN = Tec_EcN - 1
            set Tec_EcP[i] = Tec_EcP[Tec_EcN]
            set Tec_EcA[i] = Tec_EcA[Tec_EcN]
            set Tec_EcX[i] = Tec_EcX[Tec_EcN]
            set Tec_EcY[i] = Tec_EcY[Tec_EcN]
            set Tec_EcT[i] = Tec_EcT[Tec_EcN]
            set Tec_EcM[i] = Tec_EcM[Tec_EcN]
            set Tec_EcR[i] = Tec_EcR[Tec_EcN]
        endif
        set i = i - 1
    endloop
    set i = Tec_ClN - 1
    loop
        exitwhen i < 0
        if t >= Tec_ClT[i] then
            call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Orc\\\\MirrorImage\\\\MirrorImageDeathCaster.mdl", GetUnitX(Tec_ClU[i]), GetUnitY(Tec_ClU[i])))
            call RemoveUnit(Tec_ClU[i])
            set Tec_ClN = Tec_ClN - 1
            set Tec_ClU[i] = Tec_ClU[Tec_ClN]
            set Tec_ClT[i] = Tec_ClT[Tec_ClN]
            set Tec_ClU[Tec_ClN] = null
        endif
        set i = i - 1
    endloop
endfunction

function Tec_Eco takes integer p, integer a, real x, real y, real d, real m, real r returns nothing
    if Tec_EcN >= 64 then
        return
    endif
    set Tec_EcP[Tec_EcN] = p
    set Tec_EcA[Tec_EcN] = a
    set Tec_EcX[Tec_EcN] = x
    set Tec_EcY[Tec_EcN] = y
    set Tec_EcT[Tec_EcN] = TimerGetElapsed(s__RapidPair_clock) + d
    set Tec_EcM[Tec_EcN] = m
    set Tec_EcR[Tec_EcN] = r
    set Tec_EcN = Tec_EcN + 1
endfunction

// v34r: R cargada: un clon a cada lado y otro detrás lanzan la Q, W y E aprendidas desde su sitio.
function Tec_Clones takes integer p, real x, real y, real m returns nothing
    local real hx = GetUnitX(Game_Hero[p])
    local real hy = GetUnitY(Game_Hero[p])
    local real ang = Atan2(y - hy, x - hx)
    local integer k = 0
    local integer xi
    local real o
    local real cx
    local real cy
    local unit u
    loop
        exitwhen k > 2
        set xi = Tec_XTecla(p, k)
        if Tec_Apr[p] > k and xi >= 0 and Tec_ClN < 24 then
            set o = ang + bj_PI
            if k == 0 then
                set o = ang + bj_PI / 2.
            elseif k == 1 then
                set o = ang - bj_PI / 2.
            endif
            set cx = hx + 220. * Cos(o)
            set cy = hy + 220. * Sin(o)
            if not Cop_Dentro(cx, cy) then
                set cx = hx
                set cy = hy
            endif
            set u = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), GetUnitTypeId(Game_Hero[p]), cx, cy, ang * bj_RADTODEG)
            call UnitAddAbility(u, 'Aloc')
            call UnitRemoveAbility(u, 'Aatk')
            call SetUnitPathing(u, false)
            call SetUnitX(u, cx)
            call SetUnitY(u, cy)
            if GetUnitTypeId(u) == 'hFnx' then
                if UnitAddAbility(u, 'Amrf') then
                    call UnitRemoveAbility(u, 'Amrf')
                endif
                call SetUnitFlyHeight(u, 150., 0.)
            endif
            call SetUnitVertexColor(u, 190, 225, 255, 170)
            call SetUnitAnimation(u, "spell")
            call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Orc\\\\MirrorImage\\\\MirrorImageCaster.mdl", cx, cy))
            set Tec_ClU[Tec_ClN] = u
            set Tec_ClT[Tec_ClN] = TimerGetElapsed(s__RapidPair_clock) + 1.6
            set Tec_ClN = Tec_ClN + 1
            call Tec_Uno(p, Tec_Puente[xi], x, y, null, m, 1., true, cx, cy)
        endif
        set k = k + 1
    endloop
    set u = null
endfunction

// v34r: Q W E R del controlador: la técnica con las formas de su nivel (cargada: todas y +50 % de daño).
function Tec_Lanzar takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local integer p = GetPlayerId(GetOwningPlayer(c))
    local integer a = GetSpellAbilityId()
    local unit b = GetSpellTargetUnit()
    local real x = GetSpellTargetX()
    local real y = GetSpellTargetY()
    local integer xi = Tec_XDe(a)
    local integer k
    local integer n
    local integer j = 2
    local integer f
    local integer nc = 0
    local integer nb = 0
    local integer nl = 0
    local integer ne = 0
    local boolean carga
    local real m = 1.
    local real r = 1.
    local real hx
    local real hy
    local real ang
    local real d
    local real s
    if p < 0 or p > 7 or c != Game_Ctrl[p] or xi < 0 then
        set c = null
        set b = null
        return
    endif
    set c = null
    if b != null then
        set x = GetUnitX(b)
        set y = GetUnitY(b)
    endif
    set k = Tec_Key(xi)
    set n = Tec_Niv[p * 200 + xi]
    set carga = Pod_Est[p] == 2 and Pod_Puede(p)
    if carga then
        call Pod_Perder(p)
        set n = 4
        set m = 1.5
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\\\Spells\\\\Items\\\\AIma\\\\AImaTarget.mdl", Game_Hero[p], "origin"))
    endif
    loop
        exitwhen j > n
        set f = Tec_Mod[xi * 3 + j - 2]
        if f == 1 then
            set nc = nc + 1
        elseif f == 2 then
            set nb = nb + 1
        elseif f == 3 then
            set nl = nl + 1
        elseif f == 4 then
            set ne = ne + 1
        elseif f == 5 then
            set m = m * 1.2
            set r = r * 1.35
        endif
        set j = j + 1
    endloop
    set hx = GetUnitX(Game_Hero[p])
    set hy = GetUnitY(Game_Hero[p])
    set ang = Atan2(y - hy, x - hx)
    set d = RMaxBJ(150., SquareRoot((x - hx) * (x - hx) + (y - hy) * (y - hy)))
    call Tec_Uno(p, a, x, y, b, m, r, false, 0., 0.)
    if nc > 0 then
        call Tec_Uno(p, a, hx + d * Cos(ang + 0.4363), hy + d * Sin(ang + 0.4363), null, m, r, false, 0., 0.)
        call Tec_Uno(p, a, hx + d * Cos(ang - 0.4363), hy + d * Sin(ang - 0.4363), null, m, r, false, 0., 0.)
    endif
    if nb > 0 then
        call Tec_Uno(p, a, hx - d * Cos(ang), hy - d * Sin(ang), null, m, r, false, 0., 0.)
    endif
    if nl > 0 then
        set j = 2
        if k == 3 then
            set j = 1
        endif
        loop
            exitwhen j <= 0
            set s = GetRandomReal(0., 6.2832)
            set d = GetRandomReal(250., 450.)
            call Tec_Uno(p, a, x + d * Cos(s), y + d * Sin(s), null, m, r, false, 0., 0.)
            set j = j - 1
        endloop
    endif
    if ne > 0 then
        if k == 3 then
            call Tec_Eco(p, a, x, y, 2., m * 0.7, r)
        else
            call Tec_Eco(p, a, x, y, 1., m * 0.7, r)
        endif
    endif
    if carga and k == 3 then
        call Tec_Clones(p, x, y, m)
    endif
    set b = null
endfunction

// v34r: formas de las mejoras (niveles 2, 3 y 4 de cada técnica) y reloj de ecos y clones.
function Tec_ModIni takes nothing returns nothing
''' + '\n'.join(MODINI) + '''
    set Cua_Nom[68] = "Salto sísmico"
    set Tec_Reloj = CreateTimer()
    call TimerStart(Tec_Reloj, 0.05, true, function Tec_Paso)
endfunction

'''
cambia('\nfunction Don_Init takes nothing returns nothing\n', '\n' + LANZ + 'function Don_Init takes nothing returns nothing\n')
for a, f in TEC:
    cambia(f"    call RegisterSpellEffectEvent('{a}', function {f})\n",
           f"    call RegisterSpellEffectEvent('{a}', function Tec_Lanzar)\n")
cambia('''    call Tec_Init()
    call V24k_Cartas()
endfunction''', '''    call Tec_Init()
    call V24k_Cartas()
    // v34r: formas de las mejoras de las técnicas.
    call ExecuteFunc("Tec_ModIni")
endfunction''')

# Texto del chat de ayuda que mencione los poderes.
assert src.count(U('-poderes')) >= 2

src = src.replace(U('// v34o: botones de los poderes (T carga; el Tauren, G, Q W E R y F).'),
                  U('// v34o: botones de los poderes (T carga; el Tauren, G, Q W E R y F). v34r: sólo T y A cargada.'))
assert 'v34r:' in src
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('técnicas', len(TEC), 'formas', len(MODINI), 'cambio de bytes', len(src) - len(src0))
