#!/usr/bin/env python3
"""v25h (26/11/2026), sobre el j de v25g: textos de la pantalla de inicio de la tienda en Rush Mode.

Revisión estática de v25g: en Rush el cuadro de Habilidades decía "Elige 3 mejoras de tu héroe (0/3)" y la cabecera
"Tienda · ahora, tu héroe", aunque las cartas son bonificaciones de técnicas (Potencia/Cargador en Armas, Poder y
Amplitud en Habilidades). Sólo cambian esos textos; el resto es v25g.
Uso: v25h.py ENTRADA.j SALIDA.j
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


cambia('''    elseif k == 0 then
        return "Mejora tus armas|ny compra munición."
    elseif Cua_Paso[p] < Her_FinDe(p) and HerC_N[p] > 0 then''', '''    elseif k == 0 then
        return "Mejora tus armas|ny compra munición."
    elseif Rush_Modo and Cua_Paso[p] < Her_FinDe(p) then
        // v25h Rush: las cartas de Habilidades son bonificaciones de técnicas.
        return "Elige " + I2S(2 + Her_Extra[p]) + " bonificaciones|nde tus técnicas (" + I2S(Cua_Paso[p] - 3) + "/" + I2S(2 + Her_Extra[p]) + ")."
    elseif Cua_Paso[p] < Her_FinDe(p) and HerC_N[p] > 0 then''')
cambia('''        return "Elige " + I2S(ArmC_Quedan[p]) + " mejoras de|ntus armas."
    elseif k == 0 then''', '''        if Rush_Modo then
            // v25h Rush.
            return "Elige " + I2S(ArmC_Quedan[p]) + " bonificaciones|nde tus armas."
        endif
        return "Elige " + I2S(ArmC_Quedan[p]) + " mejoras de|ntus armas."
    elseif k == 0 then''')
cambia('''        return "Tienda · ahora, tu héroe"''', '''        if Rush_Modo then
            // v25h Rush.
            return "Tienda · tus bonificaciones"
        endif
        return "Tienda · ahora, tu héroe"''')

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v25h: textos de la tienda en Rush')
