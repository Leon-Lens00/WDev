#!/usr/bin/env python3
r"""v33q (07/12/2026), sobre v33p: los 3 jefes de la wave hacen lo mismo (Leon).

- Fuera el jefe que llamaba élites: los 3 (A, B y C) llaman refuerzos como el B de antes y abren portales con
  enemigos de otros mapas.
- Refuerzos un 35 % menos por llamada (8 -> 5 comunes y 8 -> 5 del modelo de los jefes vistos), al haber un tercer
  jefe. Los portales no cambian (4 enemigos cada 15 s).
- Los portales traen enemigos de cualquier escenario del viaje que no sea el actual (antes sólo de los ya jugados).
- Grupos de las llamadas: A 1100-1199, B 800-899, C 1200-1299 (salen de su jefe y mueren con él, Rfz_Matar).
Uso: v33q.py ENTRADA_V33P.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'DevJefeC_Limpiar' in src and 'DevJefeA_Llamar' not in src
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


def cuerpo(nombre):
    m = list(re.finditer(r'^function %s takes[^\n]*\n.*?^endfunction\n' % nombre, src, re.M | re.S))
    assert len(m) == 1, (nombre, len(m))
    return m[0]


def en_funcion(nombre, viejo, nuevo, veces=1):
    global src
    m = cuerpo(nombre)
    t = m.group(0)
    viejo, nuevo = U(viejo), U(nuevo)
    assert t.count(viejo) == veces, (nombre, t.count(viejo), viejo[:160])
    src = src[:m.start()] + t.replace(viejo, nuevo) + src[m.end():]


def antes_de(nombre, texto):
    global src
    m = cuerpo(nombre)
    src = src[:m.start()] + U(texto) + src[m.start():]


def despues_de(nombre, texto):
    global src
    m = cuerpo(nombre)
    src = src[:m.end()] + U(texto) + src[m.end():]


# ---- globales
cambia('\nendglobals\n', '''
// v33q: los 3 jefes llaman refuerzos y abren portales de cualquier otro mapa.
real Rfz_Factor = 0.65
boolean Por_Todos = true
effect DevJefeC_Fx = null
timer DevJefeC_Reloj = null
timer DevJefeC_Carga = null
timer DevJefeC_Portal = null
integer DevJefeC_Llamadas = 0
endglobals
''')
cambia('''    set DevJefeB_Portal = CreateTimer()
''', '''    set DevJefeB_Portal = CreateTimer()
    set DevJefeC_Reloj = CreateTimer()
    set DevJefeC_Carga = CreateTimer()
    set DevJefeC_Portal = CreateTimer()
''')

# ---- refuerzos: 35 % menos, y copias para A y C
CANT = '( 16 + IntegerTertiaryOp(true, 1, IMaxBJ(1, DevWave_Jug)) ) / 2'
en_funcion('DevJefeB_Aplicar', CANT, 'Rfz_Cant()', 2)
antes_de('DevJefeB_Aplicar', '''// v33q: comunes por llamada de refuerzos (8 antes), un 35 % menos con 3 jefes.
function Rfz_Cant takes nothing returns integer
    return IMaxBJ(1, R2I(Rfz_Factor * I2R(( 16 + 1 ) / 2) + 0.5))
endfunction

''')


def clon(nombre, letra, jefe, grupos=None):
    """Copia de la función del jefe B para el jefe A o C."""
    t = cuerpo(nombre).group(0)
    for a, b in [('DevJefeB_Llamar', 'DevJefe%s_Llamar' % letra), ('DevJefeB_Aplicar', 'DevJefe%s_Aplicar' % letra),
                 ('DevJefeB_Vivo()', '%s_VivoR()' % jefe), ('DevJefeB_Fx', jefe + '_Fx'),
                 ('DevJefeB_Carga', jefe + '_Carga'), ('DevJefeB_Reloj', jefe + '_Reloj'),
                 ('DevJefeB_Llamadas', jefe + '_Llamadas'), ('DevJefeB', jefe)]:
        t = t.replace(a, b)
    if grupos:
        for a, b in [('800 + k', '%d + k' % grupos[0]), ('850 + k', '%d + k' % grupos[1]),
                     ('Ronda_Wave , 880 ,', 'Ronda_Wave , %d ,' % grupos[2])]:
            assert t.count(a) >= 1, (nombre, a)
            t = t.replace(a, b)
    assert 'DevJefeB' not in t and 'DevJefe%s_' % letra in t
    return t


aplicar_a = clon('DevJefeB_Aplicar', 'A', 'DevJefe', (1100, 1150, 1180))
aplicar_c = clon('DevJefeB_Aplicar', 'C', 'DevJefeC', (1200, 1250, 1280))
llamar_a = clon('DevJefeB_Llamar', 'A', 'DevJefe')
llamar_c = clon('DevJefeB_Llamar', 'C', 'DevJefeC')

despues_de('DevJefeB_Llamar', U('''
// v33q: el jefe A y el C llaman refuerzos como el B (copias; grupos A 1100, C 1200).
function DevJefe_VivoR takes nothing returns boolean
    return DevJefe != null and GetUnitTypeId(DevJefe) != 0 and GetWidgetLife(DevJefe) > 0.405
endfunction

function DevJefeC_VivoR takes nothing returns boolean
    return DevJefeC != null and GetUnitTypeId(DevJefeC) != 0 and GetWidgetLife(DevJefeC) > 0.405
endfunction

''') + aplicar_a + '\n' + llamar_a + '\n' + aplicar_c + '\n' + llamar_c)

# Salen de su jefe y se reparten como los demás comunes.
cambia('''            if not s__WaveSlot_isBoss[s] and s__WaveSlot_slotGroupId[s] >= 700 and s__WaveSlot_slotGroupId[s] < 900 then
                set DevWave_RepJ=DevWave_Reparto()''', '''            // v33q: y los refuerzos de A (1100) y C (1200).
            if not s__WaveSlot_isBoss[s] and ( ( s__WaveSlot_slotGroupId[s] >= 700 and s__WaveSlot_slotGroupId[s] < 900 ) or ( s__WaveSlot_slotGroupId[s] >= 1100 and s__WaveSlot_slotGroupId[s] < 1300 ) ) then
                set DevWave_RepJ=DevWave_Reparto()''')
cambia('''            if s__WaveSlot_slotGroupId[s] < 900 then
                set DevWave_JefeDe=DevJefeB
            endif
            set DevWave_DesdeJefe=( ( s__WaveSlot_slotGroupId[s] >= 800 and s__WaveSlot_slotGroupId[s] < 900 ) or ( s__WaveSlot_slotGroupId[s] >= 1100 and s__WaveSlot_slotGroupId[s] < 1200 ) )''',
       '''            if s__WaveSlot_slotGroupId[s] < 900 then
                set DevWave_JefeDe=DevJefeB
            elseif s__WaveSlot_slotGroupId[s] >= 1200 and s__WaveSlot_slotGroupId[s] < 1300 then
                set DevWave_JefeDe=DevJefeC
            endif
            set DevWave_DesdeJefe=( ( s__WaveSlot_slotGroupId[s] >= 800 and s__WaveSlot_slotGroupId[s] < 900 ) or ( s__WaveSlot_slotGroupId[s] >= 1100 and s__WaveSlot_slotGroupId[s] < 1300 ) )''')

# ---- portales: tres jefes (índices 0, 3 y 6), escenario al azar del viaje
en_funcion('Por_Jefe', '''    if i < 3 then
        return DevJefe
    endif
''', '''    if i < 3 then
        return DevJefe
    elseif i >= 6 then
        return DevJefeC
    endif
''')
despues_de('Por_QuitarB', '''
function Por_QuitarC takes nothing returns nothing
    call Por_Quitar(6)
    call Por_Quitar(7)
    call Por_Quitar(8)
endfunction
''')
en_funcion('Por_Tic', '        exitwhen i >= 6\n', '        exitwhen i >= 9\n')
en_funcion('Por_Llamar', '''    if b != 0 then
        set j = DevJefeB
    endif
''', '''    if b == 1 then
        set j = DevJefeB
    elseif b == 2 then
        set j = DevJefeC
    endif
''')
en_funcion('Por_Llamar', '''    if Por_NJug <= 0 then
''', '''    // v33q: cualquier escenario del viaje que no sea este (el 8 no está en el viaje).
    if Por_Todos then
        loop
            set Por_Esc[f] = GetRandomInt(0, 13)
            exitwhen Por_Esc[f] != 8 and Por_Esc[f] != Esc_Elegido
        endloop
        set i = 0
        loop
            exitwhen i >= 5
            set Por_Tipo[f * 5 + i] = GetRandomInt(0, 9)
            set i = i + 1
        endloop
    elseif Por_NJug <= 0 then
''')
despues_de('Por_LanzarB', '''
function Por_LanzarC takes nothing returns nothing
    if DevJefeC_VivoR() then
        call Por_Llamar(2)
        call TimerStart(DevJefeC_Portal, 15., false, function Por_LanzarC)
    endif
endfunction
''')

# ---- al salir: los 3 con refuerzos y portal
en_funcion('DevJefe_Aparece', '''    if c then
        // v33p: el C no llama ni abre portales.
    elseif b then''', '''    // v33q: los 3 llaman refuerzos y abren portales (fuera las élites del A).
    if c then
        call TimerStart(DevJefeC_Reloj, 1., false, function DevJefeC_Llamar)
        call TimerStart(DevJefeC_Portal, 1., false, function Por_LanzarC)
    elseif b then''')
en_funcion('DevJefe_Aparece', 'call TimerStart(DevJefe_Reloj, 1., false, function DevJefe_Llamar)',
           'call TimerStart(DevJefe_Reloj, 1., false, function DevJefeA_Llamar)')
en_funcion('DevJefe_Muere', '''        else
            call DevJefeC_Limpiar()
        endif''', '''        else
            call DevJefeC_Limpiar()
            // v33q: mueren sus refuerzos.
            call Rfz_Matar(1200, 1300)
        endif''')
en_funcion('DevJefeC_Limpiar', '''    local integer p = 0
''', '''    local integer p = 0
    // v33q: sus portales, su efecto de llamada y sus relojes.
    call ExecuteFunc("Por_QuitarC")
    if DevJefeC_Fx != null then
        call DestroyEffect(DevJefeC_Fx)
        set DevJefeC_Fx = null
    endif
    if DevJefeC_Reloj != null then
        call PauseTimer(DevJefeC_Reloj)
        call PauseTimer(DevJefeC_Carga)
        call PauseTimer(DevJefeC_Portal)
    endif
''')
cambia('''    set Ola_JefesMuertos = 0
    set DevJefeB_Llamadas = 0
''', '''    set Ola_JefesMuertos = 0
    set DevJefeB_Llamadas = 0
    set DevJefeC_Llamadas = 0
''')

out = src.replace('\n', '\r\n') if crlf else src
Path(sys.argv[2]).write_bytes(out.encode('latin-1'))
print('v33q listo:', Path(sys.argv[2]).name)
