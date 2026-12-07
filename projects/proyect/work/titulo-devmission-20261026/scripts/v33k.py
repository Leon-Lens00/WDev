"""v33k (07/12/2026), sobre v33j: comunes y élites con el modelo del jefe de su tipo en todas las razas (Leon: como en el
mapa 1; en el mapa 2 faltaba el Negro Cabeza), desde la wave en que sale ese jefe.
- 'zb' r k (común) y 'zx' r k (élite) de objetos_v33k.py, sólo donde la raza no tenía común/élite con ese modelo
  (máscaras Raza_JefeC/Raza_JefeE; Raza_JefeD = a distancia).
- Comunes: DevWave_JefeComun, antes del reparto de cada fase (grupo 780 + k) y de cada llamada del jefe B (880 + k):
  si el tipo ya sale, la mitad de los suyos (un tercio si tiene variante); si aún no sale (jefe antes que su tipo),
  una parte media tomada de los demás tipos, sin cambiar el total.
- Élites: Raza_EliteJ en los eventos, Ascenso y llamadas del jefe A: 1 de 2 (1 de 3 con variante) la del modelo del jefe;
  y 1 de 3 una élite de un jefe ya visto cuyo tipo aún no sale.
- Como los demás tipos: RazaC_K/RazaE_K/Mut_Comun, escala del HUD, barras, forma de golpe, IA, precarga y voces de
  brasileño del Negro Cabeza.
Uso: v33k.py J_ENTRADA J_SALIDA JSON(objetos_v33k.py)
"""
import json
import re
import sys
from pathlib import Path

J_IN, J_OUT, JS = sys.argv[1:4]
D = json.load(open(JS, encoding='utf-8'))
src = Path(J_IN).read_text(encoding='latin-1')


def L(s):
    return s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, n=1):
    global src
    viejo, nuevo = L(viejo), L(nuevo)
    assert src.count(viejo) == n, (src.count(viejo), viejo[:100])
    src = src.replace(viejo, nuevo)


def mascara(nombre, campo, coment):
    s = '// v33k: %s, un bit por tipo (objetos_v33k.py).\nfunction %s takes nothing returns integer\n' % (coment, nombre)
    pri = True
    for r, v in D['razas'].items():
        if v[campo]:
            s += '    %s Raza == %s then\n        return %d\n' % ('if' if pri else 'elseif', r, v[campo])
            pri = False
    if not pri:
        s += '    endif\n'
    return s + '    return 0\nendfunction\n\n'


# ---- máscaras, tipo de un id y elección (tras Jefe_K, que usan) ----
cab = '// v27e: tanda de la vida de los jefes: la wave + 5 en Rush (w1 = tanda 6 ... w5 = tanda 10).\n'
nuevo = (mascara('Raza_JefeC', 'comun', "tipos con común del modelo de su jefe ('zb')")
         + mascara('Raza_JefeE', 'elite', "tipos con élite del modelo de su jefe ('zx')")
         + mascara('Raza_JefeD', 'distancia', "comunes 'zb' que atacan a distancia") + '''function Raza_Bit takes integer m, integer k returns boolean
    local integer i = 0
    if k < 0 or k > 9 then
        return false
    endif
    loop
        exitwhen i >= k
        set m = m / 2
        set i = i + 1
    endloop
    return m - ( m / 2 ) * 2 == 1
endfunction

// v33k: el jefe del tipo k ya salió (o sale) en una wave de este mapa hasta la actual.
function Raza_JefeVisto takes integer k returns boolean
    local integer i = 0
    loop
        exitwhen i >= 2 * Ola_W()
        if Jefe_K(i) == k then
            return true
        endif
        set i = i + 1
    endloop
    return false
endfunction

// v33k: élite del tipo k: la del modelo de su jefe (1 de 2, o 1 de 3 con variante) si ese jefe ya salió; y 1 de 3, la
// de un jefe ya visto cuyo tipo aún no sale (jefe antes que sus comunes).
function Raza_EliteJ takes integer k returns integer
    local integer j = 0
    local integer n = 0
    local integer array l
    loop
        exitwhen j > 9
        if j >= DevWave_NTipos and Raza_JefeVisto(j) then
            set l[n] = j
            set n = n + 1
        endif
        set j = j + 1
    endloop
    if n > 0 and GetRandomInt(0, 2) == 0 then
        set k = l[GetRandomInt(0, n - 1)]
        if Raza_Bit(Raza_JefeE(), k) then
            return 'zx00' + Raza_Off(Raza) + k
        endif
        return 'ze00' + Raza_Off(Raza) + k
    endif
    if Raza_Bit(Raza_JefeE(), k) and Raza_JefeVisto(k) then
        set n = 1
        if Raza_TieneVar(k) then
            set n = 2
        endif
        if GetRandomInt(0, n) == 0 then
            return 'zx00' + Raza_Off(Raza) + k
        endif
    endif
    return Raza_EliteId(k)
endfunction

''')
cambia(cab, nuevo + cab)

# ---- comunes del modelo del jefe en cada fase y en las llamadas del jefe B ----
cambia('''    function DevWave_Entrada takes integer w,integer m returns integer
''', '''    // v33k: comunes 'zb' (modelo del jefe) de los tipos cuyo jefe ya salió, en el grupo g0 + k, antes del reparto de
    // DevWave_Sort entre comunes y variantes: la mitad del tipo (un tercio con variante) o, si el tipo aún no sale, una
    // parte media sacada de los demás. El total no cambia.
    function DevWave_JefeComun takes integer w,integer g0,integer m,integer t returns nothing
        local integer k= 0
        local integer c
        local integer q
        local integer i
        local integer prof
        loop
            exitwhen k > 9
            if Raza_Bit(Raza_JefeC(), k) and Raza_JefeVisto(k) then
                set c=0
                if k < m then
                    if Raza_TieneVar(k) then
                        set c=( DevWave_Sort[k] + GetRandomInt(0, 2) ) / 3
                    else
                        set c=( DevWave_Sort[k] + GetRandomInt(0, 1) ) / 2
                    endif
                    set DevWave_Sort[k]=DevWave_Sort[k] - c
                else
                    set q=IMaxBJ(1, t / IMaxBJ(1, m + 1))
                    set i=0
                    loop
                        exitwhen q <= 0 or i > 40
                        set i=i + 1
                        set q=q - 1
                        set prof=GetRandomInt(0, IMaxBJ(0, m - 1))
                        if DevWave_Sort[prof] > 1 then
                            set DevWave_Sort[prof]=DevWave_Sort[prof] - 1
                            set c=c + 1
                        else
                            set q=q + 1
                        endif
                    endloop
                endif
                if c > 0 then
                    set prof=AI_PROFILE_MELEE
                    if Raza_Bit(Raza_JefeD(), k) then
                        set prof=AI_PROFILE_RANGED
                    endif
                    call WaveUpsertSlotExByPlayer(w , g0 + k , 'zb00' + Raza_Off(Raza) + k , c , false , 9999 , 1 , 99 , - 1 , false , Player(WAVE_DEFAULT_OWNER_MIN) , prof , 0 , 0 , 1.)
                endif
            endif
            set k=k + 1
        endloop
    endfunction

    function DevWave_Entrada takes integer w,integer m returns integer
''')
cambia('''        call DevWave_Sorteo(m , t)
''', '''        call DevWave_Sorteo(m , t)
        call DevWave_JefeComun(w , 780 , m , t)
''')
cambia('''    call DevWave_Sorteo(DevWave_NTipos , ( 16 + IntegerTertiaryOp(true, 1, IMaxBJ(1, DevWave_Jug)) ) / 2)
''', '''    call DevWave_Sorteo(DevWave_NTipos , ( 16 + IntegerTertiaryOp(true, 1, IMaxBJ(1, DevWave_Jug)) ) / 2)
    // v33k: y comunes del modelo de los jefes ya vistos (grupo 880 + k).
    call DevWave_JefeComun(Ronda_Wave , 880 , DevWave_NTipos , ( 16 + IntegerTertiaryOp(true, 1, IMaxBJ(1, DevWave_Jug)) ) / 2)
''')

# ---- élites ----
cambia('call WaveUpsertSlotExByPlayer(Ronda_Wave , grupo , Raza_EliteId(k) ,', 'call WaveUpsertSlotExByPlayer(Ronda_Wave , grupo , Raza_EliteJ(k) ,')
cambia('call WaveUpsertSlotExByPlayer(Ronda_Wave , 900 + k , Raza_EliteId(k) ,', 'call WaveUpsertSlotExByPlayer(Ronda_Wave , 900 + k , Raza_EliteJ(k) ,')
cambia('call WaveUpsertSlotExByPlayer(Ronda_Wave , 1100 + k , Raza_EliteId(k) ,', 'call WaveUpsertSlotExByPlayer(Ronda_Wave , 1100 + k , Raza_EliteJ(k) ,')

# ---- reconocer 'zb'/'zx' como su tipo ----
cambia('''        return Raza_KDe(id - 'ze00')
    endif
    return Raza_KDe(id - 'zw00')
endfunction''', '''        return Raza_KDe(id - 'ze00')
    elseif Raza_KDe(id - 'zw00') >= 0 then
        return Raza_KDe(id - 'zw00')
    endif
    // v33k: élite del modelo del jefe.
    return Raza_KDe(id - 'zx00')
endfunction''')
cambia('''        return Raza_KDe(id - 'zc00')
    endif
    return Raza_KDe(id - 'zv00')
endfunction''', '''        return Raza_KDe(id - 'zc00')
    elseif Raza_KDe(id - 'zv00') >= 0 then
        return Raza_KDe(id - 'zv00')
    endif
    // v33k: común del modelo del jefe.
    return Raza_KDe(id - 'zb00')
endfunction''')
cambia("        if id == DevWave_TipoN(k) or id == DevWave_TipoN(k) + ( 'zv00' - 'zc00' ) then",
       "        // v33k: y el común del modelo de su jefe.\n"
       "        if id == DevWave_TipoN(k) or id == DevWave_TipoN(k) + ( 'zv00' - 'zc00' ) or id == DevWave_TipoN(k) + ( 'zb00' - 'zc00' ) then")

# ---- IA y precarga ----
cambia('''        call WaveAIEnableChaseSprint('zw00' + Raza_Off(k / 10) + k - (k / 10) * 10, 500., 40., 3600., 0., "")
''', '''        call WaveAIEnableChaseSprint('zw00' + Raza_Off(k / 10) + k - (k / 10) * 10, 500., 40., 3600., 0., "")
        // v33k: y la élite del modelo del jefe.
        call WaveAIEnableChaseSprint('zx00' + Raza_Off(k / 10) + k - (k / 10) * 10, 500., 40., 3600., 0., "")
''')
cambia('''            call WaveAIEnableLowLifeHaste('zw00' + Raza_Off(k / 10) + k - (k / 10) * 10, 50., 40., "")
''', '''            call WaveAIEnableLowLifeHaste('zw00' + Raza_Off(k / 10) + k - (k / 10) * 10, 50., 40., "")
            call WaveAIEnableLowLifeHaste('zb00' + Raza_Off(k / 10) + k - (k / 10) * 10, 50., 40., "")
            call WaveAIEnableLowLifeHaste('zx00' + Raza_Off(k / 10) + k - (k / 10) * 10, 50., 40., "")
''')
cambia('''                call RemoveUnit(CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'zw00' + Raza_Off(Raza) + i, x, y, 0.))
            endif
''', '''                call RemoveUnit(CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'zw00' + Raza_Off(Raza) + i, x, y, 0.))
            endif
            // v33k: y los del modelo del jefe.
            if Raza_Bit(Raza_JefeC(), i) then
                call RemoveUnit(CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'zb00' + Raza_Off(Raza) + i, x, y, 0.))
            endif
            if Raza_Bit(Raza_JefeE(), i) then
                call RemoveUnit(CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'zx00' + Raza_Off(Raza) + i, x, y, 0.))
            endif
''')
# La precarga está antes de las máscaras? Comprobar orden de definición más abajo.

# ---- voces de brasileño del Negro Cabeza ----
cambia("if not ( ( id >= 'zv60' and id <= 'zv69' ) or ( id >= 'zw60' and id <= 'zw69' ) or id == 'zj68' or id == 'zj69' ) then",
       "if not ( ( id >= 'zv60' and id <= 'zv69' ) or ( id >= 'zw60' and id <= 'zw69' ) or id == 'zj68' or id == 'zj69' or id == 'zb68' or id == 'zx68' ) then")

# ---- tablas por id: escala del HUD, barras y forma de golpe ----
def ultimo(patron):
    v = {}
    for m in re.finditer(patron, src):
        v[m.group(1)] = float(m.group(2))
    return v


esc_hud = ultimo(r"call SaveReal\(UI_HT, 3, '(\w{4})', ([\d.]+)\)")
barras = ultimo(r"call SaveReal\(Barras_HT, 1, '(\w{4})', ([\d.]+)\)")
golpe = {m.group(1): float(m.group(3)) for m in re.finditer(r"call s__UnitHitShape_register\('(\w{4})' , ([\d.]+) , ([\d.]+)\)", src)}
l_hud, l_bar, l_gol = [], [], []
for u in D['unidades']:
    i, f, j = u['id'], u['fuente'], u['jefe']
    assert i not in esc_hud and i not in barras and i not in golpe, i
    l_hud.append("    call SaveReal(UI_HT, 3, '%s', %s)\n" % (i, u['escala']))
    rel = u['escala'] / esc_hud[j]
    l_bar.append("    call SaveReal(Barras_HT, 1, '%s', %.1f)\n" % (i, round(barras[j] * rel) if j in barras else barras.get(f, 0.)))
    col = golpe.get(f, golpe.get(j, 31.) * rel)
    l_gol.append("        call s__UnitHitShape_register('%s' , %s , %.1f)\n" % (i, u['golpe'], col))


def tras_ultima(patron, lineas):
    global src
    m = list(re.finditer(patron, src))[-1]
    src = src[:m.end()] + L(''.join(lineas)) + src[m.end():]


tras_ultima(r"    call SaveReal\(UI_HT, 3, 'z\w{3}', [\d.]+\)\n", ["    // v33k: comunes y élites del modelo del jefe.\n"] + l_hud)
tras_ultima(r"    call SaveReal\(Barras_HT, 1, 'z\w{3}', [\d.]+\)\n", ["    // v33k: comunes y élites del modelo del jefe.\n"] + l_bar)
tras_ultima(r"        call s__UnitHitShape_register\('z\w{3}' , [\d.]+ , [\d.]+\)\n", ["        // v33k: comunes y élites del modelo del jefe.\n"] + l_gol)

Path(J_OUT).write_text(src, encoding='latin-1')
print('v33k ok: %d tipos' % len(D['unidades']))
