#!/usr/bin/env python3
"""v27w (30/11/2026), sobre v27v: fuera todo lo de Battle Stadium D.O.N.
Leon: "vamos a remover todo lo relacionado con DON, modelos personajes y otros, si en un futuro lo volvemos a agregar
tendremos este mapa o anteriores versiones de referencia".
Personajes que salen: Goku, Freezer (y Golden), Future Trunks, Naruto (y Kyuubi), Naruto Kurama, Vegeta y Vegito, ocultos
desde v25q. Quedan Tauren, Cairne e Ivan.
1. Recortes a mano en nuestras funciones (registro de personajes, piezas del MVP, formas de golpe, bonos de daño,
   cadencia por forma, cortes de canalización, procs, técnicas 40-62 y 89-104, Don_Init, Game_Cuerpo, -pj, botones).
2. Fuera las funciones y globales de D.O.N (prefijos de PRE) que ya no usa nada de lo que queda; las que siguen en uso
   (Don_Nombre, Don_Init, Don_Botones) se conservan y se listan.
Uso: v27w.py ENTRADA_V27V.j SALIDA.j [QUITADO.txt]   (QUITADO: texto de lo quitado, para seguir objetos e imports)
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')
quitado = []

def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:300])
    quitado.append(viejo)
    src = src.replace(viejo, nuevo)

def quita_lineas(patron, n):
    """Quita las n líneas que cumplen el patrón (regex)."""
    global src
    ls = src.split('\n'); fuera = [l for l in ls if re.search(patron, l)]
    assert len(fuera) == n, (patron, len(fuera))
    quitado.extend(fuera)
    src = '\n'.join(l for l in ls if not re.search(patron, l))

assert 'v27w' not in src
DON = ('hGok', 'hFrz', 'hFrG', 'hTrk', 'hNar', 'hNaK', 'hKur', 'hVeg', 'hVto')
alt = '|'.join(DON)

# 1. Registro de personajes, formas de golpe y piezas del MVP.
quita_lineas(r"call Pj_Fijar\('(%s)'" % alt, 9)
quita_lineas(r'// v21y: Naruto Kurama \(2\.1a\), celda 6; cabeza|// v22b: Vegeta \(2\.1a\), celda 7; cabeza'
             r'|// v22d: Vegito \(2\.1a\), celda 8; cabeza', 3)
quita_lineas(r"call s__UnitHitShape_register\('(%s)'" % alt, 9)
quita_lineas(r"set k = Mvp_Pieza\(p, h, i, k, '", 13)
quita_lineas(r'// v22l: A069 es la cabeza normal|// v21s: cabezas de Trunks de 2\.1a', 2)

# 2. Bonos de daño de Goku (Kaioken) y Freezer/Trunks/Kurama.
cambia('''        // v21i: Kaioken de Goku (buff B05J en su cuerpo) suma daño a las armas, como el Inner Fire de D.O.N al ataque.
        if Kai_Bono[p] > 0. and G2V_Caster[7150] != null and GetPlayerId(GetOwningPlayer(G2V_Caster[7150])) == p and GetUnitAbilityLevel(G2V_Caster[7150], 'B05J') > 0 then
            set d = d * ( 1. + Kai_Bono[p] )
        endif
''', '')
src = src.replace(U('''        // v21n: Golden Form de Freezer (buff B025 en su cuerpo); v21s: Sword of Hope de Trunks (B05L); v21y: manto de
        // Kurama (B04L).
        if Fz_Bono[p] > 0.'''), U('        if Fz_Bono[p] > 0.'))
cambia('''        if Fz_Bono[p] > 0. and (GetUnitAbilityLevel(Game_Hero[p], 'B025') > 0 or GetUnitAbilityLevel(Game_Hero[p], 'B05L') > 0 or GetUnitAbilityLevel(Game_Hero[p], 'B04L') > 0) then
            set d = d * ( 1. + Fz_Bono[p] )
        endif
''', '')

# 3. Procs por impacto (Freezer fuera) y cadencia por forma.
cambia(" or GetUnitTypeId(Game_Hero[Prc_P]) == 'hFrz' or GetUnitTypeId(Game_Hero[Prc_P]) == 'hFrG'", '')
cambia('''    elseif t == 'hFrz' or t == 'hFrG' then
        // v21n: Death Saucer con tier: un disco cada 10 s como mucho.
        if not Dcp_Ocupada(p, 'A0IY') and Dcp_Lanzar(h, 'A0IY', 0, "roar", null, 0., 0.) then
            set Prc_Listo[p] = ahora + 10.
        endif
''', '')
cambia('return Arm_Int[w] / ( 1. + Frm_CAD * I2R(Frm_Nivel(p)) ) / ( 1. + Arm_BCad[p * 7 + w / 7] )',
       'return Arm_Int[w] / ( 1. + Arm_BCad[p * 7 + w / 7] )')

# 4. Disparo y dash ya no cortan canalizaciones de D.O.N.
corte = re.compile(r'        // v16u: disparar o hacer dash corta las canalizaciones[^\n]*\n        if \(s__RapidPair_actor\[this\] == Gk_Cuerpo[^\n]*\n'
                   r'            call IssueImmediateOrderById\(s__RapidPair_actor\[this\], 851972\)\n        endif\n')
assert len(corte.findall(src)) == 2
quitado.extend(corte.findall(src)); src = corte.sub('', src)

# 5. Técnicas: Naruto W, vigilancia de formas y tablas 40-62 / 89-104.
cambia('''        // v20r: la W de Naruto es Senpuu fuera del Kyuubi y Chakra Blast (mismo nivel) dentro.
        if x == 58 then
            set n = IMinBJ(1, Tec_Niv[p * 200 + 59])
            set Tec_Niv[p * 200 + 58] = n
            set v = n > 0 and GetUnitTypeId(Game_Hero[p]) == 'hNaK'
        elseif x == 59 then
            set v = n > 0 and GetUnitTypeId(Game_Hero[p]) != 'hNaK'
        elseif x == 71 then''', '''        if x == 71 then''')
cambia('''function Tec_Vigila takes nothing returns nothing
    local integer p = 0
    local integer t
    call Frm_Reloj()
    loop
        exitwhen p >= 12
        if Game_Hero[p] != null then
            set t = GetUnitTypeId(Game_Hero[p])
            if t != Tec_Visto[p] then
                set Tec_Visto[p] = t
                if t == 'hNar' or t == 'hNaK' or t == 'hFrz' or t == 'hFrG' then
                    call Tec_Aplicar(p)
                endif
            endif
        endif
        set p = p + 1
    endloop
endfunction''', '''function Tec_Vigila takes nothing returns nothing
    // v27w: sin personajes de D.O.N no hay formas que vigilar.
endfunction''')
a = src.index('    set Tec_T6[40] = 5800.\n')
b = src.index("    set Cua_Tex[104] = 'DK12'\n") + len("    set Cua_Tex[104] = 'DK12'\n")
bloque = src[a:b]
for k in re.findall(r'\[(\d+)\]', bloque):
    assert 40 <= int(k) <= 62 or 89 <= int(k) <= 104, k
assert src[b:].startswith('    set t = null\nendfunction'), src[b:b + 60]
quitado.append(bloque); src = src[:a] + src[b:]

# 6. Don_Init: sólo Tauren, Cairne e Ivan.
a = src.index('function Don_Init takes nothing returns nothing\n'); b = src.index('endfunction\n', a)
cuerpo = src[a:b].split('\n')
queda = []
for l in cuerpo:
    s = l.strip()
    if (s.startswith('function Don_Init') or s == 'local integer i = 0'
            or re.match(r"call RegisterSpellEffectEvent\('A[TCI][bq]\d', function (Cop|Ivn)_\w+\)$", s)
            or s in ('// v27g: Ivan.', '// v27j: la Q y la W lanzan una copia de Kael.', U('// v27k: E Fénix.'),
                     'set Cop_Marcados = CreateGroup()', 'call TimerStart(CreateTimer(), 0.25, true, function Gua_Tick)',
                     'call Tec_Init()', 'call V24k_Cartas()')):
        queda.append(l)
    else:
        assert s == '' or re.search(r'Don_|Dcp_|Dres_|G2|InitDON|Ku_|Ve_|Vt_|Tr_|Na_|^//|^loop|^endloop|^exitwhen|^set i = i', s), s
        quitado.append(l)
assert sum('RegisterSpellEffectEvent' in l for l in queda) == 16, queda
src = src[:a] + '\n'.join(queda) + '\n' + src[b:]

# 7. Cuerpo del héroe, botones, -pj y puntos de forma.
cambia('''    if Gk_Toca(p) then
        set id='hGok'
    endif
    set id=Don_Id(p, id)
''', '')
cambia('''    if id == 'hGok' then
        call Gk_Botones(p)
    endif
    call Don_Botones(p, id)''', '''    call Don_Botones(p, id)''')
cambia('''    if id == 'hGok' then
        call Gk_Armar(p)
    endif
    call Don_Armar(p, id)
''', '')
cambia('''    if (k == 2 and Gk_Dueno >= 0 and Gk_Dueno != p) or (k >= 3 and Don_Dueno[k] >= 0 and Don_Dueno[k] != p) then
        call Pj_Aviso(pl, "-pj: ese personaje ya lo tiene otro jugador.")
        return
    endif
''', '')
a = src.index('    // suelta el h\xe9roe de D.O.N que ten\xeda\n') if '    // suelta el h\xe9roe de D.O.N que ten\xeda\n' in src else None
assert a is not None
fin = '''        set i = i + 1
    endloop
'''
b = src.index(fin, a) + len(fin)
assert 'Gk_Dueno == p' in src[a:b] and 'Don_Dueno[i] == p' in src[a:b] and src[a:b].count('\n') == 12, src[a:b]
quitado.append(src[a:b]); src = src[:a] + src[b:]
cambia('        set Frm_Pts[q] = 0\n', '')
cambia('''    elseif id != 'hGok' and id != 'hFrz' and id != 'hTrk' and id != 'hNar' and id != 'hKur' and id != 'hVeg' and id != 'hVto' then
        call UnitAddAbility(Game_Ctrl[p], 'ATa1')''', '''    else
        call UnitAddAbility(Game_Ctrl[p], 'ATa1')''')
a = src.index("    if id == 'hFrz' then\n        call UnitAddAbility(Game_Ctrl[p], 'AFz3')")
b = src.index("        call UnitAddAbility(Game_Ctrl[p], 'AVt5')\n    endif\n", a) + len("        call UnitAddAbility(Game_Ctrl[p], 'AVt5')\n    endif\n")
assert src[b:].startswith('endfunction'), src[b:b + 40]
quitado.append(src[a:b]); src = src[:a] + src[b:]
cambia('    call ExecuteFunc("Gk_Init")\n', '')
quita_lineas(r"^    call Ret_Crear\([3-8], 'dp[ftnkvw][3-8]'\)$", 6)
quita_lineas(r"^    // v25q: oculto \(s.{1,2}lo Tauren y Cairne\)\. set Hero_Icon\[[2-8]\] = 'DT4[GFTNKVW]'$"
             r"|^    // v16u: h.{1,2}roes de D\.O\.N 1\.8c \(iconos de su ficha\)$"
             r"|^    // v21y: Naruto Kurama\.$|^    // v22b: Vegeta\.$|^    // v22d: Vegito\.$", 11)

# 7b. -pj sólo 0-2, precarga sin copias de D.O.N y menú de técnicas de la intro sin sus iconos ni textos.
cambia('''    if StringLength(n) != 1 or k < 0 or k > 8 or (k == 0 and n != "0") then
        call Pj_Aviso(pl, "Uso: -pj N   0 Tauren, 1 Cairne, 2 Goku, 3 Freezer, 4 Trunks, 5 Naruto, 6 Kurama, 7 Vegeta, 8 Vegito")''',
       '''    if StringLength(n) != 1 or k < 0 or k > 2 or (k == 0 and n != "0") then
        call Pj_Aviso(pl, "Uso: -pj N   0 Tauren, 1 Cairne, 2 Ivan")''')
quita_lineas(r"call RemoveUnit\(CreateUnit\(Player\(15\), 'hCp[GFHTNKUVW]'|// v19c: copias de los personajes de D\.O\.N\.", 10)
TDON = set(range(40, 63)) | set(range(89, 105))
def recorta_funcion(nombre, fuera, n):
    global src
    a = src.index('function %s takes' % nombre); b = src.index('\nendfunction', a)
    ls = src[a:b].split('\n'); marca = [fuera(l) for l in ls]; q = [l for l, f in zip(ls, marca) if f]
    assert n is None or len(q) == n, (nombre, len(q))
    print(nombre, 'quitadas', len(q), 'líneas')
    quitado.extend(q); src = src[:a] + '\n'.join(l for l, f in zip(ls, marca) if not f) + src[b:]
def ico(l):
    m = re.match(r"\s*(?:set Hab_Ico\[(\d+)\] = Title_Pic\(|call SetUnitScale\(Hab_Ico\[(\d+)\], 0, 0, 0\)$)", l)
    return bool(m) and int(m.group(1) or m.group(2)) in TDON
recorta_funcion('Hab_Build', ico, 78)
estado = {'g2': False}
def datos(l):
    m = re.match(r'\s*set Hab_(N|Orden|Nom|L)\[(\d+)\] = (.*)$', l)
    if not m:
        return bool(re.match(r'\s*//.*(Goku|Freezer|Trunks|Naruto|Kurama|Vegeta|Vegito|D\.O\.N)', l))
    a, k, v = m.group(1), int(m.group(2)), m.group(3)
    if a == 'N':
        if k == 2:   # el primer Hab_N[2] es el de Goku (luego Ivan lo reescribe)
            r = not estado['g2']; estado['g2'] = True; return r
        return 3 <= k <= 8
    if a == 'Orden':
        return 24 <= k <= 71 or (16 <= k <= 23 and int(v) in TDON)
    return (k if a == 'Nom' else k // 8) in TDON
recorta_funcion('Hab_Datos', datos, None)
for x in sorted(TDON):
    assert not re.search(r'Hab_(Nom|Ico)\[%d\] =' % x, src), x
assert not re.search(r'Hab_L\[(3[2-9]\d|4\d\d|50[0-3]|7[1-9]\d|8[0-3]\d)\] =', src)

# 8. Funciones y globales de D.O.N que ya nadie usa.
PRE = ('G2F_ G2_ G2V_ G2T_ G2S_ G2Z_ G2Y_ G2X_ G2W_ G2U_ GkF_ GkV_ Gk_ FzF_ FzV_ Fz_ TrF_ TrV_ Tr_ NaF_ NaV_ Na_ Vte_ Vt_ '
       'Ve_ Ku_ Kai_ Rs_ Frm_ Dcp_ Dres_ Jun_ Don_ Son_DON').split()
PRE = tuple(PRE)
cand = lambda n: n.startswith(PRE)
ident = re.compile(r'[A-Za-z_]\w*')

def limpio(l):
    l = re.sub(r'"(?:\\.|[^"\\])*"', '""', l)
    return l.split('//')[0]

while True:
    ls = src.split('\n')
    g0 = ls.index('globals'); g1 = ls.index('endglobals')
    fun = {}; cur = None
    for i, l in enumerate(ls):
        m = re.match(r'\s*(?:constant\s+)?function\s+(\w+)\s+takes', l)
        if m: cur = m.group(1); fun[cur] = [i, None]
        elif re.match(r'\s*endfunction\b', l) and cur: fun[cur][1] = i; cur = None
    glo = {}
    for i in range(g0 + 1, g1):
        m = re.match(r'\s*(?:constant\s+)?\w+\s+(?:array\s+)?(\w+)', ls[i])
        if m and not ls[i].strip().startswith('//'): glo[m.group(1)] = i
    dentro = [None] * len(ls)
    for n, (a, b) in fun.items():
        for i in range(a, b + 1): dentro[i] = n
    usados = set()
    for i, l in enumerate(ls):
        o = dentro[i]
        if o is not None and cand(o): continue
        if g0 < i < g1:
            m = re.match(r'\s*(?:constant\s+)?\w+\s+(?:array\s+)?(\w+)', l)
            if m and cand(m.group(1)): continue
        usados.update(t for t in ident.findall(limpio(l)) if cand(t))
        usados.update(re.findall(r'ExecuteFunc\("(\w+)"\)', l))
    # cierre: lo que usan las funciones candidatas que siguen
    pend = [n for n in fun if cand(n) and n in usados]
    while pend:
        n = pend.pop(); a, b = fun[n]
        for l in ls[a:b + 1]:
            for t in ident.findall(limpio(l)) + re.findall(r'ExecuteFunc\("(\w+)"\)', l):
                if cand(t) and t not in usados:
                    usados.add(t)
                    if t in fun: pend.append(t)
    fuera_f = [n for n in fun if cand(n) and n not in usados]
    fuera_g = [g for g in glo if cand(g) and g not in usados]
    if not fuera_f and not fuera_g:
        break
    borrar = set()
    for n in fuera_f:
        a, b = fun[n]; borrar.update(range(a, b + 1))
    for g in fuera_g:
        borrar.add(glo[g])
    quitado.extend(ls[i] for i in sorted(borrar))
    src = '\n'.join(l for i, l in enumerate(ls) if i not in borrar)
    print('quitadas %d funciones y %d globales' % (len(fuera_f), len(fuera_g)))
siguen_f = sorted(n for n in fun if cand(n)); siguen_g = sorted(g for g in glo if cand(g))
print('siguen funciones:', siguen_f)
print('siguen globales:', siguen_g)
assert set(siguen_f) <= {'Don_Nombre', 'Don_Init', 'Don_Botones'}, siguen_f
assert not siguen_g, siguen_g
for f in re.findall(r'ExecuteFunc\("(\w+)"\)', src):
    assert re.search(r'function\s+%s\s+takes' % f, src), f

# 9. Nombres de versión.
var = ''
mm = re.search(r'call Reg\("inicio v27v-([a-z0-9-]+)"\)', src)
if mm:
    var = mm.group(1)
    cambia('call Reg("inicio v27v-%s")' % var, 'call Reg("inicio v27w-%s")' % var)
for x, y in (('call PreloadGenEnd("lat\\\\v27v-1.txt")', 'call PreloadGenEnd("lat\\\\v27w-1.txt")'),
             ('"lat\\\\v27v-lan-j"', '"lat\\\\v27w-lan-j"'), ('"lat\\\\v27v-registro-j"', '"lat\\\\v27w-registro-j"')):
    assert src.count(x) <= 1, x
    src = src.replace(x, y)
assert 'v27v-' not in re.sub(r'//[^\n]*', '', src), 'quedan nombres v27v'
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
if len(sys.argv) > 3:
    Path(sys.argv[3]).write_bytes('\n'.join(quitado).encode('latin-1'))
print('v27w: sin D.O.N', var and '(registro %s)' % var, '; líneas', src.count('\n') + 1)
