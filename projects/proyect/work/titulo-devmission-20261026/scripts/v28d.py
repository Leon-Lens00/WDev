#!/usr/bin/env python3
"""v28d (30/11/2026), sobre v28c. E del Fénix rehecha a petición de Leon.

Leon: "aún cambio a la E, ahora los dos fénix se van a dirigir hacia el target y la orbitaran con el rayo, a su vez
hasta daño al alrededor o con quienes choque como la Q, al terminar el rayo ira hacia la unidad y soltaran explosión de
W, agrégale más area a la punta de la E también".
- Fase 0: las dos copias vuelan (55 por paso, máx. 45 pasos) a lados opuestos de una órbita de 300 alrededor del blanco.
- Fase 1 (5 s): giran a 3 rad/s con el rayo al blanco; quema en la punta 220 en 400 (antes 250) y 60 por rayo cada
  0,24 s; cada copia golpea lo que toca como la Q (1000 en 200, frena; cada enemigo una vez por segundo) y deja fuego.
- Fin (o si no queda blanco): cada copia lanza un espíritu de W al blanco (bomba 2900 y rayo del cielo).
Uso: v28d.py ENTRADA_V28C.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def funcion(nombre):
    m = re.search(r'^( *)function ' + re.escape(nombre) + r' takes[^\n]*\n', src, re.M)
    assert m, nombre
    fin = src.index('\n' + m.group(1) + 'endfunction\n', m.end()) + len(m.group(1)) + len('endfunction\n') + 1
    return src[m.start():fin]


def cambia_en(nombre, viejo, nuevo, veces=1):
    global src
    f = funcion(nombre)
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(f) == 1 and f.count(viejo) == veces, (nombre, f.count(viejo), viejo[:120])
    src = src.replace(f, f.replace(viejo, nuevo))


assert 'Fnx_BotT' in src and 'Fnx_Acerca' not in src

NUEVA = r'''// v28d: mueve u hacia (tx, ty) como mucho v; true al llegar.
function Fnx_Acerca takes unit u, real tx, real ty, real v returns boolean
    local real dx = tx - GetUnitX(u)
    local real dy = ty - GetUnitY(u)
    local real d = SquareRoot(dx * dx + dy * dy)
    if d <= v then
        call SetUnitX(u, tx)
        call SetUnitY(u, ty)
        return true
    endif
    call SetUnitFacing(u, Atan2(dy, dx) * bj_RADTODEG)
    call SetUnitX(u, GetUnitX(u) + dx / d * v)
    call SetUnitY(u, GetUnitY(u) + dy / d * v)
    return false
endfunction
// v28d: quema de la E con radio de punta propio (r) y rayo desde (ox, oy).
function Fnx_QuemaR takes integer p, real ox, real oy, real bx, real by, real r, real dc, real dl returns nothing
    call Cop_Opc()
    if dc > 0. then
        call Cop_Area(p, Fnx_GT, 0., bx, by, r, dc)
    endif
    set Cop_oSeg = true
    set Cop_oX2 = bx
    set Cop_oY2 = by
    call Cop_Area(p, Fnx_GT, 0., ox, oy, 90., dl)
    call Cop_Opc()
endfunction
// v28d: golpe de contacto de una copia de la E, como la Q (cada enemigo una vez por segundo).
function Fnx_Choque takes integer i, unit u returns nothing
    call Cop_Opc()
    set Cop_oFre = 4.
    call Cop_Area(Fnx_P[i], Fnx_G[i], 0., GetUnitX(u), GetUnitY(u), 200., 1000.)
    call Cop_Opc()
endfunction
// Paso de la E (tipo 3), v28d: las copias van al blanco (fase 0), lo orbitan 5 s con el rayo (fase 1) y al final
// lanzan cada una un espíritu de W al blanco.
function Fnx_PasoRayos takes integer i returns boolean
    local integer p = Fnx_P[i]
    local unit h = Game_Hero[p]
    local unit b = Fnx_B[i]
    local real bx
    local real by
    local real bz
    local real a
    local real x1
    local real y1
    local real x2
    local real y2
    local boolean l1
    local boolean l2
    local integer k = Fnx_K[i] + 1
    set Fnx_K[i] = k
    set Cop_Fac = Fnx_Fac[i]
    set Cop_AFac = Fnx_AFac[i]
    if h == null or not UnitAlive(h) then
        set h = null
        set b = null
        return true
    endif
    if not Fnx_Valido(p, b) then
        // El blanco murió: el enemigo más cercano a donde estaba (600) o al Fénix (1200).
        if b != null and GetUnitTypeId(b) != 0 then
            set Fnx_TX[i] = GetUnitX(b)
            set Fnx_TY[i] = GetUnitY(b)
        endif
        call GroupClear(Fnx_GX)
        set b = Fnx_Cerca(p, Fnx_TX[i], Fnx_TY[i], 600.)
        if b == null then
            set b = Fnx_Cerca(p, GetUnitX(h), GetUnitY(h), 1200.)
        endif
        set Fnx_B[i] = b
    endif
    if b != null then
        set Fnx_TX[i] = GetUnitX(b)
        set Fnx_TY[i] = GetUnitY(b)
    endif
    set bx = Fnx_TX[i]
    set by = Fnx_TY[i]
    if b == null or (Fnx_Fase[i] == 1 and k >= Fnx_NT[i]) then
        // Fin: cada copia lanza un espíritu de W al blanco (o adonde estaba).
        call Fnx_Bola(p, 0, GetUnitX(Fnx_U[i]), GetUnitY(Fnx_U[i]), bx, by)
        call Fnx_Bola(p, 0, GetUnitX(Fnx_U2[i]), GetUnitY(Fnx_U2[i]), bx, by)
        call DestroyEffect(AddSpecialEffect("war3mapImported\\FireNova2.mdx", GetUnitX(Fnx_U[i]), GetUnitY(Fnx_U[i])))
        call DestroyEffect(AddSpecialEffect("war3mapImported\\FireNova2.mdx", GetUnitX(Fnx_U2[i]), GetUnitY(Fnx_U2[i])))
        call Son_3D("Abilities\\Weapons\\PhoenixMissile\\PhoenixAttack.wav", bx, by, 120, "SpellsEAX", Player(p))
        set h = null
        set b = null
        return true
    endif
    if Fnx_Fase[i] == 0 then
        set a = Fnx_A[i]
        set l1 = Fnx_Acerca(Fnx_U[i], bx + 300. * Cos(a), by + 300. * Sin(a), 55.)
        set l2 = Fnx_Acerca(Fnx_U2[i], bx - 300. * Cos(a), by - 300. * Sin(a), 55.)
        if (l1 and l2) or k >= 45 then
            set Fnx_Fase[i] = 1
            set Fnx_K[i] = 0
            set k = 0
        endif
    else
        set a = Fnx_A[i] + 0.09 * I2R(k)
        call SetUnitX(Fnx_U[i], bx + 300. * Cos(a))
        call SetUnitY(Fnx_U[i], by + 300. * Sin(a))
        call SetUnitX(Fnx_U2[i], bx - 300. * Cos(a))
        call SetUnitY(Fnx_U2[i], by - 300. * Sin(a))
        call SetUnitFacing(Fnx_U[i], (a + bj_PI / 2.) * bj_RADTODEG)
        call SetUnitFacing(Fnx_U2[i], (a - bj_PI / 2.) * bj_RADTODEG)
        if k == 110 then
            call Son_3D("Sound\\Buildings\\Fire\\OrcHumanLargeBuildingFire1.wav", bx, by, 110, "SpellsEAX", Player(p))
        endif
    endif
    set x1 = GetUnitX(Fnx_U[i])
    set y1 = GetUnitY(Fnx_U[i])
    set x2 = GetUnitX(Fnx_U2[i])
    set y2 = GetUnitY(Fnx_U2[i])
    set bz = Fnx_ZU(b)
    call MoveLightningEx(Fnx_L[i], true, x1, y1, Cop_Z(x1, y1) + 260., bx, by, bz)
    call MoveLightningEx(Fnx_L2[i], true, x2, y2, Cop_Z(x2, y2) + 260., bx, by, bz)
    if ModuloInteger(Fnx_K[i] + 1000, 40) == 1 then
        call SetUnitAnimation(Fnx_U[i], "spell")
        call SetUnitAnimation(Fnx_U2[i], "spell")
    endif
    // Choque como la Q (cada 2 pasos) y fuego en el camino (cada 5); un enemigo vuelve a recibirlo cada 33 pasos.
    if ModuloInteger(Fnx_K[i], 33) == 0 then
        call GroupClear(Fnx_G[i])
    endif
    if ModuloInteger(Fnx_K[i], 2) == 0 then
        call Fnx_Choque(i, Fnx_U[i])
        call Fnx_Choque(i, Fnx_U2[i])
    endif
    if ModuloInteger(Fnx_K[i], 5) == 0 then
        call Fnx_Fuego(p, x1, y1)
        call Fnx_Fuego(p, x2, y2)
    endif
    // Rayo: punta 220 en 400 y 60 a lo largo, cada 8 pasos.
    if ModuloInteger(Fnx_K[i], 8) == 0 then
        call Fnx_QuemaR(p, x1, y1, bx, by, 400., 220., 60.)
        call Fnx_QuemaR(p, x2, y2, bx, by, 400., 0., 60.)
        call GroupClear(Fnx_GT)
    endif
    if ModuloInteger(Fnx_K[i], 7) == 0 then
        call DestroyEffect(AddSpecialEffect("war3mapImported\\FireRayTarget.mdx", bx, by))
    endif
    set h = null
    set b = null
    return false
endfunction
'''
f = funcion('Fnx_PasoRayos')
assert src.count(f) == 1
src = src.replace(f, U(NUEVA))

cambia_en('Fnx_EIni', '''        set Fnx_NT[i] = 167
''', '''        set Fnx_NT[i] = 167
        // v28d: grupo del choque y ángulo de la órbita (las copias empiezan del lado del Fénix).
        set Fnx_G[i] = CreateGroup()
        set Fnx_A[i] = Atan2(Cop_HY - Fnx_TY[i], Cop_HX - Fnx_TX[i]) + bj_PI / 2.
''')
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v28d: j listo')
