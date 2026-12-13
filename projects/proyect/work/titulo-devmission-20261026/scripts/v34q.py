#!/usr/bin/env python3
"""v34q (08/12/2026), sobre v34p (y v34p-8). Poderes estilo Mega Man X de Ivan, Fénix, Invoker, Soldado, Lob, Yetix y
Shinigami (personajes 2-8). Leon: «puedes aplicar los mismo con el resto de personajes, ya sabes sus naturalueza para
aplicarlas correctamente».
- Pod_Pj(p): 0 Tauren, 1 Cairne, 2 Ivan, 3 Fénix, 4 Invoker, 5 Soldado, 6 Lob, 7 Yetix, 8 Shinigami.
- Botones del personaje c ≥ 2: elegir 'QAa0' + c × 65536 + poder × 256 + posición; F 'RANa' + c × 65536 + poder
  (normal) y 'RACa' + c × 65536 + poder (cargado). Ningún id propio empieza por Q o R (objetos_v34q.py lo comprueba).
- Motor genérico de datos: scripts/v34q_gen.j (efectos, antes de Pod_Toque) y v34q_gen2.j (lanzamientos y piezas
  21-31, antes de Pod_Lanzar); la tabla de poderes está en scripts/poderes_v34q.py (w 48-215, subpoderes 216+).
- Pz_B: daño base del disparo al crear cada pieza (lo que nace de ella lo usa). Pz_Quitar devuelve la armadura
  (Pz_TY) y la opacidad (Pz_TX) de las zonas y órbitas genéricas que siguen al héroe.
Uso: v34q.py ENTRADA_V34P.j SALIDA.j [--prueba8]
"""
import sys
from pathlib import Path

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D))
import poderes_v34q as P

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v34p:' in src and 'v34q:' not in src
prueba8 = sys.argv[3:] == ['--prueba8']
assert sys.argv[3:] in ([], ['--prueba8'])
assert ('v34h-8 (prueba)' in src) == prueba8
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')
gen = (D / 'v34q_gen.j').read_text('utf-8')
gen2 = (D / 'v34q_gen2.j').read_text('utf-8')
assert '\r' not in gen + gen2 and '\t' not in gen + gen2
P.comprobar()


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


# Globales: daño base por pieza y tabla Pg_*.
GLOB = ['real array Pz_B']
for k in P.CAMPOS_I:
    GLOB.append(f'integer array Pg_{P.JNOM[k]}')
for k in P.CAMPOS_R:
    GLOB.append(f'real array Pg_{P.JNOM[k]}')
for k in P.CAMPOS_S:
    GLOB.append(f'string array Pg_{P.JNOM[k]}')
cambia('\nreal array Pz_TY\n', '\nreal array Pz_TY\n// v34q: daño base de cada pieza y tabla del motor genérico de poderes.\n' + '\n'.join(GLOB) + '\n')
cambia('''    set Pz_TY[i] = 0.
    return i''', '''    set Pz_TY[i] = 0.
    set Pz_B[i] = Pod_PB
    return i''')
cambia('''    set Pz_TY[i] = Pz_TY[j]
''', '''    set Pz_TY[i] = Pz_TY[j]
    set Pz_B[i] = Pz_B[j]
''')
cambia('''    if Pz_E[i] != null then
        call DestroyEffect(Pz_E[i])
    endif
    if Pz_E2[i] != null then''', '''    // v34q: zonas y órbitas genéricas sobre el héroe: armadura (Pz_TY) y opacidad (Pz_TX).
    if Pz_W[i] >= 48 and (Pz_T[i] == 23 or Pz_T[i] == 27) and Pz_Ob[i] != null and GetUnitTypeId(Pz_Ob[i]) != 0 then
        if Pz_TY[i] > 0. then
            call BM_Add(Pz_Ob[i], 0, - R2I(Pz_TY[i]))
        endif
        if Pz_TX[i] == 1. then
            call SetUnitVertexColor(Pz_Ob[i], 255, 255, 255, 255)
        endif
    endif
    if Pz_E[i] != null then
        call DestroyEffect(Pz_E[i])
    endif
    if Pz_E2[i] != null then''')

# Personajes y botones.
cambia('''// v34p: personaje con poderes: 0 Tauren, 1 Cairne, -1 los demás (sólo T y A cargada).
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
''', '''// v34p: personaje con poderes: 0 Tauren, 1 Cairne, -1 los demás (sólo T y A cargada).
// v34q: 2 Ivan, 3 Fénix, 4 Invoker, 5 Soldado, 6 Lob, 7 Yetix, 8 Shinigami.
function Pod_Pj takes integer p returns integer
    local integer t = GetUnitTypeId(Game_Hero[p])
    if t == 'h005' then
        return 0
    elseif t == 'h006' then
        return 1
''' + ''.join(f'''    elseif t == '{u}' then
        return {c}
''' for c, u in enumerate(P.UNIDAD, start=2)) + '''    endif
    return -1
endfunction

// v34q: los personajes 2-8 llevan 'QAa0' / 'RANa' / 'RACa' + personaje × 65536.
function Pod_BaseSel takes integer c returns integer
    if c >= 2 then
        return 'QAa0' + c * 65536
    elseif c == 1 then
        return 'Pta0'
    endif
    return 'Psa0'
endfunction

function Pod_BaseFN takes integer c returns integer
    if c >= 2 then
        return 'RANa' + c * 65536
    elseif c == 1 then
        return 'PHNa'
    endif
    return 'PFNa'
endfunction

function Pod_BaseFC takes integer c returns integer
    if c >= 2 then
        return 'RACa' + c * 65536
    elseif c == 1 then
        return 'PHCa'
    endif
    return 'PFCa'
endfunction
''')
cambia('''function Pod_Toque takes integer p, integer w, real a, real x, real y, unit u returns nothing
    local real b
    if w >= 24 then''', gen + '''function Pod_Toque takes integer p, integer w, real a, real x, real y, unit u returns nothing
    local real b
    if w >= 48 then
        call Pod_ToqueG(p, w, a, x, y, u)
        return
    endif
    if w >= 24 then''')
cambia('''function Pod_Lanzar takes integer p, integer k, boolean c, real px, real py returns nothing
''', gen2 + P.jass() + '''function Pod_Lanzar takes integer p, integer k, boolean c, real px, real py returns nothing
''')
cambia('''    if w >= 24 then
        call Pod_LanzarCairne(p, w)''', '''    if w >= 48 then
        call Pod_LanzarG(p, w)
    elseif w >= 24 then
        call Pod_LanzarCairne(p, w)''')
cambia('''        elseif t >= 10 then
            set q = Pod_TCairne(i)''', '''        elseif t >= 21 then
            set q = Pod_TGen(i)
        elseif t >= 10 then
            set q = Pod_TCairne(i)''')

# Registro de botones, nombres y precargas (en su propio hilo: 504 registros).
REG = ['// v34q: botones, nombres y precargas de los personajes 2-8 (ExecuteFunc desde Pod_Init).',
       'function PodG_Registrar takes nothing returns nothing',
       '    local integer c = 2',
       '    local integer k',
       '    local integer q',
       '    loop',
       '        exitwhen c > 8',
       '        set k = 0',
       '        loop',
       '            exitwhen k > 11',
       '            call RegisterSpellEffectEvent(Pod_BaseFN(c) + k, function Pod_FNormal)',
       '            call RegisterSpellEffectEvent(Pod_BaseFC(c) + k, function Pod_FCargada)',
       '            set q = 0',
       '            loop',
       '                exitwhen q > 3',
       '                call RegisterSpellEffectEvent(Pod_BaseSel(c) + k * 256 + q, function Pod_Elegir)',
       '                set q = q + 1',
       '            endloop',
       '            set k = k + 1',
       '        endloop',
       '        set c = c + 1',
       '    endloop']
REG += [f'    set Pod_Nom[{w}] = "{n}"' for w, n in P.nombres()]
for u in ('hmtt', 'hgyr', 'uban', 'npng', 'osw2'):
    REG.append(f"    call RemoveUnit(CreateUnit(Player(15), '{u}', -12000., 11048., 0.))")
REG += ['endfunction', '', '']
cambia('''function Pod_Init takes nothing returns nothing
''', '\n'.join(REG) + '''function Pod_Init takes nothing returns nothing
''')
cambia('''    call RemoveUnit(CreateUnit(Player(15), 'ospw', -12000., 11048., 0.))
    set Pod_Reloj = CreateTimer()''', '''    call RemoveUnit(CreateUnit(Player(15), 'ospw', -12000., 11048., 0.))
    // v34q: datos y botones de los demás personajes.
    call ExecuteFunc("PodG_Datos")
    call ExecuteFunc("PodG_Registrar")
    set Pod_Reloj = CreateTimer()''')
cambia('''"-poderes: los 12 poderes y la mejora de carga (Tauren y Cairne). T carga, A/F cargadas, Q W E R elige, G sección."''',
       '''"-poderes: los 12 poderes de tu personaje y la mejora de carga. T carga, A/F cargadas, Q W E R elige, G sección."''')
cambia("""and (a < 'Pta0' or a > 'Ptl3') then""", """and (a < 'Pta0' or a > 'Ptl3') and (a < 'QCa0' or a > 'QIl3') then""")
cambia('''// v34p: poderes de Cairne (G, Q W E R, F), como los del Tauren.''',
       '''// v34q: poderes de Ivan, Fénix, Invoker, Soldado, Lob, Yetix y Shinigami con el motor genérico (scripts/poderes_v34q.py).
// v34p: poderes de Cairne (G, Q W E R, F), como los del Tauren.''')
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v34q: parche aplicado')
