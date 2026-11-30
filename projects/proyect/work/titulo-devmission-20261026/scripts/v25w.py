#!/usr/bin/env python3
"""v25w (26/11/2026), sobre v25v: las mejoras de técnica (cartas 153/154) sólo a técnicas que las aprovechan.

Leon: "esta mejorando o tomando la habilidad lanza ancestral, cuando esa habilidad ya no lo usa cairne ... al tauren
tambien verifica". Rush_TecCartas sorteaba entre todo el rango del personaje (Tauren 63-69, Cairne 70-77) con
Tec_Niv > 0, y Tec_Empezar pone todas a nivel 1. Kit real (Don_Botones y procs del j de v25v):
- Tauren: botones ATb1 Embestida espiritual (65), ATb2 Tótem arrojado (67), ATb3 Lanzar roca (68, también en la
  proc de las balas), ATb4 Bombardeo (63). Sin botón: Rugido desafiante (64, ATb6) y Garra espiritual (66, ATb5).
  Disparo encantado (69) sigue activo pero usa el daño de la bala y radio fijo (Enc_Onda): la mejora no le afecta.
- Cairne: botones ACb1 Grieta (72), ACb5 Tótem del trueno (73), ACb3 Espíritu ancestral (74), ACb4 Estampida (70);
  pasivas con Tec_FacAb: Marca ancestral (71, ACb6) y Espíritus guardianes (76, ACbQ). Sin botón: Lanza ancestral
  (75, ACb2). Réplica (77) sólo aturde a 250 fijo (Cop_Replica): la mejora no le afecta.
Se quitan del sorteo 64, 66, 69, 75 y 77. El resto de personajes queda igual.
Uso: v25w.py ENTRADA.j SALIDA.j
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


cambia('''            // 58 es la otra cara de 59 (Naruto): una sola carta.
            if Tec_Niv[p * 200 + x] > 0 and x != 58 then
''', '''            // 58 es la otra cara de 59 (Naruto): una sola carta.
            // v25w: sin las técnicas que ya no están en el kit (64, 66, 75) ni las que no usan el factor (69, 77).
            if Tec_Niv[p * 200 + x] > 0 and x != 58 and x != 64 and x != 66 and x != 69 and x != 75 and x != 77 then
''')
if 'lat\\\\v25v-1.txt' in src:
    cambia('call PreloadGenEnd("lat\\\\v25v-1.txt")', 'call PreloadGenEnd("lat\\\\v25w-1.txt")')
    cambia('call Reg("inicio v25v-prueba")', 'call Reg("inicio v25w-prueba")')
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v25w: mejoras de técnica sólo al kit real')
