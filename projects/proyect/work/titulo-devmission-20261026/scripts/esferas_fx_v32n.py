#!/usr/bin/env python3
"""v32n (06/12/2026): interfaz oculta a los demás jugadores con escala local y esferas de localizador como efecto.

Leon: "la esfera va como efecto en el icono indicador, ese efecto se altera con el tamanio del icono, como un jugador no
llega a ver la interfaz de otro debido a que su interfaz esta en escala 0 con local ese efecto tambien se reduce";
método de InventorySys (UserInterface___LocalReal).

- Escala local: HealthBars__Dummy guarda el dueño (UI_HT 4); Esc_Pon, Esc_Si y Hud_Escala (los únicos SetUnitScale
  del mapa además de la ocultación a 0) multiplican por Hud_Loc(u): 1 para el dueño, 0 para los demás. Las unidades
  se siguen creando en todos los clientes; sólo el tamaño es local. El alfa local se queda (doble protección).
- Esferas: fuera las unidades DevJefe_Esfera, DevJefeB_Esfera, Bolsa_Esfera, Obj_Esf, Mue_Esf y Caz_Esf (21 por
  jugador). Cada icono guarda la ruta de su esfera (UI_HT 5) y Esf_Ver la crea pegada a su origen al aparecer en el
  borde (nace con Birth como antes) y la destruye al ocultarse (UI_HT 6). El color y la escala relativa van en el
  modelo (esfera_fx_v32n.cjs); Esf_Ruta cambia de modelo si cambia el color.
- Precarga: un uso de cada modelo nuevo; fuera el de JefeEsfera.mdx.
Uso: esferas_fx_v32n.py J_ENTRADA J_SALIDA
"""
import re
import sys

src = open(sys.argv[1], 'rb').read().decode('latin-1')
R = 'war3mapImported\\\\Esf%s.mdx'


def r(a, b, n=1):
    global src
    c = src.count(a)
    assert c == n, (c, a[:90])
    src = src.replace(a, b)


def rx(pat, rep, n):
    global src
    src, c = re.subn(pat, rep, src, flags=re.M)
    assert c == n, (c, pat)


ESF = {'DevJefe_Esfera': 'DevJefe_Icono', 'DevJefeB_Esfera': 'DevJefeB_Icono', 'Bolsa_Esfera': 'Bolsa_Icono',
       'Obj_Esf': 'Obj_Ico', 'Mue_Esf': 'Mue_Ico', 'Caz_Esf': 'Caz_Ico'}

# ---- creación: la unidad esfera pasa a ruta guardada en el icono
for esf, ico, ruta, n in (('DevJefeB_Esfera', 'DevJefeB_Icono', 'Jefe', 1), ('DevJefe_Esfera', 'DevJefe_Icono', 'Jefe', 1),
                          ('Bolsa_Esfera', 'Bolsa_Icono', 'Oro', 1), ('Obj_Esf', 'Obj_Ico', 'Mis', 1),
                          ('Mue_Esf', 'Mue_Ico', 'MisAzul', 1), ('Caz_Esf', 'Caz_Ico', 'Caz', 1)):
    e = re.escape(esf)
    rx(r'^([ \t]*)set %s(\[[^\]]*\]) ?= ?HealthBars__Dummy\([^\n]*\n' % e,
       lambda m: '%scall Esf_Ruta(%s%s, "%s")\n' % (m.group(1), ico, m.group(2), R % ruta), n)
    rx(r'^[ \t]*call (UnitAddAbility|UnitRemoveAbility)\(%s\[[^\n]*\n' % e, '', 2 * n)
    rx(r'^[ \t]*call (Esc_Pon|Esc_Si)\(%s\[[^\n]*\n' % e, '', 2 if esf == 'Caz_Esf' else n)  # Caz: también el pulso
rx(r'^[ \t]*call SetUnitVertexColor\((Mue_Esf\[p \* 6 \+ k\]|Caz_Esf\[p\]), [^\n]*\n', '', 2)
# Hud_Ver(.., false) justo tras la creación: ya no hace falta (el efecto no existe hasta mostrarse).
for esf, idx in (('DevJefeB_Esfera', 'p'), ('DevJefe_Esfera', 'p'), ('Bolsa_Esfera', 'p * 6 + k'), ('Obj_Esf', 'p * 6 + k'),
                 ('Mue_Esf', 'p * 6 + k'), ('Caz_Esf', 'p')):
    rx(r'(call Esf_Ruta\(%s\[%s\], "[^"]*"\)\n)[ \t]*call Hud_Ver\(%s\[%s\], false\)\n'
       % (ESF[esf], re.escape(idx), esf, re.escape(idx)), r'\1', 1)

# ---- mostrar / ocultar: la esfera sigue al icono; nace al mostrarse
for esf, ico in ESF.items():
    e = re.escape(esf)
    rx(r'^([ \t]*)call Hud_Ver\(%s(\[[^\]]*\]), true\)\n[ \t]*(?://[^\n]*\n[ \t]*)?call SetUnitAnimation\(%s\[[^\]]*\], "birth"\)\n'
       r'[ \t]*call QueueUnitAnimation\(%s\[[^\]]*\], "stand"\)\n' % (e, e, e),
       lambda m: '%scall Esf_Ver(%s%s, true)\n' % (m.group(1), ico, m.group(2)), 0 if esf == 'Caz_Esf' else 1)
    rx(r'call Hud_Ver\(%s(\[[^\]]*\]), false\)' % e, lambda m: 'call Esf_Ver(%s%s, false)' % (ico, m.group(1)),
       {'DevJefe_Esfera': 2, 'DevJefeB_Esfera': 2, 'Bolsa_Esfera': 1, 'Obj_Esf': 2, 'Mue_Esf': 2, 'Caz_Esf': 0}[esf])
    rx(r'^[ \t]*call HealthBars__Place\(%s\[[^\n]*\n' % e, '', 1)
rx(r'^[ \t]*// Icono y esfera son billboard y est[^\n]*\n', '', 2)
r('''    call Hud_Ver(Caz_Ico[p], ver)
    call Hud_Ver(Caz_Esf[p], ver)
''', '''    if ver == Hud_Oculto(Caz_Ico[p]) then
        call Esf_Ver(Caz_Ico[p], ver)
    endif
    call Hud_Ver(Caz_Ico[p], ver)
''')

# ---- color
r('''                call SetUnitVertexColor(Mue_Esf[p * 6], 120, 255, 120, a8)''',
  '''                call Esf_Ruta(Mue_Ico[p * 6], "%s")''' % (R % 'MisVerde'))
r('''                call SetUnitVertexColor(Mue_Esf[p * 6], 120, 180, 255, a8)''',
  '''                call Esf_Ruta(Mue_Ico[p * 6], "%s")''' % (R % 'MisAzul'))
r('call Mis_EsfColor(Obj_Esf[p * 6 + k], Mis_Tipo, a8)', 'call Mis_EsfColor(Obj_Ico[p * 6 + k], Mis_Tipo)')
m = re.search(r'^function Mis_EsfColor takes.*?^endfunction\n', src, re.M | re.S)
src = src[:m.start()] + '''function Mis_EsfColor takes unit u, integer t returns nothing
    // v32n: el color va en el modelo de la esfera (antes SetUnitVertexColor en la unidad esfera).
    if t == 1 then
        call Esf_Ruta(u, "%s")
    elseif t == 4 or t == 7 then
        call Esf_Ruta(u, "%s")
    elseif t == 5 then
        call Esf_Ruta(u, "%s")
    elseif t == 6 then
        call Esf_Ruta(u, "%s")
    else
        call Esf_Ruta(u, "%s")
    endif
endfunction
''' % (R % 'MisAzul', R % 'MisMorada', R % 'MisAmarilla', R % 'MisVerde', R % 'Mis') + src[m.end():]

# ---- quitar al jefe
for j in ('DevJefe', 'DevJefeB'):
    r('''            call RemoveUnit(%s_Icono[p])
            call RemoveUnit(%s_Esfera[p])
            set %s_Icono[p]=null
            set %s_Esfera[p]=null
''' % (j, j, j, j), '''            call Esf_Quitar(%s_Icono[p])
            call RemoveUnit(%s_Icono[p])
            set %s_Icono[p]=null
''' % (j, j, j))

# ---- escala local
r('''    call SetUnitVertexColor(u, 255, 255, 255, alpha)
    if p >= 0 and p < 12 then
''', '''    call SetUnitVertexColor(u, 255, 255, 255, alpha)
    if p >= 0 and p < 12 then
        // v32n: dueño de la pieza, para la escala local (Hud_Loc).
        call SaveInteger(UI_HT, 4, GetHandleId(u), p + 1)
''')
a = src.index('function Esc_Si takes unit u')
r('''    call SetUnitScale(u, x, y, z)
endfunction''', '''    set m = Hud_Loc(u)
    call SetUnitScale(u, x * m, y * m, z * m)
endfunction''', 2)
for f in ('Esc_Si', 'Esc_Pon'):
    i = src.index('function %s takes unit u, real x, real y, real z returns nothing\n' % f)
    j = src.index('\n', i) + 1
    src = src[:j] + '    local real m\n' + src[j:]
r('''        call SetUnitScale(u, LoadReal(Esc_HT, h, 1), LoadReal(Esc_HT, h, 2), LoadReal(Esc_HT, h, 3))''',
  '''        set m = Hud_Loc(u)
        call SetUnitScale(u, LoadReal(Esc_HT, h, 1) * m, LoadReal(Esc_HT, h, 2) * m, LoadReal(Esc_HT, h, 3) * m)''')
r('''        call SetUnitScale(u, LoadReal(UI_HT, 3, t), LoadReal(UI_HT, 3, t), LoadReal(UI_HT, 3, t))
    else
        call SetUnitScale(u, 1., 1., 1.)''', '''        set m = LoadReal(UI_HT, 3, t) * Hud_Loc(u)
        call SetUnitScale(u, m, m, m)
    else
        set m = Hud_Loc(u)
        call SetUnitScale(u, m, m, m)''')
r('''function Hud_Escala takes unit u, integer h returns nothing
    local integer t
''', '''function Hud_Escala takes unit u, integer h returns nothing
    local integer t
    local real m
''')
# Funciones nuevas antes de Esc_Pon/Esc_Si (las primeras que las usan).
NUEVAS = '''// v32n: escala local como InventorySys (LocalReal): una pieza de interfaz sólo tiene tamaño para su dueño; en los
// demás clientes va a escala 0, y los efectos pegados (esferas) se encogen con ella. Sin dueño guardado: 1.
function Hud_Loc takes unit u returns real
    local integer o = LoadInteger(UI_HT, 4, GetHandleId(u))
    if o == 0 or GetLocalPlayer() == Player(o - 1) then
        return 1.
    endif
    return 0.
endfunction

// v32n: esfera de localizador como efecto pegado al icono (antes otra unidad). Ruta en UI_HT 5, efecto en UI_HT 6.
function Esf_Ver takes unit u, boolean b returns nothing
    local integer h = GetHandleId(u)
    local effect e = LoadEffectHandle(UI_HT, 6, h)
    if e != null then
        call DestroyEffect(e)
        call RemoveSavedHandle(UI_HT, 6, h)
    endif
    if b and HaveSavedString(UI_HT, 5, h) then
        call SaveEffectHandle(UI_HT, 6, h, AddSpecialEffectTarget(LoadStr(UI_HT, 5, h), u, "origin"))
    endif
    set e = null
endfunction

function Esf_Ruta takes unit u, string s returns nothing
    local integer h = GetHandleId(u)
    if LoadStr(UI_HT, 5, h) == s then
        return
    endif
    call SaveStr(UI_HT, 5, h, s)
    if HaveSavedHandle(UI_HT, 6, h) then
        call Esf_Ver(u, true)
    endif
endfunction

function Esf_Quitar takes unit u returns nothing
    call Esf_Ver(u, false)
    call RemoveSavedString(UI_HT, 5, GetHandleId(u))
endfunction

'''
i = min(src.index('function Esc_Si takes unit u'), src.index('function Esc_Pon takes unit u'))
src = src[:i] + NUEVAS + src[i:]

# ---- precarga
# La línea de JefeEsfera.mdx ya no está si precarga_v32n.py corrió con el manifiesto que la quita: entonces las líneas
# nuevas van tras la cabecera de Precarga_Todo.
NUEVAS_PRE = ''.join('    call DestroyEffect(AddSpecialEffect("%s", x, y))\n' % (R % n)
                     for n in ('Jefe', 'Oro', 'Mis', 'MisAzul', 'MisMorada', 'MisAmarilla', 'MisVerde', 'Caz'))
VIEJA = '    call DestroyEffect(AddSpecialEffect("war3mapImported\\\\JefeEsfera.mdx", x, y))\n'
if src.count(VIEJA) == 1:
    r(VIEJA, NUEVAS_PRE)
else:
    a = src.index('function Precarga_Todo takes nothing returns nothing\n')
    b = src.index('    local real y = -7000.\n', a) + len('    local real y = -7000.\n')
    assert src.index('endfunction', a) > b
    src = src[:b] + NUEVAS_PRE + src[b:]

# ---- globales sin uso
g_fin = src.index('\nendglobals')
for v in ESF:
    assert not re.search(r'\b%s\b' % v, src[g_fin:]), v
    g2 = re.sub(r'\n[ \t]*unit array %s\b[^\n]*' % v, '', src[:g_fin])
    assert len(g2) < g_fin, v
    src = g2 + src[g_fin:]
    g_fin = len(g2)
rx(r"^[ \t]*// La esfera del tablero de estrategia, plana y rub[^\n]*\n[ \t]*// 60 [^\n]*\n",
   "            // v32n: la esfera es un efecto pegado al icono (EsfJefe.mdx, escala relativa en el modelo).\n", 1)
assert "'ubj0'" not in src and "'ubjb'" not in src
open(sys.argv[2], 'wb').write(src.encode('latin-1'))
print('ok')
