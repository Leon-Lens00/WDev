#!/usr/bin/env python3
"""v26i (27/11/2026), sobre v26h: puntos del Caribe de Leon, munición, subfusil/rifle, voladoras y marca del golem.

Leon: "ya estan los puntos"; "los cartuchos de elite solo subiran [las] balas cargadas, ya no aumentara cargador
adicional"; "subfusil tendra el disparo por segundo del rifle scar, y rifle scar tendra ahora el disparo por segundo del
subfusil [...] a la rifle scar le vamos a quitar a la mitad los cartuchos como cargador [...] vendra con un aumento de
danio para que no pierda poder, ajustar eso con las tier"; "las unidades voladoras [...] estan pegadas al suelo, le
vamos dar algo de altura [...] forma de cuervo"; "en punto donde va a bajar el golem tendra un efecto especial".

1. Costa del Caribe (escenario 6) con los puntos de puntos/guardado-caribe-1015 (unidades.json, leído con
   puntos_caribe_v26g.py): 100 de oleada, 14 de tienda (facing del 'hpea' más cercano), 44 de munición. Todos en la
   zona transitable del centro con 96 de holgura (comprobado con el wpm de v26f). Las zonas de munición por jugador
   pasan de 26 a 50 por escenario (Recarga_Usada/Recarga_Fx, índice p * 50 + z).
2. Caja de élite: sólo llena el cargador (balas cargadas hasta el cargador), sin cargadores de más ni reserva; no se
   coge con el cargador lleno.
3. Cadencias de v25n intercambiadas: subfusil 10 disparos/s y rifle 8. Rifle con medio cargador y media reserva
   ((M + 1) / 2, R / 2) y daño por tier para el mismo daño sostenido con recarga (M / (M * 0,1 + Rec) contra
   m / (m * 0,125 + Rec)): T1 28→44 … T7 297→425. El subfusil no cambia de daño.
4. Voladoras (modelos de unidades que vuelan en el juego, pero con movimiento terrestre): al nacer, 'Amrf' quitar/poner
   y altura (hondo del modelo bajo el origen + 50) × escala, tope 450. Al morir bajan al suelo.
5. Golem: Fountain of Souls (Vinz, sin su luz; efectos_v26i.cjs) en el punto donde caerá mientras está arriba o
   bajando; se quita al tocar el suelo.
Uso: v26i.py ENTRADA_V26H.j SALIDA.j UNIDADES_JSON
"""
import json
import math
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src
src = src.replace('\r\n', '\n')
d = json.loads(Path(sys.argv[3]).read_text())
U = lambda s: s.encode('utf-8').decode('latin-1')
f1 = lambda v: f'{float(v):.1f}'


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


def funcion(cab, nuevo_cuerpo):
    """Cambia el cuerpo de la función que empieza con la línea cab (hasta su endfunction)."""
    global src
    i = src.index(cab)
    fin = '    endfunction\n' if cab.startswith('    ') else 'endfunction\n'
    j = src.index(fin, i)
    src = src[:i] + cab + nuevo_cuerpo + src[j:]


# ---------- 1. Puntos del Caribe ----------
assert len(d['wave']) == 100 and len(d['shop']) == 14 and len(d['ammo']) == 44 and len(d['hpea']) == 14
libres = list(d['hpea'])
tiendas = []
for x, y in d['shop']:
    h = min(libres, key=lambda h: (h[0] - x) ** 2 + (h[1] - y) ** 2)
    assert math.hypot(h[0] - x, h[1] - y) < 200
    libres.remove(h)
    tiendas.append((x, y, h[2]))
cambia('    set Esc_TiendaN[6] = 4\n    set Esc_RecN[6] = 8\n',
       '    // v26i: puntos de Leon (guardado-caribe-1015).\n    set Esc_TiendaN[6] = 14\n    set Esc_RecN[6] = 44\n')
cuerpo = ''.join(f'    set DevTienda_X[{i}]={f1(x)}\n    set DevTienda_Y[{i}]={f1(y)}\n    set DevTienda_F[{i}]={f1(f)}\n'
                 for i, (x, y, f) in enumerate(tiendas))
cuerpo += ''.join(f'    set Recarga_X[{i}]={f1(x)}\n    set Recarga_Y[{i}]={f1(y)}\n' for i, (x, y) in enumerate(d['ammo']))
funcion('function DevTienda_Datos6 takes nothing returns nothing\n', cuerpo)
cuerpo = ''.join(f'        set DevWave_MarcaX[{i}] = {f1(x)}\n        set DevWave_MarcaY[{i}] = {f1(y)}\n'
                 for i, (x, y) in enumerate(d['wave']))
funcion('    function DevWave_Marcadores6 takes nothing returns nothing\n', cuerpo + f'        set DevWave_Marcas = {len(d["wave"])}\n')
cambia('p * 26 + z', 'p * 50 + z', 8)
cambia('// Un efecto por zona y jugador, creado en todos los clientes; el modelo sólo en el del jugador.\n',
       '// Un efecto por zona y jugador, creado en todos los clientes; el modelo sólo en el del jugador.\n'
       '// v26i: hasta 50 zonas por escenario (44 en el Caribe); índice p * 50 + z.\n')

# ---------- 2. Caja de élite: sólo el cargador ----------
cambia('''                if Arm_Clip[a] < 3 * Arm_MagJ(p, w) or Arm_Rva[a] < Arm_ResJ(p, w) then
''', '''                // v26i: sólo cuenta el cargador.
                if Arm_Clip[a] < Arm_MagJ(p, w) then
''')
cambia('''                set Arm_Clip[a] = IMinBJ(Arm_Clip[a] + Arm_MagJ(p, w), 3 * Arm_MagJ(p, w))
                set Arm_Rva[a] = IMinBJ(Arm_ResJ(p, w), Arm_Rva[a] + Arm_MagJ(p, w))
''', '''                // v26i: la caja sólo llena las balas cargadas, sin cargadores de más ni reserva.
                set Arm_Clip[a] = IMaxBJ(Arm_Clip[a], Arm_MagJ(p, w))
                // v26i: registro de la caja (sólo en la -prueba).
''')

# ---------- 3. Subfusil y rifle ----------
RIFLE = {14: (25, 250, 28, 2.5), 15: (30, 300, 42, 2.2), 16: (30, 330, 63, 2.0), 17: (35, 350, 94, 2.0),
         18: (40, 400, 143, 1.8), 19: (45, 450, 206, 1.7), 20: (50, 500, 297, 1.6)}
fila = []
for w, (M, R, D, rec) in RIFLE.items():
    for nom, v in (('Mag', M), ('Res', R), ('Rec', rec)):
        cambia(f'    set Arm_{nom}[{w}] = {v if nom != "Rec" else f"{v:.1f}"}\n', f'    set Arm_{nom}[{w}] = {v if nom != "Rec" else f"{v:.1f}"}\n')
    cambia(f'    set Arm_Dano[{w}] = {D}.\n', f'    set Arm_Dano[{w}] = {D}.\n')
    m = (M + 1) // 2
    nd = round(D * (M / (M * 0.1 + rec)) / (m / (m * 0.125 + rec)))
    fila.append(f'    set Arm_Mag[{w}] = {m}\n    set Arm_Res[{w}] = {R // 2}\n    set Arm_Dano[{w}] = {nd}.\n')
cambia('''        set Arm_Int[7 + i] = 0.125
        set Arm_Int[14 + i] = 0.1
''', '''        // v26i: intercambiadas: subfusil 10 y rifle 8.
        set Arm_Int[7 + i] = 0.1
        set Arm_Int[14 + i] = 0.125
''')
cambia('''        set i = i + 1
    endloop
endfunction

// v14l: tipo de daño (Arm_Tipo) a tipo de ataque del motor; la tabla propia está en war3mapMisc.txt.
''', '''        set i = i + 1
    endloop
    // v26i: rifle con medio cargador y media reserva; daño para el mismo daño sostenido (con recarga) a 8 por segundo.
''' + ''.join(fila) + '''endfunction

// v14l: tipo de daño (Arm_Tipo) a tipo de ataque del motor; la tabla propia está en war3mapMisc.txt.
''')

# ---------- 4. Voladoras ----------
HONDO = {'08': 66, '15': 49, '16': 61, '18': 119, '25': 59, '29': 101, '37': 87, '47': 80, '49': 135, '56': 105,
         '78': 59, '85': 16}
ESCALA = {'zc08': 1.20, 'ze08': 1.92, 'zj08': 5.19, 'zc15': 1.00, 'ze15': 1.60, 'zj15': 5.63, 'zc16': 1.00,
          'ze16': 1.60, 'zj16': 3.93, 'zc18': 1.00, 'ze18': 1.60, 'zj18': 2.37, 'zc25': 1.00, 'ze25': 1.60,
          'zj25': 3.45, 'zc29': 1.00, 'ze29': 1.60, 'zj29': 2.41, 'zc37': 1.00, 'ze37': 1.60, 'zj37': 4.04,
          'zc47': 1.00, 'ze47': 1.60, 'zj47': 3.98, 'zc49': 1.00, 'ze49': 1.60, 'zj49': 2.64, 'zc56': 0.70,
          'ze56': 1.12, 'zj56': 2.20, 'zc78': 1.00, 'zc85': 1.30, 'ze85': 2.08, 'zj85': 6.57}
alto = {k: min(450, round((HONDO[k[2:]] + 50) * e)) for k, e in ESCALA.items()}
ramas = ''.join(f'    {"if" if i == 0 else "elseif"} id == \'{k}\' then\n        return {h}.\n'
                for i, (k, h) in enumerate(alto.items()))
cambia('integer DevTienda_Estado= 0\n', '''integer DevTienda_Estado= 0
// v26i: marca del punto donde caerá el golem; voladoras alzadas.
effect DevTienda_Marca= null
integer Vol_N= 0
''')
cambia('    function PendingSpawn_execute takes nothing returns nothing\n', '''// v26i: altura de las voladoras (modelo que vuela en el juego, movimiento terrestre en las oleadas): hondo del modelo
// bajo su origen (Walk/Stand) + 50, por su escala, tope 450. 0 = no vuela.
function Vol_Altura takes integer id returns real
''' + ramas + '''    endif
    return 0.
endfunction

function Vol_Alzar takes unit u returns nothing
    local real h = Vol_Altura(GetUnitTypeId(u))
    if h > 0. then
        call UnitAddAbility(u, 'Amrf')
        call UnitRemoveAbility(u, 'Amrf')
        call SetUnitFlyHeight(u, h, 0.)
        set Vol_N = Vol_N + 1
        // v26i: registro de voladoras (sólo en la -prueba).
    endif
endfunction

// Al morir, baja al suelo.
function Vol_Caer takes unit u returns nothing
    if Vol_Altura(GetUnitTypeId(u)) > 0. then
        call SetUnitFlyHeight(u, 0., 400.)
    endif
endfunction

    function PendingSpawn_execute takes nothing returns nothing
''')
cambia('''            call sc__Wave_registerWaveUnit(s__PendingSpawn_wave[ps],u , s__PendingSpawn_slot[ps] , s__WaveSlot_isBoss[s__PendingSpawn_slot[ps]] , false)
''', '''            call sc__Wave_registerWaveUnit(s__PendingSpawn_wave[ps],u , s__PendingSpawn_slot[ps] , s__WaveSlot_isBoss[s__PendingSpawn_slot[ps]] , false)
            // v26i: voladoras con algo de altura.
            call Vol_Alzar(u)
''')
cambia('''function Oro_Muerte takes nothing returns nothing
    local integer o = GetPlayerId(GetOwningPlayer(GetTriggerUnit()))
    local integer k
''', '''function Oro_Muerte takes nothing returns nothing
    local integer o = GetPlayerId(GetOwningPlayer(GetTriggerUnit()))
    local integer k
    // v26i: las voladoras caen al suelo.
    call Vol_Caer(GetTriggerUnit())
''')

# ---------- 5. Marca del golem ----------
cambia('''    call ShowUnit(Shop_Golem, false)
    set DevTienda_Estado=0
endfunction
''', '''    call ShowUnit(Shop_Golem, false)
    set DevTienda_Estado=0
    // v26i: Fountain of Souls donde caerá, hasta que toque el suelo.
    if DevTienda_Marca != null then
        call DestroyEffect(DevTienda_Marca)
    endif
    set DevTienda_Marca=AddSpecialEffect("war3mapImported\\\\FountainOfSouls.mdx", DevTienda_X[k], DevTienda_Y[k])
    // v26i: registro de la marca (sólo en la -prueba).
endfunction
''')
cambia('''            call QueueUnitAnimation(Shop_Golem, "stand")
            set DevTienda_Estado=2
''', '''            call QueueUnitAnimation(Shop_Golem, "stand")
            set DevTienda_Estado=2
            // v26i: el golem ya está abajo: fuera la marca.
            if DevTienda_Marca != null then
                call DestroyEffect(DevTienda_Marca)
                set DevTienda_Marca=null
            endif
''')
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v26i: Caribe 100/14/44, caja sólo cargador, subfusil 10 y rifle 8 rps, rifle', [f.split('\n')[2].split('= ')[1] for f in fila],
      'voladoras', len(alto), 'marca del golem')
