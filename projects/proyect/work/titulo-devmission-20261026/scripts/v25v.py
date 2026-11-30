#!/usr/bin/env python3
"""v25v (26/11/2026), sobre v25u: el segundo icono del panel de mejoras sólo se veía en la última fila.

Captura de Leon con v25u-prueba: icono de la técnica sólo en el cuadro de abajo (Marca ancestral); ni en las armas ni en
Tótem del trueno. Orden de lo translúcido (memoria orden-translucido-distancia-real): se dibuja por distancia real al
ojo, rango × sqrt(1 + (0,000762 · desvío)²). Fila 0: icono a 398 en (1800, 194) ≈ 484 frente al fondo a 412 en
(1680, 228) ≈ 480, así que el fondo lo tapaba. A 370 (tamaño × 370/400) queda en ≈ 450, 30 por delante.
Uso: v25v.py ENTRADA.j SALIDA.j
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


cambia("Punt_Pieza(p, 84. * 398. / 400., 42. * 398. / 400., Cat_Tex[e])", "Punt_Pieza(p, 84. * 370. / 400., 42. * 370. / 400., Cat_Tex[e])")
cambia("Punt_Pieza(p, 52. * 398. / 400., 52. * 398. / 400., Pan_Tex(e))", "Punt_Pieza(p, 52. * 370. / 400., 52. * 370. / 400., Pan_Tex(e))")
cambia("call HealthBars__Place(Premio_Ico2[s], cam, cx + 120., 228. + 168. * k - 34., 398.)",
       "call HealthBars__Place(Premio_Ico2[s], cam, cx + 120., 228. + 168. * k - 34., 370.)")
if 'lat\\\\v25u-1.txt' in src:
    cambia('call PreloadGenEnd("lat\\\\v25u-1.txt")', 'call PreloadGenEnd("lat\\\\v25v-1.txt")')
    cambia('call Reg("inicio v25u-prueba")', 'call Reg("inicio v25v-prueba")')
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v25v: segundo icono del panel delante del fondo')
