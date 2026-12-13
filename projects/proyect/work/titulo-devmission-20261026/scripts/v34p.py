#!/usr/bin/env python3
"""v34p (08/12/2026), sobre v34o (y v34o-8). Poderes estilo Mega Man X de Cairne ('h006'). Leon: «pasamos ahora con
cairne».
- Pod_Pj(p): 0 Tauren, 1 Cairne, -1 los demás. G, Q W E R y F para los dos; w = personaje × 24 + poder × 2 (+1).
- Botones de Cairne: elegir 'Pta0' + poder × 256 + posición, F 'PHNa' + poder (normal) y 'PHCa' + poder (cargado).
- scripts/v34p_cairne_toque.j antes de Pod_Toque; scripts/v34p_cairne.j antes de Pod_Lanzar (tipos de pieza 10-20).
- Pz_Quitar devuelve la armadura guardada en Pz_H (Armadura de piedra 20, Guardia del jefe 15).
Uso: v34p.py ENTRADA_V34O.j SALIDA.j [--prueba8]
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v34o:' in src and 'v34p:' not in src
prueba8 = sys.argv[3:] == ['--prueba8']
assert sys.argv[3:] in ([], ['--prueba8'])
assert ('v34h-8 (prueba)' in src) == prueba8
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')
D = Path(__file__).resolve().parent
toque = (D / 'v34p_cairne_toque.j').read_text('utf-8')
cairne = (D / 'v34p_cairne.j').read_text('utf-8')
assert '\r' not in toque + cairne and '\t' not in toque + cairne


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


cambia('''function Pod_EsTauren takes integer p returns boolean
    return GetUnitTypeId(Game_Hero[p]) == 'h005'
endfunction
''', '''function Pod_EsTauren takes integer p returns boolean
    return GetUnitTypeId(Game_Hero[p]) == 'h005'
endfunction

// v34p: personaje con poderes: 0 Tauren, 1 Cairne, -1 los demás (sólo T y A cargada).
function Pod_Pj takes integer p returns integer
    local integer t = GetUnitTypeId(Game_Hero[p])
    if t == 'h005' then
        return 0
    elseif t == 'h006' then
        return 1
    endif
    return -1
endfunction

function Pod_BaseSel takes integer c returns integer
    if c == 1 then
        return 'Pta0'
    endif
    return 'Psa0'
endfunction

function Pod_BaseFN takes integer c returns integer
    if c == 1 then
        return 'PHNa'
    endif
    return 'PFNa'
endfunction

function Pod_BaseFC takes integer c returns integer
    if c == 1 then
        return 'PHCa'
    endif
    return 'PFCa'
endfunction
''')
# Armadura que devuelve Pz_Quitar: la guardada en Pz_H.
cambia('''    if Pz_W[i] == 7 and Pz_T[i] == 3 and Pz_Ob[i] != null and GetUnitTypeId(Pz_Ob[i]) != 0 then
        call BM_Add(Pz_Ob[i], 0, -20)''', '''    if ((Pz_W[i] == 7 and Pz_T[i] == 3) or Pz_W[i] == 31) and Pz_Ob[i] != null and GetUnitTypeId(Pz_Ob[i]) != 0 then
        call BM_Add(Pz_Ob[i], 0, - R2I(Pz_H[i]))''')
cambia('''            call BM_Add(h, 0, 20)
''', '''            call BM_Add(h, 0, 20)
            set Pz_H[i] = 20.
''')
cambia('''function Pod_Toque takes integer p, integer w, real a, real x, real y, unit u returns nothing
    local real b
''', toque + '''function Pod_Toque takes integer p, integer w, real a, real x, real y, unit u returns nothing
    local real b
    if w >= 24 then
        call Pod_ToqueC(p, w, a, x, y, u)
        return
    endif
''')
cambia('''function Pod_Lanzar takes integer p, integer k, boolean c, real px, real py returns nothing
    local unit h = Game_Hero[p]
    local integer w = k * 2
''', cairne + '''function Pod_Lanzar takes integer p, integer k, boolean c, real px, real py returns nothing
    local unit h = Game_Hero[p]
    local integer w = Pod_Pj(p) * 24 + k * 2
    if w < 0 then
        set h = null
        return
    endif
''')
cambia('''    if w <= 7 then
        call Pod_LanzarA(p, w)
    elseif w <= 15 then''', '''    if w >= 24 then
        call Pod_LanzarCairne(p, w)
    elseif w <= 7 then
        call Pod_LanzarA(p, w)
    elseif w <= 15 then''')
cambia('''        elseif t == 9 then
            set q = Pod_TPared(i)
''', '''        elseif t == 9 then
            set q = Pod_TPared(i)
        elseif t >= 10 then
            set q = Pod_TCairne(i)
''')
cambia('Pod_EsTauren(p)', 'Pod_Pj(p) >= 0', 4)
cambia("""                set id = 'Psa0' + Pod_Slot[p * 12 + s] * 256 + q""",
       """                set id = Pod_BaseSel(Pod_Pj(p)) + Pod_Slot[p * 12 + s] * 256 + q""")
cambia("""            set id = 'PFNa' + Pod_Sel[p]
            if Pod_Est[p] == 2 and Pod_Mejora[p] then
                set id = 'PFCa' + Pod_Sel[p]""", """            set id = Pod_BaseFN(Pod_Pj(p)) + Pod_Sel[p]
            if Pod_Est[p] == 2 and Pod_Mejora[p] then
                set id = Pod_BaseFC(Pod_Pj(p)) + Pod_Sel[p]""")
# El poder k va en el byte bajo de F y en el tercero de elegir (Tauren y Cairne).
cambia("""    call Pod_Lanzar(p, GetSpellAbilityId() - 'PFNa', false, GetSpellTargetX(), GetSpellTargetY())""",
       """    call Pod_Lanzar(p, ModuloInteger(GetSpellAbilityId() - 'PFNa', 256), false, GetSpellTargetX(), GetSpellTargetY())""")
cambia("""    call Pod_Lanzar(p, GetSpellAbilityId() - 'PFCa', c, GetSpellTargetX(), GetSpellTargetY())""",
       """    call Pod_Lanzar(p, ModuloInteger(GetSpellAbilityId() - 'PFCa', 256), c, GetSpellTargetX(), GetSpellTargetY())""")
cambia("""    set Pod_Sel[p] = (GetSpellAbilityId() - 'Psa0') / 256""",
       """    set Pod_Sel[p] = ModuloInteger((GetSpellAbilityId() - 'Psa0') / 256, 256)""")
cambia('''"|cffffcc00Nuevo poder:|r " + Pod_Nom[k * 2] + " (cargado: " + Pod_Nom[k * 2 + 1] + ")''',
       '''"|cffffcc00Nuevo poder:|r " + Pod_Nom[Pod_Pj(p) * 24 + k * 2] + " (cargado: " + Pod_Nom[Pod_Pj(p) * 24 + k * 2 + 1] + ")''')
cambia("""        call RegisterSpellEffectEvent('Psa3' + k * 256, function Pod_Elegir)
""", """        call RegisterSpellEffectEvent('Psa3' + k * 256, function Pod_Elegir)
        // v34p: Cairne.
        call RegisterSpellEffectEvent('PHNa' + k, function Pod_FNormal)
        call RegisterSpellEffectEvent('PHCa' + k, function Pod_FCargada)
        call RegisterSpellEffectEvent('Pta0' + k * 256, function Pod_Elegir)
        call RegisterSpellEffectEvent('Pta1' + k * 256, function Pod_Elegir)
        call RegisterSpellEffectEvent('Pta2' + k * 256, function Pod_Elegir)
        call RegisterSpellEffectEvent('Pta3' + k * 256, function Pod_Elegir)
""")
NOM = ['Pisotón de barro', 'Polvareda', 'Golpe de trueno', 'Muros de trueno', 'Piedra de guerra', 'Tótem gigante',
       'Escudo lanzado', 'Guardia del jefe', 'Jabalinas', 'Lancero espíritu', 'Pisotón helado', 'Kodo de hielo',
       'Nube de estampida', 'Remolino de kodos', 'Carga ancestral', 'Salto con pisotón', 'Hacha arrojadiza', 'Redes',
       'Kodo de guerra', 'Tambores que curan', 'Grito que atrae', 'Desafío lento', 'Onda de choque',
       'Tormenta de rayos']
assert len(NOM) == 24
cambia('''    set Pod_Nom[23] = "Lluvia de magma"
''', '''    set Pod_Nom[23] = "Lluvia de magma"
''' + ''.join(f'    set Pod_Nom[{24 + j}] = "{n}"\n' for j, n in enumerate(NOM)) + '''    // v34p: precarga del caminante espiritual del Lancero (los kodos y la copia ya se precargan).
    call RemoveUnit(CreateUnit(Player(15), 'ospw', -12000., 11048., 0.))
''')
cambia('''"-poderes: los 12 poderes y la mejora de carga. T carga, A/F cargadas, Q W E R elige, G sección."''',
       '''"-poderes: los 12 poderes y la mejora de carga (Tauren y Cairne). T carga, A/F cargadas, Q W E R elige, G sección."''')
cambia("""and a != 'Arpc' and a != 'PoT0' and a != 'PoG0' and (a < 'Psa0' or a > 'Psl3') then""",
       """and a != 'Arpc' and a != 'PoT0' and a != 'PoG0' and (a < 'Psa0' or a > 'Psl3') and (a < 'Pta0' or a > 'Ptl3') then""")
cambia('''// v34o: poderes estilo Mega Man X: carga (T), disparo cargado (A) y poderes del Tauren (G, Q W E R, F).''',
       '''// v34p: poderes de Cairne (G, Q W E R, F), como los del Tauren.
// v34o: poderes estilo Mega Man X: carga (T), disparo cargado (A) y poderes del Tauren (G, Q W E R, F).''')
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v34p: parche aplicado')
