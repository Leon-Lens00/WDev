#!/usr/bin/env python3
"""v26n (27/11/2026), sobre v26m: apariciones por puntos, runas de vida, refuerzo de vida, cajas verdes cada 2 tandas,
puntos de Leon en Zandalari y la dupla orcos + dinosaurios (selva) y elfos de sangre + dinosaurios (templo).

Leon: "el 15% que sale cerca del heroe ahora tomara un punto de generacion cercano, ya no va crear y calcular un punto
aleatorio cerca del jugador, ahora con el 85% deberan salir de cualquier punto aleatorio de todos sin calcular cercania
al jugador, asi los jugadores tendra que salir a explorar ... los elite ya no dejaran potes de recargar, a cambio sera
otro tipo de runas que suben la vida en 2 puntos, otro tomar o recoger la mejoras refuerzo del golem, es que da 4 cartas
aleatorias, ahora dara 10 puntos permanentes de vida, las cajas verdes se regeneraran solo cada 2 tandas, siendo la 8 la
ultima en donde se van a regenerar. ahora en la zona jungla del mapa saldran los orcos, y en el templo los elfos
sanguinarios, en la jungla tambien saldran dino ...".
1. Aparición del común: 15 % el nPto más cercano a su héroe (a 400 o más; si no hay, el más cercano), 85 % un nPto
   cualquiera al azar. Igual el 15 % de selectSpawnPoint (nPto más cercano a una unidad cercana viva).
2. Élite: la caja de munición (tipo 1, 'nbm0') pasa a runa de vida: +2 de vida máxima para siempre (como Vitalidad,
   Her_CVida); siempre se coge. El pote de vida (tipo 0) sigue igual.
3. Refuerzo del golem: +10 de vida máxima para siempre en lugar de las 4 cartas (RefP_Jug queda sin llamar).
4. Cajas verdes: tras cada jefe sólo se rellenan al empezar las tandas 2, 4, 6 y 8 (antes tras cada jefe). Siguen
   llenas al empezar el mapa y al cambiar de tramo (puntos nuevos).
5. Munición: hasta 100 zonas por escenario (66 en la selva): índice p * 100 + z.
6. Escenarios 7 y 8 con los puntos de Leon (puntos_zandalari_v26n.py): 93/12/66 y 73/8/37.
7. Dinosaurios (objetos_v26n.py): tipos 0 3 5 7 9 de la selva y 0 1 3 7 9 del templo, cuerpo a cuerpo (máscara de
   distancia 340/356), sin vuelo (Vol_Altura), barras, golpe y presentación de sus jefes (jefe_pres_v25r.py).
8. Tercer juego de diálogo (dialogo_v26n): la dupla en la selva, el templo y el epílogo.
9. -prueba: registro lat/v26n-1.txt.
Uso: v26n.py ENTRADA_V26M.j SALIDA.j PUNTOS_V26M_JSON PUNTOS_V26N_JSON RAZAS_JSON MEDIDAS_JSON DIR_DIALOGO_V26M
     DIR_DIALOGO_V26N DIALOGUEDATA_V25X.j
"""
import json
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src
src = src.replace('\r\n', '\n')
pv, pn, razas, medidas = (json.loads(Path(a).read_text()) for a in sys.argv[3:7])
d3v = Path(sys.argv[7]) / 'DialogueData-3.j'
d3n = Path(sys.argv[8]) / 'DialogueData-3.j'
genA = Path(sys.argv[9]).read_text('utf-8')
U = lambda s: s.encode('utf-8').decode('latin-1')
f1 = lambda v: f'{float(v):.1f}'
prueba = 'function Reg takes string s returns nothing' in src


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


def trozo(desde, hasta, nuevo):
    """Cambia src[desde:hasta) (desde incluido, hasta excluido; ambos únicos) por nuevo."""
    global src
    desde, hasta, nuevo = U(desde), U(hasta), U(nuevo)
    assert src.count(desde) == 1, desde[:120]
    i = src.index(desde)
    j = src.index(hasta, i)
    src = src[:i] + nuevo + src[j:]


# ---------- 1. Aparición por puntos ----------
trozo('        function s__Wave_tryGetNearUnitPoint takes integer this,real radius returns boolean\n',
      '        function s__Wave_selectSpawnPoint takes integer this,real radius returns boolean\n', '''\
        // v26n: nPto más cercano a (hx, hy) a 400 o más; si ninguno está tan lejos, el más cercano. - 1 sin puntos.
        function DevWave_PuntoCercano takes integer this,real hx,real hy returns integer
            local integer i= 0
            local integer iLejos= - 1
            local integer iCerca= - 1
            local real x
            local real y
            local real d
            local real dLejos= 0.
            local real dCerca= 0.
            loop
                exitwhen i >= s__Wave_pointCount[this]
                set x=s___Wave_pointX[s__Wave_pointX[this]+i] - hx
                set y=s___Wave_pointY[s__Wave_pointY[this]+i] - hy
                set d=x * x + y * y
                if d >= 160000. and ( iLejos < 0 or d < dLejos ) then
                    set iLejos=i
                    set dLejos=d
                endif
                if iCerca < 0 or d < dCerca then
                    set iCerca=i
                    set dCerca=d
                endif
                set i=i + 1
            endloop
            if iLejos < 0 then
                return iCerca
            endif
            return iLejos
        endfunction
        // v26n: el nPto más cercano a una unidad cercana viva (antes un punto al azar a 400..radius de ella).
        function s__Wave_tryGetNearUnitPoint takes integer this,real radius returns boolean
            local integer tries= 10
            local integer index
            local unit u
            if s__Wave_nearUnitCount[this] == 0 then
                return false
            endif
            loop
                exitwhen tries <= 0
                set index=GetRandomInt(0, s__Wave_nearUnitCount[this] - 1)
                set u=s___Wave_nearUnits[s__Wave_nearUnits[this]+index]
                if u != null and GetUnitTypeId(u) != 0 and ( not IsUnitType(u, UNIT_TYPE_DEAD) ) then
                    set index=DevWave_PuntoCercano(this , GetUnitX(u) , GetUnitY(u))
                    set u=null
                    if index < 0 then
                        return false
                    endif
                    set DevWave_Cerca=DevWave_Cerca + 1
                    set s__Wave_spawnX[this]=s___Wave_pointX[s__Wave_pointX[this]+index]
                    set s__Wave_spawnY[this]=s___Wave_pointY[s__Wave_pointY[this]+index]
                    return true
                endif
                set tries=tries - 1
            endloop
            set u=null
            return false
        endfunction
''')
trozo('        // v25c: punto para el común del jugador p: 15 % cerca de su héroe, si no el nPto más cercano de 8 al azar.\n',
      '        // v25d: destino del lanzamiento desde el jefe (bx, by)', '''\
        // v25c: punto para el común del jugador p.
        // v26n: 15 % el nPto más cercano a su héroe (a 400 o más); 85 % cualquier nPto al azar, sin mirar distancia:
        // hay que salir a explorar. Sin héroe vivo, al azar.
        function DevWave_PuntoPara takes integer this,integer p returns boolean
            local unit h= Game_Hero[p]
            local integer pi= - 1
            if h != null and GetUnitTypeId(h) != 0 and UnitAlive(h) then
                if GetRandomInt(1, 100) <= s__Wave_nearUnitChance[this] then
                    set pi=DevWave_PuntoCercano(this , GetUnitX(h) , GetUnitY(h))
                    if pi >= 0 then
                        set DevWave_Cerca=DevWave_Cerca + 1
                    endif
                endif
            endif
            set h=null
            if pi < 0 then
                set pi=s__Wave_getRandomPointIndex(this)
            endif
            if pi < 0 then
                return s__Wave_selectSpawnPoint(this,800.0)
            endif
            set s__Wave_spawnX[this]=s___Wave_pointX[s__Wave_pointX[this]+pi]
            set s__Wave_spawnY[this]=s___Wave_pointY[s__Wave_pointY[this]+pi]
            return true
        endfunction
''')

# ---------- 2. Runa de vida de la élite ----------
trozo('''    else
        // v24f: munición, como una zona verde (Recarga_Tomar) sin gastar ninguna zona; no se coge con todo lleno.
''', '''    set Cur_Log = "runa " + I2S(Cur_Tipo[i]) + " jugador " + I2S(p)
''', '''    else
        // v24f: munición. v26n: runa de vida: +2 de vida máxima para siempre (como Vitalidad); siempre se coge.
        call BM_VidaMax(h, 2)
        set Her_CVida[p] = Her_CVida[p] + 2
        call SetWidgetLife(h, GetWidgetLife(h) + 2.)
        call Son_Ui(p, Son_CajaSnd, 127)
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\\\Spells\\\\Items\\\\AIlm\\\\AIlmTarget.mdl", h, "origin"))
    endif
''')
cambia('''    // v24f: pote de vida (verde) o munición (ámbar), sin seleccionar como la bolsa de oro.
''', '''    // v24f: pote de vida (verde) o munición (ámbar), sin seleccionar como la bolsa de oro.
    // v26n: 'nbm0' es ahora la runa de vida (+2 de vida máxima, roja).
''')

# ---------- 3. Refuerzo del golem: +10 de vida ----------
cambia('''    set Premio_P = p
    call ExecuteFunc("RefP_Jug")
''', '''    // v26n: +10 de vida máxima para siempre (antes 4 cartas con RefP_Jug).
    if Game_Hero[p] != null and UnitAlive(Game_Hero[p]) then
        call BM_VidaMax(Game_Hero[p], 10)
        set Her_CVida[p] = Her_CVida[p] + 10
        call SetWidgetLife(Game_Hero[p], GetWidgetLife(Game_Hero[p]) + 10.)
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\\\Spells\\\\Items\\\\AIlm\\\\AIlmTarget.mdl", Game_Hero[p], "origin"))
    endif
''')
cambia('"REFUERZO DE MEJORAS", 0.036)', '"REFUERZO DE VIDA", 0.036)')
cambia('"Acércate a la tienda · " + I2S(Ref_Resta) + " s"', '"ESC en la tienda: +10 de vida · " + I2S(Ref_Resta) + " s"')

# ---------- 4. Cajas verdes cada 2 tandas ----------
cambia('''        // v25m: cajas verdes otra vez.
        call Recarga_Ronda()
''', '''        // v25m: cajas verdes otra vez.
        // v26n: sólo al empezar las tandas 2, 4, 6 y 8 (muere el jefe de la 1, 3, 5 o 7).
        if ModuloInteger(JefePres_Ronda, 2) == 1 and JefePres_Ronda <= 7 then
            call Recarga_Ronda()
        endif
''')

# ---------- 5. Munición: 100 zonas ----------
assert src.count('p * 50 + z') == 9 and all('Recarga_' in l or l.startswith('// v26i: hasta 50 zonas')
                                           for l in src.splitlines() if 'p * 50 + z' in l)
src = src.replace('p * 50 + z', 'p * 100 + z')
cambia('// v26i: hasta 50 zonas por escenario (44 en el Caribe); índice p * 100 + z.\n',
       '// v26i: hasta 50 zonas por escenario (44 en el Caribe). v26n: hasta 100 (66 en la selva); índice p * 100 + z.\n')


# ---------- 6. Puntos de Leon en 7 y 8 ----------
def grad(i, n):
    t = 1 - abs(2 * i / (n - 1) - 1)
    a, b = (0x96, 0xcd, 0xff), (0xfa, 0xfd, 0xff)
    return ''.join('%02x' % round(x + (y - x) * t) for x, y in zip(a, b))


def color(nombre):
    letras = nombre.replace(' ', '')
    nom, k = '', 0
    for c in nombre:
        if c == ' ':
            nom += ' '
        else:
            nom += f'|cff{grad(k, len(letras))}{c}|r'
            k += 1
    return nom


def bloques(puntos, nota, nota_t):
    esc, tiendas, marcas = [], '', ''
    for E, nombre in ((7, 'Selva Zandalari'), (8, 'Templo Zandalari')):
        d = puntos[str(E)]
        esc += [f'    // v26m: {nombre} (plantilla Zandalari, zandalari_v26m.py; {nota}).',
                f'    set Esc_CX[{E}] = {f1(d["center"][0])}', f'    set Esc_CY[{E}] = {f1(d["center"][1])}']
        for p, (x, y) in enumerate(d['starts']):
            esc += [f'    set Esc_SX[{E * 8 + p}] = {f1(x)}', f'    set Esc_SY[{E * 8 + p}] = {f1(y)}']
        esc += [f'    set Esc_TiendaN[{E}] = {len(d["shop"])}', f'    set Esc_RecN[{E}] = {len(d["ammo"])}']
        for i in range(4):
            esc += [f'    set Esc_Vis[{E * 4 + i}] = {f1(d["vis"][i])}', f'    set Esc_Cam[{E * 4 + i}] = {f1(d["cam"][i])}']
        esc += [f'    set Esc_Nom[{E}] = "{color(nombre)}"', f'    set Esc_NomW[{E}] = {f1(round(31.3 * len(nombre), 1))}']
        tiendas += f'// v26m: {nombre}.{nota_t}\nfunction DevTienda_Datos{E} takes nothing returns nothing\n'
        for i, (x, y, fa) in enumerate(d['shop']):
            tiendas += f'    set DevTienda_X[{i}]={f1(x)}\n    set DevTienda_Y[{i}]={f1(y)}\n    set DevTienda_F[{i}]={f1(fa)}\n'
        for i, (x, y) in enumerate(d['ammo']):
            tiendas += f'    set Recarga_X[{i}]={f1(x)}\n    set Recarga_Y[{i}]={f1(y)}\n'
        tiendas += 'endfunction\n\n'
        marcas += f'    // v26m: {nombre}.{nota_t}\n    function DevWave_Marcadores{E} takes nothing returns nothing\n'
        for i, (x, y) in enumerate(d['wave']):
            marcas += f'        set DevWave_MarcaX[{i}] = {f1(x)}\n        set DevWave_MarcaY[{i}] = {f1(y)}\n'
        marcas += f'        set DevWave_Marcas = {len(d["wave"])}\n    endfunction\n'
    return '\n'.join(esc) + '\n', tiendas, marcas


for viejo, nuevo in zip(bloques(pv, 'puntos-v26m.json', ''),
                        bloques(pn, 'v26n: puntos de Leon, guardado-zandalari-1408',
                                ' v26n: puntos de Leon (guardado-zandalari-1408).')):
    cambia(viejo, nuevo)

# ---------- 7. Dinosaurios ----------
for r, m in razas['mascaras'].items():
    viejo = {'3': 476, '4': 996}[r]
    cambia(f'    elseif Raza == {r} then\n        set m = {viejo}\n',
           f'    elseif Raza == {r} then\n        // v26n: sin los dinosaurios (cuerpo a cuerpo).\n        set m = {m}\n')
for rid, v in razas['barras'].items():
    n = len(re.findall(rf"^    call SaveReal\(Barras_HT, 1, '{rid}', [\d.]+\)$", src, re.M))
    assert n == 1, (rid, n)
    src = re.sub(rf"^    call SaveReal\(Barras_HT, 1, '{rid}', [\d.]+\)$",
                 f"    call SaveReal(Barras_HT, 1, '{rid}', {float(v):.1f})", src, flags=re.M)
for rid, sel in razas['golpe'].items():
    pat = rf"^        call s__UnitHitShape_register\('{rid}' , [\d.]+ , ([\d.]+)\)$"
    assert len(re.findall(pat, src, re.M)) == 1, rid
    src = re.sub(pat, lambda mm: f"        call s__UnitHitShape_register('{rid}' , {sel} , {mm.group(1)})", src, flags=re.M)
for r, sig in ((3, 4), (4, 5)):
    a = src.index(f'    elseif JefePres_Raza == {r} then\n')
    b = src.index(f'    elseif JefePres_Raza == {sig} then\n', a)
    blq = src[a:b]
    for clave, m in medidas.items():
        if m['raza'] != r:
            continue
        n = m['k'] + 1
        for campo, val in (('Escala', f"{m['escala']:.4f}"), ('OX', f"{m['ox']:.1f}"), ('OY', f"{m['oy']:.1f}")):
            pat = rf'^        set JefePres_{campo}\[{n}\] = -?[\d.]+$'
            assert len(re.findall(pat, blq, re.M)) == 1, (r, n, campo)
            blq = re.sub(pat, f'        set JefePres_{campo}[{n}] = {val}', blq, flags=re.M)
    src = src[:a] + blq + src[b:]
quitar = [f'z{c}{k}' for k in (37, 47, 49) for c in 'cej']
for rid in quitar:
    pat = rf"^    elseif id == '{rid}' then\n        return [\d.]+\n"
    assert len(re.findall(pat, src, re.M)) == 1, rid
    src = re.sub(pat, '', src, flags=re.M)
cambia('// bajo su origen (Walk/Stand) + 50, por su escala, tope 450. 0 = no vuela.\n',
       '// bajo su origen (Walk/Stand) + 50, por su escala, tope 450. 0 = no vuela.\n'
       '// v26n: los tipos 7 y 9 de las razas 3 y 4 son dinosaurios: ya no vuelan.\n')


# ---------- 8. Tercer juego de diálogo (como v26m.py: textos y funciones) ----------
def corrige(t):
    fin = {int(a): int(b) for a, b in re.findall(r'set DialogueEnd\[(\d+)\] = (\d+)', t)}
    cuerpo = {(int(a), int(b)): c for a, b, c in re.findall(r'set DialogueBody(\d+)\[(\d+)\] = "([^"]*)"', t)}
    ye = {(int(a), int(b)): c for a, b, c in re.findall(r'set DialogueY(\d+)\[(\d+)\] = (-?[\d.]+)', t)}
    mover = {}
    for pg, e in fin.items():
        acum = 0.
        for s in range(1, 12):
            if ye.get((s, pg)) != ye.get((s - 1, pg)):
                acum = 0.
                continue
            a, b = cuerpo.get((s - 1, e), ''), cuerpo.get((s, e), '')
            if a and b and a.endswith(' '):
                acum += 0.0104
            if acum:
                mover[(s, pg)] = acum

    def corre(m):
        s, pg, v = int(m.group(1)), int(m.group(2)), m.group(3)
        if (s, pg) not in mover:
            return m.group(0)
        return f'set DialogueX{s}[{pg}] = {float(v) + mover[(s, pg)]:.6f}'

    return re.sub(r'set DialogueX(\d+)\[(\d+)\] = (-?[\d.]+)', corre, t)


a0 = genA.index('globals\n')
gA = genA[a0:genA.index('endglobals\n', a0)].replace(' constant integer DIALOGUE_COUNT = 70\n', '')
cabA = genA[genA.index('function DialogueText takes'):genA.index('private function Load0 takes')]
comunes = set(cuerpo for _, cuerpo in re.findall(
    r'^private function (Load\d+) takes nothing returns nothing\n(.*?)^endfunction\n', genA, re.M | re.S))


def textos(g, n):
    a = g.index('globals\n')
    assert g[a:g.index('endglobals\n', a)].replace(f' constant integer DIALOGUE_COUNT = {n}\n', '') == gA
    assert g[g.index('function DialogueText takes'):g.index('private function Load0 takes')] == cabA
    cargas = re.findall(r'^private function (Load\d+) takes nothing returns nothing\n(.*?)^endfunction\n', g, re.M | re.S)
    assert [c for c, _ in cargas] == ['Load%d' % i for i in range(len(cargas))]
    texto = [(c, cuerpo) for c, cuerpo in cargas if cuerpo not in comunes]
    assert [c for c, _ in texto] == ['Load%d' % i for i in range(len(texto))] and len(cargas) - len(texto) == 2
    assert max(int(x) for x in re.findall(r'set DialogueBody0\[(\d+)\]', ''.join(c for _, c in texto))) < 8191
    return texto


def funciones(texto, ver, que):
    pre = 'DialogueData3___'
    funcs = ''.join(f'function {pre}{c} takes nothing returns nothing\n{cuerpo}endfunction\n' for c, cuerpo in texto)
    funcs = corrige(funcs)
    funcs += f'// {ver}: el tercer juego de diálogo ({que}) sobre los mismos arrays.\n'
    return funcs + f'function {pre}Init takes nothing returns nothing\n' + ''.join(
        f' call ExecuteFunc("{pre}{c}")\n' for c, _ in texto) + 'endfunction\n'


t3v = textos(d3v.read_text('utf-8'), 42)
t3n = textos(d3n.read_text('utf-8'), 42)
# El texto nuevo puede repartirse en otro número de funciones Load (prefijos Unicode); Init las llama todas.
cambia(funciones(t3v, 'v26m', 'selva y templo Zandalari y epílogo final'),
       funciones(t3n, 'v26n', 'selva y templo Zandalari con sus dinosaurios y epílogo final'))

# ---------- 9. -prueba ----------
if prueba:
    cambia('call PreloadGenEnd("lat\\\\v26m-1.txt")', 'call PreloadGenEnd("lat\\\\v26n-1.txt")')
    cambia('call Reg("inicio v26m-prueba")', 'call Reg("inicio v26n-prueba")')
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v26n: puntos por cercanía/azar, runas y refuerzo de vida, cajas cada 2 tandas, puntos de Leon, dinosaurios',
      '(prueba)' if prueba else '')
