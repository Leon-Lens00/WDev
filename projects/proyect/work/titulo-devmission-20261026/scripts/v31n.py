#!/usr/bin/env python3
"""v31n (05/12/2026), sobre v31m (o v31m-lan): la escala de las piezas sólo se aplica cuando cambia.
Leon: "el mover no consume [...] la interfaz que este en 0,01 pero los request no tienen por hacerse en ese intervalo,
así que se hacía 0,01 solo posición y resto a intervalos más cómodos".
diag11 midió ~3.150 SetUnitScale/s con un jugador (2.900 de EvoH_Esc, cada 0,01 s aunque el tamaño no cambie; x jugadores
en cada cliente). Ahora:
- Esc_Si(u, x, y, z): recuerda la última escala de la pieza (con la propia unidad guardada en Esc_HT, así su id no se
  recicla) y no llama a SetUnitScale si no cambió. La usan EvoH_Esc, la barra/icono del héroe y las esferas de los
  indicadores de misión.
- Todas las demás llamadas del mapa pasan por Esc_Pon, que aplica siempre y, si la pieza está en el registro, lo
  actualiza: si otra parte la oculta con escala 0, el panel la vuelve a poner bien.
Uso: v31n.py ENTRADA.j SALIDA.j
"""
import re, sys
src = open(sys.argv[1], encoding='latin-1').read()
n0 = len(re.findall(r'(?<![\w.])SetUnitScale\(', src))
src = re.sub(r'(?<![\w.])SetUnitScale\(', 'Esc_Pon(', src)
def cambia(v, n, c=1):
    global src
    assert src.count(v) == c, (src.count(v), v[:100])
    src = src.replace(v, n)
cambia('    local real s = 0.5 * RMinBJ(w, h) * f\n    call Esc_Pon(u, s, s, s)\n', '    local real s = 0.5 * RMinBJ(w, h) * f\n    call Esc_Si(u, s, s, s)\n')
cambia('call Esc_Pon(HealthBars__HeroBars[p], 0.65, 0.65, 0.65)', 'call Esc_Si(HealthBars__HeroBars[p], 0.65, 0.65, 0.65)')
cambia('call Esc_Pon(HealthBars__Icons[p], 0.65, 0.65, 0.65)', 'call Esc_Si(HealthBars__Icons[p], 0.65, 0.65, 0.65)')
cambia('call Esc_Pon(Caz_Esf[p], sc * f, sc * f, sc * f)', 'call Esc_Si(Caz_Esf[p], sc * f, sc * f, sc * f)')
cambia('call Esc_Pon(Obj_Esf[p * 6 + k], sc, sc, sc)', 'call Esc_Si(Obj_Esf[p * 6 + k], sc, sc, sc)')
cambia('call Esc_Pon(Mue_Esf[p * 6 + k], sc * 0.9, sc * 0.9, sc * 0.9)', 'call Esc_Si(Mue_Esf[p * 6 + k], sc * 0.9, sc * 0.9, sc * 0.9)')
cambia('call Esc_Pon(Caz_Esf[p], sc, sc, sc)', 'call Esc_Si(Caz_Esf[p], sc, sc, sc)')
src = src.replace('globals\n', 'globals\n    // v31n: última escala aplicada a cada pieza de interfaz.\n    hashtable Esc_HT = InitHashtable()\n', 1)
fun = '''
// v31n: la escala sólo se aplica cuando cambia (Esc_Si); el resto de llamadas mantienen el registro al día (Esc_Pon).
function Esc_Pon takes unit u, real x, real y, real z returns nothing
    local integer h = GetHandleId(u)
    if HaveSavedHandle(Esc_HT, h, 0) then
        call SaveReal(Esc_HT, h, 1, x)
        call SaveReal(Esc_HT, h, 2, y)
        call SaveReal(Esc_HT, h, 3, z)
    endif
    call SetUnitScale(u, x, y, z)
endfunction
function Esc_Si takes unit u, real x, real y, real z returns nothing
    local integer h
    if u == null then
        return
    endif
    set h = GetHandleId(u)
    if LoadUnitHandle(Esc_HT, h, 0) == u and LoadReal(Esc_HT, h, 1) == x and LoadReal(Esc_HT, h, 2) == y and LoadReal(Esc_HT, h, 3) == z then
        return
    endif
    call SaveUnitHandle(Esc_HT, h, 0, u)
    call SaveReal(Esc_HT, h, 1, x)
    call SaveReal(Esc_HT, h, 2, y)
    call SaveReal(Esc_HT, h, 3, z)
    call SetUnitScale(u, x, y, z)
endfunction
'''
i = src.index('\nendglobals\n'); k = src.index('\nfunction ', i)
src = src[:k] + '\n' + fun + src[k:]
open(sys.argv[2], 'w', encoding='latin-1', newline='').write(src)
print('v31n: %d SetUnitScale pasan por Esc_Pon/Esc_Si' % n0)
