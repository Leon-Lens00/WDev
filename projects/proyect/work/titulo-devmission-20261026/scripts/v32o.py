#!/usr/bin/env python3
"""v32o (06/12/2026), sobre v32n: vuelve el escenario 6 (Costa del Caribe) con el terreno de Dev Us Dimensional
v0.76a y la raza 1 pasada a criaturas marinas.

Leon: "vamos a traer terreno mientras, de aqui /home/snz/Descargas/Dev Us Dimensional v0.76a.w3x esta a la derecha
superior, esta incluso rodeado el area por obstaculos de ruta en un cuadrado [...] para ese mapa prepararemos las
unidades murlok y otras marinas, cangrejos etc para llenar las 3 waves que antes eran 10"; orden "Tras VP"; puntos:
"Ponlas en el agua alrededor, nuestras unidades de waves deberán ser capaces de nadar en aguas profundas y unas
cuantas dentro del mapa".

1. Rush 0 1 2 3 6 4 5 (como v26k-v32l): tras VP (3) la Costa (6), luego la zona militar (4) y el campo de Yetix (5),
   que sigue siendo el final.
2. Escenario 6 con los puntos de puntos_dimensional.py (sobre el wpm pegado): centro e inicio de 8, 10 tiendas,
   30 zonas de munición, 22 oleadas (16 en el agua profunda de fuera y 6 dentro), visión = recorte pegado y cámara
   apaisada 1,5:1 sobre el antiguo cuadrado. Nombre y diálogo de llegada sin cambiar.
3. Raza 1 (objetos_v32o.py): máscara de distancia 180 (tipos 2, 4, 5, 7), plural "Los murlocs", barras, círculo de
   impacto (escala de selección; colisión de la ranura sin cambiar), escalas de Hud_EscTipo y vuelo sólo del Couatl (5).
4. Charlas tras los jefes de la Costa (Chr_Guion 18-20) con los jefes marinos (Jefe_Cod 124689: 1 2 / 4 6 / 8 9).
Uso: v32o.py ENTRADA.j SALIDA.j PUNTOS_JSON RAZAS_JSON
"""
import json
import re
import sys

src = open(sys.argv[1], encoding='latin-1').read()
P = json.load(open(sys.argv[3]))
RZ = json.load(open(sys.argv[4]))
assert '\r\n' not in src


def u(t):
    return t.encode('utf-8').decode('latin-1')


def cambia(v, n, veces=1):
    global src
    v, n = u(v), u(n)
    assert src.count(v) == veces, (src.count(v), v[:160])
    src = src.replace(v, n)


def cuerpo(cab):
    i = src.index(u(cab))
    fin = '    endfunction\n' if cab.startswith('    ') else 'endfunction\n'
    return i, src.index(fin, i)


def reemplaza_cuerpo(cab, nuevo):
    global src
    i, j = cuerpo(cab)
    src = src[:i] + u(cab + nuevo) + src[j:]


def cambia_en(cab, v, n, veces=1):
    global src
    i, j = cuerpo(cab)
    t = src[i:j]
    v, n = u(v), u(n)
    assert t.count(v) == veces, (cab, t.count(v), v[:160])
    src = src[:i] + t.replace(v, n) + src[j:]


f1 = lambda v: f'{float(v):.1f}'

# ---------- 1. Orden del viaje ----------
cambia_en('function Etapa_Montar takes', """    // v32m: sin el Caribe ni Zandalari: 0 1 2 3 4 5; el campo de Yetix (5) es el final.
    set Esc_Elegido = IMinBJ(5, Esc_Elegido + 1)
""", """    // v32m: sin el Caribe ni Zandalari: 0 1 2 3 4 5; el campo de Yetix (5) es el final.
    // v32o: vuelve la Costa (6) con el terreno de Dimensional, tras VP: 0 1 2 3 6 4 5.
    if Esc_Elegido == 3 then
        set Esc_Elegido = 6
    elseif Esc_Elegido == 6 then
        set Esc_Elegido = 4
    else
        set Esc_Elegido = IMinBJ(5, Esc_Elegido + 1)
    endif
""")

# ---------- 2. Escenario 6 ----------
ini, cen = P['inicio'], P['centro']
assert len(ini) == 8 and len(P['tienda']) == 10 and len(P['municion']) == 30 and len(P['oleada']) == 22
vx0, vy0, vx1, vy1 = P['vision']
cx0, cy0, cx1, cy1 = P['camara']
assert vx0 <= cen[0] <= vx1 and vy0 <= cen[1] <= vy1
assert cx1 <= 28416. and cy0 >= -29824. and abs((cx1 - cx0) / (cy1 - cy0) - 1.5) < 1e-6
i = src.index(u('    // v26f: Costa del Caribe (The Caribbean v1.10.2, caribe_v26f.py; puntos-v26f.json).\n'))
j = src.index(u('    set Esc_Nom[6] = '), i)
viejo = src[i:j]
assert viejo.count('Esc_SX[') == 8 and 'Esc_TiendaN[6]' in viejo and viejo.count('Esc_Cam[') == 4
nuevo = ('    // v32o: Costa del Caribe en el terreno de Dev Us Dimensional v0.76a (dimensional_pegar.py; puntos de\n'
         '    // puntos_dimensional.py: agua profunda alrededor y unas pocas oleadas dentro).\n'
         f'    set Esc_CX[6] = {f1(cen[0])}\n    set Esc_CY[6] = {f1(cen[1])}\n')
for p, (x, y) in enumerate(ini):
    nuevo += f'    set Esc_SX[{48 + p}] = {f1(x)}\n    set Esc_SY[{48 + p}] = {f1(y)}\n'
nuevo += '    set Esc_TiendaN[6] = 10\n    set Esc_RecN[6] = 30\n'
for n, (v, c) in enumerate(zip(P['vision'], P['camara'])):
    nuevo += f'    set Esc_Vis[{24 + n}] = {f1(v)}\n    set Esc_Cam[{24 + n}] = {f1(c)}\n'
src = src[:i] + u(nuevo) + src[j:]

cuerpo_t = ''.join(f'    set DevTienda_X[{i}]={f1(x)}\n    set DevTienda_Y[{i}]={f1(y)}\n    set DevTienda_F[{i}]={f1(f)}\n'
                   for i, (x, y, f) in enumerate(P['tienda']))
cuerpo_t += ''.join(f'    set Recarga_X[{i}]={f1(x)}\n    set Recarga_Y[{i}]={f1(y)}\n'
                    for i, (x, y) in enumerate(P['municion']))
reemplaza_cuerpo('function DevTienda_Datos6 takes nothing returns nothing\n', cuerpo_t)
cuerpo_o = ''.join(f'        set DevWave_MarcaX[{i}] = {f1(x)}\n        set DevWave_MarcaY[{i}] = {f1(y)}\n'
                   for i, (x, y) in enumerate(P['oleada']))
reemplaza_cuerpo('    function DevWave_Marcadores6 takes nothing returns nothing\n',
                 cuerpo_o + f'        set DevWave_Marcas = {len(P["oleada"])}\n')
cambia('        // v26f: Costa del Caribe, Elfos de la noche.\n        return 1\n',
       '        // v26f: Costa del Caribe. v32o: criaturas marinas (murlocs, makruras, mur\'guls, naga y tortugas).\n'
       '        return 1\n')

# ---------- 3. Raza 1 ----------
cambia_en('function Raza_Distancia takes integer k returns boolean', """    elseif Raza == 1 then
        set m = 501
""", """    elseif Raza == 1 then
        // v32o: criaturas marinas, tipos 2, 4, 5 y 7.
        set m = %d
""" % RZ['mascara'])
cambia_en('function Raza_Plural4 takes nothing returns string', '        return "Los Druidas"\n',
          '        return "Los murlocs"\n')


def sustituye_valores(cab, patron, valores, fmt):
    """Cambia el valor de cada línea de la función cab que casa con patron (grupo 1 = id, grupo 2 = valor)."""
    global src
    i, j = cuerpo(cab)
    t = src[i:j]
    vistos = set()

    def rep(m):
        rid = m.group(1)
        if rid not in valores:
            return m.group(0)
        vistos.add(rid)
        return m.group(0)[:m.start(2) - m.start(0)] + fmt(valores[rid]) + m.group(0)[m.end(2) - m.start(0):]
    t = re.sub(patron, rep, t)
    src = src[:i] + t + src[j:]
    return vistos


barras = {k: v for k, v in RZ['barras'].items()}
v = sustituye_valores('function Raza_Barras takes nothing returns nothing\n',
                      r"call SaveReal\(Barras_HT, 1, '(z[cej]1\d)', ([\d.]+)\)", barras, lambda x: f'{float(x)}')
assert v == set(barras) - {'zj10'}, sorted(set(barras) ^ v)
golpe = RZ['golpe']
i = src.index("        call s__UnitHitShape_register('zc10' , ")
j = src.index('\n', src.index("        call s__UnitHitShape_register('zj19' , ")) + 1
t = src[i:j]
vistos = set()


def rep_golpe(m):
    vistos.add(m.group(1))
    return f"call s__UnitHitShape_register('{m.group(1)}' , {golpe[m.group(1)]} , {m.group(3)})"


t = re.sub(r"call s__UnitHitShape_register\('(z[cej]1\d)' , ([\d.]+) , ([\d.]+)\)", rep_golpe, t)
assert vistos == set(golpe) - {'zj10'}, sorted(set(golpe) ^ vistos)
src = src[:i] + t + src[j:]

# Hud_EscTipo: las escalas de la raza 1 distintas de 1, en el sitio de la primera que había.
i, j = cuerpo('function Hud_EscTipo takes nothing returns nothing\n')
t = src[i:j]
lineas = t.split('\n')
pos = [n for n, l in enumerate(lineas) if re.match(r"    call SaveReal\(UI_HT, 3, 'z[cej]1\d', ", l)]
assert len(pos) >= 20
nuevas = [f"    call SaveReal(UI_HT, 3, '{rid}', {round(e, 3)})" for rid, e in sorted(RZ['escalas'].items())
          if abs(e - 1.) > 1e-6]
lineas = lineas[:pos[0]] + nuevas + [l for n, l in enumerate(lineas[pos[0]:], pos[0]) if n not in pos]
src = src[:i] + '\n'.join(lineas) + src[j:]

# Vol_Altura: fuera las voladoras viejas de la raza 1 (5, 6 y 8); el Couatl (5) con su altura.
i, j = cuerpo('function Vol_Altura takes integer id returns real\n')
t = src[i:j]
n0 = len(re.findall(r"    elseif id == 'z[cej]1\d' then\n        return [\d.]+\n", t))
assert n0 == 9, n0
t = re.sub(r"    elseif id == 'z[cej]1\d' then\n        return [\d.]+\n", '', t)
t = t.replace("    endif\n    return 0.\n", ''.join(f"    elseif id == '{rid}' then\n        return {h}.\n"
                                                    for rid, h in sorted(RZ['vuelo'].items()))
              + "    endif\n    return 0.\n")
assert t.count("'zc15'") == 1
src = src[:i] + t + src[j:]

# ---------- 4. Charlas de la Costa tras los jefes ----------


def marca(s):
    m = ''.join('x' if 0x80 <= b < 0xC0 else '.' for b in s.encode('utf-8'))
    return m if 'x' in m else ''


# La marca de cada renglón: los bytes de continuación UTF-8 (se comprueba con todas las charlas actuales).
pares = re.findall(r'        set Chr_F\[\d+\] = "([^"]*)"\n        set Chr_M\[\d+\] = "([^"]*)"\n', src)
assert len(pares) > 200
assert all(marca(f.encode('latin-1').decode('utf-8')) == m for f, m in pares)

CHARLAS = {
    18: [(4, ['El cangrejo makrura cerraba la pinza con', 'fuerza. Lástima que mi tornado lo',
              'lanzara a él.']),
         (7, ["El atrapador mur'gul me echó su red y", 'ahora todo me huele a pescado. ¡Odio el',
              'calor de esta playa!']),
         (2, ['Los murlocs vivían tranquilos en estas', 'costas. Evo les robó la calma.'])],
    19: [(6, ['El murloc mutante tenía tres ojos. Tres.', 'Contra un lobo. Gané yo, obviamente.']),
         (5, ['La vidente makrura disparaba desde el', 'agua. Pedí apoyo aéreo... y llegó a',
              'tiempo.']),
         (0, ['¿Y ahora qué? ¿Una tortuga gigante? Por', 'favor, que no tenga tres bocas que',
              'alimentar.'])],
    20: [(0, ['¡Tenía dos caparazones! Y la tortuga', 'dragón escupía fuego bajo el agua. Bajo',
              'el agua, anciano.']),
         (4, ['Dos tortugas, un solo invocador. Mis', 'esferas nunca tuvieron una sopa tan', 'productiva.']),
         None],
}
for g, bloques in CHARLAS.items():
    i = src.index(f'    elseif g == {g} then\n')
    j = src.index(f'    elseif g == {g + 1} then\n')
    t = src[i:j]
    for b, bl in enumerate(bloques):
        if bl is None:
            continue
        c, lineas = bl
        assert len(lineas) <= 4
        t = re.sub(r'        set Chr_C\[%d\] = \d+\n' % b, f'        set Chr_C[{b}] = {c}\n', t, count=1)
        for n in range(4):
            s = lineas[n] if n < len(lineas) else ''
            assert len(s) <= 40, s
            k = b * 4 + n
            t, c1 = re.subn(r'        set Chr_F\[%d\] = "[^"]*"\n        set Chr_M\[%d\] = "[^"]*"\n' % (k, k),
                            u(f'        set Chr_F[{k}] = "{s}"\n        set Chr_M[{k}] = "{marca(s)}"\n'), t)
            assert c1 == 1, (g, k)
    src = src[:i] + t + src[j:]
cambia('        set Chr_F[8] = "Los elfos de la noche protegían estas"\n', '', 0)

open(sys.argv[2], 'w', encoding='latin-1', newline='').write(src)
print('v32o ok')
