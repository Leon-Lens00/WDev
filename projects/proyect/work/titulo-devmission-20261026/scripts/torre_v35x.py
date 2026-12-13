#!/usr/bin/env python3
"""v35x (11/12/2026), copia de torre_v33n.py: Hielo (7) y Laberinto (8) con decorado propio hecho con las piezas y
reglas del generador del original (que sólo tiene Pueblo, Bosque y Santuario). Pueblo, Bosque y Santuario sin cambios.
v33n (07/12/2026): decorado de la Torre AAA como en el mapa original (Torre - AAA!v1.9fL, sólo leído).

Reproduce en Python las cuentas del generador del original (DecorGenerator / DecGroup de su war3map.j) para los tramos
Pueblo, Bosque y Santuario sobre las cajas de casillas de viaje-zonas-v32u.json, y saca las funciones JASS que crean
las piezas como destructibles (Bx00..Bx0A, objetos_v33n.py): los héroes se mueven con una prueba de objeto
(GroundCollision) que respeta el paso de los destructibles y no el de las unidades.
- createRoom (estilo 100): vértices a ang + paso/2 + w·paso; lados sin puertas: R2I(lado/wSpace) muros + 1 de cierre;
  con puertas: sección = (lado - nD·gSpace)/(nD + 1), S = R2I(sección/wSpace), nD·(S + 2) + (S + 1) pasos; nD < 0 deja
  hueco; muro con facing Atan2(dy, dx) - 90. Partial: maxSteps · buildPct. DecGroup corre el centro dPct·refMin a dAngle.
- Puertas (Gate): pieza visual sin paso y bloqueadores 'YTpc' cada 128 a lo largo del hueco (R2I((ancho + 64)/128),
  1..20), centrados. Ciclo por puerta: intervalo, una vez, simultáneas (espera = intervalo) o intercaladas (espera al
  azar 0,1..intervalo), abierta o cerrada al empezar.
- ExtremesGroup (estilo 3): S = paso/2, alfa = cruz + S·180/barras (+180 en los impares); círculo refMin·pct o borde
  del rectángulo a hw·pct. SingleDecoration: centro + dPct·refMin a dAngle.
- Relleno al azar (estilo 2, árboles del Pueblo y faroles del Santuario): aproximado con un azar fijo (semilla) dentro
  de la zona, fuera de la cruz de 4 barras; no copia la rejilla del original.
- Modelos importados del original (SimpleTree, cristal de Crystalsong) por árboles del juego: 'LTlt', 'ATtr', 'NTtw'.
- Torre élfica grande (ElvenGuardMagicTower, Leon) en el centro de los 5 tramos.
- Piezas que caerían a menos de su radio + 64 de un punto de oleada o salida de héroes, o + 250 de una tienda o zona de
  munición (leídos del j), no se crean, para no encerrar nada.
Uso: torre_v33n.py ZONAS.json WAR3MAP_J SALIDA_J SALIDA_JSON"""
import json
import math
import random
import re
import sys

ZJ, JIN, JOUT, JSON_OUT = sys.argv[1:5]
OX, OY = -27648., -29696.   # origen de casillas de la malla (v33i: todo +2048 en Y)
TRAMOS = [('Torre Pueblo', 5), ('Torre Bosque', 6), ('Torre Hielo', 7), ('Torre Laberinto', 8), ('Torre Santuario', 9)]
zonas = json.load(open(ZJ))

# Tipos (objetos_v33n.py) y radio de paso para la holgura.
T = {'muro': ("'Bx00'", 64), 'pGate': ("'Bx01'", 0), 'pPiedra': ("'Bx02'", 0), 'pMagia': ("'Bx03'", 0),
     'granja': ("'Bx04'", 128), 'farol': ("'Bx05'", 32), 'columna': ("'Bx06'", 32), 'boveda': ("'Bx07'", 128),
     'rocas': ("'Bx08'", 32), 'pozo': ("'Bx09'", 128), 'torre': ("'Bx0A'", 128),
     'arbolL': ("'LTlt'", 64), 'arbolA': ("'ATtr'", 64), 'arbolN': ("'NTtw'", 64)}

# Puntos que no se pueden tapar: todos los X/Y del j que caen en las cajas de la Torre.
jtxt = open(JIN, encoding='latin-1').read()
# Pares X/Y en renglones seguidos (los mismos índices se repiten en cada rama de tramo de DevWave_Marcadores13).
pares = [(float(x), float(y), n) for n, i, x, n2, i2, y in re.findall(
    r'set (\w+?)X\[([^\]]+)\]\s*=\s*(-?\d+\.?\d*)\s*\n\s*set (\w+?)Y\[([^\]]+)\]\s*=\s*(-?\d+\.?\d*)', jtxt) if n == n2 and i == i2]


def caja(nombre):
    x0, y0, x1, y1 = zonas[nombre]['casillas']
    return OX + x0 * 128, OY + y0 * 128, OX + (x1 + 1) * 128, OY + (y1 + 1) * 128


cajas = {t: caja(n) for n, t in TRAMOS}
libres = {t: [] for _, t in TRAMOS}
for x, y, nom in pares:
    for t, (a, b, c, d) in cajas.items():
        if a <= x <= c and b <= y <= d:
            libres[t].append((x, y, nom))


class Tramo:
    def __init__(self, t):
        self.t = t
        a, b, c, d = cajas[t]
        self.cx, self.cy = (a + c) / 2, (b + d) / 2
        self.hw, self.hh = (c - a) / 2, (d - b) / 2
        self.ref = min(self.hw, self.hh)
        self.piezas = []       # (tipo, x, y, facing, escala)
        self.puertas = []      # (tipo, x, y, facing, ancho, intervalo, una, simult, abierta)
        self.quitadas = []
        self.rng = random.Random(1000 + t)

    def libre(self, x, y, r):
        for px, py, nom in libres[self.t]:
            m = 250 if nom in ('DevTienda_', 'Recarga_') else 64
            if (px - x) ** 2 + (py - y) ** 2 < (r + m) ** 2:
                return nom
        return None

    def pieza(self, tipo, x, y, f, s=1.0):
        q = self.libre(x, y, T[tipo][1])
        if q:
            self.quitadas.append((tipo, round(x), round(y), q))
            return
        self.piezas.append((tipo, x, y, f % 360, s))

    def puerta(self, tipo, x, y, f, ancho, inter, una, sim, abierta):
        q = self.libre(x, y, ancho / 2)
        if q:
            self.quitadas.append((tipo, round(x), round(y), q))
            return
        self.puertas.append((tipo, x, y, f % 360, ancho, inter, una, sim, abierta))

    # DecGroup_CreateSingleDecoration
    def sola(self, tipo, dpct, dang, face=270.):
        r = math.radians(dang)
        self.pieza(tipo, self.cx + dpct * self.ref * math.cos(r), self.cy + dpct * self.ref * math.sin(r), face)

    # DecGroup_CreateRoomGroup / CreatePartialRoomGroup (polígonos, sides >= 3)
    def cuarto(self, dpct, dang, apct, ang, lados, muro, puerta, wsp, gsp, d4, inter=0., una=False, sim=False,
               abierta=False, build=1.0):
        rw, rh = self.hw * apct, self.hh * apct
        ox = dpct * self.ref * math.cos(math.radians(dang))
        oy = dpct * self.ref * math.sin(math.radians(dang))
        mx, my = self.cx + ox, self.cy + oy
        paso = 360. / lados
        vx = [mx + rw * math.cos(math.radians(ang + paso / 2 + w * paso)) for w in range(lados + 1)]
        vy = [my + rh * math.sin(math.radians(ang + paso / 2 + w * paso)) for w in range(lados + 1)]
        puertas = [d4[w % 4] for w in range(lados)]
        largo, pasos, seg, sec = [], [], [], []
        for w in range(lados):
            nd = abs(puertas[w])
            ln = math.hypot(vx[w + 1] - vx[w], vy[w + 1] - vy[w]) or 1.
            largo.append(ln)
            if nd == 0:
                s = int(ln / wsp)
                seg.append(s); sec.append(0.); pasos.append(s + 1)
            else:
                sc = (ln - nd * gsp) / (nd + 1)
                sec.append(sc)
                if sc < 0:
                    seg.append(0); pasos.append(nd)
                else:
                    s = int(sc / wsp)
                    seg.append(s); pasos.append(nd * (s + 2) + (s + 1))
        total = int(sum(pasos) * build)
        n = 0
        for w in range(lados):
            nd = abs(puertas[w])
            for ls in range(pasos[w]):
                if n >= total:
                    return
                n += 1
                S, intra = -1, -1
                if nd == 0:
                    pos = ls * wsp + wsp / 2 if ls < seg[w] else largo[w] - wsp / 2
                elif sec[w] < 0:
                    pos = (largo[w] / nd) * (ls + 0.5)
                    intra = 999
                else:
                    S = seg[w]
                    blk, intra = ls // (S + 2), ls % (S + 2)
                    pos = blk * (sec[w] + gsp)
                    if intra < S:
                        pos += intra * wsp + wsp / 2
                    elif intra == S:
                        pos += sec[w] - wsp / 2
                    else:
                        pos += sec[w] + gsp / 2
                dx, dy = (vx[w + 1] - vx[w]) / largo[w], (vy[w + 1] - vy[w]) / largo[w]
                x, y = vx[w] + pos * dx, vy[w] + pos * dy
                f = math.degrees(math.atan2(dy, dx)) - 90.
                if puertas[w] == 0 or intra <= S:
                    self.pieza(muro, x, y, f)
                elif puertas[w] > 0:
                    self.puerta(puerta, x, y, f, gsp, inter, una, sim, abierta)

    # DecGroup_CreateExtremesGroup (estilo 3)
    def extremos(self, barras, tipo, dpct, dang, apct, rot, circulo):
        mx = self.cx + dpct * self.ref * math.cos(math.radians(dang))
        my = self.cy + dpct * self.ref * math.sin(math.radians(dang))
        for st in range(barras * 2):
            al = rot + (st // 2) * (180. / barras)
            if st % 2 == 1:
                al += 180.
            a = math.radians(al)
            if circulo:
                d = self.ref * apct
            else:
                cx, sy = abs(math.cos(a)), abs(math.sin(a))
                if cx < 0.001:
                    d = self.hh * apct / (sy if sy > 0 else 1.)
                elif sy < 0.001:
                    d = self.hw * apct / cx
                else:
                    d = min(self.hw * apct / cx, self.hh * apct / sy)
            self.pieza(tipo, mx + d * math.cos(a), my + d * math.sin(a), self.rng.uniform(0., 360.))

    # Relleno al azar (aproximado): n piezas en el cuadrado de pct, fuera de la cruz de 4 barras de ancho anch.
    def relleno(self, n, tipo, pct, anch):
        hechas, intentos = 0, 0
        while hechas < n and intentos < 4000:
            intentos += 1
            x = self.rng.uniform(-pct, pct) * self.hw
            y = self.rng.uniform(-pct, pct) * self.hh
            ok = True
            for b in range(4):
                a = math.radians(b * 45.)
                if abs(-math.sin(a) * x + math.cos(a) * y) < anch * self.ref / 2:
                    ok = False
            if not ok or math.hypot(x, y) < 0.25 * self.ref:
                continue
            gx, gy = self.cx + x, self.cy + y
            if any((p[1] - gx) ** 2 + (p[2] - gy) ** 2 < 200 ** 2 for p in self.piezas):
                continue
            antes = len(self.piezas)
            self.pieza(tipo, gx, gy, self.rng.uniform(0., 360.))
            hechas += len(self.piezas) - antes

    def torre(self):
        self.pieza('torre', self.cx, self.cy, 270., 1.8)


tr = {t: Tramo(t) for _, t in TRAMOS}

# Pueblo (ScenarioBuilder__ApplyScenario1, estados 4-12)
p = tr[5]
for d in (0.50, 0.85):
    for a in (135., 45., 225., 315.):
        p.sola('granja', d, a)
p.cuarto(0., 0., 0.20, 45., 8, 'muro', 'pPiedra', 110., 300., (1, 0, 1, 0), 30., True, True, False)
p.cuarto(0., 90., 1.00, 0., 4, 'muro', None, 110., 550., (-3, -3, -3, -3), 0., True, True, True)
p.cuarto(0., 90., 0.65, 0., 4, 'muro', 'pGate', 110., 550., (2, 2, 2, 2), 8., False, False, True)
p.relleno(40, 'arbolL', 0.85, 0.20)
p.extremos(16, 'columna', 0., 90., 0.98, 270., False)
p.torre()

# Bosque (ApplyScenario2, estados 3-14)
b = tr[6]
for a in (3., 93., 183., 273.):
    b.sola('pozo', 0.75, a)
for a in (135., 45., 225., 315.):
    b.sola('pozo', 0.86, a)
b.extremos(3, 'rocas', 0.30, 315., 0.15, 270., True)
b.cuarto(0., 0., 0.20, 45., 8, 'muro', 'pMagia', 110., 300., (1, 0, 1, 0), 30., True, True, False)
b.extremos(12, 'arbolA', 0., 0., 0.50, 270., False)
b.extremos(17, 'arbolA', 0., 90., 0.60, 270., False)
b.extremos(3, 'rocas', 0.30, 45., 0.15, 270., True)
b.extremos(3, 'arbolL', 0., 90., 0.30, 270., True)
b.extremos(12, 'arbolA', 0., 90., 0.70, 270., False)
b.extremos(3, 'rocas', 0.30, 135., 0.15, 270., True)
b.extremos(15, 'arbolA', 0., 0., 0.78, 270., False)
b.extremos(18, 'rocas', 0., 90., 0.98, 270., False)
b.extremos(3, 'rocas', 0.30, 225., 0.15, 270., True)
b.torre()

# Santuario (ApplyScenario3, estados 2-14)
s = tr[9]
s.relleno(30, 'farol', 0.40, 0.10)
s.extremos(14, 'farol', 0., 90., 0.80, 270., False)
for a in (0., 90., 180., 270.):
    s.sola('boveda', 0.40, a)
for a in (135., 45., 225., 315.):
    s.sola('boveda', 0.85, a)
s.extremos(18, 'arbolN', 0., 90., 0.98, 270., False)
for i, a in enumerate((45., 135., 225., 315.)):
    s.cuarto(0.80, a, 0.25, 0., 8, 'muro', None, 110., 450., (-1, 0, -1, 0), 0., True, True, True)
    pa = (90., 180., 270., 0.)[i]
    s.cuarto(0.65, pa, 0.15, pa, 4, 'muro', None, 110., 350., (-1, -1, -1, -1), 0., True, True, True, build=0.75)
s.cuarto(0., 0., 0.20, 45., 8, 'muro', 'pPiedra', 110., 300., (1, 0, 1, 0), 30., True, True, False)
s.torre()

# v35x: Hielo (Leon: los tramos sin muros). Como el Bosque, con árboles de Rasganorte, rocas, columnas y la sala del
# centro con puertas mágicas; esquinas cerradas en parte como el Santuario.
h = tr[7]
for a in (135., 45., 225., 315.):
    h.sola('columna', 0.75, a)
for a in (315., 45., 135., 225.):
    h.extremos(3, 'rocas', 0.30, a, 0.15, 270., True)
h.cuarto(0., 0., 0.20, 45., 8, 'muro', 'pMagia', 110., 300., (1, 0, 1, 0), 30., True, True, False)
h.extremos(12, 'arbolN', 0., 0., 0.50, 270., False)
h.extremos(17, 'arbolN', 0., 90., 0.70, 270., False)
for a in (45., 135., 225., 315.):
    h.cuarto(0.80, a, 0.25, 0., 8, 'muro', None, 110., 450., (-1, 0, -1, 0), 0., True, True, True)
h.extremos(18, 'rocas', 0., 90., 0.98, 270., False)
h.torre()

# v35x: Laberinto. Anillos de muros como el Pueblo: sala del centro, anillo con puertas que se abren y cierran
# intercaladas, anillo con huecos en dos lados y muro exterior con 3 huecos por lado; columnas en el borde.
l = tr[8]
l.cuarto(0., 0., 0.20, 45., 8, 'muro', 'pPiedra', 110., 300., (1, 0, 1, 0), 30., True, True, False)
l.cuarto(0., 90., 0.45, 0., 4, 'muro', 'pGate', 110., 550., (1, 1, 1, 1), 10., False, False, True)
l.cuarto(0., 90., 0.70, 45., 4, 'muro', None, 110., 550., (-2, 0, -2, 0), 0., True, True, True)
l.cuarto(0., 90., 1.00, 0., 4, 'muro', None, 110., 550., (-3, -3, -3, -3), 0., True, True, True)
l.extremos(16, 'columna', 0., 90., 0.98, 270., False)
l.torre()

# ---- JASS
B = lambda v: 'true' if v else 'false'
out = ['// v33n: decorado de la Torre (torre_v33n.py, como el generador del mapa original AAA). v35x: torre_v35x.py.']
resumen = {}
for t in sorted(tr):
    o = tr[t]
    lineas = ['call Tor_P(%s, %.1f, %.1f, %.1f, %.2f)' % (T[k][0], x, y, f, e) for k, x, y, f, e in o.piezas]
    lineas += ['call Tor_Puerta(%s, %.1f, %.1f, %.1f, %.1f, %.1f, %s, %s, %s)' % (T[k][0], x, y, f, w, i, B(u), B(si), B(ab))
               for k, x, y, f, w, i, u, si, ab in o.puertas]
    trozos = [lineas[i:i + 120] for i in range(0, len(lineas), 120)]
    for n, tz in enumerate(trozos):
        out.append('function Tor_Deco%d_%d takes nothing returns nothing' % (t, n))
        out += ['    ' + l for l in tz]
        out.append('endfunction')
    out.append('function Tor_Deco%d takes nothing returns nothing' % t)
    out += ['    call ExecuteFunc("Tor_Deco%d_%d")' % (t, n) for n in range(len(trozos))]
    out.append('endfunction')
    cuenta = {}
    for k, *_ in o.piezas:
        cuenta[k] = cuenta.get(k, 0) + 1
    resumen[t] = {'centro': [o.cx, o.cy], 'piezas': len(o.piezas), 'puertas': len(o.puertas),
                  'bloqueadores': sum(max(1, min(20, int((w + 64) // 128))) for _, _, _, _, w, *_ in o.puertas),
                  'por_tipo': cuenta, 'quitadas_por_puntos': o.quitadas, 'puntos_libres': len(libres[t])}
out.append('function Tor_Deco takes integer t returns nothing')
for i, t in enumerate(sorted(tr)):
    out.append('    %sif t == %d then' % ('' if i == 0 else 'else', t))
    out.append('        call Tor_Deco%d()' % t)
out.append('    endif')
out.append('endfunction')
open(JOUT, 'w', encoding='latin-1').write('\n'.join(out) + '\n')
json.dump(resumen, open(JSON_OUT, 'w'), ensure_ascii=False, indent=1)
for t, r in resumen.items():
    print('tramo %d: %d piezas, %d puertas (%d bloqueadores), %d quitadas por puntos (%d puntos)' % (
        t, r['piezas'], r['puertas'], r['bloqueadores'], len(r['quitadas_por_puntos']), r['puntos_libres']))
