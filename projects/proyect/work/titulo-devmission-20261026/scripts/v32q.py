#!/usr/bin/env python3
"""v32q (06/12/2026), sobre v32p: la Arena de Grom (terreno de ArenaGrom Fn2.7 pegado en v32p) pasa a ser el
escenario 7 (antes Selva Zandalari, fuera del viaje desde v32m) con la raza 3 de criaturas de los Baldíos.

Leon: "Que recomiendas y dónde iría, talvez podrían salir centauros o algo similares por su zona original"; propuesta
(Rush 0 1 2 3 6 7 4 5, raza 3 de centauros, razormanes, harpía y lagarto, puntos generados con oleadas en las salas y el
bosque) aceptada con "Agregalas".

1. Rush 0 1 2 3 6 7 4 5: tras la arena marina (6) la de Grom (7), luego la zona militar (4) y el campo de Yetix (5),
   que sigue siendo el final.
2. Escenario 7 con los puntos de puntos_grom.py: centro e inicio de 8, 10 tiendas, 30 zonas de munición, 22 oleadas,
   visión = recorte pegado, cámara 1,5:1. Nombre "Arena de Grom". Música: los temas 1/2 (los 15/16 de la selva no
   están en el mapa desde v32n). Misión Destruir: sigue el Tambor de guerra (nDB1) de la selva.
3. Raza 3 (objetos_v32q.py): máscara de distancia, plural del tipo 4 "Los curanderos razormane", barras, círculo de
   impacto, escalas de Hud_EscTipo, vuelo sólo de la harpía (5) y jefes 1 2 / 4 6 / 8 9 (Jefe_Cod 124689).
4. Charlas tras los jefes del mapa 7 (Chr_Guion 21-23) con los jefes nuevos.
El diálogo de llegada del escenario 7 (tercer juego, páginas 0-13) sigue siendo el de la selva: pendiente de Leon.
Uso: v32q.py ENTRADA.j SALIDA.j PUNTOS_JSON RAZAS_JSON
"""
import json
import re
import sys

src = open(sys.argv[1], encoding='latin-1').read()
P = json.load(open(sys.argv[3]))
RZ = json.load(open(sys.argv[4]))
assert '\r\n' not in src
E, R = 7, 3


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
cambia_en('function Etapa_Montar takes', """    // v32o: vuelve la Costa (6) con el terreno de Dimensional, tras VP: 0 1 2 3 6 4 5.
    if Esc_Elegido == 3 then
        set Esc_Elegido = 6
    elseif Esc_Elegido == 6 then
        set Esc_Elegido = 4
""", """    // v32o: vuelve la Costa (6) con el terreno de Dimensional, tras VP: 0 1 2 3 6 4 5.
    // v32q: la Arena de Grom (7) tras la Costa: 0 1 2 3 6 7 4 5.
    if Esc_Elegido == 3 then
        set Esc_Elegido = 6
    elseif Esc_Elegido == 6 then
        set Esc_Elegido = 7
    elseif Esc_Elegido == 7 then
        set Esc_Elegido = 4
""")


# ---------- 2. Escenario 7 ----------
def grad(i, n):
    t = 1 - abs(2 * i / (n - 1) - 1)
    a, b = (0x96, 0xcd, 0xff), (0xfa, 0xfd, 0xff)
    return ''.join('%02x' % round(x + (y - x) * t) for x, y in zip(a, b))


def color(nombre):
    letras = nombre.replace(' ', '')
    nom, k = '', 0
    for c in nombre:
        if c == ' ':
            nom += ' '
        else:
            nom += f'|cff{grad(k, len(letras))}{c}|r'
            k += 1
    return nom


NOMBRE = 'Arena de Grom'
ini, cen = P['inicio'], P['centro']
assert len(ini) == 8 and len(P['tienda']) == 10 and len(P['municion']) == 30 and len(P['oleada']) == 22
vx0, vy0, vx1, vy1 = P['vision']
cx0, cy0, cx1, cy1 = P['camara']
assert vx0 <= cen[0] <= vx1 and vy0 <= cen[1] <= vy1
assert cx0 >= -12928. and cy0 >= -29568. and abs((cx1 - cx0) / (cy1 - cy0) - 1.5) < 1e-6
i = src.index(u('    // v26m: Selva Zandalari (plantilla Zandalari, zandalari_v26m.py; v26n: puntos de Leon, guardado-zandalari-1408).\n'))
j = src.index(u('    // v26m: Templo Zandalari'), i)
viejo = src[i:j]
assert viejo.count('Esc_SX[') == 8 and 'Esc_TiendaN[7]' in viejo and viejo.count('Esc_Cam[') == 4
assert viejo.count('Esc_Nom[7]') == 1 and viejo.count('Esc_NomW[7]') == 1
nuevo = ('    // v32q: Arena de Grom (ArenaGrom Fn2.7, grom_pegar.py; puntos de puntos_grom.py).\n'
         f'    set Esc_CX[7] = {f1(cen[0])}\n    set Esc_CY[7] = {f1(cen[1])}\n')
for p, (x, y) in enumerate(ini):
    nuevo += f'    set Esc_SX[{56 + p}] = {f1(x)}\n    set Esc_SY[{56 + p}] = {f1(y)}\n'
nuevo += '    set Esc_TiendaN[7] = 10\n    set Esc_RecN[7] = 30\n'
for n, (v, c) in enumerate(zip(P['vision'], P['camara'])):
    nuevo += f'    set Esc_Vis[{28 + n}] = {f1(v)}\n    set Esc_Cam[{28 + n}] = {f1(c)}\n'
nuevo += f'    set Esc_Nom[7] = "{color(NOMBRE)}"\n    set Esc_NomW[7] = {f1(round(31.3 * len(NOMBRE), 1))}\n'
src = src[:i] + u(nuevo) + src[j:]

cuerpo_t = ''.join(f'    set DevTienda_X[{i}]={f1(x)}\n    set DevTienda_Y[{i}]={f1(y)}\n    set DevTienda_F[{i}]={f1(f)}\n'
                   for i, (x, y, f) in enumerate(P['tienda']))
cuerpo_t += ''.join(f'    set Recarga_X[{i}]={f1(x)}\n    set Recarga_Y[{i}]={f1(y)}\n'
                    for i, (x, y) in enumerate(P['municion']))
reemplaza_cuerpo('function DevTienda_Datos7 takes nothing returns nothing\n', cuerpo_t)
cuerpo_o = ''.join(f'        set DevWave_MarcaX[{i}] = {f1(x)}\n        set DevWave_MarcaY[{i}] = {f1(y)}\n'
                   for i, (x, y) in enumerate(P['oleada']))
reemplaza_cuerpo('    function DevWave_Marcadores7 takes nothing returns nothing\n',
                 cuerpo_o + f'        set DevWave_Marcas = {len(P["oleada"])}\n')
cambia('        // v26m: Selva Zandalari, Orcos.\n        return 3\n',
       '        // v26m: Selva Zandalari, Orcos. v32q: Arena de Grom, criaturas de los Baldíos (centauros, razormanes,\n'
       '        // harpía y lagarto de trueno).\n        return 3\n')

# Música: los temas 1/2 (Ronda_TemaIndice daba 15/16, que no están desde v32n).
cambia_en('function Ronda_TemaIndice takes nothing returns integer', """    if Esc_Elegido == 6 then
        set m = 5
""", """    if Esc_Elegido == 6 then
        set m = 5
    elseif Esc_Elegido == 7 then
        // v32q: Arena de Grom con los temas 1/2 (los 15/16 de la selva ya no están en el mapa).
        set m = 2
""")

# ---------- 3. Raza 3 ----------
cambia_en('function Raza_Distancia takes integer k returns boolean', """    elseif Raza == 3 then
        // v26n: sin los dinosaurios (cuerpo a cuerpo).
        set m = 340
""", """    elseif Raza == 3 then
        // v32q: criaturas de los Baldíos, tipos 0, 2, 5, 6, 7 y 8.
        set m = %d
""" % RZ['mascara'])
cambia_en('function Raza_Plural4 takes nothing returns string', '        return "Los Curanderos"\n',
          '        return "Los curanderos razormane"\n')
cambia_en('function Jefe_Cod takes integer r returns integer', """    elseif r == 3 then
        return 234589
""", """    elseif r == 3 then
        // v32q: Baldíos, jefes 1 2 / 4 6 / 8 9.
        return 124689
""")


def sustituye_valores(cab, patron, valores, fmt):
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


barras = RZ['barras']
v = sustituye_valores('function Raza_Barras takes nothing returns nothing\n',
                      r"call SaveReal\(Barras_HT, 1, '(z[cej]3\d)', ([\d.]+)\)", barras, lambda x: f'{float(x)}')
assert len(v) == 29 and v <= set(barras), sorted(set(barras) ^ v)
golpe = RZ['golpe']
ii = [m.start() for m in re.finditer(r"        call s__UnitHitShape_register\('z[cej]3\d' , ", src)]
assert len(ii) == 29 and ii[-1] - ii[0] < 29 * 120, (len(ii), ii[-1] - ii[0])
i, j = ii[0], src.index('\n', ii[-1]) + 1
t = src[i:j]
vistos = set()


def rep_golpe(m):
    vistos.add(m.group(1))
    return f"call s__UnitHitShape_register('{m.group(1)}' , {golpe[m.group(1)]} , {m.group(3)})"


t = re.sub(r"call s__UnitHitShape_register\('(z[cej]3\d)' , ([\d.]+) , ([\d.]+)\)", rep_golpe, t)
assert len(vistos) == 29 and vistos <= set(golpe), sorted(set(golpe) ^ vistos)
src = src[:i] + t + src[j:]

# Hud_EscTipo: las escalas de la raza 3 distintas de 1, en el sitio de la primera que había.
i, j = cuerpo('function Hud_EscTipo takes nothing returns nothing\n')
t = src[i:j]
lineas = t.split('\n')
pos = [n for n, l in enumerate(lineas) if re.match(r"    call SaveReal\(UI_HT, 3, 'z[cej]3\d', ", l)]
assert len(pos) == 26, len(pos)
nuevas = [f"    call SaveReal(UI_HT, 3, '{rid}', {round(e, 3)})" for rid, e in sorted(RZ['escalas'].items())
          if abs(e - 1.) > 1e-6]
lineas = lineas[:pos[0]] + nuevas + [l for n, l in enumerate(lineas[pos[0]:], pos[0]) if n not in pos]
src = src[:i] + '\n'.join(lineas) + src[j:]

# Vol_Altura: la harpía (5) con su altura; la raza 3 no tenía voladoras.
i, j = cuerpo('function Vol_Altura takes integer id returns real\n')
t = src[i:j]
assert not re.search(r"id == 'z[cej]3\d'", t)
assert t.count("    endif\n    return 0.\n") == 1
t = t.replace("    endif\n    return 0.\n", ''.join(f"    elseif id == '{rid}' then\n        return {h}.\n"
                                                    for rid, h in sorted(RZ['vuelo'].items()))
              + "    endif\n    return 0.\n")
src = src[:i] + t + src[j:]


# ---------- 4. Charlas tras los jefes de Grom ----------
def marca(s):
    m = ''.join('x' if 0x80 <= b < 0xC0 else '.' for b in s.encode('utf-8'))
    return m if 'x' in m else ''


CHARLAS = {
    21: [(0, ['¡Centauros! Mi pueblo los conoce bien.', 'El corredor no corrió lo bastante.']),
         (3, ['La arquera me apuntaba al ala. Mal día', 'para disparar a un pájaro de fuego.']),
         (1, ['Los Baldíos, la tierra de Grom. Evo ha', 'llegado hasta aquí también.'])],
    22: [(6, ['El curandero razormane olía a jabalí', 'mojado. Lo mandé a dormir.']),
         (5, ['El empalador lanzaba lanzas más largas', 'que mi fusil. Aun así, apunté mejor.']),
         (0, ['Cada centauro que cae es una deuda que', 'los Baldíos se cobran.'])],
    23: [(2, ['El lagarto de trueno escupía rayos. Le', 'devolví los míos, con intereses.']),
         (8, ['El khan cayó y su alma no quiso irse.', 'Ahora es mía.']),
         (1, ['El trono de Grom queda en silencio.', 'Sigamos, el viaje no ha terminado.'])],
}
for g, bloques in CHARLAS.items():
    i = src.index(f'    elseif g == {g} then\n')
    j = src.index(f'    elseif g == {g + 1} then\n')
    t = src[i:j]
    for b, (c, lineas) in enumerate(bloques):
        t, c0 = re.subn(r'        set Chr_C\[%d\] = \d+\n' % b, f'        set Chr_C[{b}] = {c}\n', t, count=1)
        assert c0 == 1
        for n in range(4):
            s = lineas[n] if n < len(lineas) else ''
            assert len(s) <= 40, s
            k = b * 4 + n
            t, c1 = re.subn(r'        set Chr_F\[%d\] = "[^"]*"\n        set Chr_M\[%d\] = "[^"]*"\n' % (k, k),
                            u(f'        set Chr_F[{k}] = "{s}"\n        set Chr_M[{k}] = "{marca(s)}"\n'), t)
            assert c1 == 1, (g, k)
    src = src[:i] + t + src[j:]
cambia('templo Zandalari se abren ante nosotros.', '', 0)

open(sys.argv[2], 'w', encoding='latin-1', newline='').write(src)
print('v32q ok')
