#!/usr/bin/env python3
"""v26f (27/11/2026), sobre v26e: escenario 6, Costa del Caribe, con los Elfos de la noche (raza 1).

Terreno de caribe_v26f.py. Puntos (puntos-v26f.json): los del build del otro agente (devmission-caribbean/completo,
mismos wpm y doodads del Caribe) trasladados (+15616, -17664) a la posición nueva y comprobados con el wpm de v26f
(casilla libre con radio 3, dentro de la zona jugable): 8 de inicio, 16 de oleada, 4 de tienda, 8 de munición.
Visión = zona jugable del Caribe (con 8 casillas menos arriba, como el otro agente); cámara apaisada 1,5:1
(X -13440..14976, se ensancha al este sobre lo enmascarado).
- Esc_Datos, DevTienda_Datos6, DevWave_Marcadores6 y sus despachadores; Raza_DeEsc(6) = 1.
- Sin diálogo propio: Dlg_Abrir en el escenario 6 cierra enseguida (Dlg_Fin → READY). ConversationUI___Montar sigue
  corriendo, con su calibración de cámara (el build del otro agente lo saltaba).
- El orden de escenarios del mapa normal no cambia (el 6 no se alcanza aún); la -prueba entra directo (prueba_v26f.py).
Uso: v26f.py ENTRADA.j SALIDA.j PUNTOS_V26F_JSON
"""
import json
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src
src = src.replace('\r\n', '\n')
d = json.loads(Path(sys.argv[3]).read_text())
U = lambda s: s.encode('utf-8').decode('latin-1')
f1 = lambda v: f'{float(v):.1f}'
E = 6


def cambia(viejo, nuevo):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == 1, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


def grad(i, n):
    t = 1 - abs(2 * i / (n - 1) - 1)
    a, b = (0x96, 0xcd, 0xff), (0xfa, 0xfd, 0xff)
    return ''.join('%02x' % round(x + (y - x) * t) for x, y in zip(a, b))


nombre = 'Costa del Caribe'
letras = nombre.replace(' ', '')
nom, k = '', 0
for c in nombre:
    if c == ' ':
        nom += ' '
    else:
        nom += f'|cff{grad(k, len(letras))}{c}|r'
        k += 1
assert len(d['starts']) == 8 and len(d['wave']) == 16 and len(d['shop']) == 4 and len(d['ammo']) == 8

esc = [f'    // v26f: {nombre} (The Caribbean v1.10.2, caribe_v26f.py; puntos-v26f.json).',
       f'    set Esc_CX[{E}] = {f1(d["center"][0])}', f'    set Esc_CY[{E}] = {f1(d["center"][1])}']
for p, (x, y) in enumerate(d['starts']):
    esc += [f'    set Esc_SX[{E * 8 + p}] = {f1(x)}', f'    set Esc_SY[{E * 8 + p}] = {f1(y)}']
esc += [f'    set Esc_TiendaN[{E}] = {len(d["shop"])}', f'    set Esc_RecN[{E}] = {len(d["ammo"])}']
for i in range(4):
    esc += [f'    set Esc_Vis[{E * 4 + i}] = {f1(d["vis"][i])}', f'    set Esc_Cam[{E * 4 + i}] = {f1(d["cam"][i])}']
esc += [f'    set Esc_Nom[{E}] = "{nom}"', f'    set Esc_NomW[{E}] = {f1(round(31.3 * len(nombre), 1))}']
cambia('    set Esc_NomW[5] = 438.2\n', '    set Esc_NomW[5] = 438.2\n' + '\n'.join(esc) + '\n')

tienda = f'// v26f: {nombre}.\nfunction DevTienda_Datos{E} takes nothing returns nothing\n'
for i, (x, y, fa) in enumerate(d['shop']):
    tienda += f'    set DevTienda_X[{i}]={f1(x)}\n    set DevTienda_Y[{i}]={f1(y)}\n    set DevTienda_F[{i}]={f1(fa)}\n'
for i, (x, y) in enumerate(d['ammo']):
    tienda += f'    set Recarga_X[{i}]={f1(x)}\n    set Recarga_Y[{i}]={f1(y)}\n'
tienda += 'endfunction\n\n'
cambia('function DevTienda_Datos5 takes nothing returns nothing\n',
       tienda + 'function DevTienda_Datos5 takes nothing returns nothing\n')
cambia('''    elseif Esc_Elegido == 4 then
        call DevTienda_Datos4()
    else
        call DevTienda_Datos5()
''', f'''    elseif Esc_Elegido == 4 then
        call DevTienda_Datos4()
    elseif Esc_Elegido == {E} then
        call DevTienda_Datos{E}()
    else
        call DevTienda_Datos5()
''')

marcas = f'    // v26f: {nombre}.\n    function DevWave_Marcadores{E} takes nothing returns nothing\n'
for i, (x, y) in enumerate(d['wave']):
    marcas += f'        set DevWave_MarcaX[{i}] = {f1(x)}\n        set DevWave_MarcaY[{i}] = {f1(y)}\n'
marcas += f'        set DevWave_Marcas = {len(d["wave"])}\n    endfunction\n'
cambia('    // v26b: Campo de Yetix.\n    function DevWave_Marcadores5 takes nothing returns nothing\n',
       marcas + '    // v26b: Campo de Yetix.\n    function DevWave_Marcadores5 takes nothing returns nothing\n')
cambia('''        elseif Esc_Elegido == 4 then
            call DevWave_Marcadores4()
        else
            call DevWave_Marcadores5()
''', f'''        elseif Esc_Elegido == 4 then
            call DevWave_Marcadores4()
        elseif Esc_Elegido == {E} then
            call DevWave_Marcadores{E}()
        else
            call DevWave_Marcadores5()
''')

cambia('''    elseif e == 5 then
        return 8
    endif
    return 0
endfunction
''', f'''    elseif e == 5 then
        return 8
    elseif e == {E} then
        // v26f: Costa del Caribe, Elfos de la noche.
        return 1
    endif
    return 0
endfunction
''')

cambia('''function Dlg_Abrir takes nothing returns nothing
    call DestroyTimer(GetExpiredTimer())
''', f'''function Dlg_Abrir takes nothing returns nothing
    call DestroyTimer(GetExpiredTimer())
    // v26f: la Costa del Caribe aún no tiene diálogo: fuera el panel (ya calibrada la cámara) y READY.
    if Esc_Elegido == {E} and not Dlg_Epi then
        call Dlg_Fin()
        return
    endif
''')
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v26f: escenario 6', nombre, 'raza 1')
