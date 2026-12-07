"""Lee el suelo que Torre AAA v1.9fL pinta por script (TerrainIO) y lo vuelca en datos legibles.

TowerStageVarTerrain_SetVarTerrain<Escenario> llena TerrainIO_TerrainCodeT[0..] (texturas) y a veces
TerrainCodeH[0..] (alturas), con variantes elegidas por GetRandomInt. Formato (TerrainIO del mapa):
- cadena = concatenación de T[0], T[1]…; fichas separadas por "|"; la primera es "ancho,alto" en base 74 con
  PHMap_chars; luego cada ficha es un valor (rawcode del tile en base 74) o "+N" = repetir el último N veces más;
- las celdas van por filas (x primero, de oeste a este; y de sur a norte), una por celda; el cargador escala la
  cuadrícula al rect del escenario (paso = ancho del rect / ancho) y pinta en el centro de cada celda;
- alturas: valor de 2 caracteres = (c1 * 74 + c2) + MINIMUM_Z (-2048).
Salida: DIR/<escenario>-<variante>.json (ancho, alto, tiles por fila) y .png, y resumen en stdout.
Uso: aaa_terreno_script.py WAR3MAP_J DIR
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

from PIL import Image

J, OUT = Path(sys.argv[1]), Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)
CH = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ!$&()[]=?:;,._#*~/{}<>^"
N = len(CH)


def dec(s):
    if s.startswith('-') or s.isdigit():
        return int(s)
    v = 0
    for c in s:
        i = CH.find(c)
        if i != -1:
            v = v * N + i
    return v


def rawcode(v):
    return v.to_bytes(4, 'big').decode('latin-1')


def decodifica(cad, alturas=False):
    fichas = cad.split('|')
    w, h = (dec(x) for x in fichas[0].split(','))
    celdas, ult = [], None
    for f in fichas[1:]:
        if not f:
            continue
        if f.startswith('+'):
            celdas += [ult] * dec(f[1:])
        else:
            ult = (CH.index(f[0]) * N + CH.index(f[1]) - 2048) if alturas else rawcode(dec(f))
            celdas.append(ult)
    return w, h, celdas


texto = J.read_text(encoding='latin-1').splitlines()
funcs = {}
i = 0
while i < len(texto):
    m = re.match(r'\s*function TowerStageVarTerrain_SetVarTerrain(\w+) takes', texto[i])
    if not m:
        i += 1
        continue
    nombre, variantes, cur = m.group(1), [], None
    i += 1
    while not texto[i].strip().startswith('endfunction'):
        l = texto[i].strip()
        if re.match(r'(if|elseif)\b.*GetRandomInt|else$', l) or (cur is None and l.startswith('set TerrainIO')):
            cur = {'H': {}, 'T': {}, 'cond': l}
            variantes.append(cur)
        m2 = re.match(r'set TerrainIO_TerrainCode([HT])\[(\d+)\]=(?:TerrainIO_TerrainCode[HT]\[\d+\] \+ )?"(.*)"$', l)
        if m2:
            k, n, s = m2.group(1), int(m2.group(2)), m2.group(3)
            if '+ "' in l:
                cur[k][n] = cur[k].get(n, '') + s
            else:
                cur[k][n] = s
        i += 1
    funcs[nombre] = variantes

PAL = {}
for nombre, variantes in funcs.items():
    for v, var in enumerate(variantes):
        if not var['T']:
            continue
        cad = ''.join(var['T'][k] for k in sorted(var['T']))
        w, h, celdas = decodifica(cad)
        sobra = len(celdas) - w * h
        # El cargador del juego pinta sólo las primeras ancho x alto celdas; lo demás se ignora.
        celdas = (celdas + [celdas[-1]] * max(0, -sobra))[:w * h]
        filas = [celdas[y * w:(y + 1) * w] for y in range(h)]
        res = {'escenario': nombre, 'variante': v, 'celdas_sobrantes': sobra, 'condicion': var['cond'], 'ancho': w, 'alto': h,
               'tiles': dict(Counter(celdas).most_common()), 'filas_sur_a_norte': [''.join(
                   chr(65 + sorted(set(celdas)).index(t)) for t in f) for f in filas],
               'leyenda': {chr(65 + k): t for k, t in enumerate(sorted(set(celdas)))}}
        if var['H'] and any(var['H'].values()):
            hw, hh, hc = decodifica(''.join(var['H'][k] for k in sorted(var['H'])), True)
            hc = (hc + [hc[-1]] * max(0, hw * hh - len(hc)))[:hw * hh]
            res['alturas'] = {'ancho': hw, 'alto': hh, 'valores': dict(Counter(hc).most_common()),
                              'filas_sur_a_norte': [hc[y * hw:(y + 1) * hw] for y in range(hh)]}
        (OUT / f'{nombre}-{v}.json').write_text(json.dumps(res, ensure_ascii=False, indent=1))
        img = Image.new('RGB', (w, h))
        for y, f in enumerate(filas):
            for x, t in enumerate(f):
                if t not in PAL:
                    hsh = sum(ord(c) * (k + 7) for k, c in enumerate(t))
                    PAL[t] = ((hsh * 53) % 200 + 40, (hsh * 97) % 200 + 40, (hsh * 31) % 200 + 40)
                img.putpixel((x, h - 1 - y), PAL[t])
        img.resize((w * 6, h * 6), Image.NEAREST).save(OUT / f'{nombre}-{v}.png')
        print(nombre, v, var['cond'][:40], f'{w}x{h}', dict(Counter(celdas).most_common(6)),
              'alturas' if 'alturas' in res else '')
