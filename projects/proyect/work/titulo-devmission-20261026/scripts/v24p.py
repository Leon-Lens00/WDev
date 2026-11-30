#!/usr/bin/env python3
"""v24p (25/11/2026), sobre v24o: indicadores de bolsa (Leon, tras el vídeo recording_2026-11-25_16.50.33).

- Varios indicadores: uno por bolsa fuera de pantalla, hasta 6 por jugador (las más antiguas primero, que son las que
  antes desaparecen). Piezas Bolsa_Icono / Bolsa_Esfera [p * 6 + k], creadas con las de la tienda.
- Margen izquierdo de los indicadores de jefe, tienda y bolsa de 58 a 100 px: en el vídeo la moneda en x=58 salía
  medio cortada contra el borde izquierdo (arriba coincidía con lo calculado). El tutorial no cambia.
Uso: v24p.py ENTRADA.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')
MAX = 6


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


def funcion(nombre):
    i = src.index(U('function %s takes' % nombre))
    return i, src.index('\nendfunction\n', i) + len('\nendfunction\n')


# ---------------------------------------------------------------- márgenes (jefe, tienda, bolsa; no el tutorial)
for f in ('DevJefe_Poner', 'DevTienda_Poner', 'Bolsa_Poner'):
    a, b = funcion(f)
    cuerpo = src[a:b]
    assert cuerpo.count('( 58. - 961. ) / dx') == 1, f
    src = src[:a] + cuerpo.replace('( 58. - 961. ) / dx', '( 100. - 961. ) / dx') + src[b:]
assert src.count('( 58. - 961. ) / dx') == 1  # Tut_Marca

# ---------------------------------------------------------------- piezas
viejo = '''        // v24l: localizador de bolsas (icono de cofre y esfera dorada; objetos_v24l.py, efectos_v24l.py).
        set Bolsa_Icono[p]=HealthBars__Dummy('hbjb' , p)
        call ShowUnit(Bolsa_Icono[p], false)
        set Bolsa_Esfera[p]=HealthBars__Dummy('ubjb' , p)
        call UnitAddAbility(Bolsa_Esfera[p], s__Interface_LOCUST_ID)
        call UnitRemoveAbility(Bolsa_Esfera[p], s__Interface_LOCUST_ID)
'''
assert src.count(U(viejo)) == 1
i = src.index(U(viejo))
fin = src.index('        call ShowUnit(Bolsa_Esfera[p], false)\n', i) + len('        call ShowUnit(Bolsa_Esfera[p], false)\n')
bloque = src[i:fin]
nuevo = bloque.replace('[p]', '[p * %d + k]' % MAX).replace('\n        ', '\n            ')
nuevo = nuevo.replace(U('        // v24l: localizador de bolsas'), U('''        // v24p: hasta %d localizadores de bolsas por jugador.
        loop
            exitwhen k > %d
            // v24l: localizador de bolsas''' % (MAX, MAX - 1)), 1)
nuevo += '''            set k = k + 1
        endloop
        set k = 0
'''
src = src[:i] + nuevo + src[fin:]

# ---------------------------------------------------------------- Bolsa_Poner: un indicador por bolsa fuera de pantalla
a, b = funcion('Bolsa_Poner')
src = src[:a] + U('''function Bolsa_Poner takes integer p, integer cam returns nothing
    local integer e
    local integer i = 0
    local integer n = 0
    local real bx
    local real by
    local real dx
    local real dy
    local real dz
    local real r
    local real px
    local real py
    local real t
    local unit h = Game_Hero[p]
    local unit u = Bolsa_Icono[p * %(M)d]
    if u == null then
        set h = null
        return
    endif
    // v24p: una pieza por bolsa fuera de pantalla (hasta %(M)d, por orden de caída); las demás, ocultas.
    if Bolsa_N > 0 and Ronda_Activa and HealthBars__Visible and GetUnitTypeId(h) != 0 and not Shop_Open[p] then
        loop
            exitwhen i >= Bolsa_N or n >= %(M)d
            if Bolsa_U[i] != null then
                set bx = GetUnitX(Bolsa_U[i])
                set by = GetUnitY(Bolsa_U[i])
                set e=s__Camera_eye[cam]
                set dx=bx - s__VECTOR3_x[e]
                set dy=by - s__VECTOR3_y[e]
                set dz=UserInterface_GetTerrainZ(bx , by) + 60. - s__VECTOR3_z[e]
                set e=s__Camera_axisZ[cam]
                set r=RMaxBJ(1., dx * s__VECTOR3_x[e] + dy * s__VECTOR3_y[e] + dz * s__VECTOR3_z[e])
                set e=s__Camera_axisX[cam]
                set px=961. + ( dx * s__VECTOR3_x[e] + dy * s__VECTOR3_y[e] + dz * s__VECTOR3_z[e] ) / ( SCREEN_WIDTH * r ) * 718.18930543
                set e=s__Camera_axisY[cam]
                set py=432.323669 - ( dx * s__VECTOR3_x[e] + dy * s__VECTOR3_y[e] + dz * s__VECTOR3_z[e] ) / ( SCREEN_HEIGHT * r ) * 387.73819261
                if not ( px >= 0. and px <= 1920. and py >= 0. and py <= 864. ) then
                    set dx=px - 961.
                    set dy=py - 432.323669
                    set t=1000000.
                    if dx > 0.01 then
                        set t=RMinBJ(t, ( 1863. - 961. ) / dx)
                    elseif dx < - 0.01 then
                        set t=RMinBJ(t, ( 100. - 961. ) / dx)
                    endif
                    if dy > 0.01 then
                        set t=RMinBJ(t, ( 803. - 432.323669 ) / dy)
                    elseif dy < - 0.01 then
                        set t=RMinBJ(t, ( 63. - 432.323669 ) / dy)
                    endif
                    set u = Bolsa_Icono[p * %(M)d + n]
                    call HealthBars__Place(u , cam , 961. + dx * t , 432.323669 + dy * t , 398.)
                    call HealthBars__Place(Bolsa_Esfera[p * %(M)d + n] , cam , 961. + dx * t , 432.323669 + dy * t , 398.)
                    if IsUnitHidden(u) then
                        call ShowUnit(u, true)
                        call ShowUnit(Bolsa_Esfera[p * %(M)d + n], true)
                        call SetUnitAnimation(Bolsa_Esfera[p * %(M)d + n], "birth")
                        call QueueUnitAnimation(Bolsa_Esfera[p * %(M)d + n], "stand")
                    endif
                    set n = n + 1
                endif
            endif
            set i = i + 1
        endloop
    endif
    loop
        exitwhen n >= %(M)d
        set u = Bolsa_Icono[p * %(M)d + n]
        if not IsUnitHidden(u) then
            call ShowUnit(u, false)
            call ShowUnit(Bolsa_Esfera[p * %(M)d + n], false)
        endif
        set n = n + 1
    endloop
    set u=null
    set h=null
endfunction
''' % {'M': MAX}) + src[b:]
if 'function Reg_Bolsa takes' in src:
    # Variante -prueba (prueba_v24n.py): Reg_Bolsa ya no se llama desde Bolsa_Poner; que compile con el primero.
    a, b = funcion('Reg_Bolsa')
    src = src[:a] + src[a:b].replace('Bolsa_Icono[p]', 'Bolsa_Icono[p * %d]' % MAX).replace('Bolsa_Esfera[p]', 'Bolsa_Esfera[p * %d]' % MAX) + src[b:]
assert src.count('Bolsa_Icono[p]') == 0 and src.count('Bolsa_Esfera[p]') == 0

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v24p: hasta %d indicadores de bolsa, margen izquierdo 100' % MAX)
