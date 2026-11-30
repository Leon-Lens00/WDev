#!/usr/bin/env python3
"""v24i (25/11/2026), sobre v24h: dos jefes por oleada (plan docs/planes/devmission-rework-v24f.md, punto 8).

- Cada oleada (dificultad n, tipos 0..n-1) trae los jefes de sus dos tipos nuevos, n-2 y n-1 (con Ronda_Paso 1, sólo
  el de n-1). Salen uno tras otro: el primero cuando sólo quedan jefes por matar (killGate 2) y el segundo al morir el
  primero (killGate 1). Cada uno con su presentación, su barra con icono y su nombre (JefePres_Ronda avanza en
  DevJefe_Muere y la puerta vuelve a pedir presentación).
- El tipo 0 no tiene gigante: en la oleada 1 su jefe es su élite ('ze' r 0), con presentación, barra, icono y nombre
  propios (objetos_v24i.py y jefe_pres_v24i.py; medidas en JefePres_Medidas[1]). Sale con la mitad de la vida de un
  jefe de la ronda por jugador, no gasta la cola de élites, recibe las mutaciones de jefe y suelta las bolsas de jefe.
Uso: v24i.py ENTRADA.j SALIDA.j MEDIDAS_JSON
"""
import json
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
medidas = json.loads(Path(sys.argv[3]).read_text())
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:120])
    src = src.replace(viejo, nuevo)


cambia('integer JefePres_N= 2\n', '''integer JefePres_N= 2
// v24i: jefes de la oleada que faltan por salir (contando el que está) y élite que sale como jefe (oleada 1).
integer Jefe_Pend= 0
unit Jefe_Elite= null
''')

# Jefes de los dos tipos nuevos, uno tras otro.
cambia('''        // El jefe, del tipo nuevo de la ronda, sale cuando sólo queda él por matar.
        if n >= 2 then
            set JefePres_Ronda=n
            set JefePres_Raza=Raza
            set JefePres_Lista=false
            call WaveAddSlotExByPlayer(w , DevJefe_Tipo(n) , 1 , false , 1 , 2 , 2 , 1 , true , Player(WAVE_DEFAULT_OWNER_MIN) , DevWave_Perfil[n - 1] , 0 , 0 , 1.)
        endif
    endfunction''', '''        // v24i: los jefes de los tipos nuevos (n - Ronda_Paso .. n - 1), uno tras otro: el primero cuando sólo quedan
        // jefes por matar y cada siguiente al morir el anterior (killGate = jefes que quedan). El del tipo 0 es su élite.
        set k=IMaxBJ(0, n - Ronda_Paso)
        set Jefe_Pend=n - k
        set Jefe_Elite=null
        set JefePres_Ronda=k + 1
        set JefePres_Raza=Raza
        set JefePres_Lista=false
        loop
            exitwhen k >= n
            call WaveAddSlotExByPlayer(w , DevJefe_Id(k) , 1 , false , 1 , 2 , 2 , n - k , true , Player(WAVE_DEFAULT_OWNER_MIN) , DevWave_Perfil[k] , 0 , 0 , 1.)
            set k=k + 1
        endloop
    endfunction''')
cambia('''    function DevJefe_Tipo takes integer n returns integer
        return 'zj00' + Raza * 256 + n - 1
    endfunction
''', '''    function DevJefe_Tipo takes integer n returns integer
        return 'zj00' + Raza * 256 + n - 1
    endfunction
    // v24i: jefe del tipo k (0..9): el gigante 'zj' r k; el tipo 0 no tiene, sale su élite.
    function DevJefe_Id takes integer k returns integer
        if k <= 0 then
            return 'ze00' + Raza * 256
        endif
        return 'zj00' + Raza * 256 + k
    endfunction
''')
cambia('''function DevJefe_Muere takes nothing returns nothing
    if DevJefe != null and GetWaveEventUnit() == DevJefe then
        call DevJefe_Limpiar()
    endif
endfunction''', '''function DevJefe_Muere takes nothing returns nothing
    if DevJefe != null and GetWaveEventUnit() == DevJefe then
        call DevJefe_Limpiar()
        // v24i: si queda otro jefe, su presentación (la puerta del siguiente se abre con esta muerte).
        if Jefe_Pend > 1 then
            set Jefe_Pend = Jefe_Pend - 1
            set JefePres_Ronda = JefePres_Ronda + 1
            set JefePres_Lista = false
        else
            set Jefe_Pend = 0
        endif
    endif
endfunction''')
# Presentación, barra e icono del jefe en curso (N = tipo + 1; 1 = la élite del tipo 0).
cambia('    set JefePres_N = IMinBJ(10, IMaxBJ(2, JefePres_Ronda))',
       '    set JefePres_N = IMinBJ(10, IMaxBJ(1, JefePres_Ronda))')
cambia("    set icono=GetUnitTypeId(DevJefe) - 'zj00' + 'yi00'",
       "    // v24i: el del jefe en curso (también la élite del tipo 0, 'yi' r 0).\n"
       "    set icono='yi00' + JefePres_Raza * 256 + JefePres_N - 1")
i = src.index('function JefePres_Medidas takes nothing returns nothing')
f = src.index('endfunction', i)
cuerpo = src[i:f]
assert cuerpo.count('set JefePres_Escala[1]') == 0 and cuerpo.count('set JefePres_Escala[2]') == 5
for r in range(5):
    d = medidas[f'{r}0']
    cab = ('    if JefePres_Raza == 0 then\n' if r == 0 else f'    elseif JefePres_Raza == {r} then\n')
    assert cuerpo.count(cab) == 1, cab
    cuerpo = cuerpo.replace(cab, cab + f'        set JefePres_Escala[1] = {d["escala"]:.4f}\n'
                            f'        set JefePres_OX[1] = {d["ox"]:.1f}\n        set JefePres_OY[1] = {d["oy"]:.1f}\n')
src = src[:i] + cuerpo + src[f:]

# La élite que sale como jefe.
cambia('''    if RazaE_K(id) >= 0 then
        if DevWave_ColaI < DevWave_ColaF then''', '''    if RazaE_K(id) >= 0 then
        // v24i: la élite que sale como jefe (oleada 1) no gasta la cola de élites.
        if IsWaveEventBoss() then
            set Jefe_Elite=u
        elseif DevWave_ColaI < DevWave_ColaF then''')
cambia('''        set n=R2I(( 0.20 * ( 400. + 1200. * Ronda_Numero ) - 320. ) / 10. + 0.5)
''', '''        set n=R2I(( 0.20 * ( 400. + 1200. * Ronda_Numero ) - 320. ) / 10. + 0.5)
        // v24i: como jefe, la mitad de la vida de un jefe de la ronda por cada jugador.
        if IsWaveEventBoss() then
            set n=R2I(( 0.50 * ( 400. + 1200. * Ronda_Numero ) * IMaxBJ(1, DevWave_Jug) - 320. ) / 10. + 0.5)
        endif
''')
cambia('    if IsWaveEventBoss() and RazaJ_K(id) >= 0 then\n        set g = 0',
       '    // v24i: también la élite que sale como jefe.\n'
       '    if IsWaveEventBoss() and (RazaJ_K(id) >= 0 or RazaE_K(id) >= 0) then\n        set g = 0')
cambia('''    elseif RazaE_K(id) >= 0 then
        call Bolsa_Soltar(GetUnitX(u), GetUnitY(u), 1)
    elseif RazaJ_K(id) >= 0 then''', '''    elseif RazaE_K(id) >= 0 and u != Jefe_Elite then
        call Bolsa_Soltar(GetUnitX(u), GetUnitY(u), 1)
    elseif RazaJ_K(id) >= 0 or u == Jefe_Elite then''')
cambia('''    if RazaE_K(id) >= 0 then
        set Frm_Pts[k] = Frm_Pts[k] + 5
    elseif (DevJefe != null and u == DevJefe) or RazaJ_K(id) >= 0 then''', '''    if RazaE_K(id) >= 0 and u != Jefe_Elite then
        set Frm_Pts[k] = Frm_Pts[k] + 5
    elseif (DevJefe != null and u == DevJefe) or RazaJ_K(id) >= 0 or u == Jefe_Elite then''')
cambia('''    if RazaE_K(id) >= 0 then
        set Mvp_Elites[k] = Mvp_Elites[k] + 1
    elseif (DevJefe != null and u == DevJefe) or RazaJ_K(id) >= 0 then''', '''    if RazaE_K(id) >= 0 and u != Jefe_Elite then
        set Mvp_Elites[k] = Mvp_Elites[k] + 1
    elseif (DevJefe != null and u == DevJefe) or RazaJ_K(id) >= 0 or u == Jefe_Elite then''')

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v24i: dos jefes por oleada; élite-jefe con medidas', {k: v['escala'] for k, v in medidas.items()})
