#!/usr/bin/env python3
"""v34o (08/12/2026), sobre v34n (y v34n-8). Poderes estilo Mega Man X, fase 1 y el Tauren (plan
docs/planes/devmission-poderes-x.md). Leon: «empieza con el tauren».
- Bloque scripts/v34o_poderes.j (antes de Don_Init) y sus variables.
- Game_Cuerpo: Pod_Botones(p) tras Silence_HideMove (T para todos; G, Q W E R y F para el Tauren).
- Men_Volver: Pod_Premio(Esc_Elegido) (poder del mapa; mejora de carga si la Misión Secreta salió, Mis_LargaRes 1).
  Men_Jugado ya se marca al elegir el mapa (Men_Elegir), así que va fuera de ese if; Pod_Aprender no repite.
- Pod_Init después de Pj_Init (registros, -poderes, reloj de 0,03 s).
- Luz_CastigoHechizo: Cargar, Sección, Disparo cargado y los botones de elegir quedan libres como el disparo.
Uso: v34o.py ENTRADA_V34N.j SALIDA.j [--prueba8]
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v34n:' in src and 'v34o:' not in src
prueba8 = sys.argv[3:] == ['--prueba8']
assert sys.argv[3:] in ([], ['--prueba8'])
assert ('v34h-8 (prueba)' in src) == prueba8
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')
bloque = (Path(__file__).resolve().parent / 'v34o_poderes.j').read_text('utf-8')
assert '\r' not in bloque and '\t' not in bloque


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


GLOB = '''// v34o: poderes estilo Mega Man X (Pod_*: jugador; Pz_*: piezas).
integer array Pod_Slot
integer array Pod_N
boolean array Pod_Tiene
integer array Pod_Sec
integer array Pod_Sel
integer array Pod_Est
real array Pod_Car
boolean array Pod_Mejora
effect array Pod_Fx
integer array Pod_BotA
integer array Pod_BotF
integer array Pod_BotQ
boolean array Pod_Sucio
string array Pod_Nom
timer Pod_Reloj = null
group Pod_Enum = null
unit Pod_Blanco = null
unit Pod_Tmp = null
boolean Pod_Seg = false
real Pod_SX2 = 0.
real Pod_SY2 = 0.
real Pod_tAtu = 1.
boolean Pod_tRaiz = false
real Pod_HX = 0.
real Pod_HY = 0.
real Pod_PX = 0.
real Pod_PY = 0.
real Pod_PA = 0.
real Pod_PL = 0.
real Pod_PB = 0.
integer Pz_N = 0
integer array Pz_P
integer array Pz_W
integer array Pz_T
integer array Pz_K
integer array Pz_NT
integer array Pz_F
unit array Pz_U
unit array Pz_U2
unit array Pz_Ob
effect array Pz_E
effect array Pz_E2
group array Pz_G
lightning array Pz_L
'''
GLOB += ''.join(f'real array Pz_{n}\n' for n in ('X', 'Y', 'A', 'V', 'D', 'R', 'H', 'Z', 'SX', 'SY', 'TX', 'TY'))
cambia('''sound Mnu_Musica = null
''', '''sound Mnu_Musica = null
''' + GLOB)
cambia('''function Don_Init takes nothing returns nothing
''', bloque + '''function Don_Init takes nothing returns nothing
''')
cambia('''    call Silence_HideMove(Game_Ctrl[p])
    set Luz_Nivel[p] = - 2''', '''    call Silence_HideMove(Game_Ctrl[p])
    // v34o: botones de los poderes (T carga; el Tauren, G, Q W E R y F).
    call Pod_Botones(p)
    set Luz_Nivel[p] = - 2''')
cambia('''    // El mapa que se deja cuenta como jugado (también si se empezó sin menú).
    if Esc_Elegido >= 0 and Esc_Elegido <= 12 and Esc_Elegido != 8 and not Men_Jugado[Esc_Elegido] then''', '''    // v34o: el poder del mapa que se deja (y la mejora de carga si salió la Misión Secreta).
    call Pod_Premio(Esc_Elegido)
    // El mapa que se deja cuenta como jugado (también si se empezó sin menú).
    if Esc_Elegido >= 0 and Esc_Elegido <= 12 and Esc_Elegido != 8 and not Men_Jugado[Esc_Elegido] then''')
cambia('''    call ExecuteFunc("Pj_Init")
''', '''    call ExecuteFunc("Pj_Init")
    call ExecuteFunc("Pod_Init")
''')
cambia('''        if a != 'Arpf' and a != 'Arp1' and a != 'Arp3' and a != 'Ard1' and a != 'AwFa' and a != 'AwGa' and a != 'Aw0A' and (a < 'Aw00' or a > 'Aw06') then''',
       '''        // v34o: también Cargar, Sección, Disparo cargado y elegir poder.
        if a != 'Arpf' and a != 'Arp1' and a != 'Arp3' and a != 'Ard1' and a != 'AwFa' and a != 'AwGa' and a != 'Aw0A' and (a < 'Aw00' or a > 'Aw06') and a != 'Arpc' and a != 'PoT0' and a != 'PoG0' and (a < 'Psa0' or a > 'Psl3') then''')
cambia('''// v34n: tema del menú de Reign of Chaos en selección y menú de escenarios.''', '''// v34o: poderes estilo Mega Man X: carga (T), disparo cargado (A) y poderes del Tauren (G, Q W E R, F).
// v34n: tema del menú de Reign of Chaos en selección y menú de escenarios.''')
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v34o: parche aplicado')
