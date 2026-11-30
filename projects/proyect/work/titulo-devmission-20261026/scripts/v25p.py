#!/usr/bin/env python3
"""v25p (26/11/2026), sobre el j de v25o: iconos de las pantallas de mejoras visibles, cuadros más anchos y daño de
las técnicas por tier.

Leon (26/11), capturas de v25o-prueba: faltaban el icono y su marco en la primera columna y en algunos cuadros, y los
textos de 4 columnas se salían del cuadro. Pregunta: "la mejora del tier 2 de las habilidades solo suben eso que sale
en la imagen? crei que subia a 600 de danio u 800".
- Las piezas translúcidas se ordenan por su distancia real al ojo: el cuadro (414) quedaba más cerca que el icono
  (405) cuando el icono estaba más lejos del centro de la pantalla, y lo tapaba. Cuadro a 440, marco a 379 e icono a
  380 (el tamaño en pantalla no cambia).
- Rejilla de 1800 de ancho (antes 1700) y texto a 16 del icono (antes 22).
- Técnicas con tier: renglón "Daño TN: X por enemigo" = T6 × curva del tier × mejoras (sin formas).
Uso: v25p.py ENTRADA.j SALIDA.j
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


cambia('''    set cw = RMinBJ(600., 1700. / I2R(cols))''', '''    // v25p: 1800 de ancho.
    set cw = RMinBJ(600., 1800. / I2R(cols))''')
cambia('''            set Info_Box[s] = Cua_Pic(cx, cy, bw, bh, 414, 'DS04')
            set Info_Cel[s] = Cua_Pic(ix, cy, ic + 14., ih + 14., 404, 'DS03')
            set Info_Ico[s] = Cua_Pic(ix, cy, ic, ih, 405, tex)''', '''            // v25p: el cuadro más al fondo y el icono más cerca: por distancia real al ojo el cuadro tapaba el icono
            // cuando éste quedaba más lejos del centro de la pantalla.
            set Info_Box[s] = Cua_Pic(cx, cy, bw, bh, 440, 'DS04')
            set Info_Cel[s] = Cua_Pic(ix, cy, ic + 14., ih + 14., 379, 'DS03')
            set Info_Ico[s] = Cua_Pic(ix, cy, ic, ih, 380, tex)''')
cambia('''            set Info_PX[s] = ix + ic / 2. + 22.''', '''            set Info_PX[s] = ix + ic / 2. + 16.''')
cambia('''                if Rush_TArea[p * 200 + x] > 0. then
                    set s = s + "|n+" + Info_Pc(Rush_TArea[p * 200 + x]) + " % de área"
                endif
                call Info_Add2(Pan_Tex(x), "|cffb4dcff" + s + "|r")''', '''                if Rush_TArea[p * 200 + x] > 0. then
                    set s = s + "|n+" + Info_Pc(Rush_TArea[p * 200 + x]) + " % de área"
                endif
                // v25p: daño del tier con las mejoras (sin formas).
                if Tec_T6[x] > 0. then
                    set s = s + "|n|cffffffffDaño " + Arm_TierTexto(IMinBJ(7, n)) + "|cffffffff: " + I2S(R2I(Tec_T6[x] * Tec_Curva[IMinBJ(7, IMaxBJ(1, n))] * Rush_Fac(p, x))) + " por enemigo|r"
                endif
                call Info_Add2(Pan_Tex(x), "|cffb4dcff" + s + "|r")''')

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v25p: iconos visibles, cuadros más anchos y daño por tier')
