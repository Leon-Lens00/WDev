#!/usr/bin/env python3
"""v23e (23/11/2026): parte del j de los enemigos tras el cambio de ronda del Caníbal y el Obrero.

- UnitHitShape (36 × selección) y Sup_Barra (altura de la barra) con tamanos.json de enemigos_v23e.py.
- JefePres_Medidas con medidas.json de jefe_pres_v23e.py (encuadre sólo con lo visible).
- Nombre del jefe debajo de su barra de vida (Leon: "el nombre del boss ira debajo de su barra de vida, con el formato
  de texto que sale en su presentacion"): la misma imagen JefeNombre (destructable DPN2..DPNA) en una pieza 'uidb' de
  384 × 48 px a distancia 390, con el texto empezando donde empieza el relleno de la barra (x 1383) y bajo el marco
  (HealthJefe: 162,9 × 35,9 unidades a escala 1 y distancia 400 = 537,6 × 115 px desde (1358,4, 48,6)). Entra y
  sale con la barra; sólo la ve su jugador.
- Prueba: registros lat\\v23d- pasan a lat\\v23e-.
Uso: v23e.py ENTRADA.j SALIDA.j TAMANOS.json MEDIDAS.json [prueba]
"""
import json
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
tam = json.loads(Path(sys.argv[3]).read_text())
med = json.loads(Path(sys.argv[4]).read_text())
prueba = len(sys.argv) > 5 and sys.argv[5] == 'prueba'
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')

COMUNES = ['nmcf', 'nlpr', 'ntrh', 'nmtw', 'nmsn', 'nlds', 'nmmu', 'nnsw', 'ntrg', 'ntrd']
assert len(tam) == 29 and all(c in tam for c in COMUNES)

# 1) Áreas de impacto.
for rid, d in tam.items():
    pat = re.compile(r"(        call s__UnitHitShape_register\('" + rid + r"' , )[\d.]+( , [\d.]+\))")
    assert len(pat.findall(src)) == 1, rid
    src = pat.sub(lambda m: m.group(1) + f"{d['ussc']}" + m.group(2), src)

# 2) Alturas de barra (mismos 29 ids que v23c).
i = src.index('function Sup_Barra takes integer id returns real\n')
fin = src.index('\nendfunction\n', i) + len('\nendfunction\n')
assert src[i:fin].count('elseif') == 28
ids = COMUNES + [f'ne0{k}' for k in range(10)] + [r for r in tam if r.startswith('nj')]
cuerpo = 'function Sup_Barra takes integer id returns real\n'
for k, rid in enumerate(ids):
    cuerpo += f"    {'if' if k == 0 else 'elseif'} id == '{rid}' then\n        return {float(tam[rid]['barra']):.1f}\n"
cuerpo += '    endif\n    return 80.\nendfunction\n'
src = src[:i] + cuerpo + src[fin:]

# 3) Presentación del jefe.
i = src.index('function JefePres_Medidas takes nothing returns nothing\n')
fin = src.index('\nendfunction\n', i) + len('\nendfunction\n')
assert src[i:fin].count('    set JefePres_') == 27
cuerpo = 'function JefePres_Medidas takes nothing returns nothing\n'
cuerpo += '    // v23e: modelos de pattack, encuadre sólo con lo visible (scripts/jefe_pres_v23e.py).\n'
for r in range(2, 11):
    d = med[str(r)]
    cuerpo += (f"    set JefePres_Escala[{r}] = {d['escala']:.4f}\n"
               f"    set JefePres_OX[{r}] = {d['ox']:.1f}\n"
               f"    set JefePres_OY[{r}] = {d['oy']:.1f}\n")
cuerpo += 'endfunction\n'
src = src[:i] + cuerpo + src[fin:]

# 4) Nombre bajo la barra del jefe.
def cambia(viejo, nuevo):
    global src
    assert src.count(viejo) == 1, viejo[:80]
    src = src.replace(viejo, nuevo)


cambia('unit array JefeBarra_Pieza\n', 'unit array JefeBarra_Pieza\nunit array JefeBarra_Nombre\n')
cambia("""        if JefeBarra_Pieza[p] != null then
            call RemoveUnit(JefeBarra_Pieza[p])
            set JefeBarra_Pieza[p] = null
        endif
""", """        if JefeBarra_Pieza[p] != null then
            call RemoveUnit(JefeBarra_Pieza[p])
            set JefeBarra_Pieza[p] = null
        endif
        if JefeBarra_Nombre[p] != null then
            call RemoveUnit(JefeBarra_Nombre[p])
            set JefeBarra_Nombre[p] = null
        endif
""")
cambia("""    local integer id = 'hbk0' + JefePres_N
    if JefePres_N == 10 then
        set id = 'hbkA'
    endif
    call JefeBarra_Quitar()""", """    local integer id = 'hbk0' + JefePres_N
    local integer nombre = 'DPN0' + JefePres_N
    if JefePres_N == 10 then
        set id = 'hbkA'
        set nombre = 'DPNA'
    endif
    call JefeBarra_Quitar()""")
cambia("""            set JefeBarra_Pieza[p] = HealthBars__Dummy(id, p)
            call ShowUnit(JefeBarra_Pieza[p], false)
""", """            set JefeBarra_Pieza[p] = HealthBars__Dummy(id, p)
            call ShowUnit(JefeBarra_Pieza[p], false)
            // v23e: el nombre del jefe debajo de la barra, con la imagen de la presentación.
            set JefeBarra_Nombre[p] = JefePres_Dummy('uidb', nombre, 384., 48., 390., 270.)
            call JefePres_Alfa(p, JefeBarra_Nombre[p], 255, false)
            call ShowUnit(JefeBarra_Nombre[p], false)
""")
cambia("""    call HealthBars__Place(u, cam, 1358.4 + dx, 48.6, 400.)
    call Hud_Ver(u, vis)
""", """    call HealthBars__Place(u, cam, 1358.4 + dx, 48.6, 400.)
    call Hud_Ver(u, vis)
    if JefeBarra_Nombre[p] != null then
        call HealthBars__Place(JefeBarra_Nombre[p], cam, 1563. + dx, 192., 390.)
        call Hud_Ver(JefeBarra_Nombre[p], vis)
    endif
""")

if prueba:
    n = src.count('lat\\\\v23d-') + src.count('v23d-don.txt')
    assert n > 0
    src = src.replace('lat\\\\v23d-', 'lat\\\\v23e-').replace('v23d-don.txt', 'v23e-don.txt')
    assert 'v23d-' not in src
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v23e', 'prueba' if prueba else 'normal')
