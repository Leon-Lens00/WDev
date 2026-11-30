#!/usr/bin/env python3
"""v25q (26/11/2026), sobre el j de v25p: selección sólo Tauren/Cairne y tótems reforzados.

Leon (26/11): "en nuestra tabla de seleccion de momento estaran ocultos la seleccion de heroes DON, solo se podra
elegir y mostrar Cairne y Tauren, en una seleccion multiplayer se podra repetir el pick sin problema ... el rayo de
cairne debe tener mas danio ... escala poco tambien, la del tauren el totem que lanza cada intervalos ejecutara un
pisoton que causa danio y aturde, con las mejoras tier ese danio sube como tambien el intervalo, te dejo a
recomendacion los numeros".
- Selección: celdas 2-8 (D.O.N) sin icono: se ven como vacías y no se pueden fijar. Tauren y Cairne se repiten (ya
  era así). Entrada directa sin elegir: Tauren o Cairne por color (par Tauren, impar Cairne).
- Tótem del trueno (Cairne): rayo 450 × factor (antes 150): T1 ~115, T2 ~160, T4 ~275, T6 ~460, T7 ~575 por rayo
  (sin cartas), y más rayos por descarga según el tier: 3 (T1-T2), 4 (T3-T4), 5 (T5-T6), 6 (T7).
- Tótem arrojado (Tauren): mientras está clavado (4 s), pisotón cada intervalo: 120 × factor de daño a 300 (con
  Amplitud) y aturde 0,5 s. Intervalo por tier: 1,5 / 1,35 / 1,2 / 1,05 / 0,9 / 0,75 / 0,6 s. Daño por pisotón (sin
  cartas): T1 ~133, T2 ~187, T3 ~240, T4 ~320, T5 ~427, T6 ~533, T7 ~667.
Uso: v25q.py ENTRADA.j SALIDA.j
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


# --- Selección: sólo Tauren y Cairne ---
for k, t in [(2, 'DT4G'), (3, 'DT4F'), (4, 'DT4T'), (5, 'DT4N'), (6, 'DT4K'), (7, 'DT4V'), (8, 'DT4W')]:
    cambia(f"    set Hero_Icon[{k}] = '{t}'\n", f"    // v25q: oculto (sólo Tauren y Cairne). set Hero_Icon[{k}] = '{t}'\n")
cambia('''        if k >= 2 and Pj_CeldaAjena(p, k) then
            set k = 0
        endif''', '''        // v25q: sólo Tauren (par) o Cairne (impar).
        if k >= 2 then
            set k = ModuloInteger(p, 2)
        endif''')

# --- Cairne: Tótem del trueno ---
cambia('''// Rayos del Tótem del trueno: hasta n enemigos a 600, 150 cada uno.''',
       '''// Rayos del Tótem del trueno: hasta n enemigos a 600, 450 cada uno (v25q; antes 150).''')
cambia('''            set d = Her_Dano(p, 150. * Cop_Fac)''', '''            set d = Her_Dano(p, 450. * Cop_Fac)''')
cambia('''            call Cop_Rayos(i, 3)''', '''            // v25q: 3 rayos en T1-T2, 4 en T3-T4, 5 en T5-T6 y 6 en T7.
            call Cop_Rayos(i, 3 + (IMinBJ(7, IMaxBJ(1, Tec_Niv[Cop_P[i] * 200 + 73])) - 1) / 2)''')

# --- Tauren: Tótem arrojado con pisotón ---
cambia('''    elseif Cop_Fase[i] == 1 then
        if ModuloInteger(Cop_K[i], 17) == 0 then
            call Cop_Opc()
            set Cop_oFre = 1.2
            call Cop_Area(Cop_P[i], null, 0., Cop_X[i], Cop_Y[i], 300., 0.)
        endif
        if Cop_K[i] >= 133 then''', '''    elseif Cop_Fase[i] == 1 then
        if ModuloInteger(Cop_K[i], 17) == 0 then
            call Cop_Opc()
            set Cop_oFre = 1.2
            call Cop_Area(Cop_P[i], null, 0., Cop_X[i], Cop_Y[i], 300., 0.)
        endif
        // v25q: pisotón cada 1,5 s en T1 y 0,15 s menos por tier (0,6 s en T7): 120 × factor a 300, aturde 0,5 s.
        if Cop_K[i] > 0 and ModuloInteger(Cop_K[i], 55 - 5 * IMinBJ(7, IMaxBJ(1, Tec_Niv[Cop_P[i] * 200 + 67]))) == 0 then
            call DestroyEffect(AddSpecialEffect("Abilities\\\\Spells\\\\Orc\\\\WarStomp\\\\WarStompCaster.mdl", Cop_X[i], Cop_Y[i]))
            call Cop_Opc()
            set Cop_oAtu = 0.5
            call Cop_Sumar(i, Cop_Area(Cop_P[i], null, 0., Cop_X[i], Cop_Y[i], 300., 120.))
        endif
        if Cop_K[i] >= 133 then''')

# --- Descripciones ---
cambia('''    set Hab_L[537] = "daña y aturde 1 s alrededor. Se queda 4"
    set Hab_L[538] = "s ralentizando un 50 % y luego vuelve al"
    set Hab_L[539] = "Tauren dañando a su paso. La hace una"
    set Hab_L[540] = "copia; el héroe sigue libre."''', '''    set Hab_L[537] = "daña y aturde 1 s alrededor. Se queda 4"
    set Hab_L[538] = "s ralentizando un 50 % y da pisotones"
    set Hab_L[539] = "que dañan y aturden 0,5 s (cada 1,5 s,"
    set Hab_L[540] = "más seguidos con el tier); luego vuelve"
    set Hab_L[541] = "al Tauren dañando a su paso."''')
cambia('''    set Hab_L[586] = "enemigos a 600 y cada 0,5 s lanza rayos"
    set Hab_L[587] = "a 3 de ellos. La hace una copia; el"
    set Hab_L[588] = "héroe sigue libre."''', '''    set Hab_L[586] = "enemigos a 600 y cada 0,5 s lanza rayos"
    set Hab_L[587] = "a 3 de ellos (hasta 6 con el tier)."
    set Hab_L[588] = "La hace una copia; el héroe sigue libre."''')

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v25q: selección Tauren/Cairne, rayo de Cairne y pisotón del Tauren')
