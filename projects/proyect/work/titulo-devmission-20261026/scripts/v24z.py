#!/usr/bin/env python3
"""v24z (26/11/2026), sobre el j de v24y: tandas de número fijo con tipos sorteados, llamadas fijas y élites fijas.

Leon (26/11): número fijo por tanda con 1 jugador y un porcentaje por jugador más; los tipos salen por probabilidad
en lugar de cuotas fijas; las élites, fijas. Valores elegidos con Leon:
- Tanda m (oleada antigua m, 1..10) con 1 jugador: 3,375 × (4 + 2 m) = 20, 27, 34, 41, 47 | 54, 61, 68, 74, 81
  (propuesta 6..24, +50 % y otro +50 %). Cada jugador más +25 %: × (1 + 0,25 (J − 1)). Horda sigue sumando.
- Tipos sorteados al entrar (DevWave_Sorteo, azar común): el del jefe de la tanda (m − 1) un 35 %, el resto a partes
  iguales entre los viejos. Se reparten en los mismos grupos 700 + k, así que mitad, bolsa y tope no cambian.
- Llamadas del jefe: 20,25 × (1 + 0,25 (J − 1)) por llamada, sorteadas igual entre los tipos de la tanda; ya no crecen.
- Élites: 2 por aviso (y 2 en la primera llamada), sin depender de los jugadores; su dueño (bolsa) va por turnos.
- Tope en el mapa: 25 (oleada de ronda 5) y 40 (ronda 10) con 1 jugador, +25 % por jugador, máximo 60.
- La vida de los comunes sigue ×1,5 (v24y).
Uso: v24z.py ENTRADA.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


def tramo_cambia(ini, fin, nuevo):
    """Sustituye desde ini (incluido) hasta fin (excluido)."""
    global src
    ini, fin = U(ini), U(fin)
    assert src.count(ini) == 1, ini[:80]
    i = src.index(ini)
    j = src.index(fin, i)
    src = src[:i] + U(nuevo) + src[j:]


# --- Globales ---
cambia('unit Luz_JefeU = null\n', '''unit Luz_JefeU = null
// v24z: cuántas de cada tipo dio el último sorteo y turno de dueño de las élites.
integer array DevWave_Sort
integer DevWave_EliteRR = 0
''')

# --- Tanda fija con tipos sorteados ---
tramo_cambia('    function DevWave_Entrada takes integer w,integer m returns integer', '    function DevWave_Slots takes', '''    // v24z: reparte t unidades entre los tipos 0..m-1 por sorteo (azar común): el tipo m - 1 (el del jefe de la
    // tanda) un 35 %, el resto a partes iguales entre los viejos. Deja las cuentas en DevWave_Sort.
    function DevWave_Sorteo takes integer m,integer t returns nothing
        local integer k= 0
        local integer i= 0
        loop
            exitwhen k >= m
            set DevWave_Sort[k]=0
            set k=k + 1
        endloop
        loop
            exitwhen i >= t or m <= 0
            if m == 1 then
                set k=0
            elseif GetRandomInt(1, 100) <= 35 then
                set k=m - 1
            else
                set k=GetRandomInt(0, m - 2)
            endif
            set DevWave_Sort[k]=DevWave_Sort[k] + 1
            set i=i + 1
        endloop
    endfunction

    // v24z: tanda m con número fijo (Leon): 3,375 × (4 + 2 m) con 1 jugador, +25 % por jugador más, Horda aparte;
    // tipos sorteados en los grupos 700 + k. Devuelve cuántas.
    function DevWave_Entrada takes integer w,integer m returns integer
        local integer k= 0
        local integer t
        set t=IMaxBJ(1, R2I(3.375 * ( 4 + 2 * m ) * ( 1. + 0.25 * ( DevWave_Jug - 1 ) ) * ( 1. + RMinBJ(1., 0.2 * Cua_Activa[11]) ) + 0.5))
        call DevWave_Sorteo(m , t)
        loop
            exitwhen k >= m
            if DevWave_Sort[k] > 0 then
                call WaveUpsertSlotExByPlayer(w , 700 + k , DevWave_Tipo[k] , DevWave_Sort[k] , false , 9999 , 1 , 99 , - 1 , false , Player(WAVE_DEFAULT_OWNER_MIN) , DevWave_Perfil[k] , 0 , 0 , 1.)
            endif
            set k=k + 1
        endloop
        return t
    endfunction

''')

# --- Tope ---
cambia('''        set DevWave_Limite=IMinBJ(( 5 * n * DevWave_Jug + 1 ) / 2, 60)''',
'''        // v24z: 25 (ronda 5) y 40 (ronda 10) con 1 jugador, +25 % por jugador, máximo 60.
        set DevWave_Limite=IMinBJ(R2I(( 25. + 3. * ( n - 5 ) ) * ( 1. + 0.25 * ( DevWave_Jug - 1 ) ) + 0.5), 60)''')

# --- Élites: 2 fijas por aviso ---
cambia('''    function DevWave_Elite takes integer k returns nothing
        local integer p= 0
        local integer c= 0
        loop
            exitwhen p > 11
            if DevWave_Vale(p) then
                set DevWave_ColaP[DevWave_ColaF]=p
                set DevWave_ColaB[DevWave_ColaF]=Bolsa_Prev
                set DevWave_ColaF=DevWave_ColaF + 1
                set c=c + 1
            endif
            set p=p + 1
        endloop''', '''    function DevWave_Elite takes integer k returns nothing
        local integer p= 0
        local integer c= 0
        local integer n= 0
        local integer array l
        // v24z: 2 fijas (antes una por jugador); el dueño de cada una (su bolsa) por turnos entre los jugadores.
        loop
            exitwhen p > 11
            if DevWave_Vale(p) then
                set l[n]=p
                set n=n + 1
            endif
            set p=p + 1
        endloop
        loop
            exitwhen c >= 2 or n == 0
            set p=l[ModuloInteger(DevWave_EliteRR, n)]
            set DevWave_EliteRR=DevWave_EliteRR + 1
            set DevWave_ColaP[DevWave_ColaF]=p
            set DevWave_ColaB[DevWave_ColaF]=Bolsa_Prev
            set DevWave_ColaF=DevWave_ColaF + 1
            set c=c + 1
        endloop''')

# --- Llamadas del jefe: fijas y sorteadas ---
cambia('''    set k=0
    loop
        exitwhen k >= DevWave_NTipos
        set d=Player(WAVE_DEFAULT_OWNER_MIN)
        // v24y: la mitad (al menos 1).
        set e=IMaxBJ(1, ( o + 1 ) / 2)
        if k == DevWave_NTipos - 1 then
            set e=e * 2
        endif
        call WaveUpsertSlotExByPlayer''', '''    // v24z: número fijo por llamada, 20,25 × (1 + 0,25 (J − 1)), tipos sorteados como en las tandas (Leon).
    call DevWave_Sorteo(DevWave_NTipos , R2I(20.25 * ( 1. + 0.25 * ( DevWave_Jug - 1 ) ) + 0.5))
    set k=0
    loop
        exitwhen k >= DevWave_NTipos
        set d=Player(WAVE_DEFAULT_OWNER_MIN)
        set e=DevWave_Sort[k]
        if e > 0 then
            call WaveUpsertSlotExByPlayer''')
cambia('''        call WaveUpsertSlotExByPlayer(Ronda_Wave , 800 + k , DevWave_Tipo[k] , e , false , 9999 , 1 , 1 , - 1 , false , d , DevWave_Perfil[k] , 0 , 0 , 1.)
        set k=k + 1''', '''        call WaveUpsertSlotExByPlayer(Ronda_Wave , 800 + k , DevWave_Tipo[k] , e , false , 9999 , 1 , 1 , - 1 , false , d , DevWave_Perfil[k] , 0 , 0 , 1.)
        endif
        set k=k + 1''')

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v24z: tandas fijas sorteadas, llamadas fijas, élites 2, tope 25/40')
