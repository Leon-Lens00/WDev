#!/usr/bin/env python3
"""v24f (25/11/2026), sobre v24e: escenario circular al pasar el cursor, voces fuera, música +25 %, sonidos D.O.N
por distancia y botín de élite nuevo (plan Proyect/docs/planes/devmission-rework-v24f.md).

- Escenario: Boss_Land ya no enseña Boss_Card (Swamped) a todos: estaba a la misma profundidad que las vistas previas
  de v24d y se peleaban. La vista previa sigue al cursor (Boss_Hover) y, sin cursor sobre un escenario, la celda
  marcada. Muestras circulares 'DX03'..'DX05' (texturas_v24f.py) y vuelven la esfera, el rayo, la llamarada y las
  chispas del jefe (Boss_Efectos, el Boss_Display de v24b) al aparecer, al elegir y al decidirse.
- Voces de los enemigos al morir (v23k Peru_Muere): sin registrar; el código se queda.
- Música de oleada (Ronda_Tema): 58 -> 73.
- Sonidos D.O.N: los CreateSound que v21e pasó a 3D (y los demás que suenan sobre unidad o punto) son 2D otra vez,
  con su archivo original cuando sigue en el mapa (si no, la copia mono M3D_). Suenan con volumen local según la
  distancia del héroe de cada jugador: lleno hasta 1200, baja hasta el 3 % a 2800 y 3 % más lejos.
- Élite: 2 potes de vida y 2 de munición (antes runas de vida y maná) como unidades con Langosta 'nbv0'/'nbm0'
  (objetos_v24f.py). La munición rellena las armas como una zona verde (sin gastar la zona).
Uso: v24f.py ENTRADA.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:120])
    src = src.replace(viejo, nuevo)


# ------------------------------------------------------------------ escenario
cambia('''unit array Esc_Prev
''', '''unit array Esc_Prev
// v24f: volumen base de cada sonido D.O.N (Son_DONBase).
hashtable Son_DONHT= null
''')
cambia('''        set Esc_Prev[i] = Title_Pic('uidb', 968, 402, 356, 356, 561, Boss_Icon[i])
''', '''        // v24f: muestra circular del escenario (DX03..DX05).
        set Esc_Prev[i] = Title_Pic('uidb', 968, 402, 356, 356, 561, 'DX03' + i)
''')
cambia('''// The centre shows boss cell b: Dev Us's pick (sound, sphere birth, beam and flamestrike now, sparks at 0.6 s).
function Boss_Display takes integer b, integer p returns nothing
''', '''// v24f: los efectos del jefe de v24b alrededor de la muestra circular: esfera (nace), rayo y llamarada ahora,
// chispas a 0,6 s (Boss_Tick).
function Boss_Efectos takes nothing returns nothing
    local real k = 440 * (0.544 / 718.18930543) * 560 / (2 * 78.54 * 5.5)
    if Boss_Shield == null then
        set Boss_Shield = Boss_Fx('ubs0', 560, 5.5 * k, 1)
    endif
    call SetUnitAnimation(Boss_Shield, "birth")
    call QueueUnitAnimation(Boss_Shield, "stand")
    call Boss_Remove(Boss_Beam)
    call Boss_Remove(Boss_Flame)
    call Boss_Remove(Boss_Spark)
    set Boss_Spark = null
    set Boss_Beam = Boss_Fx('ubs1', 560, 5 * k, 2)
    set Boss_Flame = Boss_Fx('ubs2', 560, 2 * k, 0.85)
    set Boss_SparkDone = false
    set Boss_FxTime = 0
endfunction

// The centre shows boss cell b: Dev Us's pick (sound, sphere birth, beam and flamestrike now, sparks at 0.6 s).
function Boss_Display takes integer b, integer p returns nothing
''')
cambia('''    call Title_Skin(Boss_Card, Boss_Icon[b])
    // v24c: escenario: su nombre, sin la esfera ni sus efectos.
    call Esc_PonNombre(b)
    call Title_Show(Boss_Card, true)
    call Title_Show(Boss_Name, true)
endfunction
''', '''    // v24f: la muestra circular, con los efectos del jefe.
    call Title_Skin(Boss_Card, 'DX03' + b)
    call Esc_PonNombre(b)
    call Title_Show(Boss_Card, true)
    call Title_Show(Boss_Name, true)
    call Boss_Efectos()
endfunction
''')
cambia('''    set Boss_Ready = true
    call Hero_ClockShow(60)
    call Boss_Display(0, -1)
endfunction
''', '''    set Boss_Ready = true
    call Hero_ClockShow(60)
    // v24f: sin Boss_Card de Swamped para todos (se peleaba con la vista previa): la esfera y la vista de cada uno.
    call Title_Show(Boss_Card, false)
    call Boss_Efectos()
    call ExecuteFunc("Esc_Previa")
endfunction
''')
cambia('''    if GetLocalPlayer() == Player(p) then
        call SetUnitScale(Boss_Neon[p], s, s, s)
    endif
endfunction
''', '''    if GetLocalPlayer() == Player(p) then
        call SetUnitScale(Boss_Neon[p], s, s, s)
    endif
    // v24f: la vista previa sigue al cursor.
    if Boss_Ready then
        call ExecuteFunc("Esc_Previa")
    endif
endfunction
''')
cambia('''    // v24d: el centro ya muestra su escenario (Esc_Previa); sólo el sonido de elegir, para él.
    if GetLocalPlayer() == Player(p) then
        call StopSound(Boss_PickSnd, false, false)
        call StartSound(Boss_PickSnd)
    endif
''', '''    // v24d: el centro ya muestra su escenario (Esc_Previa); sólo el sonido de elegir, para él.
    if GetLocalPlayer() == Player(p) then
        call StopSound(Boss_PickSnd, false, false)
        call StartSound(Boss_PickSnd)
    endif
    // v24f: los efectos de elegir (comunes a todos: la esfera rodea la muestra de cada uno).
    call Boss_Efectos()
''')
cambia('''    if q >= 0 and q <= 7 then
        set c = Boss_Choice[q]
    endif
''', '''    if q >= 0 and q <= 7 then
        set c = Boss_Choice[q]
        // v24f: primero el escenario bajo el cursor.
        if Boss_Hover[q] >= 0 and Boss_Hover[q] <= 2 then
            set c = Boss_Hover[q]
        endif
    endif
''')

# ------------------------------------------------------------------ voces y música
cambia('''    call RegisterWaveDeathEvent(function Peru_Muere)
''', '''    // v24f: voces al morir desactivadas (Leon); Peru_Muere se queda sin registrar.
''')
cambia('''    // v23l: temas nivelados (musica_v23l.py) y un 10 % más bajos: todos a 58 (antes 48-64).
''', '''    // v23l: temas nivelados (musica_v23l.py) y un 10 % más bajos: todos a 58 (antes 48-64). v24f: +25 %, a 73.
''')
for i in range(1, 11):
    cambia(f'    call SetSoundVolume(Ronda_Tema[{i}], 58)\n', f'    call SetSoundVolume(Ronda_Tema[{i}], 73)\n')

# ------------------------------------------------------------------ sonidos D.O.N
ORIGINAL = {'M3D_BrolyCast.mp3': 'Broly Cast.mp3', 'M3D_FinishBuster.mp3': 'FinishBuster.mp3',
            'M3D_RasenganSound.mp3': 'RasenganSound.mp3', 'M3D_Rasenrengan.mp3': 'Rasenrengan.mp3',
            'M3D_SS.mp3': 'SS.mp3', 'M3D_df1.mp3': 'df (1).mp3', 'M3D_imp.mp3': 'imp.mp3',
            'M3D_meleeHitClash.mp3': 'meleeHitClash.mp3', 'M3D_nuke.mp3': 'nuke.mp3',
            'M3D_rasenganstart.mp3': 'rasenganstart.wav', 'M3D_super_kame_charge2.mp3': 'super_kame_charge2.mp3'}
base3d = set(re.findall(r'^\s*call Son_DON3D\((\w+)\)$', src, re.M))
usados = set(re.findall(r'call (?:PlaySoundOnUnitBJ|PlaySoundAtPointBJ|Son_DONSuena|Son_DONSuenaEn)\((\w+),', src))
vars_ = base3d | usados
n3d = 0


def crea(m):
    global n3d
    var, ruta, resto = m.group(1), m.group(2), m.group(3)
    if var not in vars_:
        return m.group(0)
    nombre = ruta.split('\\\\')[-1]
    if nombre in ORIGINAL:
        ruta = 'war3mapImported\\\\' + ORIGINAL[nombre]
    lp, a, b = resto.split(',')
    if a == 'true' or b == 'true':
        n3d += 1
    return f'set {var}=CreateSound("{ruta}",{lp},false,false,'


src = re.sub(r'set (\w+)=CreateSound\("([^"]+)",((?:true|false),(?:true|false),(?:true|false)),', crea, src)
assert 'M3D_BrolyCast' not in src and n3d > 100, n3d
vol = {}
for v, n in re.findall(r'call SetSoundVolume\((\w+),(\$[0-9A-Fa-f]+|\d+)\)', src):
    if v in base3d:
        vol[v] = int(n[1:], 16) if n.startswith('$') else int(n)
k = 0


def base(m):
    global k
    k += 1
    return f'{m.group(1)}call Son_DONBase({m.group(2)},{vol.get(m.group(2), 127)})'


src = re.sub(r'^(\s*)call Son_DON3D\((\w+)\)$', base, src, flags=re.M)
assert k == 116, k
n1 = src.count('call PlaySoundOnUnitBJ(')
n2 = src.count('call PlaySoundAtPointBJ(')
assert (n1, n2) == (89, 35), (n1, n2)
src = src.replace('call PlaySoundOnUnitBJ(', 'call Son_DONEnUnidad(').replace('call PlaySoundAtPointBJ(', 'call Son_DONEnPunto(')
cambia('''// v17d: sonidos de armas, impactos, explosi''', '''// v24f: sonidos de D.O.N en 2D, como eran, con volumen local por distancia al héroe de cada jugador (como el temblor):
// lleno hasta 1200, baja hasta el 3 % a 2800 y 3 % más lejos. Sólo cambia el volumen en cada cliente.
function Son_DONBase takes sound s, integer v returns nothing
    if Son_DONHT == null then
        set Son_DONHT = InitHashtable()
    endif
    call SaveInteger(Son_DONHT, GetHandleId(s), 0, v)
endfunction

function Son_DONCerca takes sound s, integer v, real x, real y returns nothing
    local unit h = Game_Hero[GetPlayerId(GetLocalPlayer())]
    local real dx
    local real dy
    local real d
    local real f = 0.03
    set bj_lastPlayedSound = s
    if s == null then
        set h = null
        return
    endif
    if h != null and GetUnitTypeId(h) != 0 then
        set dx = GetUnitX(h) - x
        set dy = GetUnitY(h) - y
    else
        set dx = GetCameraTargetPositionX() - x
        set dy = GetCameraTargetPositionY() - y
    endif
    set d = SquareRoot(dx * dx + dy * dy)
    if d <= 1200. then
        set f = 1.
    elseif d < 2800. then
        set f = 1. - 0.97 * (d - 1200.) / 1600.
    endif
    call SetSoundVolume(s, IMaxBJ(1, R2I(I2R(v) * f + 0.5)))
    call StartSound(s)
    set h = null
endfunction

function Son_DONVol takes sound s returns integer
    if Son_DONHT != null and HaveSavedInteger(Son_DONHT, GetHandleId(s), 0) then
        return LoadInteger(Son_DONHT, GetHandleId(s), 0)
    endif
    return 127
endfunction

function Son_DONEnUnidad takes sound s, real pct, unit u returns nothing
    if u == null or GetUnitTypeId(u) == 0 then
        call Son_DONCerca(s, PercentToInt(pct, 127), 1000000., 1000000.)
    else
        call Son_DONCerca(s, PercentToInt(pct, 127), GetUnitX(u), GetUnitY(u))
    endif
endfunction

function Son_DONEnPunto takes sound s, real pct, location l, real z returns nothing
    if l == null then
        call Son_DONCerca(s, PercentToInt(pct, 127), 1000000., 1000000.)
    else
        call Son_DONCerca(s, PercentToInt(pct, 127), GetLocationX(l), GetLocationY(l))
    endif
endfunction

// v17d: sonidos de armas, impactos, explosi''')
cambia('''function Son_DONSuenaEn takes sound s, unit u returns nothing
    set bj_lastPlayedSound = s
    if s != null and u != null and GetUnitTypeId(u) != 0 then
        call SetSoundPosition(s, GetUnitX(u), GetUnitY(u), 0.)
        call StartSound(s)
    endif
endfunction
''', '''function Son_DONSuenaEn takes sound s, unit u returns nothing
    // v24f: 2D con volumen por distancia (Son_DONCerca).
    if s == null then
        return
    endif
    if u != null and GetUnitTypeId(u) != 0 then
        call Son_DONCerca(s, Son_DONVol(s), GetUnitX(u), GetUnitY(u))
    else
        call Son_DONCerca(s, Son_DONVol(s), 1000000., 1000000.)
    endif
endfunction
''')

# ------------------------------------------------------------------ botín de élite
cambia('''item array Cur_It
''', '''item array Cur_It
// v24f: el botín de élite son unidades con Langosta ('nbv0' vida, 'nbm0' munición).
unit array Cur_U
''')
cambia('''function Cur_Quitar takes integer i returns nothing
    call RemoveItem(Cur_It[i])
    set Cur_N = Cur_N - 1
    set Cur_It[i] = Cur_It[Cur_N]
    set Cur_Tipo[i] = Cur_Tipo[Cur_N]
    set Cur_T[i] = Cur_T[Cur_N]
    set Cur_It[Cur_N] = null
endfunction
''', '''function Cur_Quitar takes integer i returns nothing
    call RemoveUnit(Cur_U[i])
    set Cur_N = Cur_N - 1
    set Cur_U[i] = Cur_U[Cur_N]
    set Cur_Tipo[i] = Cur_Tipo[Cur_N]
    set Cur_T[i] = Cur_T[Cur_N]
    set Cur_U[Cur_N] = null
endfunction
''')
cambia('''    else
        if c == null then
            set h = null
            return false
        endif
        set m = GetUnitState(c, UNIT_STATE_MAX_MANA)
        if m <= 0. or GetUnitState(c, UNIT_STATE_MANA) >= m - 0.5 then
            set h = null
            set c = null
            return false
        endif
        call SetUnitState(c, UNIT_STATE_MANA, RMinBJ(m, GetUnitState(c, UNIT_STATE_MANA) + 0.25 * m))
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\\\Spells\\\\Items\\\\AIma\\\\AImaTarget.mdl", h, "origin"))
    endif
''', '''    else
        // v24f: munición, como una zona verde (Recarga_Tomar) sin gastar ninguna zona; no se coge con todo lleno.
        set k = 0
        loop
            exitwhen k > 6
            set a = p * 7 + k
            if k != 5 and Arm_Tier[a] > 0 then
                set w = k * 6 + Arm_Tier[a] - 1
                if Arm_Clip[a] < Arm_MagJ(p, w) or Arm_Rva[a] < Arm_ResJ(p, w) then
                    set falta = true
                endif
            endif
            set k = k + 1
        endloop
        if not falta then
            set h = null
            set c = null
            return false
        endif
        set k = 0
        loop
            exitwhen k > 6
            set a = p * 7 + k
            if k != 5 and Arm_Tier[a] > 0 then
                set w = k * 6 + Arm_Tier[a] - 1
                set Arm_Clip[a] = Arm_MagJ(p, w)
                set Arm_Rva[a] = IMinBJ(Arm_ResJ(p, w), Arm_Rva[a] + Arm_MagJ(p, w))
            endif
            set k = k + 1
        endloop
        set Arm_Fin[p] = 0.
        call Son_Ui(p, Son_CajaSnd, 127)
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\\\Spells\\\\Items\\\\AIma\\\\AImaTarget.mdl", h, "origin"))
    endif
''')
cambia('''function Cur_Coger takes integer i, integer p returns boolean
    local unit h = Game_Hero[p]
    local unit c = Game_Ctrl[p]
    local real m
''', '''function Cur_Coger takes integer i, integer p returns boolean
    local unit h = Game_Hero[p]
    local unit c = Game_Ctrl[p]
    local real m
    local integer k
    local integer a
    local integer w
    local boolean falta = false
''')
cambia('''                set dx = GetUnitX(h) - GetItemX(Cur_It[i])
                set dy = GetUnitY(h) - GetItemY(Cur_It[i])
''', '''                set dx = GetUnitX(h) - GetUnitX(Cur_U[i])
                set dy = GetUnitY(h) - GetUnitY(Cur_U[i])
''')
cambia('''                call SetItemVisible(Cur_It[i], ModuloInteger(R2I(Cur_T[i] * 4.), 2) == 0)
''', '''                call ShowUnit(Cur_U[i], ModuloInteger(R2I(Cur_T[i] * 4.), 2) == 0)
''')
cambia('''    if tipo == 0 then
        set Cur_It[Cur_N] = CreateItem('rhe2', x, y)
    else
        set Cur_It[Cur_N] = CreateItem('rma2', x, y)
    endif
    call SetItemInvulnerable(Cur_It[Cur_N], true)
''', '''    // v24f: pote de vida (verde) o munición (ámbar), sin seleccionar como la bolsa de oro.
    if tipo == 0 then
        set Cur_U[Cur_N] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'nbv0', x, y, GetRandomReal(0., 360.))
    else
        set Cur_U[Cur_N] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'nbm0', x, y, GetRandomReal(0., 360.))
    endif
''')

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v24f: sonidos 2D', n3d, '; bases', k, '; en unidad/punto', n1, n2)
